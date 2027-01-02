# JOURNAL : gestes du karambit ANDROMEDA (agent gestes, 2027-01-02)

Dossier : `blender/skins_v2/andromeda/gestes/`. Rien touché ailleurs, sauf les planches de comparaison (dossier privé `SixShots_fichiers_prives/skins_v2/gestes_andromeda/`).

## Étapes
- [x] lectures, images extraites (dossier de travail temporaire, pas dans le dépôt)
- [x] relevé des quatre gestes : 169 images pointées à la main (`releve/reperes.json`), mouvement calculé (`releve/reperes.py` -> `releve/trajectoires.json`), vérifié à l'oeil en superposant le contour
- [x] `choregraphie.py` + `gestes.py` -> `AnimsAndromeda.lua`, `contacts.json` (dans les mots de l'atelier des sons)
- [x] `simuler.py` adapté, `apercu.py` (aperçu sans Blender), `comparer.py` (référence et jeu côte à côte), `controler.py`, `verif_moteur.py` (le vrai module dans la LuaJIT)
- [x] main qui se ferme (calcul du chemin du poing), planches finales (dossier privé), `NOTES.md`

## Ce que la référence montre
- **Au repos, le plat est presque couché** : on voit la tranche du dos, la pointe part vers l'avant. Notre couteau, lui, montre son plat (tenue du user). Le raccord se fait en douceur au début et à la fin de chaque geste.
- **Sortie** : la main monte du bas à droite, le karambit pend sous l'index, un tour complet autour de l'index, puis il se couche derrière le poignet et la main se pose à plat.
- **Inspection** : la main plonge, remonte paume vers soi, tour autour de l'index, le manche tombe dans la paume ; longue pose ; la main se retourne, second tour comme dans la sortie, et pose.
- **Coup 1** : la main disparaît et réapparaît en bas à gauche (coupe franche) ; revers de gauche à droite, paume vers soi, anneau à droite, lame à gauche pointe en haut ; retour par le bas à droite.
- **Coup 2** : la main plonge, le poing se dresse (anneau en haut), monte et sort par le haut, lame en bas à gauche ; il y reste, puis redescend.
- **Ralenti** : les coups de la référence sont environ deux fois plus lents que les nôtres (14 images, 0,47 s pour traverser l'écran). La sortie et l'inspection sont à vitesse normale.

## Tours d'autocritique (sur les comparaisons)
1. Sortie, couteau : l'orientation était fausse pendant 4 images où le couteau est de profil (images 23 à 28) : repères de plus sur le manche, calcul refait en trois étapes (raide, puis libre).
2. Inspection : premier tour trop gros, la lame sortait à droite (notre perspective est plus forte) : couteau éloigné pendant ce tour, ramené de 45 px.
3. Coups : descente du coup 2 trop timide, lame du coup 2 trop à droite (elle ne passait pas au centre), coupe après un kill arrêtée au milieu de l'écran : les trois corrigés.
4. La main qui se ferme : la lame traversait l'avant-bras pendant 3 à 9 images. Le chemin du poing est maintenant calculé pour que le couteau disparaisse DERRIÈRE le poignet, comme dans la référence.
5. Coup 1 : l'avant-bras venait de la droite et couvrait l'anneau ; avec une épaule à gauche (`epaule`, retouche conseillée dans `NOTES.md`), le geste est celui de la référence. La lame traînait au bord droit
   de 0,2 à 0,45 s alors que la référence a quitté l'écran : la main sort vraiment.
6. Inspection : le couteau descendait jusqu'à 118 % de l'écran à la fin et 104 % dans la paume : 96 % et 91 % maintenant.
7. Traînée : douze étoiles éparpillées, on ne lisait pas de tour ; vingt-six, plus courtes : un arc net. Les étoiles de l'attente B étaient sur le manche, donc cachées dans le poing : anneau, collier, lame.
