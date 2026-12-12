# Contrat : UNE CAISSE remodélisée (mission LOBBY v2 « façon Arène », 2026-12-12)

Le jeu : « SixShot Revolvers », FPS revolver + couteau sur Roblox, joué surtout par des ENFANTS (PC + téléphone).
Le lobby a 5 caisses de skins (4 permanentes + la caisse de Noël). Le user les veut **remodélisées une par une, très
belles**, dans la DA d'« Arène des revolvers » (le jeu Roblox qui nous inspire). Tu fais **UNE** caisse (ton Id est
dans ton message de lancement). 4 autres agents font les 4 autres en même temps : la famille doit rester cohérente.

Le pilote (Opus) envoie tout sur Roblox, l'installe (vitrines du lobby, menu, animation d'ouverture, icônes) et
vérifie en jeu. Toi, tu livres le modèle, ses textures, ses rendus et son icône.

## 1. Lis d'abord
- `docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE : 6 agents dans le même Blender).
- La référence d'Arène : `C:\Users\User\Documents\SixShots_fichiers_prives\references_arene\lobby_arene_28.3s.png`
  (et 27.3s / 29.6s). Regarde le gros objet orange-jaune en bas à droite, les icônes 3D de la rangée du bas (la
  mallette jaune « Casiers »), les couleurs. Leur DA : **cartoon épais et brillant** : grosses formes simples, gros
  biseaux arrondis, surfaces peintes lisses un peu vernies, couleurs franches très saturées, aplats de couleur, peu de
  petits détails mais bien choisis, lisible de loin et en petit. PAS réaliste (pas de veines de bois fines, pas de
  rayures, pas de saleté). On reprend le STYLE, jamais leurs objets.
- L'ancienne version (v1, à dépasser nettement) : `blender/lobby/caisses/<Id>/` (script `blender/lobby/caisses/caisses.py`,
  `fiche.json`, rendus). Ses conventions de pièces restent (§3) : le code de l'ouverture s'en sert.
- Les icônes du lobby (même famille que ton icône) : `blender/lobby/icones/planche.png` et `icones.py` (contour
  sombre ENCRE (30,22,34), 12 px à 512, fonctions de contour numpy à réutiliser).
- Couleurs de rareté du jeu : STANDARD 125,132,146 ; UNCOMMON 80,195,110 ; RARE 70,140,255 ; EPIC 165,90,245 ;
  LEGENDARY 255,165,40 ; MYTHIC 43,255,110 ; LIMITED = dégradé rouge 255,46,86 / or 255,196,70 / vert sapin 46,214,120.

## 2. Les 5 caisses (identité + rareté lisible au premier coup d'œil)
Une progression qu'un enfant lit en 1 seconde : plus la caisse est chère, plus elle est riche, brillante, « précieuse ».
| Id | Nom en jeu | Prix (pièces) | Direction (libre, original) | Couleur dominante |
|---|---|---|---|---|
| `Starter` | STARTER CRATE | 300 | caisse simple et robuste, sympathique (bois peint cartoon + cerclage), la « première caisse » | vert |
| `Outlaw` | OUTLAW CRATE | 1 500 | caisse d'armes blindée, nerveuse, renforts, loquets | bleu |
| `Bounty` | BOUNTY CRATE | 4 000 | coffre de prime riche, ferrures dorées, gemme | violet + or |
| `Vault` | LEGEND VAULT | 10 000 | coffre-fort légendaire, lourd, cadran, or, il impressionne | orange + or |
| `Noel` | CHRISTMAS CRATE | 25 000 (très très rare) | **LA plus précieuse de toutes** : coffret de Noël royal (laque rouge, filigrane or, givre/cristal lumineux, neige sur le couvercle, gros nœud doré à joyau, houx, grelots, étoile...). Elle contient le bundle HOLLYQUILL (100 exemplaires dans tout le jeu). Il faut qu'on ait envie de l'avoir rien qu'en la voyant. | rouge / or / vert sapin |
- Même gabarit pour les 4 premières : environ **4,5 x 3,3 x 3,6 studs** (l x h x p, ferrures comprises), posées à plat,
  avant = face au joueur. `Noel` peut être un peu plus grande (jusqu'à 5 x 4,8 x 4 avec le nœud).
- Silhouettes DIFFÉRENTES entre elles (pas 5 fois la même boîte recolorée) mais même échelle, même lumière, même
  « main » (biseaux, épaisseurs, brillance).

## 3. Pièces nommées (le code de l'ouverture s'en sert : garde EXACTEMENT ces noms)
- `Corps` : tout ce qui reste fixe. `Couvercle` : tout ce qui s'ouvre (pour `Noel` : avec le nœud).
- `Serrure` : pièce qui saute à l'ouverture (conseillée : cadenas, loquet, grelot, cadran...).
- `Neon_*` : bandes / gemmes / liserés qui s'allument à la couleur de la rareté sortie (le jeu les met en Neon et choisit
  leur couleur ; sans texture). Un néon qui doit suivre le couvercle a un nom qui FINIT par `_C` (ex. `Neon_Liseré_C`).
  Prévois `Neon_Interieur` (fond de la caisse : la lumière qui jaillit à l'ouverture).
- Marqueurs (petits cubes 0,1) : `Marqueur_Charniere_A`, `Marqueur_Charniere_B` (sur l'axe de rotation du couvercle),
  `Marqueur_Centre`, `Marqueur_Dessous` (centre de la face du dessous), `Marqueur_Avant` (1 stud devant le centre de la
  face avant).
- OPTIONNEL (le pilote le code si tu le décris) : 1 ou 2 pièces animées `Anim_<Nom>` (ex. cadran qui tourne, ailettes,
  étoile qui pivote, ressort) avec un marqueur de pivot `Marqueur_Pivot_<Nom>`, décrites dans `fiche.json` :
  `"animations": [{ "piece": "Anim_Cadran", "pivot": "Marqueur_Pivot_Cadran", "axe_roblox": [0,0,1], "type": "rotation",
  "angle": 720, "moment": "secousses" | "ouverture" | "attente" }]` (attente = en boucle lente sur la vitrine).
- 1 unité Blender = 1 stud ; Roblox (x, y, z) = Blender (x, z, -y) ; l'avant de la caisse regarde -Y dans Blender
  (+Z dans Roblox). Même export que la v1 (FBX triangulé, échelle vérifiée en réimport).

## 4. Matières (ce qui marche dans Roblox)
- **Une texture atlas par caisse** : `<Id>_Couleur.png` 1024 + `_Normale` (OpenGL) + `_Rugosite` + `_Metal` si utile.
  Faites maison (numpy ou nœuds cuits). Pas de texte, pas de logo, rien d'un autre jeu.
- **L'aspect doit venir surtout de la COULEUR peinte** (aplats saturés + dégradés doux + reflets/arêtes claires
  peints + occlusion douce cuite) : dans Roblox la caisse est vue au soleil du lobby ET dans un ViewportFrame (menu,
  ouverture) où le métal PBR sort NOIR. Donc **Metal <= 0,3 partout** sauf de petites touches ; l'or est une couleur
  or peinte avec ses reflets, pas un miroir.
- <= **8 000 triangles** par caisse (`Noel` <= 10 000), pièces séparées seulement quand le code en a besoin.

## 5. Livrables (dans `blender/lobby/caisses_v2/<Id>/`, et NULLE PART ailleurs)
- `caisse_<Id>.py` : LE script relançable (direct ET headless, voir les règles Blender) qui construit, texture,
  exporte et rend. `Caisse_<Id>.fbx`, textures, `fiche.json` (pièces, triangles, taille, charnière, animations).
- `rendus/` :
  - `vitrine.png` (1920x1080, 3/4 face, studio clair et saturé façon Arène, PAS un fond noir) ;
  - `vitrine_sombre.png` (même cadrage, fond sombre : c'est le fond de l'écran d'ouverture) ;
  - `ouverte.png` (couvercle ouvert à ~110°, néons allumés d'une couleur de rareté, intérieur visible) ;
  - `gros_plan.png` (le détail dont tu es le plus fier) ;
  - `lobby.png` (la caisse sous la lumière des maps : soleil franc, ciel clair, sol blanc-bleu quadrillé, pour vérifier
    qu'elle reste belle et lisible dans le lobby) ;
  - `comparaison.png` : ta v2 à côté de la v1 (`blender/lobby/caisses/<Id>/rendus/vitrine.png`).
- `icone_<Id>.png` : 512 x 512 **fond transparent**, caisse fermée en 3/4 face légèrement plongeant, bien cadrée (~85 %
  de la hauteur), contour sombre ENCRE 12 px comme les icônes du lobby. **Mêmes réglages pour les 5 caisses** :
  caméra 35 mm à 3/4 gauche (azimut -35°, élévation 22°), lumière clé en haut à gauche, rim light froide à droite.
- `COMPTE_RENDU.md` (15 lignes max) : ce que tu as fait, triangles, ce qui reste à vérifier en jeu.

## 6. Qualité (la barre est HAUTE : le user rejette ce qui fait « IA », chargé, flou ou terne)
- Au moins **3 tours d'auto-critique** sur tes rendus : silhouette lisible en petit (regarde l'icône à 64 px), couleur
  dominante claire, rareté évidente, rien qui traverse, biseaux propres, pas de zone noire, pas de texture floue.
- À la fin, regarde les rendus des 4 autres agents (`blender/lobby/caisses_v2/*/rendus/vitrine.png` s'ils existent) :
  même échelle, même lumière, même brillance ? La progression Starter -> Vault se lit-elle ? Noël est-elle la plus
  précieuse ? Ajuste TA caisse si besoin (pas celle des autres).
- Ne prends pas le premier jet. Si le pilote te renvoie une capture du jeu avec un problème, corrige.

## 7. Règles
- N'écris QUE dans ton dossier. Lecture libre du dépôt. Pas de Studio, pas d'upload, pas de git.
- Blender : `docs/lobby_v2/REGLES_BLENDER.md`. Ta scène : `CV2_<Id>`.
- Rien d'un autre jeu (ni forme copiée, ni logo), aucun texte dans les modèles ni les images.
