from geometry_msgs.msg import Twist


class Controller:

    def get_cmd(
        self,
        state,
        error,
        front_distance,
        left_distance,
        right_distance,
        avoid_direction
    ):

        twist = Twist()

        # ======================
        # SEARCH
        # ======================
        if state == "SEARCH":

            twist.angular.z = 0.2

        # ======================
        # TRACK
        # ======================
        elif state == "TRACK":

            # 简单比例控制
            kp = 0.002

            twist.angular.z = -kp * error

            # 限幅
            if twist.angular.z > 0.5:
                twist.angular.z = 0.5

            if twist.angular.z < -0.5:
                twist.angular.z = -0.5

            twist.linear.x = 0.12

        # ======================
        # AVOID
        # ======================
        elif state == "AVOID":

            wall_distance = 0.5

            # 前面太近
            if front_distance < 0.35:

                twist.linear.x = 0.0

                if avoid_direction == "LEFT":
                    twist.angular.z = 0.5
                else:
                    twist.angular.z = -0.5

            # 沿墙
            else:

                twist.linear.x = 0.10

                if avoid_direction == "LEFT":

                    error_wall = left_distance - wall_distance

                    twist.angular.z = -error_wall

                else:

                    error_wall = right_distance - wall_distance

                    twist.angular.z = error_wall

                # 限幅
                if twist.angular.z > 0.3:
                    twist.angular.z = 0.3

                if twist.angular.z < -0.3:
                    twist.angular.z = -0.3

        # ======================
        # ARRIVED
        # ======================
        elif state == "ARRIVED":

            twist.linear.x = 0.0
            twist.angular.z = 0.0

        return twist