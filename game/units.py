
# a file for all units

from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path

import pygame
from constants import BATTLEFIELD_COLS, BATTLEFIELD_ROWS, COLORS

IMAGE_DIR = Path(__file__).parent / "images"
FRAME_TIME = 0.12
MOVE_FRAME_TIME = 0.085
PATROL_PAUSE = 0.6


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
      self.max_health = health
      self.speed = speed
      self.attack = attack
      self.color = color
      self.target = None
      self.patrol_center = None
      self.previous_patrol_waypoint = None
      self.patrol_wait = 0.0
      self.animation = "idle"
      self.animation_time = 0.0
      self.is_enemy = False
      self.facing_left = False
      self.heading = 0.0
      self.aim_direction = (1, 0)
      self.fire_heading = 0.0
      self.target_zone = None
      self.shot_timer = 0.0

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

   # KI-unterstützt: Reichweite und Feuerrate werden von beiden Teams verwendet.
   fire_range = 6.0
   fire_half_angle = 0.0  # Zero means full coverage.
   target_zone_radius = 0.0
   fire_interval = 1.0
   blast_radius = 0.0
   can_fire_while_moving = False
   can_redeploy = True
   starts_at_hq = True
   combat_move_factor = 1.0
   stops_for_burst = False
   attack_frame_time = FRAME_TIME
   patrol_radius = 2
   patrol_speed = 0.0
   rotates_with_direction = False
   turn_speed = 4 * pi

   def set_patrol(self, destination):
      self.target = self.patrol_center = destination
      self.previous_patrol_waypoint = None
      self.patrol_wait = 0.0

   @property
   def moving(self):
      return self.target is not None and (self.x, self.y) != self.target

   def center(self):
      return self.center_at(self.x, self.y)

   def in_fire_arc(self, dx, dy):
      if not self.fire_half_angle or (dx == 0 and dy == 0):
         return True
      angle = (atan2(dy, dx) - self.fire_heading + pi) % (2 * pi) - pi
      return abs(angle) <= self.fire_half_angle + 1e-9

   @classmethod
   def center_at(cls, x, y):
      cells = cls.footprint(x, y)
      return (
         (x + max(col for col, _ in cells) + 1) / 2,
         (y + max(row for _, row in cells) + 1) / 2,
      )

   def start_attack(self):
      if self.animation == "setup" or self.shot_timer > 0:
         return False
      if self.moving and not (self.can_fire_while_moving or self.stops_for_burst):
         return False
      self.set_animation("attack")
      self.shot_timer = self.fire_interval
      return True

   # KI-unterstützt: Mobile Einheiten behalten beim Feuern ihren Marschbefehl.
   def update(self, dt, firing_on_move=False):
      self.shot_timer = max(0.0, self.shot_timer - dt)
      frame_dt = dt
      if self.moving and not (self.stops_for_burst and self.animation == "attack"):
         if self.animation not in ("move", "attack"):
            self.set_animation("move")
         # KI-unterstützt: Patrouille, gezielter Marsch und Gefecht haben getrennte Geschwindigkeiten.
         speed = self.patrol_speed if self.previous_patrol_waypoint is not None else self.speed
         if firing_on_move:
            speed *= self.combat_move_factor
         turn_factor = self.move(dt, speed)
         if not self.moving:
            self.set_animation("setup" if self.setup_action else "idle")
            if self.setup_action:
               self.facing_left = cos(self.fire_heading) < 0
            if self.patrol_center is not None:
               self.patrol_wait = PATROL_PAUSE
            return
         if self.animation == "move" and self.speed:
            frame_dt *= 0.4 + 0.6 * turn_factor * speed / self.speed
      elif self.rotates_with_direction and self.animation == "attack" and any(self.aim_direction):
         self.turn_toward(*self.aim_direction, dt)

      self.animation_time += frame_dt
      if self.animation in ("setup", "attack"):
         frame_time = self.attack_frame_time if self.animation == "attack" else FRAME_TIME
         if self.animation_time >= len(self.frames[self.animation]) * frame_time:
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
      frame_time = {"attack": self.attack_frame_time, "move": MOVE_FRAME_TIME}.get(self.animation, FRAME_TIME)
      index = int(self.animation_time / frame_time) % len(frames)
      sprite = frames[index]
      scale = min(bounds.width / sprite.get_width(), bounds.height / sprite.get_height())
      size = (max(1, round(sprite.get_width() * scale)),
              max(1, round(sprite.get_height() * scale)))
      image = pygame.transform.scale(sprite, size)
      # KI-unterstützt: Der Panzerrumpf folgt der Fahrtrichtung auch beim Feuern.
      if self.rotates_with_direction:
         cell = grid_rect(self.x, self.y, 1)
         angle = -degrees(atan2(sin(self.heading) * cell.height, cos(self.heading) * cell.width))
         image = pygame.transform.rotozoom(image, angle, 1.0)
      elif self.facing_left:
         image = pygame.transform.flip(image, True, False)
      sprite_rect = image.get_rect(center=bounds.center)
      screen.blit(image, sprite_rect)

      if self.is_enemy or self.health < self.max_health:
         bar = pygame.Rect(bounds.left, bounds.top, bounds.width, 4)
         pygame.draw.rect(screen, COLORS["DARK_BLUE"], bar)
         bar.width = round(bar.width * self.health / self.max_health)
         color = COLORS["RED"] if self.is_enemy else COLORS["CYAN"]
         pygame.draw.rect(screen, color, bar)

      if self.animation == "attack":
         effect_frames = effects["muzzle_flash"]
         effect = effect_frames[min(index, len(effect_frames) - 1)]
         effect_size = max(1, bounds.height // 2)
         effect = pygame.transform.scale(effect, (effect_size, effect_size))
         if self.rotates_with_direction:
            dx, dy = self.aim_direction
            aim = pygame.Vector2(dx * cell.width, dy * cell.height)
            if aim.length_squared():
               muzzle = pygame.Vector2(bounds.center) + aim.normalize() * (min(bounds.size) * 0.45)
               effect = pygame.transform.rotate(effect, -aim.as_polar()[1])
               screen.blit(effect, effect.get_rect(center=muzzle))
         elif self.facing_left:
            effect = pygame.transform.flip(effect, True, False)
            screen.blit(effect, effect.get_rect(midright=sprite_rect.midleft))
         else:
            screen.blit(effect, effect.get_rect(midleft=sprite_rect.midright))

   # KI-unterstützt: Die Blickrichtung folgt der kürzesten Drehung pro Frame.
   def turn_toward(self, dx, dy, dt):
      difference = (atan2(dy, dx) - self.heading + pi) % (2 * pi) - pi
      max_turn = self.turn_speed * dt
      self.heading += max(-max_turn, min(max_turn, difference))
      return abs(difference)

   def move(self, dt, speed):
      if self.target is None or (self.x, self.y) == self.target:
         return 1.0

      target_x, target_y = self.target
      dx = target_x - self.x
      dy = target_y - self.y
      turn_angle = self.turn_toward(dx, dy, dt)
      if self.animation != "attack":
         self.facing_left = cos(self.heading) < 0
      distance = hypot(dx, dy)
      turn_factor = 1 - 0.55 * turn_angle / pi
      step = speed * dt * turn_factor
      if step >= distance:
         self.x, self.y = self.target
      else:
         self.x += dx * step / distance
         self.y += dy * step / distance
      return turn_factor

# KI-unterstützt: Kaufpreise und Kampfwerte der Verteidiger für das Münzsystem abgestimmt.
class Soldier(Unit):
    sprite_name = "soldier"
    patrol_speed = 0.95
    cost = 30
    fire_range = 6.75
    can_fire_while_moving = True
    combat_move_factor = 0.50
    size = 1  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health=100,
          speed=2.6,
          attack=17,
          color = COLORS["DARK_BLUE"],  # Temporary unit color
          #prio=None #machen!
          )

class Tank(Unit):
    sprite_name = "tank"
    rotates_with_direction = True
    turn_speed = 2 * pi
    patrol_radius = 3
    patrol_speed = 0.90
    cost = 110
    blast_radius = 1.5
    fire_range = 8.0
    fire_interval = 1.85
    can_fire_while_moving = True
    combat_move_factor = 0.85
    size = 4  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 250,
          speed = 2.25,
          attack = 58,
          color = COLORS["STEEL_GREY"],  # Temporary unit color
          )

# Werte
class Sniper(Unit):
    sprite_name = "sniper"
    can_redeploy = False
    starts_at_hq = False
    cost = 75
    fire_range = hypot(BATTLEFIELD_COLS, BATTLEFIELD_ROWS)
    fire_half_angle = pi / 24
    fire_interval = 2.1
    size = 1  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 80,
          speed = 0.0,
          attack = 58,
          color = COLORS["GREEN"],  # Temporary unit color
          )

# Werte
class MachineGunner(Unit):
    sprite_name = "machine_gunner"
    patrol_speed = 0.75
    cost = 65
    fire_range = 5.5
    fire_interval = 0.55
    stops_for_burst = True
    attack_frame_time = 0.06
    size = 2  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 125,
          speed = 2.0,
          attack = 16,
          color = COLORS["RED"],  # Temporary unit color
          )

class Artillery(Unit):
    sprite_name = "artillery"
    can_redeploy = False
    cost = 105
    blast_radius = 2.5
    target_zone_radius = 4.0
    fire_interval = 2.5
    move_action = "transport"
    setup_action = "build"
    size = 3  # Number of occupied grid cells

    def __init__(self, x, y):
       super().__init__(
          x, 
          y, 
          health = 105,
          speed = 1.3,
          attack = 62,
          color = COLORS["GOLD"],  # Temporary unit color
          )
