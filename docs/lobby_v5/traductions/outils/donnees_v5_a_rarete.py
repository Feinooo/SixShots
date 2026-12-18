# -*- coding: utf-8 -*-
"""LOBBY v5 (2026-12-13) : marque de l'hiver WINTER 2026 (remplace NOËL pour les exemplaires numérotés). COMMON n'est plus ici : déjà dans les 15 dictionnaires (commit 12d1762)."""
from kit_donnees import K

RARETE = "rarete"
ORDRE_GROUPES = [RARETE]
TITRES_GROUPES = {RARETE: "marque WINTER 2026 des exemplaires numérotés (garde aussi l'ancienne clé CHRISTMAS 2026)"}

NOUVEAUX = [
    # COMMON : déjà dans les 15 dictionnaires (commit 12d1762) mais pas dans textes_source.lua -> entrée « source seulement »
    K(RARETE, "COMMON",
      "ClientLobby/BoutiquePages:645 ligne COMMON du tableau des chances (fiche DETAILS de la luck) ; nom de rareté partout où il s'affiche (LobbyCommun:54 C.RARETES)",
      16, sauf=("fr", "es", "pt", "de", "it", "pl", "tr", "ru", "id", "vi", "th", "ja", "ko", "zh-cn", "zh-tw"), note="nom de rareté : même série que UNCOMMON / RARE / EPIC / LEGENDARY / MYTHIC ; peut aussi être suivi de « x3 » (voir « {1}  x{#2} »)", tr=""),
    K(RARETE, "WINTER 2026",
      "LobbyCommun:281 C.NOEL.MARQUE ; ClientLobby/Boutique:1176 pastille sur la carte HOLLYQUILL ; BoutiquePages:1000 pastille de la bannière ; Caisses:1180 étiquette de la fiche de la Christmas Crate",
      18, note="pastille / étiquette courte (remplace « CHRISTMAS 2026 », qui reste dans les dictionnaires) ; WINTER = hiver", tr="""
fr=HIVER 2026
es=INVIERNO 2026
pt=INVERNO 2026
de=WINTER 2026
it=INVERNO 2026
pl=ZIMA 2026
tr=KIŞ 2026
ru=ЗИМА 2026
id=MUSIM DINGIN 2026
vi=MÙA ĐÔNG 2026
th=ฤดูหนาว 2026
ja=冬 2026
ko=겨울 2026
zh-cn=2026 冬季
zh-tw=2026 冬季"""),
    K(RARETE, "WINTER 2026  #{1} / {2}",
      "LobbyCommun:661 C.texteExemplaire (exemplaire numéroté, ex. « WINTER 2026  #37 / 100 ») : inventaire, vitrine, gain, boutique",
      30, note="deux espaces avant le #, comme dans « CHRISTMAS 2026  #{1} / {2} » (clé gardée)", tr="""
fr=HIVER 2026  #{1} / {2}
es=INVIERNO 2026  #{1} / {2}
pt=INVERNO 2026  #{1} / {2}
de=WINTER 2026  #{1} / {2}
it=INVERNO 2026  #{1} / {2}
pl=ZIMA 2026  #{1} / {2}
tr=KIŞ 2026  #{1} / {2}
ru=ЗИМА 2026  #{1} / {2}
id=MUSIM DINGIN 2026  #{1} / {2}
vi=MÙA ĐÔNG 2026  #{1} / {2}
th=ฤดูหนาว 2026  #{1} / {2}
ja=冬 2026  #{1} / {2}
ko=겨울 2026  #{1} / {2}
zh-cn=2026 冬季  #{1} / {2}
zh-tw=2026 冬季  #{1} / {2}"""),
]
