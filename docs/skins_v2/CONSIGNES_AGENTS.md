# Consignes communes aux agents (skins v2, 2027-01-02)

1. Lis [DIRECTION_ARTISTIQUE.md](DIRECTION_ARTISTIQUE.md) en entier, puis les contrats cités par ta mission. Concentre-toi uniquement sur ta part et pousse-la au maximum.
2. **Tu n'écris que dans ton dossier.** Jamais `src/`, jamais Roblox Studio (aucun outil `mcp__Roblox_Studio__*`), jamais le Blender ouvert du user (aucun outil `mcp__blender__*`), jamais `git`, aucun envoi, rien de payant, rien de téléchargé, aucun autre agent lancé. Le pilote fait tout ça.
3. Dépôt **public** : aucune image, vidéo ni son venant des références dans ton dossier ; planches de comparaison avec la vidéo ou la photo → `C:/Users/User/Documents/SixShots_fichiers_prives/skins_v2/<ta mission>/`. Aucune donnée personnelle, aucun nom d'un autre jeu.
4. **Blender** : seulement `bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh <script.py> [-- arguments]`, en tâche de fond (il attend son tour : plusieurs agents se partagent le PC, 16 Go de mémoire). **Un passage = une minute au plus** : EEVEE, 960 x 540 pour juger, pleine taille à la fin seulement ; groupe plusieurs vues dans un seul lancement ; jamais de Cycles au-dessus de 64 échantillons. Le disque n'a que 14 Go de libres : pas de caches, pas de dizaines de rendus gardés.
5. Python : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B <script>` (numpy, OpenImageIO ; pas de PIL ni scipy). ffmpeg : `/c/Users/User/AppData/Local/Medal/recorder-2651.4580.1/ffmpeg7.exe`.
6. N'arrête aucun programme que tu n'as pas lancé toi-même. Une commande longue se découpe et se lance en parallèle quand ça n'étouffe pas le PC.
7. `JOURNAL.md` dans ton dossier, à jour à chaque étape (état, décisions, pièges, reste à faire) : on doit pouvoir te relancer avec ce seul fichier. Scripts relançables. Si tu attends quelque chose d'un autre agent, avance sur le reste et regarde son journal de temps en temps.
8. Autocritique **sur images** (ou sur mesures pour les sons) : à la taille du jeu d'abord, au soleil et à l'ombre ; refais ce qui est « à peu près ».
9. Réponse finale au pilote en 15 lignes au plus : livré, moins réussi, pas vérifié. Des faits.

## Qui fait quoi, et où

| Mission | Dossier |
|---|---|
| Couteau SWITCHBACK (modèle, cartes, icône, couleurs) | `blender/skins_v2/switchback/couteau/` |
| Sheriff SWITCHBACK | `blender/skins_v2/switchback/sheriff/` |
| Couteau ANDROMEDA | `blender/skins_v2/andromeda/couteau/` |
| Sheriff ANDROMEDA | `blender/skins_v2/andromeda/sheriff/` |
| Gestes des couteaux (relevé vidéo, module) | `blender/skins_v2/switchback/gestes/`, `blender/skins_v2/andromeda/gestes/` |
| Gestes des Sheriffs | `docs/skins_v2/gestes/switchback/`, `docs/skins_v2/gestes/andromeda/` |
| Finishers | `docs/skins_v2/finishers/{folded,fanned_out,event_horizon,constellation}/` (les « 5 kills et plus » dans le dossier du normal) |
| Sons des deux skins | `audio/skins_v2/switchback/`, `audio/skins_v2/andromeda/` |
| Tirs de tous les skins | `audio/tirs/` |
| Couleurs du QUICKDRAW | `blender/skins_v2/quickdraw_couleurs/` |

Noms dans le jeu : couteaux `KnifeMesh_Switchback`, `AnimsSwitchback`, `FinisherSwitchback`, `SwitchbackEffets` ; Sheriffs `SheriffMesh_Switchback`, `AnimsSheriffSwitchback`, `FinisherSheriffSwitchback`, `SheriffSwitchbackEffets` ; pareil avec `Andromeda`. Un nom de geste contient toujours le nom du skin (`sortieSwitchback`, `sortieSheriffSwitchback`).
Préfixes des sons : couteau `KS_` / `KA_`, Sheriff `SS_` / `SA_`.
