#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from sensor_msgs.msg import Image
# from std_msgs.msg import Float32MultiArray

from robot_interfaces.msg import TargetInfo

from cv_bridge import CvBridge

import cv2

from robot_vision.perception import Perception


class VisionNode(Node):

    def __init__(self):

        super().__init__('vision_node')

        self.bridge = CvBridge()

        self.perception = Perception()

        # =========================
        # 订阅摄像头
        # =========================

        self.create_subscription(
            Image,
            '/camera_sensor/image_raw',
            self.image_callback,
            10
        )

        # =========================
        # 发布目标信息
        # =========================

        # 标准的Float32MultiArray消息格式
        # self.target_pub = self.create_publisher(
        #     Float32MultiArray,
        #     '/vision/target',
        #     10
        # )

        self.target_pub = self.create_publisher(
            TargetInfo,
            '/vision/target',
            10
        )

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

        # 标准的Float32MultiArray消息格式
        # data = Float32MultiArray()
        
        data = TargetInfo()

        # 标准的Float32MultiArray消息格式
        # data.data = [

        #     float(result["target_found"]),
        #     float(result["target_locked"]),
        #     float(result["arrived"]),
        #     float(result["error"])

        # ]

        data.target_found = float(result["target_found"])
        data.target_locked = float(result["target_locked"]) 
        data.arrived = float(result["arrived"])
        data.error = float(result["error"])


        self.target_pub.publish(data)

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