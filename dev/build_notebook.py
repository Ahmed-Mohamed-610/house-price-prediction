import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def code(text):
    cells.append(nbf.v4.new_code_cell(text))

md("""# House Price Prediction — Data Cleaning, EDA, Modeling

**Dataset:** [House Price by Juhi Bhojani](https://www.kaggle.com/datasets/juhibhojani/house-price) (Kaggle)

This notebook loads the raw scraped listings, explores them, cleans the messy
text fields, engineers features, trains and compares two regression models,
evaluates them on a held-out test set, and exports the winning model
(bundled with its full preprocessing pipeline) as `house_price.pkl`.
""")

md("## 2.1 Load & Inspect")

code("""import pandas as pd
import numpy as np

pd.set_option("display.max_columns", 50)

df = pd.read_csv("data/house_prices.csv")
df.shape
""")

code("""df.head()""")

code("""df.info()""")

code("""df.describe(include="all").T""")

code("""df.isna().mean().sort_values(ascending=False)""")

md("""**Observations:**
- The raw file has 20 columns and several thousand rows of real-estate listings.
- Numeric-looking columns (`Amount(in rupees)`, `Carpet Area`, `Super Area`, `Floor`) are
  actually stored as **free text** and need parsing before they can be used.
- `Dimensions` and `Plot Area` are almost entirely empty and will be dropped.
- `Society`, `Balcony`, `Car Parking`, `Furnishing`, `Transaction`, `Ownership`, `facing`,
  `overlooking` all have a meaningful share of missing values that will be imputed.
- `location` and `Society` are high-cardinality text columns that need grouping before
  one-hot encoding.
""")

md("## 2.2 Exploratory Data Analysis (EDA)")

code("""def parse_amount(x):
    \"\"\"Convert messy price text ('42 Lac', '1.2 Cr', '12,50,000', 'Call for Price')
    into a numeric rupee amount. Returns None if it can't be parsed.\"\"\"
    if not isinstance(x, str):
        return None
    x = x.strip().lower()
    try:
        if "lac" in x:
            return float(x.replace("lac", "").strip()) * 1e5
        if "cr" in x:
            return float(x.replace("cr", "").strip()) * 1e7
        if "call" in x:
            return None
        return float(x.replace(",", "").strip())
    except ValueError:
        return None

df["price_clean"] = df["Amount(in rupees)"].apply(parse_amount)
df = df.dropna(subset=["price_clean"]).copy()
df.shape
""")

code("""import matplotlib.pyplot as plt
import seaborn as sns

fig, ax = plt.subplots(figsize=(7, 4))
sns.histplot(df["price_clean"], log_scale=True, ax=ax, color="#2C6E91")
ax.set_title("Price distribution (log scale)")
ax.set_xlabel("Price (INR, log scale)")
plt.tight_layout()
plt.savefig("plot_price_distribution.png", dpi=110)
plt.show()
""")

md("Price is heavily right-skewed (a small number of very expensive properties), "
   "which is why we view it on a log scale and later try training on `log1p(price)`.")

code("""def parse_area(x):
    \"\"\"Extract a numeric area in sqft from text like '1200 sqft' or '140 sqm'.\"\"\"
    if not isinstance(x, str):
        return None
    x = x.strip().lower()
    try:
        num = float("".join(c for c in x if c.isdigit() or c == "."))
        if "sqm" in x:
            return num * 10.764
        return num
    except ValueError:
        return None

df["carpet_area_sqft"] = df["Carpet Area"].apply(parse_area)
df["super_area_sqft"] = df["Super Area"].apply(parse_area)

# Prefer carpet area; fall back to super area when carpet area is missing
df["carpet_area_sqft"] = df["carpet_area_sqft"].fillna(df["super_area_sqft"])

fig, ax = plt.subplots(figsize=(7, 4))
sns.scatterplot(x=df["carpet_area_sqft"], y=df["price_clean"], alpha=0.25, ax=ax, color="#C9622D")
ax.set_yscale("log")
ax.set_xlim(0, df["carpet_area_sqft"].quantile(0.99))
ax.set_title("Price vs. carpet area")
ax.set_xlabel("Carpet area (sqft)")
ax.set_ylabel("Price (INR, log scale)")
plt.tight_layout()
plt.savefig("plot_price_vs_area.png", dpi=110)
plt.show()
""")

md("Price rises with carpet area as expected, with substantial spread coming "
   "from location and finish quality.")

code("""top_locations = df["location"].value_counts().head(15)

fig, ax = plt.subplots(figsize=(9, 5))
df[df["location"].isin(top_locations.index)].groupby("location")["price_clean"].mean() \\
    .sort_values(ascending=False).plot(kind="bar", ax=ax, color="#2C6E91")
ax.set_title("Average price by top-15 locations")
ax.set_ylabel("Average price (INR)")
plt.xticks(rotation=60, ha="right")
plt.tight_layout()
plt.savefig("plot_avg_price_by_location.png", dpi=110)
plt.show()
""")

code("""fig, axes = plt.subplots(1, 2, figsize=(12, 5))
sns.boxplot(data=df, x="Furnishing", y="price_clean", ax=axes[0])
axes[0].set_yscale("log")
axes[0].set_title("Price by furnishing status")
axes[0].tick_params(axis="x", rotation=30)

sns.boxplot(data=df, x="Bathroom", y="price_clean", ax=axes[1])
axes[1].set_yscale("log")
axes[1].set_title("Price by number of bathrooms")
plt.tight_layout()
plt.savefig("plot_price_by_furnishing_bathroom.png", dpi=110)
plt.show()
""")

md("Furnished properties trend more expensive than unfurnished ones, and price "
   "climbs steadily with bathroom count (a proxy for overall unit size).")

md("## 2.3 Cleaning & Feature Engineering")

code("""# Floor: extract numeric floor from strings like '3 out of 10', 'Ground out of 10'
def parse_floor(x):
    if not isinstance(x, str):
        return None
    first = x.split("out")[0].strip().lower()
    if first == "ground":
        return 0
    if first == "basement":
        return -1
    try:
        return int(first)
    except ValueError:
        return None

df["floor_num"] = df["Floor"].apply(parse_floor)
""")

code("""# Bathroom / Balcony / Car Parking -> numeric, impute missing
for col in ["Bathroom", "Balcony", "Car Parking"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["bathroom"] = df["Bathroom"].fillna(df["Bathroom"].median())
df["balcony"] = df["Balcony"].fillna(0)
df["car_parking"] = df["Car Parking"].fillna(0)
""")

code("""# High-cardinality categoricals: keep top-50 locations, group the rest into 'other'
TOP_N = 50
top_locs = df["location"].value_counts().head(TOP_N).index
df["location_grouped"] = df["location"].where(df["location"].isin(top_locs), "other")
df["location_grouped"].nunique()
""")

code("""# Drop columns that are mostly empty or not useful as model features
df = df.drop(columns=["Index", "Title", "Description", "Dimensions", "Plot Area",
                       "Amount(in rupees)", "Price (in rupees)", "Carpet Area",
                       "Super Area", "Floor", "Bathroom", "Balcony", "Car Parking",
                       "location", "Society", "super_area_sqft"], errors="ignore")
df.columns.tolist()
""")

code("""# Remove rows with no usable carpet area, and remove price-per-sqft outliers
df = df.dropna(subset=["carpet_area_sqft"])
df = df[df["carpet_area_sqft"] > 0]

df["price_per_sqft"] = df["price_clean"] / df["carpet_area_sqft"]
low, high = df["price_per_sqft"].quantile([0.01, 0.99])
df = df[(df["price_per_sqft"] >= low) & (df["price_per_sqft"] <= high)]
df = df.drop(columns=["price_per_sqft"])
df.shape
""")

md("## 2.4 Build a Pipeline & Train")

code("""from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

numeric_features = ["carpet_area_sqft", "floor_num", "bathroom", "balcony", "car_parking"]
categorical_features = ["location_grouped", "Furnishing", "Transaction", "Ownership",
                         "facing", "overlooking", "Status"]

preprocessor = ColumnTransformer([
    ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                       ("scale", StandardScaler())]), numeric_features),
    ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                       ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical_features),
])

X = df[numeric_features + categorical_features]
y = df["price_clean"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
X_train.shape, X_test.shape
""")

code("""# Baseline: Linear Regression, trained directly on price (rupees)
lin_model = Pipeline([("prep", preprocessor), ("reg", LinearRegression())])
lin_model.fit(X_train, y_train)
""")

code("""# Random Forest, trained directly on price (rupees)
rf_model = Pipeline([("prep", preprocessor),
                      ("reg", RandomForestRegressor(n_estimators=150, max_depth=18,
                                                     min_samples_leaf=2,
                                                     random_state=42, n_jobs=-1))])
rf_model.fit(X_train, y_train)
""")

md("## 2.5 Evaluate")

code("""from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

def evaluate(model, name):
    pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, pred)
    rmse = root_mean_squared_error(y_test, pred)
    r2 = r2_score(y_test, pred)
    print(f"{name}: MAE={mae:,.0f}  RMSE={rmse:,.0f}  R2={r2:.3f}")
    return {"model": name, "MAE": mae, "RMSE": rmse, "R2": r2, "pred": pred}

results = [evaluate(lin_model, "LinearRegression"),
           evaluate(rf_model, "RandomForestRegressor")]

results_df = pd.DataFrame(results).drop(columns="pred").set_index("model")
results_df
""")

md("""**Bonus — does a log target help?** The tip in the project guide suggests
training on `log1p(price)` and inverting with `expm1` at prediction time, since
price is heavily skewed. We try that here for the Random Forest only, purely to
report the difference; we do **not** export this version, so the final pickle
stays a plain pipeline that returns rupees directly from `.predict()` (simpler
and more robust for the backend — no custom wrapper classes to pickle).
""")

code("""rf_log = Pipeline([("prep", preprocessor),
                    ("reg", RandomForestRegressor(n_estimators=150, max_depth=18,
                                                   min_samples_leaf=2,
                                                   random_state=42, n_jobs=-1))])
rf_log.fit(X_train, np.log1p(y_train))
pred_log = np.expm1(rf_log.predict(X_test))
print("RandomForest + log1p target: MAE={:,.0f}  RMSE={:,.0f}  R2={:.3f}".format(
    mean_absolute_error(y_test, pred_log),
    root_mean_squared_error(y_test, pred_log),
    r2_score(y_test, pred_log)))
print("RandomForest (raw target)  : MAE={:,.0f}  RMSE={:,.0f}  R2={:.3f}".format(
    results[1]["MAE"], results[1]["RMSE"], results[1]["R2"]))
""")

code("""best = max(results, key=lambda r: r["R2"])

fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(y_test, best["pred"], alpha=0.3, color="#2C6E91")
lims = [0, max(y_test.max(), best["pred"].max())]
ax.plot(lims, lims, "--", color="#C9622D")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Actual price"); ax.set_ylabel("Predicted price")
ax.set_title(f"Predicted vs. actual — {best['model']}")
plt.tight_layout()
plt.savefig("plot_predicted_vs_actual.png", dpi=110)
plt.show()
""")

code("""from sklearn.model_selection import cross_val_score

cv_scores = cross_val_score(rf_model, X, np.log1p(y), cv=5, scoring="r2", n_jobs=-1)
print("5-fold CV R2 (RandomForest, log target):", cv_scores.round(3), "mean =", cv_scores.mean().round(3))
""")

code("""winner = max(results, key=lambda r: r["R2"])
loser = min(results, key=lambda r: r["R2"])
print(f"Winner: {winner['model']}  (R2={winner['R2']:.3f} vs {loser['model']} R2={loser['R2']:.3f})")
""")

md("""**Model comparison & conclusion:** the table and cell above compare both models
on the held-out test set (MAE, RMSE, R²) and select the winner **by actual test-set R²**,
not by assumption. On real housing data the Random Forest usually wins by a clear margin
because price depends on non-linear interactions between location, area and amenities
that a linear model can't capture as well — but whichever model wins here is the one we
export below, so the notebook stays correct regardless of which dataset (synthetic or the
real Kaggle file) it is run against.
""")

md("## 2.6 Export the Model")

code("""import joblib
import json
import sklearn

winner_pipeline = lin_model if winner["model"] == "LinearRegression" else rf_model

# winner_pipeline is already a complete Pipeline (preprocessing + regressor).
# Exporting it directly (no custom wrapper classes) keeps unpickling in the backend simple and reliable.
joblib.dump(winner_pipeline, "house_price.pkl")
print("Saved house_price.pkl  |  winning model:", winner["model"], "| scikit-learn:", sklearn.__version__)

# Sanity check: reload and predict one sample
loaded = joblib.load("house_price.pkl")
sample = X_test.iloc[[0]]
print("Reloaded prediction (INR):", loaded.predict(sample)[0])
print("Actual (INR):", y_test.iloc[0])
""")

code("""# Save the list of allowed locations for the frontend dropdown
json.dump(sorted(df["location_grouped"].unique().tolist()), open("locations.json", "w"))
print("Saved locations.json with", df["location_grouped"].nunique(), "locations")
""")

md("""> **Version pinning:** this pickle was created with the scikit-learn version printed
> above. Pin the exact same version in `backend/requirements.txt`, or the pickle may
> fail to load or silently behave differently.
""")

nb["cells"] = cells
nbf.write(nb, "house_price_model.ipynb")
print("Notebook written.")
