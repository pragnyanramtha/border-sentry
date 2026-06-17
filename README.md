# Border Sentry

> AI-Powered Autonomous Perimeter Surveillance System

**Course Project · Embedded Systems · Computer Engineering**

---

## Overview

Border Sentry is a multi-modal autonomous surveillance system that detects, classifies, and announces intrusions in real time. It combines five sensor modalities—ultrasonic, infrared, visual, acoustic, and line-tracking—fused through a Kalman filter and classified by a TinyML model running on Arduino UNO R4's Cortex-M4 processor. A Raspberry Pi Zero adds TensorFlow Lite vision, audio threat analysis, and an LLM-powered alert generator that produces context-aware spoken announcements via neural TTS.

```
"Anomaly detected at left direction of 45 centimeters.
 Classified as PERSON with 87% confidence.
 Audio analysis confirms footsteps. Alert level: CRITICAL."
```

---

## AI Features

| Component | Technology | What It Does |
|-----------|-----------|--------------|
| TinyML Classifier | Decision tree on Cortex-M4 (UNO R4) | Real-time threat classification: PERSON / VEHICLE / ANIMAL / UNKNOWN |
| Kalman Filter | Recursive estimator | Fuses ultrasonic + IR distance readings, predicts trajectory |
| Computer Vision | TensorFlow Lite (MobileNet SSD) | Detects persons, vehicles, animals in camera frame |
| Audio Analysis | RMS / ZCR / Spectral centroid | Classifies footsteps, engine noise, voices, mechanical sounds |
| Multi-Modal Fusion | Weighted confidence scoring | Combines all 5 sensor streams into unified threat confidence |
| LLM Alert Generator | Template-based NLP engine | Generates contextual spoken threat briefings (no internet API needed) |
| Adaptive Escalation | State machine | Auto-escalates alert level when 3+ consecutive threats detected |

---

## Hardware Required

| Item | Qty |
|------|-----|
| Arduino UNO R4 Minima | 1 |
| Raspberry Pi Zero | 1 |
| Arduino Uno (legacy) | 1 |
| HC-SR04 Ultrasonic Sensor | 2 |
| SmartElex RLS-06 6-IR Line Sensor Array | 1 |
| IR Sensor Module (3-pin) | 3 |
| Raspberry Pi Camera Module | 1 |
| USB Microphone | 1 |
| Breadboard + Jumper Wires | 1 set |
| Micro-USB Power Bank (5V/3A) | 1 |
| Mini-HDMI Cable (for Pi setup) | 1 |

---

## Project Structure

```
border-sentry/
├── README.md
├── project.json
├── docs/
│   ├── architecture.md          # System diagram & data flow
│   ├── wiring.md                # Pin mapping & connections
│   └── demo-script.md           # Live demonstration walkthrough
├── firmware/
│   ├── arduino/
│   │   └── sentry-firmware/
│   │       ├── sentry-firmware.ino      # Main loop
│   │       ├── sensor_fusion.h          # Kalman + direction + confidence
│   │       ├── tinyml_classifier.h      # Cortex-M4 threat classifier
│   │       └── communication.h          # Serial protocol
│   └── pi-zero/
│       ├── main.py                      # Sentry orchestrator
│       ├── requirements.txt
│       ├── fusion/
│       │   └── sensor_fusion.py         # Multi-modal fusion engine
│       ├── vision/
│       │   └── object_detector.py       # TFLite camera detection
│       ├── audio/
│       │   └── threat_analyzer.py        # Acoustic threat classification
│       ├── alerts/
│       │   ├── llm_alerter.py           # Context-aware alert generation
│       │   └── alert_protocol.py         # Escalation state machine
│       ├── dashboard/
│       │   └── app.py                    # Real-time web dashboard
│       └── tts/
│           └── announcer.py              # Piper neural TTS
└── hardware/
    └── bom.md                            # Full bill of materials
```

---

## How It Works

### 1. Sensor Acquisition (Arduino UNO R4)
- HC-SR04 pings distance at 20Hz
- 3 IR modules sense left/center/right presence
- Kalman filter smooths distance readings
- TinyML classifier runs on Cortex-M4 to identify threat type
- Structured result sent over serial to Pi Zero

### 2. Sensor Fusion (Pi Zero)
- Receives serial data from Arduino
- TFLite vision detection runs on Pi Camera frames
- Audio threat analysis runs on USB mic input
- Multi-modal fusion engine combines all streams

### 3. Alert Generation (Pi Zero)
- Alert protocol evaluates threat level (INFO→SEVERE)
- LLM alerter generates contextual spoken message
- Piper TTS announces over speakers
- Web dashboard updates in real time

---

## Setup

```bash
# 1. Upload Arduino firmware
# Open sentry-firmware.ino in Arduino IDE → upload to UNO R4

# 2. Install Pi Zero dependencies
pip install -r requirements.txt

# 3. Install Piper TTS voice model
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/low/en_US-amy-low.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/low/en_US-amy-low.onnx.json

# 4. Run
python3 main.py
```

---

## Demo Script

See [docs/demo-script.md](docs/demo-script.md) for a step-by-step live demonstration walkthrough.

---

## Web Dashboard

Open `http://<pi-zero-ip>:8080` in a browser to see:
- Real-time threat level indicator
- Detection log with timestamps
- Threat heatmap showing direction & distance
- System status & uptime

---

## License

MIT
