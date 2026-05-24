import pygame
import os
from src.config.settings import Settings

_image_cache: dict[tuple[str, str], pygame.Surface | None] = {}


def _piece_image_paths(color: str, name: str) -> list[str]:
    folder = os.path.join(Settings.ASSETS_DIR, "images", color)
    return [
        os.path.join(folder, f"{name}_{color}.png"),
        os.path.join(folder, f"{name}.png"),
        os.path.join(folder, f"{color}_{name}.png"),
    ]


class Piece:
    def __init__(self, position, color, name):
        self.position  = position
        self.color     = color
        self.name      = name
        self.has_moved = False
        self.image     = self.load_image()

    def load_image(self):
        key = (self.color, self.name)
        if key in _image_cache:
            return _image_cache[key]
        size = Settings.TILE_SIZE - 8
        for path in _piece_image_paths(self.color, self.name):
            if not os.path.isfile(path):
                continue
            try:
                img = pygame.image.load(path)
                if pygame.display.get_surface() is not None:
                    img = img.convert_alpha()
                img = pygame.transform.smoothscale(img, (size, size))
                _image_cache[key] = img
                return img
            except pygame.error:
                continue
        _image_cache[key] = None
        return None

    def clone_at(self, position):
        dup           = type(self).__new__(type(self))
        dup.position  = position
        dup.color     = self.color
        dup.name      = self.name
        dup.has_moved = self.has_moved
        dup.image     = self.image
        return dup

    def legal_moves(self, board):
        return []
