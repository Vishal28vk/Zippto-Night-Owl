# Zippto Night Owl — Data Analyst (Gen AI) Build

**Business question:** Are midnight-to-4 AM orders making or losing money?

This repository contains the analysis notebook, SQL query reference, Streamlit dashboard source, and final PDF report for the Zippto Night Owl assessment.

## Repository contents
- `notebooks/Zippto_Night_Owl_Analysis.ipynb` — data inspection and cleaning workflow.
- `sql/analysis_queries.sql` — SQL templates for the 12 business questions.
- `dashboard/app.py` — Streamlit dashboard source.
- `reports/Final_Report.pdf` — assessment report and CFO recommendation.
- `requirements.txt` — Python dependencies.

## Run locally
1. Download the source ZIP from the assessment brief.
2. Extract its CSV/JSON files into a folder named `zippto/` at the project root (the notebook expects `orders.csv` in the ZIP).
3. Install dependencies: `pip install -r requirements.txt`.
4. Open and run the notebook in Jupyter.

To run the dashboard, place the cleaned launch extract at `data/cleaned/launch_delivered_orders.csv`, then run:
```bash
pip install -r dashboard/requirements.txt
cd dashboard
streamlit run app.py
```

## Headline results in the current report
- Delivered orders after cleaning: 316,981
- Night order share since launch: 16.91%
- Night AOV: ₹474.36; day AOV: ₹575.10
- Night contribution margin/order: approximately ₹-189.05; day: ₹94.65
- Night repeat rate: 39.27%

## Important limitations
The large raw and cleaned CSV extracts are not committed in this repository. Re-run the notebook against the supplied source dataset to reproduce the analysis. Review the assumptions and validate all figures before making operational decisions. The dashboard requires the cleaned launch extract described above.
