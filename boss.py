
from settings import *
from os import walk
from os.path import join
from random import choice

class Boss(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites,angle_deg, max_distance, max_angle_deg,player, mode = False, game=None):
        super().__init__(groups)

        self.mode = mode
        self.player = player
        self.game = game

        self.load_images()

        self.pos = pos

        self.angle = angle_deg
        self.max_distance = max_distance
        self.max_angle = max_angle_deg

        self.damage_time = 0

        self.damage_duration = 120

        self.max_health = 400
        self.health = self.max_health

        self.attack_cooldown = 2000
        self.last_attack_time = pygame.time.get_ticks()

        self.phase = 1

        self.phase_attacks = {
            1: ['slam'],
            2: ['cast', 'slam'],

        }

        self.available_attacks = self.phase_attacks[self.phase]

        self.state = 'idle'
        self.frame_index = 0
        self.animation_speed = 8

        self.facing_left = False

        self.attack_finished = False
        self.orb_spawned = False

        self.shockwave_spawned = False


        self.image = self.frames['idle'][0]
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-60,-90)

        self.speed = 500
        self.direction = pygame.Vector2()


    def draw_health_bar(self, surface, camera_offset):
        bar_width = 250
        bar_height = 18

        x = WINDOW_WIDTH // 2 - bar_width // 2
        y = 100

        pygame.draw.rect(surface, 'black', (x,y,bar_width, bar_height))

        health_width = bar_width * (self.health / self.max_health)

        pygame.draw.rect(surface, 'red', (x,y,health_width, bar_height))

        pygame.draw.rect(surface, 'white', (x,y,bar_width, bar_height), 2)

    def load_images(self):

        if self.mode:
            folder = 'antler_christmas'
            orb_folder = 'christmas_orb'
            hit_folder = 'christmas_orb_hit'
        else:
            folder = 'antler'
            orb_folder = 'orb'
            hit_folder = 'orb_hit'

        self.orb_frames = []
        self.orb_hit_frames = []

        self.frames = {
            'idle': [],
            'charge': [],
            'cast': [],
            'slam': []
        }

        for folder_path, _, file_names in walk(join('images', orb_folder)):
            for file_name in sorted(file_names, key=lambda name: int(name.split('.')[0])):
                surf = pygame.image.load(join(folder_path, file_name)).convert_alpha()
                self.orb_frames.append(surf)

        for folder_path, _, file_names in walk(join('images', hit_folder)):
            for file_name in sorted(file_names, key=lambda name: int(name.split('.')[0])):
                surf = pygame.image.load(join(folder_path, file_name)).convert_alpha()
                self.orb_hit_frames.append(surf)

        for state in self.frames:
            for folder_path, _, file_names in walk(join('images', folder, state)):
                for file_name in sorted(file_names,key=lambda name: int(name.split('.')[0])):
                    full_path = join(folder_path, file_name)
                    surf = pygame.image.load(full_path).convert_alpha()
                    self.frames[state].append(surf)

    def update_phase(self):
        health_percentage = self.health / self.max_health * 100

        if health_percentage > 50:
            new_phase = 1
        else:
            new_phase = 2



        if new_phase != self.phase:
            self.phase = new_phase
            self.available_attacks = self.phase_attacks[self.phase]
            print(f"Boss entered phase {self.phase}")

    def destroy(self):
        self.kill()

    def get_damage(self):
        self.damage_time = pygame.time.get_ticks()

    def shoot_orb(self):
        if self.orb_spawned:
            return

        self.orb_spawned = True

        direction = pygame.Vector2(
            self.player.rect.centerx - self.rect.centerx,
            self.player.rect.centery - self.rect.centery
        )

        BossOrb(self.rect.center, direction, self.orb_frames, self.orb_hit_frames, (self.game.all_sprites, self.game.enemy_projectile_sprites), self.player, self.game)
                
    def spawn_shockwave(self):
        if self.shockwave_spawned:
            return

        self.shockwave_spawned = True

        shockwave_pos = (self.rect.centerx, self.rect.bottom - 20)

        BossShockwave(shockwave_pos, self.game.shockwave_frames, (self.game.all_sprites, self.game.enemy_projectile_sprites))

    def animate(self, dt):
        frames = self.frames[self.state]

        self.frame_index += self.animation_speed * dt

        if self.frame_index >= len(frames):

            if self.state == 'cast':
                self.shoot_orb()
                self.set_state('idle')
                return

            elif self.state == 'slam':
                self.spawn_shockwave()
                self.set_state('idle')
                return
            
            self.frame_index = 0

        image = frames[int(self.frame_index)]


        if self.damage_time and pygame.time.get_ticks() - self.damage_time < self.damage_duration:
            image = image.copy()
            image.fill((255,80,80), special_flags=pygame.BLEND_RGB_ADD)

        self.image = image
        self.rect = self.image.get_frect(center=self.rect.center)
        self.hitbox_rect.center = self.rect.center

    def set_state(self, new_state):
        if new_state != self.state:
            self.state = new_state
            self.frame_index = 0

            if new_state == 'cast':
                self.orb_spawned = False
            elif new_state == 'slam':
                self.shockwave_spawned = False

    def update(self, dt):
        self.update_phase()


        if self.state == 'idle':
            current_time = pygame.time.get_ticks()

            if current_time - self.last_attack_time >= self.attack_cooldown:
                self.set_state(choice(self.available_attacks))
                self.last_attack_time = current_time
        self.animate(dt)


class BossOrb(pygame.sprite.Sprite):
    def __init__(self, pos, direction, orb_frames, hit_frames, groups, player, game):
        super().__init__(groups)

        self.player = player
        self.game = game

        self.orb_frames = orb_frames
        self.hit_frames = hit_frames

        self.state = 'orb'
        self.frame_index = 0
        self.animation_speed = 10
        self.speed = 350

        self.direction = pygame.Vector2(direction)

        if self.direction.length_squared() > 0:
            self.direction = self.direction.normalize()

        self.image = self.orb_frames[0]

        self.rect = self.image.get_frect(center=pos)

        self.is_hit = False

    def hit(self):
        if self.is_hit:
            return

        self.is_hit = True
        self.state = 'hit'
        self.frame_index = 0

    def animate(self, dt):
        frames = self.orb_frames if self.state == 'orb' else self.hit_frames

        self.frame_index += self.animation_speed * dt

        if self.frame_index >= len(frames):
            if self.state == 'hit':
                self.kill()
                return

            self.frame_index = 0

        self.image = frames[int(self.frame_index)]

    def update(self, dt):
        if not self.is_hit:
            self.rect.center += self.direction * self.speed * dt

        self.animate(dt)

class BossShockwave(pygame.sprite.Sprite):
    def __init__(self, pos, frames, groups):
        super().__init__(groups)

        self.frames = frames
        self.frame_index = 0
        self.animation_speed = 8

        self.image = self.frames[0]
        self.rect = self.image.get_frect(center=pos)

        self.damage_done = False

    def update(self, dt):
        self.frame_index += self.animation_speed * dt

        if self.frame_index >= len(self.frames):
            self.kill()
            return 

        self.image = self.frames[int(self.frame_index)]
        self.rect = self.image.get_frect(center=self.rect.center)



