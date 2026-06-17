class KalmanTracker:
    def __init__(self):
        self.x = 0.0
        self.p = 1.0
        self.q = 0.05
        self.r = 0.5

    def update(self, measurement):
        if measurement < 0:
            return self.x
        self.p = self.p + self.q
        k = self.p / (self.p + self.r)
        self.x = self.x + k * (measurement - self.x)
        self.p = (1 - k) * self.p
        return self.x


class MultiModalFusion:
    def __init__(self):
        self.weight_ultrasonic = 0.35
        self.weight_ir = 0.25
        self.weight_vision = 0.25
        self.weight_audio = 0.15

    def fuse_distance(self, ultrasonic_dist, confidence):
        return ultrasonic_dist * (1 + confidence * 0.2)

    def fuse_confidence(self, sensor_confidences):
        weights = [self.weight_ultrasonic, self.weight_ir,
                   self.weight_vision, self.weight_audio]
        return sum(c * w for c, w in zip(sensor_confidences, weights))

    def classify_threat(self, fused_conf, direction_count, speed):
        if fused_conf > 0.8 and speed > 2.0:
            return "HIGH_RAPID_APPROACH"
        if fused_conf > 0.6 and direction_count > 1:
            return "MEDIUM_MULTI_AXIS"
        if fused_conf > 0.4:
            return "LOW_MONITOR"
        return "NONE"
