import pygame
import sys

from src.game.game import ChessGame
from src.game.online_game import OnlineGame
from src.game.config import GameConfig
from src.config.settings import Settings
from src.ui.menu import Menu
from src.ui.online_menu import OnlineMenu
from src.ui.lobby import Lobby


def run_menu(screen, settings) -> GameConfig:
    menu  = Menu(screen, settings)
    clock = pygame.time.Clock()
    while not menu.done:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            menu.handle_event(event)
        menu.draw()
        pygame.display.flip()
    return menu.config


def run_online_menu(screen, settings) -> str | None:
    om    = OnlineMenu(screen, settings)
    clock = pygame.time.Clock()
    while om.result is None:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            om.handle_event(event)
        om.draw()
        pygame.display.flip()
    return None if om.result == "back" else om.result


def run_lobby(screen, settings, role: str) -> tuple | None:
    lobby = Lobby(screen, settings, role=role)
    clock = pygame.time.Clock()
    while not lobby.done and not lobby.cancelled:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if lobby.network:
                    lobby.network.stop()
                pygame.quit(); sys.exit()
            lobby.handle_event(event)
        lobby.update(dt)
        lobby.draw()
        pygame.display.flip()

    if lobby.cancelled:
        if lobby.network:
            lobby.network.stop()
        return None

    return (lobby.network, lobby.player_color)


def run_game(screen, settings, config: GameConfig):
    game  = ChessGame(screen, settings, config)
    game.request_menu = False
    clock = pygame.time.Clock()
    while not game.request_menu:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            game.handle_event(event)
        game.update(dt)
        game.draw()
        pygame.display.flip()


def run_online_game(screen, settings, config: GameConfig, network):
    game  = OnlineGame(screen, settings, config, network)
    clock = pygame.time.Clock()
    while not game.request_menu:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                network.stop()
                pygame.quit(); sys.exit()
            game.handle_event(event)
        game.update(dt)
        game.draw()
        pygame.display.flip()
    network.stop()


def main():
    pygame.init()
    settings = Settings()
    screen   = pygame.display.set_mode((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
    pygame.display.set_caption("Catur - Chess")

    while True:
        config = run_menu(screen, settings)

        if config.mode == "online":
            role = run_online_menu(screen, settings)
            if role is None:
                continue

            result = run_lobby(screen, settings, role=role)
            if result is None:
                continue

            network, player_color = result
            config.online_role  = role
            config.player_color = player_color
            run_online_game(screen, settings, config, network)
        else:
            run_game(screen, settings, config)


if __name__ == "__main__":
    main()
