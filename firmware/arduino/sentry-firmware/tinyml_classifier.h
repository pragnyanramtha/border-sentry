#ifndef TINYML_CLASSIFIER_H
#define TINYML_CLASSIFIER_H

#include <Arduino.h>

class TinyMLClassifier {
private:
    // Simple decision-tree classifier (runs on Cortex-M4 FPU)
    // In production: replace with TensorFlow Lite Micro compiled model
    float weights[6] = {0.30, 0.15, 0.20, 0.10, 0.15, 0.10};
    float bias[5] = {0.0, -0.5, -0.3, -0.4, -0.2};

public:
    void init() {}

    int classify(float features[6]) {
        // Weighted sum per class
        float scores[5] = {0};

        for (int c = 0; c < 5; c++) {
            float sum = bias[c];
            for (int i = 0; i < 6; i++) {
                sum += weights[i] * features[i];
            }
            scores[c] = sum;
        }

        // Heuristic rules on UNO R4
        // Person: IR triggered, dist 10-100cm
        if (features[1] > 0.5 && features[0] > 10 && features[0] < 100) scores[1] += 2.0;

        // Vehicle: high confidence, longer range
        if (features[4] > 0.7 && features[0] > 100 && features[0] < 400) scores[2] += 2.0;

        // Animal: IR partial, erratic signal
        if (features[5] > 0 && features[1] + features[2] + features[3] == 1 && features[0] < 50) scores[3] += 1.5;

        // Find max
        int best = 0;
        float bestScore = scores[0];
        for (int c = 1; c < 5; c++) {
            if (scores[c] > bestScore) {
                bestScore = scores[c];
                best = c;
            }
        }
        return best;
    }
};

#endif
