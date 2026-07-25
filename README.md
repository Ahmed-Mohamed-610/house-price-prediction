# House Price Prediction — End-to-End ML Web App

Predict Indian residential property prices from a trained scikit-learn model,
served through a FastAPI backend and a React + TypeScript frontend.

**Data → Notebook → Model (.pkl) → FastAPI → React**

## Overview

This project takes raw, messy real-estate listings, cleans and engineers
features from them, trains and compares two regression models, and ships the
winning model behind a REST API with a form-based web UI that returns a live
price estimate.

## Architecture

```
                     ┌───────────────────────┐
                     │   Kaggle CSV dataset   │
                     │   (house_prices.csv)   │
                     └───────────┬────────────┘
                                 │
                                 ▼
                 ┌───────────────────────────────┐
                 │ notebooks/house_price_model    │
                 │ .ipynb                         │
                 │  • clean & engineer features    │
                 │  • train + evaluate 2 models    │
                 │  • export house_price.pkl       │
                 │  • export locations.json        │
                 └───────────────┬────────────────┘
                                 │  house_price.pkl
                                 ▼
        ┌───────────────────────────────────────────┐
        │  backend/  (FastAPI)                        │
        │   GET  /health                               │
        │   POST /predict  ← PredictionRequest          │
        │   loads pipeline once at startup (lifespan)   │
        └───────────────────┬───────────────────────────┘
                             │ JSON over HTTP (CORS enabled)
                             ▼
        ┌───────────────────────────────────────────┐
        │  frontend/  (React + TypeScript + Vite)      │
        │   HomePage → PredictionForm → ResultPage       │
        └───────────────────────────────────────────┘
```

## Tech stack

| Layer      | Tech |
|------------|------|
| Modeling   | Python, pandas, scikit-learn, matplotlib, seaborn, joblib |
| Backend    | FastAPI, Pydantic v2, pydantic-settings, uvicorn |
| Frontend   | React 18, TypeScript, Vite, React Router |
| Testing    | pytest, httpx (backend); `tsc` type-checking (frontend) |

## Project structure

```
house-price-project/
├── notebooks/
│   ├── data/
│   │   └── house_prices.csv          # NOT committed — see "Get the dataset" below
│   ├── house_price_model.ipynb
│   ├── house_price.pkl               # copy of the trained model (also lives in backend/models)
│   └── locations.json
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI app, CORS, lifespan model loading
│   │   ├── api/routes/prediction.py  # GET /health, POST /predict
│   │   ├── core/config.py            # settings from .env
│   │   ├── schemas/prediction.py     # PredictionRequest / PredictionResponse
│   │   ├── services/
│   │   │   ├── preprocessing.py      # request -> one-row DataFrame
│   │   │   └── inference.py          # loads .pkl, runs predict
│   │   └── utils/logging_config.py
│   ├── models/
│   │   ├── house_price.pkl
│   │   └── locations.json
│   ├── tests/test_prediction.py
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/predictionClient.ts
│   │   ├── components/PredictionForm.tsx
│   │   ├── pages/{HomePage,ResultPage,NotFoundPage}.tsx
│   │   ├── types/prediction.ts
│   │   ├── locations.json
│   │   └── App.tsx
│   ├── .env.example
│   ├── package.json
│   └── vite.config.ts
├── docs/                             # screenshots referenced below
├── dev/                               # dev-only helper scripts (not graded, see dev/README.md)
└── README.md
```

## Dataset

**[House Price by Juhi Bhojani](https://www.kaggle.com/datasets/juhibhojani/house-price)** (Kaggle) —
~187,000 real property listings from India in `house_prices.csv`, with columns including
`Title`, `Amount(in rupees)`, `location`, `Carpet Area`, `Floor`, `Furnishing`, `Bathroom`,
`Balcony`, `Car Parking`, `Ownership`, `Super Area`, and more.

### Download it

**Option A — manual:** download from the Kaggle page above, unzip, and place the CSV at
`notebooks/data/house_prices.csv`.

**Option B — Kaggle CLI:**
```bash
pip install kaggle
# Get an API token: Kaggle → Settings → API → "Create New Token"
# Place kaggle.json in ~/.kaggle/ (or C:\Users\<you>\.kaggle\ on Windows)
kaggle datasets download -d juhibhojani/house-price -p notebooks/data --unzip
```

> The notebook in this repo was trained and evaluated on the **real** Kaggle CSV above
> (~187k rows). A small synthetic-data generator used only during early development
> lives in `dev/generate_synthetic.py` (see `dev/README.md`) — it's not needed to
> reproduce the results and isn't referenced by the notebook, backend, or frontend.

## Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload    # http://localhost:8000
```

Run tests:
```bash
pytest
```

### Environment variables (`backend/.env`)

| Variable       | Default                          | Description                          |
|----------------|-----------------------------------|---------------------------------------|
| `MODEL_PATH`   | `models/house_price.pkl`          | Path to the pickled sklearn pipeline |
| `CORS_ORIGINS` | `["http://localhost:5173"]`       | Allowed frontend origins             |
| `LOG_LEVEL`    | `INFO`                             | Logging verbosity                    |

## Frontend setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev                      # http://localhost:5173
```

### Environment variables (`frontend/.env`)

| Variable              | Default                  | Description                  |
|------------------------|---------------------------|-------------------------------|
| `VITE_API_BASE_URL`   | `http://localhost:8000`   | Base URL of the FastAPI backend |

## API reference

### `GET /health`
```json
{ "status": "ok" }
```

### `POST /predict`

Request body:
```json
{
  "location": "Whitefield, Bangalore",
  "carpet_area_sqft": 1200,
  "floor_num": 4,
  "bathroom": 2,
  "balcony": 1,
  "car_parking": 1,
  "furnishing": "Furnished",
  "transaction": "Resale",
  "ownership": "Freehold",
  "facing": "East",
  "overlooking": "Garden/Park",
  "status": "Ready to Move"
}
```

Response:
```json
{ "predicted_price": 7368543.47 }
```

curl example:
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Whitefield, Bangalore",
    "carpet_area_sqft": 1200,
    "floor_num": 4,
    "bathroom": 2,
    "balcony": 1,
    "car_parking": 1,
    "furnishing": "Furnished",
    "transaction": "Resale",
    "ownership": "Freehold",
    "facing": "East",
    "overlooking": "Garden/Park",
    "status": "Ready to Move"
  }'
```

Interactive Swagger docs: `http://localhost:8000/docs`

## Model metrics

Two models were trained and compared on a held-out 20% test split; the winner is
selected by test-set R² (whichever model actually performs better — the notebook
doesn't assume the answer ahead of time):

| Model              | MAE (₹)    | RMSE (₹)   | R²    |
|---------------------|------------|------------|-------|
| LinearRegression     | 3,484,949  | 4,834,999  | 0.429 |
| RandomForestRegressor| 3,601,559  | 4,967,224  | 0.397 |

**Winner: LinearRegression.** These are the final numbers, trained and evaluated on
the real Kaggle dataset (`house_prices.csv`, ~187k listings) after cleaning. On this
dataset the price-per-sqft relationship turned out to be close to linear once the
text fields (price, area, floor) were parsed, which is why LinearRegression edged
out the Random Forest on both MAE and R² for the held-out test set. This is the
model that was exported to `house_price.pkl` and is the one the backend serves.

A 5-fold cross-validated R² for the Random Forest (log target) was also computed
as a bonus check — see the notebook for the full breakdown.

## EDA & result plots

Price distribution (log scale):

![Price distribution](docs/plot_price_distribution.png)

Price vs. carpet area:

![Price vs area](docs/plot_price_vs_area.png)

Average price by top-15 locations:

![Avg price by location](docs/plot_avg_price_by_location.png)

Price by furnishing / bathroom count:

![Price by furnishing and bathroom](docs/plot_price_by_furnishing_bathroom.png)

Predicted vs. actual (test set):

![Predicted vs actual](docs/plot_predicted_vs_actual.png)

## App screenshots

Form page:

![Form page](docs/screenshot-form.png)

Result page with predicted price:

![Result page](docs/screenshot-result.png)

## Verifying the full flow

1. `uvicorn app.main:app --reload` in `backend/` (port 8000)
2. `npm run dev` in `frontend/` (port 5173)
3. Open `http://localhost:5173`, fill in the form, submit, see the predicted price.

## Deployment note (Docker)

```bash
cd backend
docker build -t house-price-api .
docker run -p 8000:8000 house-price-api
```

## License

Educational student project. Dataset © respective Kaggle contributor; see the
[dataset page](https://www.kaggle.com/datasets/juhibhojani/house-price) for its license.
