import random
import sys
import pygame

# Initialize Pygame
pygame.init()

# Screen & World Settings
SCREEN_W, SCREEN_H = 800, 600
WORLD_W, WORLD_H = 2400, 2400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Tiny Open World")
clock = pygame.time.Clock()

# Colors
GRASS_LIGHT = (98, 178, 92)
GRASS_DARK = (86, 162, 81)
PATH_COLOR = (212, 191, 142)
WATER_COLOR = (68, 152, 224)
WATER_EDGE = (115, 185, 240)
TREE_TRUNK = (110, 74, 48)
TREE_LEAVES = (45, 118, 62)
TREE_HIGHLIGHT = (65, 145, 78)
ROCK_COLOR = (135, 142, 150)
ROCK_SHADOW = (100, 106, 114)
PLAYER_BODY = (235, 85, 85)
PLAYER_HAT = (245, 215, 95)
CRITTER_COLOR = (250, 245, 235)
UI_BG = (20, 25, 30, 175)
WHITE = (245, 245, 245)

font = pygame.font.SysFont("consolas", 18)


def generate_world():
  random.seed(42)  # Consistent map layout every run

  # Dirt paths crossing the map
  paths = [
      pygame.Rect(0, WORLD_H // 2 - 45, WORLD_W, 90),
      pygame.Rect(WORLD_W // 2 - 45, 0, 90, WORLD_H),
      pygame.Rect(400, 400, 900, 70),
      pygame.Rect(1230, 400, 70, 800),
  ]

  # Ponds (solid obstacles you walk around)
  ponds = [
      pygame.Rect(520, 650, 260, 190),
      pygame.Rect(1650, 500, 320, 240),
      pygame.Rect(700, 1650, 380, 260),
      pygame.Rect(1750, 1700, 240, 220),
  ]

  # Decorative grass tufts
  tufts = [
      (random.randint(20, WORLD_W - 20), random.randint(20, WORLD_H - 20))
      for _ in range(350)
  ]

  # Solid obstacles: trees & rocks
  obstacles = []
  trees = []
  rocks = []

  spawn_safe_zone = pygame.Rect(
      WORLD_W // 2 - 140, WORLD_H // 2 - 140, 280, 280
  )

  # Place trees
  for _ in range(140):
    x = random.randint(60, WORLD_W - 60)
    y = random.randint(60, WORLD_H - 60)
    trunk_rect = pygame.Rect(x - 14, y - 10, 28, 22)

    if trunk_rect.colliderect(spawn_safe_zone):
      continue
    if any(trunk_rect.colliderect(p) for p in paths):
      continue
    if any(trunk_rect.colliderect(pond.inflate(40, 40)) for pond in ponds):
      continue
    if any(trunk_rect.colliderect(obs.inflate(30, 30)) for obs in obstacles):
      continue

    obstacles.append(trunk_rect)
    trees.append((x, y))

  # Place rocks
  for _ in range(60):
    x = random.randint(50, WORLD_W - 50)
    y = random.randint(50, WORLD_H - 50)
    w, h = random.randint(32, 54), random.randint(24, 40)
    rock_rect = pygame.Rect(x - w // 2, y - h // 2, w, h)

    if rock_rect.colliderect(spawn_safe_zone):
      continue
    if any(rock_rect.colliderect(p) for p in paths):
      continue
    if any(rock_rect.colliderect(pond.inflate(25, 25)) for pond in ponds):
      continue
    if any(rock_rect.colliderect(obs.inflate(20, 20)) for obs in obstacles):
      continue

    obstacles.append(rock_rect)
    rocks.append(rock_rect)

  # Add ponds to solid collision list
  all_solids = obstacles + ponds

  # Friendly wandering critters (rabbits/sheep)
  critters = []
  for _ in range(18):
    cx = random.randint(200, WORLD_W - 200)
    cy = random.randint(200, WORLD_H - 200)
    critters.append({
        "rect": pygame.Rect(cx, cy, 20, 16),
        "vx": 0.0,
        "vy": 0.0,
        "timer": random.randint(30, 120),
    })

  return paths, ponds, tufts, trees, rocks, all_solids, critters


def move_with_collision(rect, dx, dy, solids):
  # Move X then resolve collisions
  rect.x += dx
  rect.x = max(0, min(WORLD_W - rect.width, rect.x))
  for solid in solids:
    if rect.colliderect(solid):
      if dx > 0:
        rect.right = solid.left
      elif dx < 0:
        rect.left = solid.right

  # Move Y then resolve collisions
  rect.y += dy
  rect.y = max(0, min(WORLD_H - rect.height, rect.y))
  for solid in solids:
    if rect.colliderect(solid):
      if dy > 0:
        rect.bottom = solid.top
      elif dy < 0:
        rect.top = solid.bottom


def main():
  paths, ponds, tufts, trees, rocks, solids, critters = generate_world()

  # Start player at the crossroads in the center of the world
  player = pygame.Rect(WORLD_W // 2 - 16, WORLD_H // 2 - 16, 32, 32)
  player_speed = 4.5
  facing = "down"

  while True:
    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

    # 1. Player Input & Movement
    keys = pygame.key.get_pressed()
    dx, dy = 0.0, 0.0

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
      dx -= 1
      facing = "left"
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
      dx += 1
      facing = "right"
    if keys[pygame.K_UP] or keys[pygame.K_w]:
      dy -= 1
      facing = "up"
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
      dy += 1
      facing = "down"

    # Normalize diagonal speed so moving diagonally isn't faster
    if dx != 0 and dy != 0:
      dx *= 0.7071
      dy *= 0.7071

    move_with_collision(
        player, round(dx * player_speed), round(dy * player_speed), solids
    )

    # 2. Update Wandering Critters
    for c in critters:
      c["timer"] -= 1
      if c["timer"] <= 0:
        c["timer"] = random.randint(50, 160)
        if random.random() < 0.45:
          c["vx"], c["vy"] = 0.0, 0.0
        else:
          angle = random.uniform(0, 6.28318)
          c["vx"] = 1.4 * pygame.math.Vector2(1, 0).rotate_rad(angle).x
          c["vy"] = 1.4 * pygame.math.Vector2(1, 0).rotate_rad(angle).y

      move_with_collision(c["rect"], round(c["vx"]), round(c["vy"]), solids)

    # 3. Camera Tracking (clamped to world edges)
    cam_x = max(0, min(WORLD_W - SCREEN_W, player.centerx - SCREEN_W // 2))
    cam_y = max(0, min(WORLD_H - SCREEN_H, player.centery - SCREEN_H // 2))

    # 4. Rendering
    screen.fill(GRASS_LIGHT)

    # Grass blades
    for tx, ty in tufts:
      if (
          cam_x - 10 <= tx <= cam_x + SCREEN_W + 10
          and cam_y - 10 <= ty <= cam_y + SCREEN_H + 10
      ):
        pygame.draw.line(
            screen,
            GRASS_DARK,
            (tx - cam_x, ty - cam_y),
            (tx - cam_x + 4, ty - cam_y - 6),
            2,
        )

    # Dirt paths
    for p in paths:
      screen_rect = p.move(-cam_x, -cam_y)
      if screen_rect.colliderect(screen.get_rect()):
        pygame.draw.rect(screen, PATH_COLOR, screen_rect, border_radius=12)

    # Ponds
    for pond in ponds:
      screen_rect = pond.move(-cam_x, -cam_y)
      if screen_rect.colliderect(screen.get_rect()):
        pygame.draw.ellipse(screen, WATER_EDGE, screen_rect.inflate(10, 10))
        pygame.draw.ellipse(screen, WATER_COLOR, screen_rect)

    # Rocks
    for rock in rocks:
      screen_rect = rock.move(-cam_x, -cam_y)
      if screen_rect.colliderect(screen.get_rect()):
        pygame.draw.ellipse(screen, ROCK_SHADOW, screen_rect.move(0, 4))
        pygame.draw.ellipse(screen, ROCK_COLOR, screen_rect)

    # Critters
    for c in critters:
      cr = c["rect"].move(-cam_x, -cam_y)
      if cr.colliderect(screen.get_rect()):
        pygame.draw.ellipse(screen, CRITTER_COLOR, cr)
        pygame.draw.circle(
            screen, (40, 40, 40), (cr.right - 5, cr.top + 6), 2
        )

    # Player
    pr = player.move(-cam_x, -cam_y)
    pygame.draw.ellipse(
        screen, (55, 110, 55), (pr.x + 2, pr.bottom - 8, pr.w - 4, 10)
    )
    pygame.draw.rect(screen, PLAYER_BODY, pr, border_radius=8)
    pygame.draw.rect(
        screen, PLAYER_HAT, (pr.x + 4, pr.y - 4, pr.w - 8, 10), border_radius=4
    )

    # Simple eye indicator for facing direction
    eye_offsets = {
        "down": [(10, 14), (22, 14)],
        "up": [(10, 8), (22, 8)],
        "left": [(7, 12), (14, 12)],
        "right": [(18, 12), (25, 12)],
    }
    for ex, ey in eye_offsets[facing]:
      pygame.draw.circle(screen, (25, 25, 30), (pr.x + ex, pr.y + ey), 2)

    # Trees (drawn after player so canopy overlaps cleanly)
    for tx, ty in trees:
      sx, sy = tx - cam_x, ty - cam_y
      if -60 <= sx <= SCREEN_W + 60 and -80 <= sy <= SCREEN_H + 60:
        pygame.draw.rect(
            screen, TREE_TRUNK, (sx - 8, sy - 14, 16, 26), border_radius=3
        )
        pygame.draw.circle(screen, TREE_LEAVES, (sx, sy - 32), 28)
        pygame.draw.circle(screen, TREE_HIGHLIGHT, (sx - 7, sy - 38), 16)

    # HUD: Coordinates & Minimap
    hud_box = pygame.Surface((230, 56), pygame.SRCALPHA)
    hud_box.fill(UI_BG)
    screen.blit(hud_box, (12, 12))
    screen.blit(font.render("WASD / Arrows to Walk", True, WHITE), (22, 18))
    screen.blit(
        font.render(
            f"Pos: ({player.centerx}, {player.centery})", True, PLAYER_HAT
        ),
        (22, 40),
    )

    # Corner Minimap
    mm_size = 120
    mm_x, mm_y = SCREEN_W - mm_size - 14, 14
    mm_surf = pygame.Surface((mm_size, mm_size), pygame.SRCALPHA)
    mm_surf.fill((35, 65, 35, 200))
    scale = mm_size / WORLD_W

    for p in paths:
      pygame.draw.rect(
          mm_surf,
          PATH_COLOR,
          (p.x * scale, p.y * scale, max(2, p.w * scale), max(2, p.h * scale)),
      )
    for pond in ponds:
      pygame.draw.ellipse(
          mm_surf,
          WATER_COLOR,
          (pond.x * scale, pond.y * scale, pond.w * scale, pond.h * scale),
      )
    pygame.draw.circle(
        mm_surf,
        PLAYER_HAT,
        (int(player.centerx * scale), int(player.centery * scale)),
        3,
    )
    pygame.draw.rect(mm_surf, WHITE, (0, 0, mm_size, mm_size), 2)
    screen.blit(mm_surf, (mm_x, mm_y))

    pygame.display.flip()
    clock.tick(60)


if __name__ == "__main__":
  main()