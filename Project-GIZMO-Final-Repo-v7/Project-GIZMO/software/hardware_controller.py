import os
import json
import time

CALIB_PATH = os.path.join(os.path.dirname(__file__), "calibration.json")


class GizmoHardware:
    def __init__(self):
        self.simulation = os.getenv("GIZMO_SIMULATION", "true").lower() != "false"
        self.calib = self.load_calibration()
        self.servo_angles = {
            0: self.calib["steering_center"],
            1: self.calib["arm_base_home"],
            2: self.calib["arm_shoulder_home"],
            3: self.calib["arm_elbow_home"],
            4: self.calib["gripper_open"],
        }
        self.kit = None
        self.GPIO = None
        self.pwm_a = None
        self.pwm_b = None

        if not self.simulation:
            try:
                from adafruit_servokit import ServoKit
                import RPi.GPIO as GPIO
                self.kit = ServoKit(channels=16)
                self.GPIO = GPIO
                GPIO.setmode(GPIO.BCM)
                GPIO.setwarnings(False)
                for pin in [17, 27, 22, 23, 12, 13]:
                    GPIO.setup(pin, GPIO.OUT)
                self.pwm_a = GPIO.PWM(12, 1000)
                self.pwm_b = GPIO.PWM(13, 1000)
                self.pwm_a.start(0)
                self.pwm_b.start(0)
                self.home_all()
            except Exception as e:
                print(f"[Hardware Fallback to Simulation] {e}")
                self.simulation = True

    def load_calibration(self):
        if os.path.exists(CALIB_PATH):
            with open(CALIB_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save_calibration(self, new_data):
        self.calib.update(new_data)
        with open(CALIB_PATH, "w", encoding="utf-8") as f:
            json.dump(self.calib, f, indent=2)
        return self.calib

    def set_servo(self, channel, angle):
        channel = int(channel)
        angle = max(0, min(180, int(angle)))
        self.servo_angles[channel] = angle
        if not self.simulation and self.kit:
            self.kit.servo[channel].angle = angle
        return {"channel": channel, "angle": angle}

    def home_all(self):
        self.set_servo(0, self.calib.get("steering_center", 90))
        self.set_servo(1, self.calib.get("arm_base_home", 90))
        self.set_servo(2, self.calib.get("arm_shoulder_home", 115))
        self.set_servo(3, self.calib.get("arm_elbow_home", 65))
        self.set_servo(4, self.calib.get("gripper_open", 35))

    def drive(self, direction, duration=0.6):
        speed = int(self.calib.get("drive_speed", 65))
        if not self.simulation and self.GPIO:
            G = self.GPIO
            if direction == "forward":
                G.output(17, G.HIGH); G.output(27, G.LOW)
                G.output(22, G.HIGH); G.output(23, G.LOW)
            elif direction == "backward":
                G.output(17, G.LOW); G.output(27, G.HIGH)
                G.output(22, G.LOW); G.output(23, G.HIGH)
            elif direction == "left":
                self.set_servo(0, self.calib.get("steering_left", 55))
                G.output(17, G.HIGH); G.output(27, G.LOW)
                G.output(22, G.HIGH); G.output(23, G.LOW)
            elif direction == "right":
                self.set_servo(0, self.calib.get("steering_right", 125))
                G.output(17, G.HIGH); G.output(27, G.LOW)
                G.output(22, G.HIGH); G.output(23, G.LOW)
            self.pwm_a.ChangeDutyCycle(speed)
            self.pwm_b.ChangeDutyCycle(speed)
            time.sleep(duration)
            self.stop()
        return f"Rover moved {direction} for {duration}s"

    def stop(self):
        if not self.simulation and self.GPIO:
            for pin in [17, 27, 22, 23]:
                self.GPIO.output(pin, self.GPIO.LOW)
            self.pwm_a.ChangeDutyCycle(0)
            self.pwm_b.ChangeDutyCycle(0)
            self.set_servo(0, self.calib.get("steering_center", 90))

    def smart_grab(self, distance_cm=20.0):
        min_r = float(self.calib.get("min_reach_cm", 12.0))
        max_r = float(self.calib.get("max_reach_cm", 28.0))
        steps = []
        if distance_cm > max_r:
            steps.append(self.drive("forward", duration=0.7))
            steps.append("Auto-positioned closer into arm reach zone")
        elif distance_cm < min_r:
            steps.append(self.drive("backward", duration=0.45))
            steps.append("Auto-reversed slightly for safe gripper clearance")
        else:
            steps.append(f"Target at {distance_cm:.1f} cm is already inside optimal reach ({min_r}-{max_r} cm)")

        # Execute smooth grab sequence
        self.set_servo(4, self.calib.get("gripper_open", 35))
        self.set_servo(2, 70)
        self.set_servo(3, 115)
        time.sleep(0.25)
        self.set_servo(4, self.calib.get("gripper_closed", 125))
        time.sleep(0.25)
        self.set_servo(2, 125)
        self.set_servo(3, 60)
        steps.append("4-DOF arm picked up object and lifted safely!")
        return steps
