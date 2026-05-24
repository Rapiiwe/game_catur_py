import pygame
from src.config.settings import Settings
from src.game.clock import format_clock
from src.ui.animation import board_square_center, pos_to_label


# ── Neobrutalism helpers ────────────────────────────────────────────────────

def neo_rect(surface, rect, bg, border_color=(0, 0, 0),
             border_width=3, shadow_offset=4):
    """Filled rect with solid offset shadow and thick border."""
    if shadow_offset:
        shadow = pygame.Rect(rect.x + shadow_offset, rect.y + shadow_offset,
                             rect.width, rect.height)
        pygame.draw.rect(surface, (0, 0, 0), shadow)
    pygame.draw.rect(surface, bg, rect)
    pygame.draw.rect(surface, border_color, rect, border_width)


def neo_text(surface, text, font, color, rect, align="center"):
    surf = font.render(text, True, color)
    if align == "center":
        surface.blit(surf, surf.get_rect(center=rect.center))
    elif align == "left":
        surface.blit(surf, (rect.x + 6, rect.centery - surf.get_height() // 2))
    elif align == "right":
        surface.blit(surf, (rect.right - surf.get_width() - 6,
                             rect.centery - surf.get_height() // 2))


# ── Draw class ──────────────────────────────────────────────────────────────

class Draw:
    # Neobrutalism palette
    BG        = (255, 243, 210)
    BLACK     = (  0,   0,   0)
    WHITE     = (255, 255, 255)
    YELLOW    = (255, 220,   0)
    RED       = (255,  75,  75)
    BLUE      = ( 30, 100, 255)
    GREEN     = ( 50, 200, 100)
    ORANGE    = (255, 140,   0)
    PINK      = (255, 100, 180)
    CREAM     = (255, 243, 210)

    # Board squares — keep classic chess feel but slightly punchy
    LIGHT_SQ  = (240, 217, 181)
    DARK_SQ   = (181, 136,  99)

    SO = 4   # shadow offset
    BW = 3   # border width

    def __init__(self, screen, settings: Settings, game):
        self.screen   = screen
        self.settings = settings
        self.game     = game

        self.status_font = pygame.font.SysFont("Arial Black", 12, bold=True)
        self.clock_font  = pygame.font.SysFont("Arial Black", 15, bold=True)
        self.hint_font   = pygame.font.SysFont("Arial Black", 11, bold=True)
        self.info_font   = pygame.font.SysFont("Arial",       12)
        self.over_font   = pygame.font.SysFont("Arial Black", 14, bold=True)

    # ── coordinate helper ────────────────────────────────────────────────────
    def screen_to_board(self, mouse_pos):
        x, y = mouse_pos
        ox, oy = self.settings.BOARD_ORIGIN
        ts = self.settings.TILE_SIZE
        if ox <= x < ox + ts * 8 and oy <= y < oy + ts * 8:
            return (int((y - oy) // ts), int((x - ox) // ts))
        return None

    # ── main render ─────────────────────────────────────────────────────────
    def render(self, board, selected, possible_moves, history,
               clock, game_over=None, status_message="",
               use_clock=False, last_move=None,
               move_animation=None, last_move_hint=""):

        S  = self.settings
        sc = self.screen
        ox, oy = S.BOARD_ORIGIN
        ts = S.TILE_SIZE

        # ── background ──
        sc.fill(self.BG)

        # outer window border
        pygame.draw.rect(sc, self.BLACK,
                         pygame.Rect(0, 0, S.WINDOW_WIDTH, S.WINDOW_HEIGHT), 6)

        # ── board shadow ──
        board_rect = pygame.Rect(ox, oy, ts * 8, ts * 8)
        pygame.draw.rect(sc, self.BLACK,
                         pygame.Rect(ox + self.SO, oy + self.SO, ts * 8, ts * 8))

        # ── last-move highlight (under pieces) ──
        if last_move:
            self._draw_last_move_highlight(last_move, ox, oy, ts)

        hidden_pos = move_animation.to_pos if move_animation else None

        # ── squares + pieces ──
        for r in range(8):
            for c in range(8):
                rect  = pygame.Rect(ox + c * ts, oy + r * ts, ts, ts)
                color = self.LIGHT_SQ if (r + c) % 2 == 0 else self.DARK_SQ
                pygame.draw.rect(sc, color, rect)

                if hidden_pos and (r, c) == hidden_pos:
                    continue
                piece = board.get_piece((r, c))
                if piece and piece.image:
                    sc.blit(piece.image, piece.image.get_rect(center=rect.center))

        # ── board border (thick, neobrutalism) ──
        pygame.draw.rect(sc, self.BLACK, board_rect, self.BW + 1)

        # ── rank / file labels ──
        self._draw_board_labels(ox, oy, ts)

        # ── animating piece ──
        if move_animation and move_animation.image:
            cx, cy = move_animation.current_center()
            sc.blit(move_animation.image,
                    move_animation.image.get_rect(center=(int(cx), int(cy))))

        # ── AI arrow ──
        if last_move and last_move.get("is_ai"):
            self._draw_ai_move_arrow(last_move, ox, oy, ts)

        # ── selection highlight ──
        if selected:
            r, c = selected
            sel_rect = pygame.Rect(ox + c * ts, oy + r * ts, ts, ts)
            overlay = pygame.Surface((ts, ts), pygame.SRCALPHA)
            overlay.fill((*self.BLUE, 80))
            sc.blit(overlay, sel_rect.topleft)
            pygame.draw.rect(sc, self.BLUE, sel_rect, 4)

        # ── possible move dots ──
        for mv in possible_moves:
            r, c = mv
            center = (ox + c * ts + ts // 2, oy + r * ts + ts // 2)
            # dot with black border
            pygame.draw.circle(sc, self.BLACK, center, 11)
            pygame.draw.circle(sc, self.YELLOW, center, 9)

        # ── HUD panel ──
        self._draw_hud(ox, oy, ts, history, clock, use_clock,
                       status_message, last_move_hint, game_over)

    # ── board coordinate labels ──────────────────────────────────────────────
    def _draw_board_labels(self, ox, oy, ts):
        font = pygame.font.SysFont("Arial Black", 11, bold=True)
        files = "abcdefgh"
        for i in range(8):
            # file letters (bottom)
            lbl = font.render(files[i], True, self.BLACK)
            self.screen.blit(lbl, (ox + i * ts + ts // 2 - lbl.get_width() // 2,
                                   oy + ts * 8 + 3))
            # rank numbers (left)
            lbl = font.render(str(8 - i), True, self.BLACK)
            self.screen.blit(lbl, (ox - lbl.get_width() - 4,
                                   oy + i * ts + ts // 2 - lbl.get_height() // 2))

    # ── HUD ─────────────────────────────────────────────────────────────────
    def _draw_hud(self, ox, oy, ts, history, clock, use_clock,
                  status_message, last_move_hint, game_over):
        S  = self.settings
        sc = self.screen

        panel_y = oy + ts * 8 + 18   # start below board labels
        panel_x = ox
        panel_w = ts * 8
        line_h  = 20

        # ── status message ──
        if status_message:
            status_rect = pygame.Rect(panel_x, panel_y, panel_w, 22)
            neo_rect(sc, status_rect, self.YELLOW, shadow_offset=3)
            neo_text(sc, status_message.upper(), self.status_font,
                     self.BLACK, status_rect)
            panel_y += 26

        # ── last move hint ──
        if last_move_hint:
            hint_bg = self.ORANGE if "AI" in last_move_hint else self.GREEN
            hint_rect = pygame.Rect(panel_x, panel_y, panel_w, 20)
            neo_rect(sc, hint_rect, hint_bg, shadow_offset=2)
            neo_text(sc, last_move_hint.upper(), self.hint_font,
                     self.BLACK, hint_rect)
            panel_y += 24

        # ── clocks + move count ──
        clock_w = (panel_w - 8) // 2
        if use_clock:
            self._draw_clock_box(panel_x,              panel_y, clock_w, "PUTIH", clock["white"])
            self._draw_clock_box(panel_x + clock_w + 8, panel_y, clock_w, "HITAM", clock["black"])
        else:
            self._draw_clock_box(panel_x,              panel_y, clock_w, "PUTIH", None)
            self._draw_clock_box(panel_x + clock_w + 8, panel_y, clock_w, "HITAM", None)

        panel_y += 30

        # ── move count + shortcuts ──
        info_rect = pygame.Rect(panel_x, panel_y, panel_w, 18)
        info_txt  = f"LANGKAH: {len(history)}   |   R = ULANG   |   M = MENU"
        neo_text(sc, info_txt, self.info_font, self.BLACK, info_rect)

        # ── game over banner ──
        if game_over:
            self._draw_game_over(game_over)

    def _draw_clock_box(self, x, y, w, label, seconds):
        sc = self.screen
        rect = pygame.Rect(x, y, w, 26)

        if seconds is not None and seconds <= 10:
            bg = self.RED
        elif seconds is not None and seconds <= 60:
            bg = self.ORANGE
        else:
            bg = self.WHITE

        neo_rect(sc, rect, bg, shadow_offset=3)
        time_str = format_clock(seconds) if seconds is not None else "∞"
        txt = f"{label}: {time_str}"
        neo_text(sc, txt, self.clock_font, self.BLACK, rect)

    def _draw_game_over(self, message):
        sc = self.settings
        W, H = sc.WINDOW_WIDTH, sc.WINDOW_HEIGHT
        surface = self.screen

        # dim overlay
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        surface.blit(overlay, (0, 0))

        # banner box
        bw, bh = 340, 80
        bx = W // 2 - bw // 2
        by = H // 2 - bh // 2

        # shadow
        pygame.draw.rect(surface, self.BLACK,
                         pygame.Rect(bx + self.SO, by + self.SO, bw, bh))
        # face
        pygame.draw.rect(surface, self.YELLOW, pygame.Rect(bx, by, bw, bh))
        pygame.draw.rect(surface, self.BLACK,  pygame.Rect(bx, by, bw, bh), self.BW)

        font = pygame.font.SysFont("Arial Black", 18, bold=True)
        txt  = font.render(message.upper(), True, self.BLACK)
        surface.blit(txt, txt.get_rect(center=(W // 2, H // 2 - 10)))

        sub_font = pygame.font.SysFont("Arial", 13)
        sub = sub_font.render("Tekan R untuk main lagi  |  M untuk menu", True, self.BLACK)
        surface.blit(sub, sub.get_rect(center=(W // 2, H // 2 + 18)))

    # ── last move highlight ──────────────────────────────────────────────────
    def _draw_last_move_highlight(self, last_move, ox, oy, ts):
        is_ai = last_move.get("is_ai", False)
        color = (*self.ORANGE, 90) if is_ai else (*self.GREEN, 90)
        border = self.ORANGE if is_ai else self.GREEN

        for pos in (last_move["from"], last_move["to"]):
            r, c = pos
            rect = pygame.Rect(ox + c * ts, oy + r * ts, ts, ts)
            ov   = pygame.Surface((ts, ts), pygame.SRCALPHA)
            ov.fill(color)
            self.screen.blit(ov, rect.topleft)
            pygame.draw.rect(self.screen, border, rect, 3)

    # ── AI arrow ─────────────────────────────────────────────────────────────
    def _draw_ai_move_arrow(self, last_move, ox, oy, ts):
        x1, y1 = board_square_center(last_move["from"], self.settings)
        x2, y2 = board_square_center(last_move["to"],   self.settings)
        pygame.draw.line(self.screen, self.BLACK, (x1, y1), (x2, y2), 6)
        pygame.draw.line(self.screen, self.ORANGE, (x1, y1), (x2, y2), 3)
        tr, tc = last_move["to"]
        center = (ox + tc * ts + ts // 2, oy + tr * ts + ts // 2)
        pygame.draw.circle(self.screen, self.BLACK,  center, 12, 0)
        pygame.draw.circle(self.screen, self.ORANGE, center, 10, 0)
        pygame.draw.circle(self.screen, self.BLACK,  center, 10, 2)
