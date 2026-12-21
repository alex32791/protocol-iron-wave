import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game"))

import pygame
from sound_effects import SoundEffects


class SoundEffectsTests(unittest.TestCase):
    def test_assets_and_rate_limit(self):
        pygame.mixer.init()
        try:
            effects = SoundEffects()
            self.assertEqual(set(effects.sounds), set(effects.SETTINGS))
            effects.play("attack")
            first = effects.last_played["attack"]
            effects.play("attack")
            self.assertEqual(effects.last_played["attack"], first)
        finally:
            pygame.mixer.quit()

    def test_audio_disabled(self):
        with patch("pygame.mixer.get_init", return_value=None):
            effects = SoundEffects()
            effects.play("attack")
            self.assertFalse(effects.sounds)


if __name__ == "__main__":
    unittest.main()
