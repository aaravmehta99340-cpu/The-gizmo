# Project GIZMO — Autonomous AI Retrieval Rover (2027 Science Exhibition)

**Project GIZMO** is an AI-powered autonomous rover built on **Raspberry Pi** with:
- **"Hey Gizmo" Hands-Free Wake Word Mode:** Always-listening continuous voice loop (auto-pauses while GIZMO speaks, auto-resumes right after).
- **Cute Neural Voice (`edge-tts` + Browser Fallback):** Natural, friendly voice output in **Hinglish** and **English**.
- **Emotional Robot Face UI:** Full-screen animated face that smiles when praised, blinks, thinks, and reacts to commands.
- **Two-Way AI Loop (Offline YOLOv8 + Gemini API):** Sees objects locally offline with YOLOv8-Nano and reasons/talks via Gemini.
- **Smart Reachability & Auto-Positioning:** Checks object distance against `calibration.json` and automatically drives forward or reverses slightly before moving the 4-DOF servo arm.
- **Live Side Calibration Panel:** Test every servo and reach threshold with sliders and save directly to `software/calibration.json`.
- **Webots 3D Simulation:** Test the rover in 3D before building hardware.

## Documentation
- **[Complete Hardware & Pin-by-Pin Wiring Guide (`WIRING_README.md`)](WIRING_README.md)**
- **[Step-by-Step Build & Raspberry Pi Setup (`docs/HOW_TO_MAKE.md`)](docs/HOW_TO_MAKE.md)**
- **[Webots 3D Simulation Guide (`webots/README.md`)](webots/README.md)**

## Quick Start (Laptop or Raspberry Pi)
```bash
cd software
python -m venv venv
# Windows: venv\Scripts\activate | Linux/Pi: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Open **`http://127.0.0.1:5000`** in Chrome/Chromium, press **`F11`** for full-screen robot face mode, and say **"Hey Gizmo"**!
