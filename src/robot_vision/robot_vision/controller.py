from geometry_msgs.msg import Twist


class Controller:

    def search(self):

        twist = Twist()

        twist.angular.z = -0.2

        return twist

    def track(self, error):

        twist = Twist()

        if error > 80:

            twist.angular.z = -0.3

        elif error < -80:

            twist.angular.z = 0.3

        else:

            twist.linear.x = 0.12

        return twist

    def arrived(self):

        return Twist()

    def avoid(
        self,
        left_distance,
        right_distance,
        avoid_direction
    ):

        twist = Twist()

        if avoid_direction is None:

            if left_distance > right_distance:
                avoid_direction = "LEFT"
            else:
                avoid_direction = "RIGHT"

        if avoid_direction == "LEFT":

            twist.linear.x = 0.05
            twist.angular.z = 0.4

        else:

            twist.linear.x = 0.05
            twist.angular.z = -0.4

        return twist, avoid_direction