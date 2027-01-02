# SWITCHBACK : notes des gestes

## À brancher (pilote)
- `AnimsSwitchback.lua` -> `src/ReplicatedStorage/`. Modèle : `../couteau/Knife_Switchback.fbx` (tranchant en haut), **aucun demi-tour** dans le module.
- Articulations du module : `Ecart -> Hausse -> Avance` (glissements du couteau dans la main) `-> Lame -> MancheA`. Manche tenu = `Corps_MancheB`, `Corps_VisB` (suivent `Avance`) ; `Teinte_Lame`, `Corps_Goujon` sur `Lame` ; `Corps_MancheA`, `Corps_VisA` sur `MancheA`. **La `fiche.json` du modèle décrit d'autres noms (`Dos`, `Paume`, `Roulis`)** : c'est le module qui compte, les pivots `AxeLame` et `AxeMancheA` sont les mêmes.
- `SONS` : 11 entrées, ids à 0, nom du fichier `KS_*.wav` en commentaire. Volumes à régler à l'oreille.
- Durées : sortie 0,85 s (prêt et main au repos à 0,60), inspection 3,90 s, attentes 1,20 et 1,40 s, coups 0,78 s.

## Relancer (`bash py.sh <script>` ici, `bash py.sh <script>` dans `releve/`)
1. Relevé (les extraits vidéo sont privés, `video.py` donne les chemins) : suivis `pister.py`, `relier.py`, `coups.py` -> `miroir.py` -> `graines.py` -> `chemin.py` (sortie, coup1, coup2, inspection en 3 parties : 70 500, 600 789, 790 9999) -> `reprise.py` -> `ouverture.py` -> `passage.py` -> `mesures.py` (les 4 tableaux .csv).
   `mesures_1.py` = première version des pistes, point de départ de `miroir`, `graines` et `chemin`. Les `brut/*.npz` suffisent pour tout ce qui suit : inutile de refaire le suivi pour changer un geste.
2. `placer_main.py` (`mains.json`) -> `gestes.py` (écrit `AnimsSwitchback.lua` ; ne jamais le corriger à la main) -> `controler.py` (`controle.txt`) -> `comparer.py <geste>` (planches vidéo / vrai module, dossier privé).

## Décisions
- Ralenti de la vidéo = 0,15x ; l'arrêt de l'inspection (1,70 s) se lit sur l'extrait à vitesse réelle.
- **Sens de profondeur** : une silhouette plate a deux lectures (vers l'oeil ou vers le fond). Départagées par la perspective et par la main qui ne saute pas (`miroir.py`, `chemin.py`, `passage.py`).
- Manche tenu caché par les doigts (inspection 0,27 à 0,43 s) : sa direction est interpolée ; lame et manche libre, visibles, sont mesurés.
- Taille 0,92 de la vidéo : nos manches sont environ 12 % plus courts, la figure serait sortie de l'écran. Tout est remonté pour que lame et manche libre restent au-dessus de 90 %.
- Coup 1 remonté de 13 % de la hauteur, coup 2 de 7 % : sinon la lame passait sous le viseur. Retour du coup 1 et descente de la sortie resserrés pour tenir dans 0,78 s et 0,60 s.
- Poing = bloc sans doigts : il se range À CÔTÉ du manche pendant les flips (`placer_main.py`), et le reprend à la fin.
- Attentes A et B, coupe après un kill : absentes de la vidéo, composées avec les mêmes flips.
- Arcs : 1 support, 11 `Beam`, 1 `ParticleEmitter` par vue, réutilisés ; 0 écriture hors geste ; masqués à moins de 46 px du viseur (écran de 1080).
