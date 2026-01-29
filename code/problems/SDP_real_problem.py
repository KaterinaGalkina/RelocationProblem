import cvxpy as cp
import numpy as np
import scipy.sparse as sp


P = 5
O = 12
S = 5
n = P * O * O * S           # = 3600
N = 2 * n                   # split binaire


A_0 = [[1,1],[1,1],[3,5],[2,2],[3,4],[4,4],
       [2,2],[4,0],[5,0],[5,5],[0,0],[0,0]]

A_5 = [[1,1],[1,1],[5,0],[5,5],[5,0],[2,2],
       [2,2],[4,0],[4,4],[4,0],[3,0],[3,0]]

def build_N(A):
    Nmat = np.zeros((O,S))
    for i in range(O):
        for v in A[i]:
            if v != 0:
                Nmat[i,v-1] += 1
    return Nmat

N0 = build_N(A_0)
N5 = build_N(A_5)

reconstruction = {
    1:[3,4,5],
    2:[8,9,10],
    3:[6,7],
    4:[1,2]
}

Rp = {p-1:[j-1 for j in reconstruction[p]] for p in reconstruction}

def idx(p,i,j,s):
    return ((p*O + i)*O + j)*S + s


A_rows,A_cols,A_vals = [],[],[]
b = []

# (1) phase 1
for i in range(O):
    for s in range(S):
        r = len(b)
        for j in range(O):
            A_rows.append(r)
            A_cols.append(idx(0,i,j,s))
            A_vals.append(1)
        b.append(N0[i,s])

# (2) intermédiaire
for p in range(1,P):
    for i in range(O):
        for s in range(S):
            r = len(b)
            for j in range(O):
                A_rows.append(r)
                A_cols.append(idx(p,i,j,s))
                A_vals.append(1)
            for k in range(O):
                A_rows.append(r)
                A_cols.append(idx(p-1,k,i,s))
                A_vals.append(-1)
            b.append(0)

# (3) final
for j in range(O):
    for s in range(S):
        r = len(b)
        for i in range(O):
            A_rows.append(r)
            A_cols.append(idx(P-1,i,j,s))
            A_vals.append(1)
        b.append(N5[j,s])

# (4) rénovation
for p in Rp:
    for j in Rp[p]:
        r = len(b)
        for i in range(O):
            for s in range(S):
                A_rows.append(r)
                A_cols.append(idx(p,i,j,s))
                A_vals.append(1)
        b.append(0)

A = sp.csr_matrix((A_vals,(A_rows,A_cols)),shape=(len(b),n))
b = np.array(b)

# ============================================================
G_rows,G_cols,G_vals = [],[],[]
h = []

# capacité
for p in range(P):
    for j in range(O):
        r = len(h)
        for i in range(O):
            for s in range(S):
                G_rows.append(r)
                G_cols.append(idx(p,i,j,s))
                G_vals.append(1)
        h.append(2)

# positivité
for a in range(n):
    r = len(h)
    G_rows.append(r)
    G_cols.append(a)
    G_vals.append(-1)
    h.append(0)

G = sp.csr_matrix((G_vals,(G_rows,G_cols)),shape=(len(h),n))
h = np.array(h)


c = np.zeros(n)
for p in range(P):
    for i in range(O):
        for j in range(O):
            if i != j:
                for s in range(S):
                    c[idx(p,i,j,s)] = 1


c_v = np.concatenate([c,c])
A_v = sp.hstack([A,A])
G_v = sp.hstack([G,G])

# ============================================================
# 7. CHANGEMENT {0,1} → {−1,1}
# ============================================================

one = np.ones(N)

c_tilde = 0.5 * c_v
kappa = 0.5 * (c_v @ one)

A_tilde = 0.5 * A_v
b_tilde = b - 0.5 * (A_v @ one)

G_tilde = 0.5 * G_v
h_tilde = h - 0.5 * (G_v @ one)
# SDP

X = cp.Variable((N+1,N+1), PSD=True)

constraints = [
    A_tilde @ X[1:,0] == b_tilde,
    G_tilde @ X[1:,0] <= h_tilde,
    X[0,0] == 1,
    cp.diag(X)[1:] == 1
]

objective = cp.Minimize(
    c_tilde @ X[1:,0] + kappa
)

problem = cp.Problem(objective, constraints)

problem.solve(
    solver=cp.SCS, eps = 1e-2,
    verbose=True,
    max_iters=20000
)

print("===================================")
print("SDP STATUS :", problem.status)
print("SDP VALUE  :", problem.value)
print("===================================")
