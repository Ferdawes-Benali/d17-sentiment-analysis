"""Dictionnaire de thèmes des avis D17 (M2.3, remise R5).

Mots-clés en français, anglais, arabizi et arabe, sous forme NETTOYÉE (sortie de clean_text).
« bloqu* » = préfixe (bloque, bloquee, bloquer...). Un avis peut avoir 0, 1 ou plusieurs thèmes.
"""
from __future__ import annotations
import re

THEMES: dict[str, list[str]] = {
    "connexion_reseau": [
        "connexion", "internet", "reseau", "connect*", "deconnect*", "network", "انترنت",
        "offline", "hors ligne", "wifi", "4g",
        "الانترنات", "الانترنت", "الكونكسيون", "اتصال", "كونكسيون",
    ],
    "transaction_echouee": [
        "echec", "echou*", "erreur*", "error*", "fail*", "transaction*", "operation",
        "lent", "lente", "lenteur", "slow", "attente", "wait*", "tourne",
        "ma t3adech", "mat3adech", "met3adech", "tet3ada",
        "خطا", "فشل", "بطء", "بطيء", "يتعداش", "ما تتعداش",
    ],
    "argent_debite": [
        "argent", "debit*", "preleve*", "retir*", "solde", "rembours*", "perdu",
        "vol", "vole", "voleur*", "arnaque*", "money", "stole*", "stolen", "lost",
        "refund*", "sorreg", "sareg", "sarg", "flous", "leflous", "lflous", "ser9a", "sar9a", "sra9",
        "فلوس", "الفلوس", "سرقه", "سراق", "سارق*", "الرصيد", "رصيد", "خصم", "يخصم", "نقص",
    ],
    "compte_connexion_code": [
        "compte", "inscri*", "code*", "bloqu*", "block*", "mot passe", "password",
        "otp", "sms", "login", "log in", "account", "verification", "activ*",
        "identifiant", "authentif*", "tetbloka", "register*", "sign up", "signup", "profil*", "creer",
        "حساب", "الحساب", "الكونت", "كونت", "التسجيل", "تسجيل", "الكود", "كود", "رمز", "الرمز",
    ],
    "carte_edinar": [
        "carte", "cartes", "card", "visa", "edinar", "e dinar", "dinar", "bancaire",
        "alimenter", "alimentation", "karta", "kart",
        "الكارطه", "كارطه", "البطاقه", "بطاقه",
    ],
    "recharge_mandat_paiement": [
        "recharge*", "mandat*", "mondat*", "encaiss*", "cnss", "facture*",
        "western", "transfert*", "virement*", "paiement*", "payer", "payment*",
        "envoi", "envoyer", "send", "sent", "received", "transfer*", "bill*", "top up",
        "شحن", "حواله", "الحواله", "مندا", "فاتوره", "دفع", "خلاص",
    ],
    "mise_a_jour_bug": [
        "mise a jour", "mise jour", "update*", "maj", "bug*", "beug*", "plant*", "crash*",
        "ios", "iphone", "android", "version", "ouvre", "ouvrir", "freeze",
        "تحديث", "تحيين", "التحيين",
    ],
    "service_client": [
        "service client", "services client", "support", "assistance", "reclamation*", "repond*",
        "reponse", "contact*", "customer", "respond*",
        "agent", "agence", "guichet", "service technique", "sav",
        "الحرفاء", "يجاوب*", "يردو", "الرد", "شكايه",
    ],
    "dab_distributeur": ["dab", "distributeur*", "atm", "retrait*", "guichet automatique"],
    "fonctionnalite_manquante": [
        "manque", "ajout*", "rib", "pdf", "historique", "releve*", "capture",
        "telecharg*", "option*", "possibilite", "feature*", "add",
        "اضافه", "كابتير", "نرجو",
    ],
    "frais": ["frais", "commission*", "fee", "fees", "cher", "chere", "tarif*",
              "عمولات", "عموله", "العمولات", "معاليم"],
    "interface_langue": [
        "interface", "design", "ergonom*", "complique*", "compliqu*", "langue",
        "arabe", "menu", "navigation", "user friendly", "outdated",
        "العربيه", "اللغه", "واجهه",
    ],
    "facilite_utilite": [   # point fort attendu
        "pratique", "facile*", "facilit*", "utile", "simple", "rapide*", "efficace",
        "easy", "useful", "fast", "gain temps", "save time", "saves time",
        "سهل", "سهله", "مفيد", "مفيده", "سريع",
    ],
}


def _pattern(kw: str) -> str:
    # (?<!\S) et (?!\S) : le mot-clé doit être un mot entier (entouré d'espaces ou en bord de texte)
    if kw.endswith("*"):
        return r"(?<!\S)" + re.escape(kw[:-1]) + r"\S*"
    return r"(?<!\S)" + re.escape(kw) + r"(?!\S)"

_COMPILED = {t: re.compile("|".join(_pattern(k) for k in kws)) for t, kws in THEMES.items()}
THEME_NAMES = list(THEMES)


def assign_themes(text_clean: str) -> list[str]:
    """Liste des thèmes présents dans un avis nettoyé (peut être vide)."""
    return [t for t, rx in _COMPILED.items() if rx.search(str(text_clean))]


def themes_to_str(themes: list[str]) -> str:
    """Format de la colonne `themes` : « theme1|theme2 » (vide si aucun)."""
    return "|".join(themes)


if __name__ == "__main__":
    assert assign_themes("echec de l operation merci de verifier votre connexion internet") == \
        ["connexion_reseau", "transaction_echouee"]
    assert "argent_debite" in assign_themes("ser9a 3la 3ajla lflous ton9es")
    assert "compte_connexion_code" in assign_themes("compte bloque depuis <num> jours")
    assert assign_themes("bien") == []
    print("themes.py : tous les tests passent")