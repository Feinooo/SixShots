# Leçons du WINGBEAT et des camouflages (vu en jeu le 31 décembre 2026)

À lire par les agents des couteaux suivants, après `CONTRAT_COMMUN.md`. Tout ce qui suit a été vu ou mesuré dans Roblox.

## Lumière et matières
- **GRIDLOCK (plein soleil, sol presque blanc) est le pire cas.** Une lame peinte claire y devient une tache blanche. Plat de lame qui marche :
  couleur vers 154 sur 255 (117 à 183), rugosité 0,39 à 0,47 ; gravure vers 67, sillons larges ; seuls les biseaux restent clairs (220) et polis (0,33).
- Le petit éclat blanc du jeu (`Eclat_Lame`, copie en Neon de `Teinte_Lame`) est déjà ramené à 15 % pour nos couteaux. Rien à faire.
- Peintures (tout ce qui n'est pas du métal) : mates ou satinées, 0,56 à 0,90. Une rugosité de 0,30 les délave au soleil.
- PORT CARGO (hangar, lumière bleue) : l'orange devient rouge sombre, le noir se perd. Il faut un contraste CLAIR contre FONCÉ, pas seulement
  une couleur contre une autre.
- Atlas : 1024 suffit, 2048 accepté.

## Forme
- Le jeu n'étire plus les pièces d'un couteau à lui : **les morceaux de lame doivent se chevaucher** (au moins 0,01), sinon on voit des
  points noirs le long des joints (le contour cartoon entoure chaque fente).
- Contour cartoon noir autour de tout le couteau : les détails plus fins que 0,03 disparaissent, les creux de la silhouette se lisent très bien.
- Contrôle par rayons : aucun rayon ne doit traverser la lame.
- Le poing cache tout ce qui est à y > -0,45. Rien de pointu ne doit dépasser du poing juste derrière.

## Gestes
- Pendant l'inspection, **garder toute la figure au-dessus de 90 % de la hauteur de l'écran** (0 = haut) : la barre d'XP et la carte d'arme
  cachent le bas. Les premières figures du papillon descendaient trop.
- La main recule le long du manche (articulation `Avance`) plutôt que d'avancer le couteau vers l'œil : sinon il a l'air aimanté au poing.
- Une pièce qui tourne loin de son axe doit avoir ses clés assez serrées : un raccord en 0,08 s mélange des poses en ligne droite.
- `flip` non nul au milieu d'une inspection = saut d'un coup si on relance V. Passer par une articulation.
- La main doit être au repos (à moins de 0,02) à 0,60 s de la sortie.
- Pas de `brasSuit`.
- Coups : 0 à 0,19 s la lame passe de haut droite à bas gauche ; elle est hors de l'écran de 0,19 à 0,50 s, puis remonte par le bas.
  Tout ce qui doit se voir pendant un coup se place avant 0,17 s ou après 0,52 s.

## Son
- `contacts.json` fait foi. L'écrire tôt, prévenir dans le journal dès qu'un contact bouge.

## Finisher
- Le mannequin réapparaît 4 s après : tester à vitesse réelle, ou figé avec l'attribut `TestFinisherFige` (secondes) sur le joueur local.
- Le corps de la victime est à 4 ou 5 studs de l'œil et remplit le milieu de l'écran : le spectacle doit se passer au-dessus de la tête ou autour.
- Modèle de module qui marche : `docs/couteaux/finishers/monarch/` (FinisherMonarch.lua, NOTES.md, banc d'essai).

## La lame en un seul maillage (vu en jeu le 31 décembre)
Deux maillages collés bord à bord (plat + tranchant) laissent des fentes plus fines qu'un pixel. Le contour du jeu (Highlight) dessine un petit rond noir autour de chacune : des points noirs qui clignotent le long de la lame. Donc : plat, tranchant et contre-tranchant dans UNE pièce « Teinte_Lame », sommets partagés, aucune arête ouverte. Partout ailleurs, deux pièces qui se touchent s'enfoncent l'une dans l'autre d'au moins 0,02, ou sont soudées.
