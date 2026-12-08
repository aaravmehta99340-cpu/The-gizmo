# ⚙️ Software Setup, Wake-Word & Servo Calibration Guide

## 1. Environment Variables (`software/.env`)

Copy `software/.env.example` to `software/.env` and configure your keys and ports:

```env
GEMINI_API_KEY=your_gemini_api_key_here
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# Hardware & Audio Port Configuration
MIC_PORT=USB_MIC_DEFAULT
SPEAKER_PORT=3.5MM_JACK_OR_USB_SPEAKER
SERIAL_PORT=AUTO
SERIAL_BAUD=115200
```

---

## 2. Using `"Hey Gizmo"` Wake-Word & Cute Voice

1. **Always use `http://localhost:5000` in Google Chrome / Chromium:**
   - Browsers block microphone access on insecure non-localhost IP addresses (`http://192.168.x.x`). Opening `http://localhost:5000` grants full Web Speech API permissions.
2. **Arm the Wake-Word Listener Once:**
   - Click directly on **GIZMO's glowing cyan face** or click the **`Mic Standby — Click here to enable "Hey Gizmo"`** pill below the face.
   - The indicator turns green (`Listening for "Hey Gizmo"...`).
3. **Speak Commands Naturally (English or Hinglish):**
   - *"Hey Gizmo, grab the bottle"* → Checks YOLOv8 distance, drives forward if `> 24.0 cm`, extends arm, closes gripper, and replies in a cute EMO voice.
   - *"Hey Gizmo, move forward"* / *"Hey Gizmo, turn left"* / *"Hey Gizmo, stop"* → Controls rear motors and Ackermann steering.
   - *"Hey Gizmo, you are so smart and cute"* → Triggers EMO happy curved eyes (`MOOD: HAPPY`) and joyful chirp.

---

## 3. Dashboard Controls Overview

| Button | What It Opens | Key Actions |
| :--- | :--- | :--- |
| **📷 Camera** | Live YOLOv8 Vision Modal *(Hidden by default)* | Toggles webcam on/off, displays bounding boxes & distance in `cm`, and triggers **Smart Grab**. |
| **⚙️ Calibrate** | Servo Calibrator Modal | Live sliders (`0°–180°`) for Steering (`S`), Arm Base (`B`), Arm Elbow (`E`), and Gripper (`G`), plus **Center All** and **Save Offsets** (`servo_calibration.json`). |
| **🕹️ Drive & Arm** | Manual D-Pad & Gripper Modal | Forward, Reverse, Left, Right, Stop, and Smart Grab controls. |
| **🎙️ Audio & Ports** | Speaker, Mic & Serial Port Panel | Lists browser audio inputs/outputs, displays Arduino serial connection status, and lets you test GIZMO's cute voice. |
| **🔊 Cute Voice: ON/OFF** | Voice Pitch Toggle | Switches between cute high-pitch EMO voice (`pitch 1.52`) and standard voice (`pitch 1.0`). |

---

## 4. Flashing the Arduino Servo Calibrator

1. Open `firmware/gizmo_servo_calibrator.ino` in the **Arduino IDE**.
2. Select your board (**Arduino Uno** or **Arduino Nano**) and USB **Port**.
3. Click **Upload**.
4. Open Serial Monitor at **`115200` baud** (optional) to test manual commands:
   - `S90` → Center Front Ackermann Steering
   - `B90` → Center Arm Base
   - `E90` → Center Arm Elbow
   - `G60` → Open Gripper / `G35` → Close Gripper
   - `C` → Center all servos simultaneously
