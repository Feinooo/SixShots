# NOTES — AnimsSheriffWingbeat

## À poser
1. `AnimsSheriffWingbeat.lua` : ModuleScript dans ReplicatedStorage (remplace la version de 21 h 53).
2. **Une image à envoyer** : `SW_Ailes.png` (planche 2 x 2), numéro à écrire dans `M.IMAGES.ailes`, ligne 59. Tant qu'il vaut 0 : rien à sa place, le tir garde sa lueur et ses écailles.
   `ecaille` et `lueur` sont déjà en ligne. Sons : identifiants remplis.
3. **Couleurs à 10 Robux**, une ligne pour l'arme dans `CouleursSkins.ANCRES` (mêmes rôles que `K_Monarch` ; or et soie gardés). À compléter avec le jade du finisher METAMORPHOSIS :
   `Wingbeat = { { 235, 118, 20, "principal" }, { 235, 132, 40, "clair" }, { 235, 166, 84, "clair" }, { 235, 104, 14, "second" }, { 150, 52, 8, "sombre" }, { 216, 166, 72, "garde" }, { 58, 42, 18, "garde" }, { 150, 96, 24, "garde" }, { 235, 232, 222, "garde" } },`
   (si la texture d'une couleur change l'or, donner à 216,166,72 le rôle « detail ».) Pas essayé avec le vrai `CouleursSkins`.

## Coût
- Au repos : 0 particule, une écaille toutes les 2 à 4 s à 5 kills (1 vivante au plus en 60 s). Un tir : 6 particules + 2 écailles ; kill 5 : 22 écailles et 2 lueurs, parties en 0,7 s.
- Rien n'est fabriqué pendant un tir, sauf les sons : 2 pièces pour l'arme en main, 4 à tour de rôle pour les autres joueurs, faites au premier tir puis réutilisées. Petit monarque : 5 pièces, à la première visite.
- Transparences, couleurs et lumière des alvéoles ne sont réécrites que lorsqu'elles changent (pas de 0,05). Coût réel en jeu : pas mesuré.

## Réglages (en haut du module)
- `OUVERT` 26, 32, 38, 46, 54, 66° : ailes au repos, de 0 à 5 kills. `LUEUR` 0 → 1 : lumière des alvéoles (EmissiveStrength). `VISEE` : 40° au repos, 52° au tir, lueur x 0,5.
- `TIR` 78° ; `SOMMET` 100 à 138° (kills 1 à 5) ; `NOTES` : un coup d'aile par note de SW_Kill_1..5 ; `SOUFFLE` 3,2 s, ±2,5°.
- `TRAINE` 11,3° et `AVANCE` 0,4° : ne pas dépasser 12 et 1 (limites du modèle). `ECLAT` 0,12 s : néon des points d'or.
- Gestes : sortie 0,85 s ; recharge 2,00 s ; inspection 4,60 s ; visite 2,40 s ; au soleil 2,20 s. Tir en main : éclat `ailes(...)` 1,8 et 1,1 dans `fabriquer`.

## Teintes repères (9), à varier pour les couleurs à 10 Robux
| Nom | RVB | Rôle |
|---|---|---|
| ORANGE | 235,118,20 | vitraux du petit monarque (néon, comme au couteau) |
| ECAILLE | 235,104,14 | écailles, au départ ; bord de l'éclat du tir |
| BRUNE | 150,52,8 | écailles, à la fin |
| AIR | 235,132,40 | éclat du tir, sa lumière, traînée de balle |
| AMBRE | 235,166,84 | souffle de lumière d'un kill, reflet du soleil |
| SOIE | 235,232,222 | coeur de l'éclat |
| OR | 216,166,72 | point d'or chargé |
| OR_NUIT | 58,42,18 | point d'or éteint |
| BRAISE | 150,96,24 | point d'or qui se rallume (néon, 0,12 s) |

## À essayer en jeu
- Les alvéoles à 5 kills : la force 1,0 (plus 0,9 au grand coup d'aile) n'est réglée que dans mon banc. Trop vif : baisser `LUEUR`.
- Les écailles à l'inspection (1,60 s). Le module n'a jamais lancé la « lueur » pendant l'inspection : les carrés orange vus en jeu étaient sans doute les ÉCAILLES, image pas encore chargée.
  Maintenant aucune particule ne part avant que son image soit chargée. Si les carrés reviennent, c'est l'image `ecaille` qu'il faut regarder.
- L'éclat du tir à la hanche passe devant le réticule pendant moins de 0,1 s, à moitié transparent. Trop présent : 1,8 → 1,4.
- Visite et soleil : l'arme s'écarte d'environ 35 px en diagonale, vers la droite et le bas ; tirer, viser ou bouger la ramène en 0,15 s.

## Écarts avec le contrat
- « Aucune particule à moins de 150 px du réticule » en visée : aucune écaille, aucune lueur ; il reste UN éclat minuscule à la bouche (0,24 x), à une trentaine de px sous le réticule, caché derrière
  l'arme dans mes planches. Pour l'enlever : ne pas appeler `ailes(...)` quand `vise` est vrai.
- En visée, les deux antennes d'or du MODÈLE montent environ 7 px au-dessus du réticule, à 28 px de chaque côté. Ce sont des pièces fixes du modeleur ; les ailes, elles, restent 17 px dessous.
- Pendant le tour autour de l'index (vers 2,90 s), l'aile traverse le bras, comme le canon : ce tour est celui du moteur du jeu. Ailes plaquées pour que ça se voie moins.

## Pas vérifié
- Rien n'a été essayé dans Studio par moi. Les sons n'ont jamais été écoutés : seuls leurs instants sont contrôlés (±16 ms).
- Aspect réel de Roblox (carte émissive, contour noir, particules) ; joueurs distants ; téléphone ; coût mesuré en jeu.
- Modèle lu : FBX de 21 h 53, textures de 22 h 01. Si le modeleur change les ailes ou les charnières, relancer les quatre commandes ci-dessous.

## Refaire les contrôles
`python -I -B banc/modele.py` (lit les FBX) ; `simuler.py --images-en-ligne` (108 contrôles, `banc/controles.txt`) ; `verifier.py` (collisions, visée, `banc/collisions.txt`) ; `planches.py`.
