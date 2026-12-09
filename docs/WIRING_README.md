# Project GIZMO — Wiring & Pinout Guide (v10)

> **Golden Rule (Power Safety):**
> Keep **2 separate power rails** with a **Common Ground (`GND`)** so high-current DC motors and servos never brown-out the Raspberry Pi:
> 1. **Rail A (5V / 3A Power Bank):** Raspberry Pi + Touchscreen + USB Webcam/Mic.
> 2. **Rail B (3S 11.1V Li-Po Battery):** `L298N` DC Motors (`+12V`) + `5V/5A UBEC` -> `PCA9685` / Servos (`V+`).
> 3. **Common Ground:** Connect Pi `GND`, `L298N GND`, and `PCA9685 GND` together.

---

## 1. Raspberry Pi 40-Pin GPIO Master Pinout (Drive + Servos)

These exact pins are wired in `software/hardware.py` and `hardware/pinout_map.json`:

### A. L298N Dual H-Bridge Motor Driver (Rear DC Motors)
> Remove the **`ENA`** and **`ENB`** jumpers on the L298N so the Raspberry Pi controls speed via PWM. Leave the **`5V-EN`** jumper installed when powering from 11.1V Li-Po.

| L298N Pin | Pi Physical Pin | Pi BCM GPIO | Function |
| :---: | :---: | :--- | :--- |
| **`IN1`** | **Pin 11** | `GPIO 17` | Left Motor Forward |
| **`IN2`** | **Pin 13** | `GPIO 27` | Left Motor Backward |
| **`IN3`** | **Pin 15** | `GPIO 22` | Right Motor Forward |
| **`IN4`** | **Pin 16** | `GPIO 23` | Right Motor Backward |
| **`ENA`** | **Pin 32** | `GPIO 12 (PWM0)` | Left Motor Speed PWM |
| **`ENB`** | **Pin 33** | `GPIO 13 (PWM1)` | Right Motor Speed PWM |
| **`GND`** | **Pin 9** | `GND` | Common Ground with Li-Po `-` |

- **`OUT1` & `OUT2`** -> Rear Left 12V DC Motor
- **`OUT3` & `OUT4`** -> Rear Right 12V DC Motor *(swap the two wires if a motor spins backward)*

### B. PCA9685 16-Channel I2C Servo Driver (`0x40`)
| PCA9685 Side Pin | Pi Physical Pin | Pi BCM GPIO | Notes |
| :---: | :---: | :--- | :--- |
| **`VCC`** | **Pin 1** | `3.3V` | Logic power only — do **not** connect 5V here |
| **`SDA`** | **Pin 3** | `GPIO 2 (SDA)` | I2C Data |
| **`SCL`** | **Pin 5** | `GPIO 3 (SCL)` | I2C Clock |
| **`GND`** | **Pin 6** | `GND` | Common Ground |

| PCA9685 Channel | Servo Role | Serial Command |
| :---: | :--- | :---: |
| **`Channel 0`** | Front Ackermann Steering | `S<angle>` |
| **`Channel 1`** | Robotic Arm Base | `B<angle>` |
| **`Channel 2`** | Robotic Arm Shoulder | `H<angle>` |
| **`Channel 3`** | Robotic Arm Elbow | `E<angle>` |
| **`Channel 4`** | Gripper Claw | `G<angle>` |

*(Servo power comes from the external **5V/5A UBEC** connected to the PCA9685 green `V+` / `GND` screw terminal — never from the Raspberry Pi!)*

---

## 2. Optional Arduino USB Serial Servo Calibrator (`firmware/gizmo_servo_calibrator.ino`)

If you connect an **Arduino Uno / Nano** over USB (`SERVO_SERIAL_PORT=COM3` or `/dev/ttyUSB0` in `.env`) to calibrate or test servos directly from a laptop or Pi:

| Servo Role | Arduino Digital Pin | Serial Command (`115200` baud) |
| :--- | :---: | :---: |
| **Front Steering** | **`Pin 3`** | `S<0-180>` (e.g. `S90`) |
| **Arm Base** | **`Pin 5`** | `B<0-180>` (e.g. `B90`) |
| **Arm Elbow** | **`Pin 6`** | `E<0-180>` (e.g. `E90`) |
| **Gripper Claw** | **`Pin 9`** | `G<0-180>` (e.g. `G60`) |
| **Arm Shoulder** *(optional)* | **`Pin 10`** | `H<0-180>` (e.g. `H90`) |

> Note: Power the servos from an external 5V/5A UBEC (with Arduino `GND` tied to UBEC `GND`), not from the Arduino 5V pin.

---

## 3. Quick Start (Windows / Linux / Raspberry Pi)
1. Open a terminal in `Project-GIZMO/software`.
2. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY` (optional — offline fallback works without it).
3. Install dependencies:
   - PC / Laptop (simulation or Arduino USB): `pip install -r requirements.txt`
   - Raspberry Pi (real motors + servos): uncomment `RPi.GPIO` and `adafruit-circuitpython-servokit` in `requirements.txt`, enable I2C via `sudo raspi-config`, then run `pip install -r requirements.txt`.
4. Start the server: `python app.py`
5. Open **`http://127.0.0.1:5000`** in Chrome or Edge.
