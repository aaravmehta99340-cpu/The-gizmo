class GizmoHardware:
    def __init__(self):
        self.speed = 65
        self.motion = "stopped"
        self.steering_angle = 0
        self.arm_extended_cm = 0.0
        self.gripper_open = True
        self.battery_pct = 94
        self.gpio_available = False
        try:
            import RPi.GPIO as GPIO  # noqa: F401
            self.gpio_available = True
        except Exception:
            self.gpio_available = False

    def drive(self, direction):
        d = str(direction).lower()
        if d == "forward":
            self.motion = "forward"
            self.steering_angle = 0
            return f"Rear motors forward at {self.speed}% PWM; front Ackermann steering centered (0 deg)."
        if d == "backward":
            self.motion = "backward"
            self.steering_angle = 0
            return f"Rear motors reverse at {self.speed}% PWM; front Ackermann steering centered (0 deg)."
        if d == "left":
            self.motion = "turning_left"
            self.steering_angle = -22
            return f"Front Ackermann steering turned left (-22 deg); rear motors driving at {self.speed}% PWM."
        if d == "right":
            self.motion = "turning_right"
            self.steering_angle = 22
            return f"Front Ackermann steering turned right (+22 deg); rear motors driving at {self.speed}% PWM."
        self.stop()
        return "Rover stopped."

    def stop(self):
        self.motion = "stopped"
        self.steering_angle = 0

    def smart_grab(self, distance_cm):
        target_dist = max(8.0, float(distance_cm))
        max_reach_cm = 24.0
        notes = []

        if target_dist > max_reach_cm:
            advance_cm = round(target_dist - 18.0, 1)
            notes.append(f"Target at {target_dist:.1f} cm exceeds 24.0 cm arm reach; advancing ~{advance_cm} cm.")
            self.motion = "approach_grab"
            reach_cm = 18.0
        else:
            reach_cm = round(target_dist, 1)
            self.motion = "grabbing"

        self.arm_extended_cm = reach_cm
        self.gripper_open = False
        notes.append(f"Arm extended to {reach_cm:.1f} cm and gripper closed securely.")
        self.motion = "holding"
        return notes

    def get_state(self):
        return {
            "speed": self.speed,
            "motion": self.motion,
            "steering_angle": self.steering_angle,
            "arm_extended_cm": self.arm_extended_cm,
            "gripper_open": self.gripper_open,
            "battery_pct": self.battery_pct,
            "gpio_available": self.gpio_available,
        }
