-- =========================================================
-- Mobile Payments Fraud Analytics — SQL Exploration
-- Dataset: PaySim (6,362,620 simulated transactions)
-- =========================================================

-- 1. Fraud rate by transaction type
-- Finding: fraud occurs only in TRANSFER and CASH_OUT
SELECT
    type,
    COUNT(*) AS total_transactions,
    SUM(isFraud) AS fraud_count,
    ROUND(100.0 * SUM(isFraud) / COUNT(*), 4) AS fraud_rate_pct
FROM transactions
GROUP BY type
ORDER BY fraud_count DESC;


-- 2. Working subset size (TRANSFER + CASH_OUT only)
SELECT COUNT(*)
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT');


-- 3. Balance-consistency check: does oldbalanceOrg - amount = newbalanceOrig?
-- Finding: fraud transactions are far MORE consistent than genuine ones —
-- genuine transactions reflect concurrent account activity that breaks simple subtraction
SELECT
    isFraud,
    COUNT(*) AS txn_count,
    SUM(CASE WHEN oldbalanceOrg - amount != newbalanceOrig THEN 1 ELSE 0 END) AS balance_mismatch_count,
    ROUND(100.0 * SUM(CASE WHEN oldbalanceOrg - amount != newbalanceOrig THEN 1 ELSE 0 END) / COUNT(*), 2) AS mismatch_pct
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT')
GROUP BY isFraud;


-- 4. Zero-balance destination accounts ("mule account" signal)
-- Finding: ~50% of fraud routes to a destination account with zero balance
-- before and after, vs. 0.06% for genuine transactions
SELECT
    isFraud,
    COUNT(*) AS txn_count,
    SUM(CASE WHEN oldbalanceDest = 0 AND newbalanceDest = 0 AND amount > 0 THEN 1 ELSE 0 END) AS zero_balance_dest_count,
    ROUND(100.0 * SUM(CASE WHEN oldbalanceDest = 0 AND newbalanceDest = 0 AND amount > 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS zero_balance_pct
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT')
GROUP BY isFraud;


-- 5. Top fraud accounts by transaction volume (window function)
-- Finding: every top account transacted exactly once, at the max simulated amount —
-- fraud here is single-shot account drain, not repeated abuse
SELECT
    nameOrig,
    COUNT(*) AS txn_count,
    SUM(amount) AS total_amount,
    RANK() OVER (ORDER BY SUM(amount) DESC) AS amount_rank
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT') AND isFraud = 1
GROUP BY nameOrig
ORDER BY amount_rank
LIMIT 10;
