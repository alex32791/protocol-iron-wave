from pathlib import Path

import pygame

import ui

from constants import TITLE_BACKGROUND
from game import Game


class TitleScreen:
    """Responsive title screen with artwork and keyboard navigation."""

    def __init__(self):
        self.background = pygame.image.load(TITLE_BACKGROUND).convert()
        self.surface = None
        self.buttons = {}

    def layout(self, size):
        if self.surface is not None and self.surface.get_size() == size:
            return
        w, h = size
        self.surface = ui.cover(self.background, size)
        shade = pygame.Surface(size, pygame.SRCALPHA)
        edge = int(w * (0.72 if w >= 700 else 1.15))
        for x in range(w):
            alpha = round(245 * max(0, 1 - max(0, x - edge * 0.48) / (edge * 0.52)) ** 1.4)
            pygame.draw.line(shade, (*ui.BG, alpha), (x, 0), (x, h))
        self.surface.blit(shade, (0, 0))
        margin = max(12, min(w, h) // 15)
        scale = max(0.55, min(1.25, h / 650, w / 850))
        small = max(10, round(13 * scale))
        title_size = max(18, round(min(76 * scale, w / 7.5)))
        if h >= 250:
            ui.label(self.surface, "P / IW", (margin, margin), small, ui.ACCENT, True)
            ui.label(self.surface, "TACTICAL DEFENSE", (margin + round(58 * scale), margin), small, ui.MUTED, True)
            pygame.draw.line(self.surface, ui.BORDER, (margin, margin + 24), (min(w-margin, margin+round(260*scale)), margin+24))
        y = max(margin + 32, int(h * 0.25)) if h >= 250 else 5
        for line, color in (("PROTOCOL", ui.TEXT), ("IRON WAVE", ui.ACCENT)):
            ui.label(self.surface, line, (margin, y), title_size, color, True)
            y += int(title_size * 1.05)
        y += max(4, int(13 * scale))
        if h >= 320:
            ui.label(self.surface, "Verteidige dein Hauptquartier.", (margin, y), round(19*scale), ui.TEXT)
            y += int(25 * scale)
            ui.label(self.surface, "Platziere Einheiten und halte die Wellen auf.", (margin, y), round(16*scale), ui.MUTED)
            y += int(30 * scale)
        y += max(3, int(12 * scale))
        bh = max(23, int(43 * scale))
        bw = max(1, min(w - 2*margin, int(245 * scale)))
        self.buttons = {
            "START": pygame.Rect(margin, y, bw, bh),
            "EXIT": pygame.Rect(margin, y + bh + 6, bw, bh),
        }
        if h >= 420:
            ui.label(self.surface, "SYSTEM  /  BEREIT", (margin, h-margin), small, ui.MUTED, True, "bottomleft")
            pygame.draw.circle(self.surface, ui.CYAN, (w-margin-5, h-margin-5), 4)

    def draw(self, screen):
        self.layout(screen.get_size())
        screen.blit(self.surface, (0, 0))
        mouse = pygame.mouse.get_pos()
        for action, rect in self.buttons.items():
            primary = action == "START"
            hover = rect.collidepoint(mouse)
            fill = (255, 202, 105) if primary and hover else ui.ACCENT if primary else ui.PANEL_LIGHT if hover else ui.PANEL
            ui.panel(screen, rect, fill, ui.ACCENT if primary else ui.BORDER, 6)
            color = ui.BG if primary else ui.TEXT
            size = max(10, min(18, rect.height // 3))
            ui.label(screen, "Spiel starten" if primary else "Beenden", (rect.left+10, rect.centery), size, color, True, "midleft")
            ui.label(screen, "Enter" if primary else "Esc", (rect.right-10, rect.centery), max(10, size-2), color, False, "midright")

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
            
            voice = pygame.mixer.Sound(sounds / "voice.mp3")
            voice.set_volume(0.8)
            

            # delay voice and music by 1 seconds
            pygame.time.set_timer(pygame.USEREVENT, 500, loops=1) 


        except (pygame.error, OSError):
            voice = None
            music_started = True
    else:
        voice = None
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

                if event.type == pygame.USEREVENT:
                    if voice:
                        voice.play()

                elif event.type == pygame.QUIT:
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
