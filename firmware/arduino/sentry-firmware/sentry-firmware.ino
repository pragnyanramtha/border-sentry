#include <Arduino.h>
#include "sensor_fusion.h"
#include "tinyml_classifier.h"
#include "communication.h"

// Pin definitions
const int TRIG_PIN = 9;
const int ECHO_PIN = 10;
const int IR_LEFT = A0;
const int IR_CENTER = A1;
const int IR_RIGHT = A2;
const int LINE_SENSOR_1 = A3;
const int LINE_SENSOR_2 = A4;
const int LINE_SENSOR_3 = A5;

SensorFusion fusion;
TinyMLClassifier classifier;
Communication comm;

void setup() {
    Serial.begin(115200);
    pinMode(TRIG_PIN, OUTPUT);
    pinMode(ECHO_PIN, INPUT);
    pinMode(IR_LEFT, INPUT);
    pinMode(IR_CENTER, INPUT);
    pinMode(IR_RIGHT, INPUT);

    fusion.init();
    classifier.init();
    comm.init();

    Serial.println("SENTRY_READY");
}

float measureDistance() {
    digitalWrite(TRIG_PIN, LOW);
    delayMicroseconds(2);
    digitalWrite(TRIG_PIN, HIGH);
    delayMicroseconds(10);
    digitalWrite(TRIG_PIN, LOW);

    long duration = pulseIn(ECHO_PIN, HIGH, 30000);
    if (duration == 0) return -1;
    return duration * 0.034 / 2;
}

int readIRSensor(int pin) {
    int raw = analogRead(pin);
    if (raw > 500) return 0;   // nothing
    if (raw > 300) return 1;   // near
    return 2;                   // close
}

void loop() {
    // 1. Read raw sensors
    float dist = measureDistance();
    int irLeft = readIRSensor(IR_LEFT);
    int irCenter = readIRSensor(IR_CENTER);
    int irRight = readIRSensor(IR_RIGHT);
    int line1 = analogRead(LINE_SENSOR_1);
    int line2 = analogRead(LINE_SENSOR_2);
    int line3 = analogRead(LINE_SENSOR_3);

    // 2. Kalman filter distance
    float filteredDist = fusion.kalmanFilter(dist);

    // 3. Determine direction from IR array
    int direction = fusion.fuseDirections(irLeft, irCenter, irRight);

    // 4. Confidence score from sensor fusion
    float confidence = fusion.computeConfidence(dist, irLeft, irCenter, irRight);

    // 5. TinyML threat classification (runs on UNO R4 Cortex-M4)
    float sensorVector[6] = {dist, (float)irLeft, (float)irCenter, (float)irRight, confidence, (float)direction};
    int threatClass = classifier.classify(sensorVector);
    // 0 = none, 1 = person, 2 = vehicle, 3 = animal, 4 = unknown

    // 6. Send structured data to Pi Zero
    if (confidence > 0.3) {
        DetectionResult result;
        result.distance = filteredDist;
        result.direction = direction;
        result.confidence = confidence;
        result.threatClass = threatClass;
        result.timestamp = millis();
        comm.sendDetection(result);
    }

    // 7. Line sensor patrol logic
    if (line1 < 300 && line3 < 300) {
        Serial.println("PATROL:STOP");
    } else if (line1 < 300) {
        Serial.println("PATROL:LEFT");
    } else if (line3 < 300) {
        Serial.println("PATROL:RIGHT");
    }

    delay(50);
}
