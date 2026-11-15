
# a file for all units

from math import hypot  # Measure distance to the target
from pathlib import Path

import pygame
from constants import COLORS

IMAGE_DIR = Path(__file__).parent / "images"
FRAME_TIME = 0.12


def load_frames(directory, action):
   paths = sorted(directory.glob(f"{action}_*.png"))
   if not paths:
      raise FileNotFoundError(f"Missing {action} frames in {directory}")
   return tuple(pygame.image.load(path).convert_alpha() for path in paths)


class Unit:
   # unit position, rendering, and movement in grid coordinates
   def __init__(self, x, y, health, speed, attack, color):
      self.x = x
      self.y = y
      self.health = health
      self.speed = speed
      self.attack = attack
      self.color = color
      self.target = None
      self.animation = "idle"
      self.animation_time = 0.0

   @classmethod
   def load_graphics(cls):
      directory = IMAGE_DIR / "units" / cls.sprite_name
      cls.frames = {
         "idle": load_frames(directory, "idle"),
         "move": load_frames(directory, cls.move_action),
         "attack": load_frames(directory, "attack"),
      }
      if cls.setup_action:
         cls.frames["setup"] = load_frames(directory, cls.setup_action)

   move_action = "move"
   setup_action = None

   def set_animation(self, animation):
      self.animation = animation
      self.animation_time = 0.0

   def start_attack(self):
      if self.animation == "idle" and (self.x, self.y) == self.target:
         self.set_animation("attack")

   def update(self, dt):
      if self.target is not None and (self.x, self.y) != self.target:
         if self.animation != "move":
            self.set_animation("move")
         self.move(dt)
         if (self.x, self.y) == self.target:
            self.set_animation("setup" if self.setup_action else "idle")
            return

      self.animation_time += dt
      if self.animation in ("setup", "attack"):
         if self.animation_time >= len(self.frames[self.animation]) * FRAME_TIME:
            self.set_animation("idle")

   # define and draw the occupied cells
   @classmethod
   def footprint(cls, col, row):
      offsets = ((0, 0), (1, 0), (0, 1), (1, 1))
      return [(col + dx, row + dy) for dx, dy in offsets[:cls.size]]

   def draw(self, screen, grid_rect, effects):
      bounds = grid_rect(self.x, self.y, 1).unionall(
         [grid_rect(col, row, 1) for col, row in self.footprint(self.x, self.y)]
      )
      if not bounds.width or not bounds.height:
         return

      frames = self.frames[self.animation]
      index = int(self.animation_time / FRAME_TIME) % len(frames)
      sprite = frames[index]
      scale = min(bounds.width / sprite.get_width(), bounds.height / sprite.get_height())
      size = (max(1, round(sprite.get_width() * scale)),
              max(1, round(sprite.get_height() * scale)))
      image = pygame.transform.scale(sprite, size)
      sprite_rect = image.get_rect(center=bounds.center)
      screen.blit(image, sprite_rect)

      if self.animation == "attack":
         effect_frames = effects[self.attack_effect]
         effect = effect_frames[min(index, len(effect_frames) - 1)]
         effect_size = max(1, bounds.height // 2)
         effect = pygame.transform.scale(effect, (effect_size, effect_size))
         screen.blit(effect, effect.get_rect(midleft=sprite_rect.midright))

   attack_effect = "muzzle_flash"

   def move(self, dt):
      if self.target is None or (self.x, self.y) == self.target:
         return

      target_x, target_y = self.target
      dx = target_x - self.x
      dy = target_y - self.y
      distance = hypot(dx, dy)
      step = self.speed * dt
      if step >= distance:
         self.x, self.y = self.target
      else:
         self.x += dx * step / distance
         self.y += dy * step / distance

class Soldier(Unit):
    sprite_name = "soldier"
    size = 1  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health=100,
          speed=2,
          attack=10,
          color = COLORS["DARK_BLUE"],  # Temporary unit color
          #prio=None #machen!
          )

class Tank(Unit):
    sprite_name = "tank"
    size = 4  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 300,
          speed = 2.5,
          attack = 50,
          color = COLORS["STEEL_GREY"],  # Temporary unit color
          )

# Werte
class Sniper(Unit):
    sprite_name = "sniper"
    size = 1  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 300,
          speed = 1.7,
          attack = 50,
          color = COLORS["GREEN"],  # Temporary unit color
          )

# Werte
class MachineGunner(Unit):
    sprite_name = "machine_gunner"
    size = 2  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 300,
          speed = 1.5,
          attack = 50,
          color = COLORS["RED"],  # Temporary unit color
          )

class Artillery(Unit):
    sprite_name = "artillery"
    move_action = "transport"
    setup_action = "build"
    attack_effect = "explosion"
    size = 3  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 300,
          speed = 1,
          attack = 50,
          color = COLORS["GOLD"],  # Temporary unit color
          )
