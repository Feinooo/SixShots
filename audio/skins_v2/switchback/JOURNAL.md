# Journal : sons de SWITCHBACK (couteau KS_, Sheriff SS_)

## État
- [x] atelier commun `audio/skins_v2/switchback/outils_v2.py` (il ne dépend d'aucun autre dossier ; ANDROMEDA l'importe)
- [x] tous les sons dans `switchback_sons.py`, une table INSTANTS en tête
- [x] tir passé au contrôle de `audio/tirs/mesures.py` (lecture seule)
- [x] finishers calés sur les .lua des autres agents (`docs/skins_v2/finishers/*`, lus le 2027-01-02 entre 2 h 20 et 2 h 55 ; NOTES.md de FOLDED et de FANNED OUT lues)
- [x] KS_Sortie et KS_Inspect calés sur le contacts.json des gestes (version 1, 2027-01-02 3 h 08), swishs : instants de lancement dans SONS.md
- [ ] KS_Attente_A et KS_Attente_B : instants du même fichier, mais il les dit encore provisoires
- [ ] gestes du Sheriff : SS_Inspect et les deux attentes sont une proposition, l'agent des gestes s'y cale

## Reprendre avec ce seul fichier
1. Lire `contacts.json` des gestes, recopier la suite dans la liste GESTES en tête du script (et la durée dans DUREES), relancer les sons touchés par leur nom, puis `--md`.
2. Vérifier la ligne « Moments » de SONS.md : tout doit être à 10 ms près.
3. Un finisher a changé ? Même chose avec les constantes en tête de son .lua.

## Décisions
- Une note d'acier seule fait « casserole » : toujours hachée par le battement de la lame (47 à 64 fois par seconde), avec sa quinte dessous.
- Les deux clacs du tir : rien sous 430 Hz (sinon on entend trois coups de feu), et le son se retient 8 ms avant chacun.
- Kills : 1, 2, 3, 5, 7 traits, notes do fa sol ré (ni majeur ni mineur). Couteau : à partir de 0,110 s, après le choc du son commun (0,050 s).

## Pièges
- Limiteur sur un tir : il écrase le corps et n'atteint jamais la sonie voulue. Saturation douce (`limite=False`).
- Le détecteur d'attaques est aveugle : une attaque qu'il ne trouve pas est couverte par ce qui sonne avant. Raccourcir la queue d'avant marche mieux que monter l'attaque.
- Le python de Blender avec `-I` ignore les variables d'environnement : la sortie est remise en UTF-8 dans le script.
