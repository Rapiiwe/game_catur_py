import pygame
import os
from typing import Optional


class SoundManager:
    def __init__(self, assets_dir: str, enabled: bool = True):
        self.assets_dir = assets_dir
        self.sound_dir  = os.path.join(assets_dir, "sound")
        self.enabled    = enabled
        self.sounds     = {}
        self.volume     = 0.7

        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            except pygame.error:
                self.enabled = False

        self._load_sounds()

    def _load_sounds(self):
        if not self.enabled:
            return
        sound_files = {
            'move': 'move.wav', 'capture': 'capture.wav', 'check': 'check.wav',
            'checkmate': 'checkmate.wav', 'castle': 'castle.wav', 'promote': 'promote.wav',
            'button_click': 'button_click.wav', 'button_hover': 'button_hover.wav',
            'game_start': 'game_start.wav', 'game_end': 'game_end.wav',
            'illegal': 'illegal.wav', 'timer_low': 'timer_low.wav',
        }
        for sound_name, filename in sound_files.items():
            filepath = os.path.join(self.sound_dir, filename)
            if os.path.exists(filepath):
                try:
                    sound = pygame.mixer.Sound(filepath)
                    sound.set_volume(self.volume)
                    self.sounds[sound_name] = sound
                except pygame.error:
                    pass

    def play(self, sound_name: str, volume: Optional[float] = None):
        if not self.enabled or sound_name not in self.sounds:
            return
        try:
            sound = self.sounds[sound_name]
            if volume is not None:
                sound.set_volume(volume)
            sound.play()
        except pygame.error:
            pass

    def stop(self, sound_name: str):
        if sound_name in self.sounds:
            self.sounds[sound_name].stop()

    def stop_all(self):
        pygame.mixer.stop()

    def set_volume(self, volume: float):
        self.volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.volume)

    def toggle_enabled(self):
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop_all()
        return self.enabled

    def is_enabled(self) -> bool:
        return self.enabled

    def get_available_sounds(self) -> list:
        return list(self.sounds.keys())

    def play_move(self):         self.play('move')
    def play_capture(self):      self.play('capture')
    def play_check(self):        self.play('check')
    def play_checkmate(self):    self.play('checkmate')
    def play_castle(self):       self.play('castle')
    def play_promote(self):      self.play('promote')
    def play_button_click(self): self.play('button_click', volume=0.5)
    def play_button_hover(self): self.play('button_hover', volume=0.3)
    def play_game_start(self):   self.play('game_start')
    def play_game_end(self):     self.play('game_end')
    def play_illegal(self):      self.play('illegal', volume=0.4)
    def play_timer_low(self):    self.play('timer_low', volume=0.6)
