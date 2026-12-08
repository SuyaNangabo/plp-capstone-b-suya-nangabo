-- PesaPap Capstone: SQL queries (SQLite)
-- Database: data/pesapap_clean.db, created by notebooks/01_cleaning.ipynb
-- Tables:
--   users        (PK customer_key) customer_key, signup_date, county, acquisition_channel, age_band
--   transactions (PK txn_id, FK customer_key -> users.customer_key)
--                txn_id, customer_key, txn_date, product, amount, status, amount_imputed, is_outlier
-- Definitions:
--   valid transaction = status 'Completed'
--   churned user      = joined by 2026-08-31, made at least one valid transaction, and
--                       made none in the last 60 days of the data (data ends 2026-11-15)
-- November 2026 is an incomplete month (data ends on the 15th).


-- Q1. How did monthly active users and transaction value change from month to month?
-- (CTE + LAG window function)
WITH monthly AS (
    SELECT strftime('%Y-%m', txn_date) AS month,
           COUNT(DISTINCT customer_key) AS active_users,
           COUNT(*) AS transactions,
           ROUND(SUM(amount), 0) AS total_value
    FROM transactions
    WHERE status = 'Completed'
    GROUP BY month
)
SELECT month,
       active_users,
       transactions,
       total_value,
       LAG(total_value) OVER (ORDER BY month) AS prev_month_value,
       ROUND(100.0 * (total_value - LAG(total_value) OVER (ORDER BY month))
             / LAG(total_value) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM monthly
ORDER BY month;


-- Q2. Which acquisition channel brings the most valuable users?
-- (LEFT JOIN so users with no transactions count as zero, CASE WHEN, COALESCE, GROUP BY)
WITH user_value AS (
    SELECT u.customer_key,
           u.acquisition_channel,
           COUNT(t.txn_id) AS txns,
           COALESCE(SUM(t.amount), 0) AS value
    FROM users u
    LEFT JOIN transactions t
           ON t.customer_key = u.customer_key AND t.status = 'Completed'
    GROUP BY u.customer_key, u.acquisition_channel
)
SELECT acquisition_channel,
       COUNT(*) AS users,
       ROUND(100.0 * SUM(CASE WHEN txns > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS activation_pct,
       ROUND(AVG(txns), 1) AS txns_per_user,
       ROUND(AVG(value), 0) AS value_per_user
FROM user_value
GROUP BY acquisition_channel
ORDER BY value_per_user DESC;


-- Q3. Which acquisition channel loses the most users? Churn rate by channel, ranked
-- (JOIN, julianday, RANK window function)
WITH last_txn AS (
    SELECT u.customer_key,
           u.acquisition_channel,
           MAX(t.txn_date) AS last_date
    FROM users u
    JOIN transactions t ON t.customer_key = u.customer_key
    WHERE t.status = 'Completed' AND u.signup_date <= '2026-08-31'
    GROUP BY u.customer_key, u.acquisition_channel
),
channel_churn AS (
    SELECT acquisition_channel,
           COUNT(*) AS users,
           SUM(CASE WHEN julianday('2026-11-15') - julianday(last_date) > 60
                    THEN 1 ELSE 0 END) AS churned
    FROM last_txn
    GROUP BY acquisition_channel
)
SELECT acquisition_channel,
       users,
       churned,
       ROUND(100.0 * churned / users, 1) AS churn_pct,
       RANK() OVER (ORDER BY 1.0 * churned / users DESC) AS churn_rank
FROM channel_churn
ORDER BY churn_rank;


-- Q4. Is churn concentrated in particular counties?
-- Only counties with at least 100 eligible users are shown (GROUP BY with HAVING)
WITH last_txn AS (
    SELECT u.customer_key,
           u.county,
           MAX(t.txn_date) AS last_date
    FROM users u
    JOIN transactions t ON t.customer_key = u.customer_key
    WHERE t.status = 'Completed' AND u.signup_date <= '2026-08-31'
    GROUP BY u.customer_key, u.county
)
SELECT county,
       COUNT(*) AS users,
       SUM(CASE WHEN julianday('2026-11-15') - julianday(last_date) > 60
                THEN 1 ELSE 0 END) AS churned,
       ROUND(100.0 * SUM(CASE WHEN julianday('2026-11-15') - julianday(last_date) > 60
                              THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_pct
FROM last_txn
GROUP BY county
HAVING COUNT(*) >= 100
ORDER BY churn_pct DESC;


-- Q5. Is churn higher in some age bands?
WITH last_txn AS (
    SELECT u.customer_key,
           u.age_band,
           MAX(t.txn_date) AS last_date
    FROM users u
    JOIN transactions t ON t.customer_key = u.customer_key
    WHERE t.status = 'Completed' AND u.signup_date <= '2026-08-31'
    GROUP BY u.customer_key, u.age_band
)
SELECT age_band,
       COUNT(*) AS users,
       ROUND(100.0 * SUM(CASE WHEN julianday('2026-11-15') - julianday(last_date) > 60
                              THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_pct
FROM last_txn
GROUP BY age_band
HAVING COUNT(*) >= 5
ORDER BY age_band;


-- Q6. Do users who use more PesaPap products stay active longer?
-- Churn rate and transactions per user by number of different products used
WITH per_user AS (
    SELECT t.customer_key,
           COUNT(DISTINCT t.product) AS products_used,
           COUNT(*) AS txns,
           MAX(t.txn_date) AS last_date
    FROM transactions t
    JOIN users u ON u.customer_key = t.customer_key
    WHERE t.status = 'Completed' AND u.signup_date <= '2026-08-31'
    GROUP BY t.customer_key
)
SELECT products_used,
       COUNT(*) AS users,
       ROUND(AVG(txns), 1) AS txns_per_user,
       ROUND(100.0 * SUM(CASE WHEN julianday('2026-11-15') - julianday(last_date) > 60
                              THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_pct
FROM per_user
GROUP BY products_used
ORDER BY products_used;


-- Q7. What share of transaction value does each product bring?
-- (CTE + subquery for the share of total)
WITH product_value AS (
    SELECT product,
           COUNT(*) AS transactions,
           SUM(amount) AS total_value
    FROM transactions
    WHERE status = 'Completed'
    GROUP BY product
)
SELECT product,
       transactions,
       ROUND(total_value, 0) AS total_value,
       ROUND(total_value / transactions, 0) AS avg_value,
       ROUND(100.0 * total_value / (SELECT SUM(total_value) FROM product_value), 1) AS pct_of_value
FROM product_value
ORDER BY total_value DESC;
