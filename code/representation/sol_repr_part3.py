import pygame
import sys
import numpy as np
import os

# ---------- LOAD SOLUTION ----------

solution_file = 'x_sol_3_8.npy'

current_dir = os.path.dirname(__file__)
solutions_dir = os.path.join(current_dir, '..', 'solutions')
solution_path = os.path.join(solutions_dir, solution_file)
x = np.load(solution_path)

NB_PHASES = 6
NB_PLACES = 24
NB_OFFICES = 12

X = x.reshape(NB_PHASES, NB_PLACES)

# ---------- OFFICE DEFINITIONS ----------

ids_offices = {
    0: "A1", 1: "A2",
    2: "B1", 3: "B2", 4: "B3",
    5: "C1", 6: "C2",
    7: "D1", 8: "D2", 9: "D3",
    10: "E1", 11: "E2"
}

OFFICES_POS = {
    "A1": (350, 100), "A2": (550, 100),
    "B1": (750, 200), "B2": (750, 350), "B3": (750, 500),
    "C1": (550, 600), "C2": (350, 600),
    "D1": (150, 500), "D2": (150, 350), "D3": (150, 200),
    "E1": (350, 350), "E2": (550, 350),
}

# ---------- BUILD PHASES ----------

PHASES = []

for p in range(NB_PHASES):
    phase = {name: [] for name in OFFICES_POS}

    for place_id in range(NB_PLACES):
        if X[p, place_id] > 0:
            office_id = place_id // 2
            office_name = ids_offices[office_id]
            phase[office_name].append(1)  # presence marker

    PHASES.append(phase)

# ---------- PYGAME SETUP ----------

pygame.init()
W, H = 1000, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Office Occupancy Plan")

BG = (245, 245, 245)
BLACK = (40, 40, 40)
OCCUPIED = (60, 120, 200)

font = pygame.font.SysFont(None, 24)
clock = pygame.time.Clock()
current_phase = 0
R = 18

# ---------- DRAW FUNCTIONS ----------

def draw_connections():
    edges = [
        ("A1","A2"), ("A2","B1"),
        ("B1","B2"), ("B2","B3"),
        ("B3","C1"), ("C1","C2"),
        ("C2","D1"), ("D1","D2"),
        ("D2","D3"), ("D3","A1"),
        ("D2","E1"), ("E1","E2"), ("E2","B2")
    ]
    for a, b in edges:
        pygame.draw.line(screen, BLACK, OFFICES_POS[a], OFFICES_POS[b], 3)

def draw_phase_label():
    txt = font.render(f"Phase {current_phase}", True, BLACK)
    screen.blit(txt, (20, 20))

def draw_offices():
    for name, (x, y) in OFFICES_POS.items():
        pygame.draw.circle(screen, BLACK, (x, y), 40, 3)
        label = font.render(name, True, BLACK)
        screen.blit(label, (x - 15, y - 60))

        people = PHASES[current_phase][name]
        for i in range(len(people)):
            px = x - 15 + i * 30
            py = y
            pygame.draw.circle(screen, OCCUPIED, (px, py), R)

# ---------- MAIN LOOP ----------

running = True
while running:
    clock.tick(30)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                current_phase = (current_phase + 1) % NB_PHASES

    screen.fill(BG)
    draw_connections()
    draw_offices()
    draw_phase_label()
    pygame.display.flip()

pygame.quit()
sys.exit()
