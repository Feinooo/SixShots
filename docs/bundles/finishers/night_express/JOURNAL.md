# Journal : NIGHT EXPRESS

## Conception (avant la première ligne)
- Repère : tout est mesuré depuis le tueur. L'hélice part à sa GAUCHE (le rond de vapeur s'ouvre face à lui, la locomotive lui arrive dessus puis
  vire), passe devant la victime, derrière, puis une seconde fois devant, plus haut, et s'élance au fond à droite vers le ciel.
- Toute la scène est à une seule échelle k : rayon = 10 k, train = k (k = 0,50 -> rayon 5, locomotive de 4,5 studs). Un seul maillage neuf : un
  sixième de tour de voie (rails et traverses, devers compris), posé 8 fois. Impossible à faire avec `Rails` (droit) et `Traverse` : 20 tronçons
  droits + 30 traverses = hors budget de pièces, et un polygone au lieu d'une courbe.
- L'instant qui compte : 2,00, le DERNIER wagon passe devant le tueur au moment où elle l'attrape (la locomotive est déjà partie). Elle saute pour
  attraper le dernier wagon du dernier train. Le départ s'incurve pour montrer sa fenêtre le plus longtemps possible.
- La nuit : une flaque de nuit étoilée sous l'hélice au début ; un coin de nuit s'ouvre dans le ciel, le train y entre, il se referme en une étoile.
  (les maps sont en plein soleil : sans ça, une étoile blanche sur un ciel cyan ne se verrait pas)

## Tour 1 (première image du vrai module, écran du tueur à 14 studs)
- Bon tout de suite : l'hélice se lit en une image, la locomotive sort du rond face au tueur, les voitures tiennent bien la courbe.
- Mauvais : après 2,3 s il ne se passe plus rien. Le train part droit devant, vu de dos, à 95 studs : trois points sur l'écran. Le coin de nuit est
  une petite tache sombre qui ressemble à un oursin. L'étoile fait 25 pixels. C'était justement le moment des frissons.
- Mauvais : la flaque de nuit se lit comme une ombre grise. La voie tire sur le saumon (trop transparente sur un fond bleu vif).
- Contrôles du banc : ses bras touchaient le train quand un mur la serre. Le tir la pousse maintenant vers le milieu de l'hélice (1,5 stud au plus),
  ses poses se referment, et l'hélice ne descend plus sous 3,2 studs de rayon (ses épaules n'y tiennent pas).

## Tour 2
- Hélice avancée de 15° : le rond s'ouvre pile face au tueur, et le train quitte la voie vers la droite, de profil.
- Le départ plus court (50 studs) et plus lent. Encore raté : calculé à l'écran (place, longueur, hauteur en degrés, image par image), le train ne fait
  plus que 4 % de la largeur à 2,4 s, parce qu'il s'éloigne dans l'axe du regard. D'où l'idée qui reste : il CONTINUE DE TOURNER, de plus en plus large,
  et traverse le ciel de profil, de droite à gauche (10 % de l'écran à 2,6 s), avant de rapetisser jusqu'à l'étoile.
- Du coup il montre son autre flanc : elle court à l'autre fenêtre pour continuer à faire signe (toujours celle du côté de celui qui regarde).
- À la fenêtre, elle était aussi grande que le wagon et posée devant : ramenée à 0,92 k, et on ne voit plus que son buste.
- Les wagons deviennent pleins dès qu'elle est à bord : là-haut, ils ne cachent plus personne.
- L'étoile est peinte sur la plaque de la nuit (une particule de Roblox ne dépasse pas 10 studs) : le coin de nuit se referme, et de ce point elle naît.

## Tour 3 (le ciel refait, vu en vrai rendu ; les rendus attendaient leur tour, d'où `etude/apercu.py`, un aperçu sans Blender)
- Bon : lever la tête sert à quelque chose. Le train tourne au-dessus du tueur, file de profil vers le coin de nuit, la traîne des rails dessine son
  virage, l'étoile naît du dernier point de nuit.
- Mauvais : à la fenêtre, elle avait l'air assise sur le toit. Elle dépassait trop, et le tueur la voit d'en dessous. Maintenant : plus petite (0,80 k), plus
  basse, la taille coupée par l'appui, penchée de 35° vers le dehors, la tête relevée vers lui.
- Mauvais : l'étoile restait petite, et la nuit s'éteignait trop tôt derrière elle. L'éclat est deux fois plus grand, et la nuit tient 0,3 s de plus pour qu'il se
  détache dessus.
- Banc, 600 places au hasard : la nuit mordait d'un demi-stud dans un mur (16 rayons autour d'elle au lieu de 8).

## Tour 4 (sous un plafond, de côté, à 40 studs, contre un mur, à 2 studs, en l'air, en glissade)
- De côté, c'est peut-être le plus beau : le train arrive de face dans la nuit, et la courbe se lit en entier. À 40 studs, l'hélice se comprend tout de suite.
- Sous un plafond de 9 studs la voie est presque plate, mais on comprend : il passe autour d'elle, la prend, entre dans le second rond, et l'étoile s'allume là.
- Ressemble-t-il à un autre finisher ? SERAPH, DAWNLOTUS : elle monte seule, dans une colonne claire ; NOVA : elle explose. Ici elle ne monte jamais seule,
  rien n'éclate, et la couleur est l'orange sur fonte noire. Le train du couteau passe droit et au ras du sol ; celui-ci tourne et s'envole.
- A-t-il du poids ? Oui par la fonte pleine, les roues, le dévers et le ralentissement dans la côte.
- À la taille la plus petite (hélice de 3,4 studs, deux murs à 3 studs), sa main effleure la locomotive pendant une image (0,25 stud). Gardé : il faudrait
  rendre la main à ONE WAY TICKET, qui joue déjà une fois sur cinq dans les tirages au hasard.

## Tour 5 (dernier)
- Équité recomptée : un adversaire derrière l'hélice restait caché 0,27 s, à cause des fenêtres allumées. Vitres à 0,50 au lieu de 0,60 : 0,25 s au plus.
- De nuit (dernière rangée de `4_cas_difficiles.jpg`) : c'est là que la voie et l'étoile sont les plus belles.
- Le film n'est pas fait : rendu arrêté à la demande du pilote pour libérer la file. `etude/film.py` l'assemble à partir des images d'`etude.py`.
