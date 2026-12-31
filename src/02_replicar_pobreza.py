"""Replica la pobreza e indigencia del 1.er semestre de 2026 y la compara con el INDEC."""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
HOGAR = ["CODUSU", "NRO_HOGAR", "TRIMESTRE"]
REGIONES = {1: "GBA", 40: "Noroeste", 41: "Noreste", 42: "Cuyo", 43: "Pampeana", 44: "Patagonia"}
OFICIAL = {"GBA": 32.1, "Noroeste": 31.5, "Noreste": 41.5, "Cuyo": 36.7, "Pampeana": 30.3, "Patagonia": 28.4, "Total": 32.3}

eph = pd.read_csv(RAIZ / "data" / "processed" / "personas_2026S1.csv", dtype={"CODUSU": str})
canastas = pd.read_csv(RAIZ / "data" / "canastas.csv")


def adulto_equivalente(edad, sexo):
    """Tabla del INDEC. CH04: 1 varón, 2 mujer. CH06 = -1 es menor de un año."""
    if edad < 1:
        return 0.35
    ninos = {1: .37, 2: .46, 3: .51, 4: .55, 5: .60, 6: .64, 7: .66, 8: .68, 9: .69}
    if edad <= 9:
        return ninos[edad]
    varon = {10: .79, 11: .82, 12: .85, 13: .90, 14: .96, 15: 1.00, 16: 1.03, 17: 1.04}
    mujer = {10: .70, 11: .72, 12: .74, 13: .76, 14: .76, 15: .77, 16: .77, 17: .77}
    if edad <= 17:
        return (varon if sexo == 1 else mujer)[edad]
    for tope, v, m in [(29, 1.02, .76), (45, 1.00, .77), (60, 1.00, .76), (75, .83, .67), (200, .74, .63)]:
        if edad <= tope:
            return v if sexo == 1 else m


eph["ae"] = [adulto_equivalente(e, s) for e, s in zip(eph["CH06"], eph["CH04"])]
eph["ae_hogar"] = eph.groupby(HOGAR)["ae"].transform("sum")

# Canasta promedio de cada trimestre y región
canastas["TRIMESTRE"] = np.where(canastas["mes"] <= 3, 1, 2)
q = canastas.groupby(["region", "TRIMESTRE"])[["cba", "cbt"]].mean().reset_index()
eph = eph.merge(q, left_on=["REGION", "TRIMESTRE"], right_on=["region", "TRIMESTRE"], how="left")
assert eph["cbt"].notna().all(), "Faltan canastas para alguna región"

eph["pobre"] = eph["ITF"] < eph["cbt"] * eph["ae_hogar"]
eph["indigente"] = eph["ITF"] < eph["cba"] * eph["ae_hogar"]
eph.to_csv(RAIZ / "data" / "processed" / "personas_clasificadas.csv", index=False)


def tasa(d, col):
    return 100 * np.average(d[col], weights=d["PONDIH"])


filas = {n: tasa(eph[eph["REGION"] == c], "pobre") for c, n in REGIONES.items()}
filas["Total"] = tasa(eph, "pobre")
t = pd.DataFrame({"replica": filas, "indec": OFICIAL})
t["diferencia"] = t["replica"] - t["indec"]
print("Pobreza (% de personas)")
print(t.round(1).to_string())
print(f"\nIndigencia total: {tasa(eph, 'indigente'):.1f}  (INDEC 7.5)")