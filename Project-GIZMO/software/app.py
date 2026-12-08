import os
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, Response

from hardware import GizmoHardware
from vision_yolo import GizmoVision
from ai_brain import GizmoBrain

load_dotenv()

app = Flask(__name__)

hw = GizmoHardware()
vision = GizmoVision()
brain = GizmoBrain()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/video_feed")
def video_feed():
    return Response(
        vision.generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


@app.route("/api/status")
def api_status():
    return jsonify({
        "camera_enabled": vision.enabled,
        "vision_summary": vision.get_summary(),
        "detections": vision.latest_detections,
        "hardware": hw.get_state(),
    })


@app.route("/api/camera/toggle", methods=["POST"])
def api_camera_toggle():
    data = request.get_json(silent=True) or {}
    state = data.get("enabled", None)
    enabled = vision.toggle(state)
    return jsonify({"camera_enabled": enabled, "vision_summary": vision.get_summary()})


@app.route("/api/drive", methods=["POST"])
def api_drive():
    data = request.get_json(silent=True) or {}
    direction = str(data.get("direction", "stop")).lower()
    if direction == "stop":
        hw.stop()
        msg = "Rover stopped safely."
    else:
        msg = hw.drive(direction)
    return jsonify({"message": msg, "hardware": hw.get_state()})


@app.route("/api/grab", methods=["POST"])
def api_grab():
    data = request.get_json(silent=True) or {}
    dist = data.get("distance_cm", None)
    if dist is None:
        dist = vision.get_primary_distance()
    notes = hw.smart_grab(float(dist))
    return jsonify({"notes": notes, "hardware": hw.get_state()})


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    user_text = str(data.get("message", "")).strip()
    lang = str(data.get("lang", "hinglish")).lower()
    if not user_text:
        return jsonify({"error": "Empty message"}), 400
    vision_summary = vision.get_summary()
    result = brain.respond(user_text, lang, vision_summary, hw, vision)
    return jsonify(result)


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "5000"))
    print(f"[GIZMO] Starting server on http://{host}:{port}")
    app.run(host=host, port=port, debug=False, threaded=True)
