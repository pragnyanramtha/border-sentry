import serial
import threading
import queue
import json
import time
from datetime import datetime

from fusion.sensor_fusion import MultiModalFusion, KalmanTracker
from alerts.llm_alerter import LLMAlerter
from alerts.alert_protocol import AlertProtocol, AlertLevel
from tts.announcer import Announcer
from dashboard.app import DashboardServer

SERIAL_PORT = "/dev/ttyACM0"
BAUD = 115200

class SentryCore:
    def __init__(self):
        self.serial = serial.Serial(SERIAL_PORT, BAUD, timeout=1)
        self.fusion = MultiModalFusion()
        self.tracker = KalmanTracker()
        self.alerter = LLMAlerter()
        self.protocol = AlertProtocol()
        self.tts = Announcer()
        self.dashboard = DashboardServer()

        self.event_queue = queue.Queue()
        self.detection_log = []
        self.running = True

    def serial_reader(self):
        while self.running:
            try:
                line = self.serial.readline().decode().strip()
                if line.startswith("DETECT:"):
                    _, dist, direction, conf, threat, ts = line.split(":")
                    self.event_queue.put({
                        "type": "detection",
                        "distance": float(dist),
                        "direction": direction,
                        "confidence": float(conf),
                        "threat_class": threat,
                        "timestamp": int(ts),
                    })
                elif line.startswith("PATROL:"):
                    self.event_queue.put({"type": "patrol", "command": line[7:]})
                elif line == "SENTRY_READY":
                    print("[SENTRY] Arduino online")
            except Exception as e:
                print(f"[SERIAL] Error: {e}")
            time.sleep(0.01)

    def event_processor(self):
        while self.running:
            try:
                event = self.event_queue.get(timeout=1)
            except queue.Empty:
                continue

            if event["type"] == "detection":
                self.handle_detection(event)

    def handle_detection(self, event):
        d = event["distance"]
        direction = event["direction"]
        conf = event["confidence"]
        threat = event["threat_class"]

        d_fused = self.tracker.update(d)
        d_fused = self.fusion.fuse_distance(d_fused, conf)

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "distance_cm": round(d_fused, 1),
            "direction": direction,
            "confidence": round(conf, 2),
            "threat_type": threat,
        }
        self.detection_log.append(log_entry)
        self.dashboard.push_event(log_entry)

        # Determine alert level
        level = self.protocol.evaluate(threat, conf, d_fused)
        log_entry["alert_level"] = level.name

        if level >= AlertLevel.WARNING:
            alert_text = self.alerter.generate_alert(log_entry)
            self.tts.speak(alert_text)
            self.protocol.escalate(level)

        if level >= AlertLevel.CRITICAL:
            # Also log to file with full context
            self.log_threat(log_entry)

    def log_threat(self, entry):
        with open("threat_log.jsonl", "a") as f:
            f.write(json.dumps(entry) + "\n")

    def run(self):
        threading.Thread(target=self.serial_reader, daemon=True).start()
        threading.Thread(target=self.event_processor, daemon=True).start()
        threading.Thread(target=self.dashboard.run, daemon=True).start()
        self.tts.speak("Border sentry system online")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.running = False
            self.tts.speak("System shutting down")

if __name__ == "__main__":
    core = SentryCore()
    core.run()
