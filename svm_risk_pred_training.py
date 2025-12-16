import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import StratifiedKFold
from sklearn.svm import SVC
from sklearn.metrics import confusion_matrix, accuracy_score, precision_score, recall_score, f1_score

# Step 1: Load data from SQLite
conn = sqlite3.connect("fleet-data.db")
query = """
SELECT total_ha, total_hb, total_hc, monthly_safety_score
FROM vehicles
WHERE monthly_safety_score IS NOT NULL
"""
df = pd.read_sql_query(query, conn)
conn.close()

# Step 2: Features and labels
X = df[['total_ha', 'total_hb', 'total_hc']]
y = df['monthly_safety_score'].apply(lambda score: 1 if score < 60 else 0)  # 1 = risky, 0 = safe

# Step 3: Initialize model and cross-validation
model = SVC(kernel='rbf', gamma='scale')
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

cumulative_cm = None
y_true_total = []
y_pred_total = []

# Step 4: Cross-validation loop
for train_index, test_index in skf.split(X, y):
    X_train, X_test = X.iloc[train_index], X.iloc[test_index]
    y_train, y_test = y.iloc[train_index], y.iloc[test_index]

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    y_true_total.extend(y_test)
    y_pred_total.extend(y_pred)

    cm = confusion_matrix(y_test, y_pred)
    cumulative_cm = cm if cumulative_cm is None else cumulative_cm + cm

# Step 5: Confusion Matrix Plot
plt.figure(figsize=(6, 5))
sns.heatmap(cumulative_cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['Safe', 'Risky'], yticklabels=['Safe', 'Risky'])
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.title('Cumulative Confusion Matrix (5-Fold Cross-Validation)')
plt.tight_layout()
plt.show()

# Step 6: Evaluation Metrics
accuracy = accuracy_score(y_true_total, y_pred_total)
precision = precision_score(y_true_total, y_pred_total)
recall = recall_score(y_true_total, y_pred_total)
f1 = f1_score(y_true_total, y_pred_total)

print("\n--- Cross-Validation Evaluation Metrics ---")
print(f"✅ Accuracy:  {accuracy * 100:.2f}%")
print(f"✅ Precision: {precision * 100:.2f}%")
print(f"✅ Recall:    {recall * 100:.2f}%")
print(f"✅ F1 Score:  {f1 * 100:.2f}%")
