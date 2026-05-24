import pygame
from src.config.settings import Settings
from src.board.board import make_piece, PROMOTION_PIECES


class PromotionPicker:
    """Neobrutalism promotion dialog."""

    BG     = (255, 243, 210)
    BLACK  = (  0,   0,   0)
    YELLOW = (255, 220,   0)
    WHITE  = (255, 255, 255)
    BLUE   = ( 30, 100, 255)
    SO = 4
    BW = 3

    LABELS = {"queen": "MENTERI", "rook": "BENTENG",
              "bishop": "GAJAH",  "knight": "KUDA"}

    def __init__(self, screen, settings: Settings, color: str):
        self.screen   = screen
        self.settings = settings
        self.color    = color
        self.hovered  = None

        self.title_font = pygame.font.SysFont("Arial Black", 14, bold=True)
        self.lbl_font   = pygame.font.SysFont("Arial Black", 11, bold=True)

        self._buttons = self._build_buttons()

    def _build_buttons(self):
        s   = self.settings
        ts  = 68
        gap = 12
        n   = len(PROMOTION_PIECES)
        total_w = n * ts + (n - 1) * gap
        sx  = (s.WINDOW_WIDTH - total_w) // 2
        y   = s.BOARD_ORIGIN[1] + s.TILE_SIZE * 8 + 50

        btns = []
        for i, name in enumerate(PROMOTION_PIECES):
            rect  = pygame.Rect(sx + i * (ts + gap), y, ts, ts)
            piece = make_piece(name, (0, 0), self.color)
            btns.append({"name": name, "rect": rect, "image": piece.image})

        panel_h = ts + 52
        self.panel_rect = pygame.Rect(sx - 20, y - 38, total_w + 40, panel_h)
        return btns

    def handle_event(self, event) -> str | None:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = None
            for btn in self._buttons:
                if btn["rect"].collidepoint(event.pos):
                    self.hovered = btn
                    break
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for btn in self._buttons:
                if btn["rect"].collidepoint(event.pos):
                    return btn["name"]
        return None

    def draw(self):
        sc = self.screen

        # dim overlay
        overlay = pygame.Surface(sc.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        sc.blit(overlay, (0, 0))

        pr = self.panel_rect

        # panel shadow
        pygame.draw.rect(sc, self.BLACK,
                         pygame.Rect(pr.x + self.SO, pr.y + self.SO,
                                     pr.width, pr.height))
        # panel face
        pygame.draw.rect(sc, self.BG, pr)
        pygame.draw.rect(sc, self.BLACK, pr, self.BW)

        # title strip
        title_rect = pygame.Rect(pr.x, pr.y, pr.width, 28)
        pygame.draw.rect(sc, self.YELLOW, title_rect)
        pygame.draw.rect(sc, self.BLACK, title_rect, self.BW)
        title = self.title_font.render("PROMOSI PION — PILIH BIDAK", True, self.BLACK)
        sc.blit(title, title.get_rect(center=title_rect.center))

        # piece buttons
        for btn in self._buttons:
            hov  = self.hovered == btn
            bg   = self.BLUE if hov else self.WHITE
            rect = btn["rect"]

            # shadow
            pygame.draw.rect(sc, self.BLACK,
                             pygame.Rect(rect.x + self.SO, rect.y + self.SO,
                                         rect.width, rect.height))
            # face
            draw_rect = pygame.Rect(rect.x + (2 if hov else 0),
                                    rect.y + (2 if hov else 0),
                                    rect.width, rect.height)
            pygame.draw.rect(sc, bg, draw_rect)
            pygame.draw.rect(sc, self.BLACK, draw_rect, self.BW)

            # piece image
            if btn["image"]:
                img = pygame.transform.smoothscale(btn["image"], (56, 56))
                sc.blit(img, img.get_rect(center=draw_rect.center))

            # label below button
            lbl  = self.lbl_font.render(self.LABELS[btn["name"]], True, self.BLACK)
            sc.blit(lbl, lbl.get_rect(midtop=(draw_rect.centerx,
                                               draw_rect.bottom + 3)))
