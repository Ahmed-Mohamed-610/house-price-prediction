# dev/ — internal helper scripts (not part of the deliverables)

These were used during development and are **not required** by the project guide:

- `generate_synthetic.py` — generated a small synthetic stand-in CSV (same columns/
  messiness as the real Kaggle dataset) so the cleaning pipeline could be built and
  tested before downloading the real ~187k-row file.
- `build_notebook.py` — a script used to programmatically assemble
  `notebooks/house_price_model.ipynb` cell by cell.

The final notebook was run end-to-end against the **real** Kaggle dataset
(`notebooks/data/house_prices.csv`), not the synthetic one. Nothing in this folder
is imported by the notebook, backend, or frontend — safe to ignore or delete.
