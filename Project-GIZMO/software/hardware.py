import json
import os


DEFAULT_CALIBRATION = {
    "steer_center": 90,
    "steer_left": 68,
    "steer_right": 112,
    "arm_base": 90,
    "arm_elbow": 90,
    "gripper_open": 60,
    "gripper_close": 125,
}


class GizmoHardware:
    def __init__(self, calibration_path=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.calibration_path = calibration_path or os.path.join(base_dir, "calibration.json")
        self.calibration = self._load_calibration()

        self.speed = 65
        self.motion = "stopped"
        self.steering_angle = self.calibration["steer_center"]
        self.arm_base_angle = self.calibration["arm_base"]
        self.arm_elbow_angle = self.calibration["arm_elbow"]
        self.gripper_angle = self.calibration["gripper_open"]
        self.arm_extended_cm = 0.0
        self.gripper_open = True
        self.battery_pct = 94
        self.gpio_available = False
        self.serial_conn = None

        try:
            import RPi.GPIO as GPIO  # noqa: F401
            self.gpio_available = True
        except Exception:
            self.gpio_available = False

        serial_port = os.getenv("SERVO_SERIAL_PORT", "").strip()
        if serial_port:
            try:
                import serial
                self.serial_conn = serial.Serial(serial_port, 115200, timeout=0.5)
                print(f"[Hardware] Connected servo calibrator on {serial_port}")
            except Exception as e:
                print(f"[Hardware] Serial port unavailable ({serial_port}): {e}")

    def _load_calibration(self):
        data = dict(DEFAULT_CALIBRATION)
        if os.path.exists(self.calibration_path):
            try:
                with open(self.calibration_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                for key in DEFAULT_CALIBRATION:
                    if key in loaded:
                        data[key] = max(0, min(180, int(loaded[key])))
            except Exception as e:
                print(f"[Hardware] Calibration load warning: {e}")
        return data

    def _save_calibration(self):
        try:
            with open(self.calibration_path, "w", encoding="utf-8") as f:
                json.dump(self.calibration, f, indent=2)
            return True
        except Exception as e:
            print(f"[Hardware] Calibration save error: {e}")
            return False

    def _send_serial(self, cmd):
        if self.serial_conn is not None:
            try:
                self.serial_conn.write((cmd.strip() + "\n").encode("utf-8"))
            except Exception as e:
                print(f"[Hardware] Serial write warning: {e}")

    def set_speed(self, speed):
        self.speed = max(20, min(100, int(speed)))
        return self.speed

    def drive(self, direction):
        d = str(direction).lower()
        if d == "forward":
            self.motion = "forward"
            self.steering_angle = self.calibration["steer_center"]
            self._send_serial(f"S{self.steering_angle}")
            return f"Rear motors forward at {self.speed}% PWM; steering centered ({self.steering_angle} deg)."
        if d == "backward":
            self.motion = "backward"
            self.steering_angle = self.calibration["steer_center"]
            self._send_serial(f"S{self.steering_angle}")
            return f"Rear motors reverse at {self.speed}% PWM; steering centered ({self.steering_angle} deg)."
        if d == "left":
            self.motion = "turning_left"
            self.steering_angle = self.calibration["steer_left"]
            self._send_serial(f"S{self.steering_angle}")
            return f"Steering left ({self.steering_angle} deg); rear motors driving at {self.speed}% PWM."
        if d == "right":
            self.motion = "turning_right"
            self.steering_angle = self.calibration["steer_right"]
            self._send_serial(f"S{self.steering_angle}")
            return f"Steering right ({self.steering_angle} deg); rear motors driving at {self.speed}% PWM."
        self.stop()
        return "Rover stopped safely."

    def stop(self):
        self.motion = "stopped"
        self.steering_angle = self.calibration["steer_center"]
        self._send_serial(f"S{self.steering_angle}")

    def smart_grab(self, distance_cm):
        target_dist = max(8.0, float(distance_cm))
        max_reach_cm = 24.0
        notes = []

        if target_dist > max_reach_cm:
            advance_cm = round(target_dist - 18.0, 1)
            notes.append(
                f"Target at {target_dist:.1f} cm exceeds 24.0 cm arm reach; advancing ~{advance_cm} cm."
            )
            self.motion = "approach_grab"
            reach_cm = 18.0
        else:
            reach_cm = round(target_dist, 1)
            self.motion = "grabbing"

        self.arm_extended_cm = reach_cm
        self.arm_base_angle = self.calibration["arm_base"]
        self.arm_elbow_angle = max(20, min(160, int(self.calibration["arm_elbow"] + (reach_cm - 14.0) * 1.5)))
        self.gripper_angle = self.calibration["gripper_close"]
        self.gripper_open = False

        self._send_serial(f"B{self.arm_base_angle}")
        self._send_serial(f"E{self.arm_elbow_angle}")
        self._send_serial(f"G{self.gripper_angle}")

        notes.append(
            f"Arm extended to {reach_cm:.1f} cm (elbow {self.arm_elbow_angle} deg) and gripper closed ({self.gripper_angle} deg)."
        )
        self.motion = "holding"
        return notes

    def get_calibration(self):
        return dict(self.calibration)

    def apply_calibration(self, updates, save=False):
        for key in DEFAULT_CALIBRATION:
            if key in updates and updates[key] is not None:
                self.calibration[key] = max(0, min(180, int(updates[key])))

        self.steering_angle = self.calibration["steer_center"]
        self.arm_base_angle = self.calibration["arm_base"]
        self.arm_elbow_angle = self.calibration["arm_elbow"]
        self.gripper_angle = self.calibration["gripper_open"]
        self.gripper_open = True

        self._send_serial(f"S{self.steering_angle}")
        self._send_serial(f"B{self.arm_base_angle}")
        self._send_serial(f"E{self.arm_elbow_angle}")
        self._send_serial(f"G{self.gripper_angle}")

        saved = self._save_calibration() if save else False
        return {"calibration": dict(self.calibration), "saved": saved}

    def run_calibration_preset(self, preset):
        p = str(preset).lower()
        if p == "reset":
            self.calibration = dict(DEFAULT_CALIBRATION)
            self._save_calibration()
            return self.apply_calibration(self.calibration, save=True), "Calibration reset to factory defaults."
        if p == "center":
            self.steering_angle = self.calibration["steer_center"]
            self.arm_base_angle = self.calibration["arm_base"]
            self.arm_elbow_angle = self.calibration["arm_elbow"]
            self.gripper_angle = self.calibration["gripper_open"]
            self.gripper_open = True
            self._send_serial(f"S{self.steering_angle}")
            self._send_serial(f"B{self.arm_base_angle}")
            self._send_serial(f"E{self.arm_elbow_angle}")
            self._send_serial(f"G{self.gripper_angle}")
            return {"calibration": dict(self.calibration), "saved": False}, "All servos moved to calibrated center/home."
        if p == "test_grab":
            self.gripper_angle = self.calibration["gripper_close"]
            self.gripper_open = False
            self._send_serial(f"G{self.gripper_angle}")
            return {"calibration": dict(self.calibration), "saved": False}, f"Gripper closed to {self.gripper_angle} deg."
        if p == "test_open":
            self.gripper_angle = self.calibration["gripper_open"]
            self.gripper_open = True
            self._send_serial(f"G{self.gripper_angle}")
            return {"calibration": dict(self.calibration), "saved": False}, f"Gripper opened to {self.gripper_angle} deg."
        return {"calibration": dict(self.calibration), "saved": False}, "No preset matched."

    def get_state(self):
        return {
            "speed": self.speed,
            "motion": self.motion,
            "steering_angle": self.steering_angle,
            "arm_base_angle": self.arm_base_angle,
            "arm_elbow_angle": self.arm_elbow_angle,
            "gripper_angle": self.gripper_angle,
            "arm_extended_cm": self.arm_extended_cm,
            "gripper_open": self.gripper_open,
            "battery_pct": self.battery_pct,
            "gpio_available": self.gpio_available,
            "serial_connected": self.serial_conn is not None,
            "calibration": dict(self.calibration),
        }
