import sqlite3
import pandas as pd
import json
import os
from scipy.stats import spearmanr

# =========================
# 1. PREGUNTA DEL PROYECTO
# =========================
pregunta = "¿Cuál es la relación entre el estrato socioeconómico y el precio de los arriendos en Cartagena?"

print("\n" + "="*60)
print("📌 PREGUNTA DE INVESTIGACIÓN")
print("="*60)
print(pregunta)

# =========================
# 2. CONECTAR SQLITE
# =========================
conn = sqlite3.connect('data/barrios.db')

barrios = pd.read_sql("SELECT * FROM barrios", conn)
propiedades = pd.read_sql("SELECT * FROM propiedades", conn)

# =========================
# 3. GUARDAR DATOS CRUDOS (NoSQL - JSON)
# =========================
os.makedirs("resultados", exist_ok=True)

with open("resultados/datos_crudos.json", "w", encoding="utf-8") as f:
    json.dump(propiedades.to_dict("records"), f, indent=4, ensure_ascii=False)

print("\n🟢 Datos crudos guardados en JSON (NoSQL)")

# =========================
# 4. UNIR DATOS
# =========================
df = propiedades.merge(
    barrios,
    left_on="barrio_id",
    right_on="id",
    how="inner"
)

if df.empty:
    print("❌ No se pudieron unir los datos")
    exit()

print(f"\n✔ Registros unidos: {len(df)}")

# =========================
# 5. MÉTRICAS
# =========================
df_group = df.groupby('nombre').agg({
    'precio_arriendo_cop': 'mean',
    'area_m2': 'mean',
    'estrato': 'first'
}).reset_index()

df_group['precio_m2'] = df_group['precio_arriendo_cop'] / df_group['area_m2']

# =========================
# 6. CORRELACIÓN
# =========================
corr, p = spearmanr(df_group['estrato'], df_group['precio_arriendo_cop'])

# =========================
# 7. RESULTADOS
# =========================
print("\n" + "="*60)
print("📊 RESULTADOS DEL ANÁLISIS")
print("="*60)
print("Correlación Estrato vs Precio:", round(corr, 3))
print("Valor p:", round(p, 5))

# =========================
# 8. CONCLUSIÓN
# =========================
if p < 0.05:
    if corr > 0.6:
        conclusion = "Existe una fuerte relación significativa entre el estrato y el precio de los arriendos."
    elif corr > 0.3:
        conclusion = "Existe una relación moderada significativa entre el estrato y el precio de los arriendos."
    else:
        conclusion = "Existe una relación débil pero significativa entre el estrato y el precio de los arriendos."
else:
    conclusion = ("No se encontró una relación significativa entre el estrato socioeconómico y el precio "
                  "de los arriendos en Cartagena. Aunque la correlación es ligeramente negativa "
                  f"({round(corr,3)}), su magnitud es débil y el valor p ({round(p,5)}) indica que no es estadísticamente significativa.")

print("\n" + "="*60)
print("🧠 RESPUESTA A LA PREGUNTA")
print("="*60)
print(conclusion)

# =========================
# 9. GUARDAR RESULTADOS
# =========================
df_group.to_csv("resultados/resumen_por_barrio.csv", index=False)

with open("resultados/conclusion.txt", "w", encoding="utf-8") as f:
    f.write("PREGUNTA:\n")
    f.write(pregunta + "\n\n")
    f.write("RESULTADOS:\n")
    f.write(f"Correlación: {round(corr,3)}\n")
    f.write(f"Valor p: {round(p,5)}\n\n")
    f.write("CONCLUSIÓN:\n")
    f.write(conclusion)

print("\n📁 Archivos generados:")
print("✔ resultados/datos_crudos.json (NoSQL)")
print("✔ resultados/resumen_por_barrio.csv")
print("✔ resultados/conclusion.txt")