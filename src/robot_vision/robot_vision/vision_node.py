#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from sensor_msgs.msg import Image
from std_msgs.msg import String

from robot_interfaces.msg import TargetInfo

from cv_bridge import CvBridge

import cv2

from robot_vision.perception import Perception


class VisionNode(Node):

    def __init__(self):

        super().__init__('vision_node')

        self.bridge = CvBridge()

        self.perception = Perception()

        self.state = "SEARCH"

        self.front_distance = 999.0

        self.avoid_direction = "NONE"

        # =========================
        # 订阅机器人状态
        # =========================
        self.create_subscription(
            String,
            "/robot/state",
            self.state_callback,
            10
        )

        # =========================
        # 订阅摄像头
        # =========================

        self.create_subscription(
            Image,
            '/camera_sensor/image_raw',
            self.image_callback,
            10
        )

        self.target_pub = self.create_publisher(
            TargetInfo,
            '/vision/target',
            10
        )

    def state_callback(self,msg):

        self.state = msg.data

    # =========================
    # 图像回调
    # =========================

    def image_callback(self, msg):

        frame = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding='bgr8'
        )

        result = self.perception.process(frame)

        # =================================
        # 打包数据
        # =================================
        
        data = TargetInfo()

        data.target_found = result["target_found"]
        data.target_locked = result["target_locked"]
        data.arrived = result["arrived"]
        data.error = float(result["error"])


        self.target_pub.publish(data)

        frame = result["debug_frame"]

        cv2.putText(
            frame,
            f"State: {self.state}",
            (10,70),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255,255,0),
            2
        )

        cv2.putText(
            frame,
            f'Error: {result["error"]}',
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        # =================================
        # 显示图像
        # =================================

        cv2.imshow(
            "Vision Node",
            result["debug_frame"]
        )

        cv2.waitKey(1)


def main(args=None):

    rclpy.init(args=args)

    node = VisionNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':

    main()