# Compte rendu : objets d'effets DAWNLOTUS
- Livré : `Dawnlotus_Effets.fbx` (20 objets + 10 repères, couleurs de sommet, aucune texture), `fiche.json`, `verification.json`, `rendus/`.
- Lotus géant : poses dans `fiche.json` > `lotus` (rayon, inclinaisons, **échelle par rang** 1 / 0,88 / 0,53, relèvement des charnières). Les rendus viennent de ces valeurs.
- Bouton fermé (pétales de 7) : 0 trou sur 18 200 rayons pour un personnage 6 x 3 à tête normale, même avec les 8 grands pétales seuls. Un bloc plein 3 x 6 (coins carrés jusqu'en haut) dépasse au-dessus de 5,5.
- Koï : 56 plis testés jusqu'à ±25° par articulation (Z et X), aucun trou, creux maxi 6,7 % du rayon ; de très près, une fine ligne se devine au pli. Libellule : l'origine est le point de contact des pattes.
- Couleurs et normales : 720 coins comparés après réimport dans un Blender vierge, écart 0.
- Dans Roblox : garder `Color` blanc sur les pièces (la couleur de sommet est multipliée). Pas testé dans Studio.
