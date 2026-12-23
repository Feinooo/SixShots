# Journal : Sheriff MOSQUITO

## État (à jour au fil de l'eau)
- [x] Lu : contrat, direction artistique, annexe du user, contrat commun, skill blender-armes, scripts du Reckoning, commun_basique.py
- [x] outils_mosquito.py, matieres_mosquito.py, build_mosquito.py, suite_mosquito.py (contrôles, études, rendus d'aperçu)
- [x] Géométrie : 19 909 triangles, 0 erreur, 0 collision, visée dégagée, bras ≥ 14 mm (tour 10)
- [x] livrer_mosquito.py (UV, cuisson 5 cartes, FBX, .blend, triangles.txt) : passé une première fois, 0 erreur ; relancé après le tour 12 avec tous les rendus finals
- [x] montage en direct dans le Blender ouvert du user (scène « Mosquito_Sheriff » à côté de sa scène, intacte ; rien d'enregistré ; verrou rendu)
- [x] verifier_fbx.py : FBX réimporté seul, 47 poses rejouées depuis fiche.json, 0 contact, 0 erreur (à repasser après chaque export)
- [x] comparaison avec RGX Crimson, Requiem, Reckoning, Gaia, Crimsonite, Valkyrie, Dawnlotus : silhouette unique (ailes, crosse annelée, bosse)
- [x] rendus finals regardés, COMPTE_RENDU.md écrit : LIVRAISON COMPLÈTE (dernier passage : 0 erreur au contrat, 0 contact, FBX revérifié)

## Décisions de forme
1. **Le joueur voit le dos** (caméra direction (0,42 ; 0,78 ; 0,46)) : la bosse du thorax porte 5 plaques nettes (surface paramétrée, pas une
   sculpture allégée : la laque brillante ne pardonne pas les facettes) et la lumière entre elles = la membrane qui se tend quand il est gorgé.
2. **Canon = gouttière** (le vrai fourreau d'une trompe) : longue fente effilée, l'aiguille dedans, la lumière dessous en 4 gouttes ; les
   anneaux d'argent font les ponts entre les gouttes.
3. **Bouche = aiguille d'hypodermique** taillée en biseau, trou rond ; palpes à bout d'argent (vrai trait du moustique tigre).
4. **Ailes en toit** de part et d'autre du canon : la fente lumineuse reste visible entre les deux.
5. **Chien = patte arrière relevée**. Crosse = abdomen annelé. Hausse = deux élytres couchés.
6. Pattes dans le plan tangent au canon, pivot = la normale de ce plan : elles glissent le long du fourreau sans jamais y entrer.

## Tours d'auto-critique (images regardées)
- **Tour 1** : laque trop violette, oeil framboise, crosse « larve », ailes roses, palpes en défenses, chien trop long, pattes invisibles -> refaits.
- **Tour 2** : laque encore grise, facettes en triangles, bout d'aile pointu, hausse en oreilles de chat, ergot en clé plate, arcade bosselée.
- **Tour 3-4** : oeil en vrais hexagones plans grenat sombre, bout d'aile en demi-ellipse, ampoules cerclées, col plus bas ; 38 contacts trouvés.
- **Tour 5-7** : 0 contact (sens du balayage du chien corrigé, lobe écarté de 35°, plans et longueurs des pattes trouvés au calcul, encoche de
  pouce dans la plaque 2) ; hausse en élytres, chien en griffe.
- **Tour 9-10** : laque assombrie (film violet et liserés réduits), collier d'argent sur le joint thorax / abdomen.
- Grain blanc sur les ailes = bruit de rendu sous 100 échantillons (net à 220), pas un défaut du maillage.
- **Tour 11-12** (cartes cuites, concurrents côte à côte) : la laque tirait encore vers le graphite violet du Requiem -> film violet réduit, bleu nuit
  gardé ; plaques du thorax grises car prises tout entières pour des arêtes -> rayon des liserés divisé par trois. Laque enfin noire.
- **Tour 13-15** (gros plans des rendus finals) : bout d'aile pincé (le galbe ne s'éteignait pas avec la largeur), plaques « déchirées » par la normale
  dense (cuite maintenant sur les seules faces de la coque), méplat au passage du barillet (trois rayons fondus au lieu d'un), stries du chien
  du mauvais côté, haut de l'abdomen qui dépassait du collier. Tout corrigé, recuit, revérifié.

## Pour reprendre
- Tout refaire : `MQ_ETAPES=tout` (5 à 6 min) puis `verifier_fbx.py`. Essais rapides : `MQ_ETAPES=apercu MQ_PLANS=jeu,dos MQ_ECH=20 MQ_APERCU_DIR=<dossier temporaire>`.
- Marge de triangles : 91 seulement ; pour ajouter une forme, baisser d'abord `MQ_TRI_CARCASSE` (1770).
