
import pygame
import random
import os
import json

from .player.player import Player
from .enemies.enemy_types import BasicEnemy, ZigzagEnemy, FastEnemy
from .powerups.powerup import FireRateBoost
from .sound.sfx_manager import SFXManager
from .sound import sfx_generator
from .items.collectible import Collectible
from .ui.upgrade_item import UpgradeItem

class Game:
    # --- Game Constants ---
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    FPS = 60
    DEFAULT_SHOOT_DELAY = 500
    POWERUP_DURATION = 5000
    COMBO_TIMEOUT = 2000
    SAVE_FILE = "savegame.json"
    AD_DURATION = 3000 # 3 seconds for simulated ad
    AD_REWARD = 150

    # --- Colors ---
    BLUE = (30, 144, 255)
    WHITE = (255, 255, 255)
    YELLOW = (255, 255, 0)
    GOLD = (255, 215, 0)
    GREEN = (0, 255, 0)
    BLACK = (0, 0, 0)
    PURPLE = (128, 0, 128)

    def __init__(self):
        pygame.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("B2 War Mobile")
        self.clock = pygame.time.Clock()

        self.assets_path = os.path.join(os.path.dirname(__file__), '..', 'assets')
        self.sfx_path = os.path.join(self.assets_path, 'sfx')

        # --- Game State ---
        self.game_state = "PLAYING" # PLAYING, UPGRADE_MENU, WATCHING_AD
        self.running = True
        self.coins = 0
        self.gems = 0
        self.player_bullet_damage = 50
        self.player_fire_rate = self.DEFAULT_SHOOT_DELAY
        self.ad_start_time = 0

        self._load_assets()
        self._initialize_ui_elements()
        self._load_game()

        # --- Sprite Groups ---
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.collectibles = pygame.sprite.Group()
        
        self.player = None
        self._reset_game_session()

    def _initialize_ui_elements(self):
        self.upgrade_items = [
            UpgradeItem("Bullet Damage", self.SCREEN_WIDTH/2 - 250, 200, 500, 50, self.ui_font, initial_cost=50, cost_increase_factor=1.8),
            UpgradeItem("Fire Rate", self.SCREEN_WIDTH/2 - 250, 300, 500, 50, self.ui_font, initial_cost=100, cost_increase_factor=2.2)
        ]
        self.ad_button_rect = pygame.Rect(self.SCREEN_WIDTH/2 - 250, 400, 500, 50)

    def run(self):
        self.sfx_manager.play_music("background")
        while self.running:
            self.clock.tick(self.FPS)
            
            if self.game_state == "PLAYING":
                self._handle_events()
                self._update()
                self._draw()
            elif self.game_state == "UPGRADE_MENU":
                self._handle_upgrade_events()
                self._draw_upgrade_menu()
            elif self.game_state == "WATCHING_AD":
                self._handle_ad_events()
                self._draw_ad_screen()
        
        self._save_game()
        pygame.quit()

    def _reset_game_session(self):
        self.all_sprites.empty(); self.enemies.empty(); self.bullets.empty(); self.powerups.empty(); self.collectibles.empty()
        self.player = Player(self.SCREEN_WIDTH, self.player_img, self.bullet_img)
        self.player.bullet_damage = self.player_bullet_damage
        self.all_sprites.add(self.player)
        self.score = 0; self.combo_multiplier = 1; self.last_kill_time = 0
        self.shoot_delay = self.player_fire_rate
        self.last_shot_time = pygame.time.get_ticks()
        for _ in range(10): self._spawn_enemy()
        self.game_state = "PLAYING"

    def _create_emoji_surface(self, emoji, font_size, scale):
        try: font = pygame.font.SysFont("Segoe UI Emoji", font_size)
        except pygame.error: font = pygame.font.SysFont(None, font_size)
        surface = font.render(emoji, True, self.WHITE).convert_alpha()
        return pygame.transform.smoothscale(surface, scale)

    def _load_assets(self):
        self.score_font = pygame.font.SysFont("monospace", 35)
        self.combo_font = pygame.font.SysFont("monospace", 28)
        self.ui_font = pygame.font.SysFont("monospace", 22)
        self.upgrade_font = pygame.font.SysFont("monospace", 30)
        self.player_img = self._create_emoji_surface("✈️", 60, (50, 40))
        self.enemy_img = self._create_emoji_surface("💣", 60, (50, 50))
        self.bullet_img = self._create_emoji_surface("💧", 40, (10, 25))
        self.powerup_firerate_img = self._create_emoji_surface("🔥", 40, (30, 30))
        self.coin_img = self._create_emoji_surface("💰", 40, (30, 30))
        self.gem_img = self._create_emoji_surface("💎", 40, (30, 30))
        self.sfx_manager = SFXManager()
        self.sfx_manager.add_sound("shoot", sfx_generator.generate_shoot_sound())
        self.sfx_manager.add_sound("explosion", sfx_generator.generate_explosion_sound())
        self.sfx_manager.add_sound("powerup", sfx_generator.generate_powerup_sound())
        self.sfx_manager.add_sound("coin", sfx_generator.generate_coin_sound())
        try: self.sfx_manager.load_music("background", os.path.join(self.sfx_path, "background.mp3"))
        except pygame.error as e: print(f"Warning: Could not load background music: {e}")

    def _spawn_enemy(self):
        enemy = random.choice([BasicEnemy, ZigzagEnemy, FastEnemy])(self.enemy_img)
        self.all_sprites.add(enemy); self.enemies.add(enemy)
    
    def _spawn_collectible(self, position):
        collectible = None
        if random.random() < 0.05: collectible = Collectible(position, self.gem_img, 'gem', value=1)
        elif random.random() < 0.8: collectible = Collectible(position, self.coin_img, 'coin', value=random.randint(1, 3) * self.combo_multiplier)
        if collectible: self.all_sprites.add(collectible); self.collectibles.add(collectible)

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.running = False

    def _update(self):
        now = pygame.time.get_ticks()
        if self.combo_multiplier > 1 and now - self.last_kill_time > self.COMBO_TIMEOUT: self.combo_multiplier = 1
        if self.powerup_end_time and now > self.powerup_end_time: self.shoot_delay = self.player_fire_rate; self.powerup_end_time = 0
        if now - self.last_shot_time > self.shoot_delay: self.last_shot_time = now; bullet = self.player.shoot(); self.all_sprites.add(bullet); self.bullets.add(bullet); self.sfx_manager.play_sound("shoot")
        self.all_sprites.update()
        self._check_collisions(now)

    def _check_collisions(self, now):
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, False, True)
        for enemy, bullets_that_hit in hits.items():
            for bullet in bullets_that_hit: enemy.take_damage(bullet.damage)
            if enemy.health <= 0: self.last_kill_time = now; self.score += 10 * self.combo_multiplier; self.combo_multiplier += 1; self._spawn_enemy(); self.sfx_manager.play_sound("explosion"); self.screen_shake = 15; self._spawn_collectible(enemy.rect.center); enemy.kill();
        hits = pygame.sprite.spritecollide(self.player, self.collectibles, True)
        for hit in hits: 
            if hit.type == 'coin': self.coins += hit.value
            elif hit.type == 'gem': self.gems += hit.value
            self.sfx_manager.play_sound("coin")
        if pygame.sprite.spritecollide(self.player, self.enemies, False): self.game_state = "UPGRADE_MENU"

    def _draw(self):
        render_offset = [0, 0]
        if self.screen_shake > 0: self.screen_shake -= 1; render_offset = [random.randint(0, 8) - 4, random.randint(0, 8) - 4]
        self.screen.fill(self.BLUE)
        for sprite in self.all_sprites: self.screen.blit(sprite.image, sprite.rect.move(render_offset))
        score_label = self.score_font.render(f"Score: {self.score}", 1, self.WHITE); self.screen.blit(score_label, (10, 10))
        if self.combo_multiplier > 1: combo_label = self.combo_font.render(f"{self.combo_multiplier}x COMBO!", 1, self.YELLOW); self.screen.blit(combo_label, (10, 50))
        coin_label = self.ui_font.render(f"Coins: {self.coins}", 1, self.GOLD); self.screen.blit(coin_label, (self.SCREEN_WIDTH - 150, 10))
        gem_label = self.ui_font.render(f"Gems: {self.gems}", 1, self.GREEN); self.screen.blit(gem_label, (self.SCREEN_WIDTH - 150, 40))
        pygame.display.flip()

    def _save_game(self):
        data = { 'coins': self.coins, 'gems': self.gems, 'player_bullet_damage': self.player_bullet_damage, 'player_fire_rate': self.player_fire_rate, 'upgrades': {item.name: {'level': item.level, 'cost': item.cost} for item in self.upgrade_items} }
        with open(self.SAVE_FILE, 'w') as f: json.dump(data, f, indent=4)

    def _load_game(self):
        try:
            with open(self.SAVE_FILE, 'r') as f: data = json.load(f)
            self.coins = data.get('coins', 0); self.gems = data.get('gems', 0)
            self.player_bullet_damage = data.get('player_bullet_damage', 50)
            self.player_fire_rate = data.get('player_fire_rate', self.DEFAULT_SHOOT_DELAY)
            saved_upgrades = data.get('upgrades', {})
            for item in self.upgrade_items: 
                if item.name in saved_upgrades: item_data = saved_upgrades[item.name]; item.level = item_data.get('level', 1); item.cost = item_data.get('cost', item.cost)
        except (FileNotFoundError, json.JSONDecodeError): pass

    def _handle_upgrade_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE: self._reset_game_session()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.ad_button_rect.collidepoint(event.pos):
                    self.game_state = "WATCHING_AD"
                    self.ad_start_time = pygame.time.get_ticks()
                for item in self.upgrade_items:
                    if item.button_rect.collidepoint(event.pos) and self.coins >= item.cost:
                        self.coins -= item.cost; item.purchase(); self._apply_upgrade(item.name); self._save_game()

    def _apply_upgrade(self, name):
        if name == "Bullet Damage": self.player_bullet_damage += 25
        elif name == "Fire Rate": self.player_fire_rate = max(100, self.player_fire_rate * 0.85)

    def _draw_upgrade_menu(self):
        self.screen.fill(self.BLACK)
        title_label = self.score_font.render("UPGRADES", 1, self.WHITE); self.screen.blit(title_label, (self.SCREEN_WIDTH/2 - title_label.get_width()/2, 100))
        coin_label = self.ui_font.render(f"Coins: {self.coins}", 1, self.GOLD); self.screen.blit(coin_label, (self.SCREEN_WIDTH - 150, 10))
        gem_label = self.ui_font.render(f"Gems: {self.gems}", 1, self.GREEN); self.screen.blit(gem_label, (self.SCREEN_WIDTH - 150, 40))
        for item in self.upgrade_items: item.draw(self.screen, self.coins)
        pygame.draw.rect(self.screen, self.PURPLE, self.ad_button_rect, border_radius=10)
        ad_text = self.upgrade_font.render(f"Watch Ad for {self.AD_REWARD} Coins", 1, self.WHITE); self.screen.blit(ad_text, (self.ad_button_rect.centerx - ad_text.get_width() / 2, self.ad_button_rect.centery - ad_text.get_height() / 2))
        restart_label = self.upgrade_font.render("Press SPACE to Play Again", 1, self.WHITE); self.screen.blit(restart_label, (self.SCREEN_WIDTH/2 - restart_label.get_width()/2, 500))
        pygame.display.flip()

    def _handle_ad_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.running = False
        if pygame.time.get_ticks() - self.ad_start_time > self.AD_DURATION:
            self.coins += self.AD_REWARD
            self._save_game()
            self.game_state = "UPGRADE_MENU"

    def _draw_ad_screen(self):
        self.screen.fill(self.BLACK)
        ad_text = self.upgrade_font.render("Simulating an awesome ad...", 1, self.WHITE)
        self.screen.blit(ad_text, (self.SCREEN_WIDTH/2 - ad_text.get_width()/2, self.SCREEN_HEIGHT/2 - ad_text.get_height()/2))
        pygame.display.flip()
