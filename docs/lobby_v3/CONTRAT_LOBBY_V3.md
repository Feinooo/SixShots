# Contrat : le LOBBY v3 (monde 3D dans Blender + marqueurs) — 2026-12-12

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), puis la v2 :
`docs/lobby_v2/CONTRAT_LOBBY_V2.md` et `blender/lobby/monde_v2/` (lobby_v2.py, lobby_donnees.json,
lobby_installer_gen.py, COMPTE_RENDU.md, rendus/). Captures du lobby v2 EN JEU :
`C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v2\23_lobby_v2_apparition.jpg`, `24_...`, `25_...`,
`26_lobby_v2_ouest_caisses.jpg`, `27_...`. Références d'Arène : `...\references_arene\lobby_arene_*.png`.

Ce contrat est lu par DEUX agents : l'agent **LOBBY 3D** (Blender, §1-§4) et l'agent **MONDE** (code client, il lit
§3 pour savoir quels marqueurs existent). Les noms de marqueurs du §3 sont un engagement : ne les change pas.

## 1. Ce que veut le user (mot pour mot)
> « Améliore encore un peu le design du lobby : j'aimerais que le lobby ait un toit ouvrant, un peu la lumière mais
> pas trop. [...] Pour la boutique, l'inventaire, le passe de combat et les caisses, lorsque l'on passe sur un rond au
> sol devant le stand, on puisse rentrer dans l'interface. Sinon les paramètres et les daily rewards, on ne les
> affiche que sur la barre en bas de l'écran. Et sinon pour l'inventaire, change : n'accroche pas les armes au mur
> comme ça, c'est moche, trouve autre chose. [...] Redesigne le portail pour qu'il soit stylé. »
Le plan et la DA de la v2 lui PLAISENT : on garde la salle ronde compacte, la place en barillet, les zones autour,
les 3 grands écrans, les couleurs. On améliore, on ne refait pas.

## 2. Agent LOBBY 3D : ce que tu construis (scène `LV3_Lobby`, collection `LV3_Lobby`, préfixe `LV3_`)
Pars de `lobby_v2.py` (copie-le en `blender/lobby/monde_v3/lobby_v3.py` et fais-le évoluer). Ne touche pas à la
scène `LV2_Lobby` ni au dossier `monde_v2/`.
- **Toit ouvrant** : le lobby devient couvert. Une vraie toiture d'arène (charpente / poutres bleues, panneaux clairs
  vus d'en dessous, corniche) avec une **grande ouverture au-dessus de la place ronde**, comme un toit de stade
  rétractable entrouvert (panneaux coulissés sur le côté, rails visibles = « ouvrant »). Le ciel se voit par
  l'ouverture. **Le lobby doit rester clair, saturé, joyeux** : dessous de toit CLAIR (blanc / lavande / bleu pâle),
  jamais de plafond sombre. Le toit ne doit cacher ni les 3 grands écrans ni les enseignes depuis la place. Les pièces
  de toiture s'appellent `Toit_*` (le pilote règle leurs ombres dans Studio pour doser la lumière : « un peu de
  lumière, mais pas trop »). Prévois des emplacements de lumières douces sous le toit (marqueurs `Lumiere_Toit_1..N`,
  6 à 12, sur le pourtour) : le pilote y mettra des lumières pour que rien ne soit sombre.
- **Stands RÉGLAGES (SETTINGS) et RÉCOMPENSES (DAILY REWARDS) RETIRÉS** (géométrie, enseignes, marqueurs de zone).
  Utilise la place libérée pour rendre le lobby **plus beau** (idées : fontaine-statue d'un revolver doré géant, bacs
  à plantes, bancs, petite scène, trophées, gradins décoratifs... original, dans la DA, rien d'un autre jeu).
- **Stand INVENTORY sans armes accrochées au mur** (le user trouve ça moche). À la place : une **vitrine d'armurerie
  vivante**, par exemple un grand présentoir rond (socle à étages, cloche ou anneaux de verre, lumière) avec 3
  emplacements où le code fait FLOTTER et TOURNER : ton Sheriff équipé (au centre, en grand), ton couteau équipé, et un
  carrousel qui fait défiler tes skins. Libre à toi de proposer mieux, tant que c'est beau, vivant, et sans armes au mur.
- **Les 4 RONDS AU SOL** (BOUTIQUE, INVENTAIRE, PASSE, CAISSES) : devant chaque stand, sur le chemin naturel depuis
  la place, un **rond incrusté dans le sol** (Ø 7 à 8 studs, bord épais coloré à la couleur de la zone, centre clair,
  en relief de 0,05 au plus : on ne trébuche pas). Ça doit se voir et donner envie de marcher dessus. Le code y ajoute
  une lueur animée, l'icône et le nom du menu.
- **Le PORTAIL PLAY redessiné, « stylé »** : c'est la pièce maîtresse du lobby, on doit avoir envie d'y entrer. Un
  grand portail lisible de la place (idée sur le thème : un énorme barillet de revolver dressé dont la chambre centrale
  est le passage, ou une arche monumentale à anneaux ; libre, original). L'ouverture du portail est un **plan de
  vortex** (marqueur `Portail_Jouer_Vortex`) que le code anime (tourbillon, lumière, particules aspirées). Prévois un
  emplacement d'écran d'état au-dessus ou à côté (`Portail_Jouer_Ecran`). Le portail **RANKED** suit le même style
  (famille cohérente, violet + or, toujours fermé par sa grille d'or jusqu'à sa date : garde les pièces « Grille »).
- **Caisses** : les 5 socles restent (mêmes marqueurs) ; rends-les plus beaux (socles à étages, liserés lumineux,
  bague de couleur de la caisse) : les caisses v3 arrivent en même temps (autre agent).
- Tout le reste (place, apparitions, écrans, tableaux, enseignes, passe + socle Wyrmfire, boutique) garde son plan.
- Budget : <= 75 MeshParts, aucune pièce > 15 000 triangles, <= 120 000 triangles en tout, <= 260 collisions.
  Collisions : on ne monte pas sur le toit, on ne sort pas, on ne reste coincé nulle part (le joueur peut aussi
  GLISSER dans le lobby : couloirs dégagés, pas de recoin piège, bords de place en pente douce).

## 3. Marqueurs (dans `lobby_donnees.json` ET le FBX, mêmes conventions que la v2)
Repère du jeu : origine = centre du dessus du sol de la place, Y = haut, studs. Marqueur = Part invisible ; sa face
avant (LookVector) = normale quand c'est utile.
- GARDÉS (mêmes noms, même rôle que la v2) : `Marqueur_Spawn_1..12`, `Marqueur_Zone_<Zone>` pour Jouer, Classe,
  Caisses, Inventaire, Passe, Boutique, Classements (PLUS de `_Recompenses` ni de `_Reglages`), `Portail_Jouer`,
  `Portail_Classe` (volume du seuil : y entrer = rejoindre / ouvrir RANKED), `Enseigne_<Zone>` (mêmes zones + Titre),
  `Tableau_Classe/_Kills/_Serie/_Victoires/_SuiteVictoires`, `Tableau_Passe`, `Socle_Caisse_Starter/_Outlaw/_Bounty/
  _Vault/_Noel`, `Deco_Caisse_1..N`, `Ecran_Noel`, `Ecran_Passe`, `Ecran_Classe`, `Socle_Wyrmfire`.
- NOUVEAUX :
  - `Rond_Boutique`, `Rond_Inventaire`, `Rond_Passe`, `Rond_Caisses` : Part plate (Size.X = Size.Z = diamètre,
    Size.Y = 0,2), centrée sur le rond, dessus = niveau du sol.
  - `Portail_Jouer_Vortex`, `Portail_Classe_Vortex` : Part plate (épaisseur 0,2) qui couvre l'ouverture du portail,
    LookVector vers la place.
  - `Portail_Jouer_Ecran` : écran d'état (≈ 10 x 3 studs), LookVector vers la place.
  - `Presentoir_Arme` (gardé : le Sheriff équipé, au centre de la vitrine), `Presentoir_Couteau`,
    `Presentoir_Collection` (points où flottent les armes ; LookVector vers la place).
  - `Puits_Lumiere` : Part plate à la hauteur du toit, qui couvre l'ouverture (Size = taille de l'ouverture).
  - `Lumiere_Toit_1..N` (points sous le toit).
- Décor de Noël : attribut « Secteur = Noel » comme avant (à retirer après les fêtes).

## 4. Livrables (dans `blender/lobby/monde_v3/`, et NULLE PART ailleurs)
- `lobby_v3.py` (construit en direct dans `LV3_Lobby` par étapes courtes + headless pour exporter), `Map_Lobby_v3.fbx`,
  `lobby_donnees.json`, `lobby_installer_gen.py` -> `lobby_installer.lua` (range tout dans `ServerStorage.MapLobby_v3`
  avec `Visuel` / `Collisions` / `Marqueurs`, comme la v2 ; le pilote le renommera), textures : réutilise les IDs
  déjà en ligne (GRIDLOCK / v2) ; une texture NEUVE = dans ton dossier + signalée.
- `rendus/` : `oeil_apparition.png` (caméra à 5 studs, FOV 70, regard des apparitions), `aerien.png` (avec toit) +
  `aerien_sans_toit.png`, `plafond.png` (vu de la place, vers le haut : l'ouverture et la lumière), `portail.png`
  (gros plan du portail PLAY + RANKED), `inventaire.png` (la nouvelle vitrine), `ronds.png` (un rond au sol devant
  un stand, à hauteur d'yeux), `comparaison_v2_v3.png` (oeil_apparition v2 | v3). Panneaux de texte provisoires
  dans les rendus seulement. Lumière des rendus : celle des maps (soleil franc, ciel clair) — et une version
  `oeil_apparition_soleil_bas.png` (soleil rasant) pour voir si le toit assombrit trop.
- `verifs.txt` (chevauchements, passages < 4 studs, apparitions libres, zones et ronds atteignables, triangles,
  MeshParts, collisions, hauteur du toit > tout saut) et `COMPTE_RENDU.md`.
- Au moins 3 tours d'auto-critique (Read pour de vrai) : clair et joyeux ? le toit fait-il « toit ouvrant » ? la
  lumière entre-t-elle un peu sans assombrir ? le portail donne-t-il envie ? les ronds se voient-ils ? la vitrine de
  l'inventaire est-elle belle ? plus beau que la v2 sur `comparaison_v2_v3.png` ?
