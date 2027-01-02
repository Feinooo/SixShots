# JOURNAL : les 4 couleurs à 10 Robux du QUICKDRAW (2027-01-02)

Dossier : `blender/skins_v2/quickdraw_couleurs/` (rien d'autre n'est touché). Base : `blender/couteaux/quickdraw/` (lu seulement).

## OÙ J'EN SUIS : LIVRÉ
- [x] Lectures (consignes, leçons, DA, journaux, contrat des couleurs, scripts, CouleursSkins, vers_luau.py)
- [x] `peindre.py` (4 palettes) + `rendre.py` + `planche.py`
- [x] 4 tours d'autocritique sur images
- [x] Couleur / Metal / Rugosite 2048, icônes 1024, `palettes.json`, `ANCRES.lua`, `planche.png`

Relancer : `python -I -B peindre.py [Noms]` (1 à 2 min par couleur), puis
`bash .../blender/bundles/lancer_blender.sh <dossier>/rendre.py -- Outlaw GoldRush Copperhead DesertRose vues=taille_soleil,taille_ombre,taille_gridlock,gros_soleil,hero,icone sortie=<dossier des rendus>`
(reprend tout seul : une image plus récente que sa carte de couleur n'est pas refaite), `python -I -B palettes.py`,
`python -I -B planche.py <dossier des rendus>`.

## Les tours (images)
1. Outlaw : noir délavé en gris, rouge rosé. Gold Rush : tout ambre, reflets en taches sur la lame. Copperhead : fouillis turquoise. Desert Rose : tout rose.
2. Noir plus noir, gorge noire ; noyer sombre et dégradé d'or continu ; écailles plus grandes ; ciel rose au-dessus de la tige, sable dessous.
3. Nez rouge mat, noyer plus veiné, liserés de laiton ; cuivre calmé, patine en plaques rares ; Desert Rose en paysage (ciel profond, dune, mesa), gorge d'or rose.
4. Cuivre plus satiné (le champ poinçonné scintillait), Desert Rose plus contrasté (nez et mesa terre cuite) ; Outlaw : la bande rouge en travers
   de la gravure retirée (elle se lisait comme un défaut, avec une croix sur le dessus).

## Reste moins réussi / pas vérifié
- Copperhead chargé au soleil en taille de jeu (rinceau turquoise sur cuivre clair) ; Desert Rose le moins contrasté des quatre.
- À l'ombre, tous sont sombres (comme la base).
- Rugosité : pas comparée avec celle de la base (elle est livrée et `rassembler_couleurs.py` la prend).
- Icônes rendues en EEVEE (l'originale est en Cycles, trop long avec le PC chargé) : même caméra et même ciel, très proches ; `moteur=cycles` pour Cycles.
- Rien d'essayé dans Roblox.

## Constats
- `AnimsQuickdraw.lua` ne contient AUCUN Color3 (ni traînée, ni lueur, ni finisher) : rien à recolorer en jeu, ancres vides.
- Le pilote a déjà branché ce dossier : `docs/skins_v2/outils/rassembler_couleurs.py` le lit (id « K_Quickdraw_<Nom> »), et
  `vers_luau.py` connaît la base `K_Quickdraw`. Après tout repeint : relancer `rassembler_couleurs.py` et renvoyer les textures.
- La couleur « Outlaw » porte le même mot que la caisse « OUTLAW CRATE » du lobby : risque de confusion, au choix du user.
