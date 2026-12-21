from pathlib import Path

import pygame

from constants import TITLE_BACKGROUND
from game import Game


class TitleScreen:
    # KI-unterstützt: Neues Hauptmenü mit KI-Titelmotiv, Tastaturkürzeln und Größenanpassung.
    def __init__(self):
        self.background = pygame.image.load(TITLE_BACKGROUND).convert()
        self.surface = None
        self.buttons = {}

    def layout(self, size):
        if self.surface is not None and self.surface.get_size() == size:
            return

        width, height = size
        self.surface = pygame.Surface(size)
        self.surface.fill((15, 21, 28))
        margin = max(14, min(width, height) // 12)
        wide = width >= 820
        content_width = width // 2 - margin if wide else width - 2 * margin
        title_size = max(18, min(94, content_width // 5, height // 6))
        ui_size = max(12, min(21, height // 23))
        title_font = pygame.font.SysFont("bahnschrift,arial", title_size, bold=True)
        self.ui_font = pygame.font.SysFont("bahnschrift,arial", ui_size)
        self.button_font = pygame.font.SysFont("bahnschrift,arial", ui_size, bold=True)
        accent = (237, 177, 82)

        if height >= 240:
            frame = self.surface.get_rect()
            if wide:
                frame = pygame.Rect(width // 2 + 12, margin, width // 2 - margin - 12, height - 2 * margin)
            scale = max(frame.width / self.background.get_width(), frame.height / self.background.get_height())
            image_size = (
                max(frame.width, round(self.background.get_width() * scale)),
                max(frame.height, round(self.background.get_height() * scale)),
            )
            artwork = pygame.transform.smoothscale(self.background, image_size)
            crop = pygame.Rect(0, 0, *frame.size)
            crop.center = artwork.get_rect().center
            self.surface.blit(artwork, frame, crop)
            if wide:
                pygame.draw.rect(self.surface, (101, 114, 125), frame, 1)
            else:
                shade = pygame.Surface(size, pygame.SRCALPHA)
                shade.fill((9, 15, 23, 205))
                self.surface.blit(shade, (0, 0))

        y = max(8, (height - (2 * title_size + 5 * ui_size + 75)) // 2)
        for line, color in (("PROTOCOL", (237, 240, 240)), ("IRON WAVE", accent)):
            text = title_font.render(line, True, color)
            self.surface.blit(text, (margin, y))
            y += title_size

        y += 14
        if height >= 310:
            for line in ("Verteidige dein HQ gegen Roboterwellen.", "Setze Einheiten im Raster ein und rüste nach."):
                text = self.ui_font.render(line, True, (178, 191, 201))
                self.surface.blit(text, (margin, y))
                y += ui_size + 4
            y += 16

        button_height = ui_size + 19
        start = pygame.Rect(margin, y, min(content_width, 224), button_height)
        exit_button = pygame.Rect(start.left, start.bottom + 8, start.width, button_height)
        self.buttons = {"START": start, "EXIT": exit_button}

    def draw(self, screen):
        self.layout(screen.get_size())
        screen.blit(self.surface, (0, 0))
        mouse = pygame.mouse.get_pos()
        for action, rect in self.buttons.items():
            primary = action == "START"
            hovered = rect.collidepoint(mouse)
            if primary:
                fill = (255, 204, 117) if hovered else (237, 177, 82)
            else:
                fill = (52, 65, 77) if hovered else (29, 39, 49)
            pygame.draw.rect(screen, fill, rect, border_radius=4)
            label = "Spiel starten" if primary else "Beenden"
            color = (15, 21, 28) if primary else (237, 240, 240)
            text = self.button_font.render(label, True, color)
            screen.blit(text, text.get_rect(midleft=(rect.left + 12, rect.centery)))
            shortcut = self.ui_font.render("Enter" if primary else "Esc", True, color)
            screen.blit(shortcut, shortcut.get_rect(midright=(rect.right - 12, rect.centery)))

    def action(self, event, size):
        if event.type == pygame.KEYDOWN:
            return {pygame.K_RETURN: "START", pygame.K_ESCAPE: "EXIT"}.get(event.key)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.layout(size)
            for action, rect in self.buttons.items():
                if rect.collidepoint(event.pos):
                    return action
        return None


def main():
    pygame.init()
    display = pygame.display.Info()
    screen = pygame.display.set_mode(
        (max(1, int(display.current_w * 0.9)), max(1, int(display.current_h * 0.8))),
        pygame.RESIZABLE,
    )
    pygame.display.set_caption("Protocol: Iron Wave")
    title = TitleScreen()
    game = None
    clock = pygame.time.Clock()
    voice = None
    music_started = False
    sounds = Path(__file__).parent / "sounds"
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.load(sounds / "background_music.wav")
            pygame.mixer.music.set_volume(0.3)
        except (pygame.error, OSError):
            music_started = True
        try:
            voice = pygame.mixer.Sound(sounds / "voice.mp3")
            voice.set_volume(0.8)
            voice.play()
        except (pygame.error, OSError):
            voice = None
    else:
        music_started = True

    running = True
    try:
        while running:
            dt = min(clock.tick(60) / 1000, 0.1)
            if not music_started and pygame.mixer.get_init() and (voice is None or not pygame.mixer.get_busy()):
                try:
                    pygame.mixer.music.play(-1)
                except pygame.error:
                    pass
                music_started = True
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                if game is not None:
                    game.handle_event(event)
                    continue
                action = title.action(event, screen.get_size())
                if action == "EXIT":
                    running = False
                    break
                if action == "START":
                    game = Game(screen, *screen.get_size())
            if not running:
                break
            if game is None:
                title.draw(screen)
            else:
                game.update(dt)
                game.draw_game()
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
