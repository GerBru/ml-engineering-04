"""Treina o modelo baseline (XGBoost) no Dataset de Referência.

Salva o modelo, calcula a importância SHAP das features na validação e registra o run no MLflow.

Uso:
    uv run python training/train.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
import xgboost as xgb
import yaml
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split

from credit_monitor.model import preparar

# Sem tuning: hiperparâmetros fixos e conservadores, com early stopping na validação.
HIPERPARAMETROS = {
    "n_estimators": 2000,
    "learning_rate": 0.05,
    "max_depth": 4,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
}
PARADA_ANTECIPADA = 50


def ks(y: np.ndarray, p: np.ndarray) -> float:
    """Estatística KS: maior distância entre as distribuições de bons e maus."""
    fpr, tpr, _ = roc_curve(y, p)
    return float(np.max(tpr - fpr))


def main() -> None:
    parser = argparse.ArgumentParser(description="Treina o modelo baseline.")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--referencia", default="data/reference/reference.parquet")
    parser.add_argument("--modelo", default="models/baseline.ubj")
    parser.add_argument("--tracking-uri", default="sqlite:///mlflow.db")
    args = parser.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))["modelo"]
    numericas = cfg["features"]["numericas"]
    categoricas = cfg["features"]["categoricas"]
    semente = cfg["semente"]

    df = pd.read_parquet(args.referencia)
    categorias = {c: sorted(df[c].dropna().astype(str).unique().tolist()) for c in categoricas}
    X = preparar(df, numericas, categoricas, categorias)
    y = df[cfg["alvo"]["nome"]].astype(int).to_numpy()
    X_treino, X_valid, y_treino, y_valid = train_test_split(
        X,
        y,
        test_size=cfg["recorte"]["referencia"]["fracao_validacao"],
        stratify=y,
        random_state=semente,
    )

    classificador = xgb.XGBClassifier(
        **HIPERPARAMETROS,
        objective="binary:logistic",
        eval_metric="auc",
        early_stopping_rounds=PARADA_ANTECIPADA,
        enable_categorical=True,
        tree_method="hist",
        random_state=semente,
    )
    classificador.fit(X_treino, y_treino, eval_set=[(X_valid, y_valid)], verbose=False)

    # Mantém só as árvores até a melhor iteração, para o arquivo salvo prever igual à validação.
    modelo = classificador.get_booster()[: classificador.best_iteration + 1]
    d_valid = xgb.DMatrix(X_valid, enable_categorical=True)
    p_valid = modelo.predict(d_valid)
    p_treino = modelo.predict(xgb.DMatrix(X_treino, enable_categorical=True))

    metricas = {
        "auc_treino": roc_auc_score(y_treino, p_treino),
        "auc_validacao": roc_auc_score(y_valid, p_valid),
        "ks_validacao": ks(y_valid, p_valid),
        "default_real_validacao": float(y_valid.mean()),
        "default_previsto_validacao": float(p_valid.mean()),
        "arvores": classificador.best_iteration + 1,
        "linhas_treino": len(y_treino),
        "linhas_validacao": len(y_valid),
    }

    # Importância SHAP: média do valor absoluto da contribuição de cada feature na validação.
    contribuicoes = modelo.predict(d_valid, pred_contribs=True)
    importancia = (
        pd.DataFrame(
            {"feature": X.columns, "shap_medio_abs": np.abs(contribuicoes[:, :-1]).mean(axis=0)}
        )
        .sort_values("shap_medio_abs", ascending=False)
        .reset_index(drop=True)
    )

    modelo.set_attr(
        features_numericas=json.dumps(numericas),
        features_categoricas=json.dumps(categoricas),
        categorias=json.dumps(categorias, ensure_ascii=False),
    )
    caminho_modelo = Path(args.modelo)
    caminho_modelo.parent.mkdir(parents=True, exist_ok=True)
    modelo.save_model(caminho_modelo)
    caminho_importancia = caminho_modelo.with_name("importancia_shap.csv")
    importancia.to_csv(caminho_importancia, index=False)

    mlflow.set_tracking_uri(args.tracking_uri)
    mlflow.set_experiment("baseline")
    with mlflow.start_run(run_name="xgboost-baseline"):
        mlflow.log_params(
            {**HIPERPARAMETROS, "parada_antecipada": PARADA_ANTECIPADA, "features": X.shape[1]}
        )
        mlflow.log_metrics(metricas)
        mlflow.log_artifact(str(caminho_modelo))
        mlflow.log_artifact(str(caminho_importancia))

    print("Métricas:")
    for nome, valor in metricas.items():
        print(f"  {nome}: {valor:.4f}" if isinstance(valor, float) else f"  {nome}: {valor}")
    print("\nImportância SHAP:")
    print(importancia.to_string(index=False))


if __name__ == "__main__":
    main()
