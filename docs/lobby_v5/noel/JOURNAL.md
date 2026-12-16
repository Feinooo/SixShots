# Journal de l'agent NOËL (LOBBY v5)

## OÙ J'EN SUIS (à jour)
| Étape | État |
|---|---|
| 1. Lecture contrat, COMMUN, DA, INTERFACES, REGLES_BLENDER, prompt, état des lieux | FAIT |
| 2. Conception (pièces, familles, budget) | FAIT (calée sur PLAN.md v2) |
| 3. Script `blender/lobby/v5_noel/noel.py` (direct + headless) + `noel_rendus.py` | FAIT (v2) |
| 4. Construction en direct dans la scène `LV5_Noel` | FAIT (7 étapes, < 1 s chacune) |
| 5. Rendus headless (sapin, ambiance_1..3, nuit) + 3 tours d'auto-critique | FAIT (1920x1080, 96 éch.) |
| 6. Export FBX + `noel_donnees.json` + `.blend` sauvé | FAIT (13 MeshParts, 19 486 tri) |
| 7. Module client `src/StarterPlayerScripts/ClientLobby/LobbyNoel.lua` | FAIT |
| 8. Son de clochettes (fait maison) | FAIT |
| 9. `COMPTE_RENDU.md` | FAIT |

## Journal daté

### 2026-12-13
- Démarrage (pas de journal existant : départ à zéro). Blender 5.3 connecté ; scène affichée par le user :
  `Wyrmfire_Sheriff` (je n'y touche pas). Pas encore de `docs/lobby_v5/lobby3d/PLAN.md` : je pars du plan v4
  (sapin cap 302 à R 45,3 = (-38,4 ; 24,0) ; socle Noël cap 302 à R 35 = (-29,7 ; 18,5)), tout paramétré pour suivre
  le PLAN v5 quand il arrive.
- Constat : aujourd'hui RIEN ne retire le secteur « Noel » après `C.NOEL.FIN` (l'installeur v4 pose seulement
  l'attribut `Secteur`). Je le fais dans `LobbyNoel.lua` (côté client, sur mes pièces) et je propose un patch serveur.
- v1 du sapin (9 étages plats, socle r 6,3, cadeaux jusqu'à 8,6) : rendus = « assiettes empilées », trop de vide,
  lumières en gros losanges blancs. Essai d'un coeur Neon ambre entre les étages : REJETÉ (cône orange, kitsch).
- PLAN.md v1 de l'agent LOBBY 3D lu : sapin centre (-37.74, 23.58), r <= 4,5 sous z 3, <= 6 au-dessus, z <= 22 ;
  socle de Noël (-29.68, 18.55) r 3,8 dessus 2,3, mon habillage = anneau r 3,8..6 z <= 1,5, avant dégagé ;
  guirlandes z 16,6..18,7 ; pas devant enseignes / écrans (u_milieu +-8 sur 6 pans, tout T_Serie) ; pan Jouer :
  côtés du portail pour rideaux + couronnes ; étoile = `Anim_Etoile_Sapin` + `Marqueur_Pivot_Etoile_Sapin` (noms v4).
  Note pour eux : `docs/lobby_v5/noel/EMPRISE.md` (écrite avant leur PLAN ; leur PLAN fait foi).
- v2 (noel.py réécrit) : 11 étages « origami » (pointes givrées par la texture, stries d'aiguilles), coeur vert,
  socle r 4,4 qui flotte (filet LED), étoile 14 branches Neon or (famille `led_or`), ~300 lumières (3 groupes
  `Anim_Noel_Lumieres_1..3` : sapin + festons + rideaux + couronnes), 28 boules (velours / or / verre), 9 cadeaux
  sous le sapin + 4 autour du socle de Noël, festons sous la gorge (fil champagne), rideaux (fil ivoire) de part et
  d'autre du portail PLAY + coin derrière le sapin, 5 couronnes (Jouer x2, Classe, Passe, Inventaire), neige.
  Collisions : pied r 4,5 z 0..3 + branches r 5,6 z 3..21,85 (dessus >= 16, PLAN §4) ; cadeaux du socle (<= 1,5).
- Construit EN DIRECT dans `LV5_Noel` (scène affichée du user inchangée : Wyrmfire_Sheriff) ; `LV5_Noel.blend`
  sauvé (libraries.write, 0,36 Mo).
- PLAN.md v2 lu : murs réservés = u_milieu +-8 sur Classe / Passe / Boutique / Inventaire / Caisses_O, Caisses_N u
  -2..11, 5 pans T_* en entier, Jouer u -16..21 en entier (écran d'état à droite du portail) ; Jouer : côté GAUCHE
  seulement (u -26..-12, z 0,6..16,6) ; pas de déco sur les pilastres d'angle (1 stud de part et d'autre du coin).
  -> festons recalés (marge coin 1,15, trous ci-dessus + au-dessus de la FONTAINE et du PODIUM qui montent à 19),
  rideau du pan Jouer à gauche seulement (u -25..-13,4, haut 16,3, bas en arc) + couronne au milieu, rideaux du
  coin derrière le sapin hors pilastre, 7 couronnes par paires (RANKED, passe, vitrine) + Jouer. 19 486 tri.
- MONDE (journal) : neige DEHORS = Lumiere.lua (marqueurs du DÔME / NEIGE_V5) et retrait du secteur Noel après
  C.NOEL.FIN = son patch LobbyMonde -> je ne fais NI la neige du dehors NI le patch de retrait (pas de doublon).
  Lumières du JSON = posées par l'installeur commun (LOBBY 3D) -> mon module les anime seulement.
- Reprise après interruption (limite d'usage) : je repars d'ici.
- Scène LV5_Noel reconstruite en direct (PLAN v2) : un seul appel, 9,9 s (Blender occupé par les autres agents ; avant :
  < 1 s) -> à l'avenir une étape par appel. `.blend` ressauvé (0,36 Mo).
- Son : `sons/noel_sons.py` -> `Noel_Clochettes.wav` (4,2 s : arpège sol-do-mi-sol de cloches de verre, grelots très
  bas, paillettes, réverbération courte ; crête -3 dB) ; outils hollyquill importés tels quels, rien écrit dans audio/.
- Texture d'éclat faite maison `textures/Noel_Eclat.png` (128 px) pour les particules.
- `LobbyNoel.lua` écrit (compile OK, luau-analyze propre) : respiration + pétillement des 3 groupes de lumières, cascade
  1-2-3 (~30 s), lumières du JSON qui respirent (étoile qui pulse), 4 émetteurs d'éclats (étoile + 3 bandes du cône),
  carillon (AudioPlayer -> AudioEmitter, AudioListener caméra ; secours Sound) toutes les 45-90 s à < 60 studs, avec
  une cascade ; coupé si EnArene ; après Noël : rien ne démarre, pièces cachées chez le joueur (LocalTransparencyModifier).
- Collisions : chacune porte nom / famille / zone / secteur « Noel » + attributs (sinon le retrait de MONDE laisserait
  le cylindre du sapin = mur invisible). `noel_rouge` passé en SmoothPlastic (PLAN §7).
- Tour 3 d'autocritique (ambiance_1/3, nuit) : ça sent Noël (sapin, étoile, festons, couronnes, rideau) ; moderne
  (facettes, champagne, palette sobre) ; pas chargé (festons courts qui encadrent les enseignes). Nuit : décor du
  lobby baissé et cadrage élargi (le haut du sapin était coupé).
- Rendus finaux faits (sapin, ambiance_1..3, nuit ; aperçus _rapide supprimés), export final, COMPTE_RENDU.md écrit. FIN.
