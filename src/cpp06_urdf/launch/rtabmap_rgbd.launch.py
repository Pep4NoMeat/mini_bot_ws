from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    rtabmap = Node(
        package="rtabmap_slam",
        executable="rtabmap",
        name="rtabmap",
        output="screen",
        parameters=[{
            "frame_id": "base_footprint",
            "subscribe_depth": True,
            "subscribe_rgb": True,
            "subscribe_scan": True,
            "approx_sync": True,
            "use_sim_time": True,
        }],
        remappings=[
            ("rgb/image", "/camera_sensor/image_raw"),
            ("depth/image", "/camera_sensor/depth/image_raw"),
            ("rgb/camera_info", "/camera_sensor/camera_info"),
            ("scan", "/scan"),
        ]
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        output="screen"
    )

    return LaunchDescription([
        rtabmap,
        rviz
    ])