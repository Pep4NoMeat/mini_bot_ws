import cv2
import numpy as np


class Perception:

    def process(self, frame):

        result = {
            "target_found": False,
            "target_locked": False,
            "arrived": False,
            "error": 0,
            "debug_frame": frame
        }

        hsv = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2HSV
        )

        # ======================================
        # 绿色HSV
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

        # ======================================
        # 没找到目标
        # ======================================

        if not contours:

            return result

        largest_contour = max(
            contours,
            key=cv2.contourArea
        )

        area = cv2.contourArea(
            largest_contour
        )

        # 小噪声过滤
        if area < 2000:

            return result

        result["target_found"] = True

        x, y, w, h = cv2.boundingRect(
            largest_contour
        )

        # ======================================
        # 画框
        # ======================================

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

        result["error"] = error

        # ======================================
        # 是否锁定目标
        # ======================================

        if abs(error) < 120:

            result["target_locked"] = True

        # ======================================
        # 是否到达
        # ======================================

        if area > 100000:

            result["arrived"] = True

        # ======================================
        # 显示文字
        # ======================================

        cv2.putText(
            frame,
            f'Error: {error}',
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        result["debug_frame"] = frame

        return result