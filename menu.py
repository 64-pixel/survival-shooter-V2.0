from settings import * 

class Menu:
    def __init__(self, display_surface, save_data):
        self.display_surface = display_surface
        self.dragging = False
        self.save_data = save_data
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(None, 80)
        self.button_font = pygame.font.Font(None, 45)
        self.small_font = pygame.font.Font(None, 30)

        self.state = 'main'

        self.music_vol = self.save_data['music_volume']
        self.sound_vol = self.save_data['sound_volume']

        self.characters = [
            ('GREEN', 'player'),
            ('PURPLE', 'player2'),
            ('RED', 'player3')
        ]

        self.character_index = 0
        self.selected_character = self.characters[self.character_index][1]

        self.guns = [
            ('GUN1', 'gun.png'),
            ('GUN2', 'gun2.png')
        ]

        self.mode = False

        self.collisions = False

        self.gun_index = 0
        self.selected_gun = self.guns[self.gun_index][1]

        self.left_arrow_rect = pygame.Rect(WINDOW_WIDTH //2 - 170, 520, 50, 50)
        self.right_arrow_rect = pygame.Rect(WINDOW_WIDTH //2 + 120, 520, 50, 50)

        self.left_gun_arrow_rect = pygame.Rect(WINDOW_WIDTH // 2 - 170, 565, 50,50)
        self.right_gun_arrow_rect = pygame.Rect(WINDOW_WIDTH // 2 + 120, 565, 50,50)

        self.music = pygame.mixer.Sound(join('audio', 'main_menu (3).wav'))
        self.music.set_volume(self.music_vol)
        self.hover_sound = pygame.mixer.Sound(join('audio', 'hover.ogg'))
        self.hover_sound.set_volume(self.sound_vol)
        self.christmas_music = pygame.mixer.Sound(join('audio', 'christmas_music.ogg'))
        self.christmas_music.set_volume(self.music_vol)

        self.buttons = {
            'play': pygame.Rect(490, 250, 300, 65),
            'levels': pygame.Rect(490, 330, 300,65),
            'options': pygame.Rect(490, 410, 300, 65),
            'stats': pygame.Rect(490,490, 300, 65),
            'quit': pygame.Rect(490, 570, 300, 65),
            'christmas': pygame.Rect(WINDOW_WIDTH - 400, WINDOW_HEIGHT - 50, 300, 55),
            'back': pygame.Rect(540, 650, 200, 55),
            'collisions': pygame.Rect(290, 650, 200, 55)
        }

        center_x = WINDOW_WIDTH // 2

        self.level1_button = pygame.Rect(center_x - 310, 250,280,80)
        self.level2_button = pygame.Rect(center_x + 30, 250,280,80)
        self.level3_button = pygame.Rect(center_x - 310, 350,280,80)
        self.level4_button = pygame.Rect(center_x + 30, 350,280,80)
        self.level5_button = pygame.Rect(center_x - 140, 450,280,80)


        self.music_slider = pygame.Rect(490, 330, 300, 10)
        self.sound_slider = pygame.Rect(490, 460, 300, 10)

    def change_character(self, direction):
        self.character_index += direction

        if self.character_index >= len(self.characters):
            self.character_index = 0
        elif self.character_index < 0:
            self.character_index = len(self.characters) - 1

        self.selected_character = self.characters[self.character_index][1]

    def change_gun(self, direction):
        self.gun_index += direction

        if self.gun_index >= len(self.guns):
            self.gun_index = 0
        elif self.gun_index < 0:
            self.gun_index = len(self.guns) - 1

        self.selected_gun = self.guns[self.gun_index][1]

    def draw_button(self,text, rect):
        mouse_pos = pygame.mouse.get_pos()

        if self.mode == True:
            color="#A53131" if rect.collidepoint(mouse_pos) else "#FF0000"
        else:
            color='#454554' if rect.collidepoint(mouse_pos) else '#292929'

        pygame.draw.rect(self.display_surface, color, rect, border_radius=8)

        text_surf = self.button_font.render(text, True, 'white')
        text_rect = text_surf.get_rect(center=rect.center)

        self.display_surface.blit(text_surf, text_rect)

    def draw_slider(self,name, slider, volume):
        text = self.button_font.render(name, True, 'white')
        self.display_surface.blit(text, (slider.x, slider.y - 65))

        pygame.draw.rect(self.display_surface, '#555555', slider, border_radius=5)

        fill_width = int(slider.width * volume)

        fill_rect = pygame.Rect(
            slider.x, 
            slider.y,
            fill_width,
            slider.height
        )

        pygame.draw.rect(
            self.display_surface,
            '#3498db',
            fill_rect,
            border_radius=5
        )

        knob_x = slider.x + fill_width

        pygame.draw.circle(
            self.display_surface,
            'white',
            (knob_x, slider.centery),
            12
        )

        volume_text = self.small_font.render(
            f'{int(volume * 100)}%',
            True,
            'white'
        )
        self.display_surface.blit(
            volume_text,
            (slider.right + 30, slider.y - 10)
        )

    def update_slider(self, slider, mouse_x):
        volume = (mouse_x - slider.x) / slider.width
        self.hover_sound.set_volume(volume)
        self.music.set_volume(volume)
        return max(0, min(1, volume))

    def format_time(self, total_seconds):
        minutes = total_seconds // 60
        seconds = total_seconds % 60

        return f"{minutes:02}:{seconds:02}"

    def draw_main_menu(self):
        if self.mode == True:
            title = self.font.render('Survival Shooter', True, 'green')
        else:
            title = self.font.render('Survival Shooter', True, 'white')

        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 180))

        self.display_surface.blit(title, title_rect)

        self.draw_button('PLAY', self.buttons['play'])
        self.draw_button('LEVELS', self.buttons['levels'])
        self.draw_button('OPTIONS', self.buttons['options'])
        self.draw_button('STATS', self.buttons['stats'])
        self.draw_button('CHRISTMAS', self.buttons['christmas'])
        self.draw_button('QUIT', self.buttons['quit'])

    def draw_background(self):
        self.display_surface.fill((15,35,45))

        for x,y in [
            (100,100),(250,200),(400,80),
            (800,150),(1100,100),(1200,350),
            (180,550),(950,600),(600,650),
        ]:
            pygame.draw.circle(self.display_surface, (255,255,255), (x,y), 3)

    def draw_panel(self, rect):
        shadow_rect = rect.move(8,8)
        pygame.draw.rect(self.display_surface, (5,15,25), shadow_rect, border_radius=20)
        pygame.draw.rect(self.display_surface, (25,55,75), rect, border_radius=20)
        pygame.draw.rect(self.display_surface, (180,220,200), rect, width=4, border_radius=20)
        inner_rect = rect.inflate(-14,-14)
        pygame.draw.rect(self.display_surface, (80,125,150), inner_rect, width=2, border_radius=15)

    def draw_text(self, text, font, position):
        surface = font.render(text, True, (255,255,255))
        rect = surface.get_rect(center=position)

        self.display_surface.blit(surface, rect)

    def draw_stats(self):
        if self.mode:
            self.draw_background()
            title = self.font.render('STATS', True, 'red')
        else:
            self.display_surface.fill('#151515')
            title = self.font.render('STATS', True, 'gray')

        panel = pygame.Rect(WINDOW_WIDTH // 2 - 350, 110, 700, 550)
        self.draw_panel(panel)

        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 180))

        self.display_surface.blit(title, title_rect)

        pygame.draw.line(self.display_surface, (180,220,235), (WINDOW_WIDTH // 2 - 220, 230), (WINDOW_WIDTH // 2 + 220, 230), 2)

        self.draw_text(f"RECENT TIME ON LEVEL 1: {self.format_time(self.save_data['level1_last_time'])}", self.small_font, (WINDOW_WIDTH // 2, 250))
        self.draw_text(f"RECENT TIME ON LEVEL 2: {self.format_time(self.save_data['level2_last_time'])}", self.small_font, (WINDOW_WIDTH // 2, 280))
        self.draw_text(f"RECENT TIME ON LEVEL 3: {self.format_time(self.save_data['level3_last_time'])}", self.small_font, (WINDOW_WIDTH // 2, 310))
        self.draw_text(f"RECENT TIME ON LEVEL 4: {self.format_time(self.save_data['level4_last_time'])}", self.small_font, (WINDOW_WIDTH // 2, 340))
        self.draw_text(f"RECENT TIME ON LEVEL 5: {self.format_time(self.save_data['level5_last_time'])}", self.small_font, (WINDOW_WIDTH // 2, 370))

        pygame.draw.line(self.display_surface, (180,220,235), (WINDOW_WIDTH // 2 - 220, 390), (WINDOW_WIDTH // 2 + 220, 390), 2)

        self.draw_text(f"BEST TIME ON LEVEL 1: {self.format_time(self.save_data['level1_best_time'])}", self.small_font, (WINDOW_WIDTH // 2, 410))
        self.draw_text(f"BEST TIME ON LEVEL 2: {self.format_time(self.save_data['level2_best_time'])}", self.small_font, (WINDOW_WIDTH // 2, 440))
        self.draw_text(f"BEST TIME ON LEVEL 3: {self.format_time(self.save_data['level3_best_time'])}", self.small_font, (WINDOW_WIDTH // 2, 470))
        self.draw_text(f"BEST TIME ON LEVEL 4: {self.format_time(self.save_data['level4_best_time'])}", self.small_font, (WINDOW_WIDTH // 2, 500))
        self.draw_text(f"BEST TIME ON LEVEL 5: {self.format_time(self.save_data['level5_best_time'])}", self.small_font, (WINDOW_WIDTH // 2, 530))

        pygame.draw.line(self.display_surface, (180,220,235), (WINDOW_WIDTH // 2 - 220, 550), (WINDOW_WIDTH // 2 + 220, 550), 2)

        self.draw_text(f"RECENT ENDLESS TIME: {self.format_time(self.save_data['endless_time'])}", self.small_font,(WINDOW_WIDTH // 2,570))
        self.draw_text(f"BEST ENDLESS TIME: {self.format_time(self.save_data['endless_best_time'])}", self.small_font,(WINDOW_WIDTH // 2,600))
        self.draw_text(f"ENDLESS KILLS: {self.save_data['endless_kills']}", self.small_font,(WINDOW_WIDTH // 2,630))

        self.draw_button('BACK', self.buttons['back'])


    def draw_levels(self):
        if self.mode:
            self.draw_background()
            title = self.font.render('LEVELS', True, 'red')
        else:
            self.display_surface.fill('#151515')
            title = self.font.render('LEVELS', True, 'gray')

        panel = pygame.Rect(WINDOW_WIDTH // 2 - 350, 110,700,520)
        self.draw_panel(panel)
        
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 180))

        self.display_surface.blit(title, title_rect)

        pygame.draw.line(self.display_surface, (180,220,235), (WINDOW_WIDTH // 2 - 220, 230), (WINDOW_WIDTH // 2 + 220, 230), 2)

        if 1 in self.save_data['completed_levels']:
            self.draw_button('COMPLETED', self.level1_button, )
        else:
            self.draw_button('LEVEL1', self.level1_button)

        if 2 in self.save_data['unlocked_levels']:
            if 2 in self.save_data['completed_levels']:
                self.draw_button('COMPLETED',self.level2_button )
            else:
                self.draw_button('LEVEL 2', self.level2_button)
        else:
            self.draw_button('LOCKED', self.level2_button)

        if 3 in self.save_data['unlocked_levels']:
            if 3 in self.save_data['completed_levels']:
                self.draw_button('COMPLETED', self.level3_button, )
            else:
                self.draw_button('LEVEL 3', self.level3_button, )
        else:
            self.draw_button('LOCKED', self.level3_button, )

        if 4 in self.save_data['unlocked_levels']:
            if 4 in self.save_data['completed_levels']:
                self.draw_button('COMPLETED', self.level4_button, )
            else:
                self.draw_button('LEVEL 4', self.level4_button)
        else:
            self.draw_button('LOCKED', self.level4_button)

        if 5 in self.save_data['unlocked_levels']:
            if 5 in self.save_data['completed_levels']:
                self.draw_button('COMPLETED', self.level5_button)
            else:
                self.draw_button('LEVEL 5', self.level5_button, )
        else:
            self.draw_button('LOCKED', self.level5_button, )

        self.draw_button('BACK', self.buttons['back'])


    def draw_options(self):
        if self.mode == True:
            title = self.font.render('OPTIONS', True, 'red')
        else:
            title = self.font.render('OPTIONS', True, 'white')

        panel = pygame.Rect(WINDOW_WIDTH // 2 - 350, 110, 700, 550)
        self.draw_panel(panel)
        title_rect = title.get_rect(center=(WINDOW_WIDTH //2, 180))

        self.display_surface.blit(title, title_rect)

        self.draw_slider('MUSIC VOLUME',
                         self.music_slider,
                         self.music_vol)
        
        self.draw_slider('SOUND EFFECT',
                         self.sound_slider,
                         self.sound_vol)
        
        self.draw_button('BACK', self.buttons['back'])

        self.draw_button('COLLISIONS', self.buttons['collisions'])

        character_name = self.characters[self.character_index][0]

        character_font = pygame.font.Font(None, 45)

        collisions_font = pygame.font.Font(None, 45)
        if self.collisions:
            collisions_text = collisions_font.render("Collisions", True, 'green')
        else:
            collisions_text = collisions_font.render("Collisions", True, 'red')

        self.display_surface.blit(collisions_text, collisions_text.get_rect(center=(WINDOW_WIDTH // 2, 630)))

        if self.mode == True:
            character_text = character_font.render(
                            character_name, True, 'green'
                        )
        else:
            character_text = character_font.render(
                character_name, True, 'white'
            )

        self.display_surface.blit(
            character_text,
            character_text.get_rect(
                center=(WINDOW_WIDTH // 2, 545)
            )
        )

        if self.mode == True:
            pygame.draw.rect(
                self.display_surface,
                "#0084FF",
                self.left_arrow_rect,
                border_radius=8
            )

            pygame.draw.rect(
                self.display_surface,
                '#0084FF',
                self.right_arrow_rect,
                border_radius=8
            )

        else:
            pygame.draw.rect(
                self.display_surface,
                '#454554',
                self.left_arrow_rect,
                border_radius=8
            )

            pygame.draw.rect(
                self.display_surface,
                '#454554',
                self.right_arrow_rect,
                border_radius=8
            )

        left_arrow = character_font.render('<', True, 'white')
        right_arrow = character_font.render('>', True, 'white')

        self.display_surface.blit(
            left_arrow,
            left_arrow.get_rect(center=self.left_arrow_rect.center)
        )

        self.display_surface.blit(
            right_arrow,
            right_arrow.get_rect(center=self.right_arrow_rect.center)
        )

        gun_name = self.guns[self.gun_index][0]

        gun_font = pygame.font.Font(None, 45)
        gun_text = gun_font.render(gun_name, True, 'white')

        self.display_surface.blit(gun_text, gun_text.get_rect(center=(WINDOW_WIDTH // 2, 590)))

        if self.mode == True:
            pygame.draw.rect(self.display_surface, "#00FF2A", self.left_gun_arrow_rect, border_radius=8)
            pygame.draw.rect(self.display_surface, '#00FF2A', self.right_gun_arrow_rect, border_radius=8)

        else:
            pygame.draw.rect(self.display_surface, '#454545', self.left_gun_arrow_rect, border_radius=8)
            pygame.draw.rect(self.display_surface, '#454545', self.right_gun_arrow_rect, border_radius=8)

        left_arrow = gun_font.render('<', True, 'white')
        right_arrow = gun_font.render('>', True, 'white')

        self.display_surface.blit(left_arrow, left_arrow.get_rect(center=self.left_gun_arrow_rect.center))
        self.display_surface.blit(right_arrow, right_arrow.get_rect(center=self.right_gun_arrow_rect.center))

    def run(self):
        running = True
        pygame.mixer.stop()

        if self.mode:
            self.christmas_music.play(-1)
        else:
            self.music.play(-1)

        while running:
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = event.pos
                    self.hover_sound.play()

                    if self.state == 'main':
                        if self.buttons['play'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            pygame.mixer.stop()
                            return 'play'

                        elif self.buttons['levels'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'levels'

                        elif self.buttons['options'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'options'

                        elif self.buttons['stats'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'stats'

                        elif self.buttons['christmas'].collidepoint(mouse_pos):
                            self.mode = not self.mode
                            if self.mode == True:
                                self.draw_background()
                                self.music.stop()
                                self.christmas_music.play(-1)          
                            else:
                                self.christmas_music.stop()
                                self.music.play(-1)               

                        elif self.buttons['quit'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            return 'quit'

                    elif self.state == 'levels':
                        if self.buttons['back'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'main'

                        elif self.level1_button.collidepoint(mouse_pos):
                            return 1

                        elif self.level2_button.collidepoint(mouse_pos):
                            if 2 in self.save_data['unlocked_levels']:
                                return 2

                        elif self.level3_button.collidepoint(mouse_pos):
                            if 3 in self.save_data['unlocked_levels']:
                                return 3

                        elif self.level4_button.collidepoint(mouse_pos):
                            if 4 in self.save_data['unlocked_levels']:
                                return 4

                        elif self.level5_button.collidepoint(mouse_pos):
                            if 5 in self.save_data['unlocked_levels']:
                                return 5
                            
                    elif self.state == 'stats':
                        if self.buttons['back'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'main'

                    elif self.state == 'options':
                        if self.buttons['back'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'main'
                        elif self.buttons['collisions'].collidepoint(mouse_pos):
                            self.collisions = not self.collisions
                            self.hover_sound.play()
                        elif self.music_slider.inflate(0,25).collidepoint(mouse_pos):
                            self.dragging = 'music'
                            self.hover_sound.play()
                        elif self.sound_slider.inflate(0,25).collidepoint(mouse_pos):
                            self.dragging = 'sound'
                            self.hover_sound.play()
                        elif self.left_arrow_rect.collidepoint(mouse_pos):
                            self.change_character(-1)
                            self.hover_sound.play()
                        elif self.right_arrow_rect.collidepoint(mouse_pos):
                            self.change_character(1)
                            self.hover_sound.play()
                        elif self.left_gun_arrow_rect.collidepoint(mouse_pos):
                            self.change_gun(-1)
                            self.hover_sound.play()
                        elif self.right_gun_arrow_rect.collidepoint(mouse_pos):
                            self.change_gun(1)
                            self.hover_sound.play()


                if event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = None

                if event.type == pygame.MOUSEMOTION:
                    if self.dragging == 'music':
                        self.music_vol = self.update_slider(self.music_slider, event.pos[0])
                        self.hover_sound.play()

                    elif self.dragging == 'sound':
                        self.sound_vol = self.update_slider(self.sound_slider, event.pos[0])
                        self.hover_sound.play()


            if self.mode == True:
                self.draw_background()
            else:
                self.display_surface.fill('#151515')

            if self.state == 'main':
                self.draw_main_menu()
            elif self.state == 'levels':
                self.draw_levels()
            elif self.state == 'stats':
                self.draw_stats()
            elif self.state == 'options':
                self.draw_options()

            pygame.display.flip()
