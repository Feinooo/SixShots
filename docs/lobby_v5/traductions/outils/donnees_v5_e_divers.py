# -*- coding: utf-8 -*-
"""LOBBY v5 (2026-12-18) : petits trous trouvés au balayage final (VIP seul, ligne « en plus » de la carte PREMIUM PASS)."""
from kit_donnees import K

DIVERS = "divers_v5"
ORDRE_GROUPES = [DIVERS]
TITRES_GROUPES = {DIVERS: "divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)"}

NOUVEAUX = [
    K(DIVERS, "VIP",
      "ClientLobby/BoutiquePages:263,1029,1119 + Boutique:66,523 + LobbyBoutique3D:196,341 + TitreVIP:109 + LobbyCommun:567,684 : onglet VIP, titre, bouton, tableau 3D, titre doré au-dessus du pseudo",
      8, note="même mot dans toutes les langues (entrée gardée pour que l'audit des langues ne le signale pas)", same="VIP"),
    K(DIVERS, "+ {#1} knives and {#2} coins!",
      "ClientLobby/Boutique:970 ligne « en plus » de la carte PREMIUM PASS quand la piste premium donne des couteaux ({#1} = nombre de couteaux, {#2} = pièces)",
      40, note="le texte anglais écrit toujours « knives » (même pour 1) ; une seule ligne, TextScaled", tr="""
fr=+ {#1} couteaux et {#2} pièces !
es=+ {#1} cuchillos y {#2} monedas
pt=+ {#1} facas e {#2} moedas!
de=+ {#1} Messer und {#2} Münzen!
it=+ {#1} coltelli e {#2} monete!
pl=+ {#1} noży i {#2} monet!
tr=+ {#1} bıçak ve {#2} altın!
ru=+ {#1} ножей и {#2} монет!
id=+ {#1} pisau dan {#2} koin!
vi=+ {#1} dao và {#2} xu!
th=+ มีด {#1} เล่ม และ {#2} เหรียญ!
ja=+ ナイフ{#1}本とコイン{#2}枚！
ko=+ 칼 {#1}개와 코인 {#2}개!
zh-cn=+ {#1} 把刀和 {#2} 枚金币！
zh-tw=+ {#1} 把刀和 {#2} 枚金幣！"""),
]
