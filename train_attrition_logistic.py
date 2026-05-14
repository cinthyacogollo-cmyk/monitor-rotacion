import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
import joblib
import json

# 1. Cargar Datos
df = pd.read_csv('employee_attrition_dataset.csv')

# 2. Features
feature_cols = [
    'age', 'monthly_income', 'years_at_company', 'distance_from_home',
    'job_satisfaction', 'environment_satisfaction', 'work_life_balance',
    'overtime_hours', 'num_companies_worked', 'years_since_last_promotion'
]
X = df[feature_cols].copy()
y = df['attrition'].copy()

X.fillna(X.mean(), inplace=True)
y.fillna(0, inplace=True)

# 3. Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# 4. Escalado
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 5. Modelo
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train_scaled, y_train)

# 6. Evaluación
y_pred = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='binary')
recall = recall_score(y_test, y_pred, average='binary')
f1 = f1_score(y_test, y_pred, average='binary')
cm = confusion_matrix(y_test, y_pred)

# 7. Guardar
joblib.dump(model, 'attrition_logistic_model.pkl')
joblib.dump(scaler, 'attrition_scaler.pkl')

metrics = {
    "accuracy": float(accuracy),
    "precision": float(precision),
    "recall": float(recall),
    "f1_score": float(f1),
    "confusion_matrix": cm.tolist()
}
with open('attrition_logistic_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)

print(f"Logística Binaria entrenada. Accuracy: {accuracy*100:.2f}%")
