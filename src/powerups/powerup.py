import pygame
import random

class Powerup(pygame.sprite.Sprite):
    def __init__(self, center, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.speedy = 3

    def update(self):
        """Move the power-up down the screen."""
        self.rect.y += self.speedy
        # Kill if it moves off the bottom of the screen
        if self.rect.top > 600:
            self.kill()

class FireRateBoost(Powerup):
    def __init__(self, center, image):
        super().__init__(center, image)
        self.type = 'fire_rate_boost'
