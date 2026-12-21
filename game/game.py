
# file for the game part

from dataclasses import dataclass
from math import atan2, ceil, cos, floor, hypot, lcm, pi, sin
from random import shuffle

import pygame
import ui
from constants import BATTLEFIELD_COLS, BATTLEFIELD_ROWS, HQ_IMAGE, COLORS, UNITY_TYPES
from units import IMAGE_DIR, Artillery, MachineGunner, Sniper, Soldier, Tank, Unit, load_frames
from sound_effects import SoundEffects

# KI-unterstützt: Gegnerprofile mit eigenem Leben, Tempo, Schaden, Reichweite und Schussintervall.
ENEMY_PROFILES = (
  (Soldier, 44, 3.35, 9, 5.0, 1.05),
  (MachineGunner, 72, 2.55, 7, 4.5, 0.60),
  (Sniper, 52, 2.35, 22, 11.5, 2.10),
  (Tank, 185, 1.75, 32, 7.75, 1.95),
)
HQ_MAX_HEALTH = 300
WAVE_DELAY = 8.0
SPAWN_INTERVAL = 2.0
STARTING_COINS = 140
WAVE_CLEAR_REWARD = 25
KILL_REWARDS = {Soldier: 14, MachineGunner: 20, Sniper: 22, Tank: 36}
SHELL_SPEED = 22.0
BULLET_SPEED = 38.0
EXPLOSION_TIME = 0.4
DEFENSE_GRID_LEFT = 12.8
HQ_POSITION = (-9.4, 10.5)
HQ_GRID_SIZE = 5.5


# KI-unterstützt: Flugzustand für sichtbare Kugeln und Explosivgeschosse.
@dataclass
class Projectile:
  source: Unit
  target: Unit | None
  position: pygame.Vector2
  destination: pygame.Vector2

# a class for the game
class Game:
  def __init__(self, screen, width, height):
    self.sfx = SoundEffects()
    self.screen = screen
    self.screen_width = width
    self.screen_height = height
    self.bar_height = 94

    self.hq_original = pygame.image.load(HQ_IMAGE).convert_alpha()
    self.hq_image = self.hq_original
    self.battlefield = pygame.image.load(IMAGE_DIR / "battlefield.png").convert()
    self.battlefield_scaled = None

    # load fonts
    self.font = pygame.font.SysFont("arial", 15)

    # save buttons
    self.game_buttons = {label: pygame.Rect(0, 0, 140, 48) for label in UNITY_TYPES}

    # unit class mapping
    self.unit_classes = {
      "Soldier": Soldier,
      "Artillery": Artillery,
      "Sniper": Sniper,
      "Machine Gunner": MachineGunner,
      "Tank": Tank,
    }
    for unit_class in self.unit_classes.values():
      unit_class.load_graphics()
    self.card_icons = {}
    self.attack_effects = {"muzzle_flash": load_frames(IMAGE_DIR / "effects", "muzzle_flash")}
    self.explosion_frames = load_frames(IMAGE_DIR / "effects", "explosion")

    # grid slots
    self.grid_rows = BATTLEFIELD_ROWS

    self.reset_battle()

  def reset_battle(self):
    self.units = []
    self.enemies = []
    self.projectiles = []
    self.explosions = []
    self.coins = STARTING_COINS
    self.selected_unit = None  # Unit class awaiting a destination
    self.aim_placement = None
    self.unit_to_move = None
    self.hq_health = HQ_MAX_HEALTH
    self.wave = 1
    self.enemies_to_spawn = 0
    self.wave_preparing = True
    self.spawn_timer = WAVE_DELAY

  # draws the game
  def draw_game(self):
    # draw the grid, placement highlights, and HQ
    self.update_layout()
    self.screen.fill(COLORS["CYAN"])
    battlefield_size = (self.screen_width, self.screen_height - self.bar_height)
    if min(battlefield_size) > 0:
      if self.battlefield_scaled is None or self.battlefield_scaled.get_size() != battlefield_size:
        self.battlefield_scaled = pygame.transform.scale(self.battlefield, battlefield_size)
      self.screen.blit(self.battlefield_scaled, (0, 0))
    self.screen.blit(self.hq_image, self.hq_rect)
    self.draw_placement_highlights()

    self.place_units()
    self.draw_combat()

    # calls the functions
    self.draw_buttons()


  def draw_buttons(self):
    bar = pygame.Rect(0, max(0, self.screen_height - self.bar_height),
                      self.screen_width, self.bar_height)
    pygame.draw.rect(self.screen, ui.BG, bar)
    pygame.draw.line(self.screen, ui.ACCENT, bar.topleft, bar.topright, 2)
    ui.label(self.screen, "EINHEITEN  /  AUFSTELLUNG", (10, bar.top + 5), 11, ui.MUTED, True)
    mouse = pygame.mouse.get_pos()
    names = {"Soldier": "Infanterie", "Artillery": "Artillerie",
             "Sniper": "Scharfschütze", "Machine Gunner": "MG-Trupp", "Tank": "Panzer"}
    for label, rect in self.game_buttons.items():
      unit_class = self.unit_classes[label]
      affordable = self.coins >= unit_class.cost
      selected = unit_class is self.selected_unit
      fill = ui.PANEL_LIGHT if affordable and rect.collidepoint(mouse) else ui.PANEL
      ui.panel(self.screen, rect, fill, ui.ACCENT if selected else ui.BORDER, 7)
      if selected:
        pygame.draw.line(self.screen, ui.ACCENT, (rect.left+8, rect.top+2),
                         (rect.right-8, rect.top+2), 2)
      icon_size = min(38, max(0, rect.width // 4))
      text_left = rect.left + 8
      if icon_size >= 18:
        key = (unit_class, icon_size, affordable)
        if key not in self.card_icons:
          sprite = unit_class.frames["idle"][0]
          icon = pygame.transform.smoothscale(sprite, (icon_size, icon_size))
          if not affordable:
            icon.set_alpha(115)
          self.card_icons[key] = icon
        icon = self.card_icons[key]
        self.screen.blit(icon, icon.get_rect(midleft=(text_left, rect.centery)))
        text_left += icon_size + 5
      size = 14 if rect.width >= 145 else 11
      short = {"Soldier": "Inf.", "Artillery": "Art.", "Sniper": "Scharf.",
               "Machine Gunner": "MG", "Tank": "Pz."}
      name = names[label] if rect.width >= 145 else short[label]
      color = ui.TEXT if affordable else ui.MUTED
      ui.label(self.screen, name, (text_left, rect.centery-9), size, color, True, "midleft")
      price = f"{unit_class.cost} Münzen" if rect.width >= 110 else str(unit_class.cost)
      ui.label(self.screen, price, (text_left, rect.centery+10),
               max(10, size-2), ui.ACCENT if affordable else ui.MUTED, False, "midleft")

  def resize_buttons(self):
    self.screen_width, self.screen_height = self.screen.get_size()
    count = len(self.game_buttons)
    gap = 6 if self.screen_width >= 500 else 2
    card_width = max(1, min(200, (self.screen_width - gap * (count+1)) // count))
    total = card_width * count + gap * (count-1)
    left = max(0, (self.screen_width - total) // 2)
    for index, rect in enumerate(self.game_buttons.values()):
      rect.update(left + index * (card_width+gap), max(0, self.screen_height-71),
                  card_width, 62)

  # grid layout and unit placement
  def update_layout(self):
    self.resize_buttons()
    grid_height = max(0, self.screen_height - self.bar_height)
    self.slot_size = grid_height / self.grid_rows
    # KI-unterstützt: Reichweiten und Laufwege bleiben bei Fenstergrößenwechsel gleich.
    self.slot_width = self.screen_width / BATTLEFIELD_COLS
    self.grid_x = DEFENSE_GRID_LEFT * self.slot_width
    self.grid_y = 0
    hq_size = max(1, round(HQ_GRID_SIZE * min(self.slot_width, self.slot_size)))
    if self.hq_image.get_size() != (hq_size, hq_size):
      self.hq_image = pygame.transform.scale(self.hq_original, (hq_size, hq_size))
    self.hq_rect = self.hq_image.get_rect(center=self.grid_rect(*HQ_POSITION, 0).topleft)

  def grid_rect(self, col, row, size):
    left = round(self.grid_x + col * self.slot_width)
    top = round(self.grid_y + row * self.slot_size)
    right = round(self.grid_x + (col + size) * self.slot_width)
    bottom = round(self.grid_y + (row + size) * self.slot_size)
    return pygame.Rect(left, top, right - left, bottom - top)

  # KI-unterstützt: Das Aufstellungsraster deckt bis auf einen Rand das Schlachtfeld ab.
  def free_placement_cells(self, ignored_unit=None):
    free = {
      (col, row)
      for row in range(1, self.grid_rows - 1)
      for col in range(ceil(1 - DEFENSE_GRID_LEFT), floor(BATTLEFIELD_COLS - 1 - DEFENSE_GRID_LEFT))
    }
    hq_x, hq_y = HQ_POSITION
    half_size = HQ_GRID_SIZE / 2
    free.difference_update(
      (col, row)
      for col in range(floor(hq_x - half_size), ceil(hq_x + half_size))
      for row in range(floor(hq_y - half_size), ceil(hq_y + half_size))
    )
    # Aktuell besetzte Felder und die reservierten Ziele eigener Einheiten freilassen.
    for unit in (*self.units, *self.enemies):
      if unit is ignored_unit:
        continue
      for col, row in unit.footprint(unit.x, unit.y):
        free.difference_update(
          (x, y)
          for x in range(floor(col), ceil(col + 1))
          for y in range(floor(row), ceil(row + 1))
        )
    for unit in self.units:
      if unit is not ignored_unit:
        for destination in (unit.target, unit.patrol_center):
          if destination is not None:
            free.difference_update(unit.footprint(*destination))
    return free

  def valid_placements(self, unit_class):
    free = self.free_placement_cells()
    for col, row in free:
      if all(cell in free for cell in unit_class.footprint(col, row)):
        yield col, row

  def draw_placement_highlights(self):
    unit_class = type(self.unit_to_move) if self.unit_to_move else self.selected_unit
    if unit_class is None or self.slot_size <= 0 or self.hq_health == 0:
      return

    mouse_pos = pygame.mouse.get_pos()
    hovered_cell = None
    free = self.free_placement_cells()
    for col, row in free:
      cell = self.grid_rect(col, row, 1)
      pygame.draw.rect(self.screen, (95, 140, 113), cell, 1)
      if cell.collidepoint(mouse_pos) and all(
        tile in free for tile in unit_class.footprint(col, row)
      ):
        hovered_cell = (col, row)

    if self.aim_placement is not None:
      hovered_cell = self.aim_placement if all(
        tile in free for tile in unit_class.footprint(*self.aim_placement)
      ) else None

    if hovered_cell is not None:
      if self.selected_unit is not None:
        center = unit_class.center_at(*hovered_cell)
        heading = self.placement_heading(center, mouse_pos) if self.aim_placement is not None else 0.0
        if unit_class.target_zone_radius:
          if self.aim_placement is not None and mouse_pos[1] < self.screen_height - self.bar_height:
            self.draw_fire_coverage(unit_class, self.grid_position(mouse_pos), heading)
        else:
          self.draw_fire_coverage(unit_class, center, heading)
      for col, row in unit_class.footprint(*hovered_cell):
        pygame.draw.rect(self.screen, COLORS["GOLD"], self.grid_rect(col, row, 1), 3)

  def grid_position(self, position):
    return (
      (position[0] - self.grid_x) / self.slot_width,
      (position[1] - self.grid_y) / self.slot_size,
    )

  def placement_heading(self, center, position):
    col, row = self.grid_position(position)
    dx, dy = col - center[0], row - center[1]
    return atan2(dy, dx) if hypot(dx, dy) >= 0.1 else 0.0

  # KI-unterstützt: Kegelvorschau und Zielprüfung verwenden denselben Winkel und Radius.
  def draw_fire_coverage(self, unit_class, center, heading):
    radius = unit_class.target_zone_radius or unit_class.fire_range
    battlefield = pygame.Rect(0, 0, self.screen_width, self.screen_height - self.bar_height)
    previous_clip = self.screen.get_clip()
    self.screen.set_clip(previous_clip.clip(battlefield))
    color = (237, 177, 82)
    if unit_class.fire_half_angle:
      points = [self.grid_rect(*center, 0).topleft]
      half_angle = unit_class.fire_half_angle
      for step in range(25):
        angle = heading - half_angle + 2 * half_angle * step / 24
        point = (center[0] + radius * cos(angle), center[1] + radius * sin(angle))
        points.append(self.grid_rect(*point, 0).topleft)
      pygame.draw.lines(self.screen, color, True, points, 2)
    else:
      bounds = self.grid_rect(center[0] - radius, center[1] - radius, 2 * radius)
      pygame.draw.ellipse(self.screen, color, bounds, 2)
    self.screen.set_clip(previous_clip)

  def handle_event(self, event):
    if self.hq_health == 0:
      if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
        self.reset_battle()
      return

    if ((event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE)
        or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3)):
      self.selected_unit = None
      self.aim_placement = None
      self.unit_to_move = None
      return

    if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
      return

    self.update_layout()
    for label, rect in self.game_buttons.items():
      if rect.collidepoint(event.pos):
        self.unit_to_move = None
        self.aim_placement = None
        unit_class = self.unit_classes[label]
        self.selected_unit = unit_class if self.coins >= unit_class.cost else None
        if self.selected_unit is not None:
          self.sfx.play("select")
        return

    if self.slot_size <= 0:
      return

    # KI-unterstützt: Eine eigene mobile Einheit anklicken und kostenlos neu positionieren.
    if self.selected_unit is None:
      for unit in reversed(self.units):
        if any(self.grid_rect(col, row, 1).collidepoint(event.pos)
               for col, row in unit.footprint(unit.x, unit.y)):
          self.unit_to_move = unit if unit.can_redeploy else None
          return
      if self.unit_to_move is not None:
        for col, row in self.valid_placements(type(self.unit_to_move)):
          if self.grid_rect(col, row, 1).collidepoint(event.pos):
            self.unit_to_move.set_patrol((col, row))
            self.unit_to_move = None
            return
      return

    unit_class = self.selected_unit
    if self.coins < unit_class.cost:
      return

    if self.aim_placement is not None:
      if event.pos[1] >= self.screen_height - self.bar_height:
        return
      location = self.aim_placement
      self.aim_placement = None
      if location in self.valid_placements(unit_class):
        heading = self.placement_heading(unit_class.center_at(*location), event.pos)
        zone = self.grid_position(event.pos) if unit_class.target_zone_radius else None
        self.deploy_unit(unit_class, location, heading, zone)
      return

    for col, row in self.valid_placements(unit_class):
      if self.grid_rect(col, row, 1).collidepoint(event.pos):
        if unit_class.fire_half_angle or unit_class.target_zone_radius:
          self.aim_placement = (col, row)
        else:
          self.deploy_unit(unit_class, (col, row))
        return

  def deploy_unit(self, unit_class, location, heading=0.0, target_zone=None):
    if unit_class.starts_at_hq:
      spawn_x, hq_row = HQ_POSITION
      width = max(x for x, _ in unit_class.footprint(0, 0)) + 1
      unit = unit_class(spawn_x - width / 2, hq_row + 2.75)
    else:
      unit = unit_class(*location)
      unit.facing_left = cos(heading) < 0
    unit.fire_heading = heading
    unit.target_zone = target_zone
    if unit.can_redeploy:
      unit.set_patrol(location)
    else:
      unit.target = location
    # KI-unterstützt: Münzen erst nach der gültigen Platzierung und Ausrichtung abbuchen.
    self.coins -= unit_class.cost
    self.units.append(unit)
    self.selected_unit = None
    self.sfx.play("deploy")

  # draw and update units in grid coordinates
  def place_units(self):
    for unit in (*self.units, *self.enemies):
      unit.draw(self.screen, self.grid_rect, self.attack_effects)
    if self.unit_to_move is not None:
      for col, row in self.unit_to_move.footprint(self.unit_to_move.x, self.unit_to_move.y):
        pygame.draw.rect(self.screen, COLORS["GOLD"], self.grid_rect(col, row, 1), 2)

  # KI-unterstützt: Geschosse, Wellenstand und HQ-Lebenspunkte anzeigen.
  def draw_combat(self):
    for projectile in self.projectiles:
      center = self.grid_rect(*projectile.position, 0).topleft
      if projectile.source.blast_radius:
        pygame.draw.circle(self.screen, COLORS["GOLD"], center, max(2, round(self.slot_size / 7)))
      else:
        radius = max(2, round(self.slot_size / 11))
        pygame.draw.circle(self.screen, (44, 37, 32), center, radius + 1)
        pygame.draw.circle(self.screen, (184, 155, 106), center, radius)

    for position, radius, remaining in self.explosions:
      frame_index = int((1 - remaining / EXPLOSION_TIME) * len(self.explosion_frames))
      frame = self.explosion_frames[min(frame_index, len(self.explosion_frames) - 1)]
      width = max(1, round(2 * radius * self.slot_width))
      height = max(1, round(2 * radius * self.slot_size))
      image = pygame.transform.scale(frame, (width, height))
      center = self.grid_rect(*position, 0).topleft
      self.screen.blit(image, image.get_rect(center=center))

    self.draw_hud()

  def draw_hud(self):
    width = self.screen_width
    if width < 100:
      return
    margin = 10
    hud = pygame.Rect(margin, margin, min(width - 2*margin, 510), 57)
    ui.panel(self.screen, hud, ui.BG, ui.BORDER)
    segment = hud.width // 3
    for i in (1, 2):
      x = hud.left + i * segment
      pygame.draw.line(self.screen, ui.BORDER, (x, hud.top+8), (x, hud.bottom-8))
    for i, (caption, value, color) in enumerate((
        ("HQ", f"{self.hq_health}/{HQ_MAX_HEALTH}", ui.DANGER if self.hq_health < HQ_MAX_HEALTH * .3 else ui.CYAN),
        ("MÜNZEN", str(self.coins), ui.ACCENT),
        ("WELLE", str(self.wave), ui.TEXT))):
      x = hud.left + i * segment + 8
      ui.label(self.screen, caption, (x, hud.top+5), 11, ui.MUTED, True)
      ui.label(self.screen, value, (x, hud.top+19), 18, color, True)
    if segment >= 45:
      bar = pygame.Rect(hud.left+8, hud.bottom-8, segment-16, 3)
      pygame.draw.rect(self.screen, ui.BORDER, bar)
      bar.width = round(bar.width * self.hq_health / HQ_MAX_HEALTH)
      pygame.draw.rect(self.screen, ui.CYAN, bar)
    if self.hq_health == 0:
      overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
      overlay.fill((8, 13, 20, 165))
      self.screen.blit(overlay, (0, 0))
      panel = pygame.Rect(0, 0, min(340, width-20), 94)
      panel.center = self.screen.get_rect().center
      ui.panel(self.screen, panel, ui.PANEL, ui.DANGER)
      ui.label(self.screen, "Hauptquartier zerstört", (panel.centerx, panel.top+28),
               20, ui.TEXT, True, "center")
      ui.label(self.screen, "R drücken zum Neustart", (panel.centerx, panel.top+65),
               14, ui.MUTED, False, "center")
      return
    if self.aim_placement is not None:
      message = "Zielbereich wählen" if self.selected_unit.target_zone_radius else "Ausrichtung bestätigen"
    elif self.selected_unit is not None:
      message = "Position wählen"
    elif self.unit_to_move is not None:
      message = "Neuen Wachpunkt wählen"
    elif self.wave_preparing:
      message = f"Nächste Welle in {max(0, self.spawn_timer):.0f} s"
    else:
      message = f"Gegner im Feld: {len(self.enemies) + self.enemies_to_spawn}"
    hint = ui.font(13, True).render(message, True, ui.TEXT)
    hint_rect = hint.get_rect(topleft=(margin+9, hud.bottom+10))
    if hint_rect.right + 8 <= width:
      ui.panel(self.screen, hint_rect.inflate(16, 8), ui.PANEL, ui.BORDER, 5)
      self.screen.blit(hint, hint_rect)

  def enemy_count_for_wave(self):
    if self.wave == 1:
      return 3

    baseline = min(self.wave + 2, 9)
    expected_strength = STARTING_COINS + 35 * min(self.wave - 1, 10)
    strength = sum(
      unit.cost * unit.health / unit.max_health
      for unit in self.units if unit.health > 0
    )
    adjustment = max(-2, min(3, int((strength - expected_strength) / 85)))
    hq_fraction = self.hq_health / HQ_MAX_HEALTH
    relief = int(hq_fraction < 0.70) + int(hq_fraction < 0.40)
    return max(2, min(12, baseline + adjustment - relief))

  # KI-unterstützt: Gegnerzahl beim Start der Welle festlegen, nach der Aufbaupause.
  def update_wave(self, dt):
    if not self.wave_preparing and self.enemies_to_spawn == 0:
      if not self.enemies:
        # KI-unterstützt: Abschlussprämie erleichtert Ersatzkäufe zwischen Wellen.
        self.coins += WAVE_CLEAR_REWARD
        self.wave += 1
        self.wave_preparing = True
        self.spawn_timer = WAVE_DELAY
      return

    self.spawn_timer -= dt
    if self.spawn_timer > 0:
      return

    if self.wave_preparing:
      self.enemies_to_spawn = self.enemy_count_for_wave()
      self.wave_preparing = False
      self.sfx.play("wave")

    profile_index = (self.wave + self.enemies_to_spawn - 2) % min(self.wave + 1, len(ENEMY_PROFILES))
    unit_class, health, speed, damage, fire_range, fire_interval = ENEMY_PROFILES[profile_index]
    spawn_col = BATTLEFIELD_COLS - DEFENSE_GRID_LEFT
    lane = (8, 12, 16)[self.enemies_to_spawn % 3]
    enemy = unit_class(spawn_col, lane)
    enemy.is_enemy = True
    enemy.facing_left = True
    enemy.heading = pi
    # KI-unterstützt: Ab Welle 4 steigen Lebenspunkte und Schaden schrittweise.
    difficulty = max(0, self.wave - 3)
    enemy.health = enemy.max_health = round(health * (1 + 0.17 * difficulty))
    enemy.speed = speed
    enemy.attack = round(damage * (1 + 0.12 * difficulty))
    enemy.fire_range = fire_range
    if enemy.fire_half_angle:
      enemy.fire_half_angle = pi / 8
    enemy.fire_interval = fire_interval
    self.enemies.append(enemy)
    self.enemies_to_spawn -= 1
    self.spawn_timer = max(1.15, SPAWN_INTERVAL - 0.10 * difficulty)

  @staticmethod
  def find_target(unit, opponents):
    # KI-unterstützt: Artillerie sucht Ziele im gewählten Kartenbereich, nicht um ihren Standort.
    if unit.target_zone_radius and unit.target_zone is None:
      return None
    x, y = unit.target_zone if unit.target_zone is not None else unit.center()
    closest = None
    limit = unit.target_zone_radius or unit.fire_range
    for opponent in opponents:
      if opponent.health > 0:
        target_x, target_y = opponent.center()
        distance = hypot(target_x - x, target_y - y)
        if distance <= limit and unit.in_fire_arc(target_x - x, target_y - y):
          closest, limit = opponent, distance
    return closest

  # KI-unterstützt: Normale Treffer wirken sofort, Explosivgeschosse erst beim Einschlag.
  def fire(self, unit, position, target=None):
    if not unit.start_attack():
      return
    self.sfx.play("attack")
    origin = unit.center()
    unit.facing_left = position[0] < origin[0]
    unit.aim_direction = (position[0] - origin[0], position[1] - origin[1])
    if not unit.blast_radius:
      self.apply_damage(target, unit.attack)
      target = None
    self.projectiles.append(Projectile(unit, target, pygame.Vector2(origin), pygame.Vector2(position)))

  def apply_damage(self, target, amount):
    if target is None:
      previous_health = self.hq_health
      self.hq_health = max(0, self.hq_health - amount)
      if previous_health > 0 and self.hq_health == 0:
        self.sfx.play("defeat")
      return

    # KI-unterstützt: Jeder ausgeschaltete Gegner zahlt seine Prämie genau einmal.
    if target.health > 0:
      target.health = max(0, target.health - amount)
      if target.health == 0 and target is self.unit_to_move:
        self.unit_to_move = None
      if target.health == 0 and target.is_enemy:
        self.coins += KILL_REWARDS[type(target)]

  def update_projectiles(self, dt):
    travelling = []
    for projectile in self.projectiles:
      target = projectile.target
      zone = projectile.source.target_zone
      direct_hit = True
      if target is not None and target.health > 0:
        target_position = target.center()
        if zone is not None:
          distance_to_zone = hypot(target_position[0] - zone[0], target_position[1] - zone[1])
          direct_hit = distance_to_zone <= projectile.source.target_zone_radius
        if direct_hit:
          projectile.destination.update(target_position)

      distance = projectile.position.distance_to(projectile.destination)
      radius = projectile.source.blast_radius
      step = (SHELL_SPEED if radius else BULLET_SPEED) * dt
      if distance > step:
        projectile.position = projectile.position.lerp(projectile.destination, step / distance)
        travelling.append(projectile)
        continue

      if not radius:
        continue
      self.explosions.append((projectile.destination, radius, EXPLOSION_TIME))
      self.sfx.play("impact")
      if direct_hit:
        self.apply_damage(target, projectile.source.attack)
      opponents = self.units if projectile.source.is_enemy else self.enemies
      splash_damage = max(1, projectile.source.attack // 2)
      for opponent in opponents:
        if (opponent is not target or not direct_hit) and projectile.destination.distance_to(opponent.center()) <= radius:
          self.apply_damage(opponent, splash_damage)
    self.projectiles = travelling

  # KI-unterstützt: Zufällige Ziele im Wachbereich erlauben auch schräge Etappen.
  def update_patrol(self, unit, dt):
    if unit.patrol_center is None or unit.moving:
      return
    unit.patrol_wait = max(0.0, unit.patrol_wait - dt)
    if unit.patrol_wait > 0:
      return

    center_col, center_row = unit.patrol_center
    radius = unit.patrol_radius
    destinations = [
      (center_col + dx, center_row + dy)
      for dx in range(-radius, radius + 1)
      for dy in range(-radius, radius + 1)
      if dx * dx + dy * dy <= radius * radius
      and (center_col + dx, center_row + dy) != unit.target
    ]
    shuffle(destinations)
    if unit.previous_patrol_waypoint in destinations:
      destinations.remove(unit.previous_patrol_waypoint)
      destinations.append(unit.previous_patrol_waypoint)

    free = self.free_placement_cells(ignored_unit=unit)
    for destination in destinations:
      if self.patrol_path_is_free(unit, destination, free):
        unit.previous_patrol_waypoint = unit.target
        unit.target = destination
        return
    unit.patrol_wait = 0.5

  @staticmethod
  def patrol_path_is_free(unit, destination, free):
    start_col, start_row = unit.target
    dx, dy = destination[0] - start_col, destination[1] - start_row
    # Prüft jede Rasterquerung und jeweils auch den Abschnitt dazwischen.
    steps = 2 * lcm(abs(dx) or 1, abs(dy) or 1)
    for step in range(steps + 1):
      path_col = start_col + dx * step / steps
      path_row = start_row + dy * step / steps
      for col, row in unit.footprint(path_col, path_row):
        for x in range(floor(col), ceil(col + 1)):
          for y in range(floor(row), ceil(row + 1)):
            if (x, y) not in free:
              return False
    return True

  def update(self, dt):
    self.update_layout()
    if self.hq_health == 0 or self.slot_size <= 0:
      return

    self.explosions = [
      (position, radius, remaining - dt)
      for position, radius, remaining in self.explosions if remaining > dt
    ]
    self.update_projectiles(dt)
    self.units = [unit for unit in self.units if unit.health > 0]
    self.enemies = [enemy for enemy in self.enemies if enemy.health > 0]
    if self.hq_health == 0:
      return

    self.update_wave(dt)
    for unit in self.units:
      self.update_patrol(unit, dt)
      target = self.find_target(unit, self.enemies)
      if unit.moving and unit.stops_for_burst and target is not None:
        self.fire(unit, target.center(), target)
      firing_on_move = unit.moving and unit.can_fire_while_moving and target is not None
      unit.update(dt, firing_on_move)
      if not unit.moving or unit.can_fire_while_moving:
        target = self.find_target(unit, self.enemies)
        if target is not None:
          self.fire(unit, target.center(), target)

    # KI-unterstützt: Gegner rücken zum HQ vor und geben dem HQ stets Zielvorrang.
    hq = HQ_POSITION
    self.enemies = [enemy for enemy in self.enemies if enemy.health > 0]
    for enemy in self.enemies:
      center_x, center_y = enemy.center()
      if enemy.fire_half_angle:
        enemy.fire_heading = atan2(hq[1] - center_y, hq[0] - center_x)
      hq_in_range = hypot(hq[0] - center_x, hq[1] - center_y) <= enemy.fire_range
      if hq_in_range:
        enemy.target = None
        if enemy.animation == "move":
          enemy.set_animation("idle")
        enemy.update(dt)
        self.fire(enemy, hq)
        if self.hq_health == 0:
          break
        continue

      target = self.find_target(enemy, self.units)
      if not enemy.can_fire_while_moving and not enemy.stops_for_burst and (
        enemy.animation == "attack" or (target is not None and enemy.shot_timer <= dt)
      ):
        enemy.target = None
        enemy.update(dt)
        if target is not None:
          self.fire(enemy, target.center(), target)
        continue
      enemy.target = (hq[0] - (center_x - enemy.x), hq[1] - (center_y - enemy.y))
      if enemy.stops_for_burst and target is not None:
        self.fire(enemy, target.center(), target)
      enemy.update(dt, enemy.can_fire_while_moving and target is not None)
      if enemy.can_fire_while_moving:
        target = self.find_target(enemy, self.units)
        if target is not None:
          self.fire(enemy, target.center(), target)
    self.units = [unit for unit in self.units if unit.health > 0]
