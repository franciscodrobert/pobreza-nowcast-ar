"""Lee las bases individuales de la EPH del 1.er semestre de 2026 y hace controles básicos."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CLAVE = ["CODUSU", "NRO_HOGAR"]
COLUMNAS = CLAVE + ["ANO4", "TRIMESTRE", "COMPONENTE", "REGION", "AGLOMERADO", "CH04", "CH06", "ITF", "PONDIH"]

bases = []
for t in ("T126", "T226"):
    archivo = next((RAIZ / "data" / "raw").rglob(f"usu_individual_{t}*.txt"), None)
    if archivo is None:
        raise SystemExit(f"Falta usu_individual_{t}.txt en data/raw")
    bases.append(pd.read_csv(archivo, sep=";", decimal=",", usecols=COLUMNAS, dtype={"CODUSU": str}))
eph = pd.concat(bases, ignore_index=True)

(RAIZ / "data" / "processed").mkdir(parents=True, exist_ok=True)
eph.to_csv(RAIZ / "data" / "processed" / "personas_2026S1.csv", index=False)

resumen = eph.groupby("TRIMESTRE").agg(personas=("COMPONENTE", "size"), poblacion_ponderada=("PONDIH", "sum"))
print(resumen.to_string())
print("\nRegiones:", sorted(eph["REGION"].unique()))
print("Hogares:", eph.groupby(CLAVE + ["TRIMESTRE"]).ngroups)