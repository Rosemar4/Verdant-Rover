"""Verdant Rover in Verdant Grove (ROS 2 Humble / Gazebo Fortress)."""
from pathlib import Path
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    root = Path(__file__).resolve().parent
    world = root / 'verdant_grove.sdf'
    urdf = root / 'verdant_rover.urdf'
    sdf = root / 'verdant_rover.sdf'
    if not world.is_file():
        raise FileNotFoundError(f'Missing new farm world: {world}')

    return LaunchDescription([
        ExecuteProcess(cmd=['ign', 'gazebo', str(world), '-r'], output='screen'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             name='robot_state_publisher', output='screen',
             parameters=[{'robot_description': urdf.read_text(), 'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-name', 'verdant_rover', '-file', str(sdf),
                        '-x', '0.0', '-y', '0.0', '-z', '0.2']),
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
             arguments=['/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
                        '/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan',
                        '/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
                        '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock']),
    ])
