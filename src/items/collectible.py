import pygame
import random

class Collectible(pygame.sprite.Sprite):
    """Um item colecionável que cai na tela, como moedas ou gemas."""
    def __init__(self, center_pos, image, type, value=1):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.center = center_pos
        self.type = type # 'coin' or 'gem'
        self.value = value

        # Uma pequena força inicial para espalhar os itens
        self.speedy = random.uniform(1.5, 3.5)
        self.speedx = random.uniform(-2, 2)
        self.creation_time = pygame.time.get_ticks()

    def update(self):
        """Move o colecionável para baixo e o remove se sair da tela."""
        self.rect.y += self.speedy
        self.rect.x += self.speedx

        # Para de mover horizontalmente após um curto período
        if pygame.time.get_ticks() - self.creation_time > 250:
            self.speedx = 0

        if self.rect.top > 600: # SCREEN_HEIGHT
            self.kill()
