import pygame
import os
import pygame.mixer

from src.board.board import Board
from src.config.settings import Settings
from src.ui.draw import Draw
from src.ui.promotion import PromotionPicker
from src.ui.animation import MoveAnimation, pos_to_label
from src.game.config import GameConfig
from src.game.rules import is_in_check, is_checkmate, is_stalemate, legal_moves_for, apply_move, opponent
from src.ai.chess_ai import choose_ai_move
from src.audio.sound_manager import SoundManager

AI_THINK_DELAY      = 0.35
AI_FIRST_MOVE_DELAY = 0.5
MOVE_ANIM_DURATION  = 0.28


class ChessGame:
    def __init__(self, screen, settings: Settings, config: GameConfig | None = None):
        self.screen   = screen
        self.settings = settings
        self.config   = config or GameConfig.local_two_player()
        self.board    = Board()
        self.turn     = "white"
        self.selected       = None
        self.possible_moves = []
        self.renderer       = Draw(screen, settings, self)
        self.move_history   = []
        self.game_over      = None
        self.ai_pending     = False
        self.ai_countdown   = 0.0
        self.status_message = ""
        self.request_menu   = False
        self.pending_promotion  = None
        self.promotion_picker   = None
        self.move_animation     = None
        self.last_move          = None
        self.last_move_hint     = ""
        self._after_anim_callback = None
        self._init_clock()

        self.sound_manager = SoundManager(settings.ASSETS_DIR, enabled=True)

        if not pygame.mixer.get_init():
            pygame.mixer.init()
        self.sounds = {
            "move":    self.load_sound("move.wav", "move.mp3", "chess_move.wav", "chess_move.mp3"),
            "capture": self.load_sound("capture.wav", "capture.mp3"),
            "check":   self.load_sound("check.wav", "check.mp3"),
        }

        self._refresh_status()
        self.sound_manager.play_game_start()

        if self._is_ai_turn():
            self._schedule_ai_move(AI_FIRST_MOVE_DELAY)

    def _init_clock(self):
        if self.config.has_clock():
            secs = self.config.time_minutes * 60
            self.clock = {"white": float(secs), "black": float(secs)}
        else:
            self.clock = {"white": None, "black": None}

    @property
    def ai_color(self) -> str | None:
        return self.config.ai_color if self.config.is_ai_mode() else None

    @property
    def is_animating(self) -> bool:
        return self.move_animation is not None and not self.move_animation.finished

    def load_sound(self, *names):
        for subdir in ("sound", "sounds"):
            for name in names:
                path = os.path.join(self.settings.ASSETS_DIR, subdir, name)
                if os.path.isfile(path):
                    try:
                        return pygame.mixer.Sound(path)
                    except pygame.error:
                        pass
        return None

    def _is_human_turn(self) -> bool:
        if not self.config.is_ai_mode():
            return True
        return self.turn == self.config.player_color

    def _is_ai_turn(self) -> bool:
        return self.config.is_ai_mode() and self.turn == self.ai_color

    def _clock_active_color(self) -> str:
        if self.move_animation:
            return self.move_animation.mover_color
        if self.pending_promotion:
            return self.pending_promotion[1]
        return self.turn

    def _schedule_ai_move(self, delay: float | None = None):
        self.ai_pending   = True
        self.ai_countdown = delay if delay is not None else AI_THINK_DELAY
        self.status_message = "Komputer berpikir..."

    def _set_last_move(self, from_pos, to_pos, is_ai: bool, piece_name: str = ""):
        self.last_move = {"from": from_pos, "to": to_pos, "is_ai": is_ai}
        f, t = pos_to_label(from_pos), pos_to_label(to_pos)
        if is_ai:
            name = {"pawn": "Pion", "knight": "Kuda", "bishop": "Gajah",
                    "rook": "Benteng", "queen": "Menteri", "king": "Raja"}.get(piece_name, "Bidak")
            self.last_move_hint = f"Langkah AI: {name}  {f} -> {t}"
        else:
            self.last_move_hint = f"Langkah terakhir: {f} -> {t}"

    def _start_promotion(self, pos, color: str):
        self.pending_promotion = (pos, color)
        self.promotion_picker  = PromotionPicker(self.screen, self.settings, color)
        self.selected          = None
        self.possible_moves    = []
        self.status_message    = "Pilih bidak promosi (Menteri / Benteng / Gajah / Kuda)"

    def _finish_promotion(self, piece_name: str):
        pos, color = self.pending_promotion
        self.board.promote_pawn_at(pos, piece_name)
        self.pending_promotion = None
        self.promotion_picker  = None
        self.sound_manager.play_promote()
        self._complete_turn(color)

    def _complete_turn(self, mover_color: str):
        self.turn = opponent(mover_color)
        self._after_move()

    def _play_move_sound(self, captured):
        snd = (self.sounds.get("capture") or self.sounds.get("move")) if captured else self.sounds.get("move")
        if snd:
            snd.play()

    def _on_animation_finished(self):
        self.move_animation = None
        if self._after_anim_callback:
            cb = self._after_anim_callback
            self._after_anim_callback = None
            cb()

    def _animate_move(self, from_pos, to_pos, mover_color: str, is_ai: bool, on_complete, apply_now=None):
        piece = self.board.get_piece(from_pos)
        if not piece:
            on_complete()
            return
        image      = piece.image
        piece_name = piece.name
        if apply_now:
            apply_now()
        else:
            self.board.move_piece(from_pos, to_pos)
        self._set_last_move(from_pos, to_pos, is_ai, piece_name)
        self.move_animation       = MoveAnimation(from_pos, to_pos, image, mover_color, self.settings, MOVE_ANIM_DURATION)
        self._after_anim_callback = on_complete
        self.selected             = None
        self.possible_moves       = []

    def _human_move(self, from_pos, to_pos):
        mover = self.turn
        piece = self.board.get_piece(from_pos)
        if not piece:
            return
        needs_promo = piece.name == "pawn" and Board.is_promotion_square(to_pos, mover)

        def after_anim():
            self.move_history.append((from_pos, to_pos, getattr(self, "_last_captured", None)))
            self._play_move_sound(getattr(self, "_last_captured", None))
            if needs_promo or self.board.pawn_needs_promotion(to_pos):
                self._start_promotion(to_pos, mover)
            else:
                self._complete_turn(mover)

        def apply():
            self._last_captured = self.board.move_piece(from_pos, to_pos)

        self._animate_move(from_pos, to_pos, mover, is_ai=False, on_complete=after_anim, apply_now=apply)

    def _execute_ai_move(self):
        move = choose_ai_move(self.board, self.ai_color, self.config.ai_difficulty)
        if not move:
            return
        from_pos, to_pos = move
        piece = self.board.get_piece(from_pos)
        if not piece:
            return
        promo_piece = None
        if piece.name == "pawn" and Board.is_promotion_square(to_pos, self.ai_color):
            promo_piece = self._ai_promotion_choice()

        def apply_clean():
            self._last_captured = self.board.move_piece(from_pos, to_pos)

        def after_anim_clean():
            if promo_piece and self.board.pawn_needs_promotion(to_pos):
                self.board.promote_pawn_at(to_pos, promo_piece)
            self.move_history.append((from_pos, to_pos, getattr(self, "_last_captured", None)))
            self._play_move_sound(getattr(self, "_last_captured", None))
            self.turn = self.config.player_color
            self._after_move()

        self._animate_move(from_pos, to_pos, self.ai_color, is_ai=True, on_complete=after_anim_clean, apply_now=apply_clean)

    def _ai_promotion_choice(self) -> str:
        if self.config.ai_difficulty == "easy":
            import random
            return random.choice(["queen", "queen", "queen", "knight"])
        return "queen"

    def _after_move(self):
        self._update_game_over()
        if not self.game_over and is_in_check(self.board, self.turn):
            snd = self.sounds.get("check")
            if snd:
                snd.play()
        self._refresh_status()
        if not self.game_over and self._is_ai_turn():
            self._schedule_ai_move()

    def _refresh_status(self):
        if self.game_over:
            return
        parts = []
        if self.config.is_ai_mode():
            you   = "Putih" if self.config.player_color == "white" else "Hitam"
            level = {"easy": "Mudah", "medium": "Sedang", "hard": "Sulit"}[self.config.ai_difficulty]
            parts.append(f"VS AI ({level}) | Anda: {you}")
            if self.is_animating and self.move_animation and self.move_animation.mover_color == self.ai_color:
                parts.append("AI menggerakkan bidak...")
            elif self.ai_pending:
                parts.append("Komputer berpikir...")
            else:
                parts.append("Giliran Anda" if self._is_human_turn() else "Giliran Komputer")
        else:
            parts.append(f"2 Pemain | Giliran: {self.turn.capitalize()}")
        if self.config.has_clock():
            parts.append(f"Waktu: {self.config.time_minutes} menit / pemain")
        self.status_message = " | ".join(parts)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.__init__(self.screen, self.settings, self.config)
                return
            if event.key == pygame.K_m:
                self.request_menu = True
                return

        if self.game_over or self.is_animating:
            return

        if self.pending_promotion and self.promotion_picker:
            choice = self.promotion_picker.handle_event(event)
            if choice:
                self._finish_promotion(choice)
            return

        if not self._is_human_turn() or self.ai_pending:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            board_pos = self.renderer.screen_to_board(pygame.mouse.get_pos())
            if board_pos:
                r, c  = board_pos
                piece = self.board.get_piece((r, c))
                if self.selected:
                    if (r, c) in self.possible_moves:
                        self._human_move(self.selected, (r, c))
                    elif piece and piece.color == self.turn:
                        self.selected       = (r, c)
                        self.possible_moves = self.filter_legal_moves(piece)
                    else:
                        self.selected       = None
                        self.possible_moves = []
                elif piece and piece.color == self.turn:
                    self.selected       = (r, c)
                    self.possible_moves = self.filter_legal_moves(piece)

    def filter_legal_moves(self, piece):
        return legal_moves_for(self.board, piece, piece.position)

    def _update_game_over(self):
        if is_checkmate(self.board, self.turn):
            winner = opponent(self.turn)
            if self.config.is_ai_mode():
                msg = "Anda menang! (Skak mat)" if winner == self.config.player_color else "Komputer menang! (Skak mat)"
            else:
                msg = f"Skak mat! {winner.capitalize()} menang."
            self.game_over = msg
            self.sound_manager.play_checkmate()
        elif is_stalemate(self.board, self.turn):
            self.game_over = "Seri (Pat / stalemate)."
            self.sound_manager.play_game_end()

    def _update_clock(self, dt: float):
        if not self.config.has_clock() or self.game_over:
            return
        active = self._clock_active_color()
        if self.clock[active] > 10 and self.clock[active] - dt <= 10:
            self.sound_manager.play_timer_low()
        self.clock[active] -= dt
        if self.clock[active] <= 0:
            self.clock[active] = 0
            winner = opponent(active)
            if self.config.is_ai_mode():
                self.game_over = "Anda menang! (Waktu habis)" if winner == self.config.player_color else "Komputer menang! (Waktu habis)"
            else:
                self.game_over = f"Waktu habis! {winner.capitalize()} menang."
            self.sound_manager.play_game_end()

    def update(self, dt):
        if self.move_animation:
            self.move_animation.update(dt)
            if self.move_animation.finished:
                self._on_animation_finished()
            self._update_clock(dt)
            return
        self._update_clock(dt)
        if self.ai_pending and not self.game_over and not self.pending_promotion:
            self.ai_countdown -= dt
            if self.ai_countdown <= 0:
                self.ai_pending = False
                self._execute_ai_move()

    def draw(self):
        self.renderer.render(
            self.board, self.selected, self.possible_moves, self.move_history,
            self.clock, self.game_over, self.status_message, self.config.has_clock(),
            self.last_move, self.move_animation, self.last_move_hint,
        )
        if self.pending_promotion and self.promotion_picker:
            self.promotion_picker.draw()
