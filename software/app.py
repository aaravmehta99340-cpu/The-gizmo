import atexit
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


def _cleanup():
    vision.cleanup()
    hw.cleanup()


atexit.register(_cleanup)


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
        "detections": vision.get_latest_detections(),
        "hardware": hw.get_state(),
        "pinout": hw.get_pinout(),
    })


@app.route("/api/pinout")
def api_pinout():
    return jsonify({
        "hardware_mode": hw.get_hardware_mode(),
        "pinout": hw.get_pinout(),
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
        try:
            hw.set_speed(data["speed"])
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid speed value"}), 400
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
        dist_val = vision.get_primary_distance()
    else:
        try:
            dist_val = float(dist)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid distance_cm value"}), 400
    notes = hw.smart_grab(dist_val)
    return jsonify({"notes": notes, "hardware": hw.get_state()})


@app.route("/api/calibrate", methods=["GET", "POST"])
def api_calibrate():
    if request.method == "GET":
        return jsonify({
            "calibration": hw.get_calibration(),
            "hardware": hw.get_state(),
            "pinout": hw.get_pinout(),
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
    try:
        res = hw.apply_calibration(data, save=save)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid calibration angle value"}), 400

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
    print(f"[GIZMO v10] Mode: {hw.get_hardware_mode()}")
    print(f"[GIZMO v10] Open http://127.0.0.1:{port} in Chrome or Edge")
    app.run(host=host, port=port, debug=False, threaded=True)
