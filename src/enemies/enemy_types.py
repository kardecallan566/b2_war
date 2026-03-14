import pygame
import random
import math
from src.enemies.enemy import Enemy

class BasicEnemy(Enemy):
    """The standard enemy that moves straight down."""
    def __init__(self, image):
        super().__init__(image)
        self.speedy = random.randrange(2, 6)

class ZigzagEnemy(Enemy):
    """An enemy that moves in a zigzag pattern."""
    def __init__(self, image):
        super().__init__(image)
        self.speedy = random.randrange(2, 4)
        self.speedx = random.randrange(3, 6) * random.choice([-1, 1])
        self.zigzag_amplitude = random.randrange(50, 150)
        self.center_x = self.rect.centerx

    def update(self):
        # Vertical movement
        self.rect.y += self.speedy

        # Horizontal zigzag movement
        self.rect.centerx = self.center_x + math.sin(self.rect.y * 0.05) * self.zigzag_amplitude

        # Respawn if it goes off-screen
        if self.rect.top > 610:
            super().reset()

class FastEnemy(Enemy):
    """A faster enemy that moves straight down."""
    def __init__(self, image):
        super().__init__(image)
        # Higher speed range
        self.speedy = random.randrange(7, 12)
