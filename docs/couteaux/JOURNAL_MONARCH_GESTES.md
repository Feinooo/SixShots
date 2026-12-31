# JOURNAL : gestes du MONARCH (affiché « WINGBEAT »), agent gestes

Dossier : `blender/couteaux/monarch/gestes/`. Rien touché dans `src/`, Studio, git, mémoire, ni dans le Blender ouvert du user.

## OÙ J'EN SUIS

- [x] Lectures (contrat, AJOUTER_UN_COUTEAU, Couteaux.lua, DA, scripts de la DA, ArenaJeu : boucle de rendu, jouerGeste, inspecter, couteau, cadreBras)
- [x] `contacts.json` : écrit par `gestes.py` depuis `choregraphie.py` (il ne peut plus être en désaccord avec les gestes)
- [x] `simuler.py` (planches et vidéos, vrai modèle `Knife_Monarch.fbx` et sa peinture)
- [x] `AnimsMonarch.lua` complet (tête : `entete.lua` ; gestes : écrits par `gestes.py`)
- [x] tour 1 d'autocritique (toutes les planches, vrai modèle)
- [x] `controler.py` (chiffres) et `verif_moteur.py` (le VRAI Couteaux.lua et les vraies fonctions d'ArenaJeu exécutés par la LuaJIT d'OBS)
- [x] tour 2, retour du jeu (hauteur à l'écran), tour 3 ; `controle.txt` : À VOIR rien
- [x] planches et vidéos finales dans `gestes/planches/`, compte rendu

## Ce que le moteur impose (lu dans le code, à ne pas redécouvrir)

- `flip` d'un geste n'est PAS dans le fondu d'une inspection relancée (`S.poseInspect` ne le garde pas) : un `flip` non nul au milieu
  d'une inspection saute d'un coup au 2e appui. Donc aucun `flip` dans les inspections : on passe par une articulation.
- V pendant la sortie : l'inspection part à 0,60 s SANS fondu de la main. La main doit être au repos (à moins de 0,02) à 0,60 s.
- `flip` d'un geste : radians, `valeurCles`, toujours adouci (pas de courbe). `flip` d'un coup : degrés, `M.valeur`, avec courbes.
- Le fondu `extras` d'ArenaJeu (« les pièces du skin reviennent aussi sans saut ») s'ajoute à celui de `Couteaux.offsets` : il mélange des
  CFrame en ligne droite, donc une pièce qui pivote loin de l'origine se décolle un peu de son axe pendant 2 ou 3 images. À mesurer, puis à signaler au pilote.
- `brasSuit = true` aplatit l'avant-bras de 20 degrés (cadreBras borne la direction), puis il « revient tout seul » à la fin : ce que
  le user a refusé le 2026-12-09. Donc pas de `brasSuit` : le coude reste fixe et l'avant-bras suit la main.

## Décision n° 1 (vue sur planche de poses, 3 prises comparées)

La DA avance le couteau de 0,85 vers l'œil : il se pose DEVANT le poing, comme aimanté. Abandonné. Nouvelle prise : **la main recule le
long du manche** (`Avance` = 0,55 vers la pointe, et la main recule d'autant, donc le couteau ne bouge pas à l'écran). Le poing tient
vraiment le bout de l'aile A, on voit 1,05 d'ailes au lieu de 0,55, et l'aile B ne passe plus dans le poing.
Le papillon droit et symétrique : lame à la verticale, L = B = 78 - a, avec a = angle de l'aile A (`Paume`).

## Outils

- `gestes.py` (compositeur) écrit `AnimsMonarch.lua` et `contacts.json` ; `simuler.py` relit le .lua livré.
- `gestes.py` : profils de vitesse trapézoïdaux (élan, vol, choc à pleine vitesse), rebonds, et réaction de la main calculée par la
  physique (force = masse x accélération des pièces, main sur ressort).

## Tour 1 (premières planches de tous les gestes)

- Inspection A : temps mort de 0,93 à 1,24 s, couteau fermé qui ne fait rien. -> Il roule d'un tour sur le dos de la main (articulation `Dos`),
  dans le sens de l'élan de la fermeture ; la force centrifuge entrouvre la lame et l'aile B (jamais un bloc).
- Inspection B : ne montrait pas la chrysalide. -> Le couteau fermé est dressé (Paume -84), frémit deux fois en montrant le jade, puis éclôt :
  la lame reste verticale, les deux ailes s'ouvrent, un battement.
- Réaction de la main trop faible (0,03 stud) : main allégée de 26 à 14 (0,06 à 0,10 stud, 2,5 à 4 degrés aux gros chocs).
- Coupe : l'aile soulevée de 0,24 à 0,38 s (DA) est entièrement cachée par le bras. -> Déplacée au retour (0,585 à 0,775 s), sans choc donc sans bruit :
  la coupe n'a pas de son à elle, et le son du finisher est muet à ce moment-là.
- Coup 2, trois images vers 0,467 s : l'avant-bras passe devant presque tout l'écran. C'est la trajectoire du Classic (rien à moi) ; à regarder en jeu.
- `fiche.json` du modèle décrit encore les articulations de la DA (Avance vers l'œil) : c'est `M.ARTICULATIONS` du module qui compte.

## Tour 2 (vrai modèle peint, toutes les planches)

- Coups : prise de retour ramenée à `Avance` 0,50 ; coup 2 : les pièces ne partent qu'à 0,512 s (l'aile B entrait dans le poing).
- Coupe : l'aile B se soulève de 0,54 à 0,635 s, au moment où le couteau reparaît à gauche du poing, et se repose sans bruit à 0,75 s.
- Sortie et CLAC de l'inspection B : vitesses adoucies (sous 1 950 degrés/s par axe, 2 500 à l'écran, soit 42 par image).
- Relance en rafale : 0,08 s était trop court pour rouvrir un couteau fermé (l'image sautait). `M.offsets` du module : quand une inspection en
  coupe une autre, les pivots loin de leur place (plus de 20 degrés) mettent 0,18 s. Les coups gardent 0,08 s.
- Le second fondu d'ArenaJeu (`f.extras`, vers la ligne 10378) décolle les pièces de leur axe à la relance. Mesuré dans controle.txt § 8, avec et sans.

## Retour du jeu (pilote, GRIDLOCK, 1891x764) : figures trop basses, coupées par la barre XP

- Le simulateur donne les mêmes pixels que la capture (inspection A à 0,65 s : pivots à y 563, pointe à y 755) : mesures fiables.
- Règle : tout le couteau au-dessus de y 690 sur 764, à ~90 px du réticule. Trois leviers, AUCUNE pièce ni AUCUN contact changés (pistes des
  pièces, sons et durées identiques, vérifié ligne à ligne avec la version posée dans src) :
  1. `HAUTEUR` (choregraphie.py) : la main monte (jusqu'à 1,2 stud) quand une pièce passe dessous, s'écarte à droite quand une pièce passe dessus.
  2. `penche` : le poignet se casse de 14 degrés vers l'avant papillon ouvert ; les ailes sont plus de face et la lame descend moins bas.
  3. le couteau recule de 0,25 stud (6 %).
- Piège : l'avant-bras vise un coude FIXE. Écarter la main à droite le redresse, et il peut mordre dans la lame qui se ferme : écart réduit à ces instants.
- Piège : pendant la chrysalide, poignet penché = le bout de l'aile perce le poing. Penché 0 à ce moment-là.
- La planche dessine maintenant la barre XP (`hud=pc`, `hud=tel`, `hud=non`). Contrôle chiffré : controle.txt § 2 bis.
- Téléphone 844x390 : la barre est plus haute (78 à 82 % de la hauteur, cartes d'armes dessous). Impossible de tout passer au-dessus : le couteau au repos
  du Classic y touche déjà. Part cachée : voir § 2 bis.
- Champ de vision 60 : tout est plus gros, le bas des figures ressort sous la barre (le couteau au repos aussi).

## Tour 3 (rafales, coupures, attentes, enchaînements)

- Attente B et début de l'inspection A : la main s'écartait du réticule en descendant (derrière la barre au téléphone) -> elle s'écarte à droite.
- Relance pendant le tour sur le dos de la main : le couteau repartait en arrière par le bas de l'écran et traversait le bras. -> Il finit son tour
  par-dessus la main et la figure suivante l'attrape (`Dos` ralenti aussi à 0,18 s). Première version de la règle fausse (elle faisait faire un tour
  complet à un couteau simplement fermé, relancé à 0,36 s de l'inspection B) : corrigée. Si le module posé dans src contient
  `(d.Paume or 0) + (d.Lame or 0) > 180 then` SANS `> 50 and`, c'est la mauvaise version.
- Relance papillon ouvert : la main revient vers sa place de départ, la lame passe 2 à 4 images derrière la barre. Laissé (c'est le raccord du jeu).
- `gestes.py` reprend les ids de sons déjà posés dans src : regénérer le module ne les perd plus.

Module final : AnimsMonarch.lua de 04:13:18 (2026-12-31), contacts.json inchangé depuis 03:35, controle.txt de 04:16. Planches et vidéos : `gestes/planches/` (63 Mo, à garder hors de git).
