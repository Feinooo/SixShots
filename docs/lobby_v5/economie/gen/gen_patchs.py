# Fabrique les patchs JSON de l'agent ÉCONOMIE à partir de p_*.py, les vérifie contre le dépôt (chaque old_string
# présent UNE fois, dans l'ordre), écrit les fichiers patchés dans un dossier d'essai et contrôle l'équilibre des blocs
# Lua (function/if/do/repeat contre end/until, parenthèses, accolades, crochets).
# Usage : python -I gen_patchs.py <racine du dépôt> <dossier d'essai>
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import p_lobbycommun  # noqa: E402
import p_economie  # noqa: E402
import p_autres  # noqa: E402

RACINE, ESSAI = sys.argv[1], sys.argv[2]
SORTIE = os.path.join(os.path.dirname(ICI), "patchs")


def tabs(txt):
    lignes = []
    for ligne in txt.split("\n"):
        n = len(ligne) - len(ligne.lstrip(" "))
        if n % 4:
            raise ValueError("indentation pas multiple de 4 : %r" % ligne)
        lignes.append("\t" * (n // 4) + ligne[n:])
    return "\n".join(lignes)


def equilibre(src):
    # enlève commentaires et chaînes, puis compte les mots-clés de blocs
    s = re.sub(r"--\[(=*)\[.*?\]\1\]", " ", src, flags=re.S)
    s = re.sub(r"\[(=*)\[.*?\]\1\]", '""', s, flags=re.S)
    s = re.sub(r"--[^\n]*", " ", s)
    s = re.sub(r'"(\\.|[^"\\\n])*"', '""', s)
    s = re.sub(r"'(\\.|[^'\\\n])*'", "''", s)
    s = re.sub(r"`(\\.|[^`\\])*`", "``", s)
    mots = re.findall(r"\b(function|if|do|repeat|end|until)\b", s)
    ouvert = sum(1 for m in mots if m in ("function", "if", "do", "repeat"))
    ferme = sum(1 for m in mots if m in ("end", "until"))
    return ouvert - ferme, s.count("(") - s.count(")"), s.count("{") - s.count("}"), s.count("[") - s.count("]")


def traiter(nom_json, chemin, blocs):
    cible = os.path.join(RACINE, chemin)
    txt = open(cible, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    avant = equilibre(txt)
    sortie = []
    for i, (o, n) in enumerate(blocs):
        o, n = tabs(o), tabs(n)
        c = txt.count(o)
        if c != 1:
            print("  BLOC", i, "trouvé", c, "fois -> ARRÊT :", repr(o[:120]))
            return False
        txt = txt.replace(o, n)
        sortie.append({"old_string": o, "new_string": n})
    apres = equilibre(txt)
    os.makedirs(SORTIE, exist_ok=True)
    with open(os.path.join(SORTIE, nom_json + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(sortie, f, ensure_ascii=False, indent=1)
    os.makedirs(ESSAI, exist_ok=True)
    with open(os.path.join(ESSAI, os.path.basename(chemin)), "w", encoding="utf-8", newline="") as f:
        f.write(txt.replace("\n", "\r\n"))
    ok = avant == apres
    print("  %-28s %2d blocs  équilibre avant %s après %s %s" % (nom_json, len(blocs), avant, apres, "OK" if ok else "<<< DIFFÉRENT"))
    return ok


tout = True
tout &= traiter("LobbyCommun.lua", "src/ReplicatedStorage/LobbyCommun.lua", p_lobbycommun.BLOCS)
tout &= traiter("Economie.lua", "src/ServerScriptService/Economie.lua", p_economie.BLOCS)
for nom, (chemin, blocs) in p_autres.PATCHS.items():
    tout &= traiter(nom, chemin, blocs)
# mon module à moi (pas un patch) : équilibre seul
m = open(os.path.join(RACINE, "src/StarterPlayerScripts/ClientLobby/TitreVIP.lua"), encoding="utf-8").read()
print("  TitreVIP.lua (module)        équilibre", equilibre(m))
print("TOUT OK" if tout else "PROBLÈME")
