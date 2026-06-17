# Live Demonstration Script

## Setup (2 min)

1. Place sensors along a 2m table edge simulating a border fence
2. Position IR modules at left/center/right intervals
3. Aim HC-SR04 along the patrol path
4. Point Pi Camera toward the detection zone
5. Connect Pi Zero HDMI to projector (or use web dashboard)
6. Power all components from a single power bank

## Demo Sequence (5 min)

### Step 1: System Boot (30 sec)
- Power on → Pi Zero boots → Arduino initializes
- Hear: *"Border sentry system online"*
- Dashboard shows: Monitoring status, 0 events

### Step 2: Baseline Calibration (30 sec)
- Walk hand across each IR sensor left→right
- Dashboard shows: Events logging with direction tags
- Hear each detection announced

### Step 3: Person Intrusion (1 min)
- Have a person walk slowly into the detection zone from the left
- System announces: *"Anomaly detected at left direction of 65 centimeters. Classified as PERSON with 82% confidence."*
- Dashboard shows: Alert level WARNING, direction LEFT, distance 65cm

### Step 4: Rapid Approach (1 min)
- Person walks quickly toward the sensor array
- Kalman filter predicts trajectory
- System announces: *"Critical threat detected. PERSON approaching at center. Distance 30 centimeters. Confidence 94%. Immediate response required."*
- Dashboard: Alert level SEVERE, threat heatmap blinks red

### Step 5: Vehicle Simulation (1 min)
- Play engine sound near microphone (or drag metal object along the fence)
- Audio analyzer detects engine frequency signature
- System announces: *"High alert. Unidentified VEHICLE at right. Range 120 centimeters. Deploying countermeasures."*
- Dashboard: Alert level CRITICAL, audio section shows "engine"

### Step 6: Multi-Axis Intrusion (1 min)
- Two people approach from different directions simultaneously
- IR array detects MULTI direction
- System announces: *"Multiple threats detected. Left and center directions. Distances 45 and 80 centimeters. Escalating alert level."*
- Dashboard: Two blips on threat map, alert auto-escalates

## Key Points to Highlight

| Feature | How to Demonstrate |
|---------|-------------------|
| TinyML | Show UNO R4 classifying PERSON vs VEHICLE from sensor pattern |
| Kalman | Show smoothed distance on dashboard vs raw ultrasonic jitter |
| TFLite Vision | Show "person detected" overlay on Pi Camera feed |
| Audio Analysis | Play engine sound → dashboard shows "engine" classification |
| Multi-Modal Fusion | Demonstrate with camera covered → still detects via other sensors |
| LLM Alerts | Compare context-aware vs template-only announcements |
| Adaptive Escalation | Trigger 3+ quick detections → see level auto-increase |
| Web Dashboard | Open on phone to show remote monitoring capability |
