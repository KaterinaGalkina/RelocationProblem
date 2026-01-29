# Optimization Models for Office Relocation

This project studies **optimization-based approaches to an office relocation problem** during a multi-phase building renovation. The objective is to relocate people across offices while respecting capacity, renovation, and compatibility constraints, and **minimizing the total number of moves**.
The project combines **linear programming (LP)**, **penalized LP**, and **semidefinite programming (SDP) relaxations**, with implementations in **Python using CVXPY**, and visualization tools built with **pygame**.

---

## Problem Overview

* Offices are renovated **phase by phase**
* Closed offices must remain empty
* Each office has a **capacity of two people**
* People belong to different **services**
* The goal is to reach a target final allocation with the minimum number of relocations

---

## Project Structure

```
.
├── code/
│   ├── problems/
│   │   ├── question1_2.py        # Part 1 – LP relaxation (basic model)
│   │   ├── question1_3.py        # Part 1 – LP with compatibility constraints
│   │   ├── question2_5.py        # Part 2 – Penalized LP formulation
│   │   ├── question3_7.py        # Part 3 – SDP relaxation (toy problems)
│   │   └── question3_8.py        # Part 3 – Randomized rounding approach
│   │   └── SDP_real_problem.py      # SDP formulation of the real problem (too large to solve)
│
├── representation/
│   ├── solution_representation.py   # pygame visualization for Parts 1 & 2
│   └── sol_repr_part3.py             # visualization for Part 3 (presence only)
│
├── solutions/
│   └── *.npy / *.npz                # Precomputed integer solutions
│
└── README.md
```

---

## Parts Summary

### Part 1 – Linear Programming Relaxation

* Continuous relaxation of the relocation problem
* Flow conservation, capacity, and renovation constraints
* Optional **integer or relaxed version** using the `RELAXED` flag
* Dual variables printed when `RELAXED = True`

### Part 2 – Penalized Linear Program

* Adds an ℓ₁ penalty to encourage early convergence to the final allocation
* Auxiliary variables linearize the absolute value terms
* Produces smoother transitions across phases

### Part 3 – Semidefinite Programming Relaxation

* Discrete formulation encoded via binary variables
* Lifted SDP relaxation using a matrix variable
* Real instance is computationally too large to solve, included for illustration only

---

## Visualization

* Solutions can be visualized using **pygame**
* Set the solution file name at the top of:

  * `solution_representation.py` (Parts 1 & 2)
  * `sol_repr_part3.py` (Part 3)
* Terminal output also lists individual moves between phases

---

## Requirements

* Python 3.x
* `cvxpy`
* `numpy`
* `pygame`

---

## Notes

* The file `SDP_real_problem.py` **should not be executed** (problem size exceeds typical laptop capabilities)
* All integer solutions are provided in the `solutions/` folder if you only want to visualize results

---

## Authors

* Ekaterina Galkina
* Nerdjes Ahdad
* Aissata Daouda Dite Guindo

January 2026
