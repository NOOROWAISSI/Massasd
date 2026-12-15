"""Cloud demo entry point. Original local server and Ollama remain unchanged."""
import os
import json
import urllib.request
import urllib.error
import base64
import hmac
from urllib.parse import urlsplit

KEY = os.environ.get("GROQ_API_KEY", "").strip()
PASSWORD = os.environ.get("MASSAD_DEMO_PASSWORD", "")
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
if not KEY:
    raise SystemExit("Set GROQ_API_KEY in Render environment variables.")
if len(PASSWORD) < 12:
    raise SystemExit("Set MASSAD_DEMO_PASSWORD to a strong password of at least 12 characters.")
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

def call_groq(path, body=None, timeout=60):
    req = urllib.request.Request(
        API + path,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        print("[Groq] HTTP", exc.code, flush=True)
        if exc.code == 429:
            raise CloudAIError("AI quota or rate limit reached. Please retry later.") from None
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
        body["reasoning_effort"] = "low"
    fmt = payload.get("format")
    if fmt:
        if isinstance(fmt, dict):
            messages.insert(0, {"role": "system", "content": "Return one JSON object matching this schema exactly: " + json.dumps(fmt, ensure_ascii=False)})
        else:
            messages.insert(0, {"role": "system", "content": "Return a valid JSON object only."})
        body["response_format"] = {"type": "json_object"}
    response = call_groq("/chat/completions", body, timeout)
    choice = response["choices"][0]
    content = choice.get("message", {}).get("content")
    if not isinstance(content, str) or not content.strip():
        raise CloudAIError("Cloud AI returned no usable answer.")
    usage = response.get("usage", {})
    return {"message": {"content": content}, "prompt_eval_count": usage.get("prompt_tokens"), "eval_count": usage.get("completion_tokens")}

studio.ollama = cloud_ollama

EXPECTED = base64.b64encode(("massad:" + PASSWORD).encode("utf-8")).decode("ascii")

class CloudHandler(app.Handler):
    def authorized(self):
        header = self.headers.get("Authorization", "")
        if hmac.compare_digest(header.encode("utf-8"), ("Basic " + EXPECTED).encode("ascii")):
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="MASSAD Demo"')
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/health":
            return self.reply(200, {"ok": True})
        if not self.authorized():
            return
        if path == "/api/status":
            try:
                models = [m["name"] for m in cloud_ollama("/api/tags")["models"]]
                return self.reply(200, {"ready": MODEL in models, "model": MODEL, "review_model": MODEL, "provider": "Groq"})
            except Exception:
                return self.reply(200, {"ready": False, "model": MODEL, "error": "Cloud AI unavailable"})
        return super().do_GET()

    def do_POST(self):
        if not self.authorized():
            return
        # Protect shared demo credentials from cross-origin browser submissions.
        origin = self.headers.get("Origin")
        allowed = os.environ.get("SITE_URL", "").rstrip("/")
        if origin and allowed and origin != allowed:
            return self.reply(403, {"error": "Cross-origin request denied."})
        return super().do_POST()

    def model_error(self, exc):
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
