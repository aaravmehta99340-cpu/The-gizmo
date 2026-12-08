# Project GIZMO — AI Retrieval Rover (v9 Fixed)

Idea by Aarav Mehta.

## What's Fixed in v9
- **Expressive Face UI first:** Opens directly to GIZMO's animated full-screen face instead of showing the camera dashboard immediately.
- **Dashboard & Camera button:** Opens the live YOLOv8 camera feed, drive controls, and Smart Grab panel on demand (fixed broken MJPEG stream headers + OpenCV/PIL fallback).
- **Servo Calibration button & panel:** Live sliders for Steering, Arm Base, Arm Elbow, and Gripper with persistent `calibration.json` saving and optional serial sync to Arduino.
- **Hands-free "Hey Gizmo" wake-word:** Continuous auto-restarting speech listener with fuzzy wake-word matching (`hey gizmo`, `gizmo`, `hi gizmo`), voice chime, self-echo pause while speaking, and Push-to-Talk fallback.

## Quick Start (Windows / Linux / Raspberry Pi)
1. Extract the ZIP to a fresh folder and open a terminal in `Project-GIZMO/software`.
2. Copy `.env.example` to `.env` and set your `GEMINI_API_KEY` (optional — offline fallback works without it).
3. Install packages: `pip install -r requirements.txt`
4. Run the server: `python app.py`
5. Open **`http://127.0.0.1:5000`** in Chrome or Edge (do **not** double-click `index.html` directly, or the camera feed and microphone will not work).
