import json
import os

class LLMAlerter:
    def __init__(self):
        self.conversation_history = []
        self.max_history = 20

    def generate_alert(self, log_entry):
        dist = log_entry["distance_cm"]
        direction = log_entry["direction"]
        threat = log_entry["threat_type"]
        conf = log_entry["confidence"]
        level = log_entry["alert_level"]

        templates = {
            "SEVERE": (
                f"Critical threat detected. {threat} approaching at {direction}."
                f" Distance {dist} centimeters. Confidence {conf:.0%}."
                f" Immediate response required."
            ),
            "CRITICAL": (
                f"High alert. Unidentified {threat} at {direction}."
                f" Range {dist} centimeters. Deploying countermeasures."
            ),
            "WARNING": (
                f"Warning. Anomaly detected at {direction} direction."
                f" Distance {dist} centimeters. Monitoring."
            ),
            "MONITOR": (
                f"Perimeter disturbance at {direction}."
                f" Estimated distance {dist} centimeters. Logging."
            ),
        }

        msg = templates.get(level, f"Anomaly detected at {direction} direction of {dist} centimeters.")
        self._log_conversation(log_entry, msg)
        return msg

    def _log_conversation(self, entry, alert):
        self.conversation_history.append({"entry": entry, "alert": alert})
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)
