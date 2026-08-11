# Mobile Payments Fraud Analytics

Analysis of 6.3M simulated mobile-money transactions from the PaySim dataset to identify fraud patterns, build a fraud-detection model, and translate model results into an operational review strategy.

## Objective

Payment platforms process millions of transactions, while fraudulent activity represents a small but costly fraction of overall volume.

This project investigates:

- Which transaction types have the highest fraud risk
- What transaction and balance patterns distinguish fraudulent activity
- How machine-learning models can identify suspicious transactions
- How classification thresholds affect fraud detection and investigation workload

## Dataset

[PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1) is a synthetic mobile-money transaction dataset generated using a simulator based on real mobile-money transaction patterns.

The dataset contains **6,362,620 transactions** across five transaction types:

- CASH_IN
- CASH_OUT
- DEBIT
- PAYMENT
- TRANSFER

The supervised fraud model focuses on **TRANSFER and CASH_OUT transactions**, resulting in approximately **2.77M transactions** used for modeling.

## Approach

### 1. SQL Exploration

Performed analytical queries using SQLite to investigate:

- Fraud rates by transaction type
- Transaction volume and fraud distribution
- Balance-consistency patterns
- Destination-account behavior
- High-value fraudulent transactions
- Account-level patterns using window functions

SQL queries are available in:

`sql/exploration_queries.sql`

### 2. Feature Engineering & Modeling

Engineered transaction-level features based on patterns identified during SQL analysis, including:

- Transaction amount
- Origin and destination balances
- Balance mismatch indicators
- Destination balance anomalies
- Transaction type encoding

A class-balanced Logistic Regression model was trained on a **70/30 stratified train-test split**.

Model code:

`notebooks/model.py`

### 3. Threshold Analysis

Instead of relying only on the default classification threshold, multiple thresholds were evaluated to understand the trade-off between:

- Fraud recall
- Precision
- Number of transactions flagged for investigation

### 4. Excel Dashboard

Created an Excel-based analytical dashboard containing transaction and fraud KPIs, pivot-based analysis, and threshold comparison.

### 5. Insight Summary

Created a one-page business-oriented summary translating the analytical findings and model results into actionable recommendations.

## Key Findings

| # | Finding |
|---|---|
| 1 | Fraud in the PaySim dataset occurs in **TRANSFER and CASH_OUT** transactions. TRANSFER has a substantially higher fraud rate despite having lower overall transaction volume. |
| 2 | Fraudulent transactions exhibit substantially different balance-consistency patterns from genuine transactions. This counterintuitive behavior reflects the transaction-generation characteristics of the PaySim simulation. |
| 3 | A large proportion of fraudulent transactions involve destination accounts with zero balance before and after the transaction, compared with a very small proportion of genuine transactions. |
| 4 | Within the PaySim dataset, the identified high-value fraudulent accounts exhibit one-time fraudulent activity, with each account appearing only once in the analyzed fraudulent transactions. |

## Model Results

The class-balanced Logistic Regression model was evaluated on a **30% held-out test set**.

- **ROC-AUC:** 0.995
- **Fraud Recall at threshold 0.5:** 99.4%
- **Fraud Precision at threshold 0.5:** 5.3%

### Threshold Analysis

| Threshold | Precision | Recall | Transactions Flagged |
|---:|---:|---:|---:|
| 0.3 | 4.9% | 99.4% | 50,054 |
| 0.5 | 5.3% | 99.4% | 46,086 |
| 0.7 | 8.7% | 98.4% | 27,816 |
| **0.9** | **47.9%** | **82.8%** | **4,257** |

Increasing the threshold from **0.5 to 0.9** reduces the number of flagged transactions by approximately **90.8%**, while fraud recall decreases from **99.4% to 82.8%**.

This demonstrates the operational trade-off between maximizing fraud coverage and limiting the number of transactions requiring manual investigation.

## Business Recommendation

For the simulated PaySim setting, a **0.9 classification threshold** provides a substantially lower investigation workload while maintaining **82.8% fraud recall** and increasing precision to **47.9%**.

At this threshold, approximately **4,257 transactions** are flagged compared with **46,086 transactions** at the default 0.5 threshold.

In a real payment environment, the final threshold should be determined using investigation capacity, fraud-loss costs, customer impact, and the relative cost of false positives and false negatives.

## Repository Structure

```text
mobile-payments-fraud-analytics/
│
├── README.md
│
├── sql/
│   └── exploration_queries.sql
│
├── notebooks/
│   └── model.py
│
├── report/
│   └── insights_summary.pdf
│
└── data/
    └── sample.csv
        # Small sample only — full dataset is not included
