import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as _ef:
            for _line in _ef:
                _line = _line.strip()
                if _line and not _line.startswith("#") and "=" in _line:
                    _k, _v = _line.split("=", 1)
                    os.environ.setdefault(_k.strip(), _v.strip())

from flask import Flask, jsonify, render_template, request, Response

from hardware import GizmoHardware
from vision_yolo import GizmoVision
from ai_brain import GizmoBrain

app = Flask(__name__)

hw = GizmoHardware()
vision = GizmoVision()
brain = GizmoBrain()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/video_feed")
def video_feed():
    resp = Response(
        vision.generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    return resp


@app.route("/snapshot.jpg")
def snapshot():
    jpg = vision.get_frame_jpeg()
    resp = Response(jpg, mimetype="image/jpeg")
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return resp


@app.route("/api/status")
def api_status():
    return jsonify({
        "camera_enabled": vision.enabled,
        "camera_error": vision.camera_error,
        "vision_summary": vision.get_summary(),
        "detections": vision.latest_detections,
        "hardware": hw.get_state(),
    })


@app.route("/api/camera/toggle", methods=["POST"])
def api_camera_toggle():
    data = request.get_json(silent=True) or {}
    state = data.get("enabled", None)
    enabled = vision.toggle(state)
    return jsonify({
        "camera_enabled": enabled,
        "camera_error": vision.camera_error,
        "vision_summary": vision.get_summary(),
    })


@app.route("/api/drive", methods=["POST"])
def api_drive():
    data = request.get_json(silent=True) or {}
    if "speed" in data and data["speed"] is not None:
        hw.set_speed(data["speed"])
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


@app.route("/api/calibrate", methods=["GET", "POST"])
def api_calibrate():
    if request.method == "GET":
        return jsonify({
            "calibration": hw.get_calibration(),
            "hardware": hw.get_state(),
        })

    data = request.get_json(silent=True) or {}
    if "preset" in data and data["preset"]:
        res, msg = hw.run_calibration_preset(data["preset"])
        return jsonify({
            "message": msg,
            "calibration": res["calibration"],
            "saved": res["saved"],
            "hardware": hw.get_state(),
        })

    save = bool(data.get("save", False))
    res = hw.apply_calibration(data, save=save)
    msg = "Calibration saved to calibration.json." if res["saved"] else "Calibration applied live."
    return jsonify({
        "message": msg,
        "calibration": res["calibration"],
        "saved": res["saved"],
        "hardware": hw.get_state(),
    })


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    user_text = str(data.get("message", "")).strip()
    lang = str(data.get("lang", "hinglish")).lower()
    if not user_text:
        return jsonify({"error": "Empty message"}), 400
    vision_summary = vision.get_summary()
    result = brain.respond(user_text, lang, vision_summary, hw, vision)
    result["hardware"] = hw.get_state()
    return jsonify(result)


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "5000"))
    print(f"[GIZMO] Open http://127.0.0.1:{port} in Chrome or Edge")
    app.run(host=host, port=port, debug=False, threaded=True)
