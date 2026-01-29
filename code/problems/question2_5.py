import cvxpy as cp
import numpy as np
import os

# IMPORTANT:
# Set this variable to True to solve the relaxed version of the initial problem (Linear Program)
# and to be able to access the associated dual variables.
# Set it to False to solve the integer version of the problem, which is required to visualize
# the solution using solution_representation.py.
RELAXED = False

my_lambda = 100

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

def idx2(p, i, s):
    return p * (len(offices) * len(services)) + i * len(services) + s

def idx3(p, j):
    return p * len(offices) + j

incompatible_offices = [[0,1], [2,3], [3,4], [5,6], [7,8], [8,9], [10,11],
                        [0,9], [1,2], [8,10], [3,11], [4,5]]

# We define the decision vector
if RELAXED:
    x = cp.Variable(5*12*12*5, nonneg=True) # integer=True
else:
    x = cp.Variable(5*12*12*5, integer=True, nonneg=True)

# Penalty variable
t = cp.Variable(5*12, nonneg=True)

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

# (6) Penalty constraints: absolute deviation from final occupancy
for p in phases:
    for j in offices:
        target = sum(A_5_i_s[j])
        occupancy = cp.sum([x[idx(p, i, j, s)] for i in offices for s in services])

        # t[p,j] >= occupancy - target
        constraints.append(t[idx3(p,j)] >= occupancy - target)

        # t[p,j] >= target - occupancy
        constraints.append(t[idx3(p,j)] >= target - occupancy)

# We define the objective funciton
obj = cp.sum([x[idx(p, i, j, s)] for p in phases for i in offices for j in offices if j!=i for s in services])
objective = cp.Minimize(obj + my_lambda * cp.sum(t))

problem = cp.Problem(objective, constraints)
problem.solve(verbose = True)
print("Optimal value:", problem.value)
print("A solution x is:\n", x.value)

if RELAXED:
    # Collect duals by constraint type
    duals_matching_initial = []
    duals_flow_conservation = []
    duals_matching_final = []
    duals_capacity = []
    duals_renovation = []
    duals_penalty = []
    duals_y_bounds = []
    duals_compatibility = []

    # Index trackers
    idx_c = 0

    # (1) Matching initial configuration
    for i in offices:
        for s in services:
            duals_matching_initial.append(constraints[idx_c].dual_value)
            idx_c += 1

    # (2) Intermediate flow conservation
    for p in phases[1:]:
        for i in offices:
            for s in services:
                duals_flow_conservation.append(constraints[idx_c].dual_value)
                idx_c += 1

    # (3) Matching final configuration
    for i in offices:
        for s in services:
            duals_matching_final.append(constraints[idx_c].dual_value)
            idx_c += 1

    # (4) Capacity constraint
    for p in phases:
        for j in offices:
            duals_capacity.append(constraints[idx_c].dual_value)
            idx_c += 1

    # (5) Renovation constraint
    for p in phases:
        for j in reconstruction[p]:
            duals_renovation.append(constraints[idx_c].dual_value)
            idx_c += 1

    # (6) Penalty constraints
    for p in phases:
        for j in offices:
            duals_penalty.append(constraints[idx_c].dual_value)  # occupancy - target
            idx_c += 1
            duals_penalty.append(constraints[idx_c].dual_value)  # target - occupancy
            idx_c += 1

    # Now we can sort duals for each type
    duals_matching_initial.sort()
    duals_flow_conservation.sort()
    duals_matching_final.sort()
    duals_capacity.sort()
    duals_renovation.sort()
    duals_penalty.sort()

    # Print summary
    print()
    print("Duals by constraint type (sorted):")
    print("Matching initial:", duals_matching_initial)
    print()
    print("Flow conservation:", duals_flow_conservation)
    print()
    print("Matching final:", duals_matching_final)
    print()
    print("Capacity:", duals_capacity)
    print()
    print("Renovation:", duals_renovation)
    print()
    print("Penalty:", duals_penalty)
    print()
else:
    current_dir = os.path.dirname(__file__)
    solutions_dir = os.path.join(current_dir, '..', 'solutions')
    solution_path = os.path.join(solutions_dir, "x_sol_2_5.npy")
    np.save(solution_path, x.value)