# Final documentation — Chili Mili | MGT-353

Illustrative model built from public information and synthetic data. Not company internal data.

## Final reports
- `03_Management_Recommendation.docx`: management decision, simulated service/cost trade-offs, implementation and risks.
- `04_AI_Usage_and_Correction_Log.docx`: reconstructed AI-use and correction history; attach authentic original dialogue separately.
- `../00_BOM/01_BOM_Report.docx` and `../02_Analytics/02_Inventory_Analytics_Report.docx`: consolidated technical reports.

## Supporting evidence (retain)
- `data_dictionary.csv`: inferred storage types, grain, unit hints and missingness; review unit hints before submission.
- `independent_checks.csv`: three independent raw-data formula recalculations, all passing; separate from the 240 saved Excel–Python comparisons in `../02_Analytics/Excel_Python_Reconciliation.csv`.
- `slow_mover_screen.csv`: 90-day movement proxy, not physical lot age or expiry.
- `ERD.md`, `KPI_catalogue.md`, `Evidence_and_assumptions.md`: GitHub-readable technical references. Public evidence leads still require verification.

## Earlier drafts and reproducibility
`AI_correction_log.md` and `Management_recommendation.md` are superseded by the Word reports. Archive these outside the final submission if desired. `build_documentation.py` is the original documentation generator; retain for reproducibility, but do not run in the final folder because it overwrites documentation with earlier drafts. Run on a disposable project copy if needed.

## Outstanding checks
- Attach authentic BOM prompt/dialogue and actual student approval; verify public source pages.
- Generation notebook execution and optional workbook builder execution remain outstanding.
- Excel saved calculation values were reconciled; filtered stockout-rate discrepancy remains unresolved. Streamlit source was excluded from review. Network fill including internal transfers is not consumer fill.
- Lot-level aging, expiry, damage and linked network replay remain modelling limitations.
- Add full dashboard screenshots if possible and confirm submission deadline with instructor.

Repository: https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA

Dashboard: https://chilimili-inventory-analytics.streamlit.app/
