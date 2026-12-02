"""Configuration commune du projet D17 (convention C1).
Tous les chemins sont lus ici : pour passer d'une version provisoire
à la version finale d'un fichier, on change une seule ligne."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# --- Dossiers ---
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
FIGURES = ROOT / "figures"

# --- Fichiers (remises) ---
PILOT_CSV = DATA_RAW / "d17_pilot.csv"                          # R1 (M1)
RAW_CSV = DATA_RAW / "d17_raw.csv"                              # R2 (M1)
CLEAN_CSV = DATA_PROCESSED / "d17_clean.csv"                    # R4 (M2)
LANG_AUDIT_CSV = DATA_PROCESSED / "audit_langues_manuel.csv"    # M2.1
EMBEDDINGS_NPY = DATA_PROCESSED / "embeddings.npy"              # M2.4
PREDICTIONS_CSV = DATA_PROCESSED / "predictions_all.csv"        # R6 (M3)
BEST_MODEL = MODELS / "best_model.joblib"                       # R6 (M3)

# --- Constantes méthodologiques (C3) ---
RANDOM_STATE = 42
TEST_SIZE = 0.20
LABEL_ORDER = ["Négatif", "Neutre", "Positif"]
LABEL_COLORS = {"Négatif": "#C0392B", "Neutre": "#7F8C8D", "Positif": "#1E8449"}
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
FIG_DPI = 200


def score_to_label(score: int) -> str:
    """Règle C3 : 1-2★ -> Négatif, 3★ -> Neutre, 4-5★ -> Positif."""
    if score <= 2:
        return "Négatif"
    if score == 3:
        return "Neutre"
    return "Positif"