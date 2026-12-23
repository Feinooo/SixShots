# Journal « MOSQUITO » (sons), pour reprendre si coupé

**État : TERMINÉ (23/12).** 15 .wav + 15 .png + SONS.md + COMPTE_RENDU.md. Reste à faire : une écoute humaine, puis le branchement en jeu (pas mon travail).

- Lu : contrat, direction artistique, annexe §6, watergun / basique / wyrmfire / dawnlotus / reckoning (scripts, SONS.md, journaux).
- Relancer (python de Blender 5.3) : `python -I moustique_sons.py [MQ_Kill_5 ...]` ; `--sans-md`, `--md` (SONS.md seul), `--couches` (énergie par couche),
  `--verif` (bords, aigus, couleur contre Dawnlotus / Requiem / Reckoning). Le tout ≈ 17 s en 4 processus. Deux générations = fichiers identiques.
- Choix de départ :
  - outils importés tels quels : `basique_sons.py` (bs), `watergun_sons.py` (ws), `dawnlotus_sons.py` (dl : mesures, niveaux, détecteur aveugle).
  - les ailes battent à si b1 (58,3 Hz) et fa2 (87,3 Hz) : le froissement chante la quinte. Du souffle modulé, jamais une note tenue ; < 0,5 s (le code refuse plus long).
  - les 6 ampoules ont chacune LEUR note (ré b, mi b, fa, sol b, la b, si b) : les mêmes à la recharge et à l'inspection.
  - sérum = résonance de tube qui monte + verres accordés qui s'allument au passage ; pas de bulles (paille, bouche).
- v1 : dards trop faibles, limiteur à fond sur les 5 kills, kill 5 moins fort que le 4 en RMS, sérum bosselé, essaim du Finisher en nappe, déploiement trop fort à l'inspection.
- Tour 1 : dard densifié (saturé seul), sérum lissé, accord d'ailes (souffle dans des nervures si b - fa), essaim en individus, gorgées de la Reine remontées.
- Tour 2 : thorax creux sous la pointe (le grave ne porte plus tout), cœur avec plus d'octave (petits haut-parleurs), sortie en deux vagues, éclatements moins sourds.
- Tour 3 : coups ronds avancés de 45 % de leur retard (cœurs, frissons, gorgées dans les ±10 ms), limiteur presque inutile.
- Tour 4 : la mesure « battement continu » donnait 0,90 s dans le Finisher (= bourdonnement) : cinq passages séparés, 0,39 s. Thorax accordé. Inspection rééquilibrée.
- Tour 5 : queue du kill 5 qui décroît, nuée de la Reine audible après l'éclatement, Sortie éloignée du Reckoning (verre, ailes accordées), mesure « surface sonore ».
- Tour 6 : contrôle croisé des niveaux : kills 3 à 5 trop bas en RMS sous le Reckoning, remontés ; montée strictement croissante.
- Pistes si le user n'aime pas : ailes trop présentes -> gains de `ailes` / `deploiement` / `accord_ailes` ; dard -> `dard(coque, thorax, plein)` ; niveaux -> `NIVEAUX`.
