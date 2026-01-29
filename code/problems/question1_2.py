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

def idx(p, i, j, s):
    return p * (len(offices) * len(offices) * len(services)) + i * (len(offices) * len(services)) + j * len(services) + s

# We define the decision vector
if RELAXED: # We need values to be linear to calculate the dual
    x = cp.Variable(5*12*12*5, nonneg=True)
else:
    x = cp.Variable(5*12*12*5, integer=True, nonneg=True)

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

# We define the objective funciton
obj = cp.sum([ x[idx(p, i, j, s)] for p in phases for i in offices for j in offices if j!=i for s in services])
objective = cp.Minimize(obj)

problem = cp.Problem(objective, constraints)
problem.solve(verbose=True)
print("Optimal value:", problem.value)
print("A solution x is:\n", x.value)

if RELAXED:
    # Collect all duals in creation order
    duals = np.array([c.dual_value for c in constraints])

    # Sizes
    n1 = len(offices) * len(services)                 # initial config
    n2 = (len(phases) - 1) * len(offices) * len(services)  # flow
    n3 = len(offices) * len(services)                 # final config
    n4 = len(phases) * len(offices)                   # capacity
    n5 = sum(len(v) for v in reconstruction.values()) # renovation

    # Slicing
    mu_init   = duals[0 : n1]
    mu_flow   = duals[n1 : n1 + n2]
    mu_final  = duals[n1 + n2 : n1 + n2 + n3]
    lambda_cap = duals[n1 + n2 + n3 : n1 + n2 + n3 + n4]
    mu_reno   = duals[n1 + n2 + n3 + n4 : n1 + n2 + n3 + n4 + n5]

    # Printing
    print("\n===== Duals: initial configuration (mu_init) =====")
    print(mu_init)

    print("\n===== Duals: flow conservation (mu_flow) =====")
    print(mu_flow)

    print("\n===== Duals: final configuration (mu_final) =====")
    print(mu_final)

    print("\n===== Duals: capacity constraints (lambda) =====")
    print(lambda_cap)

    print("\n===== Duals: renovation constraints (mu_reno) =====")
    print(mu_reno)
else:
    current_dir = os.path.dirname(__file__)
    solutions_dir = os.path.join(current_dir, '..', 'solutions')
    solution_path = os.path.join(solutions_dir, "x_sol_1_2.npy")
    np.save(solution_path, x.value)