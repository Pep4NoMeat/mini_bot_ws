#!/usr/bin/env python3

import rclpy

from rclpy.node import Node

# from std_msgs.msg import Float32MultiArray
from robot_interfaces.msg import TargetInfo
from std_msgs.msg import String

from robot_vision.behavior import BehaviorManager


class BehaviorNode(Node):

    def __init__(self):

        super().__init__('behavior_node')

        self.behavior = BehaviorManager()

        # =========================
        # 订阅视觉结果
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
        # 发布机器人状态
        # =========================

        self.state_pub = self.create_publisher(
            String,
            '/robot/state',
            10
        )

        self.front_distance = 999.0

    # =========================
    # 视觉回调
    # =========================

    def vision_callback(self, msg):

        target_found = bool(msg.target_found)

        target_locked = bool(msg.target_locked)

        arrived = bool(msg.arrived)

        error = msg.error

        obstacle = self.front_distance < 0.4

        # =========================
        # 状态机
        # =========================

        state = self.behavior.update(
            target_found,
            target_locked,
            arrived,
            obstacle
        )

        state_msg = String()

        state_msg.data = state

        self.state_pub.publish(state_msg)

        self.get_logger().info(
            f'STATE: {state}'
        )


def main(args=None):

    rclpy.init(args=args)

    node = BehaviorNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':

    main()