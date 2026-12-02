"""Représentations du texte (M2.4) : TF-IDF et embeddings multilingues.
Règle anti-fuite : le TF-IDF s'ajuste (fit) UNIQUEMENT sur le train."""
from __future__ import annotations

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from config import EMBEDDING_MODEL
from preprocessing import STOPWORDS


def build_tfidf(min_df: int = 2, ngram_range: tuple[int, int] = (1, 2),
                max_df: float = 0.95) -> TfidfVectorizer:
    """TF-IDF NON ajusté, pour la colonne text_clean.
    - ngram_range=(1, 2) : unigrammes + bigrammes (« marche pas », « echec operation »)
    - min_df : un terme doit apparaître dans au moins min_df avis
    - stop_words : liste de preprocessing.py, SANS les négations
    - sublinear_tf : tf remplacé par 1 + log(tf)
    """
    return TfidfVectorizer(
        tokenizer=str.split, token_pattern=None, lowercase=False,
        stop_words=sorted(STOPWORDS), ngram_range=ngram_range,
        min_df=min_df, max_df=max_df, sublinear_tf=True,
    )


def encode_embeddings(texts, model_name: str = EMBEDDING_MODEL,
                      batch_size: int = 32) -> np.ndarray:
    """Un vecteur de 384 dimensions par avis (modèle multilingue type BERT).
    On encode le texte BRUT : le modèle a son propre tokeniseur.
    Le modèle n'est pas ré-entraîné, donc pas de fuite de données."""
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(model_name)
    return model.encode(list(texts), batch_size=batch_size,
                        show_progress_bar=True, normalize_embeddings=True)