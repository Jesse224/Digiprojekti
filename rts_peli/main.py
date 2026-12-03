import asyncio
import math
import random
import pygame

# Alustetaan Pygame
pygame.init()
pygame.font.init()

# Ruudun asetukset (+25 % alkuperäisestä 800x600 koosta)
WIDTH, HEIGHT = 1000, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RTS Prototyyppi - Kasvatus ja puolustus")
clock = pygame.time.Clock()

# Yksiköiden hinnat mineraaleina
MELEE_COST = 50
RANGED_COST = 75

# Fontit
font = pygame.font.SysFont(None, 28)
hud_small_font = pygame.font.SysFont(None, 24)
tutorial_body_font = pygame.font.SysFont(None, 27)
tutorial_heading_font = pygame.font.SysFont(None, 32)
title_font = pygame.font.SysFont(None, 58)
button_font = pygame.font.SysFont(None, 34)

# Painikkeiden sijainnit ja koot
RESTART_BUTTON_RECT = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 + 25, 250, 54)
BUY_MELEE_RECT = pygame.Rect(20, HEIGHT - 54, 175, 36)
BUY_RANGED_RECT = pygame.Rect(205, HEIGHT - 54, 175, 36)
HELP_BUTTON_RECT = pygame.Rect(WIDTH - 135, 20, 115, 36)

TUTORIAL_START_RECT = pygame.Rect(WIDTH // 2 - 130, HEIGHT - 120, 260, 52)
TUTORIAL_RESTART_RECT = pygame.Rect(WIDTH // 2 - 115, HEIGHT - 58, 230, 40)

# Värit
BG_COLOR = (30, 30, 35)
MELEE_COLOR = (70, 130, 180)
RANGED_COLOR = (65, 195, 210)
ENEMY_MELEE_COLOR = (210, 55, 55)
ENEMY_RANGED_COLOR = (235, 125, 50)
SELECTED_COLOR = (255, 215, 0)
TARGET_COLOR = (220, 20, 60)
ATTACK_TARGET_COLOR = (255, 110, 30)
MINERAL_COLOR = (0, 200, 150)
TEXT_COLOR = (240, 240, 240)
MUTED_TEXT_COLOR = (185, 192, 205)
DISABLED_TEXT_COLOR = (135, 140, 150)
BOX_BORDER_COLOR = (255, 215, 0)
BOX_FILL_COLOR = (255, 215, 0, 40)
HP_BG_COLOR = (70, 20, 20)
HP_FG_COLOR = (60, 210, 90)
ENEMY_HP_COLOR = (240, 80, 80)
ARROW_COLOR = (255, 235, 140)
SWORD_BLADE_COLOR = (225, 232, 240)
SWORD_GUARD_COLOR = (245, 195, 65)
HILT_COLOR = (120, 75, 40)
BOW_WOOD_COLOR = (165, 105, 50)
BOW_STRING_COLOR = (235, 235, 235)
OVERLAY_COLOR = (10, 10, 14, 195)
TUTORIAL_PANEL_COLOR = (38, 40, 48)
VICTORY_COLOR = (80, 225, 125)
DEFEAT_COLOR = (235, 75, 75)
ACCENT_COLOR = (95, 195, 225)
BUTTON_COLOR = (65, 125, 190)
BUTTON_HOVER_COLOR = (85, 150, 220)
BUTTON_SECONDARY_COLOR = (55, 62, 74)
BUTTON_SECONDARY_HOVER = (72, 82, 98)
BUTTON_DISABLED_COLOR = (45, 50, 60)
BUTTON_BORDER_COLOR = (220, 230, 240)


def rot_pt(cx, cy, local_x, local_y, angle):
    """Kierrättää lokaalin pisteen (local_x, local_y) maailmankoordinaatteihin kulmassa angle."""
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    wx = cx + local_x * cos_a - local_y * sin_a
    wy = cy + local_x * sin_a + local_y * cos_a
    return (int(wx), int(wy))


def draw_sword(surface, x, y, radius, angle, swing_progress=0.0):
    """Piirtää miekan yksikön eteen ja animoi sivalsuliikkeen iskun yhteydessä."""
    swing_offset = math.sin(swing_progress * math.pi) * 0.65 if swing_progress > 0 else 0.0
    a = angle + swing_offset
    reach = radius * 0.65

    grip_start = rot_pt(x, y, reach, 0, a)
    grip_end = rot_pt(x, y, reach + 5, 0, a)
    guard_p1 = rot_pt(x, y, reach + 5, -5, a)
    guard_p2 = rot_pt(x, y, reach + 5, 5, a)
    blade_tip = rot_pt(x, y, reach + 22, 0, a)

    pygame.draw.line(surface, HILT_COLOR, grip_start, grip_end, 3)
    pygame.draw.line(surface, SWORD_GUARD_COLOR, guard_p1, guard_p2, 3)
    pygame.draw.line(surface, SWORD_BLADE_COLOR, grip_end, blade_tip, 3)


def draw_bow(surface, x, y, radius, angle):
    """Piirtää jousipyssyn yksikön eteen."""
    bow_x = radius * 0.78
    top_tip = rot_pt(x, y, bow_x - 3, -11, angle)
    mid_arc = rot_pt(x, y, bow_x + 5, 0, angle)
    bot_tip = rot_pt(x, y, bow_x - 3, 11, angle)

    pygame.draw.lines(surface, BOW_WOOD_COLOR, False, [top_tip, mid_arc, bot_tip], 3)
    pygame.draw.line(surface, BOW_STRING_COLOR, top_tip, bot_tip, 1)


def draw_health_bar(surface, x, y, radius, hp, max_hp, fg_color):
    """Piirtää pienen HP-palkin yksikön yläpuolelle, jos se on ottanut vahinkoa."""
    if hp >= max_hp:
        return
    bar_width = radius * 2
    bar_height = 5
    left = int(x - radius)
    top = int(y - radius - 12)

    pygame.draw.rect(surface, HP_BG_COLOR, (left, top, bar_width, bar_height))
    ratio = max(0.0, hp / max_hp)
    pygame.draw.rect(surface, fg_color, (left, top, int(bar_width * ratio), bar_height))


def configure_combat_stats(entity, unit_type, is_enemy):
    """Asettaa yksikkötyypin (melee / ranged) mukaiset arvot."""
    entity.unit_type = unit_type
    if unit_type == "ranged":
        entity.radius = 18
        entity.speed = 205 if not is_enemy else 125
        entity.max_hp = 70 if not is_enemy else 60
        entity.damage = 14 if not is_enemy else 10
        entity.attack_range = 195
        entity.attack_cooldown = 1.05
        entity.color = ENEMY_RANGED_COLOR if is_enemy else RANGED_COLOR
    else:
        entity.radius = 21
        entity.speed = 225 if not is_enemy else 140
        entity.max_hp = 125 if not is_enemy else 100
        entity.damage = 20 if not is_enemy else 13
        entity.attack_range = 42
        entity.attack_cooldown = 0.72
        entity.color = ENEMY_MELEE_COLOR if is_enemy else MELEE_COLOR
    entity.hp = entity.max_hp


# Resurssiluokka (Mineraali)
class Mineral:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 12
        self.amount = 50


# Pelaajan unitti-luokka
class Unit:
    def __init__(self, x, y, unit_type="melee"):
        self.x = float(x)
        self.y = float(y)
        configure_combat_stats(self, unit_type, is_enemy=False)
        self.attack_timer = 0.0
        self.aim_angle = 0.0
        self.is_selected = False
        self.target_x = self.x
        self.target_y = self.y
        self.target_enemy = None

    def move_toward(self, tx, ty, dist, dt):
        if dist > 2:
            self.aim_angle = math.atan2(ty - self.y, tx - self.x)
            move_distance = self.speed * dt
            if move_distance >= dist:
                self.x = float(tx)
                self.y = float(ty)
            else:
                dx = tx - self.x
                dy = ty - self.y
                self.x += (dx / dist) * move_distance
                self.y += (dy / dist) * move_distance

    def perform_attack(self, enemy, effects_out):
        self.aim_angle = math.atan2(enemy.y - self.y, enemy.x - self.x)
        enemy.hp -= self.damage
        self.attack_timer = self.attack_cooldown
        if self.unit_type == "ranged":
            effects_out.append(((self.x, self.y), (enemy.x, enemy.y), 0.14))

    def update(self, dt, minerals, enemies, effects_out):
        global player_minerals
        if self.attack_timer > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)

        if self.target_enemy is not None and self.target_enemy not in enemies:
            self.target_enemy = None
            self.target_x = self.x
            self.target_y = self.y

        if self.target_enemy is not None:
            dist_to_enemy = math.hypot(self.target_enemy.x - self.x, self.target_enemy.y - self.y)
            if dist_to_enemy <= self.attack_range + self.target_enemy.radius:
                self.aim_angle = math.atan2(self.target_enemy.y - self.y, self.target_enemy.x - self.x)
                if self.attack_timer <= 0:
                    self.perform_attack(self.target_enemy, effects_out)
            else:
                self.move_toward(self.target_enemy.x, self.target_enemy.y, dist_to_enemy, dt)
        else:
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            distance = math.hypot(dx, dy)
            if distance > 2:
                self.move_toward(self.target_x, self.target_y, distance, dt)

            if self.attack_timer <= 0:
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= self.attack_range + e.radius:
                        self.perform_attack(e, effects_out)
                        break

        for m in minerals[:]:
            if math.hypot(self.x - m.x, self.y - m.y) <= self.radius + m.radius:
                minerals.remove(m)
                player_minerals += m.amount

    def draw(self, surface):
        if self.is_selected and self.target_enemy is not None:
            pygame.draw.circle(
                surface,
                ATTACK_TARGET_COLOR,
                (int(self.target_enemy.x), int(self.target_enemy.y)),
                self.target_enemy.radius + 6,
                2,
            )
        elif self.is_selected and math.hypot(self.target_x - self.x, self.target_y - self.y) > 2:
            pygame.draw.circle(
                surface, TARGET_COLOR, (int(self.target_x), int(self.target_y)), 5
            )

        if self.is_selected:
            pygame.draw.circle(
                surface,
                SELECTED_COLOR,
                (int(self.x), int(self.y)),
                self.radius + 4,
                2,
            )

        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)

        if self.unit_type == "ranged":
            draw_bow(surface, self.x, self.y, self.radius, self.aim_angle)
        else:
            swing_window = 0.22
            swing_prog = (
                max(0.0, (self.attack_timer - (self.attack_cooldown - swing_window)) / swing_window)
                if self.attack_timer > self.attack_cooldown - swing_window
                else 0.0
            )
            draw_sword(surface, self.x, self.y, self.radius, self.aim_angle, swing_prog)

        draw_health_bar(surface, self.x, self.y, self.radius, self.hp, self.max_hp, HP_FG_COLOR)


# Vihollisyksikkö ja perus-AI
class Enemy:
    def __init__(self, x, y, unit_type="melee"):
        self.x = float(x)
        self.y = float(y)
        configure_combat_stats(self, unit_type, is_enemy=True)
        self.aggro_range = 280 if unit_type == "ranged" else 250
        self.attack_timer = 0.0
        self.aim_angle = math.pi

    def update(self, dt, units, effects_out):
        if self.attack_timer > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)

        if not units:
            return

        nearest_unit = None
        nearest_dist = float("inf")
        for u in units:
            d = math.hypot(u.x - self.x, u.y - self.y)
            if d < nearest_dist:
                nearest_dist = d
                nearest_unit = u

        if nearest_unit is None:
            return

        if nearest_dist <= self.attack_range + nearest_unit.radius:
            self.aim_angle = math.atan2(nearest_unit.y - self.y, nearest_unit.x - self.x)
            if self.attack_timer <= 0:
                nearest_unit.hp -= self.damage
                self.attack_timer = self.attack_cooldown
                if self.unit_type == "ranged":
                    effects_out.append(((self.x, self.y), (nearest_unit.x, nearest_unit.y), 0.14))
        elif nearest_dist <= self.aggro_range and nearest_dist > 2:
            dx = nearest_unit.x - self.x
            dy = nearest_unit.y - self.y
            self.aim_angle = math.atan2(dy, dx)
            move_dist = min(self.speed * dt, nearest_dist)
            self.x += (dx / nearest_dist) * move_dist
            self.y += (dy / nearest_dist) * move_dist

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        if self.unit_type == "ranged":
            draw_bow(surface, self.x, self.y, self.radius, self.aim_angle)
        else:
            swing_window = 0.22
            swing_prog = (
                max(0.0, (self.attack_timer - (self.attack_cooldown - swing_window)) / swing_window)
                if self.attack_timer > self.attack_cooldown - swing_window
                else 0.0
            )
            draw_sword(surface, self.x, self.y, self.radius, self.aim_angle, swing_prog)
        draw_health_bar(
            surface, self.x, self.y, self.radius, self.hp, self.max_hp, ENEMY_HP_COLOR
        )


def resolve_all_collisions(units, enemies):
    """Estää kaikkien yksiköiden menemisen päällekkäin ja pitää ne kentällä."""
    all_entities = list(units) + list(enemies)
    iterations = 3
    for _ in range(iterations):
        count = len(all_entities)
        for i in range(count):
            e1 = all_entities[i]
            for j in range(i + 1, count):
                e2 = all_entities[j]
                dx = e2.x - e1.x
                dy = e2.y - e1.y
                dist = math.hypot(dx, dy)
                min_dist = e1.radius + e2.radius

                if dist < min_dist:
                    if dist == 0:
                        angle = random.uniform(0, 2 * math.pi)
                        nx, ny = math.cos(angle), math.sin(angle)
                        overlap = min_dist
                    else:
                        nx = dx / dist
                        ny = dy / dist
                        overlap = min_dist - dist

                    push = overlap * 0.5
                    e1.x -= nx * push
                    e1.y -= ny * push
                    e2.x += nx * push
                    e2.y += ny * push

    for entity in all_entities:
        entity.x = max(entity.radius, min(WIDTH - entity.radius, entity.x))
        entity.y = max(entity.radius, min(HEIGHT - entity.radius, entity.y))


def get_selection_rect(start_pos, end_pos):
    """Palauttaa normalisoidun pygame.Rect-suorakulmion riippumatta vetosuunnasta."""
    x1, y1 = start_pos
    x2, y2 = end_pos
    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)
    return pygame.Rect(left, top, width, height)


def unit_in_rect(unit, rect):
    """Tarkistaa, osuuko ympyrän muotoinen unitti valintalaatikkoon."""
    closest_x = max(rect.left, min(unit.x, rect.right))
    closest_y = max(rect.top, min(unit.y, rect.bottom))
    dist = math.hypot(unit.x - closest_x, unit.y - closest_y)
    return dist <= unit.radius


def find_clicked_enemy(pos, enemies):
    for e in enemies:
        if math.hypot(pos[0] - e.x, pos[1] - e.y) <= e.radius:
            return e
    return None


def issue_move_or_attack(pos, selected_units, enemies):
    clicked_enemy = find_clicked_enemy(pos, enemies)
    if clicked_enemy:
        for u in selected_units:
            u.target_enemy = clicked_enemy
    else:
        for u in selected_units:
            u.target_enemy = None
            u.target_x = pos[0] + random.uniform(-15, 15)
            u.target_y = pos[1] + random.uniform(-15, 15)


def try_buy_unit(unit_type):
    """Ostaa uuden yksikön, jos pelaajalla on riittävästi mineraaleja."""
    global player_minerals, units
    cost = MELEE_COST if unit_type == "melee" else RANGED_COST
    if player_minerals < cost:
        return False

    player_minerals -= cost
    spawn_x = 160 + random.uniform(-25, 25)
    spawn_y = HEIGHT // 2 + random.uniform(-50, 50)
    new_unit = Unit(spawn_x, spawn_y, unit_type)
    units.append(new_unit)
    return True


def draw_help_button(surface, mouse_pos):
    """Piirtää pienen ohjenapin pelikentän oikeaan yläkulmaan."""
    hovered = HELP_BUTTON_RECT.collidepoint(mouse_pos)
    bg = BUTTON_HOVER_COLOR if hovered else BUTTON_SECONDARY_COLOR
    pygame.draw.rect(surface, bg, HELP_BUTTON_RECT, border_radius=6)
    pygame.draw.rect(surface, BUTTON_BORDER_COLOR, HELP_BUTTON_RECT, 2, border_radius=6)
    lbl = hud_small_font.render("H: Ohjeet", True, TEXT_COLOR)
    surface.blit(lbl, lbl.get_rect(center=HELP_BUTTON_RECT.center))


def draw_recruit_buttons(surface, mouse_pos, minerals_count):
    """Piirtää pikanapit miekka- ja jousiyksiköiden ostamiseen."""
    buttons = [
        (BUY_MELEE_RECT, f"1: Miekka ({MELEE_COST})", MELEE_COST),
        (BUY_RANGED_RECT, f"2: Jousi ({RANGED_COST})", RANGED_COST),
    ]
    for rect, label, cost in buttons:
        can_afford = minerals_count >= cost
        hovered = can_afford and rect.collidepoint(mouse_pos)
        if not can_afford:
            bg = BUTTON_DISABLED_COLOR
            txt_color = DISABLED_TEXT_COLOR
        else:
            bg = BUTTON_HOVER_COLOR if hovered else BUTTON_COLOR
            txt_color = TEXT_COLOR

        pygame.draw.rect(surface, bg, rect, border_radius=6)
        pygame.draw.rect(surface, BUTTON_BORDER_COLOR, rect, 2, border_radius=6)

        lbl_surf = hud_small_font.render(label, True, txt_color)
        lbl_rect = lbl_surf.get_rect(center=rect.center)
        surface.blit(lbl_surf, lbl_rect)


def draw_tutorial_screen(surface, mouse_pos, has_started):
    """Piirtää aloitus- ja ohjeruudun."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_COLOR)
    surface.blit(overlay, (0, 0))

    panel_rect = pygame.Rect(110, 65, WIDTH - 220, HEIGHT - 130)
    pygame.draw.rect(surface, TUTORIAL_PANEL_COLOR, panel_rect, border_radius=12)
    pygame.draw.rect(surface, BUTTON_BORDER_COLOR, panel_rect, 2, border_radius=12)

    title_text = "RTS peli" if not has_started else "Ohjeet ja tilannekatsaus"
    title_surf = title_font.render(title_text, True, ACCENT_COLOR)
    surface.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 115)))

    intro_surf = tutorial_body_font.render(
        "Pienimuotoinen RTS-prototyyppi: kerää mineraaleja kartan keskeltä, vahvista joukkojasi",
        True,
        TEXT_COLOR,
    )
    intro_surf2 = tutorial_body_font.render(
        "ja kukista vihollisjoukko menettämättä kaikkia omia yksiköitäsi.",
        True,
        TEXT_COLOR,
    )
    surface.blit(intro_surf, intro_surf.get_rect(center=(WIDTH // 2, 168)))
    surface.blit(intro_surf2, intro_surf2.get_rect(center=(WIDTH // 2, 196)))

    controls_title = tutorial_heading_font.render("Ohjaus ja mekaniikat", True, SELECTED_COLOR)
    surface.blit(controls_title, (panel_rect.left + 45, 242))

    lines = [
        "• Valinta: Klikkaa yksikköä tai maalaa useampi hiiren vasemmalla painikkeella.",
        "• Liikkuminen ja hyökkäys: Klikkaa kenttää tai vihollista (vasen tai oikea painike).",
        "• Valinnan poisto: Paina ESC (yksiköt jatkavat annettua liikkumiskäskyä).",
        f"• Yksiköiden osto: Paina 1 (Miekka, {MELEE_COST}) tai 2 (Jousi, {RANGED_COST}) tai käytä alareunan nappeja.",
        "• Joukkotyypit: Miekka unit iskee läheltä, Jousi unit ampuu kaukaa.",
        "• Ohjeruutu: Avaa tai sulje tämä näkymä milloin tahansa painamalla H.",
    ]

    y_pos = 282
    for line in lines:
        line_surf = tutorial_body_font.render(line, True, TEXT_COLOR)
        surface.blit(line_surf, (panel_rect.left + 45, y_pos))
        y_pos += 34

    # Pääpainike: Aloita peli / Jatka peliä
    start_hovered = TUTORIAL_START_RECT.collidepoint(mouse_pos)
    start_bg = BUTTON_HOVER_COLOR if start_hovered else BUTTON_COLOR
    pygame.draw.rect(surface, start_bg, TUTORIAL_START_RECT, border_radius=8)
    pygame.draw.rect(surface, BUTTON_BORDER_COLOR, TUTORIAL_START_RECT, 2, border_radius=8)

    start_label = "Aloita peli" if not has_started else "Jatka peliä"
    start_surf = button_font.render(start_label, True, TEXT_COLOR)
    surface.blit(start_surf, start_surf.get_rect(center=TUTORIAL_START_RECT.center))

    # Jos peli on jo käynnissä, tarjotaan myös selkeä nollausvaihtoehto
    if has_started:
        rst_hovered = TUTORIAL_RESTART_RECT.collidepoint(mouse_pos)
        rst_bg = BUTTON_SECONDARY_HOVER if rst_hovered else BUTTON_SECONDARY_COLOR
        pygame.draw.rect(surface, rst_bg, TUTORIAL_RESTART_RECT, border_radius=8)
        pygame.draw.rect(surface, BUTTON_BORDER_COLOR, TUTORIAL_RESTART_RECT, 2, border_radius=8)
        rst_surf = hud_small_font.render("Aloita alusta", True, TEXT_COLOR)
        surface.blit(rst_surf, rst_surf.get_rect(center=TUTORIAL_RESTART_RECT.center))
    else:
        hint_surf = hud_small_font.render(
            "Paina ENTER tai SPACE aloittaaksesi", True, MUTED_TEXT_COLOR
        )
        surface.blit(hint_surf, hint_surf.get_rect(center=(WIDTH // 2, HEIGHT - 42)))


def create_initial_entities():
    cx, cy = WIDTH // 2, HEIGHT // 2  # Kartan keskipiste (500, 375)
    initial_units = [
        Unit(160, cy - 45, "melee"),
        Unit(160, cy + 45, "melee"),
        Unit(115, cy, "ranged"),
        Unit(210, cy, "ranged"),
    ]
    initial_enemies = [
        Enemy(WIDTH - 220, cy - 110, "melee"),
        Enemy(WIDTH - 220, cy - 35, "melee"),
        Enemy(WIDTH - 220, cy + 35, "melee"),
        Enemy(WIDTH - 220, cy + 110, "melee"),
        Enemy(WIDTH - 145, cy - 75, "ranged"),
        Enemy(WIDTH - 145, cy, "ranged"),
        Enemy(WIDTH - 145, cy + 75, "ranged"),
    ]
    initial_minerals = [
        Mineral(cx, cy),
        Mineral(cx - 55, cy - 45),
        Mineral(cx + 55, cy - 45),
        Mineral(cx - 55, cy + 45),
        Mineral(cx + 55, cy + 45),
    ]
    return initial_units, initial_enemies, initial_minerals


def draw_end_screen(surface, state, mouse_pos):
    """Piirtää voitto- tai häviöruudun ja uudelleenkäynnistyspainikkeen."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_COLOR)
    surface.blit(overlay, (0, 0))

    if state == "victory":
        heading = "VOITIT!"
        heading_color = VICTORY_COLOR
        sub_text = "Kaikki viholliset on kukistettu."
    else:
        heading = "HÄVISIT!"
        heading_color = DEFEAT_COLOR
        sub_text = "Kaikki omat yksikkösi tuhoutuivat."

    title_surf = title_font.render(heading, True, heading_color)
    title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 75))
    surface.blit(title_surf, title_rect)

    sub_surf = font.render(sub_text, True, TEXT_COLOR)
    sub_rect = sub_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 25))
    surface.blit(sub_surf, sub_rect)

    is_hovered = RESTART_BUTTON_RECT.collidepoint(mouse_pos)
    btn_bg = BUTTON_HOVER_COLOR if is_hovered else BUTTON_COLOR

    pygame.draw.rect(surface, btn_bg, RESTART_BUTTON_RECT, border_radius=8)
    pygame.draw.rect(surface, BUTTON_BORDER_COLOR, RESTART_BUTTON_RECT, 2, border_radius=8)

    btn_label = button_font.render("Pelaa uudelleen", True, TEXT_COLOR)
    btn_label_rect = btn_label.get_rect(center=RESTART_BUTTON_RECT.center)
    surface.blit(btn_label, btn_label_rect)

    hint_surf = font.render("Tai paina R käynnistääksesi uudelleen", True, (190, 195, 205))
    hint_rect = hint_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 102))
    surface.blit(hint_surf, hint_rect)


# Peliin liittyvät muuttujat
player_minerals = 0
units, enemies, minerals = create_initial_entities()
shot_effects = []
game_state = "tutorial"  # "tutorial", "playing", "victory", "defeat"
has_started_game = False

# Valintalaatikon tilamuuttujat
is_dragging = False
drag_start = None
drag_current = None
DRAG_THRESHOLD = 6


def reset_game(open_tutorial=False):
    """Nollaa pelin alkutilaan."""
    global player_minerals, units, enemies, minerals, shot_effects, game_state
    global has_started_game, is_dragging, drag_start, drag_current

    player_minerals = 0
    units, enemies, minerals = create_initial_entities()
    shot_effects = []
    is_dragging = False
    drag_start = None
    drag_current = None
    if open_tutorial:
        game_state = "tutorial"
        has_started_game = False
    else:
        game_state = "playing"
        has_started_game = True


def start_or_resume_game():
    """Käynnistää pelin tai jatkaa sitä ohjeruudusta."""
    global game_state, has_started_game
    has_started_game = True
    game_state = "playing"


async def main():
    global player_minerals, units, enemies, minerals, shot_effects, game_state
    global has_started_game, is_dragging, drag_start, drag_current

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if game_state == "tutorial":
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        start_or_resume_game()
                    elif event.key == pygame.K_h and has_started_game:
                        start_or_resume_game()
                elif game_state in ("victory", "defeat") and event.key == pygame.K_r:
                    reset_game(open_tutorial=False)
                elif game_state == "playing":
                    if event.key == pygame.K_h:
                        game_state = "tutorial"
                        is_dragging = False
                        drag_start = None
                        drag_current = None
                    elif event.key == pygame.K_ESCAPE:
                        for u in units:
                            u.is_selected = False
                        is_dragging = False
                        drag_start = None
                        drag_current = None
                    elif event.key == pygame.K_1:
                        try_buy_unit("melee")
                    elif event.key == pygame.K_2:
                        try_buy_unit("ranged")

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_state == "tutorial":
                    if event.button == 1:
                        if TUTORIAL_START_RECT.collidepoint(event.pos):
                            start_or_resume_game()
                        elif has_started_game and TUTORIAL_RESTART_RECT.collidepoint(event.pos):
                            reset_game(open_tutorial=False)
                elif game_state in ("victory", "defeat"):
                    if event.button == 1 and RESTART_BUTTON_RECT.collidepoint(event.pos):
                        reset_game(open_tutorial=False)
                else:
                    if event.button == 1:
                        if HELP_BUTTON_RECT.collidepoint(event.pos):
                            game_state = "tutorial"
                            is_dragging = False
                            drag_start = None
                            drag_current = None
                        elif BUY_MELEE_RECT.collidepoint(event.pos):
                            try_buy_unit("melee")
                        elif BUY_RANGED_RECT.collidepoint(event.pos):
                            try_buy_unit("ranged")
                        else:
                            is_dragging = True
                            drag_start = event.pos
                            drag_current = event.pos
                    elif event.button == 3:
                        selected_units = [u for u in units if u.is_selected]
                        if selected_units:
                            issue_move_or_attack(event.pos, selected_units, enemies)

            elif event.type == pygame.MOUSEMOTION:
                if game_state == "playing" and is_dragging:
                    drag_current = event.pos

            elif event.type == pygame.MOUSEBUTTONUP:
                if game_state == "playing" and event.button == 1 and is_dragging:
                    drag_current = event.pos
                    drag_dist = math.hypot(
                        drag_current[0] - drag_start[0],
                        drag_current[1] - drag_start[1],
                    )

                    if drag_dist > DRAG_THRESHOLD:
                        sel_rect = get_selection_rect(drag_start, drag_current)
                        any_selected = False
                        for u in units:
                            u.is_selected = unit_in_rect(u, sel_rect)
                            if u.is_selected:
                                any_selected = True
                        if not any_selected:
                            for u in units:
                                u.is_selected = False
                    else:
                        clicked_unit = None
                        for u in units:
                            if math.hypot(drag_current[0] - u.x, drag_current[1] - u.y) <= u.radius:
                                clicked_unit = u
                                break

                        if clicked_unit:
                            for u in units:
                                u.is_selected = (u is clicked_unit)
                        else:
                            selected_units = [u for u in units if u.is_selected]
                            if selected_units:
                                issue_move_or_attack(drag_current, selected_units, enemies)
                            else:
                                for u in units:
                                    u.is_selected = False

                    is_dragging = False
                    drag_start = None
                    drag_current = None

        if game_state == "playing":
            for u in units:
                u.update(dt, minerals, enemies, shot_effects)

            for e in enemies:
                e.update(dt, units, shot_effects)

            updated_effects = []
            for start_pt, end_pt, timer in shot_effects:
                new_timer = timer - dt
                if new_timer > 0:
                    updated_effects.append((start_pt, end_pt, new_timer))
            shot_effects = updated_effects

            units = [u for u in units if u.hp > 0]
            enemies = [e for e in enemies if e.hp > 0]

            resolve_all_collisions(units, enemies)

            if len(enemies) == 0:
                game_state = "victory"
            elif len(units) == 0:
                game_state = "defeat"

        screen.fill(BG_COLOR)

        for m in minerals:
            pygame.draw.circle(screen, MINERAL_COLOR, (m.x, m.y), m.radius)
            pygame.draw.circle(screen, (255, 255, 255), (m.x - 3, m.y - 3), 3)

        for e in enemies:
            e.draw(screen)

        for u in units:
            u.draw(screen)

        for start_pt, end_pt, _ in shot_effects:
            pygame.draw.line(
                screen,
                ARROW_COLOR,
                (int(start_pt[0]), int(start_pt[1])),
                (int(end_pt[0]), int(end_pt[1])),
                2,
            )

        if game_state == "playing" and is_dragging and drag_start and drag_current:
            drag_dist = math.hypot(
                drag_current[0] - drag_start[0], drag_current[1] - drag_start[1]
            )
            if drag_dist > DRAG_THRESHOLD:
                sel_rect = get_selection_rect(drag_start, drag_current)
                box_surface = pygame.Surface((sel_rect.width, sel_rect.height), pygame.SRCALPHA)
                box_surface.fill(BOX_FILL_COLOR)
                screen.blit(box_surface, sel_rect.topleft)
                pygame.draw.rect(screen, BOX_BORDER_COLOR, sel_rect, 2)

        melee_count = sum(1 for u in units if u.unit_type == "melee")
        ranged_count = sum(1 for u in units if u.unit_type == "ranged")
        selected_count = sum(1 for u in units if u.is_selected)

        score_text = font.render(f"Mineraalit: {player_minerals}", True, TEXT_COLOR)
        selected_text = font.render(f"Valittuna: {selected_count} / {len(units)}", True, TEXT_COLOR)
        roster_text = font.render(f"Omat: {melee_count} Miekka, {ranged_count} Jousi", True, TEXT_COLOR)
        enemy_text = font.render(f"Viholliset: {len(enemies)}", True, TEXT_COLOR)

        screen.blit(score_text, (20, 20))
        screen.blit(selected_text, (20, 50))
        screen.blit(roster_text, (20, 80))
        screen.blit(enemy_text, (20, 110))

        draw_help_button(screen, mouse_pos)
        draw_recruit_buttons(screen, mouse_pos, player_minerals)

        if game_state == "tutorial":
            draw_tutorial_screen(screen, mouse_pos, has_started_game)
        elif game_state in ("victory", "defeat"):
            draw_end_screen(screen, game_state, mouse_pos)

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())