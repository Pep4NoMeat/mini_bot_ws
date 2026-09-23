from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    map_saver = Node(
        package='nav2_map_server',
        executable='map_saver_cli',
        name='map_saver',
        output='screen',
        arguments=[
            '-f',
            '/home/yyj/mini_bot_ws/src/robot_description/maps/slam_map'
        ],
        parameters=[
            {'use_sim_time': True}
        ]
    )

    return LaunchDescription([
        map_saver
    ])