from pygame import *
from random import randint
from settings import *

class Bird:
    def __init__(self, image=None):
        self.rect = Rect(150, H // 2, 50, 50)
        self.velocity = 0
        self.is_hit = False
        self.image = image

    def jump(self):
        self.velocity += JUMP_FORCE

    def update(self):
        self.velocity += GRAVITY
        self.rect.y += int(self.velocity)

        self.is_hit = False