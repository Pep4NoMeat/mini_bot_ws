import cv2
import numpy as np

from cv_bridge import CvBridge


class Perception:

    def __init__(self):

        self.bridge = CvBridge()

        self.front_distance = 999.0
        self.left_distance = 999.0
        self.right_distance = 999.0

    # ======================================
    # 雷达处理
    # ======================================

    def process_scan(self, msg):

        ranges = msg.ranges

        total = len(ranges)

        middle = total // 2

        front_ranges = ranges[middle - 20 : middle + 20]

        left_ranges = ranges[middle + 20 : middle + 100]

        right_ranges = ranges[middle - 100 : middle - 20]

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

    # ======================================
    # 图像处理
    # ======================================

    def process(self, frame):

        result = {
            "target_found": False,
            "target_locked": False,
            "arrived": False,
            "error": 0.0,
            "debug_frame": frame
        }

        hsv = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2HSV
        )

        lower_green = np.array(
            [40, 40, 40]
        )

        upper_green = np.array(
            [80, 255, 255]
        )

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

        if not contours:
            return result

        largest_contour = max(
            contours,
            key=cv2.contourArea
        )

        area = cv2.contourArea(
            largest_contour
        )

        if area < 2000:
            return result

        result["target_found"] = True

        x, y, w, h = cv2.boundingRect(
            largest_contour
        )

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

        if abs(error) < 120:

            result["target_locked"] = True

        if area > 100000:

            result["arrived"] = True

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