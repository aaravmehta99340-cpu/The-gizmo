# 🤖 Project GIZMO — Autonomous AI Retrieval Rover

> **Idea by Aarav Mehta**  
> *Eco-Friendly AI-Powered Object Retrieval Rover with EMO-Style Expressive Face, Offline YOLOv8 Vision, Ackermann Steering, and Google Gemini 2.5 Voice Brain.*

![Project GIZMO Exhibition Poster](assets/gizmo_exhibition_poster.png)

---

## 📖 Documentation Index (Read Before Building)

| Document | What It Covers |
| :--- | :--- |
| **[README.md](README.md)** | Project overview, exhibition poster banner, system workflow, Bill of Materials (BOM), and quick-start guide. |
| **[docs/WIRING_README.md](docs/WIRING_README.md)** | **Complete pin-by-pin wiring manual**: Raspberry Pi 40-pin GPIO table, L298N motor driver connections, Arduino servo pinout, dual-power rail isolation, common ground rules, and speaker/microphone ports. |
| **[docs/SOFTWARE_AND_CALIBRATION.md](docs/SOFTWARE_AND_CALIBRATION.md)** | Step-by-step setup for Windows laptop simulation & Raspberry Pi Linux, `.env` configuration, "Hey Gizmo" wake-word usage, and servo center calibration. |

---

## 🌟 Core Features

1. **EMO-Style Interactive Face UI (`software/templates/index.html`)**
   - Full dark glowing cyan screen (`MOOD: READY`, `LISTENING`, `HAPPY`, `EXCITED`, `CURIOUS`, `SPEAKING`) with automatic blinking, idle eye glances, and touch/pet reactions.
   - **On-Demand Camera Modal:** Live YOLOv8 bounding-box video stream stays hidden behind the **Camera** button so GIZMO's expressive face remains front and center.
2. **Continuous `"Hey Gizmo"` Wake-Word & Cute Robot Voice**
   - Hands-free wake-word detection (`"Hey Gizmo"`, `"Hi Gizmo"`, `"OK Gizmo"`) with synthesized EMO chirps and high-pitch cute speech synthesis in **Hinglish** and **English**.
3. **Offline YOLOv8 Vision + Smart Reach Calculation (`software/vision_yolo.py` & `hardware.py`)**
   - Detects target objects (such as water bottles) in real time and estimates distance in centimeters ($d \approx 4200 / h_{\text{px}}$).
   - **Smart Approach & Grab:** Checks whether the target is within the robotic arm's **`24.0 cm` maximum reach**. If the object is farther away, GIZMO automatically drives forward to close the gap before extending the arm and closing the gripper.
4. **Built-in Web Servo Calibrator (`firmware/gizmo_servo_calibrator.ino` + `/api/calibrate`)**
   - Adjust, center (`S90 B90 E90 G60`), and save exact angle offsets for Front Ackermann Steering, Arm Base, Arm Elbow, and Gripper directly from the browser dashboard.
5. **Eco-Friendly Hybrid Build**
   - Combines a custom 3D-printed chassis and tires with a salvaged robotic arm, second-hand display, USB power bank, and drone LiPo battery pack.

---

## 🧠 End-to-End System Workflow

```mermaid
flowchart LR
    A["🎙️ User Voice<br/>'Hey Gizmo, grab bottle'"] --> B["🌐 Chrome Web Speech<br/>Wake-Word & STT"]
    B --> C["🧠 Gemini 2.5 Flash<br/>Intent & Cute Reply"]
    D["📷 USB Webcam<br/>YOLOv8n Detection"] --> E["📏 Distance Estimator<br/>(cm from BBox)"]
    E --> C
    C --> F{"Target <= 24 cm?"}
    F -- "No (> 24 cm)" --> G["🚗 Drive Forward<br/>(L298N Rear Motors)"]
    G --> H["🦾 Extend Arm & Close Gripper<br/>(Arduino PWM Servos)"]
    F -- "Yes (<= 24 cm)" --> H
    H --> I["😊 EMO Face & Cute Voice<br/>(3.5mm / USB Speaker)"]
```

---

## 🛠️ Complete Bill of Materials (BOM)

| Category | Component | Quantity | Purpose / Notes |
| :--- | :--- | :---: | :--- |
| **Main Compute** | Raspberry Pi 4B / 3B+ (or Windows/Linux Laptop for testing) | 1 | Runs Flask web server, YOLOv8n vision, and Gemini API client |
| **Servo Co-Processor** | Arduino Uno / Nano (ATmega328P) | 1 | Generates jitter-free hardware PWM for steering & arm servos |
| **Motor Driver** | L298N Dual H-Bridge Motor Driver Module | 1 | Drives rear DC gear motors with PWM speed control |
| **Drive Motors** | DC Gear Motors (6V–12V) + 3D-Printed Tires | 2 | Rear-wheel propulsion |
| **Steering & Arm** | Hobby Servo Motors (MG996R / SG90) | 4–5 | 1x Front Ackermann Steering + 3–4x Salvaged Robotic Arm & Gripper |
| **Vision** | USB HD Webcam | 1 | Front-mounted camera for YOLOv8 object & distance detection |
| **Display** | Second-Hand HDMI / DSI Compact Screen | 1 | Displays GIZMO's animated EMO face UI |
| **Audio I/O** | USB Mini Microphone + 3.5mm / USB Speaker | 1 each | Voice wake-word input & cute EMO voice output |
| **Logic Power** | 5V / 3A USB Power Bank | 1 | Dedicated clean power for Raspberry Pi, webcam, mic & display |
| **Actuator Power** | 3S LiPo Drone Battery (11.1V) + 5V/6V 5A UBEC | 1 each | High-current power for L298N motors & UBEC-regulated servo rail |
| **Wiring** | Male-to-Female & Male-to-Male Jumper Wires + Common GND Bus | 1 set | Signal, power, and mandatory common ground connections |

---

## 🚀 Quick Start (5 Minutes on Laptop or Raspberry Pi)

1. **Open terminal inside the software folder:**
   ```bash
   cd Project-GIZMO/software
   ```
2. **Create your `.env` file and add your Gemini API key:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set `GEMINI_API_KEY=your_actual_key`.
3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Start the GIZMO server:**
   ```bash
   python app.py
   ```
5. **Open Chrome and navigate to:**
   ```text
   http://localhost:5000
   ```
   *(Always use `localhost` instead of `127.0.0.1` so Chrome enables microphone permissions for `"Hey Gizmo"`.)*

---

## 📁 Repository Folder Map

```text
Project-GIZMO/
├── README.md                          # Main project showcase, BOM & quick start
├── assets/
│   ├── gizmo_architecture_wiring.png  # System architecture & dual-power rail map
│   ├── gizmo_gpio_pinout.png          # Raspberry Pi 40-pin GPIO & USB/Audio pinout
│   └── gizmo_exhibition_poster.png    # Autonomous retrieval workflow poster
├── docs/
│   ├── WIRING_README.md               # Complete GPIO, L298N, Servo, Audio & Power wiring guide
│   └── SOFTWARE_AND_CALIBRATION.md    # Setup, wake-word, camera modal & servo calibration guide
├── firmware/
│   └── gizmo_servo_calibrator.ino     # Arduino sketch for serial servo calibration (D3, D5, D6, D9)
└── software/
    ├── .env.example                   # Environment template (API key, Flask port, Mic/Speaker/Serial ports)
    ├── app.py                         # Flask server & REST API endpoints
    ├── ai_brain.py                    # Gemini 2.5 Flash brain, intent parser & emotion mapper
    ├── hardware.py                    # Motor drive, smart reach calculation & serial servo bridge
    ├── vision_yolo.py                 # Offline YOLOv8 detection & monocular distance estimation
    ├── requirements.txt               # Python package requirements
    └── templates/
        └── index.html                 # EMO-style animated face UI, Camera modal, Calibrator & Ports UI
```
