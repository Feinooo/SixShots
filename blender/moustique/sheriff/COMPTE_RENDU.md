# Compte rendu : Sheriff MOSQUITO (LEGENDARY)

- **Forme** : thorax bossu = arrière de la carcasse (5 plaques, une lumière par kill entre elles) ; tête à deux yeux de facettes hexagonales ; trompe = canon en gouttière
  (aiguille et 4 gouttes de lumière dedans, bouche taillée comme une aiguille d'hypodermique, palpes à bout d'argent) ; barillet à 6 chambres et 6 ampoules ;
  crosse = abdomen annelé ; pontet et chien = pattes ; 4 pattes plaquées sous le canon ; 4 feuillets d'ailes nervurés. Rien ne pend.
- **Chiffres** : 19 909 triangles (budget 14 000-20 000), ailes 3 424 (3 600 au plus), 46 pièces + 16 repères, un atlas 2048, 5 cartes.
- **Contrôles** (triangles.txt) : contrat 0 erreur ; 0 contact (ailes 0-75°, barillet tourné et basculé à 80°, pattes ±10°, palpes, aiguille) ; bras ≥ 14 mm ;
  visée dégagée ailes couchées comme ouvertes ; FBX réimporté seul et rejoué depuis fiche.json : 0 erreur.
- **Pour le code** : ouverture d'aile = 18° + angle du pivot ; lobe en retard de 6° au plus ; aiguille +6 mm vers l'avant ; pattes : positif = elles s'agrippent.
- **Points faibles** : atlas rempli à 38 % seulement ; sur ciel bleu les ailes sont discrètes au repos (18°) et se lisent surtout à partir de 40° ; les 4 pattes se
  voient peu dans la vue du jeu (cachées sous le canon) ; reflets et transparence à juger dans Studio, pas testés ici.
- **Relancer** : `blender -b --factory-startup -P build_mosquito.py` (tout) ; `MQ_ETAPES=geo` (contrôles) ; `MQ_ETAPES=apercu` (essais) ; puis `verifier_fbx.py`.
