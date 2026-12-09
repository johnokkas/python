import random
import sys
import pygame

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 600, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Dodger")
clock = pygame.time.Clock()

# Colors
BLACK = (15, 15, 25)
WHITE = (240, 240, 240)
CYAN = (0, 220, 255)
RED = (255, 75, 75)
GRAY = (120, 120, 140)

# Fonts
font = pygame.font.SysFont("consolas", 28)
big_font = pygame.font.SysFont("consolas", 54, bold=True)


def reset_game():
  player = pygame.Rect(WIDTH // 2 - 20, HEIGHT - 70, 40, 40)
  enemies = []
  score = 0
  return player, enemies, score


def draw_text(text, font_obj, color, x, y, center=False):
  surface = font_obj.render(text, True, color)
  rect = surface.get_rect()
  if center:
    rect.center = (x, y)
  else:
    rect.topleft = (x, y)
  screen.blit(surface, rect)


def main():
  player, enemies, score = reset_game()
  player_speed = 7
  game_over = False

  # Decorative background stars
  stars = [
      (random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(50)
  ]

  while True:
    # 1. Event Handling
    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      if game_over and event.type == pygame.KEYDOWN:
        if event.key == pygame.K_r:
          player, enemies, score = reset_game()
          game_over = False

    # 2. Game Logic
    if not game_over:
      keys = pygame.key.get_pressed()
      if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player.left > 0:
        player.x -= player_speed
      if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player.right < WIDTH:
        player.x += player_speed

      # Spawn enemies (spawn rate scales slightly with score)
      spawn_chance = min(0.03 + (score * 0.0005), 0.12)
      if random.random() < spawn_chance:
        size = random.randint(25, 55)
        x_pos = random.randint(0, WIDTH - size)
        enemies.append(pygame.Rect(x_pos, -size, size, size))

      # Move enemies & check collisions
      enemy_speed = 5 + (score * 0.1)
      for enemy in enemies[:]:
        enemy.y += enemy_speed
        if enemy.colliderect(player):
          game_over = True
        elif enemy.top > HEIGHT:
          enemies.remove(enemy)
          score += 1

    # 3. Rendering
    screen.fill(BLACK)

    # Draw stars
    for star in stars:
      pygame.draw.circle(screen, GRAY, star, 2)

    # Draw player (as a triangle spaceship)
    ship_points = [
        (player.centerx, player.top),
        (player.left, player.bottom),
        (player.right, player.bottom),
    ]
    pygame.draw.polygon(screen, CYAN, ship_points)

    # Draw enemies
    for enemy in enemies:
      pygame.draw.rect(screen, RED, enemy, border_radius=6)

    # Draw UI
    draw_text(f"Score: {score}", font, WHITE, 15, 15)

    if game_over:
      # Semi-transparent overlay
      overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
      overlay.fill((0, 0, 0, 160))
      screen.blit(overlay, (0, 0))

      draw_text("GAME OVER", big_font, RED, WIDTH // 2, HEIGHT // 2 - 40, True)
      draw_text(
          f"Final Score: {score}", font, WHITE, WIDTH // 2, HEIGHT // 2 + 15, True
      )
      draw_text(
          "Press 'R' to Restart", font, CYAN, WIDTH // 2, HEIGHT // 2 + 60, True
      )

    pygame.display.flip()
    clock.tick(60)


if __name__ == "__main__":
  main()