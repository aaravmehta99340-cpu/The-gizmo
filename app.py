import os
import time
from flask import Flask, Response, jsonify, request, send_from_directory

try:
    from software.gemini_assistant import GizmoGeminiBrain
    from software.main_controller import GizmoController
    from software.vision_tracker import OfflineYoloTracker
except ImportError:
    from gemini_assistant import GizmoGeminiBrain
    from main_controller import GizmoController
    from vision_tracker import OfflineYoloTracker

SIMULATION = os.getenv("GIZMO_SIMULATION", "true").lower() == "true"
UI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")

app = Flask(__name__, static_folder=UI_DIR)
bot = GizmoController(simulation=SIMULATION)
vision = OfflineYoloTracker(simulation=SIMULATION)
brain = GizmoGeminiBrain()
current_target = "bottle"


@app.route("/")
def index():
    return send_from_directory(UI_DIR, "index.html")


@app.route("/video_feed")
def video_feed():
    def generate():
        while True:
            jpg = vision.get_annotated_frame_jpeg(current_target)
            yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n")
            time.sleep(0.12)

    return Response(generate(), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/api/calibration", methods=["GET", "POST"])
def calibration():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        saved = bot.save_calibration(data)
        return jsonify({"status": "saved", "calibration": saved, "logs": bot.logs[-5:]})
    return jsonify({"calibration": bot.cal, "current_angles": bot.current_angles})


@app.route("/api/servo", methods=["POST"])
def move_servo():
    data = request.get_json(silent=True) or {}
    ch = int(data.get("channel", 0))
    angle = int(data.get("angle", 90))
    applied = bot.set_servo(ch, angle)
    return jsonify({"channel": ch, "angle": applied, "logs": bot.logs[-5:]})


@app.route("/api/action", methods=["POST"])
def run_action():
    global current_target
    data = request.get_json(silent=True) or {}
    action = data.get("action", "")

    if action == "left":
        bot.set_steering(bot.cal["steer_left"])
    elif action == "center":
        bot.center_steering()
    elif action == "right":
        bot.set_steering(bot.cal["steer_right"])
    elif action == "pickup":
        bot.pickup_sequence(delay=0.2)
    elif action == "chat":
        text = data.get("text", "")
        ai_res = brain.ask(text)
        if ai_res["action"] == "pickup":
            current_target = ai_res.get("target") or "bottle"
            found = vision.find_object(current_target)
            if found.get("found"):
                bot.pickup_sequence(delay=0.2)
        return jsonify({"ai": ai_res, "logs": bot.logs[-5:]})

    return jsonify({"status": "ok", "logs": bot.logs[-5:]})


if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser!")
    app.run(host="0.0.0.0", port=5000, debug=False)
