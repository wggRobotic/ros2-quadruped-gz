# How to test ?
Position controll:
```bash
ros2 launch quadruped_gz robodog_pos.py
```
Send test values:
```bash
ros2 topic pub /joint_trajectory_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory "
joint_names:
- FL
- FL_leg
- FL_foot
- FR
- FR_leg
- FR_foot
- BL
- BL_leg
- BL_foot
- BR
- BR_leg
- BR_foot
points:
- positions: [0.2, -0.5, 0.7,  0.2, -0.5, 0.7,  0.2, -0.5, 0.7,  0.2, -0.5, 0.7]
  time_from_start: {sec: 1}
"
