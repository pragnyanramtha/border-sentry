import subprocess
import shlex
import os

PIPER = "/opt/piper-tts/piper"
MODEL = "/tmp/piper_voice/en_US-amy-low.onnx"
CONFIG = "/tmp/piper_voice/en_US-amy-low.onnx.json"
OUT_WAV = "/tmp/piper_out.wav"
ENV = os.environ.copy()
ENV["LD_LIBRARY_PATH"] = "/opt/piper-tts"


class Announcer:
    def speak(self, text):
        try:
            subprocess.run(
                [PIPER, "-m", MODEL, "-c", CONFIG, "-f", OUT_WAV],
                input=text, capture_output=True, text=True,
                timeout=30, env=ENV)
            subprocess.run(
                ["paplay", OUT_WAV],
                capture_output=True, timeout=30)
        except Exception as e:
            print(f"[TTS] Error: {e}")
