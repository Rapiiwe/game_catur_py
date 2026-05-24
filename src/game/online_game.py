import pygame
import os
import pygame.mixer

from src.board.board import Board
from src.config.settings import Settings
from src.ui.draw import Draw
from src.ui.promotion import PromotionPicker
from src.ui.animation import MoveAnimation, pos_to_label
from src.game.config import GameConfig
from src.game.rules import is_in_check, is_checkmate, is_stalemate, legal_moves_for, opponent
from src.audio.sound_manager import SoundManager
from src.network.protocol import msg_move, msg_promote, msg_resign

MOVE_ANIM_DURATION = 0.28


class OnlineGame:
    def __init__(self, screen, settings: Settings, config: GameConfig, network):
        self.screen   = screen
        self.settings = settings
        self.config   = config
        self.network  = network

        self.board          = Board()
        self.turn           = "white"
        self.selected       = None
        self.possible_moves = []
        self.renderer       = Draw(screen, settings, self)
        self.move_history   = []
        self.game_over      = None
        self.status_message = ""
        self.request_menu   = False

        self.pending_promotion         = None
        self.promotion_picker          = None
        self._pending_remote_promo_pos = None

        self.move_animation       = None
        self.last_move            = None
        self.last_move_hint       = ""
        self._after_anim_callback = None
        self._last_captured       = None
        self.disconnected         = False

        self._init_clock()
        self._init_sound()
        self._refresh_status()

    def _init_clock(self):
        if self.config.has_clock():
            secs = self.config.time_minutes * 60
            self.clock = {"white": float(secs), "black": float(secs)}
        else:
            self.clock = {"white": None, "black": None}

    def _init_sound(self):
        self.sound_manager = SoundManager(self.settings.ASSETS_DIR, enabled=True)
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        self.sounds = {
            "move":    self._load_sound("chess_move.mp3", "move.wav", "move.mp3"),
            "capture": self._load_sound("capture.wav", "capture.mp3"),
            "check":   self._load_sound("check.wav", "check.mp3"),
        }

    def _load_sound(self, *names):
        for subdir in ("sound", "sounds"):
            for name in names:
                path = os.path.join(self.settings.ASSETS_DIR, subdir, name)
                if os.path.isfile(path):
                    try:
                        return pygame.mixer.Sound(path)
                    except pygame.error:
                        pass
        return None

    @property
    def my_color(self) -> str:
        return self.config.player_color

    @property
    def is_my_turn(self) -> bool:
        return self.turn == self.my_color and not self.game_over

    @property
    def is_animating(self) -> bool:
        return self.move_animation is not None and not self.move_animation.finished

    def _clock_active_color(self) -> str:
        if self.move_animation:
            return self.move_animation.mover_color
        if self.pending_promotion:
            return self.pending_promotion[1]
        return self.turn

    def _update_clock(self, dt: float):
        if not self.config.has_clock() or self.game_over:
            return
        active = self._clock_active_color()
        if self.clock[active] is None:
            return
        if self.clock[active] > 10 and self.clock[active] - dt <= 10:
            self.sound_manager.play_timer_low()
        self.clock[active] -= dt
        if self.clock[active] <= 0:
            self.clock[active] = 0
            winner    = opponent(active)
            color_lbl = "Anda" if winner == self.my_color else "Lawan"
            self.game_over = f"{color_lbl} menang! (Waktu habis)"
            self.sound_manager.play_game_end()

    def _refresh_status(self):
        if self.game_over:
            return
        if self.disconnected:
            self.status_message = "Lawan terputus dari jaringan!"
            return
        my_lbl  = "Putih" if self.my_color == "white" else "Hitam"
        opp_lbl = "Hitam" if self.my_color == "white" else "Putih"
        if self.is_my_turn:
            self.status_message = f"Online | Anda ({my_lbl}) | Giliran Anda"
        else:
            self.status_message = f"Online | Anda ({my_lbl}) | Menunggu lawan ({opp_lbl})..."

    def _poll_network(self):
        while not self.network.inbox.empty():
            try:
                msg = self.network.inbox.get_nowait()
            except Exception:
                break
            self._handle_network_msg(msg)

    def _handle_network_msg(self, msg: dict):
        t = msg.get("type")
        if t == "HELLO":
            pass
        elif t == "MOVE":
            self._apply_remote_move(tuple(msg["from"]), tuple(msg["to"]))
        elif t == "PROMOTE":
            piece = msg.get("piece", "queen")
            if self._pending_remote_promo_pos:
                self.board.promote_pawn_at(self._pending_remote_promo_pos, piece)
                self._pending_remote_promo_pos = None
                self._complete_turn(opponent(self.my_color))
        elif t == "RESIGN":
            my_lbl = "Anda" if self.my_color == "white" else "Hitam"
            self.game_over = f"{my_lbl} menang! (Lawan menyerah)"
            self.sound_manager.play_checkmate()
        elif t == "DISCONNECT":
            self.disconnected = True
            self._refresh_status()
        elif t == "PING":
            from src.network.protocol import msg_pong
            self.network.send(msg_pong())

    def _apply_remote_move(self, from_pos, to_pos):
        piece = self.board.get_piece(from_pos)
        if not piece:
            return
        remote_color = opponent(self.my_color)
        needs_promo  = piece.name == "pawn" and Board.is_promotion_square(to_pos, remote_color)

        def apply():
            self._last_captured = self.board.move_piece(from_pos, to_pos)

        def after_anim():
            self._play_move_sound(self._last_captured)
            self.move_history.append((from_pos, to_pos, self._last_captured))
            if needs_promo or self.board.pawn_needs_promotion(to_pos):
                self._pending_remote_promo_pos = to_pos
            else:
                self._complete_turn(remote_color)

        self._set_last_move(from_pos, to_pos, is_remote=True, piece_name=piece.name)
        self._animate_move(from_pos, to_pos, remote_color, on_complete=after_anim, apply_now=apply)

    def _local_move(self, from_pos, to_pos):
        mover = self.turn
        piece = self.board.get_piece(from_pos)
        if not piece:
            return
        needs_promo = piece.name == "pawn" and Board.is_promotion_square(to_pos, mover)

        def apply():
            self._last_captured = self.board.move_piece(from_pos, to_pos)

        def after_anim():
            self._play_move_sound(self._last_captured)
            self.move_history.append((from_pos, to_pos, self._last_captured))
            self.network.send(msg_move(from_pos, to_pos))
            if needs_promo or self.board.pawn_needs_promotion(to_pos):
                self._start_promotion(to_pos, mover)
            else:
                self._complete_turn(mover)

        self._set_last_move(from_pos, to_pos, is_remote=False, piece_name=piece.name)
        self._animate_move(from_pos, to_pos, mover, on_complete=after_anim, apply_now=apply)

    def _start_promotion(self, pos, color: str):
        self.pending_promotion = (pos, color)
        self.promotion_picker  = PromotionPicker(self.screen, self.settings, color)
        self.selected          = None
        self.possible_moves    = []
        self.status_message    = "Pilih bidak promosi"

    def _finish_promotion(self, piece_name: str):
        pos, color = self.pending_promotion
        self.board.promote_pawn_at(pos, piece_name)
        self.pending_promotion = None
        self.promotion_picker  = None
        self.sound_manager.play_promote()
        self.network.send(msg_promote(piece_name))
        self._complete_turn(color)

    def _complete_turn(self, mover_color: str):
        self.turn = opponent(mover_color)
        self._after_move()

    def _after_move(self):
        self._update_game_over()
        if not self.game_over and is_in_check(self.board, self.turn):
            snd = self.sounds.get("check")
            if snd:
                snd.play()
        self._refresh_status()

    def _update_game_over(self):
        if is_checkmate(self.board, self.turn):
            winner = opponent(self.turn)
            lbl = "Anda" if winner == self.my_color else "Lawan"
            self.game_over = f"{lbl} menang! (Skak mat)"
            self.sound_manager.play_checkmate()
        elif is_stalemate(self.board, self.turn):
            self.game_over = "Seri (Pat / stalemate)."
            self.sound_manager.play_game_end()

    def _animate_move(self, from_pos, to_pos, mover_color, on_complete, apply_now=None):
        piece = self.board.get_piece(from_pos)
        if not piece:
            on_complete()
            return
        image = piece.image
        if apply_now:
            apply_now()
        else:
            self.board.move_piece(from_pos, to_pos)
        self.move_animation       = MoveAnimation(from_pos, to_pos, image, mover_color, self.settings, MOVE_ANIM_DURATION)
        self._after_anim_callback = on_complete
        self.selected             = None
        self.possible_moves       = []

    def _on_animation_finished(self):
        self.move_animation = None
        if self._after_anim_callback:
            cb = self._after_anim_callback
            self._after_anim_callback = None
            cb()

    def _set_last_move(self, from_pos, to_pos, is_remote: bool, piece_name=""):
        self.last_move = {"from": from_pos, "to": to_pos, "is_ai": is_remote}
        f, t  = pos_to_label(from_pos), pos_to_label(to_pos)
        names = {"pawn": "Pion", "knight": "Kuda", "bishop": "Gajah",
                 "rook": "Benteng", "queen": "Menteri", "king": "Raja"}
        n = names.get(piece_name, "Bidak")
        self.last_move_hint = f"Langkah lawan: {n}  {f} → {t}" if is_remote else f"Langkah Anda: {n}  {f} → {t}"

    def _play_move_sound(self, captured):
        snd = (self.sounds.get("capture") or self.sounds.get("move")) if captured else self.sounds.get("move")
        if snd:
            snd.play()

    def filter_legal_moves(self, piece):
        return legal_moves_for(self.board, piece, piece.position)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                self.network.send(msg_resign())
                self.request_menu = True
                return

        if self.game_over or self.is_animating:
            return

        if self.pending_promotion and self.promotion_picker:
            choice = self.promotion_picker.handle_event(event)
            if choice:
                self._finish_promotion(choice)
            return

        if not self.is_my_turn:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = self.renderer.screen_to_board(pygame.mouse.get_pos())
            if not pos:
                return
            r, c  = pos
            piece = self.board.get_piece((r, c))
            if self.selected:
                if (r, c) in self.possible_moves:
                    self._local_move(self.selected, (r, c))
                elif piece and piece.color == self.turn:
                    self.selected       = (r, c)
                    self.possible_moves = self.filter_legal_moves(piece)
                else:
                    self.selected       = None
                    self.possible_moves = []
            elif piece and piece.color == self.turn:
                self.selected       = (r, c)
                self.possible_moves = self.filter_legal_moves(piece)

    def update(self, dt: float):
        self._poll_network()
        if self.move_animation:
            self.move_animation.update(dt)
            if self.move_animation.finished:
                self._on_animation_finished()
            self._update_clock(dt)
            return
        self._update_clock(dt)

    def draw(self):
        self.renderer.render(
            self.board, self.selected, self.possible_moves, self.move_history,
            self.clock, self.game_over, self.status_message, self.config.has_clock(),
            self.last_move, self.move_animation, self.last_move_hint,
        )
        if self.pending_promotion and self.promotion_picker:
            self.promotion_picker.draw()
