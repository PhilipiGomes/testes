import pygame
import math
from itertools import permutations

# Dimensões do mundo do jogo
WORLD_MIN = -8192
WORLD_MAX = 8192
WORLD_SIZE = WORLD_MAX - WORLD_MIN

# Classe Cidade com coordenadas 3D (x, y, z)
class City:
    def __init__(self, x, y, z):
        self.x = x  # eixo X (jogo)
        self.y = y  # altura (jogo)
        self.z = z  # eixo Z (jogo)

    def pos(self, screen):
        # Converte coordenadas do jogo para tela
        screen_w, screen_h = screen.get_width(), screen.get_height()
        sx = int((self.x - WORLD_MIN) * screen_w / WORLD_SIZE)
        sz = int((self.z - WORLD_MIN) * screen_h / WORLD_SIZE)
        return (sx, sz)

    def distance_to(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return math.sqrt(dx*dx + dy*dy + dz*dz)

# Classe Segmento
class Segment:
    def __init__(self, city1, city2):
        self.city1 = city1
        self.city2 = city2

    def draw(self, screen, color=(255, 255, 255), width=1):
        pygame.draw.line(screen, color, self.city1.pos(screen), self.city2.pos(screen), width)

# Gera segmentos, exceto entre início e fim diretos
def all_segments(cities):
    return [Segment(c1, c2)
            for i, c1 in enumerate(cities)
            for c2 in cities[i+1:]
            if not (i == 0 and c2 == cities[-1])]

# Busca exaustiva com início e fim fixos
def brute_force_path_fixed_endpoints(cities):
    if len(cities) < 2:
        return cities
    start = cities[0]
    end = cities[-1]
    middle = cities[1:-1]
    best_path = None
    min_dist = float('inf')
    for perm in permutations(middle):
        path = [start] + list(perm) + [end]
        dist = sum(path[i].distance_to(path[i+1]) for i in range(len(path)-1))
        if dist < min_dist:
            best_path = path
            min_dist = dist
    return best_path

# Cálculo de distância total
def path_distance(path):
    return sum(path[i].distance_to(path[i+1]) for i in range(len(path)-1)) if path else 0

# Desenha cabeçalho de texto
def draw_texts(screen, font, path, brute=False):
    screen.fill((0, 0, 0), (0, 0, 250, 60))
    txt = f"Distance: {path_distance(path):.2f}"
    screen.blit(font.render(txt, True, (0, 200, 255)), (10, 10))
    if brute:
        screen.blit(font.render("Brute-Forcing solution...", True, (255, 100, 100)), (10, 30))

# Desenha cena (plano XZ)
def draw_scene(screen, cities, segments, path):
    screen.fill((0, 0, 0), (0, 40, screen.get_width(), screen.get_height()-60))
    for seg in segments:
        seg.draw(screen)
    if path:
        for i in range(len(path)-1):
            pygame.draw.line(screen, (200, 0, 200), path[i].pos(screen), path[i+1].pos(screen), 3)
    for city in cities:
        pygame.draw.circle(screen, (255, 255, 255), city.pos(screen), 5)

# Inicialização do Pygame e conversão de coordenadas para o sistema do jogo
def main():
    pygame.init()
    pygame.display.set_caption("TSP 3D: plano XZ com Y como altura")
    screen = pygame.display.set_mode((600, 600))
    font = pygame.font.SysFont(None, 28)

    # Coordenadas em unidades do jogo
    orig_coords = [
        (-6525.123, 0, 6431.123), # Spawn
        (-5500, 768, 2400), (-6500, 768, 2400), (1135, 1920, -7161), (250, 1000, 1920),
        (1600, 980, 4440), (-2775, 0, -4083), (4934, 1352, 861), (4100, 3672, 1629),
        (-6000, 1000, 2400) # Star
    ]

    cities = [City(x, y, z) for x, y, z in orig_coords]
    segments = all_segments(cities)
    tsp_path = []
    brute_force = False

    draw_texts(screen, font, tsp_path)
    pygame.display.flip()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_c:
                    brute_force = True
                    draw_texts(screen, font, tsp_path, brute_force)
                    pygame.display.flip()
                    tsp_path = brute_force_path_fixed_endpoints(cities)
                    segments = []
                    brute_force = False

        draw_scene(screen, cities, segments, tsp_path)
        draw_texts(screen, font, tsp_path, brute_force)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
