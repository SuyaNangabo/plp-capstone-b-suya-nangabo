"""PesaPap synthetic data generator (Track B capstone).

Creates two raw files in data/raw/:
    users.csv         one row per registered user (contains personal data)
    transactions.csv  one row per transaction
The data is fictional. Problems are added on purpose so the
data-quality audit has something to find. The fixed seed means
everyone who runs this file gets exactly the same data.
"""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
os.makedirs(folder, exist_ok=True)

# ---------- users ----------
n = 4000
first = ["Achieng", "Brian", "Wanjiru", "Otieno", "Faith", "Kevin", "Mercy", "Dennis",
         "Aisha", "Peter", "Njeri", "Hassan", "Cynthia", "Collins", "Wambui", "Juma"]
last = ["Kamau", "Odhiambo", "Mwangi", "Wekesa", "Omondi", "Kiptoo", "Njoroge", "Ali",
        "Mutua", "Chebet", "Owino", "Karanja", "Akinyi", "Kariuki", "Barasa", "Mohamed"]
phones = rng.choice(np.arange(10000000, 99999999), n, replace=False)
# signups from 1 Jan to 31 Oct 2026; marketing was cut in September, so fewer join after that
day_weights = np.where(np.arange(304) < 243, 1.0, 0.45)
day_weights = day_weights / day_weights.sum()

users = pd.DataFrame({
    "phone": ["07" + str(p) for p in phones],
    "full_name": [a + " " + b for a, b in zip(rng.choice(first, n), rng.choice(last, n))],
    "national_id": rng.integers(20000000, 40000000, n).astype(str),
    "age": rng.integers(18, 61, n),
    "county": rng.choice(["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Uasin Gishu", "Kiambu"],
                         n, p=[0.32, 0.16, 0.14, 0.14, 0.12, 0.12]),
    "acquisition_channel": rng.choice(["Referral", "Agent", "Social", "Search"], n,
                                      p=[0.22, 0.28, 0.30, 0.20]),
    "signup_date": pd.to_datetime("2026-01-01")
                   + pd.to_timedelta(rng.choice(304, n, p=day_weights), unit="D"),
})

# ---------- behaviour (how each user transacts) ----------
end_date = pd.Timestamp("2026-11-15")            # the extract was taken mid-November
churn = users["acquisition_channel"].map({"Referral": 0.10, "Agent": 0.14,
                                          "Search": 0.16, "Social": 0.25}).to_numpy()
churn = churn + np.where(users["age"] < 25, 0.06, 0)
n_products = rng.choice([1, 2, 3, 4], n, p=[0.35, 0.35, 0.20, 0.10])
churn = churn * (1 - 0.18 * (n_products - 1))
rate = users["acquisition_channel"].map({"Referral": 4.5, "Agent": 5.0,
                                         "Search": 3.5, "Social": 3.0}).to_numpy()
size = users["acquisition_channel"].map({"Referral": 1.25, "Agent": 0.85,
                                         "Search": 1.0, "Social": 0.9}).to_numpy()
never = rng.random(n) < users["acquisition_channel"].map(
    {"Referral": 0.04, "Agent": 0.05, "Search": 0.08, "Social": 0.14}).to_numpy()

products = ["Send Money", "Airtime", "Bill Pay", "Merchant Pay"]
log_mean = {"Send Money": 7.3, "Airtime": 5.0, "Bill Pay": 7.2, "Merchant Pay": 6.6}

rows = []
for i in range(n):
    if never[i]:
        continue
    my_products = rng.choice(products, n_products[i], replace=False,
                             p=[0.4, 0.3, 0.15, 0.15])
    start = users.loc[i, "signup_date"]
    month_start = start
    while month_start <= end_date:
        month_end = min(month_start + pd.Timedelta(days=30), end_date)
        days = (month_end - month_start).days + 1
        k = rng.poisson(rate[i] * days / 31)
        for _ in range(k):
            product = rng.choice(my_products)
            rows.append([users.loc[i, "phone"],
                         month_start + pd.Timedelta(days=int(rng.integers(0, days))),
                         product,
                         round(rng.lognormal(log_mean[product], 0.8) * size[i])])
        if rng.random() < churn[i]:
            break
        month_start = month_start + pd.Timedelta(days=31)

txns = pd.DataFrame(rows, columns=["phone", "txn_date", "product", "amount"])
txns = txns.sort_values("txn_date").reset_index(drop=True)
m = len(txns)
txns.insert(0, "txn_id", ["TX" + str(100001 + i) for i in range(m)])
txns["status"] = rng.choice(["Completed", "Failed"], m, p=[0.96, 0.04])

# ---------- add realistic data-quality problems ----------
# users: inconsistent and missing county, invalid ages, mixed date formats, duplicates
users["signup_date"] = users["signup_date"].dt.strftime("%Y-%m-%d")
idx = rng.choice(n, 160, replace=False)
users.loc[idx[:60], "county"] = users.loc[idx[:60], "county"].str.lower()
users.loc[idx[60:110], "county"] = " " + users.loc[idx[60:110], "county"].str.upper() + " "
users.loc[idx[110:], "county"] = np.nan
users.loc[rng.choice(n, 25, replace=False), "age"] = rng.choice([0, 7, 150, 999], 25)
idx = rng.choice(n, 90, replace=False)
users.loc[idx, "signup_date"] = users.loc[idx, "signup_date"].str.replace("-", "/")
users = pd.concat([users, users.sample(30, random_state=1)], ignore_index=True)

# transactions: some dates moved 60 days earlier (some fall before the user signed up)
idx = rng.choice(m, 300, replace=False)
txns.loc[idx, "txn_date"] = txns.loc[idx, "txn_date"] - pd.Timedelta(days=60)
txns["txn_date"] = txns["txn_date"].dt.strftime("%Y-%m-%d")

# transactions: amounts as text, commas, blanks, negatives, typing errors
txns["amount"] = txns["amount"].astype(str)
idx = rng.choice(m, 900, replace=False)
txns.loc[idx[:500], "amount"] = txns.loc[idx[:500], "amount"].astype(int).map("{:,}".format)
txns.loc[idx[500:700], "amount"] = ""
txns.loc[idx[700:760], "amount"] = "N/A"
txns.loc[idx[760:800], "amount"] = "-" + txns.loc[idx[760:800], "amount"]
txns.loc[idx[800:812], "amount"] = "9999999"
idx = rng.choice(m, 700, replace=False)
txns.loc[idx[:350], "product"] = txns.loc[idx[:350], "product"].str.lower()
txns.loc[idx[350:], "product"] = txns.loc[idx[350:], "product"].str.upper() + " "
idx = rng.choice(m, 600, replace=False)
txns.loc[idx, "txn_date"] = txns.loc[idx, "txn_date"].str.replace("-", "/")
idx = rng.choice(m, 150, replace=False)
txns.loc[idx, "phone"] = ["07" + str(p) for p in rng.integers(10000000, 99999999, 150)]
txns = pd.concat([txns, txns.sample(700, random_state=2)], ignore_index=True)
txns = txns.sample(frac=1, random_state=3).reset_index(drop=True)

users.to_csv(os.path.join(folder, "users.csv"), index=False)
txns.to_csv(os.path.join(folder, "transactions.csv"), index=False)
print(f"Saved {len(users):,} users and {len(txns):,} transactions to {folder}")
