from launch import LaunchDescription
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    pkg_path = get_package_share_directory("robot_description")

    config_dir = os.path.join(pkg_path, "config")


    cartographer_node = Node(

        package="cartographer_ros",

        executable="cartographer_node",

        name="cartographer_node",

        output="screen",

        arguments=[
            "-configuration_directory", config_dir,
            "-configuration_basename", "my_robot_2d.lua"
        ],

        parameters=[
            {"use_sim_time": True}
        ]
    )


    occupancy_grid_node = Node(

        package="cartographer_ros",

        executable="cartographer_occupancy_grid_node",

        name="occupancy_grid_node",

        output="screen",

        arguments=[
            "-resolution", "0.05"
        ],
        
        parameters=[
            {"use_sim_time": True}
        ]
    )


    return LaunchDescription([

        cartographer_node,

        occupancy_grid_node

    ])