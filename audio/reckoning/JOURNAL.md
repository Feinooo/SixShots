# RECKONING : journal des sons (pour reprendre)

- [22/12] Lu : contrat, direction artistique, outils (watergun_sons, basique_sons, wyrmfire_sons), requiem_sons, Seraph (epic_v2).
- Plan : `analyse.py` (mesures des références et des nôtres) -> `reckoning_sons.py` (timbres : maillet, cuivres, chœur, chaînes,
  plateau, pierre, cire, lumière, grave) -> 3 tours d'auto-critique -> `SONS.md`, `COMPTE_RENDU.md`.
- [22/12] `reckoning_sons.py` v1 écrit (tous les timbres + 15 sons). Suite : lancer, mesurer, équilibrer (--couches).
- [22/12] v1 rendue (1 min pour tout). Constats : maillet trop grave (58-65 % < 200 Hz sur kills 1-2 : risque « grosse caisse »), chœur
  trop fort au kill 4, kill 5 pas au-dessus du 4 en pointe (limiteur au plafond), quelques instants hors ±10 ms à regarder.
- [22/12] Tour 1 : maillet resserré (contact de 0,4 ms, moins de grave), salle réduite (envoi 0,3-0,4 : le coup reste sec), cuivres adoucis (fc1, pente), équilibre des kills. Outils : essai3.py (enveloppes ms par ms face aux autres skins), outils_vue.py (spectro log).
- [22/12] Tour 2 : sentence (maillet devant l'accord), lumière plus soufflée, pierre sans hauteur, justesse vérifiée (essai4.py : ±7 cents), tonalité du kill 1 = 15-20 dB (Requiem 55, Seraph 43 : pas une cloche), sceaux comptables (creux de la musique), tous les moments < 10 ms. Reste : tour 3 (vue de chaque PNG, comparaison Requiem/Seraph, SONS.md, COMPTE_RENDU.md).
- [22/12] Tour 3 en cours : kill 3 = ré-la puis mi-si (fa-do rappelait l'accord du RQ_Kill_3), cuivres qui reculent puis regonflent et lâchent la note, sceaux plus vifs.
- [22/12] Tour 3 fini. Défauts trouvés en mesurant hors des fenêtres : chœur de l'Attente_Oeil qui débordait sur le « tac » (corrigé). La trompette de la sortie
  était bien placée (isolée : 0,619) ; c'est la mesure dans le mélange qui hésite. Kills 4 et 5 baissés un peu (rester sous le Hollyquill).
- [22/12] LIVRÉ : 15 WAV + PNG, SONS.md, COMPTE_RENDU.md. Les essaiN.py cités plus haut sont supprimés, tout est dans `verif.py`. Outils : analyse.py (niveaux ref|rk),
  outils_vue.py (spectrogramme log). Reste : l'écoute par un humain. Pour rééquilibrer : `NIVEAUX` dans reckoning_sons.py, puis `python -I reckoning_sons.py <nom>`.
- [22/12] RETOUCHE demandée par le pilote (Kill_4 et Kill_5 seulement, les 13 autres WAV vérifiés identiques par empreinte). Kill 5 réécrit en trois temps (coup / vide / accord qui
  s'ouvre / second appui à 0,55 / chute en deux pentes), saturation finale 1,7 -> 1,2, limiteur ≤ 3 dB. Kill 4 : trompettes plus sombres et creusées sous les sceaux, poids au chœur et aux
  trombones, sceaux densifiés, moins de fragments. Outil ajouté : `relief.py` (vide après le coup, facteur de crête, émergence des sceaux).
