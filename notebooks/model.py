import sqlite3
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

conn = sqlite3.connect("paysim.db")

# Pull only TRANSFER/CASH_OUT rows (where fraud actually occurs) 
query = """
SELECT type, amount, oldbalanceOrg, newbalanceOrig, 
       oldbalanceDest, newbalanceDest, isFraud
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT');
"""
df = pd.read_sql_query(query, conn)
conn.close()

print(df.shape)
print(df['isFraud'].value_counts())

# Feature engineering based on what we found in SQL
df['balance_mismatch_orig'] = (df['oldbalanceOrg'] - df['amount'] != df['newbalanceOrig']).astype(int)
df['zero_balance_dest'] = ((df['oldbalanceDest'] == 0) & (df['newbalanceDest'] == 0) & (df['amount'] > 0)).astype(int)
df['type_encoded'] = (df['type'] == 'TRANSFER').astype(int)  # 1 = TRANSFER, 0 = CASH_OUT

features = ['amount', 'oldbalanceOrg', 'newbalanceOrig', 'oldbalanceDest', 
            'newbalanceDest', 'balance_mismatch_orig', 'zero_balance_dest', 'type_encoded']

X = df[features]
y = df['isFraud']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

model = LogisticRegression(class_weight='balanced', max_iter=1000)
model.fit(X_train_scaled, y_train)

y_pred = model.predict(X_test_scaled)
y_prob = model.predict_proba(X_test_scaled)[:, 1]

print(classification_report(y_test, y_pred))
print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))
print("ROC-AUC:", roc_auc_score(y_test, y_prob))



thresholds = [0.3, 0.5, 0.7, 0.9]
for t in thresholds:
    y_pred_t = (y_prob >= t).astype(int)
    tp = ((y_pred_t == 1) & (y_test == 1)).sum()
    fp = ((y_pred_t == 1) & (y_test == 0)).sum()
    fn = ((y_pred_t == 0) & (y_test == 1)).sum()
    precision = tp / (tp + fp) if (tp+fp) > 0 else 0
    recall = tp / (tp + fn) if (tp+fn) > 0 else 0
    print(f"Threshold {t}: Precision={precision:.3f}, Recall={recall:.3f}, Flagged={tp+fp}")

sample = df.sample(5000, random_state=1)
sample.to_csv("fraud_sample_for_excel.csv", index=False)
