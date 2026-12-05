# How to Make Project GIZMO (Complete Guide)

## 1. Design & 3D Print Parts in Tinkercad
- Create the rover base, front Ackermann steering knuckles and tie-rod, treaded wheels, and angled screen/camera mount.
- Print them using biodegradable PLA filament (`0.2mm` layer height, `35%` infill).

## 2. Prepare the Robotic Arm & Steering Servo
- Rewire the salvaged school robotic arm servos (Channels `1–4`) and connect the front `MG996R 180°` steering servo (Channel `0`) to a `PCA9685` 16-channel servo driver.
- Set safe angle limits inside `software/main_controller.py`.

## 3. Wire Dual Power Separately
- **Power Bank (5V/3A) ->** Raspberry Pi + Touchscreen.
- **Drone Li-Po Battery ->** Motor Driver (for rear DC gear motors) and a 5V–6V step-down regulator -> `PCA9685` Servo Driver (for steering + arm servos).
- **Common Ground (`GND`) ->** Connect one ground wire between Raspberry Pi, Motor Driver, and `PCA9685`.

## 4. Add Offline YOLO Vision AI (No Internet Needed)
- Install the libraries on your Raspberry Pi:
  ```bash
  pip install -r software/requirements.txt
  ```
- Copy `software/vision_tracker.py` to your Raspberry Pi. When run for the first time (`simulation=False`), `ultralytics` automatically downloads `yolov8n.pt` (YOLOv8-Nano) once and saves it locally on your SD card.
- After that, `vision_tracker.py` detects objects (`bottle`, `cup`, `cell phone`, etc.) 100% offline in `<100ms` and calculates the horizontal offset (`x_offset_norm`) so the front servo steers directly toward the object.

## 5. Add Gemini API for Voice & Smart Conversation
- Get a free API key from **Google AI Studio** (`aistudio.google.com`).
- Set your API key on the Raspberry Pi terminal before starting the code (never hardcode it in GitHub):
  ```bash
  export GEMINI_API_KEY="your_api_key_here"
  ```
- Copy `software/gemini_assistant.py` — it sends the user's spoken/typed command to `gemini-2.5-flash` and returns both a friendly spoken reply and structured JSON (`action: "pickup"`, `target: "bottle"`). If Wi-Fi drops, it automatically falls back to an offline keyword parser.

## 6. Launch the Animated Face UI & Test
- Open `software/ui/index.html` full-screen on the touchscreen display.
- Test steering, object detection, and arm pickup on a mini tabletop track before the 2027 exhibition.
