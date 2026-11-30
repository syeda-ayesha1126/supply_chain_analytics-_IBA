# Chili Mili Inventory Analytics
Extract the ZIP, open a terminal in this folder, then run:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Open the local URL printed in the terminal. Use the sidebar to switch between the three management views. Data is included; no upload or credentials are needed. For GitHub, commit this folder with its data and requirements. For Streamlit Community Cloud, select app.py as entrypoint.

All records are synthetic. Historical policy parameters use full-history estimates; scenario outputs are the previously generated backtest results, not live company results. COO production is plant-wide and date-filtered; CEO historical snapshot is portfolio-wide while scenario filters affect scenario views only. Stockout rates are calculated directly from the original CSV flags, independently of the Excel pivot. No lot-level aging is available. Python syntax and input schema checked; Streamlit runtime was not available in the creation environment.
