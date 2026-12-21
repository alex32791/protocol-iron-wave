"""Shared colors and drawing helpers for the game interface."""

import pygame

BG = (13, 20, 29)
PANEL = (22, 32, 44)
PANEL_LIGHT = (31, 44, 58)
BORDER = (57, 75, 91)
TEXT = (235, 241, 245)
MUTED = (158, 177, 191)
ACCENT = (241, 180, 77)
CYAN = (90, 204, 211)
DANGER = (239, 106, 100)

_fonts = {}


def font(size, bold=False):
    key = (max(10, int(size)), bold)
    if key not in _fonts:
        _fonts[key] = pygame.font.SysFont("bahnschrift,arial", key[0], bold=bold)
    return _fonts[key]


def label(surface, text, position, size=16, color=TEXT, bold=False, anchor="topleft"):
    image = font(size, bold).render(text, True, color)
    surface.blit(image, image.get_rect(**{anchor: position}))


def panel(surface, rect, fill=PANEL, border=BORDER, radius=8):
    if rect.width <= 0 or rect.height <= 0:
        return
    pygame.draw.rect(surface, fill, rect, border_radius=radius)
    pygame.draw.rect(surface, border, rect, 1, border_radius=radius)


def cover(image, size):
    width, height = size
    scale = max(width / image.get_width(), height / image.get_height())
    scaled = pygame.transform.smoothscale(
        image, (max(width, round(image.get_width() * scale)),
                max(height, round(image.get_height() * scale)))
    )
    return scaled.subsurface(pygame.Rect(0, 0, width, height).move(
        (scaled.get_width() - width) // 2, (scaled.get_height() - height) // 2
    )).copy()
