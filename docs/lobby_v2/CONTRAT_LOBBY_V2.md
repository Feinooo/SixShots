# Contrat : le LOBBY v2, plus petit, façon Arène (monde 3D, Blender) — 2026-12-12

Le lobby où l'on marche existe (v1 : `blender/lobby/monde/`, 160 x 160 studs, livré le 2026-12-11). Le user le veut
**plus petit, serré, façon lobby d'« Arène des revolvers »** (le jeu Roblox qui nous inspire) : un lieu compact où
tous les joueurs se croisent, avec une **place centrale ronde** (l'apparition). On voit presque tout depuis
l'apparition, on arrive partout en quelques pas. Tu construis le nouveau monde dans Blender et tu livres le FBX + les
données, avec la même chaîne que la v1. Le pilote (Opus) l'installe dans Studio, y pose les enseignes, écrans,
tableaux, invites, caisses 3D, et teste.

## 1. Lis d'abord
- `docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE : 6 agents dans le même Blender ; ta scène = `LV2_Lobby`).
- La référence : `C:\Users\User\Documents\SixShots_fichiers_prives\references_arene\lobby_arene_27.3s.png`, `28.3s`,
  `29.6s` (leur lobby). Ce qu'on y voit : un lieu compact ; **une grande plateforme ronde centrale** (anneaux bleus et
  rouges) où tout le monde se retrouve ; **de grands écrans autour, en hauteur**, qui mettent en avant les bundles ;
  très clair, très saturé, cartoon. **S'inspirer, ne pas copier** : leur style (couleurs, lisibilité, sensation de
  « hall » compact), jamais le plan exact de leur bâtiment, leurs images ou leurs logos.
- La v1 : `blender/lobby/monde/` (lobby.py, lobby_textures.py, lobby_rendus.py, lobby_verifs.py,
  lobby_installer_gen.py, lobby_donnees.json, COMPTE_RENDU.md, rendus/). **Reprends sa chaîne et ses outils** (repère,
  textures GRIDLOCK teintées, installeur, vérifications), change le plan et l'ambiance.
- `docs/lobby/CONTRAT_LOBBY_MONDE.md` (contrat v1 : marqueurs, chaîne, budget) et `docs/maps_finales/CONTRAT_MAPS.md`.
- La DA de nos maps (le lobby doit rester le MÊME jeu) : GRIDLOCK / VERTEX (sol blanc-bleu quadrillé, enceinte
  lavande, bleu 62,130,255, orange 255,121,38, arêtes vives, lumière très claire et plate) et SNOWGLOBE (Noël).

## 2. Ce que le lobby v2 doit être
- **Taille** : sol jouable d'environ **90 à 110 studs** de diamètre / de côté (v1 : 160). Tout ce qui compte à
  **moins de ~40 studs** de l'apparition et visible depuis elle. Enceinte pleine (on ne tombe pas), pas de trou, pas de
  coin où l'on reste coincé, rampes <= 35°, marches <= 1 stud.
- **Place centrale** : grande plateforme ronde (Ø ~26-32 studs, légèrement surélevée, bord en pente douce ou 1 marche)
  à anneaux de couleur (nos couleurs : bleu 62,130,255 + orange 255,121,38 + blanc ; un motif original — barillet,
  étoile de shérif... — pas leurs anneaux bleu/rouge). Les 12 apparitions dessus.
- **Autour de la place, en cercle, face à elle** (toutes les zones de la v1 restent, mais rapprochées) :
  | Zone | Texte (écrit par le pilote) | Ce qu'il y a |
  |---|---|---|
  | `Jouer` | PLAY | grand portail orange bien en face de l'apparition (on entre dedans pour jouer) |
  | `Classe` | RANKED | 2e portail juste à côté, violet profond + or, plus prestigieux ; il est FERMÉ pour l'instant (le pilote affiche un compte à rebours « OPENS IN 10 DAYS ») : prévois une grille/porte fermée ou un rideau lumineux au seuil, et une grande enseigne |
  | `Caisses` | CRATES | les **5 socles de présentation** des caisses (en arc, face à la place), le socle `_Noel` au centre, plus haut et spécial (neige, guirlande, sapin : c'est l'événement), quelques caisses de décor |
  | `Passe` | BATTLE PASS | grand écran + **un socle vitrine pour le revolver WYRMFIRE** (dragon, récompense finale du passe premium : le pilote pose le vrai modèle dessus, qui tourne) |
  | `Inventaire` | INVENTORY | petite armurerie (râtelier, présentoir de l'arme équipée) |
  | `Boutique` | SHOP | comptoir |
  | `Recompenses` | DAILY REWARDS | kiosque à cadeaux |
  | `Classements` | LEADERBOARDS | **5 tableaux portrait** (le pilote y affiche des TOP 100 qui défilent) |
  | `Reglages` | SETTINGS | petite borne |
  | `Titre` | SIXSHOT REVOLVERS | grand titre visible de l'apparition |
- **Grands écrans en hauteur** (comme chez eux), au-dessus des zones, tournés vers la place : au moins 3 :
  `Ecran_Noel` (la CHRISTMAS CRATE / le bundle HOLLYQUILL), `Ecran_Passe` (le Wyrmfire du passe premium),
  `Ecran_Classe` (le compte à rebours du classé). 16:9, environ 20 x 11,25 studs, bord épais coloré, légèrement
  inclinés vers le bas. Le pilote les remplit (SurfaceGui).
- **Ambiance** : clair, saturé, cartoon, propre. Une sensation de « hall d'arène » compact (murs/gradins/arches
  autour, grands écrans), mais le ciel reste visible (même lumière que les maps). Peu de détails, bien choisis.
  Pas sombre, pas chargé. Doit être beau depuis la place (c'est la vitrine du jeu) ET sur mobile (sobre).

## 3. Marqueurs (mêmes noms que la v1 : le code existant s'en sert ; + les nouveaux)
Tous dans `lobby_donnees.json` (repère du jeu : origine = centre du sol, Y = haut, studs) ET dans le FBX (petites
pièces invisibles), avec les mêmes conventions que la v1 :
- `Marqueur_Spawn_1..12` (+ `regard`), `Marqueur_Zone_<Zone>` (une par zone sauf Titre), `Portail_Jouer`,
  `Portail_Classe` (le volume du seuil : entrer dedans = rejoindre), `Enseigne_<Zone>` (une par zone + Titre : centre,
  taille, normale avant), `Tableau_Classe`, `Tableau_Kills`, `Tableau_Serie`, `Tableau_Victoires`,
  `Tableau_SuiteVictoires` (portrait ~10 x 16), `Tableau_Passe` (paysage), `Socle_Caisse_Starter/_Outlaw/_Bounty/
  _Vault/_Noel` (dessus du socle + regard ; caisses de ~4,5 x 3,3 x 3,6, Noël jusqu'à 5 x 4,8 x 4), `Deco_Caisse_1..N`
  (N = 6 à 14, position, rotation Y, type conseillé), `Presentoir_Arme`.
- **Nouveaux** : `Ecran_Noel`, `Ecran_Passe`, `Ecran_Classe` (centre, taille, normale avant ; panneau plat visible
  dans le FBX), `Socle_Wyrmfire` (point au-dessus du socle où le pilote pose le revolver, à hauteur d'yeux + regard).
- Garde l'attribut « Secteur = Noel » (installeur) sur le décor de Noël, pour tout retirer après les fêtes.

## 4. Chaîne et livrables (dans `blender/lobby/monde_v2/`, et NULLE PART ailleurs)
- `lobby_v2.py` (+ textures si besoin) : construit la scène `LV2_Lobby` (collection `LV2_Lobby`) EN DIRECT dans le
  Blender du user (étapes courtes, voir les règles), et en headless pour exporter `Map_Lobby_v2.fbx` +
  `lobby_donnees.json`. `lobby_installer_gen.py` -> `lobby_installer.lua` (comme la v1 : range tout dans
  `ServerStorage.MapLobby_v2` avec `Visuel` / `Collisions` / `Marqueurs` ; le pilote le renommera).
- Textures : réutilise celles de la v1 / GRIDLOCK déjà en ligne (aucun envoi). Si tu fabriques une nouvelle
  texture, mets-la dans ton dossier et dis-le (le pilote l'enverra).
- `rendus/` : `plan.png` (dessus, zones nommées, cercle de 40 studs autour de l'apparition), `aerien.png`,
  `oeil_apparition.png` (caméra à 5 studs du sol, FOV 70, regard des apparitions : on doit comprendre où aller) + 3 vues
  à hauteur d'yeux, `comparaison_arene.png` (ton `oeil_apparition` à côté de `lobby_arene_28.3s.png`). Panneaux de
  texte provisoires dans les rendus SEULEMENT.
- `verifs.txt` (chevauchements 0, passages < 4 studs 0, apparitions libres, zones atteignables, triangles, MeshParts,
  collisions) et `COMPTE_RENDU.md` (20 lignes max).
- Budget : <= 60 MeshParts, aucune pièce > 15 000 triangles, <= 90 000 triangles en tout, <= 220 collisions.

## 5. Qualité
- Au moins 3 tours d'auto-critique sur `oeil_apparition.png`, `aerien.png` et `comparaison_arene.png` : est-ce
  compact et lisible comme chez eux ? même sensation (place ronde, écrans en hauteur, clair et saturé) ? même DA que
  nos maps ? un enfant comprend-il où aller ? rien de chargé ni de sombre ? les écrans et les socles se voient-ils de
  la place ?
- N'écris QUE dans ton dossier. Lecture libre du dépôt. Pas de Studio, pas d'upload, pas de git. Rien d'un autre jeu,
  pas de texte ni de logo dans les textures.
