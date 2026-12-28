# Ghar — House Price Estimation

**End-to-end educational ML project** · Python/scikit-learn · FastAPI · React/TypeScript

A reproducible regression experiment and property-scenario workbench, using the original project’s deterministic synthetic-data generator. The interface offers a sample form, a live model card, validation, and a result view with explicit limitations.

> **Not a property valuation.** The model uses generated synthetic data, not market listings. The results are an educational demonstration of model selection, evaluation and deployment. Do not use it for purchasing, pricing or investment decisions.

![Actual evaluation on synthetic holdout](docs/test_predictions.png)

## Running application screenshots

![Estimator form](docs/ghar-home.jpg)

![Successful result with limitations](docs/ghar-result.jpg)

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

This produces `backend/models/house_price.pkl`, `backend/models/metadata.json`, a location list, and a fresh evaluation chart. Retrain after upgrading to version 2.1; old metadata is intentionally rejected. The model fingerprint binds the descriptor to the locally trained binary and the source CSV has its own identifier. The model pickle and CSV are intentionally excluded from Git; train the model yourself instead of loading an untrusted pickle. Use only the synthetic generator for the bundled exercise.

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
- The API validates every numeric feature against final development-data ranges, rejects unsupported fitted categories, and maps unknown locations to an actually learned “other” category only when available. The metadata response exposes the fitted option catalog, data partitions and artifact identifiers. Startup checks catch mixed model/metadata files and scikit-learn-version mismatches before loading the locally trained artifact; hashes detect accidental mismatches, not malicious pickle authorship. The frontend does not offer unsupported choices or submit before metadata loads. Every result repeats the model identity and held-out MAE, clearly distinguished from an individual prediction interval.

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

Verified in version 2.1: 26 backend tests, TypeScript and Vite production build, actual built-frontend proxy health/metadata/prediction/rejection, and real desktop/mobile Chromium interactions. Tests additionally cover malformed metadata and model identity changes; the result shows the held-out average error, and editing retains scenario inputs. The original evaluation metrics reproduced without change. [View verification and actual screenshots](docs/verification.md). The integration runner starts both servers and optionally runs the included Chromium browser smoke test. Install Playwright and its browser first; set `CHROMIUM_PATH` to a local executable if needed. Optional `GHAR_API_PORT` / `GHAR_FRONTEND_PORT` avoid conflicting local integration ports.

```sh
python -m pip install playwright
python -m playwright install chromium
python frontend/tests/live_http.py --browser
```

## Attribution

Original project by Ahmed Khater (`hamedxx420-rgb`): [source repository](https://github.com/hamedxx420-rgb/-/tree/main/house-price-project), commit [`3ac5db2`](https://github.com/hamedxx420-rgb/-/commit/3ac5db2a7fbb72fd477f886c7295ff7cfd06715e). This is an **AI-assisted portfolio edition** of that existing project, with revised training, API validation, frontend UX and verification. The historical original implementation in this canonical repository is preserved unchanged; this edition is isolated in `portfolio-edition/`. No unverified third-party data, credentials, private documents or historical training artifacts are included. No additional license is asserted.
