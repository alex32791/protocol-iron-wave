"""Optional, rate-limited playback for the game's arcade sound effects."""

from pathlib import Path
from time import monotonic

import pygame


class SoundEffects:
    SETTINGS = {
        "select": (0.25, 0.04),
        "deploy": (0.35, 0.10),
        "attack": (0.20, 0.09),
        "impact": (0.30, 0.18),
        "wave": (0.35, 0.50),
        "defeat": (0.40, 0.50),
    }

    def __init__(self):
        self.sounds = {}
        self.last_played = {}
        if not pygame.mixer.get_init():
            return
        directory = Path(__file__).parent / "sounds" / "effects"
        for name, (volume, _) in self.SETTINGS.items():
            try:
                sound = pygame.mixer.Sound(directory / f"{name}.wav")
                sound.set_volume(volume)
                self.sounds[name] = sound
            except (pygame.error, OSError):
                continue

    def play(self, name):
        sound = self.sounds.get(name)
        if sound is None or not pygame.mixer.get_init():
            return
        now = monotonic()
        if now - self.last_played.get(name, float("-inf")) < self.SETTINGS[name][1]:
            return
        if sound.play() is not None:
            self.last_played[name] = now
