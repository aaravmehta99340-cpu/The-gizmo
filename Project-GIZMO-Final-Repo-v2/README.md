# Project GIZMO — Interactive AI-Driven Retrieval Rover

**Idea by:** Aarav Mehta  
**Target Event:** School Science Exhibition Project 2027

![Project GIZMO Banner](./assets/gizmo_banner.png)

## Project Poster

![Project GIZMO Poster](./assets/gizmo_poster_final.png)

## Overview
Project GIZMO is an autonomous retrieval rover designed for the 2027 School Science Exhibition. It uses:
- **Front Ackermann Servo Steering** (`MG996R 180°` metal-gear servo + tie-rod linkage) and **Rear High-Torque DC Gear Motors** for smooth car-like turns without skid-steering lag.
- **Offline Edge Vision AI (YOLOv8-Nano):** Runs 100% locally on the Raspberry Pi camera feed in `<100ms` without needing internet to detect objects and calculate steering angles.
- **Gemini API Conversational Brain:** Powers natural voice interaction, Q&A, and task parsing on an interactive animated robot face screen.
- **Isolated Dual Power:** A dedicated drone Li-Po battery for motors and the multi-axis robotic arm, and a separate 5V power bank for the Raspberry Pi and touchscreen.
- **Eco-Friendly Build:** Custom chassis, steering parts, and high-grip tires designed in Tinkercad and printed in biodegradable PLA.

## System Flowchart

![Project GIZMO Flowchart](./assets/gizmo_flowchart.png)

## Wiring Architecture

![Project GIZMO Wiring Diagram](./assets/gizmo_wiring_diagram.png)

## Repository Folders
- `assets/` — Project poster, banner, flowchart, and wiring images
- `cad/` — Tinkercad 3D model notes and printing guide
- `docs/` — Step-by-step build guide (`HOW_TO_MAKE.md`) including Offline YOLO AI & Gemini API setup
- `hardware/` — Parts list (`BOM.md`) and dual-battery wiring guide (`WIRING.md`)
- `software/` — Copy-paste ready code:
  - `main_controller.py` — Front Ackermann steering + robotic arm servo control
  - `vision_tracker.py` — Offline YOLOv8-Nano + OpenCV local object detection
  - `gemini_assistant.py` — Gemini API conversational & voice command parser
  - `requirements.txt` — Python libraries list
  - `ui/index.html` — Animated robot face touchscreen UI

## Where It Can Be Used
- **Healthcare & Elder Care:** Bringing water, medicines, or small items on voice command.
- **Warehouses & Labs:** Picking and moving small objects in tight spaces.
- **Unsafe Areas:** Checking and picking up items where going directly is risky.
