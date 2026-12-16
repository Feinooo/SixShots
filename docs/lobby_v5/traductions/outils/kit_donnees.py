# -*- coding: utf-8 -*-
"""Aide pour écrire les donnees_*.py : K(...) fabrique une entrée à partir d'un bloc « code=traduction » (une ligne par langue)."""
ORDRE = ["fr", "es", "pt", "de", "it", "pl", "tr", "ru", "id", "vi", "th", "ja", "ko", "zh_cn", "zh_tw"]

def K(rubrique, t, ou, max, tr=None, note=None, riche=False, same=None):
    d = {}
    if same is not None:
        d = {c: same for c in ORDRE}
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
    manque = [c for c in ORDRE if c not in d]
    if manque:
        raise SystemExit("K(%r) : langues manquantes %s" % (t, manque))
    e = dict(rubrique=rubrique, t=t, ou=ou, max=max, tr=d)
    if note: e["note"] = note
    if riche: e["riche"] = True
    return e
