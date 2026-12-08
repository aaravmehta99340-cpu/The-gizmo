# Project GIZMO — Wiring & Setup Guide (v8 Fixed)

## Architecture Overview
- **Brain & Vision:** Raspberry Pi (or Windows/Linux laptop for simulation & dashboard testing) running Flask, YOLOv8 (`yolov8n.pt`), and Google Gemini (`gemini-2.5-flash`).
- **Drive & Steering:** Rear DC motors via motor driver + front Ackermann steering servo.
- **Retrieval Arm:** Multi-servo robotic arm + gripper with reach check (`<= 24.0 cm` direct reach; advances forward if farther).
- **Power:** Dual-rail setup (USB power bank for logic/display + high-discharge battery pack for motors/servos with common ground).

## Running on PC / Laptop
1. Open terminal in `Project-GIZMO/software`.
2. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY`.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the app: `python app.py`
5. Open `http://127.0.0.1:5000` in your browser.
