from launch import LaunchDescription

from launch_ros.actions import Node


def generate_launch_description():

    avoid_node = Node(
        package='robot_controller',
        executable='avoid_node',
        name='avoid_node',
        output='screen',
        parameters=[
            'config/avoid_params.yaml'
        ]
    )


    return LaunchDescription([
        avoid_node
    ])