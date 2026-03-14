import pygame
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.original_image = image # Store original for rotations or scaling later
        self.reset()

    def reset(self):
        """Resets the enemy to a random position at the top of the screen.""" 
        self.rect.x = random.randrange(0, 770)
        self.rect.y = random.randrange(-150, -50)
        self.speedy = random.randrange(2, 9)

    def update(self):
        """Moves the enemy down and resets it if it goes off-screen."""
        self.rect.y += self.speedy
        if self.rect.top > 610:
            self.reset()
