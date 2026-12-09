# PesaPap: Who Is Worth Acquiring and Keeping?

PLP Data Analytics Capstone, Track B (Fintech and Mobile Money)

**Dashboard:** [PesaPap Growth Dashboard (Looker Studio)](https://datastudio.google.com/reporting/7a767002-1b56-4499-ad9f-5ba7f6b12b06)

## Business Problem (Project Brief)

**Organisation:** PesaPap, a Kenyan mobile-money app (fictional) offering Send Money, Airtime, Bill Pay and Merchant Pay.

**Stakeholder:** Head of Growth, PesaPap.

**Situation:** PesaPap grew quickly in 2026, with new users joining every month from January to October. In September the marketing budget was cut and fewer users joined. The growth team now has to plan the Q1 2027 budget and does not know which users are worth paying to acquire or where existing users are being lost.

**Business question:** Which users bring the most value, and where is PesaPap losing them?

**Decision this analysis informs:** How to split the Q1 2027 acquisition budget across the four channels (Referral, Agent, Social, Search), and which user groups to target with a retention campaign.

**Analytical questions**

1. How did monthly active users and transaction value change from January to October 2026, and is growth slowing?
2. Which acquisition channel brings the most valuable users (value per user, transactions per user and activation rate)?
3. Where is churn concentrated: by acquisition channel, county or age band?
4. What is linked to active usage: do users who use more PesaPap products stay active longer?
5. How well does each monthly sign-up cohort keep transacting in the months after joining?

**Key definitions**

- **Valid transaction:** a completed transaction with a valid amount, dated on or after the user's signup date.
- **Active user:** a user with at least one valid transaction in the period.
- **Churned user:** a user whose last valid transaction was more than 60 days before the end of the data (15 November 2026). Only users who joined by 31 August 2026 are included, so every user had time to become active.
- **Value per user:** the total amount of a user's valid transactions in KES (money moved through PesaPap, not PesaPap's fee revenue).

**Success criteria**

- Every analytical question is answered with a number that is re-created by the code when the repository is cloned and the notebooks are run in order.
- The difference in churn between acquisition channels is tested with a chi-square test at α = 0.05.
- The recommendations are specific, quantified in KES and state their limitations.
- The dashboard lets the growth team filter results by month, county and acquisition channel.
- No published output can identify an individual user (Kenya Data Protection Act 2019).

**Scope:** transactions from 1 January to 15 November 2026 (November is incomplete). Marketing spend per channel is not in the data, so customer acquisition cost (CAC) cannot be calculated. This is a limitation.

## Key Findings

1. **Growth has stalled.** Monthly transaction value grew to KES 10.2M in August, then fell 4.2% in September and stayed flat in October. Monthly active users fell from 2,128 to 2,005.
2. **Referral users are worth three times more than Social users:** KES 30,701 against KES 9,875 per user (Welch t-test p < 0.001).
3. **Churn depends on the acquisition channel** (chi-square = 113.9, p < 0.001): Social 56.8%, Referral 31.6%, a gap of 25.2 points (95% CI 20.5 to 29.8). Overall churn is 43.6%.
4. **Churn is not about location** (41.8% to 46.2% in every county), but users aged 18-24 churn more (50.7%).
5. **Users of more products stay longer:** churn is 52.1% for one-product users and 28.7% for four-product users (association, not proven cause).
6. **Every cohort keeps about 89% of users after one month but only about 47% after six months.** The September and October cohorts were half the usual size.

**Recommendation:** move Q1 2027 acquisition spend from Social to Referral (about **KES 2.1M** more transaction value per 100 users), and run an early-life retention programme for Social and 18-24 users (about **157 more users kept, worth KES 0.78M per month**). Full details are in [reports/executive_summary.md](reports/executive_summary.md).

## Tools

- **Python:** pandas, NumPy, SciPy (chi-square, Welch t-test, Mann-Whitney), matplotlib, seaborn, openpyxl
- **SQL:** SQLite (CTEs, JOINs, GROUP BY with HAVING, window functions LAG and RANK)
- **Looker Studio:** interactive dashboard
- **Google Colab and Jupyter:** notebooks
- **Excel:** filterable stakeholder summary
- **GitHub:** version control

## Repository Structure

| Path | Contents |
|---|---|
| `README.md` | This file: project brief, findings, how to run |
| `data/README.md` | Data source, licence, date accessed, table grain, fields, Ethics and Privacy Statement |
| `data/generate_data.py` | Synthetic data generator (fixed seed, creates `data/raw/`) |
| `src/cleaning.py` | Reusable cleaning function `clean_pesapap()` returning (clean users, clean transactions, cleaning log), and `pseudonymise()` |
| `notebooks/01_cleaning.ipynb` | Six-dimension data-quality audit, cleaning log, validation, loading into SQLite |
| `notebooks/02_eda.ipynb` | EDA: structure, univariate, bivariate, RFM segmentation, hypotheses |
| `notebooks/03_analysis.ipynb` | SQL results via `pd.read_sql`, KPI scorecard with definitions, statistical tests, cohort retention, impact, exports |
| `sql/queries.sql` | Seven commented SQL queries |
| `reports/executive_summary.md` | Big Idea, findings, recommendations, impact, limitations |
| `reports/dashboard.png` | Screenshot of the Looker Studio dashboard (live link above) |
| `reports/slides.pdf` | Presentation slides (10 slides maximum) |
| `reports/stakeholder_summary.xlsx` | Filterable summary by county, channel and age band, with a Definitions sheet |
| `requirements.txt` | Python libraries needed |
| `.gitignore` | Keeps raw personal data and the database out of GitHub (see below) |

## How to Run

1. Clone the repository and install the libraries:

        git clone https://github.com/SuyaNangabo/plp-capstone-b-suya-nangabo.git
        cd plp-capstone-b-suya-nangabo
        pip install -r requirements.txt

2. Open the notebooks folder and run the notebooks **in order**:

        cd notebooks
        jupyter notebook

   - `01_cleaning.ipynb` creates the raw data with `data/generate_data.py` (if it is missing), cleans it and builds `data/pesapap_clean.db`.
   - `02_eda.ipynb` and `03_analysis.ipynb` read the clean database. If it is missing, they run notebook 01 first automatically.

3. In Google Colab, each notebook clones this repository itself in its first cell, so it can be run with **Runtime → Run all**.

The generator uses a fixed seed, so every run re-creates the same numbers and charts. A new random salt is used for pseudonymisation on each run; this changes the customer keys but none of the results.

**.gitignore** (hidden files may not show in some file lists):

    # Raw generated data (recreate with: python data/generate_data.py)
    data/raw/

    # Clean SQLite database (recreated by notebooks/01_cleaning.ipynb)
    *.db

    # Python and Jupyter temporary files
    __pycache__/
    .ipynb_checkpoints/

## Dashboard

**Live dashboard:** [PesaPap Growth Dashboard (Looker Studio)](https://datastudio.google.com/reporting/7a767002-1b56-4499-ad9f-5ba7f6b12b06)

It has KPI scorecards (total value, transactions, average transaction), a monthly value trend, value by acquisition channel and by county, and filters for date range, acquisition channel and county. A screenshot is in `reports/dashboard.png`.

## Author

**Suya Nangabo**
PLP Data Analytics Programme, Capstone Project (Track B: Fintech and Mobile Money)
GitHub: [SuyaNangabo](https://github.com/SuyaNangabo)
LinkedIn: https://www.linkedin.com/in/brenda-suya-nangabo-8b804a377
