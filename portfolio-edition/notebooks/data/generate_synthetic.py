"""
Generates a SYNTHETIC stand-in for the Kaggle 'House Price' dataset
(https://www.kaggle.com/datasets/juhibhojani/house-price), matching its
column names and messy formatting (text prices, text areas, "X out of Y"
floors, high-cardinality locations, missing values).

The generated data are only for the educational demonstration and are not
market listings. Do not overwrite or confuse separately licensed real data.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 6000

cities = ["Mumbai", "Pune", "Bangalore", "Delhi", "Noida", "Gurgaon", "Chennai",
          "Hyderabad", "Kolkata", "Ahmedabad", "Thane", "Navi Mumbai"]
localities = ["Sector {}".format(i) for i in range(1, 60)] + \
             ["Phase {}".format(i) for i in range(1, 20)] + \
             ["Whitefield", "Andheri West", "Kharadi", "Baner", "Wakad",
              "Velachery", "Gachibowli", "Salt Lake", "Sarjapur Road", "Dwarka"]

def rand_location():
    return f"{rng.choice(localities)}, {rng.choice(cities)}"

furnishing_opts = ["Furnished", "Semi-Furnished", "Unfurnished", None]
transaction_opts = ["New Property", "Resale", None]
ownership_opts = ["Freehold", "Leasehold", "Co-operative Society", None]
facing_opts = ["East", "West", "North", "South", "North-East", "South-West", None]
overlooking_opts = ["Garden/Park", "Main Road", "Pool", "Not Available", None]
status_opts = ["Ready to Move", "Under Construction"]

rows = []
for i in range(N):
    carpet_sqft = int(rng.normal(1100, 500))
    carpet_sqft = max(280, carpet_sqft)
    super_sqft = int(carpet_sqft * rng.uniform(1.1, 1.35))

    # area sometimes reported in sqm, sometimes sqft, sometimes missing
    area_unit = rng.choice(["sqft", "sqm", "missing"], p=[0.75, 0.15, 0.10])
    if area_unit == "sqft":
        carpet_area = f"{carpet_sqft} sqft"
        super_area = f"{super_sqft} sqft"
    elif area_unit == "sqm":
        carpet_area = f"{round(carpet_sqft / 10.764)} sqm"
        super_area = f"{round(super_sqft / 10.764)} sqm"
    else:
        carpet_area = None
        super_area = f"{super_sqft} sqft" if rng.random() > 0.3 else None

    bathrooms = int(np.clip(rng.normal(2, 1), 1, 6))
    balconies = rng.choice([0, 1, 2, 3, None], p=[0.15, 0.35, 0.30, 0.10, 0.10])
    car_parking = rng.choice([0, 1, 2, None], p=[0.2, 0.5, 0.2, 0.1])

    total_floors = int(rng.integers(1, 30))
    floor_no = rng.integers(0, total_floors + 1)
    floor_str = "Ground out of {}".format(total_floors) if floor_no == 0 else \
        f"{floor_no} out of {total_floors}"
    if rng.random() < 0.05:
        floor_str = "Basement out of {}".format(total_floors)
    if rng.random() < 0.05:
        floor_str = None

    # price per sqft varies by "city tier"
    base_ppsf = rng.choice([4500, 6000, 9000, 13000], p=[0.35, 0.3, 0.25, 0.10])
    noise = rng.normal(1.0, 0.25)
    price_rupees = max(150000, super_sqft * base_ppsf * noise)

    # sprinkle in some absurd outliers on purpose (to be cleaned later)
    if rng.random() < 0.01:
        price_rupees *= rng.choice([0.02, 15])

    # format price as messy text like the real Kaggle dataset
    fmt_choice = rng.choice(["lac", "cr", "call", "plain"], p=[0.55, 0.30, 0.05, 0.10])
    if fmt_choice == "lac":
        amount_text = f"{round(price_rupees / 1e5, 2)} Lac"
    elif fmt_choice == "cr":
        amount_text = f"{round(price_rupees / 1e7, 2)} Cr"
    elif fmt_choice == "call":
        amount_text = "Call for Price"
    else:
        amount_text = f"{int(price_rupees):,}"

    loc = rand_location()
    society = f"{rng.choice(['Green', 'Sunrise', 'Palm', 'Royal', 'Silver', 'Lake'])} " \
              f"{rng.choice(['Residency', 'Heights', 'Enclave', 'Towers', 'Meadows'])} " \
              f"{rng.integers(1, 400)}"

    rows.append({
        "Index": i,
        "Title": f"{bathrooms}BHK Flat for Sale in {loc}",
        "Description": "Spacious well-ventilated property with modern amenities.",
        "Amount(in rupees)": amount_text,
        "Price (in rupees)": amount_text,
        "location": loc,
        "Carpet Area": carpet_area,
        "Status": rng.choice(status_opts),
        "Floor": floor_str,
        "Transaction": rng.choice(transaction_opts),
        "Furnishing": rng.choice(furnishing_opts),
        "facing": rng.choice(facing_opts),
        "overlooking": rng.choice(overlooking_opts),
        "Society": society if rng.random() > 0.2 else None,
        "Bathroom": bathrooms if rng.random() > 0.05 else None,
        "Balcony": balconies,
        "Car Parking": car_parking,
        "Ownership": rng.choice(ownership_opts),
        "Super Area": super_area,
        "Dimensions": None,
        "Plot Area": None,
    })

df = pd.DataFrame(rows)

# a few fully duplicate rows + some fully-empty-price rows, like real scraped data
df = pd.concat([df, df.sample(20, random_state=1)], ignore_index=True)
blank_price_idx = df.sample(30, random_state=2).index
df.loc[blank_price_idx, "Amount(in rupees)"] = None

output = Path(__file__).resolve().with_name("house_prices.csv")
df.to_csv(output, index=False)
print("Wrote", len(df), "rows to", output)
