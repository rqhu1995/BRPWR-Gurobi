import gurobipy as gp
from parameters.sets import S0, S, K, T, R
from parameters.dataloader import trip_time, trip_time_man, has_repairer

# Objective coefficients factored out as named constants for readability.
# Values match Paper 1 §5 (dissatisfaction weight 2.0, CO2 weight 0.06,
# operating-time tie-breaker 1e-8).
DISSAT_COEFF = 2.0
EMISSION_COEFF = 0.06
TIME_COEFF = 1e-8


def addObjective(solver):
    if has_repairer:
        solver.m.setObjective(
            DISSAT_COEFF * gp.quicksum(solver.F[i] for i in S)
            + EMISSION_COEFF
            * gp.quicksum(
                solver.e[i, j, t, k] for i in S0 for j in S0 for t in T for k in K
            )
            + TIME_COEFF
            * (
                gp.quicksum(solver.operating_time_truck[k] for k in K)
                + gp.quicksum(solver.operating_time_repairer[m] for m in R)
                + gp.quicksum(
                    solver.xr[i, j, t, m] * trip_time_man[i, j]
                    for i in S0
                    for j in S0
                    for t in T
                    for m in R
                )
                + gp.quicksum(
                    solver.xt[i, j, t, k] * trip_time[i, j]
                    for i in S0
                    for j in S0
                    for t in T
                    for k in K
                )
            ),
            gp.GRB.MINIMIZE,
        )
    else:
        solver.m.setObjective(
            DISSAT_COEFF * gp.quicksum(solver.F[i] for i in S)
            + EMISSION_COEFF
            * gp.quicksum(
                solver.e[i, j, t, k] for i in S0 for j in S0 for t in T for k in K
            )
            + TIME_COEFF
            * (
                gp.quicksum(solver.operating_time_truck[k] for k in K)
                + gp.quicksum(
                    solver.xt[i, j, t, k] * trip_time[i, j]
                    for i in S0
                    for j in S0
                    for t in T
                    for k in K
                )
            ),
            gp.GRB.MINIMIZE,
        )
