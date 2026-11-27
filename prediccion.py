import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# 1. Datos simulados de venta (30 días históricos)
np.random.seed(0)
days = np.arange(1, 31).reshape(-1, 1)
sales = 20 + 0.5 * days.flatten() + np.random.normal(scale=3, size=30)

df = pd.DataFrame({
    "Día": days.flatten(),
    "Ventas_diarias": sales
})

# 2. Entrenamiento de modelo de regresión lineal
model = LinearRegression()
model.fit(days, sales)

# 3. Predicción de los siguientes 7 días
future_days = np.arange(31, 38).reshape(-1, 1)
pred_sales = model.predict(future_days)

# 4. Mostrar resultados en consola
print("Resultado (Primeros 5 días):")
print(df.head())

print("\nPredicción de los próximos 7 días:")
for dia, venta in zip(future_days.flatten(), pred_sales):
    print(f"Día {dia}: S/ {venta:.2f}")

print(f"\nIntercepto: {model.intercept_:.4f}")
print(f"Pendiente: {model.coef_[0]:.4f}")

# 5. Gráfico de tendencia y proyección
plt.figure(figsize=(8, 5))
plt.scatter(days, sales, label="Datos reales")
plt.plot(days, model.predict(days), label="Tendencia estimada")
plt.plot(future_days, pred_sales, linestyle="--", label="Predicción")
plt.xlabel("Día")
plt.ylabel("Ventas diarias (S/)")
plt.title("Predicción de ventas para Dulcemanía Keidy")
plt.legend()
plt.tight_layout()
plt.show()
