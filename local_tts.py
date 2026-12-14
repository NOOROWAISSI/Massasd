"""Offline Arabic speech synthesis. Install Piper and its voice separately."""
import io
import os
import threading
import wave
from pathlib import Path

MODEL = Path(os.environ.get("MASSAD_AR_VOICE", str(Path(__file__).resolve().parent / ".massad-voices" / "ar_JO-kareem-medium.onnx")))
_lock = threading.Lock()
_voice = None

def arabic_wav(text):
    global _voice
    if not isinstance(text, str) or not text.strip() or len(text) > 8000:
        raise ValueError("Expected 1 to 8000 characters")
    with _lock:
        if _voice is None:
            try:
                from piper_tts import PiperVoice
            except ImportError:
                from piper import PiperVoice
            if not MODEL.is_file():
                raise FileNotFoundError("Arabic Piper voice not installed")
            _voice = PiperVoice.load(str(MODEL))
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav:
            _voice.synthesize_wav(text, wav)
        return buf.getvalue()
