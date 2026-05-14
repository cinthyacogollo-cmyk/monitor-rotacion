"""
Genera un dataset sintético realista de rotación de empleados.
~5000 registros con correlaciones realistas entre features y attrition.
"""
import numpy as np
import pandas as pd

np.random.seed(42)
N = 5000

# ── Features base ──
age = np.random.normal(36, 9, N).clip(18, 65).astype(int)
monthly_income = (np.random.lognormal(8.5, 0.6, N)).clip(1500, 25000).astype(int)
years_at_company = np.random.exponential(5, N).clip(0, 35).round(1)
distance_from_home = np.random.exponential(9, N).clip(1, 60).round(1)
job_satisfaction = np.random.choice([1, 2, 3, 4], N, p=[0.15, 0.25, 0.35, 0.25])
environment_satisfaction = np.random.choice([1, 2, 3, 4], N, p=[0.12, 0.28, 0.35, 0.25])
work_life_balance = np.random.choice([1, 2, 3, 4], N, p=[0.08, 0.22, 0.42, 0.28])
overtime_hours = np.random.exponential(5, N).clip(0, 30).round(1)
num_companies_worked = np.random.poisson(2.5, N).clip(0, 9)
years_since_last_promotion = np.random.exponential(2.5, N).clip(0, 15).round(1)

# ── Score de riesgo (para generar target correlacionado) ──
risk = (
    -0.03 * monthly_income / 1000
    + 0.15 * overtime_hours
    - 0.35 * job_satisfaction
    - 0.25 * environment_satisfaction
    - 0.30 * work_life_balance
    + 0.08 * distance_from_home
    + 0.12 * num_companies_worked
    + 0.10 * years_since_last_promotion
    - 0.05 * years_at_company
    - 0.01 * age
)

# Normalizar y aplicar sigmoid
risk_norm = (risk - risk.mean()) / risk.std()
prob_leave = 1 / (1 + np.exp(-risk_norm))
# Ajustar para ~20% de attrition (realista)
prob_leave = prob_leave * 0.38
attrition = (np.random.random(N) < prob_leave).astype(int)

print(f"Distribución: Se Queda={sum(attrition==0)}, Se Va={sum(attrition==1)} ({sum(attrition)/N*100:.1f}%)")

# ── DataFrame ──
df = pd.DataFrame({
    'age': age,
    'monthly_income': monthly_income,
    'years_at_company': years_at_company,
    'distance_from_home': distance_from_home,
    'job_satisfaction': job_satisfaction,
    'environment_satisfaction': environment_satisfaction,
    'work_life_balance': work_life_balance,
    'overtime_hours': overtime_hours,
    'num_companies_worked': num_companies_worked,
    'years_since_last_promotion': years_since_last_promotion,
    'attrition': attrition
})

df.to_csv('employee_attrition_dataset.csv', index=False)
print(f"\nDataset guardado: employee_attrition_dataset.csv ({len(df)} registros)")
print(df.describe().round(2))
