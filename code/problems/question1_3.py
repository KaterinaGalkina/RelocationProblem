import cvxpy as cp
import numpy as np
import os

# IMPORTANT:
# Set this variable to True to solve the relaxed version of the initial problem (Linear Program)
# and to be able to access the associated dual variables.
# Set it to False to solve the integer version of the problem, which is required to visualize
# the solution using solution_representation.py.
RELAXED = True

phases = [i for i in range(5)] # For python indexes
offices = [i for i in range(12)]
services = [i for i in range(5)]

# First configuration
A_0 = [[1,1], [1,1], [3,5], [2,2], [3,4], [4,4], [2,2], [4,0], [5,0], [5,5], [0,0], [0,0]]
# Generating A_0_i_s
A_0_i_s = [[0] * len(services) for _ in offices]
for i in offices:
    for s in services:
        if s == (A_0[i][0] - 1):
            A_0_i_s[i][s] += 1
        if s == (A_0[i][1] - 1):
            A_0_i_s[i][s] += 1

# Final configuartion
A_5 = [[1,1], [1,1], [5,0], [5,5], [5,0], [2,2], [2,2], [4,0], [4,4], [4,0], [3,0], [3,0]]
# Generating A_5_i_s
A_5_i_s = [[0] * len(services) for _ in offices]
for i in offices:
    for s in services:
        if s == (A_5[i][0] - 1):
            A_5_i_s[i][s] += 1
        if s == (A_5[i][1] - 1):
            A_5_i_s[i][s] += 1

reconstruction = {
    0: [2,3,4], # B closes first
    1: [7,8,9],
    2: [5,6],
    3: [0,1],
    4: []
}

incompatible_offices = [[0,1], [2,3], [3,4], [5,6], [7,8], [8,9], [10,11],
                        [0,9], [1,2], [8,10], [3,11], [4,5]]

def idx(p, i, j, s):
    return p * (len(offices) * len(offices) * len(services)) + i * (len(offices) * len(services)) + j * len(services) + s

def idx2(p, i, s):
    return p * (len(offices) * len(services)) + i * len(services) + s

# We define the decision vector
if RELAXED:
    x = cp.Variable(5*12*12*5, nonneg=True) # integer=True
    y = cp.Variable(5*12*5) # boolean=True
else:
    x = cp.Variable(5*12*12*5, integer=True, nonneg=True)
    y = cp.Variable(5*12*5, boolean=True) 

# The list with constraints
constraints = []

# (1) Matching initial configuration
for i in offices:
    for s in services:
        constraints.append(cp.sum([x[idx(phases[0], i, j, s)] for j in offices]) == A_0_i_s[i][s])

# (2) Intermediate flow conservation
for p in phases[1:]:
    for i in offices:
        for s in services:
            constraints.append(cp.sum([x[idx(p-1, k, i, s)] for k in offices]) == cp.sum([x[idx(p, i, j, s)] for j in offices]))

# (3) Matching final configuration
for i in offices:
    for s in services:
        constraints.append(cp.sum([x[idx(phases[-1], j, i, s)] for j in offices]) == A_5_i_s[i][s])

# (4) Capacity constraint
for p in phases:
    for j in offices:
        constraints.append(cp.sum([x[idx(p, i, j, s)] for i in offices for s in services]) <= 2)

# (5) Renovation constraint
for p in phases: 
    for j in reconstruction[p]:
        constraints.append(cp.sum([x[idx(p, i, j, s)] for i in offices for s in services]) == 0)

# (6) Upper and Lower bounds for y
for p in phases:
    for i in offices:
        for s in services:
            constraints.append(cp.sum([x[idx(p, i, j, s)] for j in offices]) <= 2 * y[idx2(p, i, s)])
for p in phases:
    for i in offices:
        for s in services:
            constraints.append(cp.sum([x[idx(p, i, j, s)] for j in offices]) >= y[idx2(p, i, s)])

# (7) Compatibility constraint
# Not in the same office
for p in phases:
    for i in offices:
        constraints.append(y[idx2(p, i, 0)] + y[idx2(p, i, 1)] <= 1)

# not in the adjacent office
for p in phases:
    for (i, j) in incompatible_offices:
        constraints.append(y[idx2(p, i, 0)] + y[idx2(p, j, 1)] <= 1)
        constraints.append(y[idx2(p, j, 0)] + y[idx2(p, i, 1)] <= 1)

# We define the objective funciton
obj = cp.sum([ x[idx(p, i, j, s)] for p in phases for i in offices for j in offices if j!=i for s in services])
objective = cp.Minimize(obj)

problem = cp.Problem(objective, constraints)
problem.solve()
print("Optimal value:", problem.value)
print("A solution x is:\n", x.value)

if RELAXED:
    duals = np.array([c.dual_value for c in constraints])

    # Sizes
    n1  = len(offices) * len(services)
    n2  = (len(phases) - 1) * len(offices) * len(services)
    n3  = len(offices) * len(services)
    n4  = len(phases) * len(offices)
    n5  = sum(len(v) for v in reconstruction.values())
    n6a = len(phases) * len(offices) * len(services)
    n6b = len(phases) * len(offices) * len(services)
    n7a = len(phases) * len(offices)
    n7b = len(phases) * len(incompatible_offices) * 2

    # Offsets
    i = 0
    mu_init   = duals[i : i+n1];   i += n1
    mu_flow   = duals[i : i+n2];   i += n2
    mu_final  = duals[i : i+n3];   i += n3
    lambda_cap = duals[i : i+n4];  i += n4
    mu_reno   = duals[i : i+n5];   i += n5

    lambda_xy_ub = duals[i : i+n6a]; i += n6a
    lambda_xy_lb = duals[i : i+n6b]; i += n6b

    lambda_same_office = duals[i : i+n7a]; i += n7a
    lambda_adjacent    = duals[i : i+n7b]; i += n7b

    # ===== Printing =====
    print("\n===== mu_init (initial configuration) =====")
    print(mu_init)

    print("\n===== mu_flow (flow conservation) =====")
    print(mu_flow)

    print("\n===== mu_final (final configuration) =====")
    print(mu_final)

    print("\n===== lambda_cap (capacity constraints) =====")
    print(lambda_cap)

    print("\n===== mu_reno (renovation constraints) =====")
    print(mu_reno)

    print("\n===== lambda_xy_ub (x <= 2y) =====")
    print(lambda_xy_ub)

    print("\n===== lambda_xy_lb (x >= y) =====")
    print(lambda_xy_lb)

    print("\n===== lambda_same_office =====")
    print(lambda_same_office)

    print("\n===== lambda_adjacent =====")
    print(lambda_adjacent)
else:
    current_dir = os.path.dirname(__file__)
    solutions_dir = os.path.join(current_dir, '..', 'solutions')
    solution_path = os.path.join(solutions_dir, "x_sol_1_3.npy")
    np.save(solution_path, x.value)