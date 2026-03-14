import pygame

class UpgradeItem:
    """Represents a single upgrade option in the upgrade menu."""
    def __init__(self, name, x, y, width, height, font, initial_cost=50, cost_increase_factor=1.5):
        self.name = name
        self.rect = pygame.Rect(x, y, width, height)
        self.font = font
        self.level = 1
        self.cost = initial_cost
        self.cost_increase_factor = cost_increase_factor

        # Define a clickable button area for buying the upgrade
        self.button_rect = pygame.Rect(x + width - 100, y + 10, 80, 30)

    def draw(self, screen, coins):
        """Draws the upgrade item on the screen."""
        # Colors
        WHITE = (255, 255, 255)
        GOLD = (255, 215, 0)
        GRAY = (100, 100, 100)
        GREEN = (0, 255, 0)

        # Draw the main container (optional, for visual separation)
        pygame.draw.rect(screen, (20, 20, 60), self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)

        # Draw Upgrade Name and Level
        name_label = self.font.render(f"{self.name} (Lvl {self.level})", 1, WHITE)
        screen.blit(name_label, (self.rect.x + 15, self.rect.y + 15))

        # Draw Cost
        cost_label = self.font.render(f"Cost: {self.cost}", 1, GOLD)
        screen.blit(cost_label, (self.rect.x + 250, self.rect.y + 15))

        # Draw Buy Button
        can_afford = coins >= self.cost
        button_color = GREEN if can_afford else GRAY
        pygame.draw.rect(screen, button_color, self.button_rect, border_radius=5)
        
        button_text = self.font.render("BUY", 1, (0,0,0))
        screen.blit(button_text, (self.button_rect.centerx - button_text.get_width() / 2, self.button_rect.centery - button_text.get_height() / 2))

    def purchase(self):
        """Increases the level and cost of the upgrade."""
        self.level += 1
        self.cost = int(self.cost * self.cost_increase_factor)
        return True
