# Data: PesaPap Users and Transactions

## Source

| Item | Detail |
|---|---|
| Source | Synthetic data created with `data/generate_data.py` (included in this folder). It extends the PesaPap generator from PLP Data Analytics Week 5 with personal fields, user behaviour and deliberate data-quality problems. |
| Licence | Creative Commons Attribution 4.0 (CC BY 4.0). The data is fictional and free to reuse with credit. |
| Date accessed | Generated on 8 December 2026. The generator uses a fixed random seed (2026), so it creates identical data on every run. |
| Period covered | Signups from 1 January to 31 October 2026. Transactions up to 15 November 2026 (November is an incomplete month). |

## How to get the data

The raw files are not stored in this repository because they contain personal data (see the Ethics and Privacy Statement). Re-create them by running this from the repository root:

    python data/generate_data.py

This saves `users.csv` and `transactions.csv` in `data/raw/`. Notebook `01_cleaning.ipynb` also runs the generator automatically if the files are missing.

## Tables, grain and fields

### Raw tables (data/raw/, not published)

| Table | Rows | Grain (one row is) | Key |
|---|---|---|---|
| users.csv | 4,030 | one registered user (some rows are duplicates) | phone |
| transactions.csv | 60,968 | one transaction (some rows are duplicates) | txn_id; phone links to users |

| Table | Field | Description |
|---|---|---|
| users | phone | Mobile number, also the PesaPap account number (personal data) |
| users | full_name | User's full name (personal data) |
| users | national_id | National ID number (personal data) |
| users | age | Age in years (personal data) |
| users | county | County of registration |
| users | acquisition_channel | How the user joined: Referral, Agent, Social or Search |
| users | signup_date | Date the user registered |
| transactions | txn_id | Transaction ID |
| transactions | phone | Sender's phone number (personal data) |
| transactions | txn_date | Transaction date |
| transactions | product | Send Money, Airtime, Bill Pay or Merchant Pay |
| transactions | amount | Amount in KES (stored as text in the raw file) |
| transactions | status | Completed or Failed |

### Clean tables (data/pesapap_clean.db, created by notebook 01)

| Table | Grain (one row is) | Primary key | Foreign key | Fields used |
|---|---|---|---|---|
| users | one unique user | customer_key | none | customer_key, signup_date, county, acquisition_channel, age_band |
| transactions | one unique transaction | txn_id | customer_key → users.customer_key | txn_id, customer_key, txn_date, product, amount, status, amount_imputed, is_outlier |

## Ethics and Privacy Statement

This project follows the Kenya Data Protection Act 2019 and Section 3.23 of the course. The data is synthetic, but it is handled as if it were real customer data.

**Personal or sensitive fields in the raw data**

- Direct identifiers: `full_name`, `phone` (also the account number) and `national_id`.
- Personal data: exact `age`.
- Indirect identifiers: `county` and `signup_date`, which could identify a person if combined in a very small group.
- No sensitive personal data (health, ethnicity, religion, biometrics or data about children) is collected. Ages under 18 in the raw data are data-entry errors and are treated as invalid.

**What was removed or pseudonymised**

- **Removed (data minimisation):** `full_name` and `national_id` are dropped during cleaning because the analysis does not need them.
- **Pseudonymised:** `phone` is replaced by `customer_key`, a salted SHA-256 hash (first 10 characters), using the method in Section 3.23. The same phone number always gets the same key, so users and transactions can still be joined, but the key cannot be turned back into a phone number.
- **Secret salt:** the salt is created randomly each time notebook 01 runs. It is never printed, saved or uploaded, so nobody can re-create the keys from a list of phone numbers.
- **Generalised:** exact age is replaced by an age band (18-24, 25-34, 35-44, 45+).
- **Not published:** the raw files are excluded from GitHub with `.gitignore` (`data/raw/`).

**Why published outputs cannot identify individuals**
- Every chart, dashboard, report and Excel summary shows only totals, averages or rates for groups of users. The only row-level output is five example rows in notebook 01, which show the cleaning result and contain no name, phone number, ID number, exact age or customer key.

- Any group with fewer than 5 users is suppressed, so small groups cannot point to one person.
- No published file contains names, phone numbers, ID numbers, exact ages or customer keys.
