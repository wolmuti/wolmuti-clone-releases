"""Testi del programma nelle lingue del sito: un file per lingua in lingue/. Nel codice ci sono solo le chiavi."""
import json, os

QUI = os.path.join(os.path.dirname(os.path.realpath(__file__)), "lingue")
LINGUE = {"it": "Italiano", "en": "English", "fr": "Français", "pt": "Português", "es": "Español"}
TASTIERE = {"it": "it", "en": "us", "fr": "fr", "pt": "pt", "es": "es"}
LINGUA, _testi = "en", {}


def usa(lingua):
    global LINGUA, _testi
    LINGUA = lingua if lingua in LINGUE else "en"
    with open(os.path.join(QUI, LINGUA + ".json"), encoding="utf-8") as f:
        _testi = json.load(f)


def t(chiave, **valori):
    return _testi[chiave].format(**valori)


def numero(s):
    """Il separatore dei decimali è la virgola in tutte le lingue tranne l'inglese."""
    return s if LINGUA == "en" else s.replace(".", ",")


def unita(u):
    """Il francese scrive octet, non byte: kB diventa ko."""
    return u.replace("kB", "ko").replace("B", "o") if LINGUA == "fr" else u


def condizioni():
    q = os.path.dirname(QUI)
    d = next(d for d in (os.path.join(q, "legal"), os.path.join(q, "../legal")) if os.path.isdir(d))
    with open(os.path.join(d, LINGUA + ".txt"), encoding="utf-8") as f:
        return f.read()


usa("en")
