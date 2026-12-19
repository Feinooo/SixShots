# Journal — chantier « kill fantôme » (fin de partie v2, 2026-12-19)

Bug du user : dans le clip `MedalTVRoblox20261219015353437.mp4`, 3-5 s avant la fin, il tue quelqu'un (son du kill entendu)
mais pas d'animation et la cible ne meurt pas.

## Étapes
- [x] Lu `docs/fin_de_partie_v2/CONTRAT.md` et `docs/fin_de_partie/CONTRAT_COMMUN.md`.
- [x] Extraction du clip (images + audio) dans `SixShots_fichiers_prives/fin_de_partie_v2/kill_fantome/` (hors dépôt) :
  `apercu/` (1 img/s), `images/` (toutes les images de 22,5 s à la fin, 960 px), `images_18_23/` (toutes de 18,0 à 22,6 s),
  `planches/`, `zoom/`, `all_audio.wav`, `roblox_audio.wav` (+ `temps.txt` = numéro d'image -> instant).
- [x] Lu le travail du 2026-12-18 (commit 21a1ccb, `docs/fin_de_partie/kills/COMPTE_RENDU.md` et `PATCH.md`).
- [x] Chronologie image par image + mesure de l'audio. Le kill fantôme est à **19,23 s** (≈ 10,9 s avant la fin du clip
  de 30,12 s, pas 3-5 s) sur le bot **xAriax60**. Les 5 dernières secondes ne contiennent que de vrais kills.
- [x] Preuve que le serveur a bien REÇU et COMPTÉ ce tir : munitions 3 -> 2 -> 1 -> 0 puis « RECHARGEMENT » 50 ms
  après le 0 (attribut serveur « Recharge »). Donc refus dans `verifierTir` (ou dégâts bloqués), pas un tir perdu.
- [x] Analyse du code ligne par ligne (client `testerTir` / `S.killProbable` / `afficherToucheLocal` ; serveur `R.Tir`,
  `verifierTir`, `infliger`). Écart client / serveur trouvé : marges du client (passe 2, marges des membres, enveloppes,
  visibilité « point d'entrée OU centre ») contre la règle du serveur (point de la VRAIE pièce le plus proche de la ligne,
  dans SA pose). Carte SANDBAR lue dans Studio (lecture seule) : les rayons touchent 255 boîtes invisibles
  « Collisions » (les 55 meshes visibles ont CanQuery = false).
- [x] PATCH.md écrit (client : kill d'avance seulement si le coup est SÛR + annulation propre ; serveur : réponse
  « refusé » tout de suite, tirs et couteau). Ancres vérifiées uniques contre la copie de travail (script Python, hors
  dépôt) ; compilation des fichiers patchés vérifiée dans Studio (loadstring, lecture seule, rien n'est écrit).
- [x] COMPTE_RENDU.md écrit (chronologie, cause classée, correctif, tests Studio).
- Pas de TEXTES.md : aucun nouveau texte affiché.

## Notes
- Studio n'a été utilisé qu'en lecture (execute_luau sans écriture, loadstring pour compiler sans exécuter).
- Les sources de Studio diffèrent un peu du dépôt (travail en cours du pilote) : les ancres sont données contre le dépôt.

## Fin (2026-12-19)
- Vérifié : 17 ancres uniques dans le dépôt ET dans Studio ; les deux scripts patchés compilent (copie en mémoire,
  somme de contrôle = texte de PATCH.md). Outils : `SixShots_fichiers_prives/fin_de_partie_v2/kill_fantome/outils/`.
- Test sûr à 100 % de l'annulation proposé au pilote : mannequin protégé (F2 > OUTILS DE TEST) dont on retire le
  bouclier côté client seulement (T2 du COMPTE_RENDU).
- Résumé envoyé au pilote. Rien n'a été écrit dans `src/`, dans Studio ni dans git.
