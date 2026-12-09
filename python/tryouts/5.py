import math
import random
import struct
import sys
import pygame

pygame.init()

# Audio setup (procedural retro SFX in memory, safe fallback if no audio device)
SOUND_ENABLED = False
try:
  pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
  SOUND_ENABLED = True
except pygame.error:
  SOUND_ENABLED = False


def make_tone_sound(freq_start, freq_end, duration_s, volume=0.18, wave_type="square"):
  if not SOUND_ENABLED:
    return None
  sample_rate = 22050
  n_samples = max(1, int(sample_rate * duration_s))
  buf = bytearray()
  phase = 0.0
  for i in range(n_samples):
    t = i / n_samples
    freq = freq_start + (freq_end - freq_start) * t
    phase += freq / sample_rate
    frac = phase % 1.0
    if wave_type == "square":
      raw = 1.0 if frac < 0.5 else -1.0
    elif wave_type == "noise":
      raw = random.uniform(-1.0, 1.0)
    else:
      raw = math.sin(2.0 * math.pi * phase)
    envelope = (1.0 - t) ** 0.7
    sample = int(max(-32767, min(32767, raw * volume * envelope * 32767)))
    buf += struct.pack("<h", sample)
  return pygame.mixer.Sound(buffer=bytes(buf))


SFX = {
    "shoot": make_tone_sound(740, 290, 0.07, 0.11, "square"),
    "hit": make_tone_sound(210, 95, 0.08, 0.15, "noise"),
    "hurt": make_tone_sound(160, 65, 0.22, 0.24, "square"),
    "pickup": make_tone_sound(520, 980, 0.11, 0.16, "sine"),
    "clear": make_tone_sound(440, 880, 0.24, 0.18, "square"),
    "boss_warn": make_tone_sound(190, 110, 0.35, 0.22, "square"),
}


def play_sfx(name):
  snd = SFX.get(name)
  if snd is not None:
    snd.play()


# Screen settings
WIDTH, HEIGHT = 920, 620
ARENA_MARGIN_TOP = 64
ARENA_MARGIN_BOTTOM = 24
ARENA_MARGIN_SIDE = 36
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Room-Clearer Roguelite — Bosses & Stacking Upgrades")
clock = pygame.time.Clock()

# Palette
BG_DARK = (16, 18, 26)
FLOOR_A = (30, 34, 46)
FLOOR_B = (26, 30, 41)
BOSS_FLOOR_A = (44, 24, 34)
BOSS_FLOOR_B = (36, 20, 29)
WALL_COLOR = (58, 66, 88)
WALL_TOP = (82, 92, 120)
PILLAR_COLOR = (68, 76, 100)
DOOR_LOCKED = (165, 55, 65)
DOOR_OPEN = (75, 220, 145)
SHRINE_COLOR = (165, 110, 255)
SHRINE_USED = (70, 62, 92)

WHITE = (242, 245, 250)
MUTED = (150, 160, 180)
PLAYER_COLOR = (70, 215, 255)
BULLET_COLOR = (255, 225, 90)
ENEMY_BULLET_COLOR = (255, 105, 185)
ENEMY_CHASE = (245, 80, 95)
ENEMY_DASH = (255, 145, 55)
BOSS_COLOR = (225, 55, 120)
HEART_COLOR = (245, 75, 110)
GOLD = (245, 198, 70)
STACK_COLOR = (120, 240, 175)

font_xs = pygame.font.SysFont("consolas", 15)
font_sm = pygame.font.SysFont("consolas", 17)
font_md = pygame.font.SysFont("consolas", 21, bold=True)
font_lg = pygame.font.SysFont("consolas", 36, bold=True)

UPGRADE_POOL = [
    ("Multi Shot", "+1 angled bolt per volley (stacks)", "multi_shot"),
    ("Rapid Trigger", "-18% fire cooldown & +1.2 bolt speed", "rapid"),
    ("Vitality & Heal", "+2 Max HP and heal +3 HP", "vitality"),
    ("Swift Boots", "+15% move speed & -15% dash cooldown", "swift"),
    ("Heavy Rounds", "+1 bolt damage per stack", "heavy"),
    ("Piercing Bolts", "Bolts pierce +1 enemy per stack", "pierce"),
    ("Shock Dash", "Dashing damages & pushes nearby foes", "shock_dash"),
    ("Soul Leech", "Restore 1 HP every 5 enemy kills", "leech"),
]


def is_boss_room(room_num):
  return room_num % 5 == 0


def build_room(room_num):
  random.seed(1000 + room_num * 37)
  play_rect = pygame.Rect(
      ARENA_MARGIN_SIDE,
      ARENA_MARGIN_TOP,
      WIDTH - ARENA_MARGIN_SIDE * 2,
      HEIGHT - ARENA_MARGIN_TOP - ARENA_MARGIN_BOTTOM,
  )
  boss_level = is_boss_room(room_num)

  pillars = []
  center_safe = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 - 120, 240, 240)
  door_safe = pygame.Rect(WIDTH // 2 - 75, play_rect.top - 10, 150, 110)

  # Fewer pillars on boss rooms so there's room to dodge radial patterns
  pillar_attempts = 2 if boss_level else min(3 + room_num // 2, 7)
  for _ in range(pillar_attempts):
    w = random.choice([36, 44, 52])
    h = random.choice([36, 44, 52])
    px = random.randint(play_rect.left + 70, play_rect.right - 70 - w)
    py = random.randint(play_rect.top + 85, play_rect.bottom - 70 - h)
    rect = pygame.Rect(px, py, w, h)
    if rect.colliderect(center_safe) or rect.colliderect(door_safe):
      continue
    if any(rect.colliderect(existing.inflate(50, 50)) for existing in pillars):
      continue
    pillars.append(rect)

  enemies = []
  boss = None

  if boss_level:
    tier = room_num // 5
    boss_size = 64
    boss_rect = pygame.Rect(
        WIDTH // 2 - boss_size // 2,
        play_rect.top + 55,
        boss_size,
        boss_size,
    )
    boss_hp = 26 + (tier - 1) * 18
    boss = {
        "name": f"WARDEN MK-{tier}",
        "rect": boss_rect,
        "hp": boss_hp,
        "max_hp": boss_hp,
        "vx": 2.2 + min(1.8, tier * 0.35),
        "vy": 1.3 + min(1.0, tier * 0.2),
        "fire_timer": 65,
        "pattern_idx": 0,
        "flash": 0,
    }
    # Add two small escorts on higher boss tiers
    escort_count = min(1 + tier, 3)
    for i in range(escort_count):
      ex = play_rect.left + 90 + i * 240
      ey = play_rect.top + 115
      er = pygame.Rect(ex, ey, 28, 28)
      if not any(er.colliderect(p.inflate(12, 12)) for p in pillars):
        enemies.append({
            "rect": er,
            "hp": 2 + tier,
            "kind": "chaser",
            "vx": 0.0,
            "vy": 0.0,
            "dash_timer": 70,
            "dashing_for": 0,
            "flash": 0,
        })
  else:
    enemy_count = 3 + room_num * 2
    for i in range(enemy_count):
      while True:
        ex = random.randint(play_rect.left + 30, play_rect.right - 62)
        ey = random.randint(play_rect.top + 60, play_rect.bottom - 62)
        erect = pygame.Rect(ex, ey, 30, 30)
        if erect.colliderect(center_safe):
          continue
        if any(erect.colliderect(p.inflate(16, 16)) for p in pillars):
          continue
        break

      kind = "dasher" if (room_num >= 2 and i % 3 == 2) else "chaser"
      hp = 2 + (room_num - 1) // 2 + (1 if kind == "dasher" else 0)
      enemies.append({
          "rect": erect,
          "hp": hp,
          "kind": kind,
          "vx": 0.0,
          "vy": 0.0,
          "dash_timer": random.randint(50, 110),
          "dashing_for": 0,
          "flash": 0,
      })

  shrine_rect = pygame.Rect(play_rect.right - 72, play_rect.top + 24, 34, 34)
  if any(shrine_rect.colliderect(p.inflate(20, 20)) for p in pillars):
    shrine_rect.topleft = (play_rect.left + 38, play_rect.top + 24)

  door_rect = pygame.Rect(WIDTH // 2 - 36, play_rect.top - 12, 72, 22)

  return {
      "is_boss": boss_level,
      "boss": boss,
      "play_rect": play_rect,
      "pillars": pillars,
      "enemies": enemies,
      "door_rect": door_rect,
      "shrine_rect": shrine_rect,
      "shrine_used": False,
      "cleared": False,
  }


def move_entity(rect, dx, dy, bounds, solids):
  rect.x += dx
  rect.x = max(bounds.left, min(bounds.right - rect.width, rect.x))
  for s in solids:
    if rect.colliderect(s):
      if dx > 0:
        rect.right = s.left
      elif dx < 0:
        rect.left = s.right

  rect.y += dy
  rect.y = max(bounds.top, min(bounds.bottom - rect.height, rect.y))
  for s in solids:
    if rect.colliderect(s):
      if dy > 0:
        rect.bottom = s.top
      elif dy < 0:
        rect.top = s.bottom


def spawn_particles(particles, x, y, color, count=10, speed_max=4.2):
  for _ in range(count):
    ang = random.uniform(0, math.tau)
    spd = random.uniform(1.0, speed_max)
    particles.append({
        "x": float(x),
        "y": float(y),
        "vx": math.cos(ang) * spd,
        "vy": math.sin(ang) * spd,
        "life": random.randint(14, 26),
        "color": color,
    })


def new_run():
  room_num = 1
  room = build_room(room_num)
  player = pygame.Rect(
      WIDTH // 2 - 15,
      room["play_rect"].bottom - 75,
      30,
      30,
  )
  return {
      "room_num": room_num,
      "room": room,
      "player": player,
      "hp": 5,
      "max_hp": 5,
      "score": 0,
      "kills": 0,
      "best_room": 1,
      "best_score": 0,
      "move_speed": 4.4,
      "fire_cooldown_max": 16,
      "fire_timer": 0,
      "bullet_speed": 9.5,
      "bullet_damage": 1,
      "extra_bolts": 0,
      "pierce_count": 0,
      "shock_dash_stacks": 0,
      "leech_stacks": 0,
      "stacks": {},  # upgrade_key -> count
      "dash_cd_max": 55,
      "dash_timer": 0,
      "dash_active": 0,
      "dash_dir": (0.0, -1.0),
      "invuln_timer": 0,
      "shake": 0,
      "bullets": [],
      "enemy_bullets": [],
      "particles": [],
      "upgrade_choices": [],
      "status_msg": "WASD/Arrows move • Mouse aim & shoot • Shift dash • E shrine • Boss every 5 rooms",
      "status_timer": 260,
      "state": "PLAYING",  # PLAYING, UPGRADE_CHOICE, GAME_OVER
  }


def trigger_shock_dash(g):
  stacks = g["shock_dash_stacks"]
  if stacks <= 0:
    return
  px, py = g["player"].center
  blast_radius = 78 + stacks * 14
  dmg = 1 + stacks
  room = g["room"]

  spawn_particles(g["particles"], px, py, PLAYER_COLOR, 14, 4.8)

  if room["boss"] is not None:
    boss = room["boss"]
    dx = boss["rect"].centerx - px
    dy = boss["rect"].centery - py
    dist = math.hypot(dx, dy)
    if dist <= blast_radius + boss["rect"].width * 0.4:
      boss["hp"] -= dmg
      boss["flash"] = 7
      if dist > 1:
        move_entity(boss["rect"], round((dx / dist) * 14), round((dy / dist) * 14), room["play_rect"], room["pillars"])

  for enemy in room["enemies"][:]:
    dx = enemy["rect"].centerx - px
    dy = enemy["rect"].centery - py
    dist = math.hypot(dx, dy)
    if dist <= blast_radius:
      enemy["hp"] -= dmg
      enemy["flash"] = 6
      if dist > 1:
        move_entity(enemy["rect"], round((dx / dist) * 18), round((dy / dist) * 18), room["play_rect"], room["pillars"])
      if enemy["hp"] <= 0:
        on_enemy_killed(g, enemy["rect"].centerx, enemy["rect"].centery, ENEMY_CHASE)
        room["enemies"].remove(enemy)


def on_enemy_killed(g, x, y, color):
  spawn_particles(g["particles"], x, y, color, 14, 4.2)
  g["score"] += 35 + g["room_num"] * 10
  g["best_score"] = max(g["best_score"], g["score"])
  g["kills"] += 1
  play_sfx("hit")

  if g["leech_stacks"] > 0:
    interval = max(2, 6 - g["leech_stacks"])
    if g["kills"] % interval == 0 and g["hp"] < g["max_hp"]:
      g["hp"] += 1
      spawn_particles(g["particles"], g["player"].centerx, g["player"].centery, HEART_COLOR, 8, 2.8)


def main():
  g = new_run()

  while True:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

      if event.type == pygame.KEYDOWN:
        if g["state"] == "GAME_OVER" and event.key == pygame.K_r:
          prev_best_room = max(g["best_room"], g["room_num"])
          prev_best_score = max(g["best_score"], g["score"])
          g = new_run()
          g["best_room"] = prev_best_room
          g["best_score"] = prev_best_score

        elif g["state"] == "UPGRADE_CHOICE":
          idx_map = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}
          if event.key in idx_map and idx_map[event.key] < len(g["upgrade_choices"]):
            apply_upgrade(g, g["upgrade_choices"][idx_map[event.key]])

        elif g["state"] == "PLAYING":
          if event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT:
            if g["dash_timer"] == 0 and g["dash_active"] == 0:
              keys = pygame.key.get_pressed()
              dx = (1 if keys[pygame.K_RIGHT] or keys[pygame.K_d] else 0) - (
                  1 if keys[pygame.K_LEFT] or keys[pygame.K_a] else 0
              )
              dy = (1 if keys[pygame.K_DOWN] or keys[pygame.K_s] else 0) - (
                  1 if keys[pygame.K_UP] or keys[pygame.K_w] else 0
              )
              if dx == 0 and dy == 0:
                ang = math.atan2(mouse_pos[1] - g["player"].centery, mouse_pos[0] - g["player"].centerx)
                dx, dy = math.cos(ang), math.sin(ang)
              else:
                mag = math.hypot(dx, dy)
                dx, dy = dx / mag, dy / mag
              g["dash_dir"] = (dx, dy)
              g["dash_active"] = 9
              g["dash_timer"] = g["dash_cd_max"]
              g["invuln_timer"] = max(g["invuln_timer"], 13)
              spawn_particles(g["particles"], g["player"].centerx, g["player"].centery, PLAYER_COLOR, 7, 3.0)
              trigger_shock_dash(g)

          elif event.key == pygame.K_e:
            room = g["room"]
            if not room["shrine_used"] and g["player"].inflate(28, 28).colliderect(room["shrine_rect"]):
              if g["hp"] > 1:
                g["hp"] -= 1
                g["score"] += 150 + g["room_num"] * 15
                g["best_score"] = max(g["best_score"], g["score"])
                room["shrine_used"] = True
                g["status_msg"] = "Shrine accepted: -1 HP for bonus score!"
                g["status_timer"] = 150
                play_sfx("pickup")
                spawn_particles(g["particles"], room["shrine_rect"].centerx, room["shrine_rect"].centery, SHRINE_COLOR, 16, 4.0)
              else:
                g["status_msg"] = "Need > 1 HP to offer at the shrine!"
                g["status_timer"] = 120

      if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        if g["state"] == "UPGRADE_CHOICE":
          cards = get_upgrade_rects()
          for idx, rect in enumerate(cards):
            if rect.collidepoint(mouse_pos) and idx < len(g["upgrade_choices"]):
              apply_upgrade(g, g["upgrade_choices"][idx])
              break

    if g["state"] == "PLAYING":
      update_playing(g, mouse_pos)

    for p in g["particles"][:]:
      p["x"] += p["vx"]
      p["y"] += p["vy"]
      p["life"] -= 1
      if p["life"] <= 0:
        g["particles"].remove(p)
    if g["shake"] > 0:
      g["shake"] -= 1
    if g["status_timer"] > 0:
      g["status_timer"] -= 1

    render_game(g, mouse_pos)
    clock.tick(60)


def apply_upgrade(g, upgrade_tuple):
  name, _, key = upgrade_tuple
  g["stacks"][key] = g["stacks"].get(key, 0) + 1
  stack_num = g["stacks"][key]

  if key == "multi_shot":
    g["extra_bolts"] += 1
  elif key == "rapid":
    g["fire_cooldown_max"] = max(5, int(round(g["fire_cooldown_max"] * 0.82)))
    g["bullet_speed"] += 1.2
  elif key == "vitality":
    g["max_hp"] += 2
    g["hp"] = min(g["max_hp"], g["hp"] + 3)
  elif key == "swift":
    g["move_speed"] *= 1.15
    g["dash_cd_max"] = max(22, int(round(g["dash_cd_max"] * 0.85)))
  elif key == "heavy":
    g["bullet_damage"] += 1
  elif key == "pierce":
    g["pierce_count"] += 1
  elif key == "shock_dash":
    g["shock_dash_stacks"] += 1
  elif key == "leech":
    g["leech_stacks"] += 1

  g["room_num"] += 1
  g["best_room"] = max(g["best_room"], g["room_num"])
  g["room"] = build_room(g["room_num"])
  g["player"].midbottom = (WIDTH // 2, g["room"]["play_rect"].bottom - 24)
  g["bullets"].clear()
  g["enemy_bullets"].clear()
  g["state"] = "PLAYING"

  if g["room"]["is_boss"]:
    play_sfx("boss_warn")
    g["status_msg"] = f"BOSS ROOM {g['room_num']}: {g['room']['boss']['name']}! ({name} x{stack_num})"
    g["status_timer"] = 210
  else:
    g["status_msg"] = f"Room {g['room_num']} — {name} (Stack x{stack_num})"
    g["status_timer"] = 150


def damage_player(g):
  if g["invuln_timer"] > 0:
    return
  g["hp"] -= 1
  g["invuln_timer"] = 45
  g["shake"] = 8
  play_sfx("hurt")
  spawn_particles(g["particles"], g["player"].centerx, g["player"].centery, HEART_COLOR, 14, 4.0)
  if g["hp"] <= 0:
    g["best_score"] = max(g["best_score"], g["score"])
    g["best_room"] = max(g["best_room"], g["room_num"])
    g["state"] = "GAME_OVER"


def update_playing(g, mouse_pos):
  room = g["room"]
  play_rect = room["play_rect"]
  player = g["player"]

  if g["fire_timer"] > 0:
    g["fire_timer"] -= 1
  if g["dash_timer"] > 0:
    g["dash_timer"] -= 1
  if g["invuln_timer"] > 0:
    g["invuln_timer"] -= 1

  # Player movement
  if g["dash_active"] > 0:
    g["dash_active"] -= 1
    dx = g["dash_dir"][0] * (g["move_speed"] * 2.5)
    dy = g["dash_dir"][1] * (g["move_speed"] * 2.5)
  else:
    keys = pygame.key.get_pressed()
    ix = (1 if keys[pygame.K_RIGHT] or keys[pygame.K_d] else 0) - (
        1 if keys[pygame.K_LEFT] or keys[pygame.K_a] else 0
    )
    iy = (1 if keys[pygame.K_DOWN] or keys[pygame.K_s] else 0) - (
        1 if keys[pygame.K_UP] or keys[pygame.K_w] else 0
    )
    if ix != 0 and iy != 0:
      ix *= 0.7071
      iy *= 0.7071
    dx = ix * g["move_speed"]
    dy = iy * g["move_speed"]

  move_entity(player, round(dx), round(dy), play_rect, room["pillars"])

  # Shooting toward mouse cursor (scales with extra_bolts)
  mouse_buttons = pygame.mouse.get_pressed()
  if mouse_buttons[0] and g["fire_timer"] == 0:
    base_ang = math.atan2(mouse_pos[1] - player.centery, mouse_pos[0] - player.centerx)
    total_bolts = 1 + g["extra_bolts"]
    spread_step = 0.13
    start_offset = -((total_bolts - 1) * spread_step) / 2.0

    for i in range(total_bolts):
      ang = base_ang + start_offset + i * spread_step
      g["bullets"].append({
          "x": float(player.centerx),
          "y": float(player.centery),
          "vx": math.cos(ang) * g["bullet_speed"],
          "vy": math.sin(ang) * g["bullet_speed"],
          "dmg": g["bullet_damage"],
          "pierce_left": g["pierce_count"],
          "hit_ids": set(),
      })
    g["fire_timer"] = g["fire_cooldown_max"]
    play_sfx("shoot")

  # Update player bullets
  for b in g["bullets"][:]:
    b["x"] += b["vx"]
    b["y"] += b["vy"]
    brect = pygame.Rect(int(b["x"]) - 4, int(b["y"]) - 4, 8, 8)

    if not play_rect.contains(brect) or any(brect.colliderect(p) for p in room["pillars"]):
      spawn_particles(g["particles"], b["x"], b["y"], BULLET_COLOR, 4, 2.2)
      g["bullets"].remove(b)
      continue

    consumed = False

    # Check boss hit
    boss = room["boss"]
    if boss is not None and brect.colliderect(boss["rect"]) and "boss" not in b["hit_ids"]:
      b["hit_ids"].add("boss")
      boss["hp"] -= b["dmg"]
      boss["flash"] = 5
      spawn_particles(g["particles"], b["x"], b["y"], BULLET_COLOR, 6, 3.0)
      if boss["hp"] <= 0:
        spawn_particles(g["particles"], boss["rect"].centerx, boss["rect"].centery, BOSS_COLOR, 36, 5.5)
        g["shake"] = 14
        g["score"] += 350 * (g["room_num"] // 5)
        g["best_score"] = max(g["best_score"], g["score"])
        g["enemy_bullets"].clear()
        room["boss"] = None
        play_sfx("clear")
      if b["pierce_left"] > 0:
        b["pierce_left"] -= 1
      else:
        g["bullets"].remove(b)
        consumed = True

    if consumed:
      continue

    # Check regular enemies
    for idx, enemy in enumerate(room["enemies"][:]):
      eid = f"e_{idx}_{id(enemy)}"
      if brect.colliderect(enemy["rect"]) and eid not in b["hit_ids"]:
        b["hit_ids"].add(eid)
        enemy["hp"] -= b["dmg"]
        enemy["flash"] = 6
        spawn_particles(g["particles"], b["x"], b["y"], BULLET_COLOR, 6, 3.0)
        if enemy["hp"] <= 0:
          on_enemy_killed(g, enemy["rect"].centerx, enemy["rect"].centery, ENEMY_CHASE)
          room["enemies"].remove(enemy)
        if b["pierce_left"] > 0:
          b["pierce_left"] -= 1
        else:
          g["bullets"].remove(b)
          consumed = True
        break

  # Update Boss if present
  boss = room["boss"]
  if boss is not None:
    if boss["flash"] > 0:
      boss["flash"] -= 1
    br = boss["rect"]
    br.x += round(boss["vx"])
    br.y += round(boss["vy"])
    if br.left <= play_rect.left + 8 or br.right >= play_rect.right - 8:
      boss["vx"] *= -1
      br.x = max(play_rect.left + 8, min(play_rect.right - 8 - br.width, br.x))
    if br.top <= play_rect.top + 16 or br.bottom >= play_rect.bottom - 50:
      boss["vy"] *= -1
      br.y = max(play_rect.top + 16, min(play_rect.bottom - 50 - br.height, br.y))

    boss["fire_timer"] -= 1
    if boss["fire_timer"] <= 0:
      boss["pattern_idx"] = (boss["pattern_idx"] + 1) % 2
      bx, by = br.center
      if boss["pattern_idx"] == 0:
        # 8-way radial ring
        num_orbs = 8
        for k in range(num_orbs):
          ang = (math.tau * k) / num_orbs + (g["room_num"] * 0.2)
          g["enemy_bullets"].append({
              "x": float(bx),
              "y": float(by),
              "vx": math.cos(ang) * 3.6,
              "vy": math.sin(ang) * 3.6,
          })
        boss["fire_timer"] = 72
      else:
        # 3-shot aimed fan at player
        aim = math.atan2(player.centery - by, player.centerx - bx)
        for offset in (-0.22, 0.0, 0.22):
          ang = aim + offset
          g["enemy_bullets"].append({
              "x": float(bx),
              "y": float(by),
              "vx": math.cos(ang) * 4.5,
              "vy": math.sin(ang) * 4.5,
          })
        boss["fire_timer"] = 58

    if br.colliderect(player):
      damage_player(g)
      if g["state"] == "GAME_OVER":
        return

  # Update enemy bullets
  for eb in g["enemy_bullets"][:]:
    eb["x"] += eb["vx"]
    eb["y"] += eb["vy"]
    eb_rect = pygame.Rect(int(eb["x"]) - 5, int(eb["y"]) - 5, 10, 10)
    if not play_rect.contains(eb_rect) or any(eb_rect.colliderect(p) for p in room["pillars"]):
      g["enemy_bullets"].remove(eb)
      continue
    if eb_rect.colliderect(player):
      g["enemy_bullets"].remove(eb)
      damage_player(g)
      if g["state"] == "GAME_OVER":
        return

  # Update regular enemies
  for enemy in room["enemies"]:
    if enemy["flash"] > 0:
      enemy["flash"] -= 1
    er = enemy["rect"]
    to_px = player.centerx - er.centerx
    to_py = player.centery - er.centery
    dist = max(1.0, math.hypot(to_px, to_py))
    nx, ny = to_px / dist, to_py / dist

    if enemy["kind"] == "chaser":
      spd = 1.85 + min(1.4, g["room_num"] * 0.12)
      move_entity(er, round(nx * spd), round(ny * spd), play_rect, room["pillars"])
    else:
      if enemy["dashing_for"] > 0:
        enemy["dashing_for"] -= 1
        move_entity(er, round(enemy["vx"] * 5.2), round(enemy["vy"] * 5.2), play_rect, room["pillars"])
      else:
        move_entity(er, round(nx * 1.3), round(ny * 1.3), play_rect, room["pillars"])
        enemy["dash_timer"] -= 1
        if enemy["dash_timer"] <= 0:
          enemy["vx"], enemy["vy"] = nx, ny
          enemy["dashing_for"] = 14
          enemy["dash_timer"] = 95

    if er.colliderect(player):
      damage_player(g)
      if g["state"] == "GAME_OVER":
        return

  # Room clear check
  if not room["cleared"] and len(room["enemies"]) == 0 and room["boss"] is None:
    room["cleared"] = True
    g["score"] += 85 * g["room_num"]
    g["best_score"] = max(g["best_score"], g["score"])
    play_sfx("clear")
    g["status_msg"] = "Room Cleared! Walk into the top green door"
    g["status_timer"] = 180

  # Enter next room through open top door -> Upgrade Draft
  if room["cleared"] and player.colliderect(room["door_rect"]):
    g["upgrade_choices"] = random.sample(UPGRADE_POOL, 3)
    g["state"] = "UPGRADE_CHOICE"


def get_upgrade_rects():
  w, h = 250, 185
  gap = 24
  total_w = w * 3 + gap * 2
  start_x = (WIDTH - total_w) // 2
  y = 205
  return [pygame.Rect(start_x + i * (w + gap), y, w, h) for i in range(3)]


def render_game(g, mouse_pos):
  ox = random.randint(-g["shake"], g["shake"]) if g["shake"] > 0 else 0
  oy = random.randint(-g["shake"], g["shake"]) if g["shake"] > 0 else 0

  screen.fill(BG_DARK)
  room = g["room"]
  pr = room["play_rect"].move(ox, oy)
  boss_level = room["is_boss"]

  # Tiled room floor
  tile = 40
  col_a = BOSS_FLOOR_A if boss_level else FLOOR_A
  col_b = BOSS_FLOOR_B if boss_level else FLOOR_B
  for gx in range(pr.left, pr.right, tile):
    for gy in range(pr.top, pr.bottom, tile):
      col = col_a if ((gx // tile + gy // tile) % 2 == 0) else col_b
      rect = pygame.Rect(gx, gy, min(tile, pr.right - gx), min(tile, pr.bottom - gy))
      pygame.draw.rect(screen, col, rect)

  # Room walls
  pygame.draw.rect(screen, WALL_COLOR, pr.inflate(16, 16), 8, border_radius=6)
  pygame.draw.rect(screen, BOSS_COLOR if boss_level else WALL_TOP, pr, 2, border_radius=4)

  # Top exit door
  door = room["door_rect"].move(ox, oy)
  door_col = DOOR_OPEN if room["cleared"] else DOOR_LOCKED
  pygame.draw.rect(screen, door_col, door, border_radius=5)
  d_lbl = font_sm.render("NEXT" if room["cleared"] else "LOCKED", True, BG_DARK if room["cleared"] else WHITE)
  screen.blit(d_lbl, d_lbl.get_rect(center=door.center))

  # Risk/Reward Shrine
  sr = room["shrine_rect"].move(ox, oy)
  scol = SHRINE_USED if room["shrine_used"] else SHRINE_COLOR
  pygame.draw.rect(screen, scol, sr, border_radius=6)
  pygame.draw.rect(screen, WHITE, sr, 2, border_radius=6)
  s_txt = font_sm.render("+" if not room["shrine_used"] else "x", True, WHITE)
  screen.blit(s_txt, s_txt.get_rect(center=sr.center))

  # Pillars
  for p in room["pillars"]:
    prec = p.move(ox, oy)
    pygame.draw.rect(screen, PILLAR_COLOR, prec, border_radius=5)
    pygame.draw.rect(screen, WALL_TOP, prec, 2, border_radius=5)

  # Player bullets
  for b in g["bullets"]:
    pygame.draw.circle(screen, BULLET_COLOR, (int(b["x"]) + ox, int(b["y"]) + oy), 5)

  # Enemy bullets
  for eb in g["enemy_bullets"]:
    pygame.draw.circle(screen, ENEMY_BULLET_COLOR, (int(eb["x"]) + ox, int(eb["y"]) + oy), 6)

  # Boss
  boss = room["boss"]
  if boss is not None:
    br = boss["rect"].move(ox, oy)
    bcol = WHITE if boss["flash"] > 0 else BOSS_COLOR
    pygame.draw.rect(screen, bcol, br, border_radius=12)
    pygame.draw.rect(screen, WHITE, br, 2, border_radius=12)

    # Boss HP bar across top of arena
    bar_w, bar_h = 420, 14
    bar_x = WIDTH // 2 - bar_w // 2
    bar_y = pr.top + 8
    pygame.draw.rect(screen, (35, 15, 25), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
    hp_ratio = max(0.0, boss["hp"] / boss["max_hp"])
    pygame.draw.rect(screen, BOSS_COLOR, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h), border_radius=4)
    pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=4)
    b_lbl = font_xs.render(f"{boss['name']}  {max(0, boss['hp'])}/{boss['max_hp']}", True, WHITE)
    screen.blit(b_lbl, b_lbl.get_rect(center=(WIDTH // 2, bar_y + bar_h + 10)))

  # Regular enemies
  for enemy in room["enemies"]:
    er = enemy["rect"].move(ox, oy)
    if enemy["flash"] > 0:
      col = WHITE
    elif enemy["kind"] == "dasher":
      col = ENEMY_DASH
    else:
      col = ENEMY_CHASE
    pygame.draw.rect(screen, col, er, border_radius=6)

  # Player
  player_rect = g["player"].move(ox, oy)
  blink_skip = g["invuln_timer"] > 0 and (g["invuln_timer"] // 4) % 2 == 1 and g["dash_active"] == 0
  if not blink_skip:
    p_col = (150, 245, 255) if g["dash_active"] > 0 else PLAYER_COLOR
    pygame.draw.rect(screen, p_col, player_rect, border_radius=7)
    ang = math.atan2(mouse_pos[1] - g["player"].centery, mouse_pos[0] - g["player"].centerx)
    ix = player_rect.centerx + int(math.cos(ang) * 18)
    iy = player_rect.centery + int(math.sin(ang) * 18)
    pygame.draw.line(screen, WHITE, player_rect.center, (ix, iy), 2)

  # Particles
  for p in g["particles"]:
    pygame.draw.circle(screen, p["color"], (int(p["x"]) + ox, int(p["y"]) + oy), 3)

  # Top HUD bar
  pygame.draw.rect(screen, (12, 14, 20), (0, 0, WIDTH, 50))
  hp_str = f"HP: {g['hp']}/{g['max_hp']}"
  room_tag = " [BOSS]" if boss_level else ""
  room_str = f"Room: {g['room_num']}{room_tag} (Best {g['best_room']})"
  score_str = f"Score: {g['score']} (Best {g['best_score']})"
  dash_ready = "READY" if g["dash_timer"] == 0 else f"{g['dash_timer'] // 10 + 1}..."

  screen.blit(font_md.render(hp_str, True, HEART_COLOR), (16, 8))
  screen.blit(font_md.render(room_str, True, BOSS_COLOR if boss_level else WHITE), (175, 8))
  screen.blit(font_md.render(score_str, True, GOLD), (455, 8))
  screen.blit(font_sm.render(f"Dash: {dash_ready}", True, PLAYER_COLOR), (785, 11))

  # Active stacked upgrades summary line on HUD
  if g["stacks"]:
    parts = [f"{k.replace('_', ' ').title()} x{v}" for k, v in g["stacks"].items() if v > 0]
    stack_line = "Stacks: " + " | ".join(parts[:6]) + (" ..." if len(parts) > 6 else "")
    screen.blit(font_xs.render(stack_line, True, STACK_COLOR), (16, 32))

  # Temporary status hint
  if g["status_timer"] > 0:
    msg_surf = font_sm.render(g["status_msg"], True, WHITE)
    bg = pygame.Surface((msg_surf.get_width() + 24, 28), pygame.SRCALPHA)
    bg.fill((10, 12, 18, 195))
    screen.blit(bg, (WIDTH // 2 - bg.get_width() // 2, HEIGHT - 54))
    screen.blit(msg_surf, msg_surf.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

  # Upgrade choice overlay (shows current stack count on each card)
  if g["state"] == "UPGRADE_CHOICE":
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((8, 10, 16, 205))
    screen.blit(overlay, (0, 0))

    title = font_lg.render("CHOOSE AN UPGRADE", True, GOLD)
    sub = font_sm.render("Upgrades stack! Click a card or press 1 / 2 / 3", True, MUTED)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 130)))
    screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 168)))

    for idx, rect in enumerate(get_upgrade_rects()):
      name, desc, key = g["upgrade_choices"][idx]
      cur_stacks = g["stacks"].get(key, 0)
      hover = rect.collidepoint(mouse_pos)
      pygame.draw.rect(screen, (42, 48, 66) if hover else (30, 34, 48), rect, border_radius=10)
      pygame.draw.rect(screen, GOLD if hover else WALL_TOP, rect, 2, border_radius=10)

      key_lbl = font_sm.render(f"[{idx + 1}]", True, GOLD)
      name_lbl = font_md.render(name, True, WHITE)
      screen.blit(key_lbl, (rect.x + 14, rect.y + 12))
      screen.blit(name_lbl, (rect.x + 52, rect.y + 10))

      stack_badge = font_xs.render(f"Current: x{cur_stacks} -> x{cur_stacks + 1}", True, STACK_COLOR)
      screen.blit(stack_badge, (rect.x + 14, rect.y + 38))

      words = desc.split()
      lines = []
      cur = ""
      for w in words:
        test = f"{cur} {w}".strip()
        if font_sm.size(test)[0] <= rect.width - 28:
          cur = test
        else:
          lines.append(cur)
          cur = w
      if cur:
        lines.append(cur)
      for li, line in enumerate(lines[:3]):
        ls = font_sm.render(line, True, MUTED)
        screen.blit(ls, (rect.x + 14, rect.y + 68 + li * 22))

  # Game Over overlay
  elif g["state"] == "GAME_OVER":
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((12, 8, 12, 210))
    screen.blit(overlay, (0, 0))

    go_title = font_lg.render("RUN ENDED", True, ENEMY_CHASE)
    stats_line = font_md.render(
        f"Reached Room {g['room_num']}  •  Score {g['score']}", True, WHITE
    )
    best_line = font_sm.render(
        f"Best Room: {g['best_room']}   |   Best Score: {g['best_score']}", True, GOLD
    )
    restart_line = font_md.render("Press [R] for a New Run", True, PLAYER_COLOR)

    screen.blit(go_title, go_title.get_rect(center=(WIDTH // 2, 200)))
    screen.blit(stats_line, stats_line.get_rect(center=(WIDTH // 2, 255)))
    screen.blit(best_line, best_line.get_rect(center=(WIDTH // 2, 295)))
    screen.blit(restart_line, restart_line.get_rect(center=(WIDTH // 2, 355)))

  pygame.display.flip()


if __name__ == "__main__":
  main()