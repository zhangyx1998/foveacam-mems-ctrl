import numpy as np
import cv2

from lib.util import clamp


class Slider:
    key: int
    updated: bool = True
    H, W = 32, 640

    def __init__(
        self,
        name,
        min: float = 0,
        max: float = 1,
        value: float = None,
        steps: int = 100,
    ):
        self.name = name
        self.x0 = min
        self.x1 = max
        self.value = value if value is not None else min
        cv2.namedWindow(self.name, cv2.WINDOW_NORMAL)
        self.focus = False

        def onMouse(event, x, y, flags, param):
            if event == cv2.EVENT_LBUTTONDOWN:
                if 0 <= y < self.H and 0 <= x < self.W:
                    self.focus = True
            elif event == cv2.EVENT_LBUTTONUP:
                self.focus = False
                return
            if not flags & cv2.EVENT_FLAG_LBUTTON:
                self.focus = False
                return
            if self.focus:
                pct = clamp(x / self.W, 0.0, 1.0)
                pct = round(steps * pct) / steps
                value = self.x0 + (self.x1 - self.x0) * pct
                if value != self.value:
                    self.value = value
                    self.updated = True
            else:
                self.focus = False

        cv2.setMouseCallback(self.name, onMouse)

    def tick(self):
        self.key = cv2.waitKey(1)
        updated = self.updated
        self.render()
        return updated

    def __call__(self):
        return self.tick()

    prev_focus = False

    def render(self):
        if not self.updated:
            if self.focus == self.prev_focus:
                return self
        self.updated = False
        self.prev_focus = self.focus
        pos = int((self.value - self.x0) / (self.x1 - self.x0) * self.W)
        buf = np.zeros((self.H * 2, self.W * 2, 3), dtype=np.uint8)
        buf.fill(255)
        buf[:, : (pos * 2)] = (128, 255, 0) if self.focus else (128, 128, 128)
        cv2.putText(
            buf,
            f"{self.name}: {self.value:.4f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 0),
            2,
        )
        buf = cv2.resize(buf, (self.W, self.H), interpolation=cv2.INTER_CUBIC)
        cv2.imshow(self.name, buf)
        return self

    def __float__(self):
        return float(self.value)

    def __int__(self):
        return int(round(self.value))


if __name__ == "__main__":
    slider = Slider("Test Slider", 0, 100, 50).render()
    while True:
        updated = slider.tick()
        if updated:
            print(f"Slider value: {slider.value:.4f}")
        if slider.key == 27 or slider.key == ord("q"):
            break
    cv2.destroyAllWindows()
