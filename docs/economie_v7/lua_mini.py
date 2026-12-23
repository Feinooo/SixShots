# -*- coding: utf-8 -*-
"""Petit lecteur de tables Luau (juste ce qu'il faut pour LobbyCommun.lua et passe_propose.lua). Aucune écriture."""
import re

JETON = re.compile(r"""\s+|--\[\[.*?\]\]|--[^\n]*|(?P<num>\d+\.?\d*(?:e-?\d+)?)|(?P<str>"(?:\\.|[^"\\])*")|(?P<nom>[A-Za-z_][\w.]*)|(?P<sym>\.\.\.|[{}()\[\]=,;:+\-*/#<>~.])""", re.S)


def jetons(txt):
    i, res = 0, []
    while i < len(txt):
        m = JETON.match(txt, i)
        if not m:
            raise ValueError("caractère inattendu : " + txt[i:i + 40])
        i = m.end()
        if m.lastgroup:
            res.append((m.lastgroup, m.group(m.lastgroup)))
    return res


class Lecteur:
    """env : nom -> valeur ou fonction Python (appelée avec la liste des arguments)."""

    def __init__(self, txt, env):
        self.j, self.i, self.env = jetons(txt), 0, env

    def voir(self):
        return self.j[self.i][1] if self.i < len(self.j) else None

    def prendre(self, attendu=None):
        t = self.j[self.i]
        if attendu and t[1] != attendu:
            raise ValueError(f"attendu {attendu}, trouvé {t}")
        self.i += 1
        return t

    def valeur(self):
        g, v = self.prendre()
        if g == "num":
            return float(v) if ("." in v or "e" in v) else int(v)
        if g == "str":
            return v[1:-1]
        if v == "-":
            return -self.valeur()
        if v == "{":
            return self.table()
        if g == "nom":
            if v in ("true", "false", "nil"):
                return {"true": True, "false": False, "nil": None}[v]
            if self.voir() == "(":
                self.prendre("(")
                args = []
                while self.voir() != ")":
                    args.append(self.valeur())
                    if self.voir() == ",":
                        self.prendre()
                self.prendre(")")
                return self.env[v](args) if v in self.env else (v, args)
            return self.env.get(v, v)
        raise ValueError(f"valeur inattendue {g} {v}")

    def table(self):
        """-> list si la table n'a pas de clés, sinon dict (la partie liste est sous la clé '#')."""
        liste, dico = [], {}
        while self.voir() != "}":
            g, v = self.j[self.i]
            if v == "[":
                self.prendre()
                cle = self.valeur()
                self.prendre("]")
                self.prendre("=")
                dico[cle] = self.valeur()
            elif g == "nom" and self.j[self.i + 1][1] == "=":
                self.prendre()
                self.prendre("=")
                dico[v] = self.valeur()
            else:
                liste.append(self.valeur())
            if self.voir() in (",", ";"):
                self.prendre()
        self.prendre("}")
        if dico and liste:
            dico["#"] = liste
        return dico if dico else liste


def lire(txt, debut, env):
    """Lit la valeur écrite juste après « debut » (ex. 'C.CAISSES = ')."""
    i = txt.index(debut) + len(debut)
    fin, prof = i, 0
    # coupe large : jusqu'à l'accolade qui ferme (en sautant chaînes et commentaires)
    for m in re.finditer(r'--\[\[.*?\]\]|--[^\n]*|"(?:\\.|[^"\\])*"|[{}]', txt[i:], re.S):
        if m.group() == "{":
            prof += 1
        elif m.group() == "}":
            prof -= 1
            if prof == 0:
                fin = i + m.end()
                break
    return Lecteur(txt[i:fin], env).valeur()


# aides du passe : P(pièces) O(objet) K(caisse, n)
def env_passe():
    return {
        "P": lambda a: {"t": "pieces", "n": a[0]},
        "O": lambda a: {"t": "objet", "id": a[0]},
        "K": lambda a: {"t": "caisse", "id": a[0], "n": a[1] if len(a) > 1 else 1},
    }


def entrees(a):
    r = []
    for x in a:
        r += x if isinstance(x, list) else [x]
    return r
