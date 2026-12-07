# How to Build & Deploy Project GIZMO

## Step 1: Hardware Assembly & Wiring
Follow the complete pin-by-pin instructions in **[`WIRING_README.md`](../WIRING_README.md)**:
1. Assemble the 4-wheel chassis with front Ackermann steering (`MG996R` on PCA9685 `Ch 0`) and rear 12V DC gear motors (`L298N`).
2. Mount the 4-DOF robotic arm (`Ch 1` Base, `Ch 2` Shoulder, `Ch 3` Elbow, `Ch 4` Gripper).
3. Wire the Dual-Isolated Power System (5V Power Bank for Pi + Screen; Drone Li-Po + 5V/5A UBEC for Motors/Servos) with a **Common GND**.

## Step 2: Raspberry Pi OS Setup
1. Flash **Raspberry Pi OS (64-bit Desktop)** onto a 32GB microSD card using **Raspberry Pi Imager**.
2. Boot the Pi, open **Terminal (`>_`)**, and enable I2C + Camera:
   ```bash
   sudo raspi-config
   # Interface Options -> I2C -> Enable
   # Interface Options -> Camera -> Enable
   ```
3. Install software dependencies:
   ```bash
   cd ~/Project-GIZMO/software
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install adafruit-circuitpython-servokit RPi.GPIO
   ```
4. Configure `.env`:
   ```bash
   cp .env.example .env
   nano .env
   # Set GIZMO_SIMULATION=false and GEMINI_API_KEY=your_key
   ```

## Step 3: Calibrate & Run
1. Run `python app.py`.
2. Open Chromium at `http://127.0.0.1:5000`.
3. Click **`Calibrate`** (top-right), adjust the steering and arm sliders to match your physical servo horns, set **`Min Reach (cm)`** and **`Max Reach (cm)`**, and click **`Save Calibration`**.
4. Press **`F11`** for full-screen mode and toggle **`Hey Gizmo: ON`** for hands-free voice control!
