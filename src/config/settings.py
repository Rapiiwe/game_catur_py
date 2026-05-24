import os

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")

class Settings:
    TILE_SIZE = 80
    BOARD_ORIGIN = (20, 20)
    ROWS = 8
    COLS = 8
    WINDOW_WIDTH = TILE_SIZE * COLS + BOARD_ORIGIN[0] * 2
    WINDOW_HEIGHT = TILE_SIZE * ROWS + BOARD_ORIGIN[1] * 2 + 110
    ASSETS_DIR = ASSETS_DIR

    # ── Neobrutalism color palette ──────────────────────────────────────────
    # Board
    LIGHT_COLOR   = (240, 217, 181)   # classic light square (keep chess feel)
    DARK_COLOR    = (181, 136,  99)   # classic dark square

    # UI chrome
    BG_COLOR      = (255, 243, 210)   # warm cream background
    BLACK         = (  0,   0,   0)
    WHITE         = (255, 255, 255)

    # Accent swatches
    YELLOW        = (255, 220,   0)   # primary accent
    RED           = (255,  75,  75)   # danger / capture
    BLUE          = ( 30, 100, 255)   # selection / active
    GREEN         = ( 50, 200, 100)   # start / success
    ORANGE        = (255, 140,   0)   # AI move hint
    PINK          = (255, 100, 180)   # hover

    # Neobrutalism shadow offset (solid, no blur)
    SHADOW_OFFSET = 4
    BORDER_WIDTH  = 3
