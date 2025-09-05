import pygame
import random
import math
import networkx as nx
from itertools import combinations

pygame.init()
pygame.display.set_caption("Visualização TSP")
screen = pygame.display.set_mode((1000, 600))

class City:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def pos(self):
        return (self.x, self.y)

    def distance_to(self, other):
        return math.hypot(self.x - other.x, self.y - other.y)

class Segment:
    def __init__(self, city1, city2):
        self.city1 = city1
        self.city2 = city2

    def draw(self, color=(255,255,255), width=1):
        pygame.draw.line(screen, color, self.city1.pos(), self.city2.pos(), width)

def generate_cities(n):
    margin = 10
    top_margin = 80
    min_dist = 2
    cities = []
    for _ in range(n):
        while True:
            x = random.randrange(margin, screen.get_width() - margin)
            y = random.randrange(top_margin, screen.get_height() - margin)
            if all((x - c.x) ** 2 + (y - c.y) ** 2 >= min_dist ** 2 for c in cities):
                cities.append(City(x, y))
                break
    return cities

def all_segments(cities):
    segs = []
    n = len(cities)
    for i in range(n):
        for j in range(i+1, n):
            segs.append(Segment(cities[i], cities[j]))
    return segs

def greedy_tsp_path(cities):
    if not cities:
        return []
    unvisited = cities[:]
    path = []
    current = unvisited.pop(0)
    path.append(current)
    while unvisited:
        next_city = min(unvisited, key=lambda c: current.distance_to(c))
        path.append(next_city)
        unvisited.remove(next_city)
        current = next_city
    path.append(path[0])
    return path

def brute_force_tsp(cities):
    if not cities:
        return []
    from itertools import permutations
    best_path = None
    min_distance = float('inf')
    for perm in permutations(cities):
        distance = sum(perm[i].distance_to(perm[i+1]) for i in range(len(perm) - 1))
        distance += perm[-1].distance_to(perm[0])
        if distance < min_distance:
            min_distance = distance
            best_path = perm
    path = list(best_path) if best_path else []
    if path:
        path.append(path[0])
    return path

def Christofides_Serdyukov(cities):
    G = nx.Graph()
    for i, city in enumerate(cities):
        G.add_node(i, city=city)
    for i, j in combinations(range(len(cities)), 2):
        dist = cities[i].distance_to(cities[j])
        G.add_edge(i, j, weight=dist)

    mst = nx.minimum_spanning_tree(G)
    odd_deg = [v for v in mst.nodes if mst.degree(v) % 2 == 1]
    subgraph = G.subgraph(odd_deg)
    matching = nx.algorithms.matching.max_weight_matching(subgraph, maxcardinality=True, weight='weight')
    multigraph = nx.MultiGraph(mst)
    for u, v in matching:
        multigraph.add_edge(u, v, weight=G[u][v]['weight'])

    eulerian_circuit = list(nx.eulerian_circuit(multigraph))
    visited = set()
    tsp_path_idx = []
    for u, v in eulerian_circuit:
        if u not in visited:
            tsp_path_idx.append(u)
            visited.add(u)
    tsp_path_idx.append(tsp_path_idx[0])

    return [cities[i] for i in tsp_path_idx]

def two_opt(path):
    if not path or len(path) < 4:
        return path
    best = path[:]
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                if j - i == 1:
                    continue
                d1 = best[i-1].distance_to(best[i]) + best[j].distance_to(best[j+1])
                d2 = best[i-1].distance_to(best[j]) + best[i].distance_to(best[j+1])
                if d2 < d1:
                    best[i:j+1] = reversed(best[i:j+1])
                    improved = True
    return best

def path_distance(path):
    if not path or len(path) < 2:
        return 0.0
    return sum(path[i].distance_to(path[i+1]) for i in range(len(path)-1))

font = pygame.font.SysFont(None, 28)

def draw_texts(n, tsp_path, calculating=False, calculating_path=False, calculating_two_opt=False):
    screen.fill((0,0,0), (0, 0, screen.get_width(), 70))
    info_text = "Press SPACE to draw cities, UP/DOWN to change number of cities, ESC to exit"
    cities_text = f"Number of cities: {n}"
    dist = path_distance(tsp_path)
    dist_text = f"Distance: {dist:.2f}"
    calculating_text = "Calculating positions of cities..."
    calculating_path_text = "Calculating TSP path..."
    calculating_two_opt_text = "Optimizing with 2-opt..."

    info_surface = font.render(info_text, True, (255, 255, 0))
    cities_surface = font.render(cities_text, True, (0, 255, 0))
    dist_surface = font.render(dist_text, True, (0, 200, 255))

    screen.blit(info_surface, (20, 10))
    screen.blit(cities_surface, (20, 40))
    screen.blit(dist_surface, (300, 40))

    if calculating:
        calc_surface = font.render(calculating_text, True, (255, 100, 100))
        screen.blit(calc_surface, (500, 40))
    if calculating_path:
        calc_path_surface = font.render(calculating_path_text, True, (255, 100, 100))
        screen.blit(calc_path_surface, (500, 40))
    if calculating_two_opt:
        calc_two_opt_surface = font.render(calculating_two_opt_text, True, (255, 100, 100))
        screen.blit(calc_two_opt_surface, (500, 40))

def draw_scene(cities, segments, tsp_path):
    screen.fill((0, 0, 0), (0, 70, screen.get_width(), screen.get_height() - 70))
    for seg in segments:
        seg.draw((255,255,255), 1)
    if tsp_path and len(tsp_path) > 1:
        for i in range(len(tsp_path)-1):
            pygame.draw.line(screen, (200,0,200), tsp_path[i].pos(), tsp_path[i+1].pos(), 3)
    for city in cities:
        pygame.draw.circle(screen, (255,255,255), city.pos(), 5)

def main():
    n = 3
    running = True
    cities = []
    segments = []
    tsp_path = []
    calculating = False
    calculating_path = False
    calculating_two_opt = False

    draw_texts(n, tsp_path)
    pygame.display.flip()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    calculating = True
                    draw_texts(n, tsp_path, calculating, False)
                    pygame.display.flip()
                    cities = generate_cities(n)
                    segments = all_segments(cities)
                    tsp_path.clear()
                    calculating = False
                elif event.key == pygame.K_UP:
                    n += 1
                elif event.key == pygame.K_DOWN and n > 3:
                    n -= 1
                elif event.key == pygame.K_s:
                    if cities:
                        calculating_path = True
                        draw_texts(n, tsp_path, False, calculating_path)
                        pygame.display.flip()
                        segments.clear()
                        tsp_path = greedy_tsp_path(cities)
                        calculating_path = False
                elif event.key == pygame.K_a:
                    if tsp_path and len(tsp_path) > 3:
                        calculating_two_opt = True
                        draw_texts(n, tsp_path, False, False, calculating_two_opt)
                        pygame.display.flip()
                        tsp_path = two_opt(tsp_path)
                        calculating_two_opt = False
                elif event.key == pygame.K_c:
                    if cities:
                        calculating_path = True
                        draw_texts(n, tsp_path, False, calculating_path)
                        pygame.display.flip()
                        segments.clear()
                        tsp_path = brute_force_tsp(cities)
                        calculating_path = False
                elif event.key == pygame.K_d:
                    if cities:
                        calculating_path = True
                        draw_texts(n, tsp_path, False, calculating_path)
                        pygame.display.flip()
                        segments.clear()
                        tsp_path = Christofides_Serdyukov(cities)
                        calculating_path = False

        draw_scene(cities, segments, tsp_path)
        draw_texts(n, tsp_path, calculating, calculating_path, calculating_two_opt)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
