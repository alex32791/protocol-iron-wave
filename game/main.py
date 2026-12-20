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
<<<<<<< HEAD

    # load voice
    ai_voice = pygame.mixer.Sound("sounds/voice.mp3")
    ai_voice.set_volume(0.8)

    # load background music
    pygame.mixer.music.load("sounds/background_music.wav")
    pygame.mixer.music.set_volume(0.3)

    # first state
    state = TITLE_STATE

    # delay voice and music by 1 seconds
    pygame.time.set_timer(pygame.USEREVENT, 500, loops=1)


    # get screen dimensions
    display_info = pygame.display.Info()
    screen_width = display_info.current_w
    screen_height = display_info.current_h

    # set window dimension with some space around it
    width = int(screen_width * 0.9)
    height = int(screen_height * 0.8)

    # create resizable game window
=======
    display = pygame.display.Info()
>>>>>>> f3988c4dbc40c5cc4baffbbb5e42876c166f5a11
    screen = pygame.display.set_mode(
        (int(display.current_w * 0.9), int(display.current_h * 0.8)),
        pygame.RESIZABLE,
    )
    pygame.display.set_caption("Protocol: Iron Wave")

<<<<<<< HEAD
    # load background image
    # used Path to load the image in all os
    image_path = TITLE_BACKGROUND
    background = pygame.image.load(
        image_path
    ).convert()

    # store button rectangles
    button_rects = {}

    # start main game loop
    running = True


    # clock for movement
=======
    title = TitleScreen()
    game = None
>>>>>>> f3988c4dbc40c5cc4baffbbb5e42876c166f5a11
    clock = pygame.time.Clock()
    running = True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():

            if event.type == pygame.USEREVENT:
                # play voice
                ai_voice.play()

                # Start music after voice has finished
                pygame.time.set_timer(
                    pygame.USEREVENT + 1,
                    int(ai_voice.get_length() * 1000),
                    loops=1
                )

            elif event.type == pygame.USEREVENT + 1:
                pygame.mixer.music.play(-1)

            elif event.type == pygame.QUIT:
                running = False
<<<<<<< HEAD

            elif state == TITLE_STATE:
                

                #check mouse clicks
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:

                        #check which button was clicked
                        for label, rect in button_rects.items():
                            if rect.collidepoint(event.pos):

                                if label == "EXIT":
                                    running = False

                                elif label == "START":
                                    # initialize game class
                                    game = Game(screen, screen_width, screen_height)
                                    state = GAME_STATE

        

            elif state == GAME_STATE:
                game.handle_event(event)

        # update and draw screen
        if state == TITLE_STATE:
            draw_title_screen(
                screen,
                background,
                button_rects,
                screen_width,
                screen_height
            )

        elif state == GAME_STATE:
=======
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
>>>>>>> f3988c4dbc40c5cc4baffbbb5e42876c166f5a11
            game.update(dt)
            game.draw_game()
        pygame.display.flip()
            

    pygame.quit()


if __name__ == "__main__":
    main()
