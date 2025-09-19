import pygame, sys
import numpy as np
from pygame.locals import *

from player import Player
import obstacle
from alien import Alien, Extra
from random import choice, randint
from laser import Laser


class Game:
    def __init__(self):
        self.start_game(0)
        self.score = 0

        # Music
        music = pygame.mixer.Sound('../audio/music.wav')
        music.set_volume(0.2)
        music.play(loops=-1)

        self.laser_sound = pygame.mixer.Sound('../audio/laser.wav')
        self.laser_sound.set_volume(0.1)
        self.explosion_sound = pygame.mixer.Sound('../audio/explosion.wav')
        self.explosion_sound.set_volume(0.1)

    def start_game(self, reset):
        global nickname
        nickname=''
        self.over = 0
        # Player
        player_sprite = Player((screen_width / 2, screen_height), screen_width, 5)
        self.player = pygame.sprite.GroupSingle(player_sprite)
        # health and score
        if not reset: self.lives = 3
        self.live_surf = pygame.image.load('../graphics/player.png').convert_alpha()
        self.live_x_start_pos = screen_width - (self.live_surf.get_size()[0] * 2 + 20)

        self.font = pygame.font.Font('../font/Pixeled.ttf', 20)

        # Obstacle
        if not reset:
            self.shape = obstacle.shape
            self.block_size = 6
            self.blocks = pygame.sprite.Group()
            self.obstacle_amount = 4
            self.obstacle_x_position = [num * (screen_width / self.obstacle_amount) for num in range(self.obstacle_amount)]
            self.create_multiple_obstacles(self.obstacle_x_position, x_start=screen_height / 15, y_start=480, )

        # Alien
        self.aliens = pygame.sprite.Group()
        self.alien_lasers = pygame.sprite.Group()
        self.alien_setup(rows=6, cols=8)
        self.alien_direction = 1

        # Extra
        self.extra = pygame.sprite.GroupSingle()
        self.extra_spawn_time = randint(400, 800)

    def create_obstacle(self, x_start, y_start, offset_x):
        for row_index, row in enumerate(self.shape):
            for col_index, col in enumerate(row):
                if col == 'X':
                    x = x_start + col_index * self.block_size + offset_x
                    y = y_start + row_index * self.block_size
                    block = obstacle.Block(self.block_size, (33, 107, 14), x, y)
                    self.blocks.add(block)

    def create_multiple_obstacles(self, offset, x_start, y_start):
        for offset_x in offset:
            self.create_obstacle(x_start, y_start, offset_x)

    def alien_setup(self, rows, cols, x_distance=60, y_distance=48, x_offset=70, y_offset=100):
        for row_index, row in enumerate(range(rows)):
            for col_index, col in enumerate(range(cols)):
                x = col_index * x_distance + x_offset
                y = row_index * y_distance + y_offset

                if row_index == 0:
                    alien_sprite = Alien('yellow', x, y)
                elif 1 <= row_index <= 2:
                    alien_sprite = Alien('green', x, y)
                else:
                    alien_sprite = Alien('red', x, y)
                self.aliens.add(alien_sprite)

    def alien_position_checker(self):
        all_aliens = self.aliens.sprites()
        for alien in all_aliens:
            if alien.rect.right >= screen_width:
                self.alien_direction = -1
                self.alien_move_down(2)
            elif alien.rect.left <= 0:
                self.alien_direction = 1
                self.alien_move_down(2)

    def alien_move_down(self, distance):
        if self.aliens:
            for alien in self.aliens.sprites():
                alien.rect.y += distance

    def alien_shoot(self):
        if self.aliens.sprites():
            random_alien = choice(self.aliens.sprites())
            laser_sprite = Laser(random_alien.rect.center, 6, screen_height)
            self.alien_lasers.add(laser_sprite)
            self.laser_sound.play()

    def extra_alien_timer(self):
        self.extra_spawn_time -= 1
        if self.extra_spawn_time <= 0:
            self.extra.add(Extra(choice(['right', 'left']), screen_width))
            self.extra_spawn_time = randint(400, 800)

    def collision_checks(self):

        # player laser
        if self.player.sprite.lasers:
            for laser in self.player.sprite.lasers:
                # obstacle
                if pygame.sprite.spritecollide(laser, self.blocks, True):
                    laser.kill()
                # alien
                aliens_hit = pygame.sprite.spritecollide(laser, self.aliens, True)
                if aliens_hit:
                    for alien in aliens_hit:
                        self.score += alien.value
                    laser.kill()
                    self.explosion_sound.play()

                # extra
                if pygame.sprite.spritecollide(laser, self.extra, True):
                    self.score += 500
                    laser.kill()

        # alien laser
        if self.alien_lasers:
            for laser in self.alien_lasers:
                # obstacle
                if pygame.sprite.spritecollide(laser, self.blocks, True):
                    laser.kill()
                # player
                if pygame.sprite.spritecollide(laser, self.player, False):
                    laser.kill()
                    self.lives -= 1
                    if self.lives <= 0:
                        self.over = 1
        # aliens
        if self.aliens:
            for alien in self.aliens:
                pygame.sprite.spritecollide(alien, self.blocks, True)

                if pygame.sprite.spritecollide(alien, self.player, False):
                    self.lives = 0

    def display_lives(self):
        for live in range(self.lives - 1):
            x = self.live_x_start_pos + (live * (self.live_surf.get_size()[0] + 10))
            screen.blit(self.live_surf, (x, 8))

    def display_score(self):
        score_surf = self.font.render(f'score: {self.score}', False, 'white')
        score_rect = score_surf.get_rect(topleft=(10, -10))
        screen.blit(score_surf, score_rect)

    def victory_message(self):
        if not self.aliens.sprites():
            self.start_game(1)

    def over_message(self):
        if self.lives <= 0:
            self.save_name()


    def save_name(self):
        global score
        score = self.score
        self.score = 0
        global window
        window = 4



    def run(self):
        if not self.over: self.player.update()
        self.alien_lasers.update()
        self.extra.update()

        self.aliens.update(self.alien_direction)
        self.alien_position_checker()
        self.extra_alien_timer()
        self.collision_checks()

        self.player.sprite.lasers.draw(screen)
        if not self.over: self.player.draw(screen)
        self.blocks.draw(screen)
        self.aliens.draw(screen)
        self.alien_lasers.draw(screen)
        self.extra.draw(screen)
        self.display_lives()
        self.display_score()
        self.victory_message()
        self.over_message()


class CRT:
    def __init__(self):
        self.tv = pygame.image.load('../graphics/tv.png').convert_alpha()
        self.tv = pygame.transform.scale(self.tv, (screen_width, screen_height))

    def create_crt_lines(self):
        line_height = 3
        line_amount = int(screen_height / line_height)
        for line in range(line_amount):
            y_pos = line * line_height
            pygame.draw.line(self.tv, 'black', (0, y_pos), (screen_width, y_pos), 1)

    def draw(self):
        self.tv.set_alpha(randint(75, 90))
        self.create_crt_lines()
        screen.blit(self.tv, (0, 0))


class Pause:
    def __init__(self):
        self.font = pygame.font.Font('../font/Pixeled.ttf', 20)

    def draw(self):
        pause_surf = self.font.render('Pause', False, 'white')
        pause_rect = pause_surf.get_rect(center=(screen_width / 2, screen_height / 2))
        screen.blit(pause_surf, pause_rect)


class Menu:
    def __init__(self):
        self.font = pygame.font.Font('../font/Pixeled.ttf', 20)
        self.logo = pygame.image.load('../graphics/logo.png').convert_alpha()

    def draw(self, selected):
        screen.blit(self.logo, self.logo.get_rect(center=(screen_width / 2, (screen_height / 2) -120)))

        menu_surf = self.font.render('PLAY', False, 'white')
        menu_rect = menu_surf.get_rect(center=(screen_width / 2, (screen_height / 2)+80))
        screen.blit(menu_surf, menu_rect)

        scoreboard_surf = self.font.render('SCOREBOARD', False, 'white')
        scoreboard_rect = scoreboard_surf.get_rect(center=(screen_width / 2, (screen_height / 2) + 120))
        screen.blit(scoreboard_surf, scoreboard_rect)

        exit_surf = self.font.render('EXIT', False, 'white')
        exit_rect = exit_surf.get_rect(center=(screen_width / 2, (screen_height / 2) + 160))
        screen.blit(exit_surf, exit_rect)

        arrow_surf = self.font.render('-', False, 'white')
        arrow_rect = arrow_surf.get_rect(center=((screen_width / 2) - 120, (screen_height / 2) + (selected * 40)+80))
        screen.blit(arrow_surf, arrow_rect)


class Scoreboard_save:
    def __init__(self):
        self.font = pygame.font.Font('../font/Pixeled.ttf', 20)
        global nickname
        nickname = ''

    def draw(self):
        final_score_surf = self.font.render(f'YOUR SCORE: {score}', False, 'white')
        final_score_rect = final_score_surf.get_rect(center=(screen_width / 2, (screen_height / 2) + 40))
        screen.blit(final_score_surf, final_score_rect)

        screen.blit(self.font.render(nickname, False, 'white'),
                    self.font.render('GAME OVER', False, 'white').get_rect(
                        center=((screen_width / 2), (screen_height / 2) - 30)))

    def save_score(self, score):
            self.saved = True
            self.score = score
            newrecord = str(self.score) +' ' +nickname.ljust(8).upper() +' \n'
            file1 = open('../data/scoreboard.txt', 'r')
            Lines = file1.readlines()
            file1.close()

            Lines.append(newrecord)
            Lines.sort(reverse=True)
            Lines.pop(5)

            file1 = open('../data/scoreboard.txt', 'w')
            file1.writelines(Lines)
            file1.close()
            global window
            window=0


class Scoreboard:
    def __init__(self):
        self.font = pygame.font.Font('../font/Pixeled.ttf', 20)

    def draw(self):

        result = np.loadtxt('../data/scoreboard.txt', dtype={'names': ('number', 'name'),'formats': ('i4', 'U20')})

        result.sort()
        screen.blit(self.font.render(f'SCOREBOARD:', False, 'white'),
                    self.font.render(f'SCOREBOARD:', False, 'white').get_rect(
                    center=((screen_width / 2), (screen_height / 2) - 30)))
        #Lista
        screen.blit(self.font.render(f'{str(result[4])}'.ljust(8), False, 'white'),
                    self.font.render(str(result[4]), False, 'white').get_rect(
                        center=((screen_width / 2), (screen_height / 2) + 0)))
        screen.blit(self.font.render(f'{str(result[3])}'.ljust(8), False, 'white'),
                    self.font.render(str(result[3]), False, 'white').get_rect(
                        center=((screen_width / 2), (screen_height / 2) + 30)))
        screen.blit(self.font.render(f'{str(result[2])}'.ljust(8), False, 'white'),
                    self.font.render(str(result[2]), False, 'white').get_rect(
                        center=((screen_width / 2), (screen_height / 2) + 60)))
        screen.blit(self.font.render(f'{str(result[1])}'.ljust(8), False, 'white'),
                    self.font.render(str(result[1]), False, 'white').get_rect(
                        center=((screen_width / 2), (screen_height / 2) + 90)))
        screen.blit(self.font.render(f'{str(result[0])}'.ljust(8,'_'), False, 'white'),
                    self.font.render(str(result[0]), False, 'white').get_rect(
                        center=((screen_width / 2), (screen_height / 2) + 120)))
        screen.blit(self.font.render(f'PRESS X TO BACK', False, 'white'),
                    self.font.render(f'PRESS X TO BACK', False, 'white').get_rect(
                        center=((screen_width / 2), (screen_height / 2) + 210)))


if __name__ == '__main__':
    pygame.init()
    screen_width = 800
    screen_height = 600
    screen = pygame.display.set_mode((screen_width, screen_height))
    clock = pygame.time.Clock()

    ctr = CRT()
    game = Game()
    pause = Pause()
    menu = Menu()
    scoreboard = Scoreboard()
    scoreboard_save = Scoreboard_save()
    score = 0
    window = 0
    selected = 0

    ALIENLASER = pygame.USEREVENT + 1
    pygame.time.set_timer(ALIENLASER, 800)
    while True:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and window == 0:
                if event.key == pygame.K_DOWN:
                    if selected == 2:
                        selected = 0
                    else:
                        selected += 1
                if event.key == pygame.K_UP:
                    if selected == 0:
                        selected = 2
                    else:
                        selected -= 1
            if event.type == pygame.KEYDOWN:  # Z = potwierdz, X = "cofnij"
                if event.key == pygame.K_z and window == 0:  # menu -> any
                    if selected == 0:
                        score = 0
                        game.start_game(0)
                        window = 1  # menu -> gra
                    elif selected == 1:
                        window = 3  # menu -> scoreboard
                    elif selected == 2:
                        pygame.quit()
                        sys.exit()
                elif event.key == pygame.K_x and window == 1:  # gra -> pauza
                    window = 2
                elif event.key == pygame.K_x and window == 2:  # pauza -> gra
                    window = 1

                elif event.key == pygame.K_x and window == 3:  # scoreboard -> menu
                    window = 0

            if event.type == pygame.KEYDOWN and window == 4:
                if event.type == KEYDOWN:
                    if event.key == K_BACKSPACE:
                        if len(nickname) > 0:
                            nickname = nickname[:-1]
                    elif event.key == K_RETURN:
                        if nickname == '':
                            nickname = 'x'
                        scoreboard_save.save_score(score)
                    else:
                        if len(nickname)<8:
                            nickname += event.unicode


            if event.type == ALIENLASER and window == 1:
                game.alien_shoot()

        screen.fill((30, 30, 30))
        if window == 0:
            menu.draw(selected)
        elif window == 1:
            game.run()
        elif window == 2:
            pause.draw()
        elif window == 3:
            scoreboard.draw()
        elif window == 4:
            scoreboard_save.draw()
        ctr.draw()

        pygame.display.flip()
        clock.tick(60)
