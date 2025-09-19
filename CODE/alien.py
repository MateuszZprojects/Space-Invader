import pygame

class Alien(pygame.sprite.Sprite):
    def __init__(self, color, x, y):
        super().__init__()
        self.timer=25
        self.file_path = '../graphics/' + color + '2.png'
        self.image = pygame.image.load(self.file_path).convert_alpha()
        self.rect = self.image.get_rect(topleft = (x,y))

        if color == 'red': self.value = 100
        elif color == 'green': self.value = 200
        else: self.value = 300

    def update(self, direction):
        if '2' in self.file_path and self.timer==0:
            self.file_path = self.file_path.replace("2","1")
            self.image = pygame.image.load(self.file_path).convert_alpha()
            self.timer=25
        elif '1' in self.file_path and self.timer==0:
           self.file_path = self.file_path.replace('1', '2')
           self.image = pygame.image.load(self.file_path).convert_alpha()
           self.timer = 25
        self.timer-=1
        self.rect.x += direction

class Extra(pygame.sprite.Sprite):
    def __init__(self, side, screen_width):
        super().__init__()
        self.image = pygame.image.load('../graphics/extra.png ').convert_alpha()

        if side == 'right':
            x = screen_width + 50
            self.speed = -3
        else:
            x = -50
            self.speed = 3
        self.rect = self.image.get_rect(topleft = (x,80))
    def update(self):
        self.rect.x +=self.speed