# Wiring Summary

![Project GIZMO Wiring Diagram](../assets/gizmo_wiring_diagram.png)

- **Power Bank (5V) ->** Raspberry Pi + Touchscreen
- **Drone Li-Po Battery ->** Motor Driver (for rear DC gear motors) and 5V–6V UBEC regulator -> `PCA9685` Servo Driver (for front steering servo + robotic arm servos)
- **Common Ground (`GND`) ->** Connected across Raspberry Pi, Motor Driver, and `PCA9685`
- **Signals ->** `I2C (SDA/SCL)` from Raspberry Pi to `PCA9685`; `GPIO` control pins from Raspberry Pi to Motor Driver
