from enum import Enum


class AlertLevel(Enum):
    INFO = 0
    MONITOR = 1
    WARNING = 2
    CRITICAL = 3
    SEVERE = 4


class AlertProtocol:
    def __init__(self):
        self.escalation_level = AlertLevel.INFO
        self.escalation_cooldown = 30
        self.last_escalation = 0
        self.consecutive_alerts = 0

    def evaluate(self, threat_class, confidence, distance):
        if threat_class == "VEHICLE" and confidence > 0.7 and distance < 200:
            return AlertLevel.SEVERE
        if threat_class == "PERSON" and confidence > 0.6:
            return AlertLevel.CRITICAL if distance < 100 else AlertLevel.WARNING
        if threat_class == "ANIMAL":
            return AlertLevel.MONITOR
        if confidence > 0.5 and distance < 150:
            return AlertLevel.WARNING
        if confidence > 0.3:
            return AlertLevel.MONITOR
        return AlertLevel.INFO

    def escalate(self, level):
        import time
        now = time.time()
        if now - self.last_escalation > self.escalation_cooldown:
            self.escalation_level = level
            self.last_escalation = now
            self.consecutive_alerts = 1
            return

        self.consecutive_alerts += 1
        if self.consecutive_alerts >= 3 and level.value > self.escalation_level.value:
            self.escalation_level = AlertLevel(
                min(self.escalation_level.value + 1, AlertLevel.SEVERE.value))
