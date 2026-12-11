# Camos des caisses du RGX : enfin leur propre apparence (2026-12-11)

Problème : la SurfaceAppearance sombre du RGX recouvrait la couleur des pièces, donc Tan, Arctic, Carbon, Heritage,
Gold, Cyber et Void avaient tous l'aspect de Stock en jeu. Chacun a maintenant ses cartes PBR (chaîne des skins
simples : `commun_skin.py`, atlas 1024 du RGX). **Stock ne change pas.** Pas de finisher, de profil, de sons ni de
couteau (pas de carte `_Lame_`) : seule l'apparence du Sheriff change.

Planche de comparaison (vue jeu, map claire en haut / map sombre en bas) : `planche_camos_caisses.png`.
Lecture de la planche : les 8 se reconnaissent au premier coup d'œil (vert / sable+ambre / blanc+bleu / noir+rouge /
acier+or / or / circuits cyan / cosmos violet) et la rareté monte bien ; en vignette le sergé de Carbon et le rinceau
de Heritage ne se voient pas (ils sont pour la vue de près et les vitrines).

Dans chaque dossier `<Id>/` : `skin_<id>.py`, les cartes `<Id>_Couleur/Metal/Rugosite/Normale.png` (+ `_Emissif`
pour Cyber et Void), `fiche.json`, `ligne_skins.lua`, `entree_installer.lua`, `rendus/` (vue_jeu, vue_jeu_sombre,
leurs zooms, vitrine_hero/profil/detail, `variantes/` = essais de néons et de verre écartés), et pour les motifs un
`motif_<id>.py` qui fabrique la tuile `motif/*.png` (relancé tout seul si elle manque).
Relancer un camo : `blender -b --factory-startup -P <dossier>/skin_<id>.py` ; options après `--` : `rapide` (pas de
vitrine), `sans_bake` (garde les cartes), `variantes`.

## Tan « Desert Tan » (UNCOMMON)
- Idée : arme de désert propre, céramique couleur sable mat sur acier phosphaté gris, crosse caoutchouc coyote.
- Sable (204,174,126) un peu marbré, usure légère sur les arêtes (acier qui ressort), laiton terni sur la visserie.
- **Ajoute `accent` ambre (232,146,44)** : sans accent les néons restaient vert RGX, qui jurait avec le sable.
- Corrigé : liseré d'usure trop blanc (v1). Discutable : le phosphaté prend un reflet bleu-gris sous le ciel du jeu.

## Arctic (UNCOMMON)
- Idée : matériel polaire, céramique blanc cassé froid (222,227,234, pas de blanc pur), alu anodisé bleu, nickel.
- Crosse graphite à nervures fines ; néons bleu polaire (100,170,235) ; verre gris clair froid.
- Distinct de Frostbite (pas de givre ni de cristaux, surfaces lisses « matériel »).
- Discutable : sur SNOWGLOBE le blanc peut se fondre dans la neige (il ne crame pas : rugosité 0,40-0,48).

## Carbon (RARE)
- Idée : vraie fibre de carbone vernie, sergé 2/2 (mèches de 5 mm, `motif_carbon.py`) + alu anodisé rouge.
- Chaîne et trame de deux gris différents pour que le tissage se lise ; carbone forgé sur la crosse ; titane.
- Accent (255,60,60) gardé à l'identique ; verre fumé un peu rougi.
- Corrigé : v1 sergé invisible (contraste des mèches relevé). Discutable : de loin on lit surtout « gris + rouge » ;
  l'accent dépasse 235 (risque de rouge brûlé) : variante `neon_rouge_sur` (232,40,48) proposée.

## Heritage (RARE)
- Idée : revolver de collection, carcasse en acier jaspé (trempe en marbrures bleu / violet / paille sur gris),
  carénages et barillet en acier bronzé bleu nuit avec un **rinceau gravé incrusté d'or** (`motif_heritage.py`).
- Crosse en noyer veiné et quadrillé, détails or (214,178,98), néons éteints en or (`neonMat = "Metal"`).
- Corrigé : v1-v2 bleui trop clair / miroir sur map claire, jaspé en taches jaunes de camouflage -> plus sombre,
  plus sourd, rugosité 0,26-0,34. Discutable : en vitrine (studio) le jaspé reste un peu « camouflage » ;
  le rinceau ne se lit que de près (densité de l'atlas 0,88 px/mm).

## Gold (EPIC)
- Idée : or jaune poli guilloché (perlage en pastilles, `motif_gold.py`) sur les flancs, or lisse ailleurs.
- Or pâle sur les détails, or rose sur la visserie, crosse laquée noire avec treillis d'or ; verre fumé doré.
- **Néons éteints, incrustés d'or pâle** (`neonMat = "Metal"`, `accent` 232,196,118 pour le compteur) : allumés,
  ils éclairaient l'intérieur doré en orange « en feu », trop proche d'Obsidian / Wyrmfire (voir `variantes/`).
- Corrigé : perlage v1-v2 en damier jaune / orange -> adouci. Discutable : en FPS le perlage se lit en stries.

## Cyber (EPIC)
- Idée : carcasse bleu nuit avec un vrai circuit imprimé (pistes, coudes à 45°, pastilles, `motif_cyber.py`)
  dont les pistes **brillent** (carte émissive, teinte 0,200,235, force 1,35) ; chrome, bobines du canon cyan.
- Crosse caoutchouc moletée ; accent (0,225,255) gardé à l'identique ; verre fumé bleu-vert.
- Corrigé : v1 trop de cyan et bruité ; force 1,6 -> 1,35 (pistes du dessus qui viraient au blanc).
- Discutable : l'accent dépasse 235 (variante `neon_cyan_sur` 0,196,232 proposée).

## Void (LEGENDARY)
- Idée : un morceau de cosmos, nébuleuse violet profond qui glisse vers le magenta et le bleu, ~90 étoiles qui
  **brillent** (3 grosses avec aigrettes), cœur des nuées lumineux (carte émissive, teinte 200,150,255, force 2,2).
- Détails en chrome violet irisé aux arêtes lumineuses, crosse « vide » presque noire semée d'étoiles.
- Accent (190,110,255) gardé à l'identique ; verre violet.
- Corrigé : v1-v3 « marbre violet à pois » -> nuées plus grandes et plus contrastées, zones magenta / bleues,
  vernis satiné (0,27-0,33). Discutable : accent > 235 (variante `neon_violet_sur` 176,92,235).

## À faire pour installer (je n'ai rien touché hors de ces dossiers)
1. Coller chaque `ligne_skins.lua` à la place de la ligne du camo dans `SKINS` (ArenaServer) : elle est identique
   à l'ancienne + `textures` (+ `accent`, `neonMat`, `verre`, `transVerre` selon le camo).
2. Ajouter chaque `entree_installer.lua` dans `CARTES` de `installer_skins_sa.lua` (le pilote envoie les PNG et
   remplace les `__ID_<ID>_...__`). Tant que `SkinsSA.<Id>` manque, le serveur garde les textures de base.
3. À vérifier en jeu : si `EmissiveTint` multiplie la carte couleur (la doc ne le dit pas), Cyber et Void restent
   justes (leurs zones émissives ont déjà la teinte en couleur de base) ; le bloom sur les étoiles de Void.
4. La planche est faite par un script de mon brouillon (rendu du Stock avec ses textures `blender/rgx/textures`).
