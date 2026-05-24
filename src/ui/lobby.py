import pygame
from src.config.settings import Settings
from src.network.server import GameServer
from src.network.client import GameClient

DEFAULT_PORT = 55555

BG     = (255, 243, 210)
BLACK  = (  0,   0,   0)
WHITE  = (255, 255, 255)
YELLOW = (255, 220,   0)
RED    = (255,  75,  75)
BLUE   = ( 30, 100, 255)
GREEN  = ( 50, 200, 100)
PINK   = (255, 100, 180)
GRAY   = (180, 180, 180)
SO = 4
BW = 3


def neo_box(surface, rect, bg, border=BLACK, bw=BW, so=SO):
    pygame.draw.rect(surface, BLACK, pygame.Rect(rect.x + so, rect.y + so, rect.width, rect.height))
    pygame.draw.rect(surface, bg, rect)
    pygame.draw.rect(surface, border, rect, bw)


def neo_btn(surface, rect, label, font, bg, hov=False, text_color=BLACK):
    draw_rect = pygame.Rect(rect.x + (2 if hov else 0), rect.y + (2 if hov else 0), rect.width, rect.height)
    so = SO - 2 if hov else SO
    pygame.draw.rect(surface, BLACK, pygame.Rect(draw_rect.x + so, draw_rect.y + so, draw_rect.width, draw_rect.height))
    pygame.draw.rect(surface, bg, draw_rect)
    pygame.draw.rect(surface, BLACK, draw_rect, BW)
    txt = font.render(label, True, text_color)
    surface.blit(txt, txt.get_rect(center=draw_rect.center))


class Lobby:
    def __init__(self, screen, settings: Settings, role: str, host_ip: str = ""):
        self.screen   = screen
        self.settings = settings
        self.role     = role

        self.title_font  = pygame.font.SysFont("Arial Black", 28, bold=True)
        self.body_font   = pygame.font.SysFont("Arial Black", 15, bold=True)
        self.small_font  = pygame.font.SysFont("Arial",       13)
        self.input_font  = pygame.font.SysFont("Courier New", 18, bold=True)

        self.network      = None
        self.player_color = None
        self.done         = False
        self.cancelled    = False
        self.error_msg    = ""
        self.status_msg   = ""

        self.ip_text      = host_ip
        self.ip_active    = True
        self.cursor_timer = 0.0
        self.hovered      = None

        if role == "host":
            self._start_host()

    def _start_host(self):
        self.server = GameServer(port=DEFAULT_PORT)
        self.server.start()
        if self.server.error:
            self.error_msg = self.server.error
        else:
            self.network      = self.server
            self.player_color = "white"
            self.status_msg   = (
                f"Menunggu lawan...\n"
                f"IP Anda: {self.server.host_ip}:{DEFAULT_PORT}\n"
                f"Bagikan IP ini ke teman Anda!"
            )

    def _start_join(self):
        ip = self.ip_text.strip()
        if not ip:
            self.error_msg = "Masukkan IP host terlebih dahulu!"
            return
        self.error_msg  = ""
        self.status_msg = f"Menghubungkan ke {ip}:{DEFAULT_PORT}..."
        self.client     = GameClient(host_ip=ip, port=DEFAULT_PORT)
        self.client.connect()
        self.network      = self.client
        self.player_color = "black"

    def _poll(self):
        if self.network is None:
            return
        while not self.network.inbox.empty():
            try:
                msg = self.network.inbox.get_nowait()
            except Exception:
                break
            t = msg.get("type")
            if t == "HELLO":
                self.player_color = msg.get("color", "black")
                self.done = True
            elif t == "DISCONNECT":
                self.error_msg  = "Koneksi terputus."
                self.status_msg = ""
                self.network    = None

        if self.role == "host" and self.network and self.network.connected:
            if not self.done:
                self.done = True

        if self.role == "join" and self.network and self.network.error:
            self.error_msg  = self.network.error
            self.status_msg = ""
            self.network    = None

    def handle_event(self, event):
        W = self.settings.WINDOW_WIDTH
        H = self.settings.WINDOW_HEIGHT
        back_rect = pygame.Rect(W // 2 - 100, H - 70, 200, 44)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if back_rect.collidepoint(event.pos):
                if self.network:
                    self.network.stop()
                self.cancelled = True
                return

        if self.role == "join":
            conn_rect = pygame.Rect(W // 2 - 120, 240, 240, 48)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if conn_rect.collidepoint(event.pos) and self.network is None:
                    self._start_join()
                    return

            if event.type == pygame.KEYDOWN and self.ip_active:
                if event.key == pygame.K_BACKSPACE:
                    self.ip_text = self.ip_text[:-1]
                elif event.key == pygame.K_RETURN:
                    if self.network is None:
                        self._start_join()
                elif event.unicode and len(self.ip_text) < 15:
                    c = event.unicode
                    if c.isdigit() or c == ".":
                        self.ip_text += c

        if event.type == pygame.MOUSEMOTION:
            self.hovered = None
            if back_rect.collidepoint(event.pos):
                self.hovered = "back"
            if self.role == "join":
                conn_rect = pygame.Rect(W // 2 - 120, 240, 240, 48)
                if conn_rect.collidepoint(event.pos):
                    self.hovered = "connect"

    def update(self, dt: float):
        self._poll()
        self.cursor_timer += dt

    def draw(self):
        S  = self.settings
        sc = self.screen
        W, H = S.WINDOW_WIDTH, S.WINDOW_HEIGHT

        sc.fill(BG)
        pygame.draw.rect(sc, BLACK, pygame.Rect(0, 0, W, H), 6)

        title_lbl  = "HOST GAME" if self.role == "host" else "JOIN GAME"
        title_rect = pygame.Rect(W // 2 - 140, 20, 280, 56)
        neo_box(sc, title_rect, YELLOW)
        txt = self.title_font.render(title_lbl, True, BLACK)
        sc.blit(txt, txt.get_rect(center=title_rect.center))

        if self.role == "host":
            self._draw_host(sc, W, H)
        else:
            self._draw_join(sc, W, H)

        if self.error_msg:
            err_rect = pygame.Rect(W // 2 - 180, H - 120, 360, 36)
            neo_box(sc, err_rect, RED, so=3)
            err_txt = self.small_font.render(self.error_msg, True, WHITE)
            sc.blit(err_txt, err_txt.get_rect(center=err_rect.center))

        back_rect = pygame.Rect(W // 2 - 100, H - 70, 200, 44)
        neo_btn(sc, back_rect, "KEMBALI KE MENU",
                self.body_font, PINK if self.hovered == "back" else WHITE,
                hov=self.hovered == "back")

    def _draw_host(self, sc, W, H):
        lines = self.status_msg.split("\n") if self.status_msg else []
        y = 110
        for i, line in enumerate(lines):
            bg  = YELLOW if i == 0 else WHITE
            r   = pygame.Rect(W // 2 - 200, y, 400, 36)
            neo_box(sc, r, bg, so=3)
            fnt = self.body_font if i == 0 else self.input_font
            txt = fnt.render(line, True, BLACK)
            sc.blit(txt, txt.get_rect(center=r.center))
            y += 44

        if self.network and not self.done:
            dots      = "." * (int(self.cursor_timer * 2) % 4)
            wait_rect = pygame.Rect(W // 2 - 120, y + 10, 240, 40)
            neo_box(sc, wait_rect, WHITE, so=3)
            wt = self.body_font.render(f"Menunggu{dots}", True, BLACK)
            sc.blit(wt, wt.get_rect(center=wait_rect.center))

        if self.done:
            ok_rect = pygame.Rect(W // 2 - 140, y + 10, 280, 44)
            neo_box(sc, ok_rect, GREEN, so=3)
            ok_txt = self.body_font.render("LAWAN TERHUBUNG! MEMULAI...", True, BLACK)
            sc.blit(ok_txt, ok_txt.get_rect(center=ok_rect.center))

    def _draw_join(self, sc, W, H):
        lbl_rect = pygame.Rect(W // 2 - 180, 100, 360, 32)
        neo_box(sc, lbl_rect, WHITE, so=2)
        lbl = self.body_font.render("MASUKKAN IP HOST:", True, BLACK)
        sc.blit(lbl, lbl.get_rect(center=lbl_rect.center))

        ip_rect = pygame.Rect(W // 2 - 150, 148, 300, 48)
        neo_box(sc, ip_rect, WHITE, border=BLUE if self.ip_active else BLACK)
        cursor  = "|" if (int(self.cursor_timer * 2) % 2 == 0) else " "
        ip_surf = self.input_font.render(self.ip_text + cursor, True, BLACK)
        sc.blit(ip_surf, ip_surf.get_rect(center=ip_rect.center))

        hint = self.small_font.render("Contoh: 192.168.1.5  (IP teman di jaringan yang sama)", True, (100, 100, 100))
        sc.blit(hint, hint.get_rect(center=(W // 2, 210)))

        conn_rect = pygame.Rect(W // 2 - 120, 240, 240, 48)
        conn_bg   = GREEN if self.network is None else GRAY
        hov       = self.hovered == "connect" and self.network is None
        neo_btn(sc, conn_rect, "HUBUNGKAN", self.body_font, PINK if hov else conn_bg, hov=hov)

        if self.status_msg:
            dots    = "." * (int(self.cursor_timer * 2) % 4)
            st_rect = pygame.Rect(W // 2 - 160, 308, 320, 36)
            neo_box(sc, st_rect, WHITE, so=2)
            st_txt  = self.small_font.render(self.status_msg + dots, True, BLACK)
            sc.blit(st_txt, st_txt.get_rect(center=st_rect.center))

        if self.done:
            ok_rect = pygame.Rect(W // 2 - 140, 360, 280, 44)
            neo_box(sc, ok_rect, GREEN, so=3)
            ok_txt  = self.body_font.render("TERHUBUNG! MEMULAI...", True, BLACK)
            sc.blit(ok_txt, ok_txt.get_rect(center=ok_rect.center))
