from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue
import os

def generate_launch_description():
    # ========== 1. 机器人模型描述 ==========
    pkg_path = get_package_share_directory("cpp06_urdf")
    model_path = os.path.join(pkg_path, "urdf/xacro", "car.urdf.xacro")
    robot_description = ParameterValue(Command(["xacro ", model_path]), value_type=str)

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description}]
    )

    # ========== 2. 启动 Gazebo ==========
    # tb3_gazebo_share = get_package_share_directory('turtlebot3_gazebo')
    # world_path = os.path.join(tb3_gazebo_share, 'worlds', 'turtlebot3_world.world')

    # your_pkg = get_package_share_directory("cpp06_urdf")
    # world_path = os.path.join(your_pkg, "worlds", "color_detect_world.world")

    # world_path = "/home/yyj/mini_bot_ws/src/cpp06_urdf/worlds/color_detect_world.world"

    world_path = "/home/yyj/mini_bot_ws/src/cpp06_urdf/worlds/slam_world.world"

    gazebo = ExecuteProcess(
        cmd=[
            "ros2", "launch", "gazebo_ros", "gazebo.launch.py",
            "world:=" + world_path
        ],
        output="screen"
    )

    # ========== 3. 生成机器人 ==========
    spawn_entity = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-topic", "robot_description",
            "-entity", "mini_car",
            "-x", "0.0",
            "-y", "0.0",
            "-z", "0.0"
        ],
        output="screen"
    )

    # =======================
    # 这里加 EKF 节点
    # =======================
    ekf_params = os.path.join(
        get_package_share_directory("cpp06_urdf"),
        "config",
        "ekf.yaml"
    )

    ekf_node = Node(
        package="robot_localization",
        executable="ekf_node",
        name="ekf_filter_node",
        output="screen",
        parameters=[ekf_params]
    )

    return LaunchDescription([
        robot_state_publisher,
        gazebo,
        spawn_entity,
        ekf_node  # <-- 加入启动列表
    ])