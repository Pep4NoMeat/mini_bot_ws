from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    rgbd_odom = Node(
        package='rtabmap_odom',
        executable='rgbd_odometry',
        name='rgbd_odometry',
        output='screen',

        parameters=[{
            'frame_id':'base_footprint',
            'subscribe_depth':True,
            'subscribe_rgb':True,
            'approx_sync':True,
            'use_sim_time':True
        }],

        remappings=[
            ('rgb/image','/camera_sensor/image_raw'),
            ('depth/image','/camera_sensor/depth/image_raw'),
            ('rgb/camera_info','/camera_sensor/camera_info')
        ]
    )

    return LaunchDescription([
        rgbd_odom
    ])