from settings import *


class End_level:
    def __init__(self, display_surface, elapsed_time, save_data, level):
        self.display_surface = display_surface
        self.elapsed_time = elapsed_time
        self.save_data = save_data
        self.level = level

        self.font = pygame.font.Font(None, 80)
        self.button_font = pygame.font.Font(None, 45)
        self.small_font = pygame.font.Font(None, 30)
        
        self.clock = pygame.time.Clock()
        self.buttons = {
                    'menu': pygame.Rect(490, 520, 300, 55),
                    'quit': pygame.Rect(490, 600, 300, 65)  
                }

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
        title = self.font.render('You died', True, 'red')
        title_rect = title.get_rect(center=(WINDOW_WIDTH //2, 180))

        self.display_surface.blit(title,title_rect)

        self.draw_button('MENU', self.buttons['menu'])
        self.draw_button('QUIT', self.buttons['quit'])

    def run(self):
        running = True
        pygame.mixer.stop()
        self.music.play(-1)

        while running:
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = event.pos

                    if self.buttons['menu'].collidepoint(mouse_pos):
                        self.hover_sound.play()
                        return 'menu'
                    
                    elif self.buttons['quit'].collidepoint(mouse_pos):
                        self.hover_sound.play()
                        return 'quit'
                        
            self.display_surface.fill('#151515')
            self.draw_win()
                        
            
            pygame.display.flip()