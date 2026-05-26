#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from sensor_msgs.msg import LaserScan

from geometry_msgs.msg import Twist

from cv_bridge import CvBridge

import cv2
import numpy as np


class ColorDetect(Node):

    def __init__(self):

        super().__init__('color_detect')

        # 摄像头订阅
        self.subscription = self.create_subscription(
            Image,
            '/camera_sensor/image_raw',
            self.image_callback,
            10
        )

        # 激光订阅
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        # 速度发布
        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.bridge = CvBridge()

        # 状态
        self.state = "SEARCH"

        # 前方距离
        self.front_distance = 999.0

        # 转向记忆
        self.avoid_direction = None

    # ======================================
    # 激光回调
    # ======================================
    def scan_callback(self, msg):

        ranges = msg.ranges
        total = len(ranges)
        middle = total // 2  # 正前方索引

        # ======================
        # 1. 定义三个区域范围
        # ======================
        # 正前方：中间左右各20个点
        front_ranges = ranges[middle - 20 : middle + 20]
        # 左侧：雷达左半圈前部区域
        left_ranges  = ranges[middle + 20 : middle + 100]
        # 右侧：雷达右半圈前部区域
        right_ranges = ranges[middle - 100 : middle - 20]

        # ======================
        # 2. 过滤无效值工具函数
        # ======================
        def get_valid(region):
            valid = [r for r in region if not np.isinf(r) and not np.isnan(r)]
            return min(valid) if valid else 999.0

        # ======================
        # 3. 计算前、左、右距离
        # ======================
        self.front_distance = get_valid(front_ranges)
        self.left_distance  = get_valid(left_ranges)
        self.right_distance = get_valid(right_ranges)
    # ======================================
    # 图像回调
    # ======================================
    def image_callback(self, msg):

        frame = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding='bgr8'
        )

        hsv = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2HSV
        )

        # ======================================
        # 绿色HSV范围
        # ======================================
        lower_green = np.array([40, 40, 40])
        upper_green = np.array([80, 255, 255])

        mask = cv2.inRange(
            hsv,
            lower_green,
            upper_green
        )

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_TREE,
            cv2.CHAIN_APPROX_SIMPLE
        )

        twist = Twist()

        # ======================================
        # 检测到目标
        # ======================================
        if contours:

            largest_contour = max(
                contours,
                key=cv2.contourArea
            )

            area = cv2.contourArea(
                largest_contour
            )

            # 过滤小噪声
            if area > 2000:

                x, y, w, h = cv2.boundingRect(
                    largest_contour
                )

                # 画框
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cx = x + w // 2

                frame_center = frame.shape[1] // 2

                error = cx - frame_center

                # ======================================
                # 是否真正锁定目标
                # ======================================
                target_locked = abs(error) < 120

                # 显示误差
                cv2.putText(
                    frame,
                    f'Error: {error}',
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                # ======================================
                # 到达目标
                # ======================================
                if area > 100000:

                    self.state = "ARRIVED"

                # ======================================
                # 避障状态
                # ======================================
                elif (
                    self.state != "AVOID"
                    and self.front_distance < 0.4
                ):

                    self.state = "AVOID"

                # ======================================
                # 避障结束
                # ======================================
                elif (
                    self.state == "AVOID"
                    and self.front_distance > 0.7
                ):

                    self.state = "TRACK"

                # ======================================
                # 真正锁定目标后才TRACK
                # ======================================
                elif target_locked:

                    self.state = "TRACK"

                # ======================================
                # 否则继续SEARCH
                # ======================================
                else:

                    self.state = "SEARCH"

                # ======================================
                # ARRIVED
                # ======================================
                if self.state == "ARRIVED":

                    cv2.putText(
                        frame,
                        'ARRIVED',
                        (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 255),
                        2
                    )

                    twist.linear.x = 0.0
                    twist.angular.z = 0.0

                # ======================================
                # AVOID
                # ======================================
                elif self.state == "AVOID":

                    cv2.putText(
                        frame,
                        'AVOID',
                        (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 0, 255),
                        2
                    )

                    if self.avoid_direction == None:
                        if self.left_distance > self.right_distance:
                            self.avoid_direction = "LEFT"
                        else:
                            self.avoid_direction = "RIGHT"

                    # =========================
                    # 左边更空
                    # =========================
                    if self.avoid_direction == "LEFT":

                        cv2.putText(
                            frame,
                            'TURN LEFT',
                            (10, 110),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (255, 255, 255),
                            2
                        )

                        twist.linear.x = 0.05
                        twist.angular.z = 0.4

                    # =========================
                    # 右边更空
                    # =========================
                    else:

                        cv2.putText(
                            frame,
                            'TURN RIGHT',
                            (10, 110),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (255, 255, 255),
                            2
                        )

                        twist.linear.x = 0.05
                        twist.angular.z = -0.4

                # ======================================
                # TRACK
                # ======================================
                elif self.state == "TRACK":

                    cv2.putText(
                        frame,
                        'TRACK',
                        (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (255, 0, 0),
                        2
                    )

                    # 左右修正
                    if error > 80:

                        twist.angular.z = -0.3

                    elif error < -80:

                        twist.angular.z = 0.3

                    else:

                        twist.linear.x = 0.12

                # ======================================
                # SEARCH
                # ======================================
                elif self.state == "SEARCH":

                    cv2.putText(
                        frame,
                        'SEARCH',
                        (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (255, 255, 0),
                        2
                    )

                    # 继续旋转寻找
                    twist.angular.z = -0.2

            else:

                # =========================
                # 正在避障
                # 不要丢失状态
                # =========================
                if self.state == "AVOID":

                    pass

                else:

                    self.state = "SEARCH"

                    cv2.putText(
                        frame,
                        'SEARCH',
                        (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (255, 255, 0),
                        2
                    )

                    twist.angular.z = -0.2

        # ======================================
        # 完全没找到目标
        # ======================================
        else:

            # 如果正在避障
            # 不允许进入SEARCH
            if self.state == "AVOID":

                # 继续避障
                pass

            else:
                self.state = "SEARCH"

                cv2.putText(
                    frame,
                    'SEARCH',
                    (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 255, 0),
                    2
                )

                # 原地搜索
                twist.angular.z = -0.2

        # ======================================
        # 发布速度
        # ======================================
        self.cmd_pub.publish(twist)

        # ======================================
        # 显示图像
        # ======================================
        cv2.imshow(
            "Color Detect",
            frame
        )

        cv2.waitKey(1)


def main(args=None):

    rclpy.init(args=args)

    node = ColorDetect()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()