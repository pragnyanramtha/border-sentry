#ifndef SENSOR_FUSION_H
#define SENSOR_FUSION_H

#include <Arduino.h>

class SensorFusion {
private:
    float kalmanX = 0;
    float kalmanP = 1;
    float kalmanQ = 0.05;
    float kalmanR = 0.5;

    float weightUS = 0.35;  // ultrasonic weight
    float weightIR = 0.65;  // IR array weight

public:
    void init() {}

    float kalmanFilter(float measurement) {
        if (measurement < 0) return kalmanX;
        kalmanP = kalmanP + kalmanQ;
        float K = kalmanP / (kalmanP + kalmanR);
        kalmanX = kalmanX + K * (measurement - kalmanX);
        kalmanP = (1 - K) * kalmanP;
        return kalmanX;
    }

    int fuseDirections(int l, int c, int r) {
        // 0=none, 1=left, 2=center, 3=right, 4=multiple
        int count = (l > 0) + (c > 0) + (r > 0);
        if (count == 0) return 0;
        if (count >= 2) return 4;
        if (l > 0) return 1;
        if (c > 0) return 2;
        return 3;
    }

    float computeConfidence(float dist, int l, int c, int r) {
        float usConf = 0;
        if (dist > 0 && dist < 400) usConf = map(dist, 0, 400, 100, 0) / 100.0;
        int irCount = (l > 0) + (c > 0) + (r > 0);
        float irConf = irCount / 3.0;
        return usConf * weightUS + irConf * weightIR;
    }
};

#endif
