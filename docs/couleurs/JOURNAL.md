# Journal des couleurs à 10 Robux (pour reprendre)

Contrat : `CONTRAT_PALETTES.md`. Tout est dans `blender/couleurs/`.

## Comment c'est fabriqué
1. `sources.py` : où sont les 17 skins (lecture seule) et leurs pièces unies.
2. `extraire.py` (Blender en arrière-plan) : rejoue la géométrie du script d'origine (toutes ses écritures sont détournées), retrouve le matériau de
   chaque face du .fbx du jeu -> `_cache/<Base>.npz` (matériau, pièce, position, normale de chaque texel). Écart des centres : 0,000 mm partout.
3. `masques.py` (Blender) : occlusion et arêtes du vrai modèle -> `_cache/<Base>_ao.npz`.
4. `<Base>/palette_<Base>.py` (numpy, `outils_couleurs.py`) : repeint matière par matière -> `<id>_Couleur.png` + `fiche_<Base>.json`.
5. `rendre.py` (Blender, EEVEE) + `planche.py` -> `<Base>/planche.png`. Tout d'un coup : `bash blender/couleurs/faire.sh <Base>...`
6. `assembler.py` : fiches -> `docs/couleurs/palettes.json` + `PALETTES.md` + contrôles (noms, tailles, planchers, distances).
`_cache/` est jetable (ignoré par git) : `extraire.py -- <Base>...` puis `masques.py -- <Base>...` le refont en 5 minutes.

## État (2026-12-23)
- Outils faits, planche des 17 bases (`blender/couleurs/planche_bases.png`), 68 palettes sur papier (`palettes_papier.py`, premier jet).
- Les 17 skins sont peints et ont été regardés au moins deux fois sur le vrai modèle. Ce qui a été corrigé à chaque tour :

| Skin | Couleurs | Corrections après avoir vu la planche |
|---|---|---|
| Kraken | Abyss, Coral, Shipwreck, Pearl | laitons éclaircis, Abyss plus lumineux |
| Astral | Jupiter, Lunar, Aurora, Zodiac | cratères plus grands, crosses de Jupiter (ardoise) et Lunar (lavande) changées : trop proches de Mammoth et Whiteout |
| Obsidian | Sulfur, Geode, Malachite, Ashfall | Sulfur faisait camouflage (soufre dessus, roche dessous) ; crosses bleue, pierre et terre cuite au lieu de gris et violet |
| Seraph | Cameo, Mosaic, Eden, Fallen | rien de gros |
| Specter | Sandstorm, Whiteout, Thermal, Ranger | rien de gros |
| Plasma | Reactor, Bakelite, Bubblegum, Voltage | éclairs de Voltage redessinés, marbrure plus douce |
| Kitsune | Willow, Lantern, Matcha, Maple | Willow : motif plus aéré, crosse blanche ; Lantern : lacet doré |
| Titan | Rescue, Mecha, Locomotive, Big Rig | flammes pixelisées remplacées par un dégradé ; crosse de Mecha rouge |
| Nova | Rocket, Retro, Prism, Black Hole | flammes plus longues |
| Frostwyrm | Orca, Sunrise, Mammoth, Viking | « Permafrost » supprimé (90 % des couleurs de la base) et remplacé par Orca (tout ce qui regarde le tireur est noir) ; Viking sans or (trop proche de Reckoning) |
| Gaia | Grove, Amber, Lagoon, Orchid | fil du bois refait (il suit la crosse), mousse posée par le haut, Amber plus clair |
| Water Gun | Lemonade, Watermelon, Slime, Lava | Lava : taches remplacées par une croûte craquelée |
| Requiem | Boneyard, Vampire, Banshee, Candlelit | marbre plus fin, or moins sale, bronze et crosse de Boneyard verdis |
| Dawnlotus | Moonrise, Marigold, Nile, Hibiscus | Moonrise en lilas (trop proche de Kitsune Willow en bleu) |
| Reckoning | Grace, Liberty, Wrath, Imperial | cuir de Wrath éclairci |
| Wyrmfire | Jade, Thunder, Albino, Hoard | éclairs, rubis plus nombreux ; Thunder : cuir gris nuage (en bleu nuit il se confondait avec Frostwyrm) |
| Hollyquill | Silent Night, Gingerbread, Sugarplum, First Snow | dos de crosse décorés, nacre et filigrane renforcés, lames du couteau plus colorées |

## Reprendre
`bash blender/couleurs/faire.sh <Base>...` puis `python -I assembler.py` (contrôles + `palettes.json` + `PALETTES.md`) puis `python -I planche.py generale`.

## Contrôles passés (`assembler.py`)
Au passage des 17 premiers skins : 68 couleurs, noms uniques et absents du jeu, PNG 1024 x 1024 sans alpha, planchers de clarté (métal 84/255, reste 42/255), clarté des effets
à 0,20 au plus de la base (OKLab), pastilles d'une même gamme écartées de 0,13 au moins, 6 skins avec une carte métal, aucune simple rotation de teinte.
Le script liste aussi les paires de rendus les plus proches dans tout le jeu : c'est ce qui a fait changer Permafrost, Moonrise, Thunder, Viking et Jupiter.
Gardés comme la base : `Eclat_Verre` (Water Gun) et `Pupille_` (Reckoning).

## À savoir pour l'intégration
- `unis` : un nom finissant par `_` est un préfixe, `*_Lueur` veut dire « toutes les pièces qui finissent par _Lueur » ; les autres noms sont exacts.
- `sommets` (Water Gun) : pour chaque couleur de sommet de l'eau, sa clarté (0 à 1) relue sur la rampe `[position, [r, g, b]]`.
- `couteau` (Hollyquill) : teintes et texture du couteau de la même couleur.
- Rendus faits dans Blender (EEVEE), pas dans Roblox : à revoir dans Studio, surtout les couleurs très claires et l'or de Hoard.

## Mosquito (18e skin, 4 couleurs : 72 en tout)
- Zones : géométrie de `build_mosquito.py` rejouée en mémoire (`MQ_ETAPES=zones`, aucune écriture chez lui) ; 13 617 faces retrouvées, écart 0,000 mm.
- Trois repères suivent l'anatomie : segments de l'abdomen (crosse), anneaux de la trompe (canon), plaques du thorax (dos). Les motifs s'y calent.
- **Scarab** (scarabée bijou irisé), **Wasp** (guêpe), **Dragonfly** (libellule), **Rosy Moth** (papillon rose et jaune). Aucune carte métal à eux.
- Critique : Scarab trop arc-en-ciel (le vert domine), pontet et chien en cuivre au lieu de rouge plastique ; Wasp : le bord des plaques est noir,
  sinon la lumière orange (les kills) se perdait dans le jaune, bandes en biais sous le barillet ; Rosy Moth : taches carrées remplacées par un fondu poudré.
- Planche à 3 rangs : vue du jeu (thorax tout allumé), profil (2 bandes allumées sur 5, les autres éteintes), ailes ouvertes à 75° en plein feu.
- **Ailes** : les 8 pièces portent un dégradé fumé -> grenat en couleurs de sommet (moyenne 132, 69, 107), que Roblox multiplie par la couleur de la pièce.
  Les teintes `Membrane_` et `Nervure_` sont donc prévues pour `Mosquito/Ailes_Neutres.fbx` (`ailes_neutres.py`) : mêmes maillages, mêmes places
  (écart 0,00003 mm), dégradé en gris clair. Les planches montrent ce résultat-là. Sur les ailes d'origine, elles sortiraient sombres et violacées.
- `lumieres` = { eteint, allume, plein_feu, second } ; `unis` donne la couleur « allumé » pour `Lueur_Thorax_`, `Lueur_Trompe_`, `Barillet_Serum_`.

## État final
72 couleurs, 0 alerte. Le plancher anti-noir corrigé en fin de travail a retouché quelques texels très sombres de 22 textures (toutes relues) et
Thunder, Orca, Moonrise et Slime ont été refaites : toute carte envoyée avant 01 h 22 le 2026-12-23 est à renvoyer.
Liste : Wyrmfire_Thunder, Frostwyrm_Orca, Dawnlotus_Moonrise, WaterGun_Slime (refaites) ; Astral_Lunar, Gaia_Grove, Hollyquill_Gingerbread_Couteau,
Hollyquill_SilentNight_Couteau, Kitsune_Lantern, Kitsune_Maple, Kitsune_Matcha, Nova_BlackHole, Plasma_Bakelite, Reckoning_Wrath, Requiem (les 4),
Seraph_Fallen, Seraph_Mosaic, Specter_Ranger, Specter_Sandstorm, Specter_Thermal, Titan_Locomotive, Titan_Mecha, Titan_Rescue (retouche invisible à l'oeil).
