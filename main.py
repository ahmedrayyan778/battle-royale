import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Battle Royale")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Clock
clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("arial", 28)

# Player class
class Player:
    def __init__(self, x, y, color, is_bot=False):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.color = color
        self.speed = 5
        self.health = 100
        self.is_bot = is_bot
        self.direction = random.choice([(1,0), (-1,0), (0,1), (0,-1)])
        self.shoot_delay = 0

    def move(self, keys=None):
        if self.is_bot:
            # Simple AI movement
            if random.randint(0, 50) == 0:
                self.direction = random.choice([(1,0), (-1,0), (0,1), (0,-1)])
            self.rect.x += self.direction[0] * self.speed
            self.rect.y += self.direction[1] * self.speed
        else:
            if keys[pygame.K_LEFT] and self.rect.left > 0:
                self.rect.x -= self.speed
            if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
                self.rect.x += self.speed
            if keys[pygame.K_UP] and self.rect.top > 0:
                self.rect.y -= self.speed
            if keys[pygame.K_DOWN] and self.rect.bottom < HEIGHT:
                self.rect.y += self.speed

    def shoot(self, bullets):
        if self.shoot_delay == 0:
            bullet = pygame.Rect(self.rect.centerx-5, self.rect.y, 10, 10)
            bullets.append((bullet, self))
            self.shoot_delay = 20

    def update(self):
        if self.shoot_delay > 0:
            self.shoot_delay -= 1

    def draw(self):
        pygame.draw.rect(SCREEN, self.color, self.rect)
        # Draw health bar
        pygame.draw.rect(SCREEN, RED, (self.rect.x, self.rect.y-10, 30, 5))
        pygame.draw.rect(SCREEN, GREEN, (self.rect.x, self.rect.y-10, int(30*(self.health/100)), 5))

# Safe zone
safe_zone_radius = 300
safe_zone_center = (WIDTH//2, HEIGHT//2)
safe_zone_shrink_rate = 0.05

# Game objects
player = Player(WIDTH//2, HEIGHT-60, BLUE)
bots = [Player(random.randint(50, WIDTH-50), random.randint(50, HEIGHT-200), RED, True) for _ in range(5)]
all_players = [player] + bots
bullets = []

# Game state
running = True
game_over = False

while running:
    clock.tick(60)
    SCREEN.fill(BLACK)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                player.shoot(bullets)
            if event.key == pygame.K_RETURN and game_over:
                # Restart game
                bots = [Player(random.randint(50, WIDTH-50), random.randint(50, HEIGHT-200), RED, True) for _ in range(5)]
                player = Player(WIDTH//2, HEIGHT-60, BLUE)
                all_players = [player] + bots
                bullets.clear()
                safe_zone_radius = 300
                game_over = False

    if not game_over:
        keys = pygame.key.get_pressed()

        # Shrink safe zone
        safe_zone_radius -= safe_zone_shrink_rate
        pygame.draw.circle(SCREEN, (50, 50, 50), safe_zone_center, int(safe_zone_radius), 2)

        # Update players
        for p in all_players[:]:
            p.move(keys if not p.is_bot else None)
            p.update()

            # Bots auto shoot randomly
            if p.is_bot and random.randint(0, 50) == 0:
                p.shoot(bullets)

            # Damage outside safe zone
            dx = p.rect