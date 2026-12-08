# PesaPap: Who Is Worth Acquiring and Keeping?

PLP Data Analytics Capstone, Track B (Fintech and Mobile Money)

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
