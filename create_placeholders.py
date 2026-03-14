import pygame
import os

# --- Configuration ---
IMG_WIDTH = 64
IMG_HEIGHT = 64
ASSETS_DIR = 'assets'
IMAGES_DIR = os.path.join(ASSETS_DIR, 'images')

# Colors based on GDD palette ideas
COLOR_DOMINANT = (30, 144, 255) # Blue
COLOR_SECONDARY = (100, 100, 110) # Metallic Gray
COLOR_ACCENT = (255, 165, 0) # Orange-Neon
COLOR_RED = (200, 0, 0)
COLOR_GREEN = (0, 200, 50)
TRANSPARENT = (0, 0, 0, 0)

# --- Helper Function ---
def create_image(filename, drawing_func):
    """Creates a Pygame surface, runs a drawing function on it, and saves it."""
    # Create a surface with a transparent background
    image = pygame.Surface((IMG_WIDTH, IMG_HEIGHT), pygame.SRCALPHA)
    image.fill(TRANSPARENT)

    # Execute the specific drawing instructions
    drawing_func(image)

    # Save the image
    filepath = os.path.join(IMAGES_DIR, filename)
    pygame.image.save(image, filepath)
    print(f"Successfully created '{filepath}'")

# --- Drawing Functions ---
def draw_player(surface):
    """Draws a simple player ship (upward-pointing triangle)."""
    points = [(IMG_WIDTH / 2, 10), (10, IMG_HEIGHT - 10), (IMG_WIDTH - 10, IMG_HEIGHT - 10)]
    pygame.draw.polygon(surface, COLOR_SECONDARY, points)

def draw_enemy(surface):
    """Draws a simple enemy ship (downward-pointing triangle)."""
    points = [(IMG_WIDTH / 2, IMG_HEIGHT - 10), (10, 10), (IMG_WIDTH - 10, 10)]
    pygame.draw.polygon(surface, COLOR_RED, points)

def draw_bullet(surface):
    """Draws a simple bullet (a small, accent-colored rectangle)."""
    rect = pygame.Rect(IMG_WIDTH/2 - 5, 10, 10, 30)
    pygame.draw.rect(surface, COLOR_ACCENT, rect, border_radius=5)

def draw_powerup(surface):
    """Draws a simple power-up icon (a green circle with a '+' sign)."""
    center = (IMG_WIDTH / 2, IMG_HEIGHT / 2)
    pygame.draw.circle(surface, COLOR_GREEN, center, 25)
    # Draw a white '+' sign
    pygame.draw.line(surface, (255, 255, 255), (center[0], center[1] - 15), (center[0], center[1] + 15), 5)
    pygame.draw.line(surface, (255, 255, 255), (center[0] - 15, center[1]), (center[0] + 15, center[1]), 5)


# --- Main Execution ---
if __name__ == "__main__":
    print("Generating placeholder images...")

    # Ensure the target directory exists
    if not os.path.exists(IMAGES_DIR):
        os.makedirs(IMAGES_DIR)
        print(f"Created directory: '{IMAGES_DIR}'")

    # Initialize pygame to use its drawing functions
    pygame.init()

    # Create each image
    create_image("player.png", draw_player)
    create_image("enemy.png", draw_enemy)
    create_image("bullet.png", draw_bullet)
    create_image("powerup_firerate.png", draw_powerup)

    # Quit pygame
    pygame.quit()

    print("\nPlaceholder images created successfully!")
    print(f"You can now run 'main.py' to start the game.")
