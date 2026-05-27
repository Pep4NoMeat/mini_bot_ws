class BehaviorManager:

    def __init__(self):

        self.state = "SEARCH"

    def update(
        self,
        target_found,
        target_locked,
        arrived,
        obstacle
    ):

        # 到达目标
        if arrived:
            self.state = "ARRIVED"

        # 避障优先级最高
        elif obstacle:
            self.state = "AVOID"

        # 已锁定目标
        elif target_locked:
            self.state = "TRACK"

        # 看见目标但没锁定
        elif target_found:
            self.state = "SEARCH"

        # 完全没目标
        else:
            self.state = "SEARCH"

        return self.state