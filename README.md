# Project GIZMO — Interactive AI-Driven Retrieval Rover

**Idea by:** Aarav Mehta  
**Target Event:** School Science Exhibition Project 2027

![Project GIZMO Banner](./assets/gizmo_banner.png)

## Project Poster

![Project GIZMO Poster](./assets/gizmo_poster_final.png)

## Overview
Project GIZMO is an autonomous retrieval rover designed for the 2027 School Science Exhibition. It uses:
- **Front Ackermann Servo Steering** (`MG996R 180°` metal-gear servo + tie-rod linkage) and **Rear High-Torque DC Gear Motors** for smooth car-like turns without skid-steering lag.
- **Offline Edge Vision AI (YOLOv8-Nano):** Runs locally on the Raspberry Pi camera feed in `<100ms` without needing internet to detect objects and guide steering, with a **Toggleable Live Camera View** inside the web UI.
- **Built-In Web Calibration Panel:** Side-panel sliders inside the main web UI let you safely calibrate front steering and every robotic arm joint live and click **Save Calibration** to auto-update `calibration.json` (no manual code editing needed!).
- **Gemini API Conversational Brain:** Powers natural voice interaction, Q&A, and task parsing on an interactive animated robot face screen.
- **Isolated Dual Power:** A dedicated drone Li-Po battery for motors and the multi-axis robotic arm, and a separate 5V power bank for the Raspberry Pi and touchscreen.

## System Flowchart

![Project GIZMO Flowchart](./assets/gizmo_flowchart.png)

## Wiring Architecture

![Project GIZMO Wiring Diagram](./assets/gizmo_wiring_diagram.png)

## Quick Start (Run on Laptop or Raspberry Pi)

```bash
# 1. Install dependencies
pip install -r software/requirements.txt

# 2. Run the web server (Simulation mode works on laptop without Raspberry Pi!)
python software/app.py
```

Open **`http://127.0.0.1:5000`** in Chrome:
- Click **`Camera View`** to toggle the live camera + YOLO bounding box feed on/off.
- Click **`Calibrate`** on the side to open the servo slider drawer, tune your angles, and click **`Save Calibration`**.

## Repository Folders
- `assets/` — Project poster, banner, flowchart, and wiring images
- `cad/` — Tinkercad 3D model notes and printing guide
- `docs/` — Step-by-step build, calibration & pickup guide (`HOW_TO_MAKE.md`)
- `hardware/` — Parts list (`BOM.md`) and dual-battery wiring guide (`WIRING.md`)
- `software/` — Complete web server (`app.py`), hardware controller (`main_controller.py`), offline YOLO tracker (`vision_tracker.py`), Gemini brain (`gemini_assistant.py`), saved angles (`calibration.json`), and interactive UI (`ui/index.html`)
