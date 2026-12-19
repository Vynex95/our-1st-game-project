import pygame, random, math

# =====================================================================
#  OCEAN MUNCH  -  a game passed from friend to friend!
#
#  HOW TO PLAY: LEFT / RIGHT arrows to swim. Eat the glowing food to
#  grow. Touch a monster (marked with !) and it's FAHHH !! - press R.
#  Drink a golden POTION for a shield: monsters can't hurt you for a while!
#
#  RELAY LOG - add ONE line when you pass the game on:
#   1. Reshu - made the game: growing fish, monsters, glowing food, bouncing items
#   2. Reshu - added super potions (shield power-up that smashes monsters)
#   3. (next friend's name) - added ...
#   4. (next friend's name) - added ...
#
#  RULES: add ONE feature, don't delete other people's work, log it above.
#
#  EASY WAYS TO ADD STUFF:
#   - New food or monster: write a draw_xxx(r) function, add a line to ITEMS.
#   - Tweak the game: change the numbers in SETTINGS.
# =====================================================================


# =====================================================================
#  SETTINGS  -  change these numbers to change the game
# =====================================================================
WIDTH, HEIGHT = 600, 400
FPS = 60
PLAYER_SPEED = 6          # how fast the fish swims
ITEM_SPEED = 4            # how fast things fall
SPAWN_CHANCE = 22         # a new item appears about once every N frames
DANGER_CHANCE = 0.35      # 0.35 = 35% of items are monsters
START_FISH_WIDTH = 44     # fish size at the start
GROW_PER_FOOD = 4         # how much the fish grows when it eats
MAX_FISH_WIDTH = 90       # biggest the fish can get
ITEMS_BOUNCE = True       # True = items bounce off each other (never touch)
SIDE_DRIFT = 2            # items drift sideways up to this speed (0 = straight down)
GAP = 30                  # empty space kept between items
POTION_CHANCE = 0.12      # 12% of items are super potions
SHIELD_SECONDS = 6        # how long a potion protects you
SMASH_POINTS = 20         # points for smashing a monster while shielded

WATER, WHITE, RED, GOLD = (10, 60, 110), (255, 255, 255), (255, 0, 0), (255, 215, 0)


# =====================================================================
#  SETUP  -  start pygame, make the window and fonts
# =====================================================================
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ocean Munch")
clock = pygame.time.Clock()

big_font = pygame.font.SysFont(None, 100)
title_font = pygame.font.SysFont(None, 64)
small_font = pygame.font.SysFont(None, 34)
tiny_font = pygame.font.SysFont(None, 22)


def say(text, font, color, pos, left=False):
    """Writes text on the screen. pos = middle of the text (or top-left if left=True)."""
    img = font.render(text, True, color)
    screen.blit(img, img.get_rect(topleft=pos) if left else img.get_rect(center=pos))


# =====================================================================
#  DRAWING  -  each item is drawn from simple shapes inside a box "r"
# =====================================================================
def draw_glow(center, radius, color, strength=70):
    """A soft glow that pulses slowly. Used behind food."""
    big = int(radius * (1 + 0.15 * math.sin(pygame.time.get_ticks() / 250)))
    glow = pygame.Surface((big * 2, big * 2), pygame.SRCALPHA)
    for i in range(5, 0, -1):                 # big faint circle first, small bright last
        alpha = int(strength * (6 - i) / 5)
        pygame.draw.circle(glow, (*color, alpha), (big, big), int(big * i / 5))
    screen.blit(glow, (center[0] - big, center[1] - big))


def draw_plankton(r):                         # FOOD: green glowing bubble
    draw_glow(r.center, 30, (120, 255, 160))
    pygame.draw.ellipse(screen, (110, 230, 150), r)
    pygame.draw.ellipse(screen, (170, 255, 200), r.inflate(-8, -8))
    pygame.draw.circle(screen, WHITE, (r.centerx - 4, r.centery - 4), 3)   # shine
    pygame.draw.ellipse(screen, WHITE, r, 2)


def draw_shell(r):                            # FOOD: pink glowing shell
    draw_glow(r.center, 34, (255, 190, 210))
    cx, base_y, rad = r.centerx, r.bottom - 6, r.w // 2
    pygame.draw.ellipse(screen, (230, 130, 160), (cx - 7, base_y - 3, 14, 9))   # bottom
    points = [(cx, base_y)]
    for angle in range(-170, -9, 10):         # fan-shaped top
        a = math.radians(angle)
        points.append((cx + math.cos(a) * rad, base_y + math.sin(a) * rad))
    pygame.draw.polygon(screen, (255, 170, 190), points)
    for p in points[2:-1:2]:                  # ribs
        pygame.draw.line(screen, (255, 225, 235), (cx, base_y), p, 2)
    pygame.draw.polygon(screen, WHITE, points, 2)


def draw_shark(r):                            # MONSTER: grey shark with teeth
    fin, dark = (80, 98, 115), (60, 75, 90)
    pygame.draw.polygon(screen, fin, [(r.right - 6, r.centery), (r.right + 12, r.top - 2), (r.right + 4, r.centery), (r.right + 12, r.bottom + 2)])  # tail
    pygame.draw.polygon(screen, fin, [(r.centerx - 10, r.top + 5), (r.centerx + 4, r.top - 14), (r.centerx + 14, r.top + 6)])                     # back fin
    pygame.draw.ellipse(screen, (95, 115, 135), r)                                      # body
    pygame.draw.ellipse(screen, (205, 220, 230), (r.left + 8, r.centery + 3, r.w - 22, r.h // 2 - 5))  # belly
    pygame.draw.ellipse(screen, dark, r, 2)
    pygame.draw.polygon(screen, fin, [(r.centerx - 2, r.centery + 12), (r.centerx - 16, r.bottom + 8), (r.centerx + 10, r.centery + 14)])      # side fin
    for i in range(3):                        # gills
        pygame.draw.line(screen, dark, (r.left + 38 + i * 4, r.centery - 6), (r.left + 36 + i * 4, r.centery + 4), 2)
    pygame.draw.circle(screen, WHITE, (r.left + 20, r.centery - 6), 5)                  # eye
    pygame.draw.circle(screen, (0, 0, 0), (r.left + 19, r.centery - 6), 2)
    pygame.draw.line(screen, (40, 50, 60), (r.left + 13, r.centery - 15), (r.left + 27, r.centery - 9), 3)  # angry eyebrow
    pygame.draw.line(screen, (40, 50, 60), (r.left + 6, r.centery + 7), (r.left + 34, r.centery + 11), 2)   # mouth
    for i in range(5):                        # teeth
        x = r.left + 9 + i * 6
        y = r.centery + 8 + int((x - r.left - 6) * 0.14)
        pygame.draw.polygon(screen, WHITE, [(x, y), (x + 5, y + 1), (x + 2, y + 6)])


def draw_jellyfish(r):                        # MONSTER: purple jellyfish, wavy tentacles
    t = pygame.time.get_ticks()
    color, dark = (190, 90, 230), (120, 50, 170)
    dome_h = int(r.h * 0.55)
    for i in range(4):                        # tentacles wave using sin()
        x = r.x + 7 + i * (r.w - 14) // 3
        pts = [(x + int(3 * math.sin(t / 200 + s + i)), r.y + dome_h + s * (r.h - dome_h) // 6) for s in range(7)]
        pygame.draw.lines(screen, (160, 70, 200), False, pts, 3)
    dome = pygame.Rect(r.x, r.y, r.w, dome_h)
    pygame.draw.ellipse(screen, color, dome)
    pygame.draw.ellipse(screen, (225, 160, 250), (r.x + 8, r.y + 5, r.w // 3, 8))      # shine
    for i in range(5):                        # frilly edge
        pygame.draw.circle(screen, color, (r.x + 5 + i * (r.w - 10) // 4, r.y + dome_h - 2), 5)
    pygame.draw.ellipse(screen, dark, dome, 2)
    ey = r.y + dome_h // 2 + 2
    for side in (-1, 1):                      # two angry eyes
        pygame.draw.circle(screen, WHITE, (r.centerx + 8 * side, ey), 4)
        pygame.draw.circle(screen, (0, 0, 0), (r.centerx + 8 * side, ey + 1), 2)
        pygame.draw.line(screen, dark, (r.centerx + 13 * side, ey - 7), (r.centerx + 4 * side, ey - 3), 3)


def draw_puffer(r):                           # MONSTER: spiky yellow pufferfish
    cx, cy, rad = r.centerx, r.centery, r.w // 2 - 8
    for angle in range(0, 360, 30):           # 12 spikes around the body
        p = lambda deg, dist: (cx + math.cos(math.radians(deg)) * dist, cy + math.sin(math.radians(deg)) * dist)
        pygame.draw.polygon(screen, (205, 130, 20), [p(angle - 9, rad), p(angle, rad + 8), p(angle + 9, rad)])
    pygame.draw.circle(screen, (240, 200, 40), (cx, cy), rad)                          # body
    pygame.draw.ellipse(screen, (255, 235, 150), (cx - rad + 5, cy + 2, 2 * rad - 10, rad - 3))   # belly
    pygame.draw.circle(screen, (180, 110, 10), (cx, cy), rad, 2)
    pygame.draw.circle(screen, WHITE, (cx - 6, cy - 3), 5)                             # eye
    pygame.draw.circle(screen, (0, 0, 0), (cx - 7, cy - 3), 2)
    pygame.draw.line(screen, (90, 50, 0), (cx - 13, cy - 11), (cx - 2, cy - 7), 3)     # angry eyebrow
    pygame.draw.polygon(screen, WHITE, [(cx - rad + 3, cy + 8), (cx - rad + 6, cy + 8), (cx - rad + 4, cy + 12)])  # tooth


def draw_potion(r):                           # POWER-UP: golden potion bottle, glows extra bright
    draw_glow(r.center, 38, (255, 215, 60), 90)
    cx = r.centerx
    pygame.draw.ellipse(screen, (255, 170, 30), (r.left, r.top + 14, r.w, r.h - 14))   # bottle
    pygame.draw.rect(screen, (255, 230, 120), (cx - 5, r.top + 4, 10, 14))             # neck
    pygame.draw.rect(screen, (150, 90, 40), (cx - 6, r.top, 12, 6), border_radius=2)   # cork
    pygame.draw.ellipse(screen, (255, 240, 170), (r.left + 5, r.top + 20, 6, 10))      # shine
    pygame.draw.ellipse(screen, WHITE, (r.left, r.top + 14, r.w, r.h - 14), 2)


def draw_shield(r):
    """A golden bubble around the fish while the shield is on."""
    bubble = r.inflate(r.w // 2 + 56, 44)
    s = pygame.Surface(bubble.size, pygame.SRCALPHA)
    pygame.draw.ellipse(s, (255, 240, 120, 45), s.get_rect())         # see-through fill
    pygame.draw.ellipse(s, (255, 230, 80, 200), s.get_rect(), 3)      # bright edge
    screen.blit(s, bubble)


def draw_fish(r, facing):
    """The player's fish. facing = 1 swims right, -1 swims left."""
    t = pygame.time.get_ticks()
    m, pad = r.w // 3, 12                     # margins on the drawing surface (room for tail and fins)
    surf = pygame.Surface((r.w + 2 * m, r.h + 2 * pad), pygame.SRCALPHA)
    cy = pad + r.h // 2
    orange, dark = (255, 140, 40), (225, 85, 15)
    # tail (wags with sin) and fins
    wag, th = int(4 * math.sin(t / 120)), r.h // 2 + 4
    pygame.draw.polygon(surf, dark, [(m + 6, cy), (m - m, cy - th + wag), (m - m + m // 3, cy + wag // 2), (m - m, cy + th + wag)])
    pygame.draw.polygon(surf, dark, [(m + int(r.w * .28), pad + 3), (m + int(r.w * .42), 1), (m + int(r.w * .72), pad + 4)])                 # top fin
    pygame.draw.polygon(surf, dark, [(m + int(r.w * .35), pad + r.h - 3), (m + int(r.w * .45), pad + r.h + 10), (m + int(r.w * .62), pad + r.h - 3)])  # bottom fin
    # body, belly, scales, outline
    body = pygame.Rect(m, pad, r.w, r.h)
    pygame.draw.ellipse(surf, orange, body)
    pygame.draw.ellipse(surf, (255, 205, 120), (m + 6, pad + int(r.h * .58), r.w - 16, int(r.h * .32)))
    for fx, fy in ((.38, -.12), (.38, .18), (.52, .03)):
        pygame.draw.circle(surf, (235, 110, 30), (m + int(r.w * fx), cy + int(r.h * fy)), max(3, r.h // 8), 1)
    pygame.draw.ellipse(surf, dark, body, 2)
    # gill line, eye, mouth
    pygame.draw.arc(surf, dark, (m + int(r.w * .58), pad + 4, int(r.w * .2), r.h - 8), math.radians(90), math.radians(270), 2)
    ex, ey, er = m + int(r.w * .78), cy - r.h // 8, max(4, r.h // 6)
    pygame.draw.circle(surf, WHITE, (ex, ey), er)
    pygame.draw.circle(surf, (0, 0, 0), (ex + 1, ey), max(2, er // 2))
    pygame.draw.line(surf, dark, (m + r.w - 3, cy + 3), (m + r.w - 9, cy + 4), 2)
    if facing == -1:                          # swimming left? flip the picture
        surf = pygame.transform.flip(surf, True, False)
    screen.blit(surf, (r.left - m, r.top - pad))


# =====================================================================
#  ITEMS  -  everything that can fall.  kind = "food", "danger" or "potion"
#  Add a new one with one line!  size = (width, height)
# =====================================================================
ITEMS = {
    "Plankton":   {"kind": "food",   "points": 10, "size": (26, 26), "draw": draw_plankton},
    "Shell":      {"kind": "food",   "points": 25, "size": (36, 32), "draw": draw_shell},
    "Potion":     {"kind": "potion", "points": 0,  "size": (26, 40), "draw": draw_potion},
    "Shark":      {"kind": "danger", "points": 0,  "size": (80, 40), "draw": draw_shark},
    "Jellyfish":  {"kind": "danger", "points": 0,  "size": (42, 52), "draw": draw_jellyfish},
    "Pufferfish": {"kind": "danger", "points": 0,  "size": (48, 48), "draw": draw_puffer},
}
FOODS = [n for n, i in ITEMS.items() if i["kind"] == "food"]
DANGERS = [n for n, i in ITEMS.items() if i["kind"] == "danger"]
POTIONS = [n for n, i in ITEMS.items() if i["kind"] == "potion"]


def draw_item(item):
    """Draws an item. Monsters get a red ! above them."""
    info = ITEMS[item["name"]]
    info["draw"](item["rect"])
    if info["kind"] == "danger":
        say("!", small_font, RED, (item["rect"].centerx, item["rect"].top - 12))


# =====================================================================
#  GAME HELPERS
# =====================================================================
def padded(rect):
    """A rect with a gap around it (also covers shark tails and fins)."""
    return rect.inflate(GAP, GAP)


def make_item():
    """Makes one falling item. Returns None if there's no free space for it."""
    roll = random.random()                    # decide: monster, potion or food
    pool = DANGERS if roll < DANGER_CHANCE else POTIONS if roll < DANGER_CHANCE + POTION_CHANCE else FOODS
    name = random.choice(pool)
    w, h = ITEMS[name]["size"]
    for _ in range(10):                       # try 10 random spots
        rect = pygame.Rect(random.randint(0, WIDTH - w - 16), -h - 20, w, h)
        if not any(padded(rect).colliderect(padded(o["rect"])) for o in items):
            return {"name": name, "rect": rect, "alive": True, "vx": random.randint(-SIDE_DRIFT, SIDE_DRIFT)}
    return None


def bounce_items(item_list):
    """If two items get too close: push them apart and send them in opposite directions."""
    for i in range(len(item_list)):
        for j in range(i + 1, len(item_list)):
            a, b = item_list[i], item_list[j]
            if padded(a["rect"]).colliderect(padded(b["rect"])):
                left, right = (a, b) if a["rect"].centerx <= b["rect"].centerx else (b, a)
                push = (padded(left["rect"]).right - padded(right["rect"]).left) // 2 + 1
                left["rect"].x -= push
                right["rect"].x += push
                left["rect"].left = max(0, left["rect"].left)          # stay on screen
                right["rect"].right = min(WIDTH, right["rect"].right)
                left["vx"] = -max(1, abs(left["vx"]))                  # left one goes left
                right["vx"] = max(1, abs(right["vx"]))                 # right one goes right


def new_fish():
    """A small fish at the bottom middle of the screen."""
    h = int(START_FISH_WIDTH * 0.7)
    return pygame.Rect(WIDTH // 2 - START_FISH_WIDTH // 2, HEIGHT - h - 10, START_FISH_WIDTH, h)


# =====================================================================
#  GAME VARIABLES  -  things the game remembers
# =====================================================================
state = "start"          # "start" = rules screen, "play" = playing, "over" = FAHHH
player = new_fish()
facing = 1               # 1 = swimming right, -1 = left
items = []               # everything falling right now
bubbles = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(2, 6), random.uniform(0.3, 1.2)] for _ in range(25)]  # [x, y, size, speed]
score = frame_count = message_timer = shield_timer = 0   # shield_timer = frames of shield left
killer = message = ""    # killer = which monster got you, message = pop-up text
running = True


# =====================================================================
#  MAIN LOOP  -  runs 60 times a second: events -> update -> draw
# =====================================================================
while running:

    # ---------- 1. EVENTS: key presses and closing the window ----------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if state == "start" and event.key == pygame.K_SPACE:
                state = "play"
            if state == "over" and event.key == pygame.K_r:        # restart
                player, items, score, frame_count, message, shield_timer = new_fish(), [], 0, 0, "", 0
                state = "play"

    # ---------- 2. UPDATE: move everything ----------
    for bub in bubbles:                       # bubbles always float up
        bub[1] -= bub[3]
        if bub[1] < -10:
            bub[:2] = [random.randint(0, WIDTH), HEIGHT + 10]

    if state == "play":
        # swim with the arrow keys
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player.left > 0:
            player.x -= PLAYER_SPEED
            facing = -1
        if keys[pygame.K_RIGHT] and player.right < WIDTH:
            player.x += PLAYER_SPEED
            facing = 1

        # maybe spawn a new item
        if random.randint(1, SPAWN_CHANCE) == 1:
            new_item = make_item()
            if new_item:
                items.append(new_item)

        # move items down + sideways, bounce off the side walls
        for it in items:
            it["rect"].y += ITEM_SPEED
            it["rect"].x += it["vx"]
            if it["rect"].left < 0:
                it["rect"].left, it["vx"] = 0, abs(it["vx"])
            if it["rect"].right > WIDTH:
                it["rect"].right, it["vx"] = WIDTH, -abs(it["vx"])

        # items bounce off each other so they never touch
        if ITEMS_BOUNCE:
            bounce_items(items)

        # did the fish touch something?
        for it in items:
            if it["rect"].colliderect(player):
                info = ITEMS[it["name"]]
                if info["kind"] == "danger" and shield_timer == 0:    # monster = FAHHH !!
                    state, killer = "over", it["name"]
                elif info["kind"] == "danger":                        # shielded: smash the monster!
                    it["alive"] = False
                    score += SMASH_POINTS
                    message, message_timer = "Smash! +" + str(SMASH_POINTS), 60
                elif info["kind"] == "potion":                        # potion = shield for a while
                    it["alive"] = False
                    shield_timer = SHIELD_SECONDS * FPS
                    message, message_timer = "SUPER SHIELD!", 90
                else:                                     # food = eat it, score, grow
                    it["alive"] = False
                    score += info["points"]
                    message, message_timer = "Yum! +" + str(info["points"]), 60
                    if player.w < MAX_FISH_WIDTH:
                        keep = player.midbottom           # grow but stay in the same spot
                        player.w += GROW_PER_FOOD
                        player.h = int(player.w * 0.7)
                        player.midbottom = keep
                        player.clamp_ip(screen.get_rect())

        # remove eaten food and items that fell off the screen
        items = [it for it in items if it["alive"] and it["rect"].y < HEIGHT]

        frame_count += 1
        if frame_count % 30 == 0:             # +1 point every half second alive
            score += 1
        message_timer = max(0, message_timer - 1)
        shield_timer = max(0, shield_timer - 1)

    # ---------- 3. DRAW: paint everything (always happens) ----------
    screen.fill(WATER)
    for bub in bubbles:
        pygame.draw.circle(screen, (150, 200, 255), (int(bub[0]), int(bub[1])), bub[2], 1)
    for it in items:
        draw_item(it)
    draw_fish(player, facing)
    if shield_timer > 0 and (shield_timer > 120 or shield_timer // 6 % 2 == 0):   # blinks when running out
        draw_shield(player)

    # score, fish size, hint
    say("Score: " + str(score), tiny_font, WHITE, (10, 8), left=True)
    say("Fish size: " + str((player.w - START_FISH_WIDTH) // GROW_PER_FOOD + 1), tiny_font, GOLD, (10, 28), left=True)
    if shield_timer > 0:
        say("SUPER SHIELD: " + str(shield_timer // FPS + 1) + "s", tiny_font, (255, 230, 80), (10, 48), left=True)
    say("Eat glowing food.  Avoid the ! monsters.", tiny_font, (170, 210, 240), (WIDTH - 300, 8), left=True)
    if message_timer > 0 and state == "play":
        say(message, small_font, GOLD, (WIDTH // 2, 70))      # "Yum! +10"

    # start screen: explains the rules
    if state == "start":
        panel = pygame.Rect(60, 50, WIDTH - 120, HEIGHT - 100)
        pygame.draw.rect(screen, (5, 30, 60), panel, border_radius=14)
        pygame.draw.rect(screen, GOLD, panel, 3, border_radius=14)
        say("OCEAN MUNCH", title_font, GOLD, (WIDTH // 2, 90))
        rules = [("LEFT / RIGHT arrows = swim", WHITE),
                 ("EAT glowing plankton and shells = grow", (120, 255, 160)),
                 ("AVOID sharks, jellyfish, puffers (marked !)", (255, 120, 120)),
                 ("Touch a monster = FAHHH !!", RED),
                 ("Golden POTION = shield, monsters can't hurt you", (255, 230, 80)),
                 ("Press SPACE to start", GOLD)]
        for n, (text, color) in enumerate(rules):
            say(text, small_font, color, (WIDTH // 2, 138 + n * 38))

    # game over screen
    if state == "over":
        say("FAHHH !!", big_font, RED, (WIDTH // 2, 130))
        say(killer + " got you! Try Again - press R", small_font, RED, (WIDTH // 2, 200))
        say("Score: " + str(score), small_font, RED, (WIDTH // 2, 245))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()