from .kinematics import Kinematics


class Trigger:
    target: float | None = None

    def __init__(self, threshold: float = 0.01):
        self.threshold = threshold

    def __call__(self, K: Kinematics, target: float) -> float:
        if self.target is None:
            self.target = K.x
        delta = target - self.target
        self.target = target
        return abs(delta) > self.threshold
