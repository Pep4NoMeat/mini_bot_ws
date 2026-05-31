#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

from std_msgs.msg import String
# from std_msgs.msg import Float32MultiArray
from robot_interfaces.msg import TargetInfo

from geometry_msgs.msg import Twist

from robot_vision.controller import Controller


class ControlNode(Node):

    def __init__(self):

        super().__init__('control_node')

        self.controller = Controller()

        # =========================
        # 当前状态
        # =========================

        self.state = "SEARCH"

        self.error = 0.0

        self.front_distance = 999.0
        self.left_distance = 999.0
        self.right_distance = 999.0

        self.avoid_direction = None

        # =========================
        # 订阅机器人状态
        # =========================

        self.create_subscription(
            String,
            '/robot/state',
            self.state_callback,
            10
        )

        # =========================
        # 订阅视觉信息
        # =========================

        # self.create_subscription(
        #     Float32MultiArray,
        #     '/vision/target',
        #     self.vision_callback,
        #     10
        # )

        self.create_subscription(
            TargetInfo,
            '/vision/target',
            self.vision_callback,
            10
        )

        # =========================
        # 发布速度
        # =========================

        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        # =========================
        # 控制循环
        # =========================

        self.timer = self.create_timer(
            0.1,
            self.control_loop
        )

    # =========================
    # 状态
    # =========================

    def state_callback(self, msg):

        self.state = msg.data

    # =========================
    # 视觉数据
    # =========================

    def vision_callback(self, msg):

        self.error = msg.error

    # =========================
    # 控制循环
    # =========================

    def control_loop(self):

        # =========================
        # AVOID方向记忆
        # =========================

        if self.state == "AVOID":

            if self.avoid_direction is None:

                self.avoid_direction = "LEFT"

        else:

            self.avoid_direction = None

        # =========================
        # 控制输出
        # =========================

        twist = self.controller.get_cmd(
            self.state,
            self.error,
            self.front_distance,
            self.left_distance,
            self.right_distance,
            self.avoid_direction
        )

        self.cmd_pub.publish(twist)

        self.get_logger().info(
            f'STATE: {self.state}'
        )


def main(args=None):

    rclpy.init(args=args)

    node = ControlNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':

    main()