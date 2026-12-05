# How to Make, Wire & Calibrate Project GIZMO

## 1. Design & 3D Print Parts in Tinkercad
- Create the rover base, front Ackermann steering knuckles and tie-rod, treaded wheels, and angled screen/camera mount.
- Print using biodegradable PLA filament (`0.2mm` layer height, `35%` infill).

## 2. Mechanical Assembly Tips (So It Picks Up Objects Cleanly)
- **Center Servos Before Attaching Arms:** First set every servo to `90°`, then attach the plastic/metal servo horn straight so it has equal movement left/right and up/down.
- **Add Rubber Grip to Claw:** Stick a thin strip of rubber band or foam tape inside the robotic gripper jaws so smooth bottles and cubes never slip out.
- **Keep Arm Lightweight:** Mount the `PCA9685` driver and battery near the center/back of the chassis so the rover does not tip forward when the arm reaches out.

## 3. Wire Dual Power Separately
- **Power Bank (5V/3A) ->** Raspberry Pi + Touchscreen.
- **Drone Li-Po Battery ->** Motor Driver (for rear DC gear motors) and a 5V–6V step-down UBEC regulator -> `PCA9685` Servo Driver (for steering + arm servos).
- **Common Ground (`GND`) ->** Connect one ground wire between Raspberry Pi, Motor Driver, and `PCA9685`.

## 4. Setup Software on Raspberry Pi
1. Enable **I2C** and **Camera** in `sudo raspi-config`.
2. Install packages:
   ```bash
   pip install -r software/requirements.txt
   ```
3. Optional Gemini API key (for live cloud chat):
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```
4. Start the web app (`GIZMO_SIMULATION=false` on Raspberry Pi, or leave `true` on laptop):
   ```bash
   python software/app.py
   ```

## 5. How to Calibrate Using the Built-In Web Panel (No Code Editing Needed!)
1. Open `http://127.0.0.1:5000` in your browser.
2. Click the **`Calibrate`** button on the top-right to open the side calibration drawer.
3. Move the sliders slowly (`1°–5°` at a time) while watching the rover:
   - **Front Steering (`Ch 0`):** Find exact `Left`, `Center` (straight), and `Right` angles without hitting the frame.
   - **Arm Base (`Ch 1`), Shoulder (`Ch 2`), Elbow (`Ch 3`), Gripper (`Ch 4`):** Find the exact `Reach Down` angles where the claw sits right around the object on the table, the `Gripper Close` angle that holds firmly without straining the servo, and the `Lift Up` angles.
4. Click **`Save Calibration`**. Everything is automatically saved into `software/calibration.json` and used immediately by the pickup button!
