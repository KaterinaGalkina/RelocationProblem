import numpy as np
import cvxpy as cp

P = 5
I = 24
n = (P + 1) * I # Phases are from 0 to 5

reconstruction = {
    0: [], # Initial when E opens
    1: [4, 5, 6, 7, 8, 9], # B closes
    2: [14, 15, 16, 17, 18, 19],
    3: [10, 11, 12, 13],
    4: [0, 1, 2, 3],
    5: [] # Everything is open
}

# Initial configuration - 1 = somebody is in the office
A_0 = [1,1,1,1, 1,1,1,1,1,1, 1,1,1,1, 1,0,1,0,1,1, 0,0,0,0]

# Final configuration
A_5 = [1,1,1,1, 1,0,1,1,1,0, 1,1,1,1, 1,0,1,1,1,0, 1,0,1,0]

def idx(p, i):
    return p * I + i

# SDP decision variable
X = cp.Variable((n, n), symmetric=True)

constraints = [
    X >> 0    # X is positive semidefinite
]

constraints += [X[i, i] == 1 for i in range(n)]

# Constraints
# We make sure that the number of people stays the same during the whole process
# Same size of the cut across all phases
for p in range(P+1): # 0 to 5
    current_phase_sum = [(1 - X[idx(p,i), idx(p,j)]) for i in range(I) for j in range(I)]
    constraints += [cp.sum(current_phase_sum) * 0.25 == 18*6]

# We make sure that during renovation of an office, nobody is inside
for p in range(1, P): # 1 to 4
    sum_rec = []
    for office1 in reconstruction[p]:
        for office2 in reconstruction[p]:
            sum_rec.append(1 - X[idx(p, office1), idx(p, office2)])
    constraints += [cp.sum(sum_rec) == 0]

    sum_not_rec = []
    offices_not_under_rec = list(set([i for i in range(I)]) - set(reconstruction[p]))
    for office1 in offices_not_under_rec:
        for office2 in offices_not_under_rec:
            sum_not_rec.append(1 - X[idx(p, office1), idx(p, office2)])

    constraints += [cp.sum(sum_not_rec) * 0.25 == (24 - len(reconstruction[p]) - 18) * 18]

# First configuration matching
sum_ones = []
sum_minus_ones = []
for i in range(I):
    for j in range(I):
        if A_0[i] == 1 and A_0[j] == 1:
            sum_ones.append(1 - X[idx(0, i), idx(0, j)])
        if A_0[i] == 0 and A_0[j] == 0:
            sum_minus_ones.append(1 - X[idx(0, i), idx(0, j)])

# Cut has to be of size zero meaning in each group only elements of one team: -1 or +1
constraints += [
    cp.sum(sum_ones) == 0,
    cp.sum(sum_minus_ones) == 0
]

# Final configuration matching
sum_ones = []
sum_minus_ones = []
for i in range(I):
    for j in range(I):
        if A_5[i] == 1 and A_5[j] == 1:
            sum_ones.append(1 - X[idx(5, i), idx(5, j)])
        if A_5[i] == 0 and A_5[j] == 0:
            sum_minus_ones.append(1 - X[idx(5, i), idx(5, j)])

# Cut has to be of size zero meaning in each group only elements of one team: -1 or +1
constraints += [
    cp.sum(sum_ones) == 0,
    cp.sum(sum_minus_ones) == 0
]

# We need to fix maximum number of transitions from phase to phase, otherwise it is possible to have 6 people insetad of 18
for p in range(P): 
    sum_cut_trans = []
    for i in range(I):
        sum_cut_trans.append(1 - X[idx(p, i), idx(p + 1, i)])
    constraints += [(0.25 * cp.sum(sum_cut_trans)) <= 6]
sum_cut_trans = []
for i in range(I):
    sum_cut_trans.append(1 - X[idx(5, i), idx(0, i)])
constraints += [(0.25 * cp.sum(sum_cut_trans)) <= 6]

# Objective function
objective_expr = 0
for p in range(P): 
    for i in range(I):
        objective_expr += (1 - X[idx(p, i), idx(p + 1, i)])

objective = cp.Minimize(
    0.25 * objective_expr # We count all edges in the cut only once, but it is a sum of 2s AND one transition is in two cut edges (to leave in one and come in second)
)

# Problem Resolution
problem = cp.Problem(objective, constraints)
problem.solve(solver=cp.SCS, eps = 1e-2, verbose=True)
print("Optimal value:", problem.value)
print("A solution X is:\n", X.value)

np.savez("solutions/x_sol_3_7.npz", X=X.value, objective_value=problem.value)