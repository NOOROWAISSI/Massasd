"""Cloud demo entry point. Original local server and Ollama remain unchanged."""
import os
import json
import re
import math
import urllib.request
import urllib.error
import threading
import time
from collections import deque
from urllib.parse import urlsplit

KEY = os.environ.get("GROQ_API_KEY", "").strip()
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
if not KEY:
    raise SystemExit("Set GROQ_API_KEY in Render environment variables.")
os.environ["MASAD_MODEL"] = MODEL
os.environ["MASAD_REVIEW_MODEL"] = MODEL
os.environ["MASSAD_HOST"] = "0.0.0.0"
os.environ["MASSAD_PORT"] = os.environ.get("PORT", "10000")
os.environ.setdefault("SITE_URL", os.environ.get("RENDER_EXTERNAL_URL", ""))
os.environ.setdefault("MASAD_CACHE_PATH", "/tmp/massad-cloud-demo/culinary-cache.sqlite3")

import integrated_server as app
import server as studio

API = "https://api.groq.com/openai/v1"

class CloudAIError(RuntimeError):
    pass

class CloudRateLimit(CloudAIError):
    def __init__(self, retry_after=None):
        self.retry_after = retry_after
        super().__init__(
            "AI free usage limit reached. " +
            ("Try again in about %d seconds." % math.ceil(retry_after)
             if retry_after is not None else "Please try again later.")
        )

# Shared demo budgets, per running instance. No login or client tracking.
class SlidingBudget:
    def __init__(self, *limits):
        self.limits = limits
        self.events = deque()
        self.lock = threading.Lock()

    def admit(self):
        with self.lock:
            now = time.monotonic()
            horizon = max(window for window, _ in self.limits)
            while self.events and self.events[0] <= now - horizon:
                self.events.popleft()
            for window, limit in self.limits:
                if sum(t > now - window for t in self.events) >= limit:
                    return False
            self.events.append(now)
            return True

AI_BUDGET = SlidingBudget((60, 10), (86400, 100))
POST_BUDGET = SlidingBudget((60, 30))
STATUS_BUDGET = SlidingBudget((60, 10))

def call_groq(path, body=None, timeout=60):
    req = urllib.request.Request(
        API + path,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None,
        headers={
            "Authorization": "Bearer " + KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "MASSAD-AI-Studio/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        # Log only a bounded, sanitized provider error code, never credentials or prompts.
        detail = exc.read(4096).decode("utf-8", "replace")
        reason = "unspecified"
        try:
            info = json.loads(detail).get("error", {})
            if isinstance(info, dict):
                code = str(info.get("code") or info.get("type") or "")
                if re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", code):
                    reason = code
        except (ValueError, AttributeError, TypeError):
            match = re.search(r"error code:\s*(\d{4})", detail, re.I)
            if match:
                reason = "edge_" + match.group(1)
        print("[Groq] HTTP", exc.code, "reason=" + reason, "endpoint=" + path, flush=True)
        if exc.code == 429:
            try:
                retry_after = float(exc.headers.get("Retry-After", ""))
                if not math.isfinite(retry_after) or retry_after < 0:
                    retry_after = None
            except (TypeError, ValueError):
                retry_after = None
            print("[Groq] rate limit retry_after=", retry_after, flush=True)
            raise CloudRateLimit(retry_after) from None
        if exc.code in (401, 403):
            raise CloudAIError("Cloud AI credentials or model permissions need attention.") from None
        raise CloudAIError("Cloud AI request failed (HTTP %d)." % exc.code) from None

def cloud_ollama(path, payload=None):
    # Compatibility adapter: existing culinary functions keep their validated response shape.
    if path == "/api/tags":
        response = call_groq("/models", timeout=8)
        return {"models": [{"name": item["id"]} for item in response.get("data", [])]}
    if path != "/api/chat" or not payload or payload.get("stream"):
        raise CloudAIError("Unsupported AI request.")
    timeout = min(75, studio.GUARD.acquire())
    options = payload.get("options", {})
    messages = [dict(m) for m in payload["messages"]]
    body = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "temperature": max(0.01, min(1.0, float(options.get("temperature", 0.3)))),
        "max_completion_tokens": min(6000, max(512, int(options.get("num_predict", 1200)) + 1200)),
    }
    if MODEL.startswith("openai/gpt-oss-"):
        body["reasoning_effort"] = options.get("reasoning_effort", "low") if options.get("reasoning_effort") in ("low", "medium", "high") else "low"
    fmt = payload.get("format")
    if fmt:
        if isinstance(fmt, dict):
            messages.insert(0, {"role": "system", "content": "Return one JSON object matching this schema exactly: " + json.dumps(fmt, ensure_ascii=False)})
        else:
            messages.insert(0, {"role": "system", "content": "Return a valid JSON object only."})
        body["response_format"] = {"type": "json_object"}
    if not AI_BUDGET.admit():
        raise CloudAIError("Public demo AI limit reached. Please try again later.")
    try:
        response = call_groq("/chat/completions", body, timeout)
    except CloudRateLimit as exc:
        # Retry only once for a short provider-advertised cooldown.
        # Longer or daily limits must be respected, not repeatedly polled.
        if exc.retry_after is None or exc.retry_after > 25:
            raise
        delay = max(1, exc.retry_after) + 0.25
        if studio.GUARD.remaining() <= delay + 5:
            raise
        time.sleep(delay)
        if not AI_BUDGET.admit():
            raise
        response = call_groq("/chat/completions", body, min(75, studio.GUARD.remaining()))
    choice = response["choices"][0]
    content = choice.get("message", {}).get("content")
    if not isinstance(content, str) or not content.strip():
        raise CloudAIError("Cloud AI returned no usable answer.")
    usage = response.get("usage", {})
    print("[Groq] token usage:", usage.get("prompt_tokens"), usage.get("completion_tokens"), flush=True)
    return {"message": {"content": content}, "prompt_eval_count": usage.get("prompt_tokens"), "eval_count": usage.get("completion_tokens")}

studio.ollama = cloud_ollama

class CloudHandler(app.Handler):
    def do_HEAD(self):
        if urlsplit(self.path).path in ("/", "/api/health"):
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        return super().do_HEAD()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/health":
            return self.reply(200, {"ok": True, "chef_engine": studio.chef_conversation.VERSION})
        if path == "/api/status":
            if not STATUS_BUDGET.admit():
                return self.reply(429, {"error": "Status check limit reached. Try again shortly."})
            try:
                models = [m["name"] for m in cloud_ollama("/api/tags")["models"]]
                return self.reply(200, {"ready": MODEL in models, "model": MODEL, "review_model": MODEL, "provider": "Groq", "chef_engine": studio.chef_conversation.VERSION})
            except Exception:
                return self.reply(200, {"ready": False, "model": MODEL, "error": "Cloud AI unavailable"})
        return super().do_GET()

    def do_POST(self):
        # Reject cross-origin browser submissions to the public demo.
        origin = self.headers.get("Origin")
        allowed = os.environ.get("SITE_URL", "").rstrip("/")
        if origin and allowed and origin != allowed:
            return self.reply(403, {"error": "Cross-origin request denied."})
        if not POST_BUDGET.admit():
            return self.reply(429, {"error": "Public demo is busy. Please try again shortly."})
        return super().do_POST()

    def model_error(self, exc):
        if isinstance(exc, CloudRateLimit):
            data = {"error": str(exc), "code": "rate_limit"}
            if exc.retry_after is not None:
                data["retry_after"] = math.ceil(exc.retry_after)
            return self.reply(429, data)
        if isinstance(exc, CloudAIError):
            return self.reply(503, {"error": str(exc), "code": "cloud_ai"})
        if isinstance(exc, studio.BusyError):
            return self.reply(503, {"error": "AI is busy. Retry shortly.", "code": "busy", "retry_after": 5})
        if isinstance(exc, TimeoutError):
            return self.reply(504, {"error": "Cloud AI response timed out.", "code": "timeout"})
        print("[Cloud] request failed:", type(exc).__name__, flush=True)
        return self.reply(503, {"error": "Cloud AI processing error.", "code": "cloud_ai"})

if __name__ == "__main__":
    print("MASSAD cloud demo ready on port", app.PORT, "using", MODEL, flush=True)
    studio.BoundedHTTPServer(("0.0.0.0", app.PORT), CloudHandler).serve_forever()
