# Contrat des finishers : les 3 Sheriffs des bundles

Un agent par finisher (METAMORPHOSIS ; GULP ; ONE WAY TICKET ; NIGHT EXPRESS). Chacun fait **les objets 3D, les images de particules, le module Lua et son banc d'essai**. À lire d'abord :

1. [DIRECTION_ARTISTIQUE.md](DIRECTION_ARTISTIQUE.md) (§0, ta partie, §4, §5) ;
2. **les livraisons modèles**, à suivre de bout en bout : `docs/couteaux/finishers/monarch/` et `docs/couteaux/finishers/lasttrain/` (`NOTES.md`, module, `*.py`, et surtout `etude/` : le banc qui fait tourner le VRAI module hors de Roblox, les situations,
   les planches d'images) ;
3. `src/ReplicatedStorage/OutilsPremium.lua` en entier (la boîte à outils : `finisher`, `libre`, `libreVers`, `plafond`, `ombre`, `cacherCorps`, `bougerCorps`, `voile`...), puis deux finishers de **Sheriff** : `FinisherPirate.lua` et `FinisherMosquito.lua` (c'est leur format qu'il faut :
   il diffère de celui des couteaux), et `src/StarterPlayerScripts/Finishers.client.lua` (qui appelle quoi, quand).

Le pilote fait les envois, l'installation, Studio, git et les tests en jeu. **Tu n'écris que dans `docs/bundles/finishers/<metamorphosis | gulp | one_way_ticket | night_express>/`.** Ne modifie aucun fichier du jeu : si `OutilsPremium.lua` doit changer, écris-le dans tes notes.

## Les noms

| Finisher | Module | Modèle d'effets (dans ReplicatedStorage) | Son |
|---|---|---|---|
| METAMORPHOSIS | `FinisherSheriffWingbeat` | `SheriffWingbeatEffets` | `SW_Finisher` |
| GULP | `FinisherSheriffBigCatch` | `SheriffBigCatchEffets` | `SB_Finisher` |
| ONE WAY TICKET | `FinisherSheriffLastTrain` (série 1 à 4) | `SheriffLastTrainEffets` | `SL_Finisher` |
| NIGHT EXPRESS | `FinisherSheriffLastTrainNuit` (5 et plus ; appelé par le précédent) | le train existant, `LastTrainEffets`, **réutilisé tel quel** | `SL_Finisher_Special` |

Attention : `MonarchEffets`, `LastTrainEffets`, `FinisherMonarch`, `FinisherBigCatch`, `FinisherLastTrain` existent déjà, ce sont ceux des **couteaux**. Ne les écrase pas, ne les modifie pas.

## Les règles

- **Instantané** : le kill part au clic. Rien ne retarde la mort, le score, ni le corps. `eclat` (le moment où le corps a disparu) est celui de la direction artistique. Si le serveur refuse le kill, tout disparaît d'un coup et le corps revient entier.
- **Équité** : rien ne cache un adversaire plus d'un quart de seconde ; rien n'aveugle ; aucune secousse de caméra ; aucune pièce ne touche, ne pousse, ne bloque, n'est cliquable (`Anchored`, sans collision, requête, contact ni ombre). Ce qui est large est translucide ou rapide.
- **Jamais à travers un mur, un plafond, un sol.** Les cas à passer au banc : plein air, mur à 7, 3 et 1,5 studs de chaque côté, couloir, plafond bas, victime en l'air, victime glissée, avatar trapu ou très grand, tueur à 2 studs, à 40 studs, interruption, modèle manquant, quatre kills en deux secondes.
- **Aucun sang**, aucun choc sur le corps, rien qui se plante, aucun voile ni halo **rouge** sur la victime, quelle que soit la couleur du skin. Humour et élégance.
- **Coût** : 45 pièces au plus (30 pour GULP), 6 000 triangles au plus, 60 particules vivantes au plus, 1 lumière sans ombre ; une seule fonction par image (`f.maj`), un seul `BulkMoveTo` ; version allégée quand deux effets ou plus sont en cours (`f.lod`). Tout est détruit à la fin.
- **Objets pleins et peints**, qui ont du poids. Pas de fil de fer, pas de facettes transparentes, pas de vapeur en maillage. Le néon du jeu pousse l'orange au jaune : s'en servir peu.
- **Couleurs** : `local Color3 = require(...CouleursSkins).pour(script)` en tête, et des constantes de couleur nommées (au plus 8 teintes repères, listées dans `NOTES.md` avec leur rôle), pour que les 4 couleurs du skin teintent tout. Les couleurs de sommet qui doivent changer sont en gris neutre, teintées par `Color`.
- **Textes** : ONE WAY et N° 5 font partie de l'image du billet (anglais, comme le jeu). Aucun autre texte.
- Textures de particules : PNG blanc ou gris, fond transparent, 256 px, faites par script. Rien de téléchargé, rien de payant.

## Blender

Seulement en arrière-plan, **toujours par** `bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh <script.py> [-- arguments]` (3 au plus sur le PC, il attend son tour : tâche de fond), un seul à la fois pour toi. **Tu n'ouvres pas le Blender du user.** Objets à la vraie taille
d'usage ou à 1, avec les trois `Marqueur_Origine`, `_Haut`, `_Avant` que lit `O.gabarits`.

## Ce que tu livres

`<Module>.lua`, `<Modele>_Effets.fbx` et le script qui le fabrique, les PNG, `fiche.json`, `etude/` (banc, situations, planches `1_ecran_du_tueur.jpg`, `2_a_40_studs.jpg`, `3_de_cote.jpg`, `4_cas_difficiles.jpg`, un film court), `NOTES.md` (même plan que les modèles : quoi poser, ids à mettre, réglages, coût mesuré, à essayer en jeu, vérifié et pas vérifié, teintes
repères), `JOURNAL.md` tenu au fil de l'eau.

**Au moins 4 tours d'auto-critique sur images.** À chaque tour : comprend-on la blague en une seconde, du point de vue du tueur, à 14 studs ? est-ce que ça donne envie de refaire un kill ? est-ce que ça ressemble à un finisher déjà dans le jeu ? est-ce que ça a du poids, ou est-ce un tas de formes ? Refais ce qui est « à peu près ».

Quand c'est fini, réponds au pilote en 15 lignes au plus : livré, moins réussi, pas vérifié.
