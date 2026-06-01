from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    return LaunchDescription([

        Node(
            package='robot_vision',
            executable='vision_node',
            name='vision_node'
        ),

        Node(
            package='robot_vision',
            executable='behavior_node',
            name='behavior_node'
        ),

        Node(
            package='robot_vision',
            executable='control_node',
            name='control_node'
        )

    ])