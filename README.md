# Ghar — House Price Estimation

[![Automated verification](https://github.com/Ahmed-Mohamed-610/house-price-prediction/actions/workflows/portfolio-ci.yml/badge.svg?branch=main)](https://github.com/Ahmed-Mohamed-610/house-price-prediction/actions/workflows/portfolio-ci.yml)

**An end-to-end, reproducible educational ML project** · Python · scikit-learn · FastAPI · React / TypeScript

An estimator workbench with an interactive property form, validated REST inference, transparent model evaluation and an accessible results page. The current **[Portfolio Edition](portfolio-edition/)** builds on Ahmed Khater's original implementation and is the recommended starting point.

> **Educational demonstration — synthetic data only.** The bundled experiment is not validated against the Indian property market. Its output is not a property valuation, appraisal or investment recommendation. The real listing CSV is not provided.

| Configure a scenario | Review the actual model output |
|---|---|
| ![Ghar property scenario form with live model card](portfolio-edition/docs/ghar-home.jpg) | ![Ghar result page with educational limitations](portfolio-edition/docs/ghar-result.jpg) |

Both screenshots show the improved local app running against its real API with a trained synthetic demonstration model. They are not generated mockups.

## Architecture

```text
Synthetic data generator → typed preprocessing → validation model selection
                                      ↓
                    separate held-out evaluation + saved pipeline
                                      ↓
                         FastAPI /health /metadata /predict
                                      ↓
                 React + TypeScript estimator and model card
```

## Start here — run the current edition

Prerequisites: **Python 3.12** and **Node.js 20+**. No API keys or cloud account required.

From the repository root, in terminal 1:

```sh
cd portfolio-edition
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cd notebooks/data
python generate_synthetic.py
cd ../..
python notebooks/train_portfolio.py --csv notebooks/data/house_prices.csv --source synthetic
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Train the demo model **before** starting the backend. The generated model and CSV are deliberately excluded from the Portfolio Edition's Git tracking; do not load model files of unknown provenance. Version 2.1 requires a freshly trained bundle: the model SHA-256 identifier, scikit-learn version and fitted input catalog are checked together at startup.

Open terminal 2 at the repository root:

```sh
cd portfolio-edition/frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173), select **Load example** and click **Estimate price**. The development proxy relays requests to the local API at port 8000. API documentation is at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Full instructions and limitations: **[Portfolio Edition README](portfolio-edition/README.md)**.

## Model evidence

The current synthetic-data workflow learns imputation, scaling, encoding and location grouping on the training data. It compares a median baseline, linear regression and random forest using validation MAE, refits the selected model on the development split, then evaluates on the held-out test split.

| Reproducible synthetic run | Recorded result |
|---|---:|
| Raw generated rows | 6,020 |
| Usable rows | 5,054 |
| Final holdout | 1,011 |
| Selected model | Linear regression |
| Test MAE | ₹4.37M |
| Median baseline MAE | ₹5.41M |
| Test R² | 0.133 |

![Actual held-out synthetic model evaluation](portfolio-edition/docs/test_predictions.png)

The recorded error is substantial. These results describe only this synthetic experiment; they do not establish generalization to real listings or future prices. See the [verification record](portfolio-edition/docs/verification.md).

## Verification

Run after training the demonstration model, with the development servers stopped for the integration test:

```sh
cd portfolio-edition/backend
python -m unittest discover -s tests -v
cd ../frontend
npm ci
npm run build
cd ..
python frontend/tests/live_http.py
```

**Verified (version 2.1):** 26 backend tests passed (13 added), TypeScript and Vite production build passed, and actual built-frontend HTTP and Chromium checks passed. The current form follows the fitted feature catalog and numeric support across all predictors; unsupported values, stale model bundles, malformed metadata and model changes during an open form are detected. Results display the measured synthetic holdout MAE beside the estimate; draft values are retained for editing. No new real-market claim or improvement in model accuracy is asserted. [See authentic desktop and mobile screenshots](portfolio-edition/docs/verification.md). No public live app is claimed.

## Repository layout

| Path | Purpose |
|---|---|
| [`portfolio-edition/`](portfolio-edition/) | Current, tested portfolio edition — reproducible source and documentation |
| [`backend/`](backend/), [`frontend/`](frontend/) | Historical original implementation, retained unchanged for reference |
| [`notebooks/`](notebooks/) and [`dev/`](dev/) | Historical notebook outputs and development helpers |
| [`docs/`](docs/) | Original plots and screenshots; now archival evidence, not current validation |

The historical executed notebook reports **6,020 input rows**, not 187,000 real listings. Its older reported metrics and model artifact match the earlier synthetic-data project, so the historical outputs should **not** be presented as real Kaggle-dataset validation. Older prose and screenshots are intentionally retained as historical records; the synthetic-data qualification in the current README supersedes those statements. See [legacy evidence and limitations](docs/legacy-notice.md).

## Attribution

Original coursework by Ahmed Khater, retained in this repository. The current version is an **revised portfolio edition** of the existing project, not a new unrelated project. The related earlier uploaded source is [hamedxx420-rgb/-](https://github.com/hamedxx420-rgb/-/tree/main/house-price-project), commit [`3ac5db2`](https://github.com/hamedxx420-rgb/-/commit/3ac5db2a7fbb72fd477f886c7295ff7cfd06715e).
