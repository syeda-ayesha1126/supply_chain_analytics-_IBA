# Mathematical formulation

Sets: plants P = {HUB, CPL}, DCs K (6), zones Z (12), months M (24). Feasible secondary lanes A = {(k,z): lead_kz <= service_z}.

Variables: x_pkm >= 0 plant->DC flow; y_kzm >= 0 DC->zone flow ((k,z) in A); u_zm >= 0 unmet demand; o_k in {0,1} DC open; w in {0,1} co-packer contracted.

**Transportation LP (Step 4)** - o and w fixed (LP-A: all DCs, w=0; LP-B: all DCs, w=1):
min sum (c^prod_p + c^prim_pk) x_pkm + sum (h_k + c^sec_kz) y_kzm + F_CPL |M| w + pi sum u_zm
s.t. sum_k y_kzm + u_zm = D_zm (demand); sum_p x_pkm = sum_z y_kzm (flow balance); sum_k x_HUB,k,m <= Cap_HUB,m;
MinCommit w <= sum_k x_CPL,k,m <= Cap_CPL w (contract minimum); u_zm <= D_zm r_m with r_m = max(0, 1 - Cap_HUB,m / sum_z D_zm)
(service equity: no zone rationed more than the as-is pro-rata rule).

**Location-allocation MILP (Step 5)** adds binary o_k: + sum_k (f_k + hold_k)|M| o_k in the objective and sum_z y_kzm <= Cap_k o_k.
Delivery-time requirement enforced by restricting y to A. hold_k = (M2 safety stock + M2 EOQ/2) x 1.5534/12 is a linear proxy;
the evaluation then re-computes pooled safety stock exactly (objective vs evaluated difference reported in outputs/flow_balance_and_cost_reconciliation.csv).
Solver: PuLP 2.9 / CBC. All 126 DC-subset x co-packer combinations were also enumerated and the MILP design ranked first.

**Infeasibility reported honestly:** losing KHI is infeasible for every design (Karachi/Hyderabad have no other DC within 2 days);
losing FSD makes the fixed KHI+FSD+MUX design infeasible (re-optimised fallback KHI+ISB+MUX).

Excel Solver: the Solver_LP sheet holds the Step 8 instance (Simplex LP); the full 24-month model has ~4,000 variables, beyond the standard Solver's 200-variable limit, so it is solved in Python.
