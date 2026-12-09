import random
import sys
import pygame

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 900, 620
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pygame Blackjack")
clock = pygame.time.Clock()

# Colors
FELT_GREEN = (24, 92, 56)
FELT_DARK = (16, 66, 40)
GOLD = (235, 195, 75)
WHITE = (248, 248, 245)
BLACK = (20, 22, 26)
RED_SUIT = (210, 48, 52)
CARD_BACK = (42, 78, 148)
CARD_BORDER = (60, 110, 195)
BTN_COLOR = (45, 52, 62)
BTN_HOVER = (68, 78, 92)
BTN_DISABLED = (32, 37, 44)
WIN_COLOR = (110, 235, 140)
LOSE_COLOR = (255, 115, 115)
PUSH_COLOR = (245, 215, 110)

# Fonts
font_sm = pygame.font.SysFont("consolas", 18)
font_md = pygame.font.SysFont("consolas", 24, bold=True)
font_lg = pygame.font.SysFont("consolas", 36, bold=True)
card_font = pygame.font.SysFont("consolas", 22, bold=True)
suit_font = pygame.font.SysFont("segoeuisymbol", 26) or pygame.font.SysFont(
    "consolas", 26, bold=True
)

SUITS = [("S", "♠", BLACK), ("H", "♥", RED_SUIT), ("D", "♦", RED_SUIT), ("C", "♣", BLACK)]
RANKS = [
    ("2", 2),
    ("3", 3),
    ("4", 4),
    ("5", 5),
    ("6", 6),
    ("7", 7),
    ("8", 8),
    ("9", 9),
    ("10", 10),
    ("J", 10),
    ("Q", 10),
    ("K", 10),
    ("A", 11),
]


def create_shoe(decks=4):
  shoe = []
  for _ in range(decks):
    for _, symbol, color in SUITS:
      for rank, val in RANKS:
        shoe.append({"rank": rank, "val": val, "symbol": symbol, "color": color})
  random.shuffle(shoe)
  return shoe


def hand_value(cards):
  total = sum(c["val"] for c in cards)
  aces = sum(1 for c in cards if c["rank"] == "A")
  while total > 21 and aces > 0:
    total -= 10
    aces -= 1
  return total


def is_blackjack(cards):
  return len(cards) == 2 and hand_value(cards) == 21


class Button:

  def __init__(self, rect, label, hotkey_hint=""):
    self.rect = pygame.Rect(rect)
    self.label = label
    self.hotkey_hint = hotkey_hint
    self.enabled = True

  def draw(self, surface, mouse_pos):
    if not self.enabled:
      bg = BTN_DISABLED
      fg = (115, 122, 132)
    elif self.rect.collidepoint(mouse_pos):
      bg = BTN_HOVER
      fg = WHITE
    else:
      bg = BTN_COLOR
      fg = WHITE

    pygame.draw.rect(surface, bg, self.rect, border_radius=8)
    pygame.draw.rect(
        surface,
        GOLD if (self.enabled and self.rect.collidepoint(mouse_pos)) else (90, 100, 115),
        self.rect,
        2,
        border_radius=8,
    )

    text = f"{self.label} [{self.hotkey_hint}]" if self.hotkey_hint else self.label
    lbl = font_sm.render(text, True, fg)
    surface.blit(lbl, lbl.get_rect(center=self.rect.center))

  def clicked(self, pos):
    return self.enabled and self.rect.collidepoint(pos)


def draw_card(surface, card, x, y, hidden=False):
  w, h = 84, 120
  rect = pygame.Rect(x, y, w, h)

  if hidden:
    pygame.draw.rect(surface, CARD_BACK, rect, border_radius=8)
    pygame.draw.rect(surface, WHITE, rect, 2, border_radius=8)
    inner = rect.inflate(-12, -12)
    pygame.draw.rect(surface, CARD_BORDER, inner, 2, border_radius=5)
    return

  pygame.draw.rect(surface, WHITE, rect, border_radius=8)
  pygame.draw.rect(surface, BLACK, rect, 2, border_radius=8)

  rank_surf = card_font.render(card["rank"], True, card["color"])
  suit_surf = suit_font.render(card["symbol"], True, card["color"])
  small_suit = font_sm.render(card["symbol"], True, card["color"])

  surface.blit(rank_surf, (x + 8, y + 6))
  surface.blit(small_suit, (x + 9, y + 28))
  surface.blit(suit_surf, suit_surf.get_rect(center=(x + w // 2, y + h // 2 + 4)))


def draw_hand(surface, cards, center_x, y, hide_second=False):
  if not cards:
    return
  card_w, gap = 84, 22
  total_w = len(cards) * card_w + (len(cards) - 1) * gap
  start_x = center_x - total_w // 2

  for i, card in enumerate(cards):
    cx = start_x + i * (card_w + gap)
    draw_card(surface, card, cx, y, hidden=(hide_second and i == 1))


def main():
  shoe = create_shoe(4)
  bankroll = 1000
  bet = 50
  phase = "BETTING"  # BETTING, PLAYER_TURN, DEALER_TURN, ROUND_OVER

  dealer_cards = []
  player_cards = []
  outcome_text = ""
  outcome_color = WHITE

  # Buttons
  btn_bet_down = Button((210, 495, 56, 44), "-25", "Q")
  btn_bet_up = Button((434, 495, 56, 44), "+25", "E")
  btn_deal = Button((276, 495, 148, 44), "DEAL", "SPACE")

  btn_hit = Button((170, 495, 130, 44), "HIT", "H")
  btn_stand = Button((320, 495, 130, 44), "STAND", "S")
  btn_double = Button((470, 495, 145, 44), "DOUBLE", "D")

  btn_next = Button((330, 495, 240, 46), "NEW HAND", "SPACE")
  btn_rebuy = Button((310, 495, 280, 46), "REBUY $1000", "R")

  def draw_card_from_shoe():
    nonlocal shoe
    if len(shoe) < 15:
      shoe = create_shoe(4)
    return shoe.pop()

  def start_hand():
    nonlocal bankroll, bet, phase, dealer_cards, player_cards, outcome_text, outcome_color
    bet = min(bet, bankroll)
    if bet <= 0:
      return
    bankroll -= bet
    dealer_cards = [draw_card_from_shoe(), draw_card_from_shoe()]
    player_cards = [draw_card_from_shoe(), draw_card_from_shoe()]
    outcome_text = ""
    outcome_color = WHITE

    # Check natural blackjacks
    p_bj = is_blackjack(player_cards)
    d_bj = is_blackjack(dealer_cards)
    if p_bj or d_bj:
      phase = "ROUND_OVER"
      if p_bj and d_bj:
        bankroll += bet
        outcome_text = "PUSH — BOTH BLACKJACK"
        outcome_color = PUSH_COLOR
      elif p_bj:
        payout = int(bet * 2.5)
        bankroll += payout
        outcome_text = f"BLACKJACK! WIN +${payout - bet}"
        outcome_color = WIN_COLOR
      else:
        outcome_text = "DEALER BLACKJACK"
        outcome_color = LOSE_COLOR
    else:
      phase = "PLAYER_TURN"

  def resolve_dealer():
    nonlocal bankroll, phase, outcome_text, outcome_color
    while hand_value(dealer_cards) < 17:
      dealer_cards.append(draw_card_from_shoe())

    p_val = hand_value(player_cards)
    d_val = hand_value(dealer_cards)
    phase = "ROUND_OVER"

    if d_val > 21:
      bankroll += bet * 2
      outcome_text = f"DEALER BUSTS! WIN +${bet}"
      outcome_color = WIN_COLOR
    elif p_val > d_val:
      bankroll += bet * 2
      outcome_text = f"YOU WIN! +${bet}"
      outcome_color = WIN_COLOR
    elif p_val < d_val:
      outcome_text = "DEALER WINS"
      outcome_color = LOSE_COLOR
    else:
      bankroll += bet
      outcome_text = "PUSH (TIE)"
      outcome_color = PUSH_COLOR

  while True:
    mouse_pos = pygame.mouse.get_pos()

    # Update button states for current phase
    if phase == "BETTING":
      bet = max(25, min(bet, max(25, bankroll)))
      btn_bet_down.enabled = bankroll >= 25 and bet > 25
      btn_bet_up.enabled = bankroll >= 25 and (bet + 25) <= bankroll
      btn_deal.enabled = bankroll >= 25
    elif phase == "PLAYER_TURN":
      btn_hit.enabled = True
      btn_stand.enabled = True
      btn_double.enabled = len(player_cards) == 2 and bankroll >= bet

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

      if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        if phase == "BETTING":
          if btn_bet_down.clicked(mouse_pos):
            bet = max(25, bet - 25)
          elif btn_bet_up.clicked(mouse_pos):
            bet = min(bankroll, bet + 25)
          elif btn_deal.clicked(mouse_pos):
            start_hand()

        elif phase == "PLAYER_TURN":
          if btn_hit.clicked(mouse_pos):
            player_cards.append(draw_card_from_shoe())
            if hand_value(player_cards) > 21:
              phase = "ROUND_OVER"
              outcome_text = "BUST! OVER 21"
              outcome_color = LOSE_COLOR
            elif hand_value(player_cards) == 21:
              phase = "DEALER_TURN"
              resolve_dealer()
          elif btn_stand.clicked(mouse_pos):
            phase = "DEALER_TURN"
            resolve_dealer()
          elif btn_double.clicked(mouse_pos):
            bankroll -= bet
            bet *= 2
            player_cards.append(draw_card_from_shoe())
            if hand_value(player_cards) > 21:
              phase = "ROUND_OVER"
              outcome_text = "BUST ON DOUBLE!"
              outcome_color = LOSE_COLOR
            else:
              phase = "DEALER_TURN"
              resolve_dealer()

        elif phase == "ROUND_OVER":
          if bankroll >= 25 and btn_next.clicked(mouse_pos):
            bet = min(bet, bankroll)
            dealer_cards = []
            player_cards = []
            outcome_text = ""
            phase = "BETTING"
          elif bankroll < 25 and btn_rebuy.clicked(mouse_pos):
            bankroll = 1000
            bet = 50
            dealer_cards = []
            player_cards = []
            outcome_text = ""
            phase = "BETTING"

      if event.type == pygame.KEYDOWN:
        if phase == "BETTING":
          if event.key == pygame.K_q and btn_bet_down.enabled:
            bet = max(25, bet - 25)
          elif event.key == pygame.K_e and btn_bet_up.enabled:
            bet = min(bankroll, bet + 25)
          elif event.key == pygame.K_SPACE and btn_deal.enabled:
            start_hand()

        elif phase == "PLAYER_TURN":
          if event.key == pygame.K_h and btn_hit.enabled:
            player_cards.append(draw_card_from_shoe())
            if hand_value(player_cards) > 21:
              phase = "ROUND_OVER"
              outcome_text = "BUST! OVER 21"
              outcome_color = LOSE_COLOR
            elif hand_value(player_cards) == 21:
              phase = "DEALER_TURN"
              resolve_dealer()
          elif event.key == pygame.K_s and btn_stand.enabled:
            phase = "DEALER_TURN"
            resolve_dealer()
          elif event.key == pygame.K_d and btn_double.enabled:
            bankroll -= bet
            bet *= 2
            player_cards.append(draw_card_from_shoe())
            if hand_value(player_cards) > 21:
              phase = "ROUND_OVER"
              outcome_text = "BUST ON DOUBLE!"
              outcome_color = LOSE_COLOR
            else:
              phase = "DEALER_TURN"
              resolve_dealer()

        elif phase == "ROUND_OVER":
          if event.key == pygame.K_SPACE and bankroll >= 25:
            bet = min(bet, bankroll)
            dealer_cards = []
            player_cards = []
            outcome_text = ""
            phase = "BETTING"
          elif event.key == pygame.K_r and bankroll < 25:
            bankroll = 1000
            bet = 50
            dealer_cards = []
            player_cards = []
            outcome_text = ""
            phase = "BETTING"

    # Rendering
    screen.fill(FELT_GREEN)
    pygame.draw.ellipse(screen, FELT_DARK, (130, 85, 640, 350), 4)

    # Top bar: Bankroll & Current Bet
    pygame.draw.rect(screen, (15, 48, 30), (0, 0, WIDTH, 56))
    bank_surf = font_md.render(f"Bankroll: ${bankroll}", True, GOLD)
    bet_surf = font_md.render(f"Bet: ${bet}", True, WHITE)
    rule_surf = font_sm.render("Blackjack pays 3:2  •  Dealer stands on 17", True, (195, 225, 205))
    screen.blit(bank_surf, (24, 15))
    screen.blit(bet_surf, (260, 15))
    screen.blit(rule_surf, (WIDTH - rule_surf.get_width() - 24, 19))

    # Dealer section
    hide_hole = phase == "PLAYER_TURN"
    dealer_score_str = "?" if hide_hole else str(hand_value(dealer_cards))
    d_label = font_md.render(
        f"Dealer ({dealer_score_str})" if dealer_cards else "Dealer", True, WHITE
    )
    screen.blit(d_label, d_label.get_rect(center=(WIDTH // 2, 92)))
    draw_hand(screen, dealer_cards, WIDTH // 2, 115, hide_second=hide_hole)

    # Outcome banner
    if outcome_text:
      out_surf = font_lg.render(outcome_text, True, outcome_color)
      screen.blit(out_surf, out_surf.get_rect(center=(WIDTH // 2, 265)))

    # Player section
    p_score_str = str(hand_value(player_cards)) if player_cards else "0"
    p_label = font_md.render(f"You ({p_score_str})", True, WHITE)
    screen.blit(p_label, p_label.get_rect(center=(WIDTH // 2, 305)))
    draw_hand(screen, player_cards, WIDTH // 2, 330, hide_second=False)

    # Controls for current phase
    if phase == "BETTING":
      btn_bet_down.draw(screen, mouse_pos)
      btn_bet_up.draw(screen, mouse_pos)
      btn_deal.draw(screen, mouse_pos)
      hint = font_sm.render("Adjust bet with Q/E or buttons, then press SPACE to deal", True, (210, 235, 220))
      screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 568)))

    elif phase == "PLAYER_TURN":
      btn_hit.draw(screen, mouse_pos)
      btn_stand.draw(screen, mouse_pos)
      btn_double.draw(screen, mouse_pos)
      hint = font_sm.render("H = Hit   |   S = Stand   |   D = Double Down (first 2 cards)", True, (210, 235, 220))
      screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 568)))

    elif phase == "ROUND_OVER":
      if bankroll >= 25:
        btn_next.draw(screen, mouse_pos)
      else:
        btn_rebuy.draw(screen, mouse_pos)

    pygame.display.flip()
    clock.tick(60)


if __name__ == "__main__":
  main()