#!/usr/bin/env python3

import cv2
import numpy as np

from cv_bridge import CvBridge


class Perception:

    def __init__(self):

        self.bridge = CvBridge()

        # 目标信息
        self.target_found = False

        self.target_area = 0

        self.error = 0

        self.target_x = 0.0
        self.target_y = 0.0

        # 距离信息
        self.front_distance = 999.0
        self.left_distance = 999.0
        self.right_distance = 999.0
        self.target_distance = 999.0

    # =====================================
    # 摄像头处理
    # =====================================
    def process_image(self, msg):

        frame = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding='bgr8'
        )

        hsv = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2HSV
        )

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

        self.target_found = False

        self.target_area = 0

        self.error = 0

        if contours:

            largest = max(
                contours,
                key=cv2.contourArea
            )

            area = cv2.contourArea(largest)

            if area > 2000:

                x, y, w, h = cv2.boundingRect(
                    largest
                )

                cx = x + w // 2

                frame_center = frame.shape[1] // 2

                self.error = cx - frame_center
                
                # ======================================
                # 图像误差 -> 雷达角度
                # ======================================

                width = frame.shape[1]

                ratio = cx / width

                # ======================================
                # 图像位置 -> 目标角度
                # ======================================

                angle = (ratio - 0.5) * np.pi

                distance = self.target_distance

                # ======================================
                # 极坐标 -> 世界坐标
                # ======================================

                self.target_x = distance * np.cos(angle)

                self.target_y = distance * np.sin(angle)

                scan_index = int(
                    ratio * len(self.ranges)
                )

                scan_index = max(
                    0,
                    min(scan_index, len(self.ranges)-1)
                )

                distance = self.ranges[scan_index]

                if not np.isinf(distance):
                    self.target_distance = distance

                self.target_found = True

                self.target_area = area

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x+w, y+h),
                    (0,255,0),
                    2
                )

                cv2.putText(
                    frame,
                    f'Distance: {self.target_distance:.2f}m',
                    (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,255),
                    2
                )

                cv2.putText(
                    frame,
                    f'X: {self.target_x:.2f}',
                    (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255,255,0),
                    2
                )

                cv2.putText(
                    frame,
                    f'Y: {self.target_y:.2f}',
                    (10, 150),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255,255,0),
                    2
                )

        return frame

    # =====================================
    # 雷达处理
    # =====================================
    def process_scan(self, msg):

        self.ranges = msg.ranges = msg.ranges

        total = len(self.ranges)

        middle = total // 2

        front_ranges = self.ranges[
            middle - 20 : middle + 20
        ]

        left_ranges = self.ranges[
            middle + 20 : middle + 100
        ]

        right_ranges = self.ranges[
            middle - 100 : middle - 20
        ]

        def get_valid(region):

            valid = [
                r for r in region
                if not np.isinf(r)
                and not np.isnan(r)
            ]

            return min(valid) if valid else 999.0

        self.front_distance = get_valid(
            front_ranges
        )

        self.left_distance = get_valid(
            left_ranges
        )

        self.right_distance = get_valid(
            right_ranges
        )