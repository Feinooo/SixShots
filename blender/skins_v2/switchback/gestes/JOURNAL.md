# JOURNAL : gestes du SWITCHBACK

Commande : `docs/skins_v2/DIRECTION_ARTISTIQUE.md` §0 et §1, règles `docs/skins_v2/CONSIGNES_AGENTS.md`. Le user veut EXACTEMENT les gestes de sa vidéo (sortie 1, inspection 1, les deux coups).
Vidéo et planches : dossier privé `SixShots_fichiers_prives/skins_v2/` (`reference/`, `gestes_switchback/`), jamais ici.

## OÙ J'EN SUIS
- [x] relevé des 4 gestes, `contacts.json`, générateur, simulateur, contrôle, `NOTES.md`, 5 planches vidéo / vrai module
- [x] **MODULE PRÊT** (2027-01-02, 04:55) : `AnimsSwitchback.lua`, `controle.txt` = « À VOIR : rien » (zéro traversée, fins à 0, durées, contacts, 1281 images comparées au vrai code du jeu)
- [ ] son `KS_Inspect.wav` fait sur la version 1 de `contacts.json` : le souffle de l'arc 2 arrive environ 0,03 s trop tard (les clacs sont justes)
- [ ] remarques du pilote après l'essai en vraie partie

## SI JE SUIS RELANCÉ
Lire `NOTES.md`. Changer un geste = `choregraphie.py`, puis `placer_main.py`, `gestes.py`, `controler.py`, `comparer.py`.
Pas encore regardé en images avec les dernières pistes : attentes A et B, coupe après un kill, arcs des kills 1 à 5 (contrôlés par calcul seulement).

## DÉCISIONS DU PILOTE
- Modèle exporté TRANCHANT EN HAUT, aucun demi-tour dans le module. Manche tenu = `MancheB` (côté dos), manche libre = `MancheA` (côté éperon). Pivots vérifiés sur `../couteau/JOURNAL.md`.
