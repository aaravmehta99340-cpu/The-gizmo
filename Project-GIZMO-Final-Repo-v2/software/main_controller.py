import time

# PCA9685 Servo Driver Channels
STEERING_CHANNEL = 0      # Front MG996R 180-degree Ackermann steering servo
ARM_BASE_CHANNEL = 1
ARM_SHOULDER_CHANNEL = 2
ARM_ELBOW_CHANNEL = 3
ARM_GRIPPER_CHANNEL = 4

# Calibrated Front Steering Angles
STEER_CENTER = 90
STEER_LEFT = 55
STEER_RIGHT = 125


class GizmoController:
    def __init__(self, simulation=True):
        self.simulation = simulation
        if not simulation:
            from adafruit_servokit import ServoKit
            self.kit = ServoKit(channels=16)
            self.center_steering()

    def set_steering(self, angle):
        angle = max(STEER_LEFT, min(STEER_RIGHT, int(angle)))
        if self.simulation:
            print(f"Steering angle: {angle}")
        else:
            self.kit.servo[STEERING_CHANNEL].angle = angle

    def center_steering(self):
        self.set_steering(STEER_CENTER)

    def pickup_sequence(self):
        steps = [
            (ARM_GRIPPER_CHANNEL, 35, "Open gripper"),
            (ARM_SHOULDER_CHANNEL, 120, "Lower shoulder"),
            (ARM_ELBOW_CHANNEL, 110, "Extend elbow"),
            (ARM_GRIPPER_CHANNEL, 105, "Close gripper"),
            (ARM_SHOULDER_CHANNEL, 75, "Lift arm"),
        ]
        for ch, angle, note in steps:
            if self.simulation:
                print(f"{note} -> Channel {ch}: {angle}")
            else:
                self.kit.servo[ch].angle = angle
            time.sleep(0.3)


if __name__ == "__main__":
    bot = GizmoController(simulation=True)
    bot.set_steering(STEER_LEFT)
    bot.center_steering()
    bot.pickup_sequence()
