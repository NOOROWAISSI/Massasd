"""Bounded HTTP concurrency and model admission, with a per-request deadline."""
import os,threading,time
from http.server import ThreadingHTTPServer

class BusyError(Exception):pass
class DeadlineError(TimeoutError):pass
class ModelGuard:
    def __init__(self,workers=1,queue=4,wait=20,deadline=240):
        self.workers=workers;self.queue=queue;self.wait=wait;self.deadline=deadline
        self.slots=threading.BoundedSemaphore(workers+queue);self.active=threading.BoundedSemaphore(workers);self.local=threading.local();self.lock=threading.Lock();self.running=0;self.waiting=0;self.rejected=0
    def begin(self):self.local.start=time.monotonic();self.local.owned=False
    def acquire(self):
        if getattr(self.local,'owned',False):return self.remaining()
        if not hasattr(self.local,'start'):self.begin()
        if not self.slots.acquire(blocking=False):
            with self.lock:self.rejected+=1
            raise BusyError('Model queue full')
        with self.lock:self.waiting+=1
        ok=False
        try:ok=self.active.acquire(timeout=min(self.wait,self.remaining()))
        finally:
            with self.lock:self.waiting-=1
            if not ok:self.slots.release()
        if not ok:
            with self.lock:self.rejected+=1
            raise BusyError('Model queue wait exceeded')
        self.local.owned=True
        with self.lock:self.running+=1
        return self.remaining()
    def remaining(self):
        left=self.deadline-(time.monotonic()-self.local.start)
        if left<=0:raise DeadlineError('Request deadline exceeded')
        return left
    def end(self):
        if getattr(self.local,'owned',False):
            self.local.owned=False
            with self.lock:self.running-=1
            self.active.release();self.slots.release()
        if hasattr(self.local,'start'):del self.local.start
    def stats(self):
        with self.lock:return {'active':self.running,'waiting':self.waiting,'rejected':self.rejected,'workers':self.workers,'queue_limit':self.queue}

class BoundedHTTPServer(ThreadingHTTPServer):
    daemon_threads=True
    request_queue_size=64
    def __init__(self,*args,max_threads=40,**kwargs):
        self.connections=threading.BoundedSemaphore(max_threads);super().__init__(*args,**kwargs)
    def process_request(self,request,client_address):
        if not self.connections.acquire(blocking=False):
            try:
                request.settimeout(.3);body=b'{"error":"Server busy. Retry shortly.","code":"busy"}'
                request.sendall(b'HTTP/1.1 503 Service Unavailable\r\nContent-Type: application/json\r\nConnection: close\r\nRetry-After: 5\r\nContent-Length: '+str(len(body)).encode()+b'\r\n\r\n'+body)
            except OSError:pass
            finally:self.shutdown_request(request)
            return
        try:super().process_request(request,client_address)
        except BaseException:self.connections.release();raise
    def process_request_thread(self,request,client_address):
        try:
            request.settimeout(30);super().process_request_thread(request,client_address)
        finally:self.connections.release()
