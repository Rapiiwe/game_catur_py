import pygame
from src.config.settings import Settings
from src.game.config import GameConfig
from src.audio.sound_manager import SoundManager


class Menu:
    # ── Neobrutalism palette ────────────────────────────────────────────────
    BG        = (255, 243, 210)
    BLACK     = (  0,   0,   0)
    WHITE     = (255, 255, 255)
    YELLOW    = (255, 220,   0)
    RED       = (255,  75,  75)
    BLUE      = ( 30, 100, 255)
    GREEN     = ( 50, 200, 100)
    PINK      = (255, 100, 180)
    ORANGE    = (255, 140,   0)
    DARK_GRAY = (100, 100, 100)

    SO = 4   # shadow offset
    BW = 3   # border width

    def __init__(self, screen, settings: Settings):
        self.screen   = screen
        self.settings = settings

        self.title_font  = pygame.font.SysFont("Arial Black", 58, bold=True)
        self.label_font  = pygame.font.SysFont("Arial Black", 13, bold=True)
        self.btn_font    = pygame.font.SysFont("Arial Black", 15, bold=True)
        self.start_font  = pygame.font.SysFont("Arial Black", 20, bold=True)
        self.footer_font = pygame.font.SysFont("Arial",       14)

        self.mode         = "ai"
        self.player_color = "white"
        self.difficulty   = "medium"
        self.time_minutes = 10
        self.done         = False
        self.config: GameConfig | None = None
        self.hovered      = None

        self.sound_manager = SoundManager(settings.ASSETS_DIR, enabled=True)
        self._buttons = self._build_buttons()

    # ── Layout ──────────────────────────────────────────────────────────────
    def _build_buttons(self):
        W   = self.settings.WINDOW_WIDTH
        bw  = 240
        bh  = 44
        cx  = W // 2 - bw // 2
        gap = 10

        # 3 mode buttons, lalu section lainnya di bawahnya
        y_mode  = 130
        y_color = y_mode + 3 * (bh + gap) + 32
        y_diff  = y_color + bh + gap + 32
        y_time  = y_diff  + bh + gap + 32
        y_start = y_time  + 2 * (42 + gap) + 28

        half_w  = (bw - gap) // 2
        third_w = (bw - 2 * gap) // 3

        def b(label, x, y, w, h, action, cat):
            return {"label": label, "rect": pygame.Rect(x, y, w, h),
                    "action": action, "cat": cat}

        return [
            # ── mode (3 tombol) ──
            b("2 PEMAIN LOKAL", cx, y_mode,               bw, bh, lambda: self._set("mode", "local"),  "mode"),
            b("VS KOMPUTER",    cx, y_mode + bh + gap,    bw, bh, lambda: self._set("mode", "ai"),     "mode"),
            b("ONLINE",         cx, y_mode + 2*(bh + gap), bw, bh, lambda: self._set("mode", "online"), "mode"),

            # ── warna bidak ──
            b("PUTIH", cx,             y_color, half_w, bh, lambda: self._set("color", "white"), "color"),
            b("HITAM", cx+half_w+gap,  y_color, half_w, bh, lambda: self._set("color", "black"), "color"),

            # ── kesulitan ──
            b("MUDAH",  cx,                  y_diff, third_w, bh, lambda: self._set("diff", "easy"),   "diff"),
            b("SEDANG", cx+third_w+gap,      y_diff, third_w, bh, lambda: self._set("diff", "medium"), "diff"),
            b("SULIT",  cx+2*(third_w+gap),  y_diff, third_w, bh, lambda: self._set("diff", "hard"),   "diff"),

            # ── waktu (2×2) ──
            b("10 MIN", cx,            y_time,          half_w, 42, lambda: self._set("time", 10), "time"),
            b("20 MIN", cx+half_w+gap, y_time,          half_w, 42, lambda: self._set("time", 20), "time"),
            b("30 MIN", cx,            y_time+42+gap,   half_w, 42, lambda: self._set("time", 30), "time"),
            b("∞",      cx+half_w+gap, y_time+42+gap,   half_w, 42, lambda: self._set("time",  0), "time"),

            # ── start ──
            b("MULAI PERMAINAN", cx, y_start, bw, 50, self._start, "start"),
        ]

    # ── State setters ────────────────────────────────────────────────────────
    def _set(self, key, val):
        if key == "mode":  self.mode = val
        if key == "color": self.player_color = val
        if key == "diff":  self.difficulty = val
        if key == "time":  self.time_minutes = val

    def _start(self):
        if self.mode == "local":
            self.config = GameConfig.local_two_player(time_minutes=self.time_minutes)
        elif self.mode == "ai":
            self.config = GameConfig(
                mode="ai",
                player_color=self.player_color,
                ai_difficulty=self.difficulty,
                time_minutes=self.time_minutes,
            )
        elif self.mode == "online":
            self.config = GameConfig(
                mode="online",
                time_minutes=self.time_minutes,
            )
        self.done = True

    # ── Events ───────────────────────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for btn in self._buttons:
                if btn["rect"].collidepoint(event.pos):
                    self.sound_manager.play_button_click()
                    btn["action"]()
        elif event.type == pygame.MOUSEMOTION:
            prev = self.hovered
            self.hovered = None
            for btn in self._buttons:
                if btn["rect"].collidepoint(event.pos):
                    self.hovered = btn
                    if prev != btn:
                        self.sound_manager.play_button_hover()
                    break

    # ── Draw ─────────────────────────────────────────────────────────────────
    def draw(self):
        S  = self.settings
        sc = self.screen

        sc.fill(self.BG)
        pygame.draw.rect(sc, self.BLACK,
                         pygame.Rect(0, 0, S.WINDOW_WIDTH, S.WINDOW_HEIGHT), 6)

        # title block
        tr = pygame.Rect(S.WINDOW_WIDTH // 2 - 130, 18, 260, 68)
        pygame.draw.rect(sc, self.BLACK,
                         pygame.Rect(tr.x + self.SO, tr.y + self.SO, tr.w, tr.h))
        pygame.draw.rect(sc, self.YELLOW, tr)
        pygame.draw.rect(sc, self.BLACK, tr, self.BW)
        ts = self.title_font.render("CATUR", True, self.BLACK)
        sc.blit(ts, ts.get_rect(center=tr.center))

        self._draw_section_labels()

        for btn in self._buttons:
            self._draw_btn(btn)

        self._draw_footer()

    def _draw_section_labels(self):
        sc = self.screen
        W  = self.settings.WINDOW_WIDTH

        def lbl(text, y):
            s = self.label_font.render(text, True, self.DARK_GRAY)
            sc.blit(s, s.get_rect(center=(W // 2, y)))

        lbl("── MODE PERMAINAN ──", 112)

        if self.mode == "ai":
            lbl("── WARNA BIDAK ──",      self._btn_y("color") - 14)
            lbl("── TINGKAT KESULITAN ──", self._btn_y("diff")  - 14)

        if self.mode in ("local", "ai"):
            lbl("── WAKTU PERMAINAN ──",  self._btn_y("time")  - 14)

    def _btn_y(self, cat):
        for btn in self._buttons:
            if btn["cat"] == cat:
                return btn["rect"].y
        return 0

    def _draw_btn(self, btn):
        cat    = btn["cat"]
        rect   = btn["rect"]
        active = self._is_active(btn)
        hov    = self.hovered == btn

        # sembunyikan tombol yang tidak relevan
        if self.mode == "local"  and cat in ("color", "diff"):
            return
        if self.mode == "online" and cat in ("color", "diff", "time"):
            return

        # pilih warna
        if cat == "start":
            bg = self.GREEN
        elif cat == "mode" and btn["label"] == "ONLINE":
            bg = self.ORANGE if active else (self.PINK if hov else self.WHITE)
        elif active:
            bg = self.BLUE
        elif hov:
            bg = self.PINK
        else:
            bg = self.WHITE

        text_color = self.WHITE if (active and cat != "start") else self.BLACK

        draw_rect = rect.copy()
        so = self.SO
        if hov:
            draw_rect = pygame.Rect(rect.x + 2, rect.y + 2, rect.w, rect.h)
            so = self.SO - 2

        # shadow
        pygame.draw.rect(self.screen, self.BLACK,
                         pygame.Rect(draw_rect.x + so, draw_rect.y + so,
                                     draw_rect.w, draw_rect.h))
        # face
        pygame.draw.rect(self.screen, bg, draw_rect)
        pygame.draw.rect(self.screen, self.BLACK, draw_rect, self.BW)

        # label
        font = self.start_font if cat == "start" else self.btn_font
        txt  = font.render(btn["label"], True, text_color)
        self.screen.blit(txt, txt.get_rect(center=draw_rect.center))

    def _draw_footer(self):
        S  = self.settings
        sc = self.screen
        h  = 28
        y  = S.WINDOW_HEIGHT - h

        pygame.draw.rect(sc, self.BLACK, pygame.Rect(0, y, S.WINDOW_WIDTH, h))

        time_lbl = f"{self.time_minutes} mnt" if self.time_minutes else "Tanpa batas"
        if self.mode == "local":
            txt = f"2 PEMAIN LOKAL  |  {time_lbl} / pemain"
        elif self.mode == "online":
            txt = "ONLINE — pilih HOST atau JOIN di layar berikutnya"
        else:
            diff_lbl  = {"easy": "MUDAH", "medium": "SEDANG", "hard": "SULIT"}[self.difficulty]
            color_lbl = "PUTIH" if self.player_color == "white" else "HITAM"
            txt = f"VS KOMPUTER  |  {color_lbl}  |  {diff_lbl}  |  {time_lbl}"

        surf = self.footer_font.render(txt, True, self.YELLOW)
        sc.blit(surf, surf.get_rect(center=(S.WINDOW_WIDTH // 2, y + h // 2)))

    # ── Active state ─────────────────────────────────────────────────────────
    def _is_active(self, btn) -> bool:
        lbl = btn["label"]
        cat = btn["cat"]
        if cat == "mode":
            return (lbl == "2 PEMAIN LOKAL" and self.mode == "local")  or \
                   (lbl == "VS KOMPUTER"    and self.mode == "ai")     or \
                   (lbl == "ONLINE"         and self.mode == "online")
        if cat == "color":
            return (lbl == "PUTIH" and self.player_color == "white") or \
                   (lbl == "HITAM" and self.player_color == "black")
        if cat == "diff":
            return (lbl == "MUDAH"  and self.difficulty == "easy")   or \
                   (lbl == "SEDANG" and self.difficulty == "medium") or \
                   (lbl == "SULIT"  and self.difficulty == "hard")
        if cat == "time":
            mins = 0 if lbl == "∞" else int(lbl.split()[0])
            return self.time_minutes == mins
        return False
