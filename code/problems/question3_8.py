import numpy as np

P = 5
I = 24
n = (P + 1) * I # Phases are from 0 to 5

data = np.load("x_sol_3_7.npz")
X_sol = data["X"]
obj_val = data["objective_value"]

print("Loaded objective:", obj_val)
print("Loaded X:", X_sol)

def idx(p, i):
    return p * I + i

# Eigen-decomposition
eigvals, eigvecs = np.linalg.eigh(X_sol)

eigvals_pos = []

for val in eigvals:
    eigvals_pos.append(max(val, 0))

eigvals_pos = np.array(eigvals_pos)

# Build factor U such that X = U U^T
U = eigvecs @ np.diag(np.sqrt(eigvals_pos))

r = U.shape[1]
z = np.random.randn(r)
y = U @ z
x_hat = np.sign(y)
x_hat[x_hat == 0] = 1
print(x_hat)

np.save("solutions/x_sol_3_8.npy", x_hat)