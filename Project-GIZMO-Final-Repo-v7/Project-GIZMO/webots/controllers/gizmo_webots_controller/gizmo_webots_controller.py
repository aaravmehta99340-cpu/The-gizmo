from controller import Robot

robot = Robot()
timestep = int(robot.getBasicTimeStep())
camera = robot.getDevice("camera")
if camera:
    camera.enable(timestep)

print("GIZMO Webots 3D Controller Active!")
while robot.step(timestep) != -1:
    pass
