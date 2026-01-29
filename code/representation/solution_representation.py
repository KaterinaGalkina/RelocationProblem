import pygame
import sys
import re
import numpy as np
import os

# ----- EXTRACTING THE OPTIMAL VALUES -------

f = {}

# TO CHANGE THE FILE NAME ACCORDING TO THE SOLUTION YOU WANT TO REPRESENT
# YOU CAN CHOOSE FROM THE FOLLOWING : "x_sol_1_2.npy", "x_sol_1_3.npy", "x_sol_2_5.npy"
solution_file = 'x_sol_2_5.npy'

current_dir = os.path.dirname(__file__)
solutions_dir = os.path.join(current_dir, '..', 'solutions')
solution_path = os.path.join(solutions_dir, solution_file)
x_sol = np.load(solution_path)

X = x_sol.reshape(5, 12, 12, 5)
P, I, J, S = X.shape

for p in range(P):
    for i in range(I):
        for j in range(J):
            if i == j:
                continue  # ignore self-loops
            for s in range(S):
                val = int(round(X[p, i, j, s]))
                if val > 0:
                    f.setdefault(p, {}) \
                     .setdefault(i, {}) \
                     .setdefault(j, {})[s] = val
                    
# f = {
#   1: {
#     3: {
#       5: {2: 1},
#       8: {4: 1}
#     }
#   }
# }
# Meaning:
# Phase 1: 1 person of service 2 moves from office 3 to office 5

# ---------- PYGAME REPRESENTATION --------

pygame.init()

# ---------------- CONFIG ----------------
W, H = 1000, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Office Plan")

BG = (245, 245, 245)
BLACK = (40, 40, 40)

SERVICES = {
    "P": (255, 165, 0),   # Presidency
    "M": (220, 20, 60),   # Math
    "T": (30, 144, 255),  # TCS
    "O": (160, 32, 240),  # Optimization
    "S": (34, 139, 34),   # Students
}

font = pygame.font.SysFont(None, 24)
clock = pygame.time.Clock()
current_phase = 0
R = 22  # person radius

# ---------------- OFFICE POSITIONS ----------------
OFFICES = {
    "A1": (350, 100),
    "A2": (550, 100),

    "B1": (750, 200),
    "B2": (750, 350),
    "B3": (750, 500),

    "C1": (550, 600),
    "C2": (350, 600),

    "D1": (150, 500),
    "D2": (150, 350),
    "D3": (150, 200),

    "E1": (350, 350),
    "E2": (550, 350),
}

# ---------------- SAMPLE PHASE DATA ----------------

ids_offices = {
    0: "A1",
    1: "A2",
    2: "B1",
    3: "B2",
    4: "B3",
    5: "C1",
    6: "C2",
    7: "D1",
    8: "D2",
    9: "D3",
    10: "E1",
    11: "E2"
}

ids_services = {
    0: "P",
    1: "S",
    2: "O",
    3: "T",
    4: "M"
}

PHASES = [{  # Phase 0
    "A1": ["P", "P"],
    "A2": ["P", "P"],
    "B1": ["O", "M"],
    "B2": ["S", "S"],
    "B3": ["O", "T"],
    "C1": ["T", "T"],
    "C2": ["S", "S"],
    "D1": ["T"],
    "D2": ["M"],
    "D3": ["M", "M"],
    "E1": [],
    "E2": [],
}]

for p in sorted(f.keys()):
    # Copy previous phase
    prev = PHASES[-1]
    new_phase = {office: people.copy() for office, people in prev.items()}

    # Apply movements
    for i in f[p]:
        for j in f[p][i]:
            for s in f[p][i][j]:
                count = f[p][i][j][s]
                service = ids_services[s]
                origin = ids_offices[i]
                dest = ids_offices[j]

                for _ in range(count):
                    # remove from origin
                    new_phase[origin].remove(service)
                    # add to destination
                    new_phase[dest].append(service)

    PHASES.append(new_phase)

total_moves = 0
for p in f:
    for i in f[p]:
        for j in f[p][i]:
            if i != j:
                for s in f[p][i][j]:
                    if f[p][i][j][s] != 0:
                        print(f"Avant phase \033[35m{p+1}\033[0m \033[34m{f[p][i][j][s]}\033[0m person(s) with service \033[35m{s+1}\033[0m moves from \033[35m{i+1}\033[0m to \033[35m{j+1}\033[0m\n")
                    total_moves += f[p][i][j][s]

print(total_moves)

# ---------------- DRAW FUNCTIONS ----------------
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
        pygame.draw.line(screen, BLACK, OFFICES[a], OFFICES[b], 3)

def draw_phase_label():
    text = font.render(f"Phase {current_phase}", True, BLACK)
    screen.blit(text, (20, 20))

def draw_offices():
    for name, (x, y) in OFFICES.items():
        pygame.draw.circle(screen, BLACK, (x, y), 40, 3)

        label = font.render(name, True, BLACK)
        screen.blit(label, (x - 15, y - 60))

        people = PHASES[current_phase].get(name, [])
        for i, s in enumerate(people):
            px = x - 15 + i * 30
            py = y
            pygame.draw.circle(screen, SERVICES[s], (px, py), R)

# ---------------- MAIN LOOP ----------------
running = True
while running:
    clock.tick(30)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                current_phase = (current_phase + 1) % len(PHASES) 

    screen.fill(BG)
    draw_connections()
    draw_offices()
    draw_phase_label()
    pygame.display.flip()

pygame.quit()
sys.exit()
