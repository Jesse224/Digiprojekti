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
pygame.display.set_caption("RTS Prototyyppi - Valinnan poisto säilyttää käskyn")
clock = pygame.time.Clock()

# Fontti resurssien näyttämiseen
font = pygame.font.SysFont(None, 28)

# Värit
BG_COLOR = (30, 30, 35)
UNIT_COLOR = (70, 130, 180)
SELECTED_COLOR = (255, 215, 0)
TARGET_COLOR = (220, 20, 60)
MINERAL_COLOR = (0, 200, 150)
TEXT_COLOR = (240, 240, 240)
BOX_BORDER_COLOR = (255, 215, 0)
BOX_FILL_COLOR = (255, 215, 0, 40)


# Resurssiluokka (Mineraali)
class Mineral:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 12
        self.amount = 50


# Unitti-luokka
class Unit:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.speed = 220
        self.is_selected = False
        self.target_x = self.x
        self.target_y = self.y

    def update(self, dt, minerals):
        # Lasketaan etäisyys liikkumiskohteeseen
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        distance = math.hypot(dx, dy)

        # Liikkuminen kohteeseen
        if distance > 2:
            move_distance = self.speed * dt
            if move_distance >= distance:
                self.x = self.target_x
                self.y = self.target_y
            else:
                self.x += (dx / distance) * move_distance
                self.y += (dy / distance) * move_distance

        # Tarkistetaan törmäys mineraaleihin
        global player_minerals
        for m in minerals[:]:
            if math.hypot(self.x - m.x, self.y - m.y) <= self.radius + m.radius:
                minerals.remove(m)
                player_minerals += m.amount

    def draw(self, surface):
        # Piirretään kohdemerkki vain, jos unitti on valittuna ja liikkuu
        if self.is_selected and math.hypot(self.target_x - self.x, self.target_y - self.y) > 2:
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


def resolve_unit_collisions(units):
    """Työntää päällekkäiset yksiköt erilleen ja pitää ne kentän sisällä."""
    iterations = 3
    for _ in range(iterations):
        count = len(units)
        for i in range(count):
            u1 = units[i]
            for j in range(i + 1, count):
                u2 = units[j]
                dx = u2.x - u1.x
                dy = u2.y - u1.y
                dist = math.hypot(dx, dy)
                min_dist = u1.radius + u2.radius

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
                    u1.x -= nx * push
                    u1.y -= ny * push
                    u2.x += nx * push
                    u2.y += ny * push

    for u in units:
        u.x = max(u.radius, min(WIDTH - u.radius, u.x))
        u.y = max(u.radius, min(HEIGHT - u.radius, u.y))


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


# Peliin liittyvät muuttujat
player_minerals = 0
units = [
    Unit(150, 220),
    Unit(150, 300),
    Unit(220, 260),
]

# Luodaan mineraaleja kentälle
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
                for u in selected_units:
                    u.target_x = event.pos[0] + random.uniform(-15, 15)
                    u.target_y = event.pos[1] + random.uniform(-15, 15)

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
                            for u in selected_units:
                                u.target_x = drag_current[0] + random.uniform(-15, 15)
                                u.target_y = drag_current[1] + random.uniform(-15, 15)
                        else:
                            for u in units:
                                u.is_selected = False

                is_dragging = False
                drag_start = None
                drag_current = None

    # Päivitetään pelilogiikka
    for u in units:
        u.update(dt, minerals)
    resolve_unit_collisions(units)

    # Piirretään näkymä
    screen.fill(BG_COLOR)

    for m in minerals:
        pygame.draw.circle(screen, MINERAL_COLOR, (m.x, m.y), m.radius)
        pygame.draw.circle(screen, (255, 255, 255), (m.x - 3, m.y - 3), 3)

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
    screen.blit(score_text, (20, 20))
    screen.blit(selected_text, (20, 50))

    pygame.display.flip()

pygame.quit()
sys.exit()