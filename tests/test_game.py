import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game"))

import pygame
from game import Game, HQ_MAX_HEALTH, STARTING_COINS
from main import TitleScreen
from units import Artillery, MachineGunner, Sniper, Soldier, Tank


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen = pygame.display.set_mode((1000, 700))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.game = Game(self.screen, *self.screen.get_size())
        self.game.update_layout()

    def test_title_keyboard(self):
        title = TitleScreen()
        title.draw(self.screen)
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
        self.assertEqual(title.action(event, self.screen.get_size()), "START")

    def test_deploy_and_render_each_unit(self):
        for unit_class in (Soldier, Artillery, Sniper, MachineGunner, Tank):
            self.game.coins = 1000
            location = next(self.game.valid_placements(unit_class))
            self.game.deploy_unit(unit_class, location, 0, (20, 12))
            self.assertEqual(self.game.coins, 1000 - unit_class.cost)
        for _ in range(100):
            self.game.update(0.1)
        self.game.draw_game()
        self.assertEqual(len(self.game.units), 5)
        self.assertTrue(self.game.enemies)

    def test_reset_after_defeat(self):
        self.game.hq_health = 0
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
        self.assertEqual(self.game.hq_health, HQ_MAX_HEALTH)
        self.assertEqual(self.game.coins, STARTING_COINS)
        self.assertFalse(self.game.enemies)


if __name__ == "__main__":
    unittest.main()
