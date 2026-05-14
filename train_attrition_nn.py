import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score, f1_score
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

# 5. Train with RandomizedSearchCV
param_grid = {
    "hidden_layer_sizes": [(32, 16), (64, 32), (32, 32, 16)],
    "activation": ["relu", "tanh"],
    "alpha": [0.001, 0.01],
    "learning_rate": ["constant", "adaptive"]
}

mlp = MLPClassifier(max_iter=500, random_state=42)

grid_search = RandomizedSearchCV(
    mlp, param_grid, cv=3, n_jobs=-1, scoring="accuracy", n_iter=4, random_state=42, verbose=1
)

print("Buscando hiperparámetros de Red Neuronal...")
grid_search.fit(X_train_scaled, y_train)

# Entrenar en todo el dataset de train
print("Entrenando Red Neuronal en dataset completo...")
best_model = grid_search.best_estimator_
best_model.fit(X_train_scaled, y_train)

# 6. Evaluación
y_pred = best_model.predict(X_test_scaled)

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='binary')
recall = recall_score(y_test, y_pred, average='binary')
f1 = f1_score(y_test, y_pred, average='binary')

cm = confusion_matrix(y_test, y_pred)

# 7. Guardar
joblib.dump(best_model, 'attrition_nn_model.pkl')
joblib.dump(scaler, 'attrition_scaler.pkl')

metrics = {
    "accuracy": float(accuracy),
    "precision": float(precision),
    "recall": float(recall),
    "f1_score": float(f1),
    "confusion_matrix": cm.tolist(),
    "labels": ["Se Queda", "Se Va"],
    "best_params": {k: str(v) for k, v in grid_search.best_params_.items()}
}

with open('attrition_nn_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)

print(f"\nRed Neuronal entrenada. Accuracy: {accuracy*100:.2f}%")
