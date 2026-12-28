# Ghar — House Price Estimation

**End-to-end educational ML project** · Python/scikit-learn · FastAPI · React/TypeScript

A reproducible regression experiment and property-scenario workbench, using the original project’s deterministic synthetic-data generator. The interface offers a sample form, a live model card, validation, and a result view with explicit limitations.

> **Not a property valuation.** The model uses generated synthetic data, not market listings. The results are an educational demonstration of model selection, evaluation and deployment. Do not use it for purchasing, pricing or investment decisions.

![Actual evaluation on synthetic holdout](docs/test_predictions.png)

## Running application screenshots

![Estimator form](docs/screenshot-form.jpg)

![Successful result with limitations](docs/screenshot-result.jpg)

## Architecture

```text
synthetic CSV → preprocessing → validation model selection → held-out evaluation
                          ↓
                locally trained pipeline
                          ↓
                 FastAPI REST endpoint
                          ↓
               React + TypeScript workbench
```

The original requested input dataset is an Indian housing listings CSV; it is not committed to this repository. The original source references a [Kaggle dataset](https://www.kaggle.com/datasets/juhibhojani/house-price), but that dataset was not used in this edition.

## Run locally

Prerequisites: Python 3.12, Node.js 20 or newer, and a terminal. Everything runs locally. No API keys, accounts, cloud services, or paid plans are required. No form details are sent externally or persisted by the local app.

### 1. Python dependencies and train the demo model (from repository root)

```sh
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cd notebooks/data
python generate_synthetic.py
cd ../..
python notebooks/train_portfolio.py --csv notebooks/data/house_prices.csv --source synthetic
```

This produces `backend/models/house_price.pkl`, `backend/models/metadata.json`, a location list, and a fresh evaluation chart. The model pickle and CSV are intentionally excluded from Git; train the model yourself instead of loading an untrusted pickle. Use only the synthetic generator for the bundled exercise.

### 2. Backend (keep the first terminal open)

```sh
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation. `/health`, `/metadata` and `/predict` expose model readiness, evidence and estimates. The model artifact is loaded once at startup. Optional local environment settings are in `backend/.env.example`.

### 3. Frontend (second terminal, from repository root)

```sh
cd frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`, click **Load example**, then **Estimate price**. The Vite development proxy relays requests to the local FastAPI backend. Optional overrides are documented in `frontend/.env.example`. A production deployment needs its own trusted API host and narrowly scoped CORS settings; no public hosted API is supplied.

## Data handling and model evaluation

- Parse inconsistent price and area formats; remove unusable rows and exact duplicates. Use carpet area only (not interchangeable with super area).
- Partition 60% training, 20% validation and 20% held-out test. Learn frequent location grouping on training only; fit imputation, scaling and one-hot encoding within each model pipeline.
- Compare median baseline, linear regression and random forest on **validation MAE**. Refit the selected model on train + validation, then measure it on the untouched final test split. Do not strip difficult target outliers from the test set.
- API restricts input categories, bounds numerical inputs, handles unknown locations, rejects out-of-training-range area and nonfinite/nonpositive predictions. UI distinguishes model connectivity, errors and limitations.

### Recorded reproducible synthetic run

| Evidence | Result |
|---|---:|
| Raw generated rows | 6,020 |
| Usable rows | 5,054 |
| Held-out test rows | 1,011 |
| Selected model | Linear regression |
| Test MAE | ₹4,367,907 (43.7 lakh) |
| Median baseline MAE | ₹5,409,735 (54.1 lakh) |
| Test R² | 0.133 |

These are **synthetic holdout** results, not market accuracy or a confidence interval. The error remains substantial; the chart is generated from actual predictions. Dataset generation and split seeds are fixed, and the training script emits exact metrics and data assumptions. Real data would require an authorized source, provenance checks, market-specific validation and temporal/geographic evaluation.

## Verify

Train the demo model first as described above. Stop any servers on ports 8000 and 4173 before the integration test.

```sh
cd backend
python -m unittest discover -s tests -v
cd ../frontend
npm ci
npm run build
cd ..
python frontend/tests/live_http.py
```

Verified for this edition: 13 backend tests, TypeScript and Vite production build, and an actual built-frontend proxy round trip to FastAPI (health, metadata, successful prediction and invalid-input rejection). The standalone automated Chromium smoke test was blocked by a missing binary in the original environment. A separate desktop managed-browser preview captured the actual estimator form and successful result; no automated browser suite or mobile-layout verification is claimed. The included `frontend/tests/browser_smoke.py` can be run from root after installing `playwright` and a local Chromium and starting both development servers. Set `CHROMIUM_PATH` to a local executable if needed.

```sh
python -m pip install playwright
python -m playwright install chromium
python frontend/tests/browser_smoke.py
```

## Attribution

Original project by Ahmed Khater (`hamedxx420-rgb`): [source repository](https://github.com/hamedxx420-rgb/-/tree/main/house-price-project), commit [`3ac5db2`](https://github.com/hamedxx420-rgb/-/commit/3ac5db2a7fbb72fd477f886c7295ff7cfd06715e). This is an **AI-assisted portfolio edition** of that existing project, with revised training, API validation, frontend UX and verification. The historical original implementation in this canonical repository is preserved unchanged; this edition is isolated in `portfolio-edition/`. No unverified third-party data, credentials, private documents or historical training artifacts are included. No additional license is asserted.
