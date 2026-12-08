"""Cleaning functions for the PesaPap capstone project."""
import hashlib
import numpy as np
import pandas as pd


def pseudonymise(value, salt):
    """Return a short, irreversible key for an identifier (Section 3.23)."""
    return hashlib.sha256((salt + value).encode()).hexdigest()[:10]


def clean_pesapap(users, txns, salt, max_amount=500000):
    """Clean the raw PesaPap users and transactions tables.

    Applies one rule for each data-quality problem, pseudonymises phone
    numbers and removes personal fields the analysis does not need.
    The raw tables are not changed.

    Returns (clean_users, clean_txns, log).
    """
    log = []

    # ---------------- users ----------------
    # Uniqueness: remove repeated user rows
    u = users.drop_duplicates().copy()
    log.append(f"Uniqueness: removed {len(users) - len(u)} duplicate user rows")

    # Consistency: one spelling for each county
    tidy = u["county"].str.strip().str.title()
    changed = (u["county"].notna() & (u["county"] != tidy)).sum()
    u["county"] = tidy
    log.append(f"Consistency: fixed spaces or capital letters in {changed} county values")

    # Completeness: keep users with no county, labelled Unknown
    missing = u["county"].isna().sum()
    u["county"] = u["county"].fillna("Unknown")
    log.append(f"Completeness: labelled {missing} missing counties as 'Unknown'")

    # Validity: ages must be between 18 and 100
    bad_age = ~u["age"].between(18, 100)
    u.loc[bad_age, "age"] = np.nan
    u["age_band"] = pd.cut(u["age"], bins=[17, 24, 34, 44, 100],
                           labels=["18-24", "25-34", "35-44", "45+"])
    u["age_band"] = u["age_band"].astype(object).fillna("Unknown")
    log.append(f"Validity: {bad_age.sum()} impossible ages set to missing (age band 'Unknown')")

    # Validity: one date format
    slash = u["signup_date"].str.contains("/").sum()
    u["signup_date"] = pd.to_datetime(u["signup_date"].str.replace("/", "-"))
    log.append(f"Validity: fixed {slash} signup dates written with '/'")

    # ---------------- transactions ----------------
    # Uniqueness: one row per transaction ID
    t = txns.drop_duplicates(subset="txn_id").copy()
    log.append(f"Uniqueness: removed {len(txns) - len(t)} duplicate transactions")

    # Consistency: one spelling for each product
    tidy = t["product"].str.strip().str.title()
    log.append(f"Consistency: fixed spaces or capital letters in {(t['product'] != tidy).sum()} product values")
    t["product"] = tidy

    # Validity: one date format
    slash = t["txn_date"].str.contains("/").sum()
    t["txn_date"] = pd.to_datetime(t["txn_date"].str.replace("/", "-"))
    log.append(f"Validity: fixed {slash} transaction dates written with '/'")

    # Validity: every transaction must belong to a registered user
    known = t["phone"].isin(u["phone"])
    t = t[known].copy()
    log.append(f"Validity: removed {(~known).sum()} transactions from phone numbers "
               "not in the user register")

    # Accuracy: a transaction cannot happen before the user signed up
    t = t.merge(u[["phone", "signup_date"]], on="phone", how="left")
    early = t["txn_date"] < t["signup_date"]
    t = t[~early].copy()
    log.append(f"Accuracy: removed {early.sum()} transactions dated before the user's signup date")

    # Validity: amounts to numbers (remove thousands commas first)
    commas = t["amount"].str.contains(",", na=False).sum()
    t["amount"] = pd.to_numeric(t["amount"].str.replace(",", ""), errors="coerce")
    log.append(f"Validity: removed thousands commas from {commas} amounts")

    # Completeness and validity: flag missing, negative or too-large amounts,
    # then fill them with the median amount for the same product
    missing = t["amount"].isna()
    invalid = (t["amount"] <= 0) | (t["amount"] > max_amount)
    t["amount_imputed"] = missing | invalid
    t.loc[t["amount_imputed"], "amount"] = np.nan
    t["amount"] = t["amount"].fillna(t.groupby("product")["amount"].transform("median"))
    log.append(f"Completeness: filled {missing.sum()} blank or text amounts with the product median")
    log.append(f"Validity: filled {invalid.sum()} negative or above KES {max_amount:,} amounts "
               "with the product median")

    # Accuracy: flag (not remove) very large amounts with the IQR method
    q1, q3 = t["amount"].quantile([0.25, 0.75])
    upper = q3 + 1.5 * (q3 - q1)
    t["is_outlier"] = t["amount"] > upper
    log.append(f"Accuracy: flagged {t['is_outlier'].sum()} IQR outliers above KES {upper:,.0f} "
               "(kept, they are possible real payments)")

    # Timeliness: the extract ends part-way through a month
    last = t["txn_date"].max()
    log.append(f"Timeliness: data ends on {last:%d %B %Y}, so {last:%B %Y} is an incomplete "
               "month and is labelled in the analysis")

    # ---------------- privacy (Section 3.23) ----------------
    u["customer_key"] = u["phone"].apply(lambda p: pseudonymise(p, salt))
    t["customer_key"] = t["phone"].apply(lambda p: pseudonymise(p, salt))
    clean_users = u[["customer_key", "signup_date", "county",
                     "acquisition_channel", "age_band"]].reset_index(drop=True)
    clean_txns = t[["txn_id", "customer_key", "txn_date", "product", "amount",
                    "status", "amount_imputed", "is_outlier"]].reset_index(drop=True)
    log.append("Privacy: phone replaced by customer_key; full_name, national_id "
               "and exact age removed")

    return clean_users, clean_txns, log
