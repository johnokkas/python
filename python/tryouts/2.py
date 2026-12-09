import random
import sys
import pygame

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 600, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")
clock = pygame.time.Clock()

# Colors
SPACE_BG = (12, 14, 26)
WHITE = (240, 240, 245)
CYAN = (0, 225, 255)
YELLOW = (255, 225, 70)
RED = (255, 80, 80)
ORANGE = (255, 145, 50)
STAR_COLOR = (120, 130, 160)

# Fonts
font = pygame.font.SysFont("consolas", 26)
big_font = pygame.font.SysFont("consolas", 52, bold=True)


def reset_game():
  player = pygame.Rect(WIDTH // 2 - 22, HEIGHT - 75, 44, 44)
  bullets = []
  enemies = []
  particles = []
  score = 0
  shoot_cooldown = 0
  return player, bullets, enemies, particles, score, shoot_cooldown


def spawn_explosion(particles, x, y, color, count=12):
  for _ in range(count):
    angle = random.uniform(0, 6.28318)
    speed = random.uniform(1.5, 5.5)
    particles.append({
        "x": x,
        "y": y,
        "vx": speed * pygame.math.Vector2(1, 0).rotate_rad(angle).x,
        "vy": speed * pygame.math.Vector2(1, 0).rotate_rad(angle).y,
        "life": random.randint(15, 28),
        "color": color,
    })


def draw_text(text, font_obj, color, x, y, center=False):
  surface = font_obj.render(text, True, color)
  rect = surface.get_rect()
  if center:
    rect.center = (x, y)
  else:
    rect.topleft = (x, y)
  screen.blit(surface, rect)


def main():
  player, bullets, enemies, particles, score, shoot_cooldown = reset_game()
  player_speed = 7
  bullet_speed = 11
  cooldown_frames = 12  # Lower = faster firing rate
  game_over = False

  # Scrolling starfield: [x, y, speed, radius]
  stars = [
      [
          random.randint(0, WIDTH),
          random.randint(0, HEIGHT),
          random.uniform(1.0, 3.5),
          random.choice([1, 2]),
      ]
      for _ in range(65)
  ]

  while True:
    # 1. Event Handling
    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
        player, bullets, enemies, particles, score, shoot_cooldown = reset_game()
        game_over = False

    # 2. Game Logic
    # Stars always drift for a lively background
    for star in stars:
      star[1] += star[2]
      if star[1] > HEIGHT:
        star[0] = random.randint(0, WIDTH)
        star[1] = 0

    if not game_over:
      keys = pygame.key.get_pressed()

      # Move left / right
      if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player.left > 0:
        player.x -= player_speed
      if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player.right < WIDTH:
        player.x += player_speed

      # Shoot lasers with Spacebar or Up/W
      if shoot_cooldown > 0:
        shoot_cooldown -= 1
      if (
          keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
      ) and shoot_cooldown == 0:
        bullet = pygame.Rect(player.centerx - 3, player.top - 14, 6, 14)
        bullets.append(bullet)
        shoot_cooldown = cooldown_frames

      # Update bullets
      for bullet in bullets[:]:
        bullet.y -= bullet_speed
        if bullet.bottom < 0:
          bullets.remove(bullet)

      # Spawn enemies (scales gently with score)
      spawn_chance = min(0.025 + (score * 0.0004), 0.11)
      if random.random() < spawn_chance:
        size = random.randint(28, 52)
        x_pos = random.randint(0, WIDTH - size)
        enemies.append(pygame.Rect(x_pos, -size, size, size))

      # Move enemies & check bullet/player collisions
      enemy_speed = 3.5 + min(score * 0.04, 6.0)
      for enemy in enemies[:]:
        enemy.y += enemy_speed

        # Check laser hit
        hit = False
        for bullet in bullets[:]:
          if enemy.colliderect(bullet):
            bullets.remove(bullet)
            spawn_explosion(
                particles, enemy.centerx, enemy.centery, ORANGE, count=14
            )
            enemies.remove(enemy)
            score += 10
            hit = True
            break
        if hit:
          continue

        # Check ship collision
        if enemy.colliderect(player):
          spawn_explosion(
              particles, player.centerx, player.centery, RED, count=24
          )
          game_over = True

        # Enemy slipped past bottom
        elif enemy.top > HEIGHT:
          enemies.remove(enemy)

    # Update explosion particles
    for p in particles[:]:
      p["x"] += p["vx"]
      p["y"] += p["vy"]
      p["life"] -= 1
      if p["life"] <= 0:
        particles.remove(p)

    # 3. Rendering
    screen.fill(SPACE_BG)

    for star in stars:
      pygame.draw.circle(
          screen, STAR_COLOR, (int(star[0]), int(star[1])), star[3]
      )

    # Draw bullets
    for bullet in bullets:
      pygame.draw.rect(screen, YELLOW, bullet, border_radius=3)

    # Draw enemies
    for enemy in enemies:
      pygame.draw.rect(screen, RED, enemy, border_radius=8)

    # Draw player ship (if still alive)
    if not game_over:
      ship_points = [
          (player.centerx, player.top),
          (player.left, player.bottom),
          (player.right, player.bottom),
      ]
      pygame.draw.polygon(screen, CYAN, ship_points)

    # Draw explosion particles
    for p in particles:
      pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), 3)

    # Draw HUD
    draw_text(f"Score: {score}", font, WHITE, 16, 14)
    draw_text("Move: A/D or Arrows | Shoot: Space", font, STAR_COLOR, 16, 44)

    if game_over:
      overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
      overlay.fill((0, 0, 0, 165))
      screen.blit(overlay, (0, 0))

      draw_text("GAME OVER", big_font, RED, WIDTH // 2, HEIGHT // 2 - 45, True)
      draw_text(
          f"Final Score: {score}", font, WHITE, WIDTH // 2, HEIGHT // 2 + 10, True
      )
      draw_text(
          "Press 'R' to Play Again", font, CYAN, WIDTH // 2, HEIGHT // 2 + 55, True
      )

    pygame.display.flip()
    clock.tick(60)


if __name__ == "__main__":
  main()