# -*- coding: utf-8 -*-
"""Aide pour écrire les donnees_*.py : K(...) fabrique une entrée à partir d'un bloc « code=traduction » (une ligne par langue).
sauf = ("fr",) : langues où la clé EXISTE DÉJÀ (non requise dans tr, non réécrite par generer_v5.py)."""
ORDRE = ["fr", "es", "pt", "de", "it", "pl", "tr", "ru", "id", "vi", "th", "ja", "ko", "zh_cn", "zh_tw"]

def K(rubrique, t, ou, max, tr=None, note=None, riche=False, same=None, sauf=()):
    d = {}
    sauf = tuple(c.replace("-", "_") for c in sauf)
    if same is not None:
        d = {c: same for c in ORDRE if c not in sauf}
    else:
        for ligne in tr.strip("\n").split("\n"):
            ligne = ligne.rstrip("\r")
            if not ligne.strip():
                continue
            code, sep, val = ligne.partition("=")
            code = code.strip().replace("-", "_")
            if not sep or code not in ORDRE:
                raise SystemExit("K(%r) : ligne invalide %r" % (t, ligne))
            if code in d:
                raise SystemExit("K(%r) : langue en double %s" % (t, code))
            d[code] = val.strip()
    manque = [c for c in ORDRE if c not in d and c not in sauf]
    if manque:
        raise SystemExit("K(%r) : langues manquantes %s" % (t, manque))
    en_trop = [c for c in sauf if c in d]
    if en_trop:
        raise SystemExit("K(%r) : traduction donnée pour une langue exclue %s" % (t, en_trop))
    e = dict(rubrique=rubrique, t=t, ou=ou, max=max, tr=d, sauf=list(sauf))
    if note: e["note"] = note
    if riche: e["riche"] = True
    return e
