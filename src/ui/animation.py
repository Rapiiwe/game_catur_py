import pygame
from src.config.settings import Settings


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def board_square_center(pos, settings: Settings) -> tuple[float, float]:
    r, c = pos
    ox, oy = settings.BOARD_ORIGIN
    ts = settings.TILE_SIZE
    return (ox + c * ts + ts / 2, oy + r * ts + ts / 2)


def pos_to_label(pos) -> str:
    r, c = pos
    return f"{chr(ord('a') + c)}{8 - r}"


class MoveAnimation:
    def __init__(
        self,
        from_pos,
        to_pos,
        image,
        mover_color: str,
        settings: Settings,
        duration: float = 0.28,
    ):
        self.from_pos = from_pos
        self.to_pos = to_pos
        self.image = image
        self.mover_color = mover_color
        self.settings = settings
        self.duration = duration
        self.elapsed = 0.0

    @property
    def finished(self) -> bool:
        return self.elapsed >= self.duration

    @property
    def progress(self) -> float:
        return ease_out_cubic(self.elapsed / self.duration)

    def update(self, dt: float):
        self.elapsed = min(self.duration, self.elapsed + dt)

    def current_center(self) -> tuple[float, float]:
        fx, fy = board_square_center(self.from_pos, self.settings)
        tx, ty = board_square_center(self.to_pos, self.settings)
        t = self.progress
        return (fx + (tx - fx) * t, fy + (ty - fy) * t)
