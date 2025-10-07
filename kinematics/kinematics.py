class Kinematics:
    t: float = 0.0

    def __init__(self, x0=0, v0=0, m=0.001, k=0.1, d=0.001):
        # Displacement
        self.x: float = x0
        self.v: float = v0
        # Mass
        self.m: float = m
        # Spring constant
        self.k: float = k
        # Damping factor
        self.d: float = d

    def clone(self) -> "Kinematics":
        return Kinematics(self.x, self.v, self.m, self.k, self.d)

    @property
    def force(self) -> float:
        spring_force = -self.k * self.x
        damping_force = -self.d * self.v
        return spring_force + damping_force

    def acc(self, control: float):
        return (self.force + control * self.k) / self.m

    def __call__(self, control: float, dt: float) -> float:
        self.t += dt
        self.v += self.acc(control) * dt
        self.x += self.v * dt
        return self.x
