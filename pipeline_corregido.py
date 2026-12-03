"""
Test 8 - Auditoria de fuga de informacion y baseline fisico.
No entrena una red neuronal ni usa las etiquetas para ajustar el escalador.
Requiere: pandas, numpy, scikit-learn.
Ejecutar desde la carpeta que contiene este archivo y el CSV:
    python pipeline_corregido.py
"""
from pathlib import Path
import json
import platform

import numpy as np
import pandas as pd
import sklearn
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "datos_vigas_test08.csv"
OUT = ROOT / "salidas"
OUT.mkdir(exist_ok=True)

FEATURES = ["L_m", "b_m", "h_m", "E_Pa", "P_N"]
TARGET = "delta_mm"
GROUP = "beam_id"

# 1) Carga y controles basicos de integridad
df = pd.read_csv(DATA)
required = FEATURES + [TARGET, GROUP, "case_id"]
missing = sorted(set(required) - set(df.columns))
if missing:
    raise ValueError(f"Faltan columnas requeridas: {missing}")
if df[required].isna().any().any():
    raise ValueError("Hay valores faltantes en columnas requeridas.")
if df.duplicated([GROUP, "case_id"]).any():
    raise ValueError("Hay combinaciones beam_id/case_id duplicadas.")

group_sizes = df.groupby(GROUP).size()
if len(group_sizes) != 12 or not (group_sizes == 5).all():
    raise ValueError(
        "Se esperaban 12 vigas con 5 casos cada una; revisar el CSV."
    )

X = df[FEATURES].copy()
y = df[TARGET].copy()
groups = df[GROUP].copy()

# 2) Test: reservar exactamente 2 vigas completas (10 filas).
split_test = GroupShuffleSplit(
    n_splits=1, test_size=2, random_state=42
)
trainval_idx, test_idx = next(split_test.split(X, y, groups=groups))

# 3) Validation: reservar 2 de las 10 vigas restantes.
split_val = GroupShuffleSplit(
    n_splits=1, test_size=2, random_state=43
)
train_rel, val_rel = next(
    split_val.split(
        X.iloc[trainval_idx],
        y.iloc[trainval_idx],
        groups=groups.iloc[trainval_idx],
    )
)
train_idx = trainval_idx[train_rel]
val_idx = trainval_idx[val_rel]

# 4) Crear conjuntos sin perder la correspondencia de índices.
X_train, X_val, X_test = (
    X.iloc[train_idx].copy(),
    X.iloc[val_idx].copy(),
    X.iloc[test_idx].copy(),
)
y_train, y_val, y_test = (
    y.iloc[train_idx].copy(),
    y.iloc[val_idx].copy(),
    y.iloc[test_idx].copy(),
)

# 5) Ajustar el escalador SOLO con train.
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_val_scaled = scaler.transform(X_val)
X_test_scaled = scaler.transform(X_test)

# 6) Controles ejecutables: grupos mutuamente excluyentes.
train_ids = set(groups.iloc[train_idx])
val_ids = set(groups.iloc[val_idx])
test_ids = set(groups.iloc[test_idx])

assert train_ids.isdisjoint(val_ids), "Solapamiento train-validation"
assert train_ids.isdisjoint(test_ids), "Fuga: hay vigas de test en train"
assert val_ids.isdisjoint(test_ids), "Solapamiento validation-test"
assert len(train_ids) == 8 and len(val_ids) == 2 and len(test_ids) == 2
assert len(train_idx) == 40 and len(val_idx) == 10 and len(test_idx) == 10

# Confirmar que las transformaciones de validation/test usan el scaler de train.
assert np.allclose(scaler.mean_, X_train.mean(axis=0).to_numpy())
assert np.allclose(scaler.scale_, X_train.std(axis=0, ddof=0).replace(0, 1).to_numpy())

# Guardar manifiesto reproducible de la particion.
manifest = df[[GROUP, "case_id"]].copy()
manifest["partition"] = "train"
manifest.loc[df.index.isin(val_idx), "partition"] = "validation"
manifest.loc[df.index.isin(test_idx), "partition"] = "test"
manifest.to_csv(OUT / "particion_reproducible.csv", index=False)

# Guardar matrices escaladas (solo para evidenciar la transformacion).
for name, arr in [
    ("X_train_escalado.csv", X_train_scaled),
    ("X_validation_escalado.csv", X_val_scaled),
    ("X_test_escalado.csv", X_test_scaled),
]:
    pd.DataFrame(arr, columns=FEATURES).to_csv(OUT / name, index=False)

# Guardar parametros del escalador, calculados solo con train.
scaler_info = {
    "features": FEATURES,
    "fit_solo_en": "train",
    "mean_train": dict(zip(FEATURES, scaler.mean_.tolist())),
    "scale_train": dict(zip(FEATURES, scaler.scale_.tolist())),
}
(OUT / "parametros_escalador.json").write_text(
    json.dumps(scaler_info, indent=2, ensure_ascii=False),
    encoding="utf-8",
)

# 7) Baseline fisico Euler-Bernoulli independiente de las etiquetas.
# Hipotesis: viga prismatica rectangular en voladizo, carga puntual P
# en el extremo libre, material lineal elastico, pequenas deformaciones.
# I = b*h^3/12; delta = P*L^3/(3*E*I).
I_m4 = df["b_m"] * df["h_m"]**3 / 12.0
delta_eb_m = df["P_N"] * df["L_m"]**3 / (
    3.0 * df["E_Pa"] * I_m4
)
delta_eb_mm = delta_eb_m * 1000.0
abs_error_mm = np.abs(df[TARGET] - delta_eb_mm)

baseline = df[[GROUP, "case_id", "P_N", "L_m", "b_m", "h_m",
               "E_Pa", TARGET]].copy()
baseline["I_m4"] = I_m4
baseline["delta_EB_mm"] = delta_eb_mm
baseline["error_absoluto_mm"] = abs_error_mm
baseline.to_csv(OUT / "baseline_euler_bernoulli.csv", index=False)

metrics = {
    "n_observaciones": int(len(df)),
    "n_vigas": int(df[GROUP].nunique()),
    "filas_train_validation_test": [
        int(len(train_idx)), int(len(val_idx)), int(len(test_idx))
    ],
    "vigas_train": sorted(train_ids),
    "vigas_validation": sorted(val_ids),
    "vigas_test": sorted(test_ids),
    "deflexion_media_csv_mm": float(df[TARGET].mean()),
    "deflexion_media_EB_mm": float(delta_eb_mm.mean()),
    "MAE_baseline_EB_mm": float(abs_error_mm.mean()),
    "error_absoluto_maximo_mm": float(abs_error_mm.max()),
    "version_python": platform.python_version(),
    "version_pandas": pd.__version__,
    "version_numpy": np.__version__,
    "version_scikit_learn": sklearn.__version__,
    "controles": "OK: train, validation y test no comparten beam_id",
}
(OUT / "resumen_resultados.json").write_text(
    json.dumps(metrics, indent=2, ensure_ascii=False),
    encoding="utf-8",
)

print("AUDITORIA CORREGIDA: OK")
print(f"Filas: train={len(train_idx)}, validation={len(val_idx)}, test={len(test_idx)}")
print("Vigas train:", sorted(train_ids))
print("Vigas validation:", sorted(val_ids))
print("Vigas test:", sorted(test_ids))
print("Control de solapamiento: OK")
print(f"MAE baseline Euler-Bernoulli: {abs_error_mm.mean():.6f} mm")
print("Salidas guardadas en:", OUT)
