import pygame
from src.config.settings import Settings

BG     = (255, 243, 210)
BLACK  = (  0,   0,   0)
WHITE  = (255, 255, 255)
YELLOW = (255, 220,   0)
ORANGE = (255, 140,   0)
BLUE   = ( 30, 100, 255)
GREEN  = ( 50, 200, 100)
PINK   = (255, 100, 180)
SO = 4
BW = 3


def neo_btn(surface, rect, label, font, bg, hov=False, text_color=BLACK):
    draw_rect = pygame.Rect(rect.x + (2 if hov else 0), rect.y + (2 if hov else 0), rect.width, rect.height)
    so = SO - 2 if hov else SO
    pygame.draw.rect(surface, BLACK, pygame.Rect(draw_rect.x + so, draw_rect.y + so, draw_rect.width, draw_rect.height))
    pygame.draw.rect(surface, bg, draw_rect)
    pygame.draw.rect(surface, BLACK, draw_rect, BW)
    txt = font.render(label, True, text_color)
    surface.blit(txt, txt.get_rect(center=draw_rect.center))


class OnlineMenu:
    def __init__(self, screen, settings: Settings):
        self.screen   = screen
        self.settings = settings

        self.title_font = pygame.font.SysFont("Arial Black", 32, bold=True)
        self.btn_font   = pygame.font.SysFont("Arial Black", 20, bold=True)
        self.desc_font  = pygame.font.SysFont("Arial",       13)

        self.result  = None
        self.hovered = None

    def handle_event(self, event):
        W = self.settings.WINDOW_WIDTH
        H = self.settings.WINDOW_HEIGHT

        host_rect = pygame.Rect(W // 2 - 130, 130, 260, 70)
        join_rect = pygame.Rect(W // 2 - 130, 230, 260, 70)
        back_rect = pygame.Rect(W // 2 - 100, H - 80, 200, 48)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if host_rect.collidepoint(event.pos):
                self.result = "host"
            elif join_rect.collidepoint(event.pos):
                self.result = "join"
            elif back_rect.collidepoint(event.pos):
                self.result = "back"

        if event.type == pygame.MOUSEMOTION:
            self.hovered = None
            for name, r in [("host", host_rect), ("join", join_rect), ("back", back_rect)]:
                if r.collidepoint(event.pos):
                    self.hovered = name

    def draw(self):
        S  = self.settings
        sc = self.screen
        W, H = S.WINDOW_WIDTH, S.WINDOW_HEIGHT

        sc.fill(BG)
        pygame.draw.rect(sc, BLACK, pygame.Rect(0, 0, W, H), 6)

        title_rect = pygame.Rect(W // 2 - 160, 20, 320, 60)
        pygame.draw.rect(sc, BLACK, pygame.Rect(title_rect.x + SO, title_rect.y + SO, title_rect.width, title_rect.height))
        pygame.draw.rect(sc, YELLOW, title_rect)
        pygame.draw.rect(sc, BLACK, title_rect, BW)
        t = self.title_font.render("MAIN ONLINE", True, BLACK)
        sc.blit(t, t.get_rect(center=title_rect.center))

        sub = self.desc_font.render("Pilih peran Anda — Host membuat game, Join bergabung ke game teman", True, (80, 80, 80))
        sc.blit(sub, sub.get_rect(center=(W // 2, 105)))

        host_rect = pygame.Rect(W // 2 - 130, 130, 260, 70)
        neo_btn(sc, host_rect, "HOST GAME", self.btn_font, ORANGE if self.hovered == "host" else WHITE, hov=self.hovered == "host")
        h_desc = self.desc_font.render("Buat game & bagikan IP ke teman", True, (80, 80, 80))
        sc.blit(h_desc, h_desc.get_rect(center=(W // 2, 212)))

        join_rect = pygame.Rect(W // 2 - 130, 230, 260, 70)
        neo_btn(sc, join_rect, "JOIN GAME", self.btn_font, BLUE if self.hovered == "join" else WHITE, hov=self.hovered == "join", text_color=WHITE)
        j_desc = self.desc_font.render("Masukkan IP teman & bergabung", True, (80, 80, 80))
        sc.blit(j_desc, j_desc.get_rect(center=(W // 2, 312)))

        pygame.draw.line(sc, BLACK, (W // 2 - 160, 330), (W // 2 + 160, 330), 2)

        info_rect = pygame.Rect(W // 2 - 180, 345, 360, 80)
        pygame.draw.rect(sc, BLACK, pygame.Rect(info_rect.x + 3, info_rect.y + 3, info_rect.width, info_rect.height))
        pygame.draw.rect(sc, WHITE, info_rect)
        pygame.draw.rect(sc, BLACK, info_rect, BW)
        for i, line in enumerate(["Pastikan kedua perangkat terhubung", "ke jaringan WiFi / LAN yang sama.", "Port yang digunakan: 55555"]):
            s = self.desc_font.render(line, True, BLACK)
            sc.blit(s, s.get_rect(center=(W // 2, 360 + i * 18)))

        back_rect = pygame.Rect(W // 2 - 100, H - 80, 200, 48)
        neo_btn(sc, back_rect, "KEMBALI", self.btn_font, PINK if self.hovered == "back" else WHITE, hov=self.hovered == "back")
