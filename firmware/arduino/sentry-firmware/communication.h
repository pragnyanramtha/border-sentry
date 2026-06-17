#ifndef COMMUNICATION_H
#define COMMUNICATION_H

#include <Arduino.h>

struct DetectionResult {
    float distance;
    int direction;
    float confidence;
    int threatClass;
    unsigned long timestamp;
};

class Communication {
private:
    const char* dirLabels[5] = {"NONE", "LEFT", "CENTER", "RIGHT", "MULTI"};
    const char* threatLabels[5] = {"NONE", "PERSON", "VEHICLE", "ANIMAL", "UNKNOWN"};

public:
    void init() {}

    void sendDetection(DetectionResult& d) {
        // Protocol: DETECT|<dist>|<direction>|<confidence>|<threat>|<timestamp>
        Serial.print("DETECT:");
        Serial.print(d.distance);
        Serial.print(":");
        Serial.print(dirLabels[d.direction]);
        Serial.print(":");
        Serial.print(d.confidence, 2);
        Serial.print(":");
        Serial.print(threatLabels[d.threatClass]);
        Serial.print(":");
        Serial.println(d.timestamp);
    }

    void sendPatrolCommand(const char* cmd) {
        Serial.print("PATROL:");
        Serial.println(cmd);
    }

    void sendHeartbeat() {
        Serial.println("HEARTBEAT:OK");
    }
};

#endif
