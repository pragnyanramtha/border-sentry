# Border Sentry — Architecture

## System Diagram

```
┌──────────────────────────────────────────────────────────┐
│                    SENSOR TIER                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐  │
│  │ HC-SR04  │  │ IR Array │  │  Camera  │  │  Mic    │  │
│  │ (×2)     │  │ (3 IR)   │  │ (Pi Cam) │  │ (USB)   │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬────┘  │
│       │             │             │             │        │
├───────┴─────────────┴─────────────┴─────────────┴────────┤
│                    FUSION TIER                             │
│  ┌──────────────────────────────────────────────────────┐ │
│  │           Arduino UNO R4 Minima                       │ │
│  │  ┌──────────┐  ┌───────────┐  ┌──────────────────┐  │ │
│  │  │Kalman    │→│ Direction  │→│ TinyML Classifier │  │ │
│  │  │Filter    │  │ Fusion    │  │ (Cortex-M4 FPU)  │  │ │
│  │  └──────────┘  └───────────┘  └────────┬─────────┘  │ │
│  │                                        │             │ │
│  │  Serial Protocol → DETECT:dist:dir:conf:threat       │ │
│  └──────────────────────┬────────────────────────────────┘ │
├─────────────────────────┴──────────────────────────────────┤
│                    PROCESSING TIER                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Raspberry Pi Zero                       │  │
│  │  ┌─────────┐  ┌───────────┐  ┌──────────────────┐   │  │
│  │  │TFLite   │→│ Audio     │→│ Multi-Modal      │   │  │
│  │  │Vision   │  │ Analyzer  │  │ Fusion Engine    │   │  │
│  │  └─────────┘  └───────────┘  └────────┬─────────┘   │  │
│  │                                       │              │  │
│  │  ┌──────────────┐  ┌──────────────┐  │              │  │
│  │  │Alert Protocol│←│ LLM Alert   │←┘              │  │
│  │  │(Escalation)  │  │ Generator    │                │  │
│  │  └──────┬───────┘  └──────────────┘                │  │
│  │         │                                          │  │
│  │  ┌──────┴───────┐  ┌──────────────────┐           │  │
│  │  │Piper TTS     │  │ Web Dashboard   │           │  │
│  │  │(Announcer)   │  │ (Flask + Events)│           │  │
│  │  └──────────────┘  └──────────────────┘           │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

## Data Flow

1. **Sensor Layer** — HC-SR04 measures distance, IR sensors detect direction presence, camera captures frames, microphone captures audio
2. **Arduino UNO R4** — runs Kalman filter on ultrasonic data, fuses IR direction, runs TinyML decision-tree classifier on Cortex-M4, sends structured serial data to Pi Zero
3. **Pi Zero Vision** — TensorFlow Lite MobileNet detects persons/vehicles/animals in camera frames
4. **Pi Zero Audio** — analyzes microphone input for footsteps, engine noise, voices via RMS/ZCR/spectral features
5. **Multi-Modal Fusion** — combines all sensor streams into unified confidence score
6. **Alert Protocol** — evaluates threat level with adaptive escalation (INFO → SEVERE)
7. **LLM Generator** — constructs context-aware spoken alert with direction, distance, threat type
8. **Piper TTS** — neural text-to-speech announcement
9. **Web Dashboard** — real-time visualization with threat map and detection log

## Communication Protocol

### Serial (Arduino → Pi Zero)
```
DETECT:distance:direction:confidence:threat_class:timestamp
PATROL:command
HEARTBEAT:status
```

### Internal (Pi Zero components)
JSON event objects passed via thread-safe queue
