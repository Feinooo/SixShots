# Journal : sons du Sheriff BIG CATCH (pour reprendre si coupé)

**État : TERMINÉ (1er janvier 2027).** 14 .wav + 14 .png + SONS.md + contacts.json + COMPTE_RENDU.md. Reste : une écoute humaine, puis le branchement (le pilote).

- Lu : direction artistique (§0, §2), contrat des sons, contrat du Mosquito (§1, §4, §5), script et SONS.md du couteau, boîtes à outils (outils_sons, watergun), Pirate.
- Relancer : `python -I -B sheriff_bigcatch_sons.py [noms]` ; `--couches`, `--md`, `--verif`. Deux générations donnent des .wav identiques.
- Choix : fa = note de la maison (le petit bois du couteau est à 700 Hz) ; recharge fa sol la do ré fa ; kills la do ré fa sol (plus haut : au combat il faut du clair).
  Le pop a des harmoniques impaires (tuyau fermé = creux). À vide il descend. Aucune eau en nappe : des gouttes isolées seulement.
- v1 : trop sourd (centre 316 Hz sur le tir, 386 sur le kill 1), chien à 82 % sous 200 Hz, limiteur à 9 dB. Le user avait refusé les kills du Pirate V1 pour ça (graves et mats).
- Tour 1 : tout réglé à la sonie de chaque élément (`niv`), couche de vernis dur (« tock »), plus d'acier.
- Tour 2 : pop tenu jusqu'au bout de sa montée (c'est la fin qui passe sous la détonation), kills une marche plus haut, frétillement et nageoires remontés, chien moins grave.
- Tour 3 : mâchoire du tir +2 dB, la gueule mord l'acier (kills), vrai silence avant le CLAC (-93 dBFS), coups du dedans remontés.
- Tour 4 : harmoniques du pop renforcées (téléphone), CLAC géant plus long et plus creux, pointes des kills décalées de 1 à 2 ms pour ne plus s'empiler.
- Tour 5 : cran : le bois part un peu haut et retombe (il sonnait comme un bip, et sa fin était coupée) ; les trois nages ont chacune leur mouvement.
- Tour 6 : crans des kills plus clairs, niveaux sortie / inspection / attentes, PLOC du finisher juste sous le CLAC.
- Limites des mesures : « sous la détonation » est jugé avec une détonation de synthèse. Un souffle est mesuré à son sommet, cherché à 45 ms de l'instant demandé.
- Si le user n'aime pas : pop -> `pop` (`vernis`, `levre`, `corps`) ; crans trop chantants -> le gain .58 dans `cran` ; kills trop forts -> `CIBLES` ; rot -> `rot` et son niveau (-7) dans `finisher`.
