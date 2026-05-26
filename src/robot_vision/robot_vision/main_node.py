#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from sensor_msgs.msg import Image
from sensor_msgs.msg import LaserScan

from geometry_msgs.msg import Twist

import cv2

from robot_vision.perception import Perception
from robot_vision.state_machine import StateMachine
from robot_vision.controller import Controller


class RobotNode(Node):

    def __init__(self):

        super().__init__('robot_node')

        self.perception = Perception()

        self.state_machine = StateMachine()

        self.controller = Controller()

        self.timer = self.create_timer(
            0.1,
            self.control_loop
        )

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

    # ===================================
    # 图像
    # ===================================
    def image_callback(self, msg):
        
        self.latest_frame = self.perception.process_image(msg)

        frame = self.perception.process_image(
            msg
        )

        state = self.state_machine.update(
            self.perception
        )

        # ===============================
        # SEARCH
        # ===============================
        if state == "SEARCH":

            twist = self.controller.search()

        # ===============================
        # TRACK
        # ===============================
        elif state == "TRACK":

            twist = self.controller.track(
                self.perception.error
            )

        # ===============================
        # ARRIVED
        # ===============================
        elif state == "ARRIVED":

            twist = self.controller.arrived()

        # ===============================
        # AVOID
        # ===============================
        elif state == "AVOID":

            twist, direction = self.controller.avoid(
                self.perception.left_distance,
                self.perception.right_distance,
                self.state_machine.avoid_direction
            )

            self.state_machine.avoid_direction = direction

        self.cmd_pub.publish(twist)

        # 显示状态
        cv2.putText(
            frame,
            f'STATE: {state}',
            (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,255),
            2
        )

        cv2.imshow("Robot View", frame)

        cv2.waitKey(1)

    def control_loop(self):

        # 还没收到图像
        if not hasattr(self, 'latest_frame'):
            return

        frame = self.latest_frame

        state = self.state_machine.update(
            self.perception
        )

        # =========================
        # SEARCH
        # =========================
        if state == "SEARCH":

            twist = self.controller.search()

        # =========================
        # TRACK
        # =========================
        elif state == "TRACK":

            twist = self.controller.track(
                self.perception.error
            )

        # =========================
        # ARRIVED
        # =========================
        elif state == "ARRIVED":

            twist = self.controller.arrived()

        # =========================
        # AVOID
        # =========================
        elif state == "AVOID":

            twist, direction = self.controller.avoid(
                self.perception.left_distance,
                self.perception.right_distance,
                self.state_machine.avoid_direction
            )

            self.state_machine.avoid_direction = direction

        # 发布速度
        self.cmd_pub.publish(twist)

        # UI
        cv2.putText(
            frame,
            f'STATE: {state}',
            (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,255),
            2
        )

        cv2.imshow("Robot View", frame)

        cv2.waitKey(1)


def main(args=None):

    rclpy.init(args=args)

    node = RobotNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()