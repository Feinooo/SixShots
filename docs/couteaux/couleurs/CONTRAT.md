# Couleurs des couteaux : le contrat

`palettes_couteaux.json` suit le format de `docs/couleurs/palettes.json` (voir `docs/couleurs/CONTRAT_PALETTES.md`). Une entrée par couleur, fabriquée par
`blender/couteaux/couleurs/assembler.py` à partir de `fiches.py` et des cartes : on ne la retouche pas à la main.

## Champs repris tels quels

`id` (`Monarch_Morpho`...), `base` (`Monarch`, `BigCatch`, `LastTrain` ; le jeu ajoute son « K_ »), `nom`, `court`, `idee`, `pastille`, `corps`, `crosse`, `detail`,
`accent`, `effets` { `principal`, `clair`, `sombre`, `second` }. Toutes les teintes sont en RVB 0..255.

Pour un couteau : `corps` = la grande zone (ailes, dos du poisson, châssis), `crosse` = la deuxième zone, `detail` = les ferrures, `accent` = la teinte de la lueur.

## Champs ajoutés

- `couteau.textures` : `couleur` toujours, `metal` seulement si la matière change (6 couleurs sur 12). Chemins depuis la racine du dépôt, PNG RVB 1024 x 1024.
  Ce qui manque = la carte de la base (métal, rugosité, normale, émissif). Aucune couleur n'a de rugosité, de normale ni de masque émissif à elle.
- `textures` (à la racine de l'entrée) : copie de `couteau.textures`, parce que `blender/couleurs/vers_luau.py` lit ce champ.
- `couteau.unis` : { nom de pièce : { `couleur`, `transparence`?, `materiau`? } }, pour une pièce sans carte. Absent s'il n'y en a pas (le foyer du LAST TRAIN est
  piloté par `lumieres`).
- `couteau.emissif` : la SurfaceAppearance reçoit `EmissiveTint` = `teinte` et `EmissiveStrength` = `force`, avec le masque de la BASE.
  - `defaut` : toutes les pièces ; `pieces` : celles qui ont leur propre réglage.
  - WINGBEAT : les ailes suivent `defaut`, l'intérieur des manches (`Corps_JadeA`, `Corps_JadeB`) a sa teinte.
  - LAST TRAIN : `Corps_Chassis` seulement, `teinte` seule, SANS `force` : AnimsLastTrain la fait monter avec la série.
  - BIG CATCH : rien, ce couteau n'a pas de lueur.
  - Attention : dans Roblox, la lueur est MULTIPLIÉE par la carte de couleur. La teinte écrite ici n'est donc pas la couleur vue (une teinte claire garde celle de l'émail).
- `lumieres` (LAST TRAIN seulement) : des rôles à part entière pour `ANCRES`.
  - `eteint`, `allume`, `plein_feu` : le foyer à 0, 3 et 5 kills. Les paliers 1, 2 et 4 sont calculés par `CouleursSkins.teinte` entre ces trois teintes.
  - `vapeur` : les bouffées du couteau ; `fumee` : les ronds de vapeur du finisher ; `volume` : la masse sombre du train du finisher.
  - Ces trois derniers sont des rôles libres : `CouleursSkins.teinte` cherche tout rôle inconnu dans `p.lumieres`, et `vers_luau.py` y recopie toutes les clés.
    Les gris (vapeur) ne sont traduits que parce que leur repère est EXACT : si le module change ce gris, il faut changer l'ancre.

## Repères des effets

`ANCRES.lua` (fabriqué par `ancres.py`), à coller dans la table ANCRES de `CouleursSkins.lua`. `teintes.py` applique la même formule que le jeu à chaque `Color3` des
modules et dessine le résultat. Après tout changement de teinte dans un module d'effets : relire `ancres.py`, relancer `teintes.py`.

Règle du finisher (jugée en jeu) : jamais de rouge vif translucide, de poudre ni de trait rouge SUR la victime.

## Relancer

`python -I -B <Couteau>/peindre.py [couleurs]`, puis `rendre.py`, `planche.py`, `icones.py`, `assembler.py`, `ancres.py`, `teintes.py` (détails dans
`docs/couteaux/JOURNAL_COULEURS.md`). `<Couteau>/peindre.py verif` : la palette « base » doit redonner les cartes d'origine, à 1/255 près.
