# Contrat : le LOBBY v4 (monde 3D dans Blender + marqueurs) — 2026-12-12, nuit

Lis d'abord `docs/lobby_v4/COMMUN.md`, puis `docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), puis la v3 :
`docs/lobby_v3/CONTRAT_LOBBY_V3.md` et `blender/lobby/monde_v3/` (lobby_v3.py, lobby_donnees.json,
lobby_installer_gen.py, COMPTE_RENDU.md, verifs.txt, rendus/). Captures du lobby v3 EN JEU :
`C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v3\` (lobby_v3_apparition.jpg, _portail_match_en_cours,
_toit_ouvrant, _vitrine_inventaire). Références d'Arène : `...\references_arene\lobby_arene_*.png`.
Skill de rendu : `C:\Users\User\.claude\skills\blender-armes\SKILL.md`.

Ce contrat est lu par DEUX agents : l'agent **LOBBY 3D** (toi, Blender) et l'agent **MONDE** (code client, 2e vague,
il lit §3 pour savoir quels marqueurs et quelles pièces existent). Les noms du §3 sont un engagement.

## 1. Ce que veut le user (mot pour mot)
> « J'aimerais que tu améliores encore le lobby en te basant sur ce que tu as déjà fait : tous les détails, le design,
> etc. Faire une amélioration globale de tout ça, concentre-toi bien. » + « lorsque l'on rentre dans le portail pour
> aller jouer, le portail soit fermé avant qu'une game soit lancée, mais dès qu'une game est lancée, on puisse passer
> par le portail. »
Le user AIME la base v3 (toit ouvrant, portail barillet, ronds au sol, vitrine, podium, fontaine) : on garde le plan,
les zones, les couleurs, la DA. Tout monte d'un cran : matières, finitions, lumière, vie, petits détails qui
récompensent celui qui se promène.

## 2. Ce que tu construis (scène `LV4_Lobby`, collection `LV4_Lobby`, préfixe `LV4_`)
Copie `lobby_v3.py` en `blender/lobby/monde_v4/lobby_v4.py` et fais-le évoluer. Ne touche pas aux scènes `LV3_Lobby`,
`LV2_Lobby`, `Lobby`, ni aux dossiers `monde_v3/`, `monde_v2/`, `monde/`.

- **Regarde d'abord la v3 en jeu** (captures) et dresse la liste de ce qui fait « pas fini » : grands aplats vides,
  murs nus, joints, arêtes, textures étirées ou floues, zones sans intérêt, raccords sol / mur, dessous du toit, coins.
  Corrige tout, puis ajoute du soin : moulures, plinthes, liserés, rivets, motifs incrustés dans le sol, petites
  enseignes, plantes, décor de Noël plus soigné (attribut `Secteur = Noel` : il sera retiré après les fêtes), détails
  autour des stands. Original, DA cartoon épais et brillant, rien d'un autre jeu.
- **Le PORTAIL JOUER (pièce maîtresse) a désormais DEUX ÉTATS**, que le code anime :
  - **FERMÉ** (attente, vote, fin de partie : aucune partie lancée) : l'ouverture est **close par un mécanisme
    visible** : idée sur le thème « six coups », un diaphragme / iris de **6 lames** (comme un obturateur) qui se
    referme au centre du barillet, ou 6 volets en quartiers de barillet ; libre, original, superbe. On doit
    comprendre d'un coup d'œil, même de loin : « c'est fermé ».
  - **OUVERT** (une partie est en cours) : les lames se retirent dans le cadre, le vortex apparaît.
  - Modélise les lames comme des pièces SÉPARÉES (`Portail_Jouer_Lame_1..6`, chacune avec son marqueur de pivot
    `Marqueur_Pivot_Lame_1..6` dont l'axe Y = axe de rotation, et dans `lobby_donnees.json` : position fermée,
    rotation à appliquer pour l'ouvrir (angle et axe dans le repère du marqueur) OU déplacement, et durée conseillée).
    Elles sont posées **FERMÉES** dans le FBX. Un emplacement de voyant d'état (`Portail_Jouer_Voyant`, petite
    surface que le code colore : rouge/orange fermé, vert ouvert) est un plus.
  - `Portail_Jouer_Barriere` : Part invisible qui bouche toute l'ouverture (le serveur la rend solide quand c'est fermé).
  - Le portail RANKED garde sa grille d'or (pièces `Grille`) et suit la même famille de style.
- **Vitrine de l'INVENTAIRE** : garde les 3 points (`Presentoir_Arme`, `Presentoir_Couteau`, `Presentoir_Collection`)
  et rends le présentoir encore plus beau (socle, verre, lumière). Le carrousel montrera désormais peu d'armes (il ne
  reste que 14 Sheriff et 2 couteaux dans le jeu) : rien à prévoir de plus.
- **Socles des 5 caisses** (mêmes marqueurs) : plus beaux. Les caisses v4 arrivent en même temps (5 autres agents) :
  même gabarit que les v3.
- **Lumière** : le toit ouvrant reste (« un peu de lumière, pas trop »), le lobby reste clair et joyeux ; garde les
  `Lumiere_Toit_*` et `Puits_Lumiere`.
- **Perfs (PC ET téléphone)** : on s'y promène sans chute d'images. Budget : <= 80 MeshParts, aucune pièce
  > 15 000 triangles, <= 130 000 triangles en tout, <= 260 collisions, textures 1024 max (réutilise les IDs déjà en
  ligne de la v3 / GRIDLOCK quand c'est possible ; une texture NEUVE = dans ton dossier + signalée).
- Collisions : mêmes règles que la v3 (on ne monte pas sur le toit, on ne sort pas, on ne reste coincé nulle part,
  la glissade passe partout, bords en pente douce).

## 3. Marqueurs et pièces (dans `lobby_donnees.json` ET le FBX, mêmes conventions que la v3)
Repère du jeu : origine = centre du dessus du sol de la place, Y = haut, studs. Marqueur = Part invisible ; sa face
avant (LookVector) = normale quand c'est utile.
- GARDÉS (mêmes noms, même rôle) : TOUS les marqueurs de la v3 (`Marqueur_Spawn_*`, `Marqueur_Zone_*`, `Portail_Jouer`,
  `Portail_Classe`, `Portail_Jouer_Vortex`, `Portail_Classe_Vortex`, `Portail_Jouer_Ecran`, `Enseigne_*`, `Tableau_*`,
  `Socle_Caisse_*`, `Deco_Caisse_*`, `Ecran_*`, `Socle_Wyrmfire`, `Rond_*`, `Presentoir_*`, `Puits_Lumiere`,
  `Lumiere_Toit_*`, et ceux du podium / de la fontaine s'il y en a). Vérifie-le avec un script (liste v3 ⊂ liste v4).
- NOUVEAUX : `Portail_Jouer_Lame_1..6` (pièces visibles), `Marqueur_Pivot_Lame_1..6`, `Portail_Jouer_Barriere`,
  `Portail_Jouer_Voyant` (si tu le fais), et tout marqueur utile à la « vie » du lobby que le code pourrait animer
  (`Anim_*` + `Marqueur_Pivot_*`, avec dans `lobby_donnees.json` : axe, angle, durée, va-et-vient) — décris-les dans
  ton compte rendu pour l'agent MONDE.

## 4. Livrables (dans `blender/lobby/monde_v4/`, et NULLE PART ailleurs)
- `lobby_v4.py` (construit en direct dans `LV4_Lobby` par étapes courtes + headless pour exporter), `Map_Lobby_v4.fbx`,
  `lobby_donnees.json`, `lobby_installer_gen.py` -> `lobby_installer.lua` (range tout dans `ServerStorage.MapLobby_v4`
  avec `Visuel` / `Collisions` / `Marqueurs`, comme la v3 ; le pilote renommera).
- `rendus/` : `oeil_apparition.png` (caméra à 5 studs, FOV 70, regard des apparitions), `aerien.png`, `plafond.png`,
  `portail_ferme.png` et `portail_ouvert.png` (gros plan, même cadrage), `portail_loin_ferme.png` (vu de la place :
  lit-on « fermé » ?), `inventaire.png`, `caisses.png` (les 5 socles), `ronds.png`, `details_1..4.png` (gros plans de
  détails ajoutés), `comparaison_v3_v4.png` (oeil_apparition v3 | v4) et `comparaison_portail.png`.
  Lumière des rendus : celle du lobby (soleil franc, ciel clair) + `oeil_apparition_soleil_bas.png`.
- `verifs.txt` (chevauchements, passages < 4 studs, apparitions libres, zones et ronds atteignables, triangles,
  MeshParts, collisions, hauteur du toit > tout saut, marqueurs v3 tous présents) et `COMPTE_RENDU.md`.
- Au moins 3 tours d'auto-critique (Read pour de vrai) : clair et joyeux ? nettement plus beau et plus fini que la v3
  sur `comparaison_v3_v4.png` ? portail fermé / ouvert superbe et lisible de loin ? détails qui récompensent la
  promenade ? rien de chargé ?
