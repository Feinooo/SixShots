# JOURNAL : gestes et état vivant du LAST TRAIN (Bowie MYTHIC, id LastTrain), agent gestes

Dossier : `blender/couteaux/lasttrain/gestes/`. Rien touché dans `src/`, Studio, git, mémoire, ni dans le Blender ouvert du user.

## OÙ J'EN SUIS

- [x] Lectures (contrat, leçons, AJOUTER_UN_COUTEAU, Couteaux.lua, DA §0 et §4, prompt B4, papillon, ArenaJeu : boucle de rendu, attributs Axe*, série)
- [x] `contacts.json` (les instants de la DA et des sons déjà faits ; écrit ensuite par gestes.py)
- [x] `simuler.py` + `moteur.py` : le VRAI module et le VRAI Couteaux.lua tournent dedans, par LuaJIT (pièces, foyer, vapeur)
- [x] `gestes.py` + `choregraphie.py` (les gestes), `entete.lua` (l'état vivant) -> `AnimsLastTrain.lua`
- [x] tours d'autocritique 1 et 2 (contours), vrai modèle branché (`points_modele.npz` = nuage de points du FBX pour le contrôle)
- [x] tour 3 sur le vrai modèle ; `controle.txt` du 31/12 à 05:21 : « À VOIR : rien » (module de 05:18, celui livré)
- [x] planches et vidéos finales sur le vrai modèle (`planches/`, fond sombre pour voir la vapeur)
- [ ] rien n'a été essayé dans Roblox (hors de ma mission) : vapeur, lueur du châssis et sons restent à voir en jeu

Relancer : `gestes.py` (Python de Blender, -I), puis `simuler.py -- controle` (Python) et `simuler.py -- planches [scènes]` (Blender -b). Si le FBX change de forme :
`simuler.py -- points` (Blender -b) d'abord. ATTENTION : le scratchpad est partagé entre agents, ne rien y poser sans sous-dossier.

## Ce que les planches ont changé

- Tour 1 (contours) : inspection trop petite et trop calme -> le couteau vient à 2,9 studs de l'œil (4,0 au repos), chaque bouffée le tire vers la pointe ; pointe
  à 30 px du réticule au demi-tour -> 104 px. La main ne s'enfonçait pas au choc de la sortie -> 0,12 stud. Les roues perdaient 8 degrés au plafond de
  vitesse -> le retenu est rendu aux images suivantes. Vapeur du retour du coup 2 laissée sous le couteau -> elle suit la cheminée puis s'en détache en 0,22 s.
- Tour 2 : sortie à F -85 (DA) : la cheminée et le châssis rentraient de 0,25 stud dans l'avant-bras (il ne suit pas le poignet) -> -52, et la pointe reste à plus de 90 px du
  réticule. Bouffées du kill lâchées derrière le bras (coupe) -> à 0,64 s de la coupe, quand le couteau ressort.
- Tour 3 (vrai modèle) : en inspection le bras coupait le bord du foyer -> pose de trois quarts (choisie parmi 8) ; au frein les roues touchaient la barre d'XP -> main
  remontée ; vapeur trop pâle -> elle tient son opacité jusqu'à 45 % de sa vie (34 % au plus) ; deux bouffées trop proches dépassaient 35 % ensemble -> 0,24 s entre
  celles du kill, et une bouffée de geste ne part pas moins de 0,12 s après une autre ; retour du coup 2 : la lame passait sous la barre d'XP -> 5 degrés au lieu de 9 ;
  sortie : l'arme plongeait trop bas à 0,20 s -> main remontée.
- Pommeau visible à travers le poing au milieu de la coupe (0,30 à 0,50 s, 38 x 48 px) : le Classic fait pareil au même endroit, laissé tel quel.
- Deux défauts de l'état vivant trouvés à la relecture : un kill compté deux fois si la série monte après M.kill ; faux kill quand on sort le couteau à 6 kills et plus. Corrigés, contrôlés.
- Simulateur : le foyer était rendu trop pâle (couleur sRGB donnée comme linéaire) -> corrigé à 05:22, toutes les planches refaites. Le module n'était pas en cause.
- FBX réécrit par l'agent modèle à 05:16 : points relus à 05:23, mêmes bornes pièce par pièce, le contrôle reste valable.
- Défaut trouvé par le contrôle : erreur si une bouffée part à la deuxième image de la vue (`e.ici` vide) -> corrigé.

## Décisions

- Coup 1 : le demi-tour est fait dès l'image du clic (`roule {0, 180}`, la DA disait 0,03 s) : à cette image le couteau saute déjà de sa place au bord droit de l'écran.
- `Paume` et `Roulis` : deux articulations qui portent tout le couteau (pas de `flip` dans un geste : saut à la relance, leçon du papillon).
- Pas de piste de roues dans la coupe : le coup de fouet du kill (3 tours/s) y est déjà ; les deux ensemble dépasseraient 32 degrés par image (effet stroboscope).
- Vapeur : texture PI_Fumee du Pirate, déjà en ligne (rbxassetid://75562094751698). 4 émetteurs fabriqués avec la vue.
- `Marqueur_Cheminee` n'est pas recopié en attribut par le serveur (seuls `Marqueur_Axe<Nom>` le sont) : le module a la cote en secours (0 ; -0,5 ; -0,62).
- Carte émissive du châssis (fiche.json, « reflet ») : suivie si la SurfaceAppearance en a une, par pas de 0,05. Pas vérifié dans Roblox.
