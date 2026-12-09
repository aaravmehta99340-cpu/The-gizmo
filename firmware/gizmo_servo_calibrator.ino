#include <Servo.h>

Servo steerServo;
Servo armBaseServo;
Servo armShoulderServo;
Servo armElbowServo;
Servo gripperServo;

// Arduino Uno / Nano servo signal pins
const int PIN_STEER = 3;
const int PIN_BASE = 5;
const int PIN_SHOULDER = 10; // Optional 5th servo (arm shoulder)
const int PIN_ELBOW = 6;
const int PIN_GRIPPER = 9;

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(50);

  steerServo.attach(PIN_STEER);
  armBaseServo.attach(PIN_BASE);
  armShoulderServo.attach(PIN_SHOULDER);
  armElbowServo.attach(PIN_ELBOW);
  gripperServo.attach(PIN_GRIPPER);

  steerServo.write(90);
  armBaseServo.write(90);
  armShoulderServo.write(90);
  armElbowServo.write(90);
  gripperServo.write(60);

  Serial.println("GIZMO Servo Calibrator Ready (v10)");
  Serial.println("Commands: S<angle>, B<angle>, H<angle>, E<angle>, G<angle> (e.g. S90, G40)");
}

bool parseAngle(const String& numStr, int& outAngle) {
  if (numStr.length() == 0) return false;
  for (unsigned int i = 0; i < numStr.length(); i++) {
    if (!isDigit(numStr.charAt(i))) return false;
  }
  outAngle = constrain(numStr.toInt(), 0, 180);
  return true;
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.length() < 2) return;

    char axis = toupper(cmd.charAt(0));
    String numPart = cmd.substring(1);
    numPart.trim();

    int angle = 0;
    if (!parseAngle(numPart, angle)) {
      Serial.print("ERR invalid angle: ");
      Serial.println(cmd);
      return;
    }

    if (axis == 'S') {
      steerServo.write(angle);
      Serial.print("Steering (Pin 3) -> "); Serial.println(angle);
    } else if (axis == 'B') {
      armBaseServo.write(angle);
      Serial.print("Arm Base (Pin 5) -> "); Serial.println(angle);
    } else if (axis == 'H') {
      armShoulderServo.write(angle);
      Serial.print("Arm Shoulder (Pin 10) -> "); Serial.println(angle);
    } else if (axis == 'E') {
      armElbowServo.write(angle);
      Serial.print("Arm Elbow (Pin 6) -> "); Serial.println(angle);
    } else if (axis == 'G') {
      gripperServo.write(angle);
      Serial.print("Gripper (Pin 9) -> "); Serial.println(angle);
    } else {
      Serial.print("ERR unknown axis: ");
      Serial.println(cmd);
    }
  }
}
