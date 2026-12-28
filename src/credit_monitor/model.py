"""Modelo baseline: preparação das features, carga do modelo e predição.

O arquivo do modelo guarda, como atributos, as features e as categorias vistas no treino.
Assim a predição não depende do config.yaml e usa exatamente o mesmo preparo do treino.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

CAMINHO_PADRAO = Path("models/baseline.ubj")


def preparar(
    df: pd.DataFrame,
    numericas: list[str],
    categoricas: list[str],
    categorias: dict[str, list[str]],
) -> pd.DataFrame:
    """Seleciona as features na ordem do treino e fixa os tipos.

    Uma categoria que não apareceu no treino vira valor ausente, que o XGBoost já sabe tratar.
    """
    X = pd.DataFrame(index=df.index)
    for coluna in numericas:
        X[coluna] = pd.to_numeric(df[coluna], errors="coerce").astype("float64")
    for coluna in categoricas:
        X[coluna] = pd.Categorical(df[coluna].astype("string"), categories=categorias[coluna])
    return X


@lru_cache(maxsize=4)
def carregar(caminho: str = str(CAMINHO_PADRAO)) -> xgb.Booster:
    """Lê o modelo salvo (formato nativo do XGBoost)."""
    return xgb.Booster(model_file=caminho)


def predict_proba(df: pd.DataFrame, caminho: str | Path = CAMINHO_PADRAO) -> np.ndarray:
    """Probabilidade de default de cada linha de `df`."""
    modelo = carregar(str(caminho))
    X = preparar(
        df,
        json.loads(modelo.attr("features_numericas")),
        json.loads(modelo.attr("features_categoricas")),
        json.loads(modelo.attr("categorias")),
    )
    return modelo.predict(xgb.DMatrix(X, enable_categorical=True))
