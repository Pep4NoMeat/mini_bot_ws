from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():

    robot_description_dir = get_package_share_directory(
        'robot_description'
    )

    robot_navigation_dir = get_package_share_directory(
        'robot_navigation'
    )

    # Gazebo launch
    gazebo_launch = os.path.join(
        robot_description_dir,
        'launch',
        'gazebo.launch.py'
    )

    # Nav2 参数文件
    nav2_params = os.path.join(
        robot_navigation_dir,
        'config',
        'my_nav2.yaml'
    )

    # 地图
    map_file = os.path.join(
        robot_description_dir,
        'maps',
        'slam_map.yaml'
    )

    # Nav2 bringup
    nav2_launch = os.path.join(
        get_package_share_directory('nav2_bringup'),
        'launch',
        'bringup_launch.py'
    )

    return LaunchDescription([

        # 1. 启动 Gazebo
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                gazebo_launch
            )
        ),

        # 2. 启动 RViz
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=[
                '-d',
                '/opt/ros/humble/share/nav2_bringup/rviz/nav2_default_view.rviz'
            ],
            output='screen'
        ),

        # 3. 最后启动 Nav2
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                nav2_launch
            ),
            launch_arguments={
                'map': map_file,
                'use_sim_time': 'true',
                'params_file': nav2_params,
            }.items()
        ),
    ])