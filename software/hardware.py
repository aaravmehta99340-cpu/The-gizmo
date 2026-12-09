import json
import os
import threading
import time


DEFAULT_CALIBRATION = {
    "steer_center": 90,
    "steer_left": 68,
    "steer_right": 112,
    "arm_base": 90,
    "arm_shoulder": 90,
    "arm_elbow": 90,
    "gripper_open": 60,
    "gripper_close": 125,
}

# Raspberry Pi BCM GPIO pinout for L298N Dual H-Bridge motor driver
L298N_PINS_BCM = {
    "IN1": 17,  # Physical Pin 11 - Left Motor Forward
    "IN2": 27,  # Physical Pin 13 - Left Motor Backward
    "IN3": 22,  # Physical Pin 15 - Right Motor Forward
    "IN4": 23,  # Physical Pin 16 - Right Motor Backward
    "ENA": 12,  # Physical Pin 32 - Left Motor PWM
    "ENB": 13,  # Physical Pin 33 - Right Motor PWM
}

# PCA9685 I2C (0x40) servo channels (Pi Physical Pins: VCC=1, SDA=3/GPIO2, SCL=5/GPIO3, GND=6)
PCA9685_CHANNELS = {
    "steering": 0,
    "arm_base": 1,
    "arm_shoulder": 2,
    "arm_elbow": 3,
    "gripper": 4,
}

# Arduino USB Serial servo calibrator pins (firmware/gizmo_servo_calibrator.ino)
ARDUINO_SERVO_PINS = {
    "steering": 3,
    "arm_base": 5,
    "arm_shoulder": 10,
    "arm_elbow": 6,
    "gripper": 9,
}


class GizmoHardware:
    def __init__(self, calibration_path=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.calibration_path = calibration_path or os.path.join(base_dir, "calibration.json")
        self._lock = threading.Lock()
        self.calibration = self._load_calibration()

        self.speed = 65
        self.motion = "stopped"
        self.steering_angle = self.calibration["steer_center"]
        self.arm_base_angle = self.calibration["arm_base"]
        self.arm_shoulder_angle = self.calibration["arm_shoulder"]
        self.arm_elbow_angle = self.calibration["arm_elbow"]
        self.gripper_angle = self.calibration["gripper_open"]
        self.arm_extended_cm = 0.0
        self.gripper_open = True
        self.battery_pct = 94

        self.gpio_available = False
        self.pca_available = False
        self.simulation = os.getenv("GIZMO_SIMULATION", "auto").strip().lower() == "true"

        self.GPIO = None
        self.pwm_a = None
        self.pwm_b = None
        self.kit = None
        self.serial_conn = None

        if not self.simulation:
            self._init_raspberry_pi_gpio()
            self._init_pca9685()

        serial_port = os.getenv("SERVO_SERIAL_PORT", "").strip()
        if serial_port:
            try:
                import serial
                self.serial_conn = serial.Serial(serial_port, 115200, timeout=0.5)
                # Wait briefly for Arduino DTR auto-reset bootloader to finish
                time.sleep(2.0)
                print(f"[Hardware] Connected servo calibrator on {serial_port}")
            except Exception as e:
                print(f"[Hardware] Serial port unavailable ({serial_port}): {e}")
                self.serial_conn = None

        self._sync_all_servos()

    def _init_raspberry_pi_gpio(self):
        try:
            import RPi.GPIO as GPIO
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            for pin in L298N_PINS_BCM.values():
                GPIO.setup(pin, GPIO.OUT)
                GPIO.output(pin, GPIO.LOW)
            self.pwm_a = GPIO.PWM(L298N_PINS_BCM["ENA"], 1000)
            self.pwm_b = GPIO.PWM(L298N_PINS_BCM["ENB"], 1000)
            self.pwm_a.start(0)
            self.pwm_b.start(0)
            self.GPIO = GPIO
            self.gpio_available = True
            print("[Hardware] L298N Raspberry Pi GPIO initialized (BCM 17/27/22/23 + PWM 12/13)")
        except Exception:
            self.GPIO = None
            self.pwm_a = None
            self.pwm_b = None
            self.gpio_available = False

    def _init_pca9685(self):
        try:
            from adafruit_servokit import ServoKit
            self.kit = ServoKit(channels=16)
            self.pca_available = True
            print("[Hardware] PCA9685 16-Channel I2C Servo Driver initialized (0x40)")
        except Exception:
            self.kit = None
            self.pca_available = False

    def _load_calibration(self):
        data = dict(DEFAULT_CALIBRATION)
        if os.path.exists(self.calibration_path):
            try:
                with open(self.calibration_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    for key in DEFAULT_CALIBRATION:
                        if key in loaded and loaded[key] is not None:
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

    def _set_servo_channel(self, channel_name, serial_prefix, angle):
        angle = max(0, min(180, int(angle)))
        if self.pca_available and self.kit is not None:
            try:
                ch = PCA9685_CHANNELS[channel_name]
                self.kit.servo[ch].angle = angle
            except Exception as e:
                print(f"[Hardware] PCA9685 write warning ({channel_name}): {e}")
        self._send_serial(f"{serial_prefix}{angle}")
        return angle

    def _sync_all_servos(self):
        self._set_servo_channel("steering", "S", self.steering_angle)
        self._set_servo_channel("arm_base", "B", self.arm_base_angle)
        self._set_servo_channel("arm_shoulder", "H", self.arm_shoulder_angle)
        self._set_servo_channel("arm_elbow", "E", self.arm_elbow_angle)
        self._set_servo_channel("gripper", "G", self.gripper_angle)

    def _drive_l298n(self, left_dir, right_dir, speed_pct):
        if not self.gpio_available or self.GPIO is None:
            return
        G = self.GPIO
        G.output(L298N_PINS_BCM["IN1"], G.HIGH if left_dir > 0 else G.LOW)
        G.output(L298N_PINS_BCM["IN2"], G.HIGH if left_dir < 0 else G.LOW)
        G.output(L298N_PINS_BCM["IN3"], G.HIGH if right_dir > 0 else G.LOW)
        G.output(L298N_PINS_BCM["IN4"], G.HIGH if right_dir < 0 else G.LOW)
        duty = max(0, min(100, int(speed_pct))) if (left_dir != 0 or right_dir != 0) else 0
        if self.pwm_a is not None:
            self.pwm_a.ChangeDutyCycle(duty)
        if self.pwm_b is not None:
            self.pwm_b.ChangeDutyCycle(duty)

    def set_speed(self, speed):
        val = max(20, min(100, int(float(speed))))
        with self._lock:
            self.speed = val
            if self.motion == "forward" or self.motion in ("turning_left", "turning_right"):
                self._drive_l298n(1, 1, self.speed)
            elif self.motion == "backward":
                self._drive_l298n(-1, -1, self.speed)
        return val

    def drive(self, direction):
        d = str(direction).strip().lower()
        with self._lock:
            if d == "forward":
                self.motion = "forward"
                self.steering_angle = self._set_servo_channel("steering", "S", self.calibration["steer_center"])
                self._drive_l298n(1, 1, self.speed)
                mode = "GPIO PWM" if self.gpio_available else "sim"
                return f"Rear motors forward at {self.speed}% ({mode}); steering centered ({self.steering_angle} deg)."
            if d == "backward":
                self.motion = "backward"
                self.steering_angle = self._set_servo_channel("steering", "S", self.calibration["steer_center"])
                self._drive_l298n(-1, -1, self.speed)
                mode = "GPIO PWM" if self.gpio_available else "sim"
                return f"Rear motors reverse at {self.speed}% ({mode}); steering centered ({self.steering_angle} deg)."
            if d == "left":
                self.motion = "turning_left"
                self.steering_angle = self._set_servo_channel("steering", "S", self.calibration["steer_left"])
                self._drive_l298n(1, 1, self.speed)
                mode = "GPIO PWM" if self.gpio_available else "sim"
                return f"Steering left ({self.steering_angle} deg); rear motors driving at {self.speed}% ({mode})."
            if d == "right":
                self.motion = "turning_right"
                self.steering_angle = self._set_servo_channel("steering", "S", self.calibration["steer_right"])
                self._drive_l298n(1, 1, self.speed)
                mode = "GPIO PWM" if self.gpio_available else "sim"
                return f"Steering right ({self.steering_angle} deg); rear motors driving at {self.speed}% ({mode})."

        self.stop()
        return "Rover stopped safely."

    def stop(self):
        with self._lock:
            self.motion = "stopped"
            self._drive_l298n(0, 0, 0)
            self.steering_angle = self._set_servo_channel("steering", "S", self.calibration["steer_center"])

    def smart_grab(self, distance_cm):
        target_dist = max(8.0, min(200.0, float(distance_cm)))
        max_reach_cm = 24.0
        notes = []

        with self._lock:
            if target_dist > max_reach_cm:
                advance_cm = round(target_dist - 18.0, 1)
                notes.append(
                    f"Target at {target_dist:.1f} cm exceeds {max_reach_cm:.1f} cm arm reach; advancing ~{advance_cm} cm."
                )
                self.motion = "approach_grab"
                if self.gpio_available:
                    self.steering_angle = self._set_servo_channel("steering", "S", self.calibration["steer_center"])
                    self._drive_l298n(1, 1, min(self.speed, 60))
                    time.sleep(min(1.2, max(0.25, advance_cm / 35.0)))
                    self._drive_l298n(0, 0, 0)
                reach_cm = 18.0
            else:
                reach_cm = round(target_dist, 1)
                self.motion = "grabbing"

            # Open gripper first so repeated grabs work cleanly
            self.gripper_angle = self._set_servo_channel("gripper", "G", self.calibration["gripper_open"])
            self.gripper_open = True
            if self.pca_available or self.serial_conn is not None:
                time.sleep(0.2)

            self.arm_extended_cm = reach_cm
            self.arm_base_angle = self._set_servo_channel("arm_base", "B", self.calibration["arm_base"])
            shoulder_target = max(20, min(160, int(self.calibration["arm_shoulder"] - (reach_cm - 14.0) * 1.2)))
            elbow_target = max(20, min(160, int(self.calibration["arm_elbow"] + (reach_cm - 14.0) * 1.5)))
            self.arm_shoulder_angle = self._set_servo_channel("arm_shoulder", "H", shoulder_target)
            self.arm_elbow_angle = self._set_servo_channel("arm_elbow", "E", elbow_target)

            if self.pca_available or self.serial_conn is not None:
                time.sleep(0.25)

            self.gripper_angle = self._set_servo_channel("gripper", "G", self.calibration["gripper_close"])
            self.gripper_open = False

            notes.append(
                f"Arm extended to {reach_cm:.1f} cm (shoulder {self.arm_shoulder_angle} deg, "
                f"elbow {self.arm_elbow_angle} deg) and gripper closed ({self.gripper_angle} deg)."
            )
            self.motion = "holding"
        return notes

    def get_calibration(self):
        with self._lock:
            return dict(self.calibration)

    def apply_calibration(self, updates, save=False):
        with self._lock:
            for key in DEFAULT_CALIBRATION:
                if key in updates and updates[key] is not None:
                    self.calibration[key] = max(0, min(180, int(float(updates[key]))))

            self.steering_angle = self.calibration["steer_center"]
            self.arm_base_angle = self.calibration["arm_base"]
            self.arm_shoulder_angle = self.calibration["arm_shoulder"]
            self.arm_elbow_angle = self.calibration["arm_elbow"]
            self.gripper_angle = self.calibration["gripper_open"]
            self.gripper_open = True

            self._sync_all_servos()
            saved = self._save_calibration() if save else False
            return {"calibration": dict(self.calibration), "saved": saved}

    def run_calibration_preset(self, preset):
        p = str(preset).strip().lower()
        if p == "reset":
            res = self.apply_calibration(DEFAULT_CALIBRATION, save=True)
            return res, "Calibration reset to factory defaults."

        with self._lock:
            if p == "center":
                self.steering_angle = self.calibration["steer_center"]
                self.arm_base_angle = self.calibration["arm_base"]
                self.arm_shoulder_angle = self.calibration["arm_shoulder"]
                self.arm_elbow_angle = self.calibration["arm_elbow"]
                self.gripper_angle = self.calibration["gripper_open"]
                self.gripper_open = True
                self._sync_all_servos()
                return {"calibration": dict(self.calibration), "saved": False}, "All servos moved to calibrated center/home."
            if p == "test_grab":
                self.gripper_angle = self._set_servo_channel("gripper", "G", self.calibration["gripper_close"])
                self.gripper_open = False
                return {"calibration": dict(self.calibration), "saved": False}, f"Gripper closed to {self.gripper_angle} deg."
            if p == "test_open":
                self.gripper_angle = self._set_servo_channel("gripper", "G", self.calibration["gripper_open"])
                self.gripper_open = True
                return {"calibration": dict(self.calibration), "saved": False}, f"Gripper opened to {self.gripper_angle} deg."
            return {"calibration": dict(self.calibration), "saved": False}, "No preset matched."

    def get_hardware_mode(self):
        modes = []
        if self.gpio_available:
            modes.append("pi_l298n_gpio")
        if self.pca_available:
            modes.append("pca9685_i2c")
        if self.serial_conn is not None:
            modes.append("arduino_serial")
        return "+".join(modes) if modes else "simulation"

    def get_pinout(self):
        return {
            "l298n_bcm_gpio": dict(L298N_PINS_BCM),
            "pca9685_i2c_0x40": dict(PCA9685_CHANNELS),
            "arduino_serial_pins": dict(ARDUINO_SERVO_PINS),
        }

    def get_state(self):
        with self._lock:
            return {
                "speed": self.speed,
                "motion": self.motion,
                "steering_angle": self.steering_angle,
                "arm_base_angle": self.arm_base_angle,
                "arm_shoulder_angle": self.arm_shoulder_angle,
                "arm_elbow_angle": self.arm_elbow_angle,
                "gripper_angle": self.gripper_angle,
                "arm_extended_cm": self.arm_extended_cm,
                "gripper_open": self.gripper_open,
                "battery_pct": self.battery_pct,
                "gpio_available": self.gpio_available,
                "pca_available": self.pca_available,
                "serial_connected": self.serial_conn is not None,
                "hardware_mode": self.get_hardware_mode(),
                "calibration": dict(self.calibration),
            }

    def cleanup(self):
        with self._lock:
            try:
                self._drive_l298n(0, 0, 0)
                if self.pwm_a is not None:
                    self.pwm_a.stop()
                if self.pwm_b is not None:
                    self.pwm_b.stop()
                if self.GPIO is not None:
                    self.GPIO.cleanup()
            except Exception:
                pass
            if self.serial_conn is not None:
                try:
                    self.serial_conn.close()
                except Exception:
                    pass
                self.serial_conn = None
