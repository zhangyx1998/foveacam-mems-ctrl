from . import Kinematics
from .trigger import Trigger
from lib.util import sign, clamp


def simple():
    def simple(K: Kinematics, target: float, limit: float = 1.0) -> float:
        return target

    return simple


class Linear(Kinematics):
    def control(self, time, target, f_max):
        if time < 10:
            return time * target / 10
        else:
            return target


def linear(rate: float = 1.0):
    prev_target: float = None
    prev_time: float = None

    def linear(K: Kinematics, target: float, limit: float = 1.0) -> float:
        nonlocal prev_target, prev_time
        if prev_target is None:
            prev_target = K.x
            prev_time = K.t
            return prev_target
        dt = K.t - prev_time
        prev_time = K.t
        delta = target - prev_target
        step = sign(delta) * rate * dt
        if abs(delta) < abs(step):
            prev_target = target
        else:
            prev_target += step
        return clamp(prev_target, -limit, limit)

    return linear


def jump():
    trigger = Trigger()
    jumper: callable | None = None

    def jump(K: Kinematics, target: float, limit: float = 1.0) -> float:
        if not trigger(K, target):
            return target
        # delta distance to target
        dx = target - K.x
        # Sign of current motion direction
        dir = sign(dx)
        # Check if moving in wrong direction
        if sign(K.v) * dir < 0:
            return target
        # Accelerating force
        acc = dir * limit
        # Breaking force
        brk = -acc
        # One time switch to dec mode
        return clamp(acc, brk, target)

    return jump


def optimal():
    active = False
    accelerating: bool = False
    breaking: float | None = None
    prev_target: float | None = None

    def optimal(K: Kinematics, target: float, limit: float = 1.0) -> float:
        nonlocal active, accelerating, breaking, prev_target
        if target != prev_target:
            active = True
            accelerating = False
            breaking = None
            prev_target = target
        if not active:
            return target
        # Calculate the distance to target
        dx = target - K.x
        # Sign of current motion direction
        dir = sign(dx)
        # Accelerating force
        acc = dir * limit
        # Breaking force
        brk = -acc
        # Check if moving in wrong direction
        if sign(K.v) * dir < 0 or abs(dx) < 0.001:
            if accelerating:
                active = False
                return target
            else:
                return acc
        else:
            accelerating = True
        if breaking is not None:
            return breaking
        # Calculate the energies
        ek = 0.5 * K.m * K.v**2
        ep = 0.5 * K.k * ((target - brk) ** 2 - (K.x - brk) ** 2)
        if ek < ep:
            return acc
        else:
            breaking = brk
            return brk

    return optimal


import numpy as np
import matplotlib.pyplot as plt


def plt1d(ax: plt.Axes, ctrl: callable, step: float = 0.0001, interval: int = 10):
    K = Kinematics()
    T = list(np.arange(0, 10, step))
    TRG = [0]
    F = [0]
    X = [0]
    f = 0
    counter = 0
    for t in T:
        if counter == 0:
            idx = int(t // 2) % 4
            trg = [-0.5, +0.5, +0.5, -0.5][idx]
            f = ctrl(K, trg)
        TRG.append(trg)
        F.append(f)
        X.append(K(f, step))
        counter = (counter + 1) % interval
    T = [0, *T]
    ax.plot(T, TRG, label="Target", color="black", linewidth=1.0)
    ax.plot(T, F, label="Control", color="red", linewidth=1.0)
    ax.plot(T, X, label="Position", color="blue", linewidth=1.0)
    ax.set_xlim(0, 10)
    ax.set_ylim(-2, 2)
    ax.set_title(ctrl.__name__)
    ax.grid(True)


fig, ax = plt.subplots(2, 2, figsize=(9, 6))
fig.suptitle("1D Kinematics Simulation", fontsize=16, fontweight="bold")

plt1d(ax[0, 0], simple())
plt1d(ax[0, 1], linear())
# plt1d(Jump(), ax[1, 0])
plt1d(ax[1, 1], optimal())


def plt2d(
    ax: plt.Axes,
    ctrlX: callable,
    ctrlY: callable,
    step: float = 0.0001,
    interval: int = 10,
):
    Kx = Kinematics()
    Ky = Kinematics()
    fx = 0
    fy = 0
    X, Y = [], []
    Fx, Fy = [], []
    Tx, Ty = [], []
    counter = 0
    prev_idx = None
    for t in np.arange(0, 10, step):
        if counter == 0:
            idx = int(t // 2) % 4
            tx = [-0.5, +0.5, +0.5, -0.5][idx]
            ty = [+0.5, +0.5, -0.5, -0.5][idx]
            fx = ctrlX(Kx, tx)
            fy = ctrlY(Ky, ty)
            Fx.append(fx)
            Fy.append(fy)
            if prev_idx != idx:
                Tx.append(tx)
                Ty.append(ty)
                prev_idx = idx
        counter = (counter + 1) % interval
        X.append(Kx(fx, step))
        Y.append(Ky(fy, step))
    ax.plot(Tx, Ty, label="Target", color="black", linewidth=1.0)
    ax.plot(Fx, Fy, label="Control", color="red", linewidth=1.0)
    ax.plot(X, Y, label="Position", color="blue", linewidth=1.0)
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.set_title(ctrlX.__name__)
    ax.grid(True)


fig, ax = plt.subplots(2, 2, figsize=(9, 9))
fig.suptitle("2D Kinematics Simulation", fontsize=16, fontweight="bold")
plt2d(ax[0, 0], simple(), simple())
plt2d(ax[0, 1], linear(), linear())
# plt2d(Jump(), ax[1, 0])
plt2d(ax[1, 1], optimal(), optimal())


plt.tight_layout()
plt.show()
