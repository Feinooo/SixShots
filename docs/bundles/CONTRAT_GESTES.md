# Contrat des gestes : les modules d'animation des 3 Sheriffs

Un agent par Sheriff. À lire d'abord : [DIRECTION_ARTISTIQUE.md](DIRECTION_ARTISTIQUE.md) (§0, ta partie : « ce qui vit », gestes, série), puis, **en entier** :

1. `src/ReplicatedStorage/SkinsPremium.lua` (ce que le jeu demande à un module de skin) et `src/ReplicatedStorage/OutilsPremium.lua` (la boîte à outils) ;
2. **les modules modèles** : `src/ReplicatedStorage/AnimsPirate.lua` (le plus récent, à suivre dans sa forme) et `src/ReplicatedStorage/AnimsMosquito.lua` (ailes, mosquito posé) ;
3. le module du **couteau** jumeau : `src/ReplicatedStorage/AnimsMonarch.lua`, `AnimsBigCatch.lua`, `AnimsLastTrain.lua` (mêmes états de série, mêmes effets, mêmes couleurs : à reprendre) ;
4. `fiche.json` du Sheriff (`blender/bundles/<...>/sheriff/`) : pivots, repères, géométrie des bielles ; et ses rendus.

Le pilote installe, envoie, teste en jeu et commite. **Tu n'écris que dans `docs/bundles/gestes/<wingbeat | bigcatch | lasttrain>/`.**

## Les noms

| Sheriff | Module | Modèle |
|---|---|---|
| `Wingbeat` | `AnimsSheriffWingbeat` | `SheriffMesh_Wingbeat` |
| `BigCatch` | `AnimsSheriffBigCatch` | `SheriffMesh_BigCatch` |
| `LastTrain` | `AnimsSheriffLastTrain` | `SheriffMesh_LastTrain` |

`AnimsMonarch`, `AnimsBigCatch`, `AnimsLastTrain` sont les modules des **couteaux** : ne les touche pas. Donne à ta banque de sons, à tes attributs et à tes dossiers des noms qui commencent par `Sheriff<Id>`, pour ne jamais marcher sur ceux du couteau.

## Les règles

- **Même arme que les autres en jeu** : durées (`SORTIE` 0,85 s, recharge 2,00 s, chien, délais de tir), recul, trajet de la main pendant la sortie et la recharge, position en visée : repris des modules modèles sans y toucher. Tu n'ajoutes que ce qui bouge **sur** l'arme, et l'inspection.
- **Visée** : rien ne dépasse la ligne de mire ni ne traverse le milieu de l'écran, même pendant un tir en rafale. Aucune particule à moins de 150 px du réticule. Le tir en visée a la version réduite de chaque effet.
- **Jamais de pose bloquée** : un geste interrompu (tir, recharge, changement d'arme, mort) se remet en 0,12 s au plus. L'inspection se relance en boucle avec V sans saut. Toutes les poses reviennent exactement à 0.
- **Inspection** : main droite seule, l'arme ne quitte jamais la main, jamais le canon pile dans l'axe de l'œil, jamais dans le bras.
- **Coût** : aucune création de pièce pendant un tir ; les pièces d'effet sont fabriquées une fois et réutilisées ; rien à faire quand l'arme n'est pas en main ; 20 particules vivantes au plus au repos.
- **Mains des autres joueurs** : même module, sans particules ni sons d'ambiance au-delà de ce que font les modules modèles.
- **Couleurs** : `local Color3 = require(...CouleursSkins).pour(script)`, et des constantes nommées (au plus 10 teintes repères, listées dans `NOTES.md` avec leur rôle).
- **Sons** : la table `M.SONS` avec des ids à 0 et le nom du fichier en commentaire : le pilote les remplira. Les contacts visibles tombent sur les moments de `audio/bundles/<...>/contacts.json` (à ±15 ms).

## Ce que tu livres

`AnimsSheriff<Id>.lua` ; `simuler.py` ou un banc (modèle : `blender/couteaux/monarch/gestes/` et `docs/couteaux/finishers/monarch/etude/banc.py`, qui chargent le vrai module dans la LuaJIT d'OBS) qui prouve : le module se charge, chaque geste va au bout et revient à 0, **aucune collision** de pièce (ailes,
nageoires, bielles) à aucune image, rien au-dessus de la ligne de mire en visée ; `planches/` : des images de chaque geste vues par la caméra du jeu (au moins 8 instants par geste ; Blender par `bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh`, un seul à la fois, tâche de fond) ; `NOTES.md` (réglages, teintes
repères, à essayer en jeu, pas vérifié) ; `JOURNAL.md`.

**Au moins 3 tours d'auto-critique sur les planches** : est-ce que ça vit ? est-ce que c'est lourd ou mou ? est-ce que le geste raconte quelque chose ? est-ce que ça gêne pour viser ? Réponds au pilote en 15 lignes au plus.
