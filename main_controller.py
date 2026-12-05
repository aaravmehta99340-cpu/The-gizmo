import json
import os
import time

# PCA9685 Servo Driver Channels
STEERING_CHANNEL = 0      # Front MG996R 180-degree Ackermann steering servo
ARM_BASE_CHANNEL = 1
ARM_SHOULDER_CHANNEL = 2
ARM_ELBOW_CHANNEL = 3
ARM_GRIPPER_CHANNEL = 4

CALIBRATION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calibration.json")

DEFAULT_CALIBRATION = {
    "steer_left": 55,
    "steer_center": 90,
    "steer_right": 125,
    "gripper_open": 35,
    "gripper_close": 105,
    "arm_base_center": 90,
    "shoulder_pickup": 125,
    "elbow_pickup": 115,
    "shoulder_lift": 70,
    "elbow_lift": 80,
}


class GizmoController:
    def __init__(self, simulation=True):
        self.simulation = simulation
        self.cal = self.load_calibration()
        self.current_angles = {
            0: self.cal["steer_center"],
            1: self.cal["arm_base_center"],
            2: self.cal["shoulder_lift"],
            3: self.cal["elbow_lift"],
            4: self.cal["gripper_open"],
        }
        self.logs = []
        if not simulation:
            from adafruit_servokit import ServoKit
            self.kit = ServoKit(channels=16)
            self.center_steering()

    def load_calibration(self):
        if os.path.exists(CALIBRATION_FILE):
            try:
                with open(CALIBRATION_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    merged = DEFAULT_CALIBRATION.copy()
                    merged.update(data)
                    return merged
            except Exception:
                pass
        return DEFAULT_CALIBRATION.copy()

    def save_calibration(self, new_values):
        for k, v in new_values.items():
            if k in self.cal:
                self.cal[k] = max(0, min(180, int(v)))
        with open(CALIBRATION_FILE, "w", encoding="utf-8") as f:
            json.dump(self.cal, f, indent=2)
        self._log("Saved new calibration to software/calibration.json")
        return self.cal

    def _log(self, msg):
        self.logs.append(msg)
        if len(self.logs) > 25:
            self.logs.pop(0)
        print(f"[GIZMO] {msg}")

    def set_servo(self, channel, angle):
        channel = int(channel)
        angle = max(0, min(180, int(angle)))
        self.current_angles[channel] = angle
        if not self.simulation:
            self.kit.servo[channel].angle = angle
        self._log(f"Channel {channel} -> {angle}°")
        return angle

    def set_steering(self, angle):
        low = min(self.cal["steer_left"], self.cal["steer_right"])
        high = max(self.cal["steer_left"], self.cal["steer_right"])
        clamped = max(low, min(high, int(angle)))
        return self.set_servo(STEERING_CHANNEL, clamped)

    def center_steering(self):
        return self.set_steering(self.cal["steer_center"])

    def pickup_sequence(self, delay=0.35):
        c = self.cal
        steps = [
            (ARM_GRIPPER_CHANNEL, c["gripper_open"], "1. Open gripper"),
            (ARM_BASE_CHANNEL, c["arm_base_center"], "2. Center base"),
            (ARM_SHOULDER_CHANNEL, c["shoulder_pickup"], "3. Lower shoulder to object"),
            (ARM_ELBOW_CHANNEL, c["elbow_pickup"], "4. Reach elbow forward"),
            (ARM_GRIPPER_CHANNEL, c["gripper_close"], "5. Grip object firmly"),
            (ARM_SHOULDER_CHANNEL, c["shoulder_lift"], "6. Lift shoulder up"),
            (ARM_ELBOW_CHANNEL, c["elbow_lift"], "7. Tuck elbow safely"),
        ]
        for ch, angle, note in steps:
            self._log(note)
            self.set_servo(ch, angle)
            if delay > 0:
                time.sleep(delay)
        self._log("Pickup complete!")


if __name__ == "__main__":
    bot = GizmoController(simulation=True)
    bot.center_steering()
    bot.pickup_sequence(delay=0.2)
