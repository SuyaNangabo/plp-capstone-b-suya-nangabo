# Executive Summary: PesaPap User Value and Churn

**Prepared for:** Head of Growth, PesaPap
**Prepared by:** Suya Nangabo, Data Analyst
**Data:** 4,000 users and 60,005 cleaned transactions, 1 January to 15 November 2026

## The Big Idea

PesaPap should **move its Q1 2027 acquisition budget from Social towards Referral and fix early churn**, because Referral users bring three times more value and churn 25 points less than Social users, while overall growth has stalled since August.

## Key Findings

1. **Growth has stalled.** Monthly transaction value grew every month to KES 10.2M in August, then fell 4.2% in September and stayed flat in October (KES 9.9M). Monthly active users fell from 2,128 to 2,005. After the September marketing cut, the new cohorts were about half the usual size (230 and 182 users against about 400).
2. **Referral users are the most valuable.** Each Referral user brought KES 30,701 in transaction value, against KES 20,886 for Agent, KES 15,161 for Search and KES 9,875 for Social. 95% of Referral users made a first transaction, against 84% of Social users.
3. **Churn depends on the acquisition channel.** Overall, 43.6% of eligible users churned. Social churn is 56.8% and Referral churn is 31.6%. A chi-square test confirms the channels differ (χ² = 113.9, p < 0.001). The Social-Referral gap is 25.2 percentage points (95% CI 20.5 to 29.8).
4. **Churn is not about location.** Churn is similar in every county (41.8% to 46.2%). It is higher among users aged 18-24 (50.7%) than in other age groups (41% to 44%).
5. **Users of more products stay longer.** Churn falls from 52.1% for one-product users to 28.7% for users of four products. This is an association, not a proven cause.
6. **Every cohort loses users at the same pace.** About 89% of a cohort is still active one month after starting, about 68% after three months and about 47% after six months.

## Recommendations

1. **Shift Q1 2027 acquisition spend from Social to Referral**, for example with a referral bonus for existing users.
2. **Launch an early-life retention programme** (onboarding messages and a win-back offer in the first two months) for Social users and users aged 18-24.
3. **Encourage a second product**, such as Bill Pay for Send Money users, and test it with an A/B test before a full rollout.
4. **Track churn by acquisition channel every month** on the dashboard, and fix data-entry problems at source (invalid amounts and transactions from phone numbers not in the user register).

## Business Impact

- **Acquisition:** every 100 users won through Referral instead of Social adds about **KES 2.1M** in transaction value (based on value per user so far in 2026).
- **Retention:** bringing Social churn down to the Agent level (39.8%) would keep about **157 more users**, worth about **KES 0.78M in transaction value per month** (October 2026 value per active user, KES 4,932).
- **Monitoring:** a monthly churn-by-channel view shows quickly whether these changes are working.

## Limitations

- The data is **synthetic** (created with `data/generate_data.py`), so the patterns illustrate the method rather than real PesaPap customers.
- **Marketing cost per channel is not available**, so customer acquisition cost (CAC) and return on spend cannot be calculated. The budget shift should be checked against channel costs.
- Value is **money moved through PesaPap, not fee revenue**.
- Churn uses a **60-day rule** and includes only users who joined by 31 August 2026. November 2026 is an incomplete month.
- The product-churn link is **correlation, not causation**, so recommendation 3 must be tested first.
- During cleaning, 312 amounts (0.5%) were imputed and 263 transactions (0.4%) were removed. Groups with fewer than 5 users are suppressed in published outputs.
