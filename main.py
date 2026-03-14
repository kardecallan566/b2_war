
import pygame
import random
import os
from src.player.player import Player
from src.enemies.enemy_types import BasicEnemy, ZigzagEnemy, FastEnemy
from src.player.bullet import Bullet
from src.powerups.powerup import FireRateBoost
from src.sound.sfx_manager import SFXManager
from src.sound import sfx_generator # Import the new generator

# --- Game Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
DEFAULT_SHOOT_DELAY = 500 # milliseconds
POWERUP_DURATION = 5000 # 5 seconds in milliseconds

# --- Colors ---
BLUE = (30, 144, 255)
WHITE = (255, 255, 255)

# --- Asset Paths ---
assets_path = os.path.join(os.path.dirname(__file__), 'assets')
img_path = os.path.join(assets_path, 'images')
sfx_path = os.path.join(assets_path, 'sfx')


# --- Game Initialization ---
pygame.init()
pygame.font.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("B2 War Mobile")
clock = pygame.time.Clock()
score_font = pygame.font.SysFont("monospace", 35)

# --- Sound Manager ---
sfx_manager = SFXManager()

# --- Load Graphics ---
try:
    player_img = pygame.image.load(os.path.join(img_path, "player.png")).convert_alpha()
    enemy_img = pygame.image.load(os.path.join(img_path, "enemy.png")).convert_alpha()
    bullet_img = pygame.image.load(os.path.join(img_path, "bullet.png")).convert_alpha()
    powerup_firerate_img = pygame.image.load(os.path.join(img_path, "powerup_firerate.png")).convert_alpha()

    player_img = pygame.transform.scale(player_img, (50, 40))
    enemy_img = pygame.transform.scale(enemy_img, (50, 50))
    bullet_img = pygame.transform.scale(bullet_img, (10, 25))
    powerup_firerate_img = pygame.transform.scale(powerup_firerate_img, (30, 30))
except pygame.error as e:
    print(f"Error loading images: {e}")
    print("Please ensure assets/images contains: player.png, enemy.png, bullet.png, powerup_firerate.png")
    pygame.quit()
    exit()

# --- Generate and Load Sounds ---
# Using the new generator for SFX
sfx_manager.add_sound("shoot", sfx_generator.generate_shoot_sound())
sfx_manager.add_sound("explosion", sfx_generator.generate_explosion_sound())
sfx_manager.add_sound("powerup", sfx_generator.generate_powerup_sound())

# Still loading music from file
try:
    sfx_manager.load_music("background", os.path.join(sfx_path, "background.mp3"))
except pygame.error as e:
    print(f"Could not load background music: {e}")
    print("Consider adding a background.mp3 to the assets/sfx folder.")


# --- Sprite Groups ---
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
powerups = pygame.sprite.Group()

# --- Game Objects ---
player = Player(SCREEN_WIDTH, player_img, bullet_img)
all_sprites.add(player)

def spawn_enemy():
    enemy_type = random.choice([BasicEnemy, ZigzagEnemy, FastEnemy])
    enemy = enemy_type(enemy_img)
    all_sprites.add(enemy)
    enemies.add(enemy)

for _ in range(10):
    spawn_enemy()

# --- Game State ---
score = 0
running = True
last_shot_time = pygame.time.get_ticks()
shoot_delay = DEFAULT_SHOOT_DELAY
powerup_end_time = 0

# --- Start Music ---
sfx_manager.play_music("background")

# --- Game Loop ---
while running:
    clock.tick(FPS)
    now = pygame.time.get_ticks()

    # --- Event Handling ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- Power-up Timeout Check ---
    if powerup_end_time and now > powerup_end_time:
        shoot_delay = DEFAULT_SHOOT_DELAY # Revert to normal fire rate
        powerup_end_time = 0 # Reset timer

    # --- Automatic Actions ---
    if now - last_shot_time > shoot_delay:
        last_shot_time = now
        bullet = player.shoot()
        all_sprites.add(bullet)
        bullets.add(bullet)
        sfx_manager.play_sound("shoot")

    # --- Update ---
    all_sprites.update()

    # --- Collision Detection ---
    # Bullet-Enemy
    hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
    for hit in hits:
        score += 10
        spawn_enemy()
        sfx_manager.play_sound("explosion")
        # Chance to drop a power-up
        if random.random() > 0.9: # 10% chance
            powerup = FireRateBoost(hit.rect.center, powerup_firerate_img)
            all_sprites.add(powerup)
            powerups.add(powerup)

    # Player-Powerup
    hits = pygame.sprite.spritecollide(player, powerups, True)
    for hit in hits:
        sfx_manager.play_sound("powerup")
        if isinstance(hit, FireRateBoost):
            shoot_delay = DEFAULT_SHOOT_DELAY / 2 # Double the fire rate
            powerup_end_time = now + POWERUP_DURATION # Set timer

    # Player-Enemy (Game Over)
    if pygame.sprite.spritecollide(player, enemies, False):
        running = False

    # --- Drawing ---
    screen.fill(BLUE)
    all_sprites.draw(screen)

    # Score
    score_label = score_font.render(f"Score: {score}", 1, WHITE)
    screen.blit(score_label, (10, 10))

    pygame.display.flip()

# --- End of Game ---
pygame.quit()
