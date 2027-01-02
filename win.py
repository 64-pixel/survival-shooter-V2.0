from settings import *


class Win_menu:
    def __init__(self, display_surface, elapsed_time, best_time, level, audio):
        self.display_surface = display_surface
        self.elapsed_time = elapsed_time
        self.best_time = best_time
        self.level = level
        self.audio = audio
        self.font = pygame.font.Font(None, 80)
        self.button_font = pygame.font.Font(None, 45)
        self.small_font = pygame.font.Font(None, 30)
        self.clock = pygame.time.Clock()
        self.buttons = {
                    'menu': pygame.Rect(490, 520, 300, 55),
                    'quit': pygame.Rect(490, 600, 300, 65)
                }

        self.state = 'win'

        self.hover_sound = pygame.mixer.Sound(join('audio', 'hover.ogg'))
        self.music = pygame.mixer.Sound(join('audio', 'main_menu (3).wav'))

    def draw_button(self, text, rect):
        mouse_pos = pygame.mouse.get_pos()
        color = '#454545' if rect.collidepoint(mouse_pos) else '#292929'
        pygame.draw.rect(self.display_surface, color, rect, border_radius=8)

        text_surf = self.button_font.render(text, True, 'white')
        text_rect = text_surf.get_rect(center=rect.center)
        self.display_surface.blit(text_surf, text_rect)

    def draw_win(self):
        title = self.font.render('You WIN', True, 'red')
        title_rect = title.get_rect(center=(WINDOW_WIDTH //2, 180))

        self.display_surface.blit(title, title_rect)

        time_surf = self.font.render(f"Completion time: {self.elapsed_time}", True, 'white')
        self.display_surface.blit(time_surf, (WINDOW_WIDTH // 2 - 260, 220))

        minutes = self.best_time // 60
        seconds = self.best_time % 60

        best_text = self.font.render(f"Best time: {minutes:02}:{seconds:02}", True, 'gold')
        self.display_surface.blit(best_text, (WINDOW_WIDTH // 2 - 220, 290))

        if self.level < 5:
            unlock_text = self.small_font.render(f"LEVEL {self.level + 1} UNLOCKED", True, 'lightgreen')

        else:
            unlock_text = self.small_font.render("ALL LEVELS COMPLETED", True, 'lightgreen')

        unlock_rect = unlock_text.get_rect(center=(WINDOW_WIDTH // 2, 390))

        self.display_surface.blit(unlock_text, unlock_rect)

        self.draw_button('MENU', self.buttons['menu'])
        self.draw_button('QUIT', self.buttons['quit'])

    def run(self):
        running = True
        pygame.mixer.stop()
        self.audio.play()
        self.music.play(-1)

        while running:
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.hover_sound.play()
                    mouse_pos = event.pos

                    if self.state == 'win':

                        if self.buttons['menu'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            return 'menu'
                        
                        elif self.buttons['quit'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            return 'quit'
                        
            self.display_surface.fill('#151515')
            self.draw_win()
                        
            
            pygame.display.flip()