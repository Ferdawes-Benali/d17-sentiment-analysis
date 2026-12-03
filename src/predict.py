"""Prédiction du sentiment d'un avis D17 avec le modèle final (M3.3).

Modèle : régression logistique sur embeddings BERT, C=10, sans pondération.
Usage :
    from predict import predict
    predict("application bloquée, argent débité")
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
from sentence_transformers import SentenceTransformer

from config import EMBEDDING_MODEL, LABEL_ORDER

MODELE_PATH = Path(__file__).resolve().parent.parent / "models" / "best_model.joblib"


@lru_cache(maxsize=1)
def _charger():
    """Charge le classifieur et le modèle d'embedding une seule fois."""
    clf = joblib.load(MODELE_PATH)
    encodeur = SentenceTransformer(EMBEDDING_MODEL)
    return clf, encodeur


def predict(text: str) -> dict:
    """Renvoie la classe prédite et les trois probabilités pour un avis.

    Le texte est encodé avec le même modèle BERT que les embeddings
    d'entraînement, puis classé par la régression logistique.
    """
    clf, encodeur = _charger()
    vecteur = encodeur.encode([text], normalize_embeddings=True)
    proba = clf.predict_proba(vecteur)[0]

    # Réordonner selon LABEL_ORDER, car l'ordre de classes_ est alphabétique
    ordre = list(clf.classes_)
    probas = {c: float(proba[ordre.index(c)]) for c in LABEL_ORDER}
    classe = max(probas, key=probas.get)

    return {"classe": classe, "probabilites": probas}


if __name__ == "__main__":
    
    print(predict("neutre "))