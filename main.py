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


widthSlider = Slider(
    "Step Time (W)",
    min=1.2,
    max=1.3,
    value=1.22,
)

ratioSlider = Slider(
    "Step Ratio (R)",
    min=0.4,
    max=0.6,
    value=0.512,
)


lpfSlider = Slider(
    "Low Pass Filter (F)",
    min=0.0,
    max=5000.0,
    value=875.0,
    steps=50000,
)


def core(curve: Curve):
    return [
        *curve(
            X=Posicast(-1.0, +1.0, ratioSlider.value),
            # Y=Linear(-1.0, +1.0),
            T=Milliseconds(widthSlider.value),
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
        drv.bias(90.0).lpf(lpfSlider.value)
        widthSlider.render()
        ratioSlider.render()
        with drv.enable():
            while True:
                curve = Curve(Action(amplitude=140.0), tStep=KHz(60))
                actions = generate(curve, core)
                # print(f"Actions: {len(actions)}")
                drv.program(actions, swap=True)
                while True:
                    drv.recv()
                    if widthSlider.tick() or ratioSlider.tick():
                        break
                    if lpfSlider.tick():
                        drv.lpf(lpfSlider.value)
                    if (
                        is_exit_key(widthSlider.key)
                        or is_exit_key(ratioSlider.key)
                        or is_exit_key(lpfSlider.key)
                    ):
                        raise KeyboardInterrupt
    except KeyboardInterrupt:
        pass

# S89021
