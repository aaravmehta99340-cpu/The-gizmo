#include <Servo.h>

Servo steerServo;
Servo armBaseServo;
Servo armElbowServo;
Servo gripperServo;

const int PIN_STEER = 3;
const int PIN_BASE = 5;
const int PIN_ELBOW = 6;
const int PIN_GRIPPER = 9;

void setup() {
  Serial.begin(115200);
  steerServo.attach(PIN_STEER);
  armBaseServo.attach(PIN_BASE);
  armElbowServo.attach(PIN_ELBOW);
  gripperServo.attach(PIN_GRIPPER);

  steerServo.write(90);
  armBaseServo.write(90);
  armElbowServo.write(90);
  gripperServo.write(60);

  Serial.println("GIZMO Servo Calibrator Ready");
  Serial.println("Commands: S<angle>, B<angle>, E<angle>, G<angle> (e.g. S90, G40)");
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.length() < 2) return;
    char axis = toupper(cmd.charAt(0));
    int angle = constrain(cmd.substring(1).toInt(), 0, 180);

    if (axis == 'S') {
      steerServo.write(angle);
      Serial.print("Steering -> "); Serial.println(angle);
    } else if (axis == 'B') {
      armBaseServo.write(angle);
      Serial.print("Arm Base -> "); Serial.println(angle);
    } else if (axis == 'E') {
      armElbowServo.write(angle);
      Serial.print("Arm Elbow -> "); Serial.println(angle);
    } else if (axis == 'G') {
      gripperServo.write(angle);
      Serial.print("Gripper -> "); Serial.println(angle);
    }
  }
}
