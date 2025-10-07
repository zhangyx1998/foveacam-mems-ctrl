from lib.driver import Driver
from lib.action import Action
from lib.units import *
from lib.curve import *

from gui.slider import Slider


def generate(curve: Curve, core: Callable[[Curve], list[bytes]]):
    startup = [
        curve.action.SetVoltY(0.0),
        curve.action.Delay(65535),
        curve.action.Delay(65535),
    ]
    return [
        *startup,
        *curve(
            X=Linear(+0.0, -1.0),
            # Y=Linear(+0.0, -1.0),
            T=Milliseconds(20),
        ),
        *curve(T=Milliseconds(20)),
        # ========================================
        *core(curve),
        # ========================================
        *curve(T=Milliseconds(20)),
        *curve(
            X=Linear(+1.0, -0.0),
            # Y=Linear(+1.0, -0.0),
            T=Milliseconds(20),
        ),
        Action.Jump(len(startup)),
    ]


w1 = Slider(
    "Step Time (W1)",
    min=0.3,
    max=0.4,
    value=0.3666,
    steps=1000,·
)

w2 = Slider(
    "Step Time (W2)",
    min=0.3,
    max=0.4,
    value=0.341,
    steps=1000,
)

r1 = Slider(
    "Step Ratio (R1)",
    min=1.0,
    max=1.5,
    value=1.5,
    steps=1000,
)

r2 = Slider(
    "Step Ratio (R2)",
    min=-0.8,
    max=-0.2,
    value=-0.5,
    steps=1000,
)

lpf = Slider(
    "Low Pass Filter (F)",
    min=0.0,
    max=10000,
    value=10000,
    steps=10000,
)


def core(curve: Curve):
    return [
        *curve(
            X=Posicast(-1.0, +1.0, float(r1)),
            # Y=Linear(-1.0, +1.0),
            T=Milliseconds(float(w1)),
        ),
        *curve(
            X=Posicast(-1.0, +1.0, float(r2)),
            # Y=Linear(-1.0, +1.0),
            T=Milliseconds(float(w2)),
        ),
        # curve.action.SetVoltX(+1.0),
        # curve.action.SetVoltY(+1.0),
    ]


def is_exit_key(key: int) -> bool:
    """Check if the key is an exit key (ESC or Q)."""
    return key in (27, ord("q"), ord("Q"))


if __name__ == "__main__":
    try:
        drv = Driver(verbose=False)
        drv.bias(90.0).lpf(float(lpf))
        w1.render()
        # r1.render()
        w2.render()
        # r2.render()
        lpf.render()
        with drv.enable():
            while True:
                curve = Curve(Action(amplitude=100.0), tStep=KHz(60))
                actions = generate(curve, core)
                drv.program(actions, swap=True)
                while True:
                    drv.recv()
                    if lpf():
                        drv.lpf(float(lpf))
                    if (
                        w1()
                        or w2()
                        # or r1()
                        # or r2()
                    ):
                        break
                    if (
                        is_exit_key(lpf.key)
                        or is_exit_key(w1.key)
                        # or is_exit_key(r1.key)
                        or is_exit_key(w2.key)
                        # or is_exit_key(r2.key)
                    ):
                        raise KeyboardInterrupt
    except KeyboardInterrupt:
        pass

# S89021
