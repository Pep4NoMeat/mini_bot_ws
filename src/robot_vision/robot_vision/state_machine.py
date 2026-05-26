class StateMachine:

    def __init__(self):

        self.state = "SEARCH"

        self.avoid_direction = None

    def update(self, perception):

        # 到达目标
        if perception.target_area > 100000:

            self.state = "ARRIVED"

        # 避障
        elif (
            self.state != "AVOID"
            and perception.front_distance < 0.4
        ):

            self.state = "AVOID"

        # 避障结束
        elif (
            self.state == "AVOID"
            and perception.front_distance > 0.7
        ):

            self.state = "TRACK"

            self.avoid_direction = None

        # 跟踪
        elif perception.target_found:

            self.state = "TRACK"

        # 搜索
        else:

            self.state = "SEARCH"

        return self.state