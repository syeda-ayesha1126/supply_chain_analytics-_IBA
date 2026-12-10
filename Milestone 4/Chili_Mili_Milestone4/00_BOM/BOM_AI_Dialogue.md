# BOM validation – AI dialogue summary (Milestone 4)
AI: Claude. Student prompt: `BOM_Prompt.md`. Input: Milestone 2 project ZIP.

1. **Phase A review (AI):** found 22 BOM lines / 4 BOMs; IDs, parent-child links, acyclicity, mass balance (1.10556 kg wet input per kg jelly) and cost roll-up (PKR 6.0187/pouch) reconcile; inventory copy identical. Raised issues A1–A9: duplicate names for filled vs empty boxes/cartons; brand spelling; net/gross naming vs MRP; scrap float noise; film scrap includes cooking loss; continuous vs whole-unit pack rounding; corn starch classification; lead time point vs range; process water as utility. Missing: check-weigh/coder not in routing, curing step, consumable/MRO costs, product master fields.
2. **Student:** "use chili mili" (A2).
3. **Student:** "approve all, Option 1, yes" – all naming/documentation fixes, keep film scrap 2.98%, add inferred steps and synthetic CON/SP costs.
4. **AI (Phases B–G):** built v1.0 candidate tables, process map, 11 validation checks (all PASS), cost roll-up (case PKR 1,986.35; packed pouch PKR 6.897), 1,000-pouch and 100,000-pouch examples, assumptions register, 10 open verification items. Kept mandated column names (`net_requirement`, `gross_usage`) and documented their meaning instead of renaming.
5. **Student:** "yes" – approved as **BOM v1.0** (2026-12-10).
6. **AI:** generated BOM-driven inventory dataset (consumption = pouches × v1.0 factor, 14/14 checks) and later the S2P dataset; raised service level 95% → 98% after first run showed 20% material-constrained days (disclosed).
