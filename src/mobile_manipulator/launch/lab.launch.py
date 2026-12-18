from pathlib import Path

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, Shutdown
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def after_spawn(event, context):
    if event.returncode != 0:
        return [Shutdown(reason="Не удалось добавить робота в Gazebo")]
    if IfCondition(LaunchConfiguration("sitl")).evaluate(context):
        return [ExecuteProcess(
            cmd=["xterm", "-T", "Rover / MAVProxy", "-e", "./sitl-start.sh"],
            on_exit=Shutdown(reason="MAVProxy закрыт"),
        )]


def generate_launch_description():
    share = Path(get_package_share_directory("mobile_manipulator"))
    robot = xacro.process_file(str(share / "urdf" / "robot.urdf.xacro")).toxml()

    # [ — из Gazebo, ] — из ROS. Колёсами управляет только ArduPilot.
    topics = [
        "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
        "/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model",
        "/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V",
    ]
    for i in range(1, 7):
        topics.append(f"/arm/j{i}@std_msgs/msg/Float64]gz.msgs.Double")

    return LaunchDescription([
        DeclareLaunchArgument("sitl", default_value="false"),
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="true"),
        ExecuteProcess(
            cmd=["gz", "sim", "-s", "-r", str(share / "worlds" / "lab.sdf")],
            output="screen",
            on_exit=Shutdown(reason="Gazebo остановлен"),
        ),
        ExecuteProcess(
            cmd=["gz", "sim", "-g", "--gui-config", str(share / "config" / "gazebo.config")],
            condition=IfCondition(LaunchConfiguration("gui")),
            on_exit=Shutdown(reason="Окно Gazebo закрыто"),
        ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": robot, "use_sim_time": True}],
        ),
        Node(
            package="ros_gz_sim",
            executable="create",
            on_exit=after_spawn,
            arguments=["-topic", "/robot_description", "-name", "wildthumper", "-z", "0.001"],
            output="screen",
        ),
        Node(
            package="ros_gz_bridge",
            executable="parameter_bridge",
            arguments=topics,
            parameters=[{"use_sim_time": True}],
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", str(share / "config" / "lab.rviz")],
            parameters=[{"use_sim_time": True}],
            condition=IfCondition(LaunchConfiguration("rviz")),
        ),
    ])
