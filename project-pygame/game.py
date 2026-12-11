import array
import math
import random
import pygame

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

WIDTH, HEIGHT = 1024, 640
HALF_W, HALF_H = WIDTH // 2, HEIGHT // 2
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
pygame.display.set_caption("Aether Arena 3D: 100-Level Championship (Pure Pygame)")
clock = pygame.time.Clock()

font_xs = pygame.font.SysFont("consolas", 13, bold=True)
font_sm = pygame.font.SysFont("consolas", 16, bold=True)
font_md = pygame.font.SysFont("consolas", 24, bold=True)
font_lg = pygame.font.SysFont("consolas", 44, bold=True)

# --- 1. PROCEDURAL 16-BIT COMBAT AUDIO ---
def make_sound(f1, f2, dur, vol=0.24, wave="sine"):
    sr = 22050
    n = int(sr * dur)
    buf = array.array("h")
    for i in range(n):
        t = i / sr
        p = i / n
        freq = f1 + (f2 - f1) * p
        env = (1.0 - p) ** 1.4
        if wave == "sine":
            val = math.sin(2 * math.pi * freq * t)
        elif wave == "square":
            val = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        else:
            val = random.uniform(-1.0, 1.0)
        buf.append(int(val * env * vol * 32767))
    return pygame.mixer.Sound(buffer=buf)

SND_JAB = make_sound(320, 95, 0.11, 0.22, "noise")
SND_HEAVY = make_sound(210, 52, 0.22, 0.32, "square")
SND_PARRY = make_sound(780, 1480, 0.18, 0.26, "sine")
SND_BLOCK = make_sound(180, 110, 0.10, 0.20, "square")
SND_KO = make_sound(160, 36, 0.38, 0.35, "square")

# --- 2. 10 REALISTIC ARENA BIOMES (Cycling Across All 100 Levels) ---
ARENAS = [
    {"name": "Marble Sun Courtyard", "sky1": (36, 72, 128), "sky2": (165, 205, 235), "floor1": (155, 148, 138), "floor2": (132, 125, 116), "rim": (225, 195, 120)},
    {"name": "Bamboo Mist Dojo", "sky1": (24, 58, 48), "sky2": (118, 168, 142), "floor1": (118, 96, 68), "floor2": (98, 78, 54), "rim": (85, 185, 115)},
    {"name": "Crimson Sunset Pagoda", "sky1": (68, 24, 48), "sky2": (235, 125, 78), "floor1": (122, 88, 82), "floor2": (98, 68, 64), "rim": (255, 135, 80)},
    {"name": "Glacier Summit Ring", "sky1": (22, 46, 86), "sky2": (155, 215, 245), "floor1": (185, 212, 228), "floor2": (158, 188, 208), "rim": (95, 225, 255)},
    {"name": "Obsidian Volcano Pit", "sky1": (42, 14, 16), "sky2": (165, 52, 28), "floor1": (64, 58, 62), "floor2": (48, 44, 48), "rim": (255, 95, 45)},
]

def build_arena_backdrop(arena):
    surf = pygame.Surface((WIDTH, HEIGHT)).convert()
    s1, s2 = arena["sky1"], arena["sky2"]
    f1, f2 = arena["floor1"], arena["floor2"]
    horizon = HALF_H - 45

    # Atmospheric Sky Gradient
    for y in range(horizon):
        t = y / horizon
        col = (int(s1[0] + (s2[0] - s1[0]) * t), int(s1[1] + (s2[1] - s1[1]) * t), int(s1[2] + (s2[2] - s1[2]) * t))
        pygame.draw.line(surf, col, (0, y), (WIDTH, y))

    # Distant Mountain / Temple Silhouette
    pts = [(0, horizon)]
    rng = random.Random(sum(s1))
    for x in range(0, WIDTH + 80, 80):
        pts.append((x, horizon - rng.randint(25, 85)))
    pts.append((WIDTH, horizon))
    pygame.draw.polygon(surf, (int(s1[0] * 0.75), int(s1[1] * 0.75), int(s1[2] * 0.75)), pts)

    # 3D Perspective Tiled Arena Floor
    for y in range(horizon, HEIGHT):
        t = (y - horizon) / (HEIGHT - horizon)
        row_col = (
            int(f2[0] + (f1[0] - f2[0]) * t),
            int(f2[1] + (f1[1] - f2[1]) * t),
            int(f2[2] + (f1[2] - f2[2]) * t),
        )
        pygame.draw.line(surf, row_col, (0, y), (WIDTH, y))

    # Perspective Floor Grid Lines for strong 3D depth cues
    for gx in range(-900, 901, 150):
        top_x = HALF_W + int(gx * 0.28)
        bot_x = HALF_W + int(gx * 1.15)
        pygame.draw.line(surf, (int(f2[0] * 0.72), int(f2[1] * 0.72), int(f2[2] * 0.72)), (top_x, horizon), (bot_x, HEIGHT), 2)

    for row_t in [0.12, 0.28, 0.48, 0.72, 0.96]:
        ry = horizon + int((HEIGHT - horizon) * row_t)
        pygame.draw.line(surf, (int(f2[0] * 0.75), int(f2[1] * 0.75), int(f2[2] * 0.75)), (0, ry), (WIDTH, ry), 2)

    # Arena Glowing Boundary Ring
    pygame.draw.ellipse(surf, arena["rim"], (60, horizon + 18, WIDTH - 120, HEIGHT - horizon - 28), 4)
    return surf

BACKDROPS = [build_arena_backdrop(a) for a in ARENAS]

# --- 3. 3D PROJECTION & REALISTIC SHADED HUMANOID RIG ---
FOV = 560.0
CAM_Y = 145.0
CAM_Z = -340.0

def project_3d(x, y, z):
    dz = z - CAM_Z
    if dz <= 20:
        return None
    scale = FOV / dz
    sx = int(HALF_W + x * scale)
    sy = int((HALF_H - 45) + (CAM_Y - y) * scale)
    return sx, sy, scale

def draw_3d_fighter(surf, f, t_now):
    proj_ground = project_3d(f["x"], 0.0, f["z"])
    proj_body = project_3d(f["x"], f["y"], f["z"])
    if not proj_ground or not proj_body:
        return

    gx, gy, g_sc = proj_ground
    bx, by, sc = proj_body

    # 1. Realistic Soft Ground Shadow (shrinks as fighter jumps higher)
    sh_factor = max(0.35, 1.0 - f["y"] / 260.0)
    sh_w = max(14, int(92 * g_sc * sh_factor))
    sh_h = max(6, int(28 * g_sc * sh_factor))
    sh_surf = pygame.Surface((sh_w, sh_h), pygame.SRCALPHA)
    pygame.draw.ellipse(sh_surf, (12, 14, 18, 135), (0, 0, sh_w, sh_h))
    surf.blit(sh_surf, (gx - sh_w // 2, gy - sh_h // 2))

    # Scale dimensions by 3D perspective & boss multiplier
    size_m = f["scale"]
    w = max(12, int(54 * sc * size_m))
    h = max(28, int(148 * sc * size_m))
    facing = 1 if f["facing"] >= 0 else -1

    # Idle breathing & walk stride animation
    breath = math.sin(t_now * 5.0 + f["x"] * 0.02) * 3 * sc
    stride = math.sin(f["walk_phase"]) * 16 * sc if f["moving"] else 0

    # Color Palette (Lit side, Shaded side, Rim highlight)
    c_main = (255, 255, 255) if f["hurt_timer"] > 0 else f["color"]
    c_dark = tuple(max(0, int(c * 0.58)) for c in c_main)
    c_light = tuple(min(255, int(c * 1.28 + 25)) for c in c_main)
    skin = (232, 188, 152) if f["hurt_timer"] <= 0 else (255, 220, 220)
    skin_dark = (182, 138, 108)

    hip_y = by - int(h * 0.42)
    shoulder_y = by - int(h * 0.78 - breath)
    head_y = by - int(h * 0.92 - breath)

    # 2. Legs (Back leg shaded, Front leg lit)
    leg_w = max(4, int(w * 0.28))
    back_foot = (bx - int(stride * 0.6), by)
    front_foot = (bx + int(stride * 0.6), by)
    pygame.draw.line(surf, c_dark, (bx - leg_w // 2, hip_y), back_foot, leg_w)
    pygame.draw.line(surf, c_main, (bx + leg_w // 2, hip_y), front_foot, leg_w)

    # 3. Shaded 3D Torso (Dual-tone cylinder effect)
    torso_w = int(w * 0.76)
    torso_h = max(8, hip_y - shoulder_y)
    pygame.draw.rect(surf, c_dark, (bx - torso_w // 2, shoulder_y, torso_w, torso_h), border_radius=max(3, int(6 * sc)))
    pygame.draw.rect(surf, c_main, (bx - torso_w // 2, shoulder_y, torso_w // 2 + 2, torso_h), border_radius=max(3, int(6 * sc)))
    # Belt / Sash
    pygame.draw.rect(surf, (32, 34, 42), (bx - torso_w // 2, hip_y - max(3, int(6 * sc)), torso_w, max(4, int(8 * sc))))

    # 4. Head & Rim Highlight
    head_r = max(5, int(w * 0.27))
    pygame.draw.circle(surf, skin_dark, (bx, head_y), head_r)
    pygame.draw.circle(surf, skin, (bx - facing * max(1, head_r // 5), head_y - 1), max(4, int(head_r * 0.88)))
    # Headband / Visor
    pygame.draw.rect(surf, f["accent"], (bx - head_r, head_y - head_r // 2, head_r * 2, max(2, head_r // 3)))

    # 5. Dynamic Arms, Guard Shield, or Attack Strike Extension
    arm_w = max(3, int(w * 0.22))
    punch_ext = 0
    if f["attack_timer"] > 0:
        prog = math.sin((1.0 - f["attack_timer"] / f["attack_dur"]) * math.pi)
        reach = 1.45 if f["attack_kind"] == "heavy" else 1.05
        punch_ext = int(w * reach * prog)

    # Rear guard arm
    pygame.draw.line(surf, skin_dark, (bx - facing * (torso_w // 3), shoulder_y + 4), (bx + facing * int(w * 0.35), shoulder_y + int(h * 0.14)), arm_w)

    # Lead striking arm + Glowing Aether Fist
    fist_x = bx + facing * (int(w * 0.48) + punch_ext)
    fist_y = shoulder_y + (int(h * 0.05) if punch_ext > 0 else int(h * 0.16))
    pygame.draw.line(surf, skin, (bx + facing * (torso_w // 3), shoulder_y + 4), (fist_x, fist_y), arm_w)

    glove_r = max(4, int(w * 0.20))
    pygame.draw.circle(surf, f["accent"], (fist_x, fist_y), glove_r)
    if punch_ext > w * 0.4:
        # Energy Shockwave Trail on Strike
        trail_col = (255, 195, 65) if f["attack_kind"] == "heavy" else (90, 245, 255)
        pygame.draw.circle(surf, trail_col, (fist_x + facing * glove_r, fist_y), int(glove_r * 1.4), 2)

    # 6. Hexagonal Aether Block Bubble
    if f["blocking"]:
        sh_rad = max(14, int(h * 0.56))
        shield_surf = pygame.Surface((sh_rad * 2, sh_rad * 2), pygame.SRCALPHA)
        pygame.draw.circle(shield_surf, (80, 225, 255, 65), (sh_rad, sh_rad), sh_rad)
        pygame.draw.circle(shield_surf, (180, 250, 255, 195), (sh_rad, sh_rad), sh_rad, 3)
        surf.blit(shield_surf, (bx - sh_rad, by - h // 2 - sh_rad))

    # 7. Stun Stars Above Head
    if f["stun_timer"] > 0:
        for i in range(3):
            ang = t_now * 6 + i * 2.09
            sx = bx + int(math.cos(ang) * head_r * 1.3)
            sy = head_y - head_r - 8 + int(math.sin(ang) * 4)
            pygame.draw.circle(surf, (255, 235, 80), (sx, sy), 3)

# --- 4. 100-LEVEL PROGRESSION GENERATOR ---
TITLES = ["Contender", "Brawler", "Striker", "Vanguard", "Gladiator", "Shadow Monk", "Iron Warden", "Storm Blade", "Astral Lord", "Sovereign"]

def create_level(lvl):
    lvl = max(1, min(100, lvl))
    arena_idx = ((lvl - 1) // 10) % len(ARENAS)
    is_titan = (lvl % 10 == 0)
    is_miniboss = (lvl % 5 == 0) and not is_titan

    tier = (lvl - 1) // 10
    rank_name = TITLES[tier]
    if is_titan:
        opp_name = f"TITAN {rank_name.upper()} (LVL {lvl})"
        opp_col = (195, 55, 85)
        opp_acc = (255, 215, 75)
        opp_scale = 1.24
    elif is_miniboss:
        opp_name = f"ELITE {rank_name.upper()} (LVL {lvl})"
        opp_col = (135, 65, 195)
        opp_acc = (255, 110, 220)
        opp_scale = 1.12
    else:
        opp_name = f"{rank_name} #{lvl}"
        rng = random.Random(lvl * 31)
        opp_col = (rng.randint(70, 210), rng.randint(60, 180), rng.randint(80, 220))
        opp_acc = (255, 95, 95)
        opp_scale = 1.0

    opp_max_hp = 90 + lvl * 6 + (80 if is_titan else 35 if is_miniboss else 0)
    opp_dmg_mult = 0.85 + lvl * 0.014

    player = {
        "x": -180.0,
        "y": 0.0,
        "z": 40.0,
        "vy": 0.0,
        "facing": 1,
        "hp": 150.0,
        "max_hp": 150.0,
        "stamina": 100.0,
        "color": (55, 135, 225),
        "accent": (90, 245, 255),
        "scale": 1.0,
        "moving": False,
        "walk_phase": 0.0,
        "blocking": False,
        "block_start": 0.0,
        "attack_timer": 0.0,
        "attack_dur": 0.22,
        "attack_kind": "jab",
        "hit_done": False,
        "hurt_timer": 0.0,
        "stun_timer": 0.0,
        "combo": 0,
    }

    enemy = {
        "name": opp_name,
        "x": 180.0,
        "y": 0.0,
        "z": 40.0,
        "vy": 0.0,
        "facing": -1,
        "hp": float(opp_max_hp),
        "max_hp": float(opp_max_hp),
        "dmg_mult": opp_dmg_mult,
        "speed": 175.0 + min(145.0, lvl * 1.4),
        "ai_cd": 0.6,
        "color": opp_col,
        "accent": opp_acc,
        "scale": opp_scale,
        "moving": False,
        "walk_phase": 0.0,
        "blocking": False,
        "attack_timer": 0.0,
        "attack_dur": 0.26,
        "attack_kind": "jab",
        "hit_done": False,
        "hurt_timer": 0.0,
        "stun_timer": 0.0,
    }

    return arena_idx, player, enemy

current_level = 1
highest_unlocked = 1
status = "menu"  # menu, fighting, round_win, champion, defeated
arena_idx, player, enemy = create_level(current_level)
particles = []
shake = 0.0
hit_stop = 0.0
banner_timer = 2.0

def spawn_sparks(x, y, z, col, count=16):
    proj = project_3d(x, y + 70, z)
    if not proj:
        return
    sx, sy, _ = proj
    for _ in range(count):
        ang = random.uniform(0, math.tau)
        spd = random.uniform(90, 290)
        particles.append({"x": float(sx), "y": float(sy), "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd - 70, "life": random.uniform(0.25, 0.55), "col": col})

def start_attack(fighter, kind):
    if fighter["attack_timer"] > 0 or fighter["stun_timer"] > 0 or fighter["blocking"]:
        return
    if kind == "heavy":
        if fighter == player and player["stamina"] < 25:
            return
        if fighter == player:
            player["stamina"] -= 25
        fighter["attack_dur"] = 0.34
        fighter["attack_timer"] = 0.34
        fighter["attack_kind"] = "heavy"
        SND_HEAVY.play()
    else:
        fighter["attack_dur"] = 0.20
        fighter["attack_timer"] = 0.20
        fighter["attack_kind"] = "jab"
        SND_JAB.play()
    fighter["hit_done"] = False

# --- 5. MAIN 60 FPS GAME LOOP ---
running = True
while running:
    dt = min(0.05, clock.tick(60) / 1000.0)
    t_now = pygame.time.get_ticks() / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False
        elif event.type == pygame.KEYDOWN:
            if status == "menu" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                status = "fighting"
                banner_timer = 2.0
            elif status == "round_win" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                current_level += 1
                highest_unlocked = max(highest_unlocked, current_level)
                arena_idx, player, enemy = create_level(current_level)
                status = "fighting"
                banner_timer = 2.0
            elif status in ("defeated", "champion") and event.key == pygame.K_r:
                if status == "champion":
                    current_level = 1
                arena_idx, player, enemy = create_level(current_level)
                status = "fighting"
                banner_timer = 2.0
            elif status == "fighting":
                if event.key == pygame.K_j:
                    start_attack(player, "jab")
                elif event.key == pygame.K_k:
                    start_attack(player, "heavy")
                elif event.key == pygame.K_SPACE and player["y"] == 0 and player["stun_timer"] <= 0:
                    player["vy"] = 480.0
                # Quick Level Skip (+10 Levels) for testing higher tiers
                elif event.key == pygame.K_n and current_level < 100:
                    current_level = min(100, current_level + 10)
                    arena_idx, player, enemy = create_level(current_level)
                    banner_timer = 2.0
        elif event.type == pygame.MOUSEBUTTONDOWN and status == "fighting":
            if event.button == 1:
                start_attack(player, "jab")
            elif event.button == 3:
                start_attack(player, "heavy")

    # --- UPDATE ---
    shake = max(0.0, shake - dt)
    banner_timer = max(0.0, banner_timer - dt)

    if hit_stop > 0:
        hit_stop -= dt
    elif status == "fighting":
        keys = pygame.key.get_pressed()

        # Player Timers & Stamina
        player["hurt_timer"] = max(0.0, player["hurt_timer"] - dt)
        player["stun_timer"] = max(0.0, player["stun_timer"] - dt)
        player["attack_timer"] = max(0.0, player["attack_timer"] - dt)
        player["stamina"] = min(100.0, player["stamina"] + 18.0 * dt)

        # Block (L or Left Shift)
        want_block = (keys[pygame.K_l] or keys[pygame.K_LSHIFT]) and player["attack_timer"] <= 0 and player["stun_timer"] <= 0
        if want_block and not player["blocking"]:
            player["block_start"] = t_now
        player["blocking"] = want_block

        # 3D Arena Movement (A/D = Left/Right, W/S = Depth In/Out)
        player["moving"] = False
        if player["stun_timer"] <= 0 and not player["blocking"]:
            mx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            mz = (keys[pygame.K_w] or keys[pygame.K_UP]) - (keys[pygame.K_s] or keys[pygame.K_DOWN])
            if mx != 0 or mz != 0:
                norm = math.hypot(mx, mz)
                player["x"] += (mx / norm) * 265.0 * dt
                player["z"] += (mz / norm) * 210.0 * dt
                player["moving"] = True
                player["walk_phase"] += 12.0 * dt

        # Gravity & Jumping
        player["y"] += player["vy"] * dt
        if player["y"] > 0:
            player["vy"] -= 1250.0 * dt
        else:
            player["y"] = 0.0
            player["vy"] = 0.0

        # Clamp inside 3D Arena
        player["x"] = max(-360.0, min(360.0, player["x"]))
        player["z"] = max(-110.0, min(260.0, player["z"]))
        player["facing"] = 1 if enemy["x"] >= player["x"] else -1

        # --- ENEMY AI ---
        enemy["hurt_timer"] = max(0.0, enemy["hurt_timer"] - dt)
        enemy["stun_timer"] = max(0.0, enemy["stun_timer"] - dt)
        enemy["attack_timer"] = max(0.0, enemy["attack_timer"] - dt)
        enemy["ai_cd"] = max(0.0, enemy["ai_cd"] - dt)
        enemy["facing"] = 1 if player["x"] >= enemy["x"] else -1
        enemy["moving"] = False

        enemy["y"] += enemy["vy"] * dt
        if enemy["y"] > 0:
            enemy["vy"] -= 1250.0 * dt
        else:
            enemy["y"] = 0.0
            enemy["vy"] = 0.0

        if enemy["stun_timer"] <= 0:
            dx = player["x"] - enemy["x"]
            dz = player["z"] - enemy["z"]
            dist_3d = math.hypot(dx, dz)

            # Higher levels block occasionally when player attacks
            if player["attack_timer"] > 0.12 and dist_3d < 120 and enemy["attack_timer"] <= 0:
                if random.random() < min(0.55, 0.12 + current_level * 0.004):
                    enemy["blocking"] = True
            else:
                enemy["blocking"] = False

            if not enemy["blocking"] and enemy["attack_timer"] <= 0:
                if dist_3d > 92:
                    enemy["x"] += (dx / dist_3d) * enemy["speed"] * dt
                    enemy["z"] += (dz / dist_3d) * (enemy["speed"] * 0.8) * dt
                    enemy["moving"] = True
                    enemy["walk_phase"] += 11.0 * dt
                elif enemy["ai_cd"] <= 0:
                    kind = "heavy" if (player["blocking"] or random.random() < 0.32) else "jab"
                    start_attack(enemy, kind)
                    enemy["ai_cd"] = max(0.32, 1.05 - current_level * 0.006)

        enemy["x"] = max(-360.0, min(360.0, enemy["x"]))
        enemy["z"] = max(-110.0, min(260.0, enemy["z"]))

        # --- 3D HIT DETECTION ---
        for attacker, defender in [(player, enemy), (enemy, player)]:
            if attacker["attack_timer"] > 0 and not attacker["hit_done"]:
                elapsed = attacker["attack_dur"] - attacker["attack_timer"]
                if elapsed >= attacker["attack_dur"] * 0.45:
                    attacker["hit_done"] = True
                    reach_x = 128.0 if attacker["attack_kind"] == "heavy" else 104.0
                    in_front = (defender["x"] - attacker["x"]) * attacker["facing"] > -15
                    if in_front and abs(defender["x"] - attacker["x"]) < reach_x and abs(defender["z"] - attacker["z"]) < 58 and abs(defender["y"] - attacker["y"]) < 75:
                        base_dmg = 24.0 if attacker["attack_kind"] == "heavy" else 12.0
                        if attacker == enemy:
                            base_dmg *= enemy["dmg_mult"]
                        else:
                            player["combo"] += 1
                            base_dmg += min(10.0, player["combo"] * 1.5)

                        # Check Block / Perfect Parry
                        if defender["blocking"] and attacker["attack_kind"] == "jab":
                            if defender == player and (t_now - player["block_start"]) < 0.22:
                                # Perfect Parry!
                                attacker["stun_timer"] = 1.35
                                SND_PARRY.play()
                                spawn_sparks(defender["x"], defender["y"], defender["z"], (90, 245, 255), 22)
                            else:
                                defender["hp"] -= base_dmg * 0.15
                                defender["x"] += attacker["facing"] * 28.0
                                SND_BLOCK.play()
                                spawn_sparks(defender["x"], defender["y"], defender["z"], (160, 230, 255), 10)
                        else:
                            # Clean Hit (Heavy breaks guard!)
                            defender["blocking"] = False
                            defender["hp"] -= base_dmg
                            defender["hurt_timer"] = 0.18
                            defender["x"] += attacker["facing"] * (65.0 if attacker["attack_kind"] == "heavy" else 34.0)
                            if attacker["attack_kind"] == "heavy":
                                defender["vy"] = 240.0
                            if attacker == enemy:
                                player["combo"] = 0
                            shake = 0.15
                            hit_stop = 0.045
                            SND_HEAVY.play()
                            spawn_sparks(defender["x"], defender["y"], defender["z"], (255, 200, 75), 20)

        # Check Round Win / Loss
        if enemy["hp"] <= 0:
            enemy["hp"] = 0
            SND_KO.play()
            spawn_sparks(enemy["x"], enemy["y"], enemy["z"], (255, 225, 90), 35)
            status = "champion" if current_level >= 100 else "round_win"
        elif player["hp"] <= 0:
            player["hp"] = 0
            SND_KO.play()
            status = "defeated"

    # Update Particles
    for p in particles[:]:
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["vy"] += 380.0 * dt
        p["life"] -= dt
        if p["life"] <= 0:
            particles.remove(p)

    # --- 6. RENDER 3D ARENA & DEPTH-SORTED FIGHTERS ---
    sx_off = random.randint(-6, 6) if shake > 0 else 0
    sy_off = random.randint(-6, 6) if shake > 0 else 0

    screen.blit(BACKDROPS[arena_idx], (sx_off, sy_off))

    # Painter's Algorithm: draw fighter further back in Z first
    fighters = sorted([player, enemy], key=lambda f: f["z"], reverse=True)
    for f in fighters:
        draw_3d_fighter(screen, f, t_now)

    for p in particles:
        pygame.draw.circle(screen, p["col"], (int(p["x"] + sx_off), int(p["y"] + sy_off)), 4)

    # --- 7. FIGHTING GAME HUD ---
    # Player HP & Stamina (Top Left)
    pygame.draw.rect(screen, (18, 20, 28), (22, 18, 344, 26), border_radius=5)
    pygame.draw.rect(screen, (55, 195, 245), (24, 20, int(340 * (player["hp"] / player["max_hp"])), 22), border_radius=4)
    screen.blit(font_sm.render(f"CHALLENGER  {int(player['hp'])}/{int(player['max_hp'])}", True, (255, 255, 255)), (32, 22))

    pygame.draw.rect(screen, (18, 20, 28), (22, 48, 224, 14), border_radius=4)
    pygame.draw.rect(screen, (95, 235, 135), (24, 50, int(2.2 * player["stamina"]), 10), border_radius=3)

    # Enemy HP (Top Right)
    pygame.draw.rect(screen, (18, 20, 28), (WIDTH - 366, 18, 344, 26), border_radius=5)
    e_w = int(340 * (enemy["hp"] / enemy["max_hp"]))
    pygame.draw.rect(screen, (235, 65, 85), (WIDTH - 24 - e_w, 20, e_w, 22), border_radius=4)
    e_lbl = font_sm.render(f"{enemy['name']}  {int(enemy['hp'])}", True, (255, 255, 255))
    screen.blit(e_lbl, (WIDTH - 32 - e_lbl.get_width(), 22))

    # Center Level Badge
    lvl_txt = font_md.render(f"LEVEL {current_level} / 100", True, (255, 225, 95))
    screen.blit(lvl_txt, (HALF_W - lvl_txt.get_width() // 2, 16))
    arena_txt = font_xs.render(ARENAS[arena_idx]["name"], True, (230, 235, 245))
    screen.blit(arena_txt, (HALF_W - arena_txt.get_width() // 2, 44))

    if player["combo"] >= 2:
        c_txt = font_md.render(f"{player['combo']} HIT COMBO!", True, (90, 245, 255))
        screen.blit(c_txt, (24, 72))

    # Controls Footer
    ctrl = font_xs.render("WASD/Arrows: 3D Move | Space: Jump | J/Left-Click: Jab | K/Right-Click: Heavy | L/Shift: Block | N: +10 Levels", True, (235, 240, 245))
    screen.blit(ctrl, (HALF_W - ctrl.get_width() // 2, HEIGHT - 24))

    if banner_timer > 0 and status == "fighting":
        b = font_lg.render(f"LEVEL {current_level}: FIGHT!", True, (255, 225, 95))
        screen.blit(b, (HALF_W - b.get_width() // 2, HALF_H - 95))

    # --- 8. OVERLAYS ---
    if status != "fighting":
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((8, 10, 18, 190))
        screen.blit(dim, (0, 0))

        if status == "menu":
            t1 = font_lg.render("AETHER ARENA 3D: 100 TRIALS", True, (90, 245, 255))
            t2 = font_md.render("Battle 100 Escalating Challengers, Mini-Bosses & Titans in 3D!", True, (245, 245, 245))
            t3 = font_md.render("J / Click: Fast Jab  |  K / Right-Click: Heavy Guard-Break  |  L / Shift: Parry", True, (255, 220, 95))
            t4 = font_md.render("Press ENTER to Step Into the Arena", True, (110, 255, 170))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 115))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 40))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 5))
            screen.blit(t4, (HALF_W - t4.get_width() // 2, HALF_H + 65))
        elif status == "round_win":
            t1 = font_lg.render(f"LEVEL {current_level} CLEARED — K.O.!", True, (100, 255, 165))
            t2 = font_md.render(f"Next Challenger: Level {current_level + 1} / 100", True, (245, 245, 245))
            t3 = font_md.render("Press ENTER or SPACE for Next Level", True, (255, 220, 95))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 75))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 5))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 50))
        elif status == "champion":
            t1 = font_lg.render("ALL 100 LEVELS CONQUERED!", True, (255, 225, 95))
            t2 = font_md.render("You are the Undisputed Grandmaster of Aether Arena 3D!", True, (245, 245, 245))
            t3 = font_md.render("Press R to Start a New 100-Level Run  |  ESC to Quit", True, (110, 255, 170))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 75))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 5))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 50))
        else:
            t1 = font_lg.render(f"DEFEATED ON LEVEL {current_level}", True, (255, 75, 90))
            t2 = font_md.render("Tip: Tap Block [L/Shift] right before impact to trigger a Golden Parry!", True, (245, 245, 245))
            t3 = font_md.render(f"Press R to Retry Level {current_level}  |  ESC to Quit", True, (255, 220, 95))
            screen.blit(t1, (HALF_W - t1.get_width() // 2, HALF_H - 75))
            screen.blit(t2, (HALF_W - t2.get_width() // 2, HALF_H - 5))
            screen.blit(t3, (HALF_W - t3.get_width() // 2, HALF_H + 50))

    pygame.display.flip()

pygame.quit()