"""Détection de langue et nettoyage des avis D17 (M2.1).

detect_lang(text) -> 'fr' | 'en' | 'ar' | 'arabizi' | 'mixte' | 'indetermine' | 'sans_texte'
clean_text(text)  -> texte normalisé (minuscules, <num>, émojis en mots...)
tokenize(text, remove_stopwords=False) -> liste de jetons
has_words(text)   -> False si l'avis ne contient que des émojis / de la ponctuation
"""
from __future__ import annotations
import re
import unicodedata

import emoji
from langdetect import DetectorFactory, LangDetectException, detect_langs

DetectorFactory.seed = 0  # langdetect est aléatoire : on fixe la graine

# ---------------- Expressions régulières ----------------
AR_CHAR = r"\u0600-\u06FF\u0750-\u077F"
RE_ARABIC = re.compile(f"[{AR_CHAR}]")
RE_LATIN = re.compile(r"[A-Za-zÀ-ÿ]")
RE_URL = re.compile(r"https?://\S+|www\.\S+")
RE_PHONE = re.compile(r"(?<!\w)(?:\+?216\s?)?\d{2}[\s.]?\d{3}[\s.]?\d{3}(?!\w)")
RE_AMOUNT = re.compile(r"(?<!\w)\d+(?:[.,]\d+)?\s?(?:dt|tnd|dinars?|millimes?|د\.?ت)(?!\w)",
                       re.IGNORECASE)
# nombre ISOLÉ seulement : « 3ajbetni » et « d17 » restent intacts
RE_NUMBER = re.compile(f"(?<![a-z0-9{AR_CHAR}])\\d+(?:[.,]\\d+)?(?![a-z0-9{AR_CHAR}])")
RE_REPEAT = re.compile(r"(.)\1{2,}")                       # nuuuul -> nul
RE_ARABIZI_WORD = re.compile(r"\b[a-z]*[a-z][2-9][a-z0-9]*\b|\b[2-9][a-z]{2,}\b")
RE_TOKEN = re.compile(f"<\\w+>|emoji_\\w+|[a-z0-9]+|[{AR_CHAR}]+")
RE_ARABIC_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u0640]")  # tashkeel + tatweel

# ---------------- Listes de mots ----------------
DERJA_MARKERS = {
    "barcha", "barsha", "behi", "behy", "bahi", "mouch", "mich", "moch", "mch",
    "chnowa", "chnoua", "fama", "famma", "famech", "mafamech", "ken", "kif",
    "dima", "nhar", "jdida", "jdid", "flous", "leflous", "lflous", "yatik",
    "yaatik", "ya3tik", "saha", "sahha", "rabi", "rabbi", "allah",
    "belehy", "belahi", "blhy", "w", "ya", "lena", "hedhi", "hedha", "ama",
    "tawa", "taw", "chwaya", "wallah", "brabi", "mrigel", "mriguel", "yesser",
    "yasser", "khayba", "5ayba", "ma3adech", "manajamtech", "aleh",
    "3lech", "3lach", "ech", "chbi", "elli", "illi", "fi", "fil", "fel", "bel",
    "mta3", "mte3", "ma3", "kol", "nheb", "n7eb", "n7b", "nhab", "khdem",
    "ki", "bra", "mabrouk", "mabrook", "mreagl", 
    "alech", "3leh", "haka", "bch", "tkhdemch", "tekhdem", "lweh",
}
FR_HINTS = {"le", "la", "les", "de", "des", "et", "est", "une", "un", "pas",
            "je", "il", "tres", "application", "appli", "bien", "nul",
            "nulle", "merci", "bon", "bonne", "service", "carte", "compte",
            "zero", "null", "moyen", "moyenne", "formidable", "parfait", "genial",
            "efficace", "pratique", "rapide", "magnifique", "excellente", "sympa",
            "aime", "mais", "mauvais", "ralenti", "nickel", "facile", "belle"}
# « ok », « super », « bravo », « top », « excellent » sont volontairement absents :
# sans contexte, leur langue est indécidable.
EN_HINTS = {"the", "and", "is", "it", "this", "app", "good", "bad", "very",
            "not", "to", "i", "you", "my", "nice", "great", "worst", "work",
            "works", "money", "please", "update", "useless", "best"}

# Négations : on ne les supprime JAMAIS, elles inversent le sentiment
NEGATIONS = {
    "ne", "n", "pas", "jamais", "aucun", "aucune", "rien", "personne", "sans", "non", "ni", "plus",
    "not", "no", "never", "nothing", "none", "nobody", "without", "cannot",
    "mouch", "mich", "moch", "mch", "ma", "famech", "mafamech",
    "لا", "لم", "لن", "ما", "ليس", "مش", "موش", "غير", "بدون",
}
STOPWORDS_FR = {
    "le", "la", "les", "l", "un", "une", "des", "du", "de", "d", "au", "aux",
    "et", "ou", "mais", "donc", "or", "car", "que", "qu", "qui", "quoi", "dont",
    "ce", "cet", "cette", "ces", "c", "ca", "cela", "je", "j", "tu", "il",
    "elle", "on", "nous", "vous", "ils", "elles", "me", "m", "te", "t", "se",
    "s", "lui", "leur", "leurs", "y", "en", "mon", "ma", "mes", "ton", "ta",
    "tes", "son", "sa", "ses", "notre", "votre", "nos", "vos", "est", "suis",
    "es", "sont", "etre", "ai", "as", "a", "avons", "avez", "ont", "avoir",
    "ete", "fait", "faire", "dans", "sur", "pour", "par", "avec", "chez", "vers",
    "entre", "si", "tout", "tous", "toute", "toutes", "meme", "aussi", "comme",
    "quand", "alors", "tres", "trop", "peu", "ici",
}
STOPWORDS_EN = {
    "the", "a", "an", "and", "or", "but", "so", "of", "to", "in", "on", "at",
    "for", "with", "by", "from", "as", "is", "are", "was", "were", "be", "been",
    "being", "am", "do", "does", "did", "have", "has", "had", "i", "me", "my",
    "you", "your", "he", "she", "it", "its", "we", "our", "they", "them",
    "their", "this", "that", "these", "those", "there", "here", "what", "which",
    "who", "when", "where", "how", "if", "then", "than", "just", "also", "can",
    "will", "would", "could", "should", "u", "s", "t", "m", "ve", "re", "ll",
    "d", "all", "any", "some", "very", "too", "much", "more", "about", "into",
}
STOPWORDS_ARABIZI = {"w", "fi", "fil", "fel", "bel", "el", "l", "elli", "illi",
                     "ya", "ena", "enti", "howa", "hiya", "hedha", "hedhi",
                     "kol", "ken", "ama", "mta3", "mte3", "3la", "ala", "li"}
STOPWORDS_AR = {"في", "من", "على", "الى", "عن", "و", "هذا", "هذه", "ذلك", "التي",
                "الذي", "مع", "كل", "او", "ثم", "انا", "هو", "هي", "كان", "تم",
                "قد", "عند", "حتي", "بعد"}
STOPWORDS = (STOPWORDS_FR | STOPWORDS_EN | STOPWORDS_ARABIZI | STOPWORDS_AR) - NEGATIONS


# ---------------- Détection de langue ----------------
def has_words(text: str) -> bool:
    """Vrai si l'avis contient au moins une lettre (latine ou arabe)."""
    return bool(RE_LATIN.search(str(text)) or RE_ARABIC.search(str(text)))


def detect_lang(text: str) -> str:
    """Langue / écriture réelle de l'avis, détectée sur le texte (jamais sur lang_query)."""
    text = str(text)
    if not has_words(text):
        return "sans_texte"
    n_ar = len(RE_ARABIC.findall(text))
    n_lat = len(RE_LATIN.findall(text))
    if n_ar and n_lat:
        share_lat = n_lat / (n_ar + n_lat)
        if 0.2 <= share_lat <= 0.8:
            return "mixte"
        return "ar" if n_ar > n_lat else _detect_latin(text)
    if n_ar:
        return "ar"
    return _detect_latin(text)


def _detect_latin(text: str) -> str:
    low = _strip_accents_and_diacritics(RE_REPEAT.sub(r"\1", text.lower()))
    low = RE_URL.sub(" ", low)
    words = re.findall(r"[a-z0-9]+", low)
    n_digit_words = len(RE_ARABIZI_WORD.findall(low))   # 3ajbetni, 9a3da, 7aja
    n_derja = sum(w in DERJA_MARKERS for w in words)
    n_fr = sum(w in FR_HINTS for w in words)
    n_en = sum(w in EN_HINTS for w in words)
    # un seul mot à chiffre dans un long texte français (faute « peu6pa ») ne suffit pas
    if n_digit_words >= 1 and 3 * (n_digit_words + n_derja) > n_fr + n_en:
        return "arabizi"
    if n_derja >= 2 and n_derja > max(n_fr, n_en):
        return "arabizi"
    try:
        guesses = {g.lang: g.prob for g in detect_langs(text)}
    except LangDetectException:
        guesses = {}
    p_fr, p_en = guesses.get("fr", 0.0), guesses.get("en", 0.0)
    # textes courts : langdetect se trompe souvent, les mots indices tranchent d'abord
    if n_fr > n_en and n_fr >= 1:
        return "fr"
    if n_en > n_fr and n_en >= 1:
        return "en"
    if max(p_fr, p_en) >= 0.5:
        return "fr" if p_fr >= p_en else "en"
    if n_derja >= 1:
        return "arabizi"
    return "indetermine"


# ---------------- Nettoyage ----------------
def _strip_accents_and_diacritics(text: str) -> str:
    """é -> e, et retire les voyelles courtes arabes (tashkeel)."""
    text = RE_ARABIC_DIACRITICS.sub("", text)
    nfd = unicodedata.normalize("NFD", text)
    out = "".join(c for c in nfd if not (unicodedata.category(c) == "Mn" and not RE_ARABIC.match(c)))
    return unicodedata.normalize("NFC", out)


def _normalize_arabic(text: str) -> str:
    text = re.sub("[إأآا]", "ا", text)
    return text.replace("ى", "ي").replace("ة", "ه")


def _emojis_to_words(text: str) -> str:
    # « ❤️ » -> « emoji_red_heart »
    return emoji.replace_emoji(
        text, replace=lambda e, d: " emoji_" + d["en"].strip(":").replace("-", "_").lower() + " ")


def clean_text(text: str) -> str:
    """Texte normalisé, prêt pour la vectorisation. Ne retire PAS les mots vides."""
    t = _emojis_to_words(str(text))
    t = t.lower().replace("’", "'")
    t = re.sub(r"n't\b", " not", t)          # don't -> do not
    t = RE_URL.sub(" ", t)
    t = RE_AMOUNT.sub(" <num> ", t)          # 225 dt -> <num>
    t = RE_PHONE.sub(" <num> ", t)
    t = RE_NUMBER.sub(" <num> ", t)          # 10/10 -> <num> <num>
    t = RE_REPEAT.sub(r"\1", t)              # nuuuul -> nul
    t = _strip_accents_and_diacritics(t)
    t = _normalize_arabic(t)
    return " ".join(RE_TOKEN.findall(t))


def tokenize(text: str, remove_stopwords: bool = False) -> list[str]:
    """Découpe un texte DÉJÀ nettoyé (sortie de clean_text) en jetons."""
    tokens = str(text).split()
    if remove_stopwords:
        tokens = [w for w in tokens if w not in STOPWORDS and w != "<num>"]
    return tokens


if __name__ == "__main__":   # tests : python src/preprocessing.py
    cases = {
        "Nuuuuul !!! L'appli ne marche pas": "nul l appli ne marche pas",
        "3ajbetni barcha": "3ajbetni barcha",
        "I lost 225 DT, don't use it": "i lost <num> do not use it",
        "❤️❤️❤️": "emoji_red_heart emoji_red_heart emoji_red_heart",
        "kifech fi D17": "kifech fi d17",
    }
    for raw, expected in cases.items():
        got = clean_text(raw)
        assert got == expected, (raw, got)
    assert "pas" not in STOPWORDS and "not" not in STOPWORDS
    assert detect_lang("التطبيق لا يعمل") == "ar"
    assert detect_lang("ma7abitch tet7al") == "arabizi"
    assert detect_lang("Très belle cette application") == "fr"
    assert detect_lang("good") == "en"
    assert detect_lang("❤️❤️❤️") == "sans_texte"
    print("preprocessing.py : tous les tests passent")