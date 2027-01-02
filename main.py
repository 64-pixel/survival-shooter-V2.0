from settings import *
from player import Player
from sprites import * 
from random import randint, choice
from pytmx.util_pygame import load_pygame
from groups import AllSprites
import os
from menu import *
from end import *
from save import *
from win import *
from end_level import *
from boss import *

os.chdir(os.path.dirname(os.path.abspath(__file__)))

class End_point(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5,-5)

        self.end_level = False

        self.player = player
        self.game = game

        self.font = pygame.font.Font(None, 40)
        text_surf = self.font.render('PRESS E', True, (0,0,0))
        self.text =  Sprite((0,0), text_surf, (groups))
        self.text.rect.midbottom = self.rect.midtop + pygame.Vector2(0,-30)
        self.text.image.set_alpha(0)

        self.image = surf.copy()

    def update(self, dt):
        near = self.player.rect.colliderect(self.rect)

        self.text.image.set_alpha(255 if near else 0)

        if near and pygame.key.get_just_pressed()[pygame.K_e]:
            self.end_level = True
            self.game.music.stop()
            self.game.running = False

class ShieldBoost(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5,-5)

        self.player = player
        self.game = game

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            self.game.start_shield()
            self.game.pickup_sound.play()
            self.kill()

class SpeedBoost(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5,-5)

        self.player = player
        self.game = game

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            self.game.start_speed_boost()
            self.game.pickup_sound.play()
            self.kill()

class Ammo(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-10,-10)

        self.player = player
        self.game = game
        

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            if self.game.current_ammo != self.game.max_ammo:
                self.game.current_ammo = min(self.game.current_ammo + 5, self.game.max_ammo)
                self.game.pickup_sound.play()
                self.kill()

class Heartss(pygame.sprite.Sprite):
    def __init__(self,pos, surf, groups, player,game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5, -5)

        self.player = player
        self.game = game

    def update(self, dt):
            if self.hitbox_rect.colliderect(self.player.hitbox_rect):
                if self.game.max_health != self.game.max_max_health:
                    self.game.max_health += 1
                    self.game.current_health = self.game.max_health
                    self.game.pickup_sound.play()
                    self.kill()

class Reload(pygame.sprite.Sprite):
    def __init__(self,pos, surf, groups, player,game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5, -5)

        self.player = player
        self.game = game

    def update(self, dt):
            if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            
                if self.game.max_gun_cooldown >= 300:
                    self.game.gun_cooldown -= 50
                    self.game.max_ammo += 1
                    self.game.current_ammo = self.game.max_ammo
                    self.game.pickup_sound.play()
                    self.kill()

class Hearts(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5,-5)

        self.player = player
        self.game = game

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            if self.game.current_health != self.game.max_health:
                if self.game.current_health != self.game.max_max_health:
                    self.game.current_health = min(self.game.current_health + 1, self.game.max_health)
                    self.game.pickup_sound.play()
                    self.kill()



class Game:
    def __init__(self, display_surface, music_vol, sound_vol, character='player', gun='gun.png', mode = False, level = None, collisions_button = False):
        pygame.init()
        self.display_surface = display_surface
        pygame.display.set_caption("Survival Shooter")
        self.clock = pygame.time.Clock()
        self.running = True
        self.character = character
        self.gun_type = gun
        self.mode = mode
        self.collisions_button = collisions_button
        self.save_data = load_save()
        self.level = level
        self.endless_mode = level is None
        self.level_monster_counts = {
            1:10,
            2:15,
            3:20,
            4:25,
            5:1
        }
        self.monsters_to_kill = 0
        self.monster_killed = 0
        self.load_images()
        self.level_completed = False

        self.best_kill_counter = self.save_data['endless_kills']
        self.best_time = self.save_data['endless_best_time']


        self.all_sprites = AllSprites()
        self.collision_sprites = pygame.sprite.Group()
        self.bullet_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()
        self.enemy_projectile_sprites = pygame.sprite.Group()
        self.ammo_sprites = pygame.sprite.Group()
        self.health_sprites = pygame.sprite.Group()
        self.reload_sprites = pygame.sprite.Group()
        self.heartss_sprites = pygame.sprite.Group()
        self.speed_boost_sprites = pygame.sprite.Group()
        self.shield_sprites = pygame.sprite.Group()



        self.health = 3
        self.max_health = 3
        self.max_max_health = 6
        self.current_health = 3
        self.font = pygame.font.Font(None, 40)
        self.damage_time = 0
        self.damage_cooldown = 1000

        self.count_kills = 0

        self.current_ammo = 15
        self.max_ammo = 15

        self.hit_counter = 0
        self.max_hit_counter = 1

        self.can_shoot = True
        self.shoot_time = 0
        self.gun_cooldown = 600
        self.max_gun_cooldown = 300

        self.spawn_time = 1000


        self.shield_positions = []
        self.shield_event = pygame.event.custom_type()
        pygame.time.set_timer(self.shield_event, 35000)

        self.shield_active = False
        self.shield_duration = 7000
        self.shield_end_time = 0

        self.end_positions = []
        self.end_event = pygame.event.custom_type()

        self.end_point_spawned = False
        self.end_level = False

        self.boss_positions = []
        self.boss_event = pygame.event.custom_type()

        self.speed_boost_positions = []
        self.speed_boost_event = pygame.event.custom_type()
        pygame.time.set_timer(self.speed_boost_event, 30000)

        self.speed_boost_active = False
        self.speed_boost_duration = 5000
        self.speed_boost_end_time = 0
        self.speed_multiplier = 1.7

        self.enemy_event = pygame.event.custom_type()
        self.spawn_positions = []

        pygame.time.set_timer(self.enemy_event, self.spawn_time)

        self.ammo_positions = []
        self.ammo_event = pygame.event.custom_type()
        pygame.time.set_timer(self.ammo_event, 7000)

        self.heartss_positions = []
        self.heartss_event = pygame.event.custom_type()
        pygame.time.set_timer(self.heartss_event, 20000)

        self.reload_positions = []
        self.reload_event = pygame.event.custom_type()
        pygame.time.set_timer(self.reload_event, 25000)

        self.health_positions = []
        self.health_event = pygame.event.custom_type()
        pygame.time.set_timer(self.health_event, 7000)

        pygame.mixer.stop()

        self.shoot_sound = pygame.mixer.Sound(join('audio', 'shoot.wav'))
        self.shoot_sound.set_volume(sound_vol)
        self.impact_sound = pygame.mixer.Sound(join('audio', 'impact.ogg'))
        self.impact_sound.set_volume(sound_vol)
        self.hit_sound = pygame.mixer.Sound(join('audio', 'hitHurt (6).wav'))
        self.hit_sound.set_volume(sound_vol)
        self.music = pygame.mixer.Sound(join('audio', 'music.wav'))
        self.hover_sound = pygame.mixer.Sound(join('audio', 'hover.ogg'))
        self.hover_sound.set_volume(sound_vol)
        self.pickup_sound = pygame.mixer.Sound(join('audio', 'pickupCoin.ogg'))
        self.pickup_sound.set_volume(sound_vol)
        self.death_sound = pygame.mixer.Sound(join('audio', 'death_sound.ogg'))
        self.death_sound.set_volume(sound_vol)
        self.lightning_sound = pygame.mixer.Sound(join('audio', 'lightning.wav'))
        self.lightning_sound.set_volume(sound_vol)
        self.win_audio = pygame.mixer.Sound(join('audio', 'win.ogg'))
        self.win_audio.set_volume(sound_vol)
        self.music.set_volume(music_vol)
        self.music.play(loops=-1)



        if self.endless_mode:
            self.setup(1)
        else:
            self.setup(level)

    def display_health(self):
        self.heart_surf = pygame.image.load(join('images', 'icons', 'heart.png')).convert_alpha()
        pygame.transform.scale2x(self.heart_surf)
        pygame.transform.scale2x(self.heart_surf)
        self.heart_surf.set_colorkey('white')

        if self.current_health == 6:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))
            self.display_surface.blit(self.heart_surf, (110,20))
            self.display_surface.blit(self.heart_surf, (140,20))
            self.display_surface.blit(self.heart_surf, (170,20))
        elif self.current_health == 5:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))
            self.display_surface.blit(self.heart_surf, (110,20))
            self.display_surface.blit(self.heart_surf, (140,20))

        elif self.current_health == 4:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))
            self.display_surface.blit(self.heart_surf, (110,20))

        elif self.current_health == 3: 
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))

        elif self.current_health == 2:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))

        elif self.current_health == 1:
            self.display_surface.blit(self.heart_surf, (20,20))

    def get_elapsed_seconds(self):
        end_time = getattr(self, 'end_time', pygame.time.get_ticks())
        return (end_time - self.start_time) // 1000

    def get_elapsed_time(self):
        end_time = getattr(self, 'end_time', pygame.time.get_ticks())
        elapsed_time = (end_time - self.start_time) // 1000
        minutes = elapsed_time //60
        seconds = elapsed_time % 60

        return f"{minutes:02}:{seconds:02}"
    
    def display_time(self):
        time_text = self.get_elapsed_time()
        text_surf = self.font.render(time_text, True, 'black')
        self.display_surface.blit(text_surf, (WINDOW_WIDTH //2 - 60, 20))

    def display_kills(self):
         self.skull_surf = pygame.image.load(join('images', 'icons', 'skull.png')).convert_alpha()
         self.skull_surf.set_colorkey('white')
         text_surf = self.font.render(str(self.count_kills), True, 'black')
         self.display_surface.blit(self.skull_surf, (1100, 20))
         self.display_surface.blit(text_surf, (1140, 20))

    def display_bullets(self):
        self.bull_surf = pygame.image.load(join('images', 'icons', 'bullet.png')).convert_alpha()
        self.bull_surf.set_colorkey('white')
        text_surf = self.font.render(str(self.current_ammo), True, 'black')
        self.display_surface.blit(self.bull_surf, (1100, 50))
        self.display_surface.blit(text_surf, (1140, 50))

    def start_speed_boost(self):
        if not self.speed_boost_active:
            self.player.speed = self.normal_player_speed * self.speed_multiplier

        self.speed_boost_active = True
        self.speed_boost_end_time = pygame.time.get_ticks() + self.speed_boost_duration

    def update_speed_boost(self):
        if self.speed_boost_active:
            if pygame.time.get_ticks() >= self.speed_boost_end_time:
                self.player.speed = self.normal_player_speed
                self.speed_boost_active = False

    def display_speed_boost(self):
        if self.speed_boost_active:
            remaining = max(0, self.speed_boost_end_time - pygame.time.get_ticks())
            seconds = remaining / 1000

            text = self.font.render(f"SPEED: {seconds:.1f}", True, 'blue')
            self.display_surface.blit(text, (20,60))
         
    def save_result(self):
        current_time = self.get_elapsed_seconds()

        if self.endless_mode:
            self.save_data['endless_kills'] = self.count_kills

            self.save_data['endless_time'] = current_time

            if current_time > self.save_data['endless_best_time']:
                self.save_data['endless_best_time'] = current_time

            if self.count_kills > self.save_data['endless_best_kills']:
                self.save_data['endless_best_kills'] = self.count_kills

        else:
            level = self.current_level

            if level not in self.save_data['completed_levels']:
                            self.save_data['completed_levels'].append(level)

            last_time_key = f"level{level}_last_time"
            best_time_key = f"level{level}_best_time"

            self.save_data[last_time_key] = current_time

            if self.save_data[best_time_key] == 0 or current_time < self.save_data[best_time_key]:
                self.save_data[best_time_key] = current_time

            if level < 5:
                next_level = level + 1

                if next_level not in self.save_data['unlocked_levels']:
                    self.save_data['unlocked_levels'].append(next_level)

            

        save_game(self.save_data)

    def load_images(self):
        self.bullet_surf = pygame.image.load(join('images', 'gun', 'bullet.png')).convert_alpha()
        self.ammo_surf = pygame.image.load(join('images', 'icons', 'bullet.png')).convert_alpha()
        self.health_surf = pygame.image.load(join('images', 'icons', 'heart.png')).convert_alpha()
        self.reload_surf = pygame.image.load(join('images', 'icons', 'reload.png')).convert_alpha()
        self.heartss_surf = pygame.image.load(join('images', 'icons', 'heartss.png')).convert_alpha()
        self.speed_boost_surf = pygame.image.load(join('images', 'icons', 'speed_boost.png')).convert_alpha()
        self.shield_surf = pygame.image.load(join('images', 'icons', 'shield.png')).convert_alpha()
        self.end_surf = pygame.image.load(join('images', 'end_point', 'door_closed.png')).convert_alpha()
        self.end_surf.set_colorkey('white')
        self.shield_surf.set_colorkey('white')
        self.speed_boost_surf.set_colorkey('white')
        self.reload_surf.set_colorkey('white')
        self.heartss_surf.set_colorkey('white')
        self.health_surf.set_colorkey('white')
        self.ammo_surf.set_colorkey('white')

        folders = list(walk(join('images', 'enemies')))[0][1]

        if self.mode:
            folders = [
                'bat_christmas',
                'blob_christmas',
                'skeleton_christmas',
                'snowman',
                'thornhog_christmas'
            ]

        else:
            folders = [
                'bat',
                'blob',
                'skeleton',
                'thornhog'
            ]
        
        self.enemy_frames = {}

        for folder in folders:
            self.enemy_frames[folder] = []
        
            for folder_path, _, file_names in walk(join('images', 'enemies', folder)):
                for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                    full_path = join(folder_path, file_name)
                    surf = pygame.image.load(full_path).convert_alpha()
                    self.enemy_frames[folder].append(surf)

        self.thorn_frames = []
        for folder_path, _, file_names in walk(join('images', 'thorn')):
            for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                full_path = join(folder_path, file_name)
                surf = pygame.image.load(full_path).convert_alpha()
                self.thorn_frames.append(surf)

        self.thorn_surf = self.thorn_frames[0]
        self.projectile_surf_thorn = self.thorn_surf


        self.pineneedle_frames = []
        for folder_path, _, file_names in walk(join('images', 'pineneedle')):
            for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                full_path = join(folder_path, file_name)
                surf = pygame.image.load(full_path).convert_alpha()
                self.pineneedle_frames.append(surf)
        
        self.pineneedle_surf = self.pineneedle_frames[0]
        self.projectile_surf_pineneedle = self.pineneedle_surf

        self.snowball_frames = []
        for folder_path, _, file_names in walk(join('images', 'snowball')):
            for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                full_path = join(folder_path, file_name)
                surf = pygame.image.load(full_path).convert_alpha()
                self.snowball_frames.append(surf)

        self.snowball_surf = self.snowball_frames[0]
        self.projectile_surf = self.snowball_surf


        self.hit_effect_frames = {}

        for effect_name in ('snowball_hit', 'thorn_hit', 'pineneedle_hit'):
            self.hit_effect_frames[effect_name] = []

            for folder_path, _, file_names in walk(join('images', effect_name)):
                for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                    full_path = join(folder_path, file_name)
                    surf = pygame.image.load(full_path).convert_alpha()
                    self.hit_effect_frames[effect_name].append(surf)

        self.shockwave_frames = []

        shockwave_folder = 'christmas_shockwave' if self.mode else 'shockwave'

        for folder_path, _, file_names in walk(join('images', shockwave_folder)):
            for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                full_path = join(folder_path, file_name)
                surf = pygame.image.load(full_path).convert_alpha()

                scale = 9.0
                new_size = (
                    int(surf.get_width() * scale),
                    int(surf.get_height() * scale)
                )
                surf = pygame.transform.scale(surf, new_size)
                self.shockwave_frames.append(surf)
        

    def spawn_enemy(self):
        if not self.spawn_positions:
            return

        if not self.endless_mode:
            if len(self.enemy_sprites) + self.monster_killed >= self.monsters_to_kill:
                return

        enemy_type = choice(list(self.enemy_frames.keys()))
        enemy_frames = self.enemy_frames[enemy_type]

        if enemy_type == 'snowman':
            enemy= Snowman(choice(self.spawn_positions), enemy_frames, (self.all_sprites, self.enemy_sprites), 
                           self.player, self.collision_sprites, self.projectile_surf, (self.all_sprites, self.enemy_projectile_sprites), self.hit_effect_frames['snowball_hit'])
            
        elif enemy_type == 'thornhog':
            enemy = ThornHog(choice(self.spawn_positions), enemy_frames, (self.all_sprites, self.enemy_sprites), self.player, 
                             self.collision_sprites, self.projectile_surf_thorn, (self.all_sprites, self.enemy_projectile_sprites), self.hit_effect_frames['thorn_hit'])

        elif enemy_type == 'thornhog_christmas':
            enemy = ThornHog(choice(self.spawn_positions), enemy_frames, (self.all_sprites, self.enemy_sprites), self.player, 
                             self.collision_sprites, self.projectile_surf_pineneedle, (self.all_sprites, self.enemy_projectile_sprites), self.hit_effect_frames['pineneedle_hit'])
        
        else:
            enemy = Enemy(choice(self.spawn_positions), enemy_frames, (self.all_sprites, self.enemy_sprites), self.player, self.collision_sprites)

        enemy.health = (self.count_kills // 200) + 1

    def input(self):
        if pygame.mouse.get_pressed()[0] and self.can_shoot and self.current_ammo != 0:
             self.shoot_sound.play()
             self.current_ammo -= 1
             pos = self.gun.rect.center + self.gun.player_direction *  50
             Bullet(self.bullet_surf, pos, self.gun.player_direction, (self.all_sprites, self.bullet_sprites))
             self.can_shoot = False
             self.shoot_time = pygame.time.get_ticks()
        if self.current_ammo == 0:
            self.can_shoot = self.current_ammo >0

    def gun_timer(self):
         if not self.can_shoot:
              current_time = pygame.time.get_ticks()
              if current_time - self.shoot_time >= self.gun_cooldown:
                   self.can_shoot = True

    def play_transition(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        clock = pygame.time.Clock()
        flash = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))

        def handle_events():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit

        bolt_points = []

        self.lightning_sound.play()
        for y in range(0, WINDOW_HEIGHT + 100, 50):
            handle_events()
            bolt_points.append((randint(-20,20),y))
        for x in range(-150, WINDOW_WIDTH + 150, 12):
            handle_events()
            self.display_surface.fill('black')
            points = [(x + px, py) for px,py in bolt_points]

            flash.fill((255,255,255))
            flash.set_alpha(35)
            self.display_surface.blit(flash, (0,0))

            if len(points) >1:
                pygame.draw.lines(self.display_surface, (100,100,255), False, points, 18)
                pygame.draw.lines(self.display_surface, (255,255,255), False, points, 6)

            pygame.display.flip()
            clock.tick(120)

        for alpha in range(255, -1, -3):
            handle_events()
            self.display_surface.fill('black')

            self.all_sprites.draw(self.player.rect.center)

            overlay.fill((0,0,0))
            overlay.set_alpha(alpha)
            self.display_surface.blit(overlay, (0,0))

            pygame.display.flip()
            clock.tick(60)

        title_font = pygame.font.Font(None, 150)

        if self.endless_mode:
            title = title_font.render("SURVIVE", True, (139,0,0))
        else:
            title = title_font.render('COMPLETE MISSION', True, (125, 56, 100))

        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))

        start = pygame.time.get_ticks()

        while pygame.time.get_ticks() - start < 4000:
            handle_events()
            elapsed = pygame.time.get_ticks() - start
            

            text_alpha = min(255, elapsed * 2)
            title.set_alpha(text_alpha)

            self.display_surface.blit(title, title_rect)

            pygame.display.flip()
            clock.tick(60)

    def death_transition(self):
        clock = pygame.time.Clock()

        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.fill((0,0,0))

        for alpha in range(0, 256, 3):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return False

            overlay.set_alpha(alpha)
            self.display_surface.blit(overlay,(0,0))

            pygame.display.flip()
            clock.tick(60)

        channel = self.death_sound.play()

        while channel and channel.get_busy():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return False

            pygame.display.flip()
            clock.tick(60)
        return True

    def setup(self, level):

        self.current_level = level
        self.level_elapsed = 0

        if not self.endless_mode:
            self.monsters_to_kill = self.level_monster_counts[level]
            self.monster_killed = 0

        if level == 1:
            if self.mode == True:
                map = load_pygame(join('data', 'maps', 'world-snow.tmx'))
            else:
                map = load_pygame(join('data', 'maps', 'world.tmx'))
        if level == 2:
            if self.mode == True:
                map = load_pygame(join('data', 'maps', 'world2-snow.tmx'))
            else:
                map = load_pygame(join('data', 'maps', 'world2.tmx'))

        if level == 3:
            if self.mode == True:
                map = load_pygame(join('data', 'maps', 'world3-snow.tmx'))
            else:
                map = load_pygame(join('data', 'maps', 'world3.tmx'))

        if level == 4:
            if self.mode == True:
                map = load_pygame(join('data', 'maps', 'world4-snow.tmx'))
            else:
                map = load_pygame(join('data', 'maps', 'world4.tmx'))

        if level == 5:
            if self.mode == True:
                map = load_pygame(join('data', 'maps', 'world5-snow.tmx'))
            else:
                map = load_pygame(join('data', 'maps', 'world5.tmx'))

        

        

        for x,y, image in map.get_layer_by_name('Ground').tiles():
            Sprite((x * TILE_SIZE,y * TILE_SIZE), image, self.all_sprites)

        for obj in map.get_layer_by_name('Objects'):
                    CollisionSprite((obj.x, obj.y), obj.image, (self.all_sprites, self.collision_sprites))

        for col in map.get_layer_by_name('Collisions'):
            CollisionSprite((col.x, col.y), pygame.Surface((col.width, col.height)), self.collision_sprites)

        for obj in map.get_layer_by_name('Entities'):
            if obj.name == 'Player':
                 self.player = Player((obj.x, obj.y), self.all_sprites, self.collision_sprites, self.character, self.mode)
                 self.gun = Gun(self.player, self.all_sprites, self.gun_type, self.mode)
                 self.normal_player_speed = self.player.speed

            elif obj.name == 'Ammo':
                self.ammo_positions.append((obj.x, obj.y))
            elif obj.name == 'Heart':
                self.health_positions.append((obj.x, obj.y))
            elif obj.name == 'Heartss':
                self.heartss_positions.append((obj.x, obj.y))
            elif obj.name == 'Reload':
                self.reload_positions.append((obj.x, obj.y))
            elif obj.name == 'SpeedBoost':
                self.speed_boost_positions.append((obj.x, obj.y))
            elif obj.name == 'Shield':
                self.shield_positions.append((obj.x, obj.y))
            elif obj.name == 'End':
                self.end_positions.append((obj.x, obj.y))
            elif obj.name == 'Boss':
                self.boss_positions.append((obj.x, obj.y))
            else:
                self.spawn_positions.append((obj.x, obj.y))  

        if level == 5 and self.boss_positions:
            self.boss =Boss(choice(self.boss_positions), (self.all_sprites, self.enemy_sprites), self.collision_sprites, 0,0,0,self.player, self.mode, self)     

    def start_shield(self):
        self.shield_active = True
        self.shield_end_time = pygame.time.get_ticks() + self.shield_duration

    def update_shield(self):
        if self.shield_active:
            if pygame.time.get_ticks() >= self.shield_end_time:
                self.shield_active = False

    def bullet_collision(self):
         if self.bullet_sprites:
              for bullet in self.bullet_sprites:

                if self.collisions_button:
                    projectile_collisions = pygame.sprite.spritecollide(bullet, self.enemy_projectile_sprites, True, pygame.sprite.collide_mask)

                    if projectile_collisions:
                        for projectile in projectile_collisions:
                            if isinstance(projectile, BossOrb):
                                HitEffect(projectile.rect.center, projectile.hit_frames, self.all_sprites)
                                projectile.hit()
                            else:
                                HitEffect(projectile.rect.center, projectile.hit_frames, self.all_sprites)
                                projectile.kill()
                        bullet.kill()
                        continue

                collision_sprites = pygame.sprite.spritecollide(bullet, self.enemy_sprites, False, pygame.sprite.collide_mask)

                if collision_sprites:
                    self.impact_sound.play()

                    for sprite in collision_sprites:
                         damage = 3 if self.current_level == 5 else 1
                         sprite.health -= damage
                         sprite.get_damage()

                         if sprite.health <= 0:
                            sprite.destroy()
                            self.count_kills += 1

                            if not self.endless_mode:
                                self.monster_killed += 1

                                if self.monster_killed >= self.monsters_to_kill:
                                    self.level_completed = True
                                    self.end_time = pygame.time.get_ticks()

                                    pygame.time.set_timer(self.enemy_event, 0)

                                    if self.end_positions and not self.end_point_spawned:
                                        End_point(choice(self.end_positions), self.end_surf, (self.all_sprites), self.player, self)
                                        self.end_point_spawned = True

                         if self.count_kills % 50 == 0:
                            if self.reload_positions and len(self.reload_sprites) == 0:
                                Reload(
                                    choice(self.reload_positions),
                                    self.reload_surf,
                                    (self.all_sprites, self.reload_sprites),
                                    self.player,
                                    self
                                )

                            if self.heartss_positions and len(self.heartss_sprites) == 0:
                                Heartss(
                                    choice(self.heartss_positions),
                                    self.heartss_surf,
                                    (self.all_sprites, self.heartss_sprites),
                                    self.player,
                                    self
                                )
                         if self.count_kills % 10 == 0:
                            self.spawn_time -= 50
                    bullet.kill()     

    def enemy_projectile_collision(self):
        for projectile in self.enemy_projectile_sprites:
            if projectile.rect.colliderect(self.player.hitbox_rect):

                if isinstance(projectile, BossOrb):
                    if projectile.is_hit:
                        continue

                    projectile.hit()

                elif isinstance(projectile, BossShockwave):
                    if projectile.damage_done:
                        continue
                    projectile.damage_done = True

                else:
                    HitEffect(
                        self.player.rect.center,
                        projectile.hit_frames,
                        self.all_sprites
                    )
                    projectile.kill()

                if not self.shield_active and not self.player.invulnerable:
                    self.player.get_damage()
                    self.hit_sound.play()
                    self.current_health -= 1

                    if self.current_health <= 0:
                        self.end_time = pygame.time.get_ticks()
                        current_time = self.get_elapsed_seconds()

                        if self.endless_mode:
                            self.save_data['endless_kills'] = max(
                                self.save_data['endless_kills'],
                                self.count_kills
                            )

                            self.save_data['endless_time'] = current_time

                            if current_time > self.save_data['endless_best_time']:
                                self.save_data['endless_best_time'] = current_time

                        save_game(self.save_data)

                        self.music.stop()
                        self.running = False

    def display_shield(self):
        if self.shield_active:
            remaining = max(0, self.shield_end_time - pygame.time.get_ticks())
            seconds = remaining / 1000

            text = self.font.render(f"SHIELD: {seconds:.1f}s", True, (0,150,255))

            self.display_surface.blit(text, (20,60))
                
    def player_collision(self):
        if not self.shield_active:
            if pygame.sprite.spritecollide(self.player, self.enemy_sprites, False, pygame.sprite.collide_mask):
                current_time = pygame.time.get_ticks()
                if current_time - self.damage_time >= self.damage_cooldown:
                    if not self.player.invulnerable:
                        self.player.get_damage()
                        self.hit_sound.play()
                        self.current_health -= 1
                        self.damage_time = current_time

                        if self.current_health <= 0:
                            self.end_time = pygame.time.get_ticks()

                            current_time = self.get_elapsed_seconds()

                            if self.endless_mode:
                                self.save_data['endless_kills'] = max(self.save_data['endless_kills'], self.count_kills)

                                self.save_data['endless_time'] = current_time

                                if current_time > self.save_data['endless_best_time']:
                                    self.save_data['endless_best_time'] = current_time

                            save_game(self.save_data)

                            self.music.stop()
                            self.running = False
                        

    def run(self):
        self.start_time = pygame.time.get_ticks()
        while self.running:

            dt = self.clock.tick() / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == self.enemy_event:
                    if self.spawn_positions:
                        self.spawn_enemy()

                elif event.type == self.ammo_event:
                    if self.ammo_positions and len(self.ammo_sprites) <= 1:
                        Ammo(choice(self.ammo_positions), self.ammo_surf, (self.all_sprites, self.ammo_sprites), self.player, self)

                elif event.type == self.health_event:
                    if self.health_positions and len(self.health_sprites) <= 1:
                        Hearts(choice(self.health_positions), self.health_surf, (self.all_sprites, self.health_sprites), self.player, self)

                elif event.type == self.speed_boost_event:
                    if self.speed_boost_positions and len(self.speed_boost_sprites) == 0:
                        SpeedBoost(choice(self.speed_boost_positions), self.speed_boost_surf, (self.all_sprites, self.speed_boost_sprites), self.player, self)

                elif event.type == self.shield_event:
                    if self.shield_positions and len(self.shield_sprites) == 0:
                        ShieldBoost(choice(self.shield_positions), self.shield_surf, (self.all_sprites, self.shield_sprites), self.player, self)
                        

            
            self.gun_timer()
            self.update_shield()
            self.update_speed_boost()
            self.input()
            self.all_sprites.update(dt)
            
            self.bullet_collision()
            self.enemy_projectile_collision()
            self.player_collision()


            self.display_surface.fill('black')
            self.all_sprites.draw(self.player.rect.center)
            self.display_health()
            self.display_kills()
            self.display_bullets()
            self.display_time()
            self.display_speed_boost()
            self.display_shield()
            if hasattr(self, 'boss') and self.boss.alive():
                self.boss.draw_health_bar(self.display_surface, None)
            
            if not self.endless_mode:
                kills_text = self.font.render(f"KILLS: {self.monster_killed}/{self.monsters_to_kill}", True, 'black')
                self.display_surface.blit(kills_text, (30,80))

                if self.level_completed:
                    door_text = self.font.render(f"FIND THE DOOR", True, 'black')
                    self.display_surface.blit(door_text, (WINDOW_WIDTH // 2 - 100, 80))

            pygame.display.update()






if __name__ == '__main__':
    pygame.init()

    display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

    pygame.display.set_caption('Survival Shooter')
    save_data = load_save()

    menu = Menu(display_surface, save_data)

    result = menu.run()

    while result != 'quit':

        if result == 'play' or isinstance(result, int):

            if result == 'play':
                selected_level = None
            else:
                selected_level = result

            game = Game(display_surface, menu.music_vol, menu.sound_vol, menu.selected_character, menu.selected_gun, menu.mode, selected_level, menu.collisions)
            game.play_transition()
            game.run()

            if game.current_health <= 0:
                if game.endless_mode:
                    game.save_result()

                    end = End_menu(display_surface, game.get_elapsed_time(), game.save_data)   
                else:
                    end = End_level(display_surface, game.get_elapsed_time(), game.save_data, game.current_level)     

                if game.death_transition():
                    result = end.run()
                else:
                    result = 'quit'

            elif game.level_completed:
                game.save_result()
                menu.save_data = load_save()

                best_time = game.save_data[f"level{game.current_level}_best_time"]

                win = Win_menu(display_surface, game.get_elapsed_time(), best_time, game.current_level, game.win_audio)
                result = win.run()

            else:
                result = 'menu'

        elif result == 'menu':
            result = menu.run()

    pygame.quit()


