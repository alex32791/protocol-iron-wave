
# a python file for all constants

from pathlib import Path

# define colors
COLORS = {
  "WHITE": (255, 255, 255),
  "CYAN": (0, 220, 255),
  "DARK_BLUE": (10, 25, 45),
  "RED": (255,40,40),
  "GOLD": (255, 215, 0),
  "STEEL_WHITE": (232, 237, 242),
  "STEEL_GREY": (170, 184, 200),
  "GREEN": (0, 100, 0)
}

# paths to all images for the game
TITLE_BACKGROUND = Path(__file__).parent / "images" / "robot-wave-title.png"
BATTLEFIELD_COLS = 48
BATTLEFIELD_ROWS = 24
HQ_IMAGE = Path(__file__).parent / "images" / "headquarters.png"

# define units name
SOLDIER = "Soldier" #0
ARTILLERY = "Artillery" #1
SNIPER = "Sniper" #2
MACHINE_GUNNER = "Machine Gunner" #3
TANK = "Tank" #4 

# Tuple
UNITY_TYPES = (SOLDIER, ARTILLERY, SNIPER, MACHINE_GUNNER, TANK )
