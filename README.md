# Verdant Rover

Gesture-based teleoperation of an agricultural mobile robot with LiDAR-based motion protection in ROS 2 and Gazebo Ignition.

<img width="1920" height="1080" alt="Screenshot (675)" src="https://github.com/user-attachments/assets/f55870bf-5a3d-4677-8d76-f87d8dc2874a" />

Verdant Rover is a four-wheel differential-drive simulation platform operating in **Verdant Grove**, a custom agricultural testing environment. A Windows webcam captures hand gestures, which are classified using MediaPipe hand landmarks and OpenCV. Commands are transmitted over UDP to a ROS 2 controller in WSL2 Ubuntu. The controller checks LiDAR clearance before publishing velocity commands.

## System architecture

```mermaid
flowchart LR
    A[Windows webcam] --> B[MediaPipe + OpenCV]
    B --> C[Gesture classification and temporal filtering]
    C -->|UDP 5005| D[ROS 2 gesture controller]
    E[Gazebo LiDAR /scan] --> D
    D -->|/cmd_vel| F[Verdant Rover]
    F --> G[Gazebo Fortress]
```

## Features

- Five hand gestures for forward, reverse, left, right and stop.
- Five consecutive matching frames required to enable a movement gesture; stop remains immediate.
- Communication and LiDAR-data watchdogs stop commanded motion when input is stale.
- Direction-dependent LiDAR clearance checks override requested motion when obstacles are close.
- Custom lightweight URDF/SDF robot geometry and agricultural world, without external mesh dependencies.

## Requirements

- Windows: Python, OpenCV (`opencv-python`), MediaPipe 0.10.21 (the tested version), webcam.
- WSL2 Ubuntu 22.04: ROS 2 Humble, `rclpy`, Gazebo Fortress (`ign gazebo`), `ros_gz_sim`, `ros_gz_bridge`, `robot_state_publisher` and standard ROS message packages.
- Local Windows-to-WSL UDP connectivity on port 5005.

## Run the simulation

In Ubuntu, clone this repository and start Gazebo:

```bash
cd ~
git clone https://github.com/Rosemar4/Verdant-Rover.git
cd Verdant-Rover
source /opt/ros/humble/setup.bash
LIBGL_ALWAYS_SOFTWARE=1 ros2 launch ./verdant_grove.launch.py
```

Software rendering is a WSL2 graphics workaround; omit the environment variable if hardware rendering works. Stop other simulations/controllers using the same ROS topics and port.

In a second Ubuntu terminal:

```bash
cd ~/Verdant-Rover
source /opt/ros/humble/setup.bash
ros2 topic hz /scan
```

Confirm LiDAR data, stop the measurement with Ctrl+C, then run:

```bash
python3 gesture_controller.py
```

In Ubuntu, run `hostname -I` to obtain the WSL IP address. Copy `gesture_sender.py` to Windows (or open it through the WSL filesystem), and update its `WSL_IP` setting to the current Ubuntu address. From Windows PowerShell, navigate to the script directory and run:

```powershell
python gesture_sender.py
```

Press `q` in the webcam window to exit.

## Controls

| Gesture | Command |
| --- | --- |
| Thumbs up | Forward |
| Thumbs down | Backward |
| Victory sign | Rotate left |
| Index finger up | Rotate right |
| Open palm or no hand | Stop |

## Validation and limitations

The initial GestureFarm prototype demonstrated Windows-to-WSL communication, real-time gesture-controlled motion, temporal filtering, stale-input handling and a front-obstacle override in Gazebo. The redesigned Verdant Rover and Verdant Grove world have launched successfully. Full end-to-end regression testing in the new world and quantitative performance measurements are planned. Gesture classification can still be sensitive to hand pose, and software rendering can reduce LiDAR update rates. The watchdogs and clearance rules are simulation safeguards, not a certified physical robot safety system. The simulated camera housing and emergency-stop button are decorative.

## Project structure

```text
verdant_rover.urdf       ROS robot description
verdant_rover.sdf        Gazebo robot model
verdant_grove.sdf        Custom agricultural world
verdant_grove.launch.py  ROS 2 simulation launch
gesture_sender.py       Windows vision and UDP sender
gesture_controller.py   ROS 2 motion and LiDAR controller
```

The robot's original drive and sensor configuration builds on [farm_bot](https://github.com/Rosemar4/farm_bot). The demonstration video and evaluation results will be added after testing.
