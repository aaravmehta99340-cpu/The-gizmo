# Project GIZMO — Wiring & Setup Guide (v9 Fixed)

## Architecture Overview
- **Brain & Vision:** Raspberry Pi (or Windows/Linux laptop for testing) running Flask, YOLOv8 (`yolov8n.pt`), and Google Gemini (`gemini-2.5-flash`).
- **Drive & Steering:** Rear DC motors via motor driver + front Ackermann steering servo.
- **Retrieval Arm:** Multi-servo robotic arm + gripper with reach check (`<= 24.0 cm` direct reach; auto-advances if farther).
- **Servo Calibration:** Saved to `software/calibration.json` and optionally streamed over USB Serial (`SERVO_SERIAL_PORT` in `.env`) to `firmware/gizmo_servo_calibrator.ino`.
- **Audio (Speaker & Mic):**
  - On laptop: uses built-in microphone and speakers via Chrome/Edge.
  - On Raspberry Pi: connect a USB microphone (or USB audio dongle) to any USB port and a 3.5 mm / USB / Bluetooth speaker.

## Running on Laptop / Raspberry Pi
1. Open terminal in `Project-GIZMO/software`.
2. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY`.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the app: `python app.py`
5. Open **`http://127.0.0.1:5000`** in Chrome or Edge.
