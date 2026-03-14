import pygame
from src.player.bullet import Bullet
import math

class Player(pygame.sprite.Sprite):
    def __init__(self, screen_width, image, bullet_image):
        super().__init__()
        self.screen_width = screen_width
        self.image = image # Assign the player image
        self.bullet_image = bullet_image # Store the bullet image
        self.rect = self.image.get_rect()
        self.rect.centerx = self.screen_width / 2
        self.rect.bottom = 550

        # --- Upgradeable Attributes ---
        self.movement_speed = 1
        self.movement_range_multiplier = 1.0
        self.bullet_damage = 50 # Base damage for bullets

        # Internal state for movement
        self._angle = 0

    def update(self):
        """Handles the automatic side-to-side movement."""
        movement_range = (self.screen_width - self.rect.width) * self.movement_range_multiplier
        self.rect.centerx = (self.screen_width / 2) + math.sin(self._angle) * (movement_range / 2)
        self._angle += 0.02 * self.movement_speed

    def shoot(self):
        """Creates and returns a bullet instance with the player's damage."""
        return Bullet(self.rect.centerx, self.rect.top, self.bullet_image, self.bullet_damage)
