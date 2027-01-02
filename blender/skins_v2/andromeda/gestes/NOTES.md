# Gestes du karambit ANDROMEDA : mode d'emploi

## Brancher
1. Copier `AnimsAndromeda.lua` dans `src/ReplicatedStorage/` (la fiche `Andromeda = { anims = "AnimsAndromeda", ... }` est déjà dans `Couteaux.lua`).
2. Poser les ids des sons dans `M.SONS` (le nom du fichier `KA_*.wav` est à droite de chaque ligne ; volumes = ceux de `audio/skins_v2/andromeda/SONS.md`). Si on relance `gestes.py`, il reprend les ids
   et les volumes déjà posés dans `src`.
3. Un geste = UN son, lancé à 0 s. `contacts.json` donne les instants forts ; il change si on change une chorégraphie : relancer alors l'atelier des sons.
   Coups : `KA_Swish_1` part à 0,080 s, `KA_Swish_2` à 0,095 s ; coupe après un kill : `KA_Swish_1` à 0,165 s puis `KA_Tour` à 0,38 s (les lames passent au centre un peu plus tard que prévu par l'atelier des sons).
4. Si le FBX du couteau change : `points_modele.py`, puis `gestes.py`, puis `controler.py`.

## Relancer (le Python de Blender, `-I -B`)
- `gestes.py` : écrit `AnimsAndromeda.lua` et `contacts.json` (5 minutes la première fois, puis `ferme.json` garde le chemin de la main qui se ferme ; on peut l'effacer).
- `controler.py [rapide]` : tous les contrôles -> `controle.txt`. `verif_moteur.py` : le vrai module et le vrai code du jeu dans la LuaJIT.
- `comparer.py` : la référence et le jeu côte à côte (sortie PRIVÉE). `apercu.py` : aperçu sans Blender.
- `releve/reperes.py` : recalcule le mouvement depuis les points pointés à la main (`reperes.json`).

## Comment les gestes de la référence sont devenus les nôtres
- **Relevé** : sur 169 images, jusqu'à 7 points du couteau pointés à la main (anneau, creux du manche, collier, pointe, dos) ; l'orientation et la place du couteau sont calculées pour tomber dessus.
  Écart moyen : sortie 6,8 px, inspection 5 px, coup 1 de 2 à 6,5 px, coup 2 de 11 px (images de 1280 x 720).
- **Report** : à chaque instant, notre couteau a la même orientation PAR RAPPORT AU REGARD et fait le même trajet à l'écran autour de sa place au repos.
- **Le repos n'est pas le même** : dans la référence, le couteau au repos est presque sur la tranche et pointe vers l'avant ; le nôtre montre son plat (la tenue voulue). Le passage de l'un à l'autre se fait en douceur
  au début et à la fin de chaque geste (0,1 à 0,3 s), quand la main se ferme.
- **Vitesse** : sortie et inspection sont à vitesse normale dans la référence (la longue pose de l'inspection, 4 s, est ramenée à 0,65 s). **Les coups y sont au ralenti, environ deux fois** (14 images, 0,47 s, pour
  traverser l'écran) : les nôtres sont ramenés à la cadence du jeu.
- **Notre main est un bloc** : pendant les tours, le poing se tient à côté de l'anneau (le doigt dans l'anneau ne peut pas se voir). Quand la main se ferme, le couteau passe DERRIÈRE le poignet, comme dans la référence ;
  le bloc s'avance donc un peu vers l'oeil pendant environ 0,1 s. Une image sur la sortie, deux sur la coupe, l'attente B et le coup 2 montrent encore la lame ou l'anneau qui entre dans le bras (`controle.txt`, partie 2).

## Coupes franches voulues
- **Coup 1** : dans la référence, la main disparaît et réapparaît en bas à gauche. Pareil ici : les pièces du couteau se remettent d'un coup (pas de fondu de 0,08 s), sinon la lame traverserait l'écran de travers.
- **1 puis 2** : le coup 2 commence pendant que la main est sous l'écran. **2 puis 1** : coupe franche, le coup 2 est encore en haut de l'écran quand le coup 1 arrive en bas à gauche.

## Retouche conseillée d'`ArenaJeu.client.lua` (le coup 1 comme dans la référence)
Dans la référence, l'avant-bras du coup 1 monte du bas à GAUCHE et l'anneau dépasse à droite. Dans le jeu, l'épaule des coups est fixe, à droite (`EPAULE_COUP`) : le bras couche par-dessus l'anneau et le geste ne se
reconnaît plus bien. `coupAndromeda1` et `coupeAndromeda` portent donc `epaule = { x, y, z, t1, t2 }` : cette épaule-là jusqu'à t1, puis celle de tous les coups à partir de t2 (la main est alors hors de l'écran).
Sans la retouche, le champ est ignoré et tout marche comme avant. Les autres couteaux n'ont pas ce champ : rien ne change pour eux. Deux lignes :
1. dans `cadreBras` (vers la l. 8963) : `local d = (EPAULE_COUP - main).Unit` devient `local d = ((S.epaule or EPAULE_COUP) - main).Unit`
2. dans le bloc COUP DE COUTEAU, juste après le calcul de `poidsBrasCoup` (vers la l. 10060) :
   `local ep = defCoup.epaule`
   `S.epaule = ep and Vector3.new(ep[1], ep[2], ep[3]):Lerp(EPAULE_COUP, doux(seg(tc, ep[4], ep[5]))) or nil`
Vérifié avec ces formules dans la LuaJIT (`verif_moteur.py`) et sur images ; pas essayé dans Studio. `simuler.SANS_EPAULE = True` montre le jeu sans la retouche.

## Ce qui diffère encore
- **Bas de l'écran** (inspection au-dessus de 90 %) : tenu, sauf de 0,18 à 0,83 s (dans la référence aussi, la main plonge au bord de l'écran et le couteau pend dessous), à 1,9 s (91 %) et de 5,35 à 5,62 s (96 % au plus).
- **Pas vu dans le vrai moteur** : lueurs, étoiles et flou ne sont jugés que sur un aperçu fait de points.
- La main gauche de la référence n'est pas faite (demande : main droite seule).

## L'état vivant
- Au repos : la planète tourne lentement dans l'anneau, le second anneau aussi, la galaxie ne bouge pas (sa peinture doit se raccorder à la lame).
- Série de kills 1 à 5 : voir `LUEURS`, `PLANETE`, `ORBITE`, `GALAXIE` en tête du module. À 5 kills la galaxie tourne ; quand la série retombe, elle finit son tour avant de s'arrêter.
- Étoiles : 26 petites pièces fabriquées une fois par vue, réutilisées ; aucune écriture hors d'un tour (vérifié). `M.nettoyer` les éteint.
- Couleurs : `CouleursSkins.pour(script)`, constantes en tête.
