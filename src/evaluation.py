"""Outils d'évaluation du projet D17 (M3.1).

Ce fichier ne contient aucun modèle. Il fournit les mesures communes à tous
les modèles, pour que toutes les comparaisons se fassent selon la même règle.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score

from config import CLEAN_CSV, LABEL_ORDER, RANDOM_STATE, RAW_CSV, score_to_label

N_FOLDS = 5


def load_clean(path=CLEAN_CSV) -> pd.DataFrame:
    """Charge le corpus nettoyé (R4), avec les colonnes label et split."""
    return pd.read_csv(path)


def load_train(df: pd.DataFrame) -> pd.DataFrame:
    """Garde uniquement le train : c'est le seul jeu utilisé pour comparer les modèles."""
    return df[df["split"] == "train"].reset_index(drop=True)


def load_test(df: pd.DataFrame) -> pd.DataFrame:
    """Garde le test : à n'utiliser qu'une seule fois, à la fin (M3.3)."""
    return df[df["split"] == "test"].reset_index(drop=True)


def cv_scores(model, X, y, n_splits: int = N_FOLDS) -> tuple[float, float]:
    """Validation croisée stratifiée à n_splits plis, mesurée en F1 macro.

    Retourne la moyenne et l'écart-type des scores des plis.
    Si model est un Pipeline (TF-IDF puis classifieur), le TF-IDF est
    ajusté à chaque pli sur les données d'entraînement de ce pli seulement :
    c'est la protection contre la fuite de données.
    """
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)
    scores = cross_val_score(model, X, y, cv=cv, scoring="f1_macro")
    return float(scores.mean()), float(scores.std())


def report(y_true, y_pred) -> pd.DataFrame:
    """Affiche accuracy, F1 macro, rapport par classe, et retourne la matrice de confusion normalisée."""
    acc = accuracy_score(y_true, y_pred)
    f1m = f1_score(y_true, y_pred, average="macro", labels=LABEL_ORDER, zero_division=0)
    print(f"Accuracy : {acc:.3f}")
    print(f"F1 macro : {f1m:.3f}")
    print(classification_report(y_true, y_pred, labels=LABEL_ORDER, zero_division=0))
    cm = confusion_matrix(y_true, y_pred, labels=LABEL_ORDER, normalize="true")
    return pd.DataFrame(cm, index=LABEL_ORDER, columns=LABEL_ORDER)


def baseline_check() -> None:
    """Vérifie la baseline sur le corpus brut, puis sur le train nettoyé.

    Le jeu de test n'est PAS utilisé ici : il reste réservé à l'évaluation
    finale (M3.3), une seule fois.
    """
    # 1) Corpus brut : valeurs de référence du document (0,583 / 0,245)
    raw = pd.read_csv(RAW_CSV)
    y_raw = raw["score"].map(score_to_label)
    X_raw = np.zeros((len(y_raw), 1))
    pred_raw = DummyClassifier(strategy="most_frequent").fit(X_raw, y_raw).predict(X_raw)
    print("=== Baseline sur le corpus brut ===")
    report(y_raw, pred_raw)

    # 2) Train nettoyé : référence pour la comparaison des modèles
    df = load_clean()
    train = load_train(df)
    X_train = np.zeros((len(train), 1))
    pred_train = DummyClassifier(strategy="most_frequent").fit(X_train, train["label"]).predict(X_train)
    print("=== Baseline sur le train nettoyé (référence) ===")
    report(train["label"], pred_train)


if __name__ == "__main__":
    baseline_check()