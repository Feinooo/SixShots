# JOURNAL : « PLANTED » (couteau BLACKTHORN, EPIC)

Les outils communs aux deux finishers (formes, mailles, FBX, banc, planches) vivent dans ce dossier ; « ROPED IN » a son journal à lui dans `../roped_in/`.
Banc hors Roblox : `etude/banc.py planted <dossier de travail> [court]`, images : `etude/planches.py`, tout d'un coup : `etude/tout.sh`.

## OÙ J'EN SUIS
- [x] forme du Bowie relevée au pixel sur la photo (contours), 1 961 triangles pour les 11 objets
- [x] module écrit, passe le banc (472 situations : murs, plafond, couloir, en l'air, glissade, hasard, kills refusés, 4 kills en 2 s)
- [x] forme calée sur celle de l'atelier couteau (« VOLUMES PRÊTS ») : écart moyen 0,001 à 0,004 stud, 0,0125 au pire
- [x] FBX, NOTES.md, `couleurs.json` (les 4 couleurs, d'après `palettes_blackthorn.py`), planches, film
- [ ] à voir dans Roblox (le pilote)

**INSTANTS FIGÉS** (2027-01-02) : `fiche.json`, partie « instants ». Impact 0,22 ; disparition 0,40 ; reflet 0,70 ; départ 1,04 ; fin 1,50.

## Tours d'autocritique (sur images, à la taille du jeu)
1. La lame était cachée derrière la victime au moment du choc ; le sol n'éclatait presque pas ; couteau trop petit. -> la victime part à gauche, dalles et poussière plus fortes, échelle 1,16 au loin et 0,90 tout près.
2. Près des murs : bras dans le mur, poussière trop large. -> deuxième pose « serrée » (bras devant), poussière selon la place, elle ne fait la roue que s'il y a la place.
3. L'adversaire derrière restait caché jusqu'à 0,42 s (nuages jamais comptés par la mesure). -> mesure refaite, nuages raccourcis.
4. Rendu Blender des vrais FBX : les dalles du dessous étaient noires. -> sommets éclaircis ; la roue part 0,03 s après le choc (un pied entrait dans le sol).
5. Tueur à 2 studs : copeaux et nuage énormes devant l'œil. -> deux fois plus petits de près, ils partent vers le fond, translucides à moins de 3 studs. Adversaire caché : 0,24 s au pire.
6. La dernière bouffée dépassait la fin quand le jeu tourne lentement ; neuf teintes repères au lieu de huit. -> corrigé (les fissures prennent la teinte de la garde, assombrie).
