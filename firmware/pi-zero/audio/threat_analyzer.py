import threading
import queue
import struct
import math
import time

class ThreatAudioAnalyzer:
    def __init__(self):
        self.running = False
        self.analysis_queue = queue.Queue()
        self.thread = None
        self.sample_rate = 16000

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        try:
            import pyaudio
            import numpy as np

            p = pyaudio.PyAudio()
            stream = p.open(format=pyaudio.paInt16,
                           channels=1,
                           rate=self.sample_rate,
                           input=True,
                           frames_per_buffer=1024)

            while self.running:
                data = stream.read(1024, exception_on_overflow=False)
                samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)

                # RMS energy
                rms = np.sqrt(np.mean(samples ** 2))

                # Zero-crossing rate
                zcr = np.mean(np.abs(np.diff(np.signbit(samples)))) if len(samples) > 1 else 0

                # Spectral centroid approximation
                fft = np.fft.rfft(samples)
                freqs = np.fft.rfftfreq(len(samples), 1.0 / self.sample_rate)
                if np.sum(np.abs(fft)) > 0:
                    centroid = np.sum(freqs * np.abs(fft)) / np.sum(np.abs(fft))
                else:
                    centroid = 0

                # Classify sound type
                sound_type = self._classify(rms, zcr, centroid)

                if sound_type != "silence":
                    self.analysis_queue.put({
                        "sound_type": sound_type,
                        "rms": float(rms),
                        "zcr": float(zcr),
                        "centroid": float(centroid),
                    })

            stream.stop_stream()
            stream.close()
            p.terminate()

        except ImportError:
            print("[AUDIO] pyaudio not available")
        except Exception as e:
            print(f"[AUDIO] Error: {e}")

    def _classify(self, rms, zcr, centroid):
        if rms < 200:
            return "silence"
        if centroid > 3000 and zcr > 0.1:
            return "engine"  # vehicle engine
        if centroid < 500 and zcr < 0.05:
            return "footsteps"  # low freq impact
        if 500 < centroid < 2000 and zcr > 0.08:
            return "voice"
        if centroid > 2500 and rms > 2000:
            return "mechanical"
        return "unrecognized"

    def get_analysis(self):
        try:
            return self.analysis_queue.get_nowait()
        except queue.Empty:
            return None

    def stop(self):
        self.running = False
