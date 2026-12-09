# Project GIZMO — AI Retrieval Rover (v10)

Idea by Aarav Mehta.

## What's Fixed & Added in v10
- **Real Raspberry Pi Motor & Servo Support + Pinout:** Wired L298N rear DC motor control (`BCM GPIO 17, 27, 22, 23, 12, 13` / Physical Pins `11, 13, 15, 16, 32, 33`) and PCA9685 I2C servo channels (`0-4` on `0x40`, Pi `SDA=GPIO2`, `SCL=GPIO3`) in `software/hardware.py`, while keeping full PC simulation and Arduino USB Serial calibrator support (`D3, D5, D6, D9, D10`).
- **Thread-Safe Vision & Clean Detection State:** Added a thread lock around OpenCV `VideoCapture`, removed the stuck fake `"bottle"` standby detection, and ensured `latest_detections` clears properly when objects leave the frame or camera turns off.
- **Safer Voice/Text Action Parsing:** Switched `detect_action` / `detect_emotion` to word-boundary regex matching (fixing false triggers like `"alright"` -> `right` or `"feedback"` -> `backward`), prioritized `"stop"` first, ignored negated phrases, and added an offline `"stop"` fallback reply.
- **Voice, Camera & Calibration UI Fixes:** Fixed Push-to-Talk vs. `"Hey Gizmo"` wake-word overlap, speech-cancellation races, MJPEG/snapshot fallback timer cleanup, added `try/catch` error handling, added live dashboard telemetry polling, and added the `Arm Shoulder` calibration slider + live pinout display.
- **Safer Arduino Firmware:** Validated serial angle digits before calling `.toInt()` (so malformed commands won't slam servos to `0°`), shortened serial timeout to `50 ms`, and added `2.0 s` DTR-reset settle time on serial connect.

## Pinout Quick Reference
See [docs/WIRING_README.md](docs/WIRING_README.md) and [hardware/pinout_map.json](hardware/pinout_map.json) for full wiring diagrams and tables:
- **Raspberry Pi -> L298N (BCM / Physical):** `IN1=GPIO17 (Pin 11)`, `IN2=GPIO27 (Pin 13)`, `IN3=GPIO22 (Pin 15)`, `IN4=GPIO23 (Pin 16)`, `ENA=GPIO12 (Pin 32)`, `ENB=GPIO13 (Pin 33)`, `GND=Pin 9`
- **Raspberry Pi -> PCA9685 (`0x40`):** `VCC=Pin 1 (3.3V)`, `SDA=GPIO2 (Pin 3)`, `SCL=GPIO3 (Pin 5)`, `GND=Pin 6` | Channels: `0` Steering, `1` Arm Base, `2` Arm Shoulder, `3` Arm Elbow, `4` Gripper
- **Arduino Serial Calibrator (`115200` baud):** `Pin 3` Steering (`S`), `Pin 5` Base (`B`), `Pin 6` Elbow (`E`), `Pin 9` Gripper (`G`), `Pin 10` Shoulder (`H`)

## Quick Start (Windows / Linux / Raspberry Pi)
1. Extract the ZIP to a fresh folder and open a terminal in `Project-GIZMO/software`.
2. Copy `.env.example` to `.env` and set your `GEMINI_API_KEY` (optional — offline fallback works without it).
3. Install packages: `pip install -r requirements.txt` (on Raspberry Pi, uncomment the Pi hardware packages in `requirements.txt` and enable I2C).
4. Run the server: `python app.py`
5. Open **`http://127.0.0.1:5000`** in Chrome or Edge (do **not** double-click `index.html` directly, or the camera feed and microphone will not work).
