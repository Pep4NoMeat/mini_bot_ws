#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from sensor_msgs.msg import Image
from sensor_msgs.msg import LaserScan

from geometry_msgs.msg import Twist

import cv2

from robot_vision.perception import Perception
from robot_vision.behavior import BehaviorManager
from robot_vision.controller import Controller


class RobotNode(Node):

    def __init__(self):

        super().__init__('robot_node')

        self.perception = Perception()

        self.behavior = BehaviorManager()

        self.controller = Controller()

        self.front_distance = 999.0
        self.left_distance = 999.0
        self.right_distance = 999.0

        self.avoid_direction = None

        # ROS
        self.create_subscription(
            Image,
            '/camera_sensor/image_raw',
            self.image_callback,
            10
        )

        self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

    # ===================================
    # 雷达
    # ===================================
    def scan_callback(self, msg):

        self.perception.process_scan(msg)

        self.front_distance = self.perception.front_distance
        self.left_distance = self.perception.left_distance
        self.right_distance = self.perception.right_distance

    # ===================================
    # 图像
    # ===================================
    def image_callback(self, msg):
        
        frame = self.perception.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding='bgr8'
        )

        # ======================================
        # 感知
        # ======================================

        result = self.perception.process(frame)

        target_found = result["target_found"]
        target_locked = result["target_locked"]
        arrived = result["arrived"]
        error = result["error"]

        # ======================================
        # 行为决策
        # ======================================

        obstacle = self.front_distance < 0.4

        state = self.behavior.update(
            target_found,
            target_locked,
            arrived,
            obstacle
        )

        # ======================================
        # 避障方向记忆
        # ======================================

        if state == "AVOID":

            if self.avoid_direction is None:

                if self.left_distance > self.right_distance:
                    self.avoid_direction = "LEFT"
                else:
                    self.avoid_direction = "RIGHT"

        else:

            self.avoid_direction = None

        # ======================================
        # 控制器输出
        # ======================================

        twist = self.controller.get_cmd(
            state,
            error,
            self.front_distance,
            self.left_distance,
            self.right_distance,
            self.avoid_direction
        )

        # ======================================
        # 发布速度
        # ======================================

        self.cmd_pub.publish(twist)


        cv2.imshow(
            "Robot View",
            result["debug_frame"]
        )

        cv2.waitKey(1)

def main(args=None):

    rclpy.init(args=args)

    node = RobotNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()