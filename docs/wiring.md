# Wiring Guide

## Arduino UNO R4 Minima

| Component        | Arduino Pin |
|-----------------|-------------|
| HC-SR04 TRIG    | D9          |
| HC-SR04 ECHO    | D10         |
| IR Left         | A0          |
| IR Center       | A1          |
| IR Right        | A2          |
| Line Sensor 1   | A3          |
| Line Sensor 2   | A4          |
| Line Sensor 3   | A5          |
| USB to Pi Zero  | USB-C port  |

### Power
- Arduino powered via USB from Pi Zero or power bank
- All sensors draw 5V from Arduino 5V rail
- Common ground across all components

## Raspberry Pi Zero

| Component        | Pi Zero Pin       |
|-----------------|-------------------|
| Pi Camera       | CSI connector     |
| USB Microphone  | Micro-USB (OTG)   |
| Arduino Serial  | Micro-USB (power) |
| HDMI (setup)    | Mini-HDMI         |

### Power
- Pi Zero powered via micro-USB (5V/2A+)
- Connected to same ground as Arduino

## IR Sensor Modules (×3)
```
VCC → Arduino 5V
GND → Arduino GND
OUT → A0/A1/A2 (Left/Center/Right)
```

## HC-SR04 (×2)
```
VCC → Arduino 5V
GND → Arduino GND
TRIG → D9
ECHO → D10
```

## SmartElex RLS-06 Line Sensor Array
```
VCC → Arduino 5V
GND → Arduino GND
OUT1 → A3 (left)
OUT2 → A4 (center)
OUT3 → A5 (right)
```
