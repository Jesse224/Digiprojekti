import math
import random
import sys
import pygame

# Alustetaan Pygame
pygame.init()
pygame.font.init()

# Ruudun asetukset
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RTS Prototyyppi - Viholliset ja taistelu")
clock = pygame.time.Clock()

# Fontti resurssien näyttämiseen
font = pygame.font.SysFont(None, 28)

# Värit
BG_COLOR = (30, 30, 35)
UNIT_COLOR = (70, 130, 180)
ENEMY_COLOR = (210, 55, 55)
SELECTED_COLOR = (255, 215, 0)
TARGET_COLOR = (220, 20, 60)
ATTACK_TARGET_COLOR = (255, 110, 30)
MINERAL_COLOR = (0, 200, 150)
TEXT_COLOR = (240, 240, 240)
BOX_BORDER_COLOR = (255, 215, 0)
BOX_FILL_COLOR = (255, 215, 0, 40)
HP_BG_COLOR = (70, 20, 20)
HP_FG_COLOR = (60, 210, 90)
ENEMY_HP_COLOR = (240, 80, 80)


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


# Resurssiluokka (Mineraali)
class Mineral:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 12
        self.amount = 50


# Pelaajan unitti-luokka
class Unit:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.speed = 220
        self.max_hp = 100
        self.hp = self.max_hp
        self.damage = 18
        self.attack_range = 42
        self.attack_cooldown = 0.7
        self.attack_timer = 0.0
        self.is_selected = False
        self.target_x = self.x
        self.target_y = self.y
        self.target_enemy = None

    def move_toward(self, tx, ty, dist, dt):
        if dist > 2:
            move_distance = self.speed * dt
            if move_distance >= dist:
                self.x = float(tx)
                self.y = float(ty)
            else:
                dx = tx - self.x
                dy = ty - self.y
                self.x += (dx / dist) * move_distance
                self.y += (dy / dist) * move_distance

    def update(self, dt, minerals, enemies):
        if self.attack_timer > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)

        # Varmistetaan, että kohdevihollinen on vielä hengissä
        if self.target_enemy is not None and self.target_enemy not in enemies:
            self.target_enemy = None
            self.target_x = self.x
            self.target_y = self.y

        # Jos pelaaja on käskenyt hyökkäämään tiettyä vihollista
        if self.target_enemy is not None:
            dist_to_enemy = math.hypot(self.target_enemy.x - self.x, self.target_enemy.y - self.y)
            if dist_to_enemy <= self.attack_range + self.target_enemy.radius:
                if self.attack_timer <= 0:
                    self.target_enemy.hp -= self.damage
                    self.attack_timer = self.attack_cooldown
            else:
                self.move_toward(self.target_enemy.x, self.target_enemy.y, dist_to_enemy, dt)
        else:
            # Tavallinen liikkuminen kohteeseen
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            distance = math.hypot(dx, dy)
            if distance > 2:
                self.move_toward(self.target_x, self.target_y, distance, dt)

            # Automaattinen lähitaistelu, jos vihollinen tulee kantamalle
            if self.attack_timer <= 0:
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= self.attack_range + e.radius:
                        e.hp -= self.damage
                        self.attack_timer = self.attack_cooldown
                        break

        # Tarkistetaan törmäys mineraaleihin
        global player_minerals
        for m in minerals[:]:
            if math.hypot(self.x - m.x, self.y - m.y) <= self.radius + m.radius:
                minerals.remove(m)
                player_minerals += m.amount

    def draw(self, surface):
        # Piirretään hyökkäyskohdemerkki tai liikkumiskohdemerkki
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

        # Piirretään valintarengas
        if self.is_selected:
            pygame.draw.circle(
                surface,
                SELECTED_COLOR,
                (int(self.x), int(self.y)),
                self.radius + 4,
                2,
            )

        # Piirretään unitti
        pygame.draw.circle(
            surface, UNIT_COLOR, (int(self.x), int(self.y)), self.radius
        )
        draw_health_bar(surface, self.x, self.y, self.radius, self.hp, self.max_hp, HP_FG_COLOR)


# Vihollisyksikkö ja perus-AI
class Enemy:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.speed = 135
        self.max_hp = 80
        self.hp = self.max_hp
        self.damage = 12
        self.attack_range = 40
        self.aggro_range = 260
        self.attack_cooldown = 1.0
        self.attack_timer = 0.0

    def update(self, dt, units):
        if self.attack_timer > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)

        if not units:
            return

        # Etsitään lähin pelaajan yksikkö
        nearest_unit = None
        nearest_dist = float("inf")
        for u in units:
            d = math.hypot(u.x - self.x, u.y - self.y)
            if d < nearest_dist:
                nearest_dist = d
                nearest_unit = u

        if nearest_unit is None:
            return

        # Jos pelaajan yksikkö on hyökkäysetäisyydellä -> hyökätään
        if nearest_dist <= self.attack_range + nearest_unit.radius:
            if self.attack_timer <= 0:
                nearest_unit.hp -= self.damage
                self.attack_timer = self.attack_cooldown
        # Jos pelaajan yksikkö on havaintoetäisyydellä -> liikutaan kohti sitä
        elif nearest_dist <= self.aggro_range and nearest_dist > 2:
            dx = nearest_unit.x - self.x
            dy = nearest_unit.y - self.y
            move_dist = min(self.speed * dt, nearest_dist)
            self.x += (dx / nearest_dist) * move_dist
            self.y += (dy / nearest_dist) * move_dist

    def draw(self, surface):
        pygame.draw.circle(surface, ENEMY_COLOR, (int(self.x), int(self.y)), self.radius)
        draw_health_bar(
            surface, self.x, self.y, self.radius, self.hp, self.max_hp, ENEMY_HP_COLOR
        )


def resolve_all_collisions(units, enemies):
    """Estää kaikkien yksiköiden (sekä omien että vihollisten) menemisen päällekkäin."""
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


# Peliin liittyvät muuttujat
player_minerals = 0
units = [
    Unit(150, 220),
    Unit(150, 300),
    Unit(220, 260),
]

enemies = [
    Enemy(620, 220),
    Enemy(640, 340),
]

minerals = [
    Mineral(420, 180),
    Mineral(550, 150),
    Mineral(620, 400),
    Mineral(500, 300),
    Mineral(380, 460),
]

# Valintalaatikon tilamuuttujat
is_dragging = False
drag_start = None
drag_current = None
DRAG_THRESHOLD = 6

# Pelisilmukka
running = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                for u in units:
                    u.is_selected = False
                is_dragging = False
                drag_start = None
                drag_current = None

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                is_dragging = True
                drag_start = event.pos
                drag_current = event.pos

            elif event.button == 3:
                selected_units = [u for u in units if u.is_selected]
                if selected_units:
                    issue_move_or_attack(event.pos, selected_units, enemies)

        elif event.type == pygame.MOUSEMOTION:
            if is_dragging:
                drag_current = event.pos

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and is_dragging:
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

    # Päivitetään yksiköt, viholliset ja taistelu
    for u in units:
        u.update(dt, minerals, enemies)

    for e in enemies:
        e.update(dt, units)

    # Poistetaan tuhotut yksiköt ja viholliset
    units = [u for u in units if u.hp > 0]
    enemies = [e for e in enemies if e.hp > 0]

    resolve_all_collisions(units, enemies)

    # Piirretään näkymä
    screen.fill(BG_COLOR)

    for m in minerals:
        pygame.draw.circle(screen, MINERAL_COLOR, (m.x, m.y), m.radius)
        pygame.draw.circle(screen, (255, 255, 255), (m.x - 3, m.y - 3), 3)

    for e in enemies:
        e.draw(screen)

    for u in units:
        u.draw(screen)

    if is_dragging and drag_start and drag_current:
        drag_dist = math.hypot(
            drag_current[0] - drag_start[0], drag_current[1] - drag_start[1]
        )
        if drag_dist > DRAG_THRESHOLD:
            sel_rect = get_selection_rect(drag_start, drag_current)
            box_surface = pygame.Surface((sel_rect.width, sel_rect.height), pygame.SRCALPHA)
            box_surface.fill(BOX_FILL_COLOR)
            screen.blit(box_surface, sel_rect.topleft)
            pygame.draw.rect(screen, BOX_BORDER_COLOR, sel_rect, 2)

    selected_count = sum(1 for u in units if u.is_selected)
    score_text = font.render(f"Mineraalit: {player_minerals}", True, TEXT_COLOR)
    selected_text = font.render(f"Valittuna: {selected_count} / {len(units)}", True, TEXT_COLOR)
    enemy_text = font.render(f"Viholliset: {len(enemies)}", True, TEXT_COLOR)
    screen.blit(score_text, (20, 20))
    screen.blit(selected_text, (20, 50))
    screen.blit(enemy_text, (20, 80))

    pygame.display.flip()

pygame.quit()
sys.exit()