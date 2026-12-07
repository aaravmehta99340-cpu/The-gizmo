import os
import io
import asyncio
from flask import Flask, render_template, request, jsonify, Response, send_file
from dotenv import load_dotenv

load_dotenv()

from hardware_controller import GizmoHardware
from vision_yolo import GizmoVision
from ai_brain import GizmoBrain

app = Flask(__name__, template_folder="ui")
hw = GizmoHardware()
vision = GizmoVision()
brain = GizmoBrain()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def status():
    return jsonify({
        "simulation": hw.simulation,
        "vision_enabled": vision.enabled,
        "vision_summary": vision.get_summary(),
        "calibration": hw.calib,
        "servos": hw.servo_angles,
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_text = data.get("message", "").strip()
    lang = data.get("lang", "hinglish")
    if not user_text:
        return jsonify({"reply": "Bolo, main sun raha hoon!", "emotion": "curious"})
    result = brain.respond(user_text, lang, vision.get_summary(), hw, vision)
    return jsonify(result)


@app.route("/api/tts", methods=["POST"])
def tts():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    voice = data.get("voice") or hw.calib.get("voice_preset") or os.getenv("GIZMO_VOICE", "en-US-AnaNeural")
    if not text:
        return ("", 204)
    try:
        import edge_tts

        async def _synth():
            communicate = edge_tts.Communicate(text, voice=voice, pitch="+14Hz", rate="+4%")
            buf = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    buf.write(chunk["data"])
            buf.seek(0)
            return buf

        audio_buf = asyncio.run(_synth())
        return send_file(audio_buf, mimetype="audio/mpeg")
    except Exception as e:
        return jsonify({"fallback": True, "error": str(e)}), 503


@app.route("/api/calibrate", methods=["GET", "POST"])
def calibrate():
    if request.method == "POST":
        data = request.get_json(force=True)
        if "test_servo" in data:
            ch = int(data["test_servo"]["channel"])
            ang = int(data["test_servo"]["angle"])
            res = hw.set_servo(ch, ang)
            return jsonify({"ok": True, "servo": res})
        saved = hw.save_calibration(data)
        return jsonify({"ok": True, "calibration": saved})
    return jsonify(hw.calib)


@app.route("/api/vision_toggle", methods=["POST"])
def vision_toggle():
    data = request.get_json(silent=True) or {}
    state = vision.toggle(data.get("enabled"))
    return jsonify({"enabled": state, "summary": vision.get_summary()})


@app.route("/video_feed")
def video_feed():
    return Response(vision.generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")


if __name__ == "__main__":
    print("====================================================")
    print("  PROJECT GIZMO SERVER RUNNING")
    print("  Open http://127.0.0.1:5000 in your browser!")
    print("====================================================")
    app.run(host="0.0.0.0", port=5000, debug=False)
