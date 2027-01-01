# Journal « WINGBEAT » (sons du Sheriff), pour reprendre si coupé

**État : TERMINÉ (2027-01-01).** 14 .wav + 14 .png + SONS.md + contacts.json + COMPTE_RENDU.md. Reste : une écoute humaine, puis le branchement en jeu (le pilote).

- Lu : DIRECTION_ARTISTIQUE des bundles (§0, §1), CONTRAT_SONS des bundles et du Mosquito, sons et script du couteau, watergun_sons.py, pirate (script, SONS.md).
- Relancer (python de Blender 5.3) : `python -I -B wingbeat_sons.py` (tout) ; `... SW_Kill_5 SW_Sortie` ; `--sans-md`, `--md`, `--couches` (part de chaque couche), `--verif` (bords, aigus, couleur contre les autres).
- Moments : tables en MAJUSCULES en haut du script. `contacts.json` est remesuré dans les .wav à chaque génération complète.
- Importés sans y toucher : `audio/couteaux/monarch/monarch_sons.py` (métal, ailes), `audio/moustique/moustique_sons.py` (qui charge dawnlotus, basique, watergun : mesures, limiteur, mastering).
- v1 : moments justes tout de suite, mais tir à 79 % sous 200 Hz, kills ronds (centre 651 Hz) et écrasés par le limiteur, kill 5 sous le kill 4, CLAC de l'inspection au même niveau que tout le reste.
- Tour 1 : tir plus soyeux, chien en deux temps espacés de 27 ms (à 17 ms le détecteur les confondait), notes avec jumeaux désaccordés et frisson d'aile (11 fois par seconde), hiérarchie des gestes.
- Tour 2 : des aiguilles au lieu de sons (crête haute, corps maigre) : pointes arrondies au lieu d'un limiteur qui creuse derrière, battement tenu 60 ms, « toc toc » remonté à 400-850 Hz (téléphone).
- Tour 3 : tir adouci (2,5-5 kHz de 17 à 13 %), clacs feutrés et paumes sans pointe, papillon de la visite moins fort que la réponse de l'arme, notes des kills plus présentes.
- Tour 4 : du poids aux kills (3 % à 10 % sous 200 Hz), queue grave de l'envol raccourcie, tir à 10 % entre 2,5 et 5 kHz.
- Tour 5 : CLAC plus clair, soie au soleil en petits plis au lieu d'un souffle, kill 5 au-dessus du 4, la chrysalide fermée coupe le son net.
- Tour 6 : l'aile qui revient après le tir s'entend (elle était 10 dB sous les autres Sheriffs), fil de soie remonté.
- Tours 7 et 8 : accord du kill 5 plus court (il couvrait le finisher), CLAC débarrassé du bruit d'air qui le voilait, soie du retour baissée.
- Tour 9 : vrais zéros juste avant le CLAC de l'inspection.
- Limites : « mesuré » est cherché à ±10 ms (borné d'avance) ; la preuve est la colonne « à l'aveugle ». Les battements doux sont mesurés à leur sommet, 4 à 7 ms après leur début.
- Pistes si le user n'aime pas : CLAC trop sec ou trop mou -> `CLAC` (`lustre`, `corps`) ; finisher pas assez drôle -> l'écart `dt` des deux battements maladroits et `houp` ; niveaux -> `NIVEAUX`.
