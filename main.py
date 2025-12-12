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
            Y=Linear(+0.0, -1.0),
            T=Milliseconds(500),
            vStep=1,
        ),
        *curve(T=Milliseconds(20)),
        # ========================================
        *core(curve),
        # ========================================
        *curve(T=Milliseconds(20)),
        *curve(
            X=Linear(+1.0, -0.0),
            Y=Linear(+1.0, -0.0),
            T=Milliseconds(500),
            vStep=1,
        ),
        Action.Jump(len(startup)),
    ]
    return [
        *curve(
            X=Linear(-1.0, -0.8),
            Y=Const(-0.6),
            T=Milliseconds(0.4),
        ),
        *curve(
            X=Linear(-0.8, +0.2),
            Y=Quadratic(-0.6, +0.6),
            T=Milliseconds(2.0),
        ),
        *curve(
            X=Linear(+0.2, +1.0),
            Y=Const(+0.6),
            T=Milliseconds(1.6),
        ),
        *curve(T=Milliseconds(5)),
        *curve(
            X=Linear(+1.0, +0.8),
            Y=Const(+0.6),
            T=Milliseconds(0.4),
        ),
        *curve(
            X=Linear(+0.8, -0.2),
            Y=Quadratic(+0.6, -0.6),
            T=Milliseconds(2.0),
        ),
        *curve(
            X=Linear(-0.2, -1.0),
            Y=Const(-0.6),
            T=Milliseconds(1.6),
        ),
        *curve(T=Milliseconds(5)),
        Action.Jump(0),
    ]


def core(curve: Curve):
    return [
        *curve(
            X=Linear(-1.0, +1.0),
            Y=Linear(-1.0, +1.0),
            T=Milliseconds(1000),
            vStep=1,
        ),
        # curve.action.SetVoltX(+1.0),
        # curve.action.SetVoltY(+1.0),
    ]


def is_exit_key(key: int) -> bool:
    """Check if the key is an exit key (ESC or Q)."""
    return key in (27, ord("q"), ord("Q"))


if __name__ == "__main__":
    try:
        drv = Driver(verbose=True)
        drv.bias(90.0).lpf(120)
        with drv.enable():
            curve = Curve(Action(amplitude=20.0), tStep=KHz(60))
            actions = generate(curve, core)
            print(f"Actions: {len(actions)}")
            # delay 250ms -> 250_000us -> 65535 + 65535 + 65535 + 53395
            delay = [
                curve.action.Delay(65535),
                curve.action.Delay(65535),
                curve.action.Delay(65535),
                curve.action.Delay(53395),
            ]
            drv.program(
                [
                    curve.action.SetVoltX(0, optimize=False),
                    curve.action.SetVoltY(0, optimize=False),
                    *delay,
                    curve.action.SetVoltX(+1.0, optimize=False),
                    curve.action.SetVoltY(+1.0, optimize=False),
                    *delay,
                    curve.action.SetVoltX(+1.0, optimize=False),
                    curve.action.SetVoltY(-1.0, optimize=False),
                    *delay,
                    curve.action.SetVoltX(-1.0, optimize=False),
                    curve.action.SetVoltY(-1.0, optimize=False),
                    *delay,
                    curve.action.SetVoltX(-1.0, optimize=False),
                    curve.action.SetVoltY(+1.0, optimize=False),
                    *delay,
                    curve.action.SetVoltX(0, optimize=False),
                    curve.action.SetVoltY(0, optimize=False),
                ],
                swap=True,
            )
            while True:
                drv.recv()
    except KeyboardInterrupt:
        pass

# S89021
