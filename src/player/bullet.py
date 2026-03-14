import pygame

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, image, damage):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.centerx = x
        self.speedy = -12
        self.damage = damage # Add damage attribute

    def update(self):
        self.rect.y += self.speedy
        # Kill the bullet if it goes off the top of the screen
        if self.rect.bottom < 0:
            self.kill()
