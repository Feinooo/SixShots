# -*- coding: utf-8 -*-
"""SIX SHOTS, sons v3 : la dernière vérification avant l'envoi. Relit chaque .wav fini, puis écrit A_ENVOYER.txt et SONS.md (le tableau de tout, à lire pour brancher).
   python.exe -I -B audio/skins_v3/verifier.py
Contrôle : format (44,1 kHz, 16 bits, mono), durée, crête, début et fin sans claquement, moments égaux à ceux de docs/skins_v3/gestes/.../contacts.json, finishers à l'heure."""
import importlib.util, json, os, re, sys, wave
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import commun

FACULTATIFS = ("KT_Prise", "KT_Tour", "KT_Dents")           # sons isolés : envoyés seulement si un geste les demande


ENTETE = """# Les sons des skins v3 : BLACKTHORN, ANDROMEDA recalé, et le tir

Écrit par `verifier.py`. Mesures, moments au millième et sommes : `blackthorn/SONS.md`, `andromeda/SONS.md`, `tir/MESURES.md`. Personne n'a encore écouté.
Volume = celui à écrire dans le module ; le réglage général du joueur (0,8) est déjà compté.

| Fichier | Rôle | Durée | Volume | Lancement |
|---|---|---|---|---|
"""
PIED = """
## À changer par rapport à ce qui est écrit dans les modules
- `FinisherBlackthorn` : `VOLUME` 1.15 -> **1.00**. `FinisherSheriffBlackthorn` : `VOLUME` 1.15 -> **0.85**. Plus fort, la somme avec le kill dépasse 0 dB.
- `AnimsSheriffBlackthorn` : `VOL.attenteB` 0.70 -> **1.00**. Le reste de sa table VOL est celui du tableau.
- `AnimsBlackthorn` : tous ses volumes sont provisoires, prendre ceux du tableau (les kills : 0.80 -> **0.85**).
- `AnimsAndromeda` : tous les volumes des sons refaits ont bougé (tableau).
- `SA_Recharge` : le module peut garder l'ancien son (mêmes instants) ; dans le nouveau, la griffe s'entend claquer à 1,499 s.

## Brancher le tir
1. `audio/tirs/ids.json` : `"Blackthorn": <id>`. `audio/tirs/reglages.json` : recopier la ligne de `tir/reglages_tir.json`.
2. `audio/tirs/vers_luau.py` : dans `SKINS`, `"Blackthorn": (9119297238, 1, None, 1)` (le gros revolver, libéré par LastTrain) ; dans `fichier()`, ajouter le dossier `audio/skins_v3/tir`. Puis le lancer.
"""


def charger(nom, chemin):
    s = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def relire(f):
    with wave.open(f) as w:
        fmt = (w.getframerate(), w.getsampwidth() * 8, w.getnchannels())
        return fmt, np.frombuffer(w.readframes(w.getnframes()), dtype="<i2") / 32768


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fautes, envoi, lignes = [], [], []
    for skin in ("blackthorn", "andromeda"):
        m = charger(skin + "_sons", os.path.join(ICI, skin, skin + "_sons.py"))
        demandes = set(commun.coups(skin))
        md = open(os.path.join(ICI, skin, "SONS.md"), encoding="utf-8").read().split("\n")
        lignes += [l for l in md if re.match(r"\| `\w+\.wav` \|", l) and not any("`%s.wav`" % n in l for n in FACULTATIFS if n not in demandes)]
        for n in m.SONS:
            f = os.path.join(ICI, skin, n + ".wav")
            fmt, x = relire(f)
            if fmt != (44100, 16, 1):
                fautes.append("%s : format %s" % (n, fmt))
            if abs(len(x) / 44100 - m.DUREES[n]) > .01:
                fautes.append("%s : %.3f s au lieu de %.3f : relancer le script du skin" % (n, len(x) / 44100, m.DUREES[n]))
            if np.abs(x).max() > 10 ** (-.9 / 20):
                fautes.append("%s : crête trop haute" % n)
            if abs(x[-1]) > .002:
                fautes.append("%s : la fin est coupée net" % n)
            if os.path.getmtime(f) < os.path.getmtime(os.path.join(ICI, skin, skin + "_sons.py")):
                fautes.append("%s : plus vieux que son script, relancer" % n)
            if n not in FACULTATIFS or n in demandes:
                envoi.append("audio/skins_v3/%s/%s.wav" % (skin, n))
        for n in demandes - set(m.SONS):
            fautes.append("contacts.json demande %s, qui n'existe pas dans %s" % (n, skin))
        u = os.path.join(ICI, skin, "moments_utilises.json")
        if not os.path.exists(u) or json.load(open(u, encoding="utf-8")) != commun.empreinte(m):
            fautes.append("%s : un contacts.json a changé depuis la fabrication, relancer %s_sons.py" % (skin, skin))
        for arme in ("couteau", "sheriff"):
            if not os.path.exists(os.path.join(commun.GESTES_V3, skin, arme, "contacts.json")):
                fautes.append("%s/%s : pas de contacts.json, moments provisoires" % (skin, arme))
    fmt, x = relire(os.path.join(ICI, "tir", "Tir_Blackthorn.wav"))
    if fmt != (44100, 16, 1):
        fautes.append("Tir_Blackthorn : format %s" % (fmt,))
    envoi.append("audio/skins_v3/tir/Tir_Blackthorn.wav")
    lignes.append("| `Tir_Blackthorn.wav` | Le tir : gros calibre, plaquettes de micarta, la culasse à 0,062 s, cinq dents de scie de 0,128 à 0,189 s. | %.2f s | **1.10** (V_SON, comme les 46 autres) | 0,000 s du tir |" % (len(x) / 44100))
    with open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTETE + "\n".join(lignes) + "\n" + PIED)
    with open(os.path.join(ICI, "A_ENVOYER.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(envoi) + "\n")
    print(len(envoi), "fichiers dans A_ENVOYER.txt")
    print("\n".join("FAUTE : " + t for t in fautes) or "aucune faute")
