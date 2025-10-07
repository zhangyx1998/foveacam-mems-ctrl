from lib.units import *
from lib.curve import *
from main import generate, core
import matplotlib.pyplot as plt

curve = Curve(Action(amplitude=120.0), tStep=KHz(100), vStep=2.0)
actions = generate(curve, core)

fig, ax = plt.subplots(2, 1, figsize=(9, 6))
rec = curve.recorder

params = dict(
    # marker="o",
    # markersize=4,
    linewidth=1.0,
)
ax[0].set_xlim(0, rec.t)
ax[1].set_xlim(0, rec.t)
ax[0].plot(*zip(*rec.X), label="X", color="blue", **params)
ax[1].plot(*zip(*rec.Y), label="Y", color="red", **params)
plt.show()
