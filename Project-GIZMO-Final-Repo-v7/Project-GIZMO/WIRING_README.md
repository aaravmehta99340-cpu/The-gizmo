# Project GIZMO — Complete Step-by-Step Hardware & Wiring Guide

> **Golden Rule (Sabse Zaroori Baat):**
> Project GIZMO mein **2 alag power rails** hain taaki jab DC motors ya servos load lein, toh Raspberry Pi restart ya brownout na ho:
> 1. **Rail A (5V Power Bank):** Sirf Raspberry Pi + Touchscreen + Camera/Mic ke liye.
> 2. **Rail B (Drone Li-Po Battery):** Sirf `L298N` DC Motors + `5V/5A UBEC` -> `PCA9685` Servos ke liye.
> 3. **Common Ground (`GND`):** Dono rails ke Ground (`-`) wires ek saath jude hone chahiye.

---

## 1. Complete Components Checklist

| # | Component | Exact Model / Spec | Qty | Kaam (Role) |
| :--- | :--- | :--- | :---: | :--- |
| 1 | **Main Computer** | Raspberry Pi 4 Model B (4GB RAM) ya Pi 3B+ | 1 | Linux OS, Offline YOLOv8, Gemini AI, Web UI |
| 2 | **Servo Driver** | PCA9685 16-Channel 12-bit PWM I2C Board | 1 | 5 servos ko sirf 2 I2C pins se control karta hai |
| 3 | **Motor Driver** | L298N Dual H-Bridge Motor Driver Module | 1 | Peeche ke 2 DC gear motors ko aage/peeche chalata hai |
| 4 | **Steering Servo** | MG996R Metal Gear Servo (180 deg) | 1 | Front Ackermann wheels ko left/right modne ke liye |
| 5 | **Arm Servos** | MG996R (Base, Shoulder, Elbow) + SG90/MG90S (Gripper) | 4 | 4-DOF robotic arm aur object pakadne ke liye |
| 6 | **Drive Motors** | 12V DC Geared Motors (200-300 RPM) + Wheels | 2 | Rear-wheel drive movement ke liye |
| 7 | **Compute Power** | 5V / 3A Power Bank (10,000 mAh+) | 1 | Raspberry Pi aur Touchscreen ko clean power dene ke liye |
| 8 | **Actuator Power** | 3S (11.1V) Drone Li-Po Battery + XT60 Connector | 1 | Motors aur UBEC ko high current dene ke liye |
| 9 | **Voltage Regulator** | 5V-6V / 5A External UBEC (Buck Converter) | 1 | Li-Po ke 11.1V ko safe 5V-6V bana kar `PCA9685` ko deta hai |
| 10 | **Touchscreen** | 5-inch ya 7-inch HDMI + USB Capacitive Touchscreen | 1 | GIZMO ka animated face UI aur calibration panel dikhane ke liye |
| 11 | **Camera & Mic** | USB Webcam (720p/1080p) + Built-in/USB Mic + Mini Speaker | 1 | Offline YOLO vision + "Hey Gizmo" voice wake-word ke liye |
| 12 | **Wires & Switch** | Female-to-Female & Male-to-Female Jumper Wires, Main Toggle Switch | 1 set | Bina soldering clean connections aur safe power cut ke liye |

---

## 2. Raspberry Pi 40-Pin GPIO Master Pinout Map

Raspberry Pi ke board par 2 rows mein **40 pins** hote hain (odd numbers `1, 3, 5...` andar ki taraf, even numbers `2, 4, 6...` board ke outer edge ki taraf):

| Pi Physical Pin | BCM GPIO Name | Wire Destination | Signal / Function |
| :---: | :--- | :--- | :--- |
| **Pin 1** | `3.3V Power` | `PCA9685` -> **`VCC`** | PCA9685 logic chip ko 3.3V power deta hai *(5V mat lagana)* |
| **Pin 3** | `GPIO 2 (SDA)` | `PCA9685` -> **`SDA`** | I2C Data line (saare 5 servos ke angles bhejta hai) |
| **Pin 5** | `GPIO 3 (SCL)` | `PCA9685` -> **`SCL`** | I2C Clock line |
| **Pin 6** | `GND` | `PCA9685` -> **`GND`** | Common Ground link #1 |
| **Pin 9** | `GND` | `L298N` -> **`GND`** | Common Ground link #2 *(L298N aur Pi ka ground jodne ke liye)* |
| **Pin 11** | `GPIO 17` | `L298N` -> **`IN1`** | Left Motor Forward direction signal |
| **Pin 13** | `GPIO 27` | `L298N` -> **`IN2`** | Left Motor Backward direction signal |
| **Pin 15** | `GPIO 22` | `L298N` -> **`IN3`** | Right Motor Forward direction signal |
| **Pin 16** | `GPIO 23` | `L298N` -> **`IN4`** | Right Motor Backward direction signal |
| **Pin 32** | `GPIO 12 (PWM0)` | `L298N` -> **`ENA`** *(jumper hata kar)* | Left Motor Speed PWM control |
| **Pin 33** | `GPIO 13 (PWM1)` | `L298N` -> **`ENB`** *(jumper hata kar)* | Right Motor Speed PWM control |

---

## 3. PCA9685 Servo Driver Wiring (Control + Power + 5 Servos)

### A. Control Wires (Raspberry Pi -> PCA9685 Side Header)
4 **Female-to-Female** jumper wires lagao:
- Pi **Pin 1 (`3.3V`)** ---> `PCA9685` **`VCC`**
- Pi **Pin 3 (`GPIO 2`)** ---> `PCA9685` **`SDA`**
- Pi **Pin 5 (`GPIO 3`)** ---> `PCA9685` **`SCL`**
- Pi **Pin 6 (`GND`)** ---> `PCA9685` **`GND`**

### B. Servo Power Wires (Drone Li-Po -> UBEC -> PCA9685 Green Terminal)
> **WARNING:** Raspberry Pi se servos ko power kabhi mat dena!
1. Drone Li-Po battery ke `+` (Red) aur `-` (Black) wires ko main power switch ke through **5V/5A UBEC ke Input** mein jodo.
2. UBEC ke **Output `+` (Red)** wire ko `PCA9685` ke upar wale green screw terminal **`V+`** mein kaso.
3. UBEC ke **Output `-` (Black)** wire ko `PCA9685` ke green screw terminal **`GND`** mein kaso.

### C. All 5 Servos Channel Mapping (`PCA9685` Top Pins)
Har servo ke 3-pin connector ko neeche diye gaye channel par lagao. **Wire color orientation zaroor check karo:**
- **Bottom Pin (`GND`):** Brown ya Black wire
- **Middle Pin (`V+`):** Red wire
- **Top Pin (`PWM`):** Orange ya Yellow wire

| PCA9685 Channel | Servo Role | Recommended Servo | Notes |
| :---: | :--- | :--- | :--- |
| **`Channel 0`** | **Front Ackermann Steering** | `MG996R` | Center = `90°`, Left = `55°`, Right = `125°` (`calibration.json` se adjust hoga) |
| **`Channel 1`** | **Robotic Arm Base (Yaw)** | `MG996R` | Arm ko left/right ghumane ke liye |
| **`Channel 2`** | **Robotic Arm Shoulder (Lift)** | `MG996R` | Arm ko upar/neeche uthane ke liye |
| **`Channel 3`** | **Robotic Arm Elbow (Reach)** | `MG996R` | Arm ko aage object tak badhane ke liye |
| **`Channel 4`** | **Gripper Claw (Open/Close)** | `SG90` / `MG90S` | Bottle/object ko pakadne aur chhodne ke liye |

---

## 4. L298N Motor Driver Wiring (Rear DC Motors + Power)

1. **Jumpers Check:**
   - **`5V-EN` Jumper:** **LAGA REHNE DO** (kyunki input 11.1V Li-Po hai, yeh L298N ke internal 5V logic regulator ko on rakhta hai).
   - **`ENA` aur `ENB` Jumpers:** **DONO HATA DO** taaki Raspberry Pi PWM se motors ki speed smooth control kar sake.
2. **Power Terminal (3-pin blue screw block):**
   - **`+12V` (VMS):** Drone Li-Po battery ka **`+` (Red)** wire.
   - **`GND`:** Drone Li-Po battery ka **`-` (Black)** wire **AUR** Raspberry Pi **Pin 9 (`GND`)** se aane wala ek jumper wire *(dono ek hi GND screw mein tight karo)*.
   - **`+5V`:** Khali chhod do (Raspberry Pi ko yahan se power mat dena).
3. **Signal Pins (6 Female-to-Female jumper wires from Pi):**
   - `ENA` <--- Pi **Pin 32 (`GPIO 12`)**
   - `IN1` <--- Pi **Pin 11 (`GPIO 17`)**
   - `IN2` <--- Pi **Pin 13 (`GPIO 27`)**
   - `IN3` <--- Pi **Pin 15 (`GPIO 22`)**
   - `IN4` <--- Pi **Pin 16 (`GPIO 23`)**
   - `ENB` <--- Pi **Pin 33 (`GPIO 13`)**
4. **Motor Outputs (Side green screw terminals):**
   - **`OUT1` & `OUT2`:** Rear **Left** 12V DC Gear Motor ke 2 wires.
   - **`OUT3` & `OUT4`:** Rear **Right** 12V DC Gear Motor ke 2 wires.
   *(Note: Agar test karte waqt koi motor aage ki jagah peeche ghume, toh bas uske `OUT` ke 2 wires aapas mein palat dena!)*

---

## 5. Touchscreen, Camera, Mic & Speaker Connections

| Peripheral | Raspberry Pi Port | Power Source | Notes |
| :--- | :--- | :--- | :--- |
| **Touchscreen Display (Video)** | `Micro-HDMI 0` (USB-C ke paas wala port) | - | Standard HDMI-to-Micro-HDMI cable |
| **Touchscreen (Touch + Power)** | `USB-A Port 1` | Pi USB / 5V Power Bank | Agar 7-inch screen hai toh uske `5V IN` ko seedha Power Bank se power do |
| **USB Webcam** | `USB-A Port 2` | Pi USB | Rover ke front chassis par thoda neeche tilt karke lagao taaki floor ke objects dikhein |
| **USB Mic + Mini Speaker** | `USB-A Port 3` & `3.5mm Audio Jack` | Pi USB | **"Hey Gizmo"** wake-word aur cute neural voice sunne/bolne ke liye |
| **Raspberry Pi Power** | `USB-C Power Port` | **5V / 3A Power Bank** | Motors wali battery se bilkul alag |

---

## 6. Power-On Safety Checklist (Battery Lagane Se Pehle Check Karo)

1. **Multimeter Continuity Test:** Check karo ki `VCC`/`+12V`/`V+` aur `GND` aapas mein short toh nahi hain.
2. **Common Ground Verify:** Pi `GND`, `L298N GND`, aur `PCA9685 GND` teeno ek doosre se connected hain.
3. **3.3V Check:** `PCA9685` ke side `VCC` pin par Pi ka `3.3V` (Pin 1) hi laga hai, `5V` nahi.
4. **Power-On Order:**
   - Pehle **5V Power Bank** ON karo -> Raspberry Pi aur Touchscreen boot honge.
   - Uske baad **Drone Li-Po Toggle Switch** ON karo -> Motors aur Servos ko power milegi.
   - Browser mein **`Calibrate`** khol kar har servo ko dheere-dheere test karo aur **`Save Calibration`** dabao!
