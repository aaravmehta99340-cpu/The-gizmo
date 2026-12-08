# 🔌 Project GIZMO — Complete Hardware & GPIO Wiring Manual

> **Read this entire wiring guide before connecting any battery.**  
> Incorrect power or missing common ground connections can damage your Raspberry Pi or cause servo jitter.

![System Architecture and Power Rails](../assets/gizmo_architecture_wiring.png)

---

## 1. Golden Safety Rules (Must Read First)

1. **Dual-Power Isolation:**
   - **Rail A (Logic):** Power the Raspberry Pi **only** from the **5V / 3A USB Power Bank**.
   - **Rail B (Motors & Servos):** Power the L298N motor driver directly from the **3S Drone Battery (11.1V)** and power all servo motors from a **5V–6V (5A) UBEC step-down regulator** connected to the drone battery.
   - **NEVER** connect servo red (`+5V`) wires to the Raspberry Pi 5V pin or Arduino 5V pin—4 servos drawing stall current will brown-out and reboot the Pi.
2. **Mandatory Common Ground (`GND`):**
   - Even though Rail A and Rail B have separate positive (`+`) supplies, **all Grounds (`-`) MUST be tied together** on a shared GND rail:
     - Raspberry Pi `Pin 6` (`GND`)
     - Arduino `GND`
     - L298N `GND`
     - UBEC Output `GND`
     - 3S Drone Battery Negative (`-`)
3. **3.3V GPIO Protection:**
   - Raspberry Pi GPIO pins operate at **3.3V logic**. Never feed 5V signals into a Raspberry Pi GPIO input pin without a voltage divider.

---

## 2. Raspberry Pi 40-Pin GPIO Wiring Table (L298N Motor Driver)

![Raspberry Pi GPIO Pinout](../assets/gizmo_gpio_pinout.png)

Connect the Raspberry Pi GPIO header to the **L298N Dual H-Bridge Motor Driver** using Female-to-Female jumper wires:

| Raspberry Pi Physical Pin | BCM GPIO Name | Signal Role | Connect To (L298N / Bus) | Function |
| :---: | :---: | :--- | :--- | :--- |
| **Pin 6** | `GND` | Ground | **L298N `GND` + Common GND Bus** | Shared reference ground (Mandatory) |
| **Pin 11** | `GPIO 17` | Digital Out | **L298N `IN1`** | Rear Left Motor — Forward direction |
| **Pin 13** | `GPIO 27` | Digital Out | **L298N `IN2`** | Rear Left Motor — Reverse direction |
| **Pin 15** | `GPIO 22` | Digital Out | **L298N `IN3`** | Rear Right Motor — Forward direction |
| **Pin 16** | `GPIO 23` | Digital Out | **L298N `IN4`** | Rear Right Motor — Reverse direction |
| **Pin 12** | `GPIO 18 (PWM0)` | Hardware PWM | **L298N `ENA`** *(Remove jumper cap)* | Rear Left Motor speed control (`0–100%`) |
| **Pin 33** | `GPIO 13 (PWM1)` | Hardware PWM | **L298N `ENB`** *(Remove jumper cap)* | Rear Right Motor speed control (`0–100%`) |
| **Pin 14** | `GND` | Ground | **Arduino `GND` / UBEC `GND`** | Secondary ground tie point |

### L298N Power & Motor Terminals

| L298N Terminal | Wire Connection | Notes |
| :--- | :--- | :--- |
| **`+12V` (VMS)** | 3S Drone Battery Positive (`+11.1V`) | Powers the rear DC gear motors |
| **`GND`** | Drone Battery Negative (`-`) + Pi `Pin 6` | Common ground junction |
| **`+5V` (5V Enable)** | Leave **unconnected** (keep 5V regulator jumper ON) | Internal L298N logic supply only; do not feed back into Pi |
| **`OUT1` & `OUT2`** | Rear Left DC Motor terminals | Swap `OUT1`/`OUT2` if forward spins backward |
| **`OUT3` & `OUT4`** | Rear Right DC Motor terminals | Swap `OUT3`/`OUT4` if forward spins backward |

---

## 3. Servo Motor Wiring (Arduino PWM Co-Processor)

GIZMO uses an **Arduino Uno / Nano** connected via USB to the Raspberry Pi (`firmware/gizmo_servo_calibrator.ino`) so all servos receive rock-solid hardware PWM pulses without Linux timing jitter.

| Servo Function | Signal Wire (Orange/White) | Power Wire (Red `+V`) | Ground Wire (Brown/Black) | Serial Command | Default Center |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Front Ackermann Steering** | **Arduino `D3` (PWM)** | 5V–6V UBEC `+V` | Common GND Bus | `S<0-180>` | `90°` (`S90`) |
| **Robotic Arm — Base** | **Arduino `D5` (PWM)** | 5V–6V UBEC `+V` | Common GND Bus | `B<0-180>` | `90°` (`B90`) |
| **Robotic Arm — Elbow** | **Arduino `D6` (PWM)** | 5V–6V UBEC `+V` | Common GND Bus | `E<0-180>` | `90°` (`E90`) |
| **Robotic Arm — Gripper Claw** | **Arduino `D9` (PWM)** | 5V–6V UBEC `+V` | Common GND Bus | `G<0-180>` | `60°` (`G60`) |
| **Optional Wrist / Camera Tilt** | **Arduino `D10` (PWM)** | 5V–6V UBEC `+V` | Common GND Bus | *(Expandable)* | `90°` |

> **USB Link:** Connect the Arduino USB cable to any USB port on the Raspberry Pi (or Windows laptop). GIZMO automatically detects `COMx` (Windows) or `/dev/ttyUSB0` / `/dev/ttyACM0` (Raspberry Pi) at `115200` baud when `SERIAL_PORT=AUTO` is set in `.env`.

---

## 4. Speaker, Microphone, Camera & Display Ports

Audio, camera, and display peripherals connect to the Raspberry Pi's dedicated multimedia ports rather than raw GPIO pins:

| Peripheral | Raspberry Pi Port | Windows Laptop Testing | `.env` Configuration Key |
| :--- | :--- | :--- | :--- |
| **Microphone (`"Hey Gizmo"`)** | **USB Port** (USB Mini Mic or USB Sound Card Mic-In) | Built-in Laptop Mic or USB Mic | `MIC_PORT=USB_MIC_DEFAULT` |
| **Speaker (Cute Voice & Chirps)** | **3.5mm Audio Jack** *(via PAM8403 mini amp)* or **USB Speaker** | Built-in Laptop Speakers / Headphones | `SPEAKER_PORT=3.5MM_JACK_OR_USB_SPEAKER` |
| **YOLOv8 Vision Camera** | **USB 3.0 / USB 2.0 Port** (Index `0`) | Built-in Webcam (`cv2.VideoCapture(0)`) | *(Auto-selected as Camera `0`)* |
| **EMO Face Screen** | **HDMI Port** (or DSI Ribbon Port) | Browser Window (`http://localhost:5000`) | *(Full-screen Chromium Kiosk)* |
| **Arduino Servo Board** | **USB Port** (`/dev/ttyACM0` or `/dev/ttyUSB0`) | USB Port (`COM3`, `COM4`, etc.) | `SERIAL_PORT=AUTO` |

### Raspberry Pi Audio Troubleshooting (If Sound Doesn't Play)
1. Run `aplay -l` and `arecord -l` in the Raspberry Pi terminal to confirm your USB mic and speaker are detected.
2. Run `sudo raspi-config` → **System Options** → **Audio** and select **Headphones (3.5mm)** or **USB Audio**.
3. Open `http://localhost:5000` in Chromium, click **🎙️ Audio & Ports**, select your active mic and speaker from the dropdowns, and click **Test Cute Voice**.

---

## 5. Step-by-Step Power-Up & Power-Down Sequence

### Safe Power-Up Order
1. **Inspect Grounds:** Confirm Common GND connects Pi `Pin 6`, Arduino `GND`, L298N `GND`, and UBEC `GND`.
2. **Connect Logic Power First:** Plug the **USB Power Bank** into the Raspberry Pi. Wait ~25 seconds for Linux and Flask (`python app.py`) to boot.
3. **Connect Motor/Servo Power Second:** Switch ON the **3S Drone Battery** feeding the L298N and 5V/6V UBEC.
4. **Center Servos:** Tap **⚙️ Calibrate** → **Center All** on the dashboard before mounting the robotic arm horns so nothing binds mechanically.

### Safe Power-Down Order
1. Switch OFF the **3S Drone Battery** (cuts motor & servo power first).
2. Run `sudo shutdown -h now` on the Raspberry Pi (or press `Ctrl + C` in terminal) and wait for the green activity LED to stop blinking before unplugging the USB Power Bank.
