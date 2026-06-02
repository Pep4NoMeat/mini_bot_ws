#!/usr/bin/env python3

import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from robot_interfaces.msg import TargetInfo
from sensor_msgs.msg import LaserScan
from robot_interfaces.msg import RobotState

from robot_vision.behavior import BehaviorManager

import numpy as np

class BehaviorNode(Node):

    def __init__(self):

        super().__init__('behavior_node')

        self.behavior = BehaviorManager()

        # 变量初始化
        self.target_found = False
        self.target_locked = False
        self.arrived = False
        self.front_distance = 999.0
        self.left_distance = 999.0
        self.right_distance = 999.0
        self.state = "SEARCH"
        self.avoid_direction = "LEFT"


        # =========================
        # 订阅传感器数据
        # =========================
        self.create_subscription(
            LaserScan,
            '/scan',
            self.laser_callback,
            qos_profile_sensor_data
        )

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
            RobotState,
            '/robot/state',
            10
        )

        # =========================
        # 定时器状态机
        # =========================

        self.timer = self.create_timer(0.1, self.run_state_machine)

        
    def get_avoid_direction(self):
        # 左边更远 → 向左避障
        if self.left_distance > self.right_distance:
            return "LEFT"
        # 右边更远 → 向右避障
        else:
            return "RIGHT"

    def vision_callback(self, msg):
        
        self.target_found = bool(msg.target_found)
        self.target_locked = bool(msg.target_locked)
        self.arrived = bool(msg.arrived)


    # =========================
    # 激光回调
    # =========================

    def laser_callback(self, msg):

        def get_valid(region):
            valid = [r for r in region if 0.1 < r < 10.0 and not np.isinf(r) and not np.isnan(r)]
            return min(valid) if valid else 999.0

        total = len(msg.ranges)
        middle = total // 2

        front_ranges = msg.ranges[middle - 20 : middle + 20]
        left_ranges = msg.ranges[middle + 20 : middle + 100]
        right_ranges = msg.ranges[middle - 100 : middle - 20]

        self.front_distance = get_valid(front_ranges)
        self.left_distance = get_valid(left_ranges)
        self.right_distance = get_valid(right_ranges)

    # =========================
    # 计时器状态机运行
    # =========================

    def run_state_machine(self):
        
        obstacle = self.front_distance < 0.4

        self.state = self.behavior.update(
            self.target_found,
            self.target_locked,
            self.arrived,
            obstacle
        )

        self.avoid_direction = self.get_avoid_direction() 

        # 打包状态消息    
        pub_msg = RobotState()
        pub_msg.state = self.state
        pub_msg.avoid_direction = self.avoid_direction
        pub_msg.front_distance = self.front_distance
        pub_msg.left_distance = self.left_distance
        pub_msg.right_distance = self.right_distance
        self.state_pub.publish(pub_msg)


def main(args=None):

    rclpy.init(args=args)

    node = BehaviorNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':

    main()