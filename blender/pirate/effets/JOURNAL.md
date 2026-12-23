# Journal : objets d'effets et textures CURSED TREASURE (pour reprendre)

- 2026-12-23 : début et fin. Lu : contrat, direction artistique, contrat du Mosquito, annexe et section M du user.
- Scripts : `maille.py` (outils, matières, patine), `crane.py` (le crâne commun), `pieces.py` (doublon, rose, fissures), `coffre.py`, `capitaine.py`, `build_effets.py` (FBX, fiche, témoins),
  `pose_conseillee.json` (lue par la fiche, les rendus et les contrôles), `verifier_effets.py`, `rendre_effets.py` + `scenes.py`, `../textures/build_textures.py`, `build_piece.py`, `planche.py`.
- Ordre : `build_effets.py`, `verifier_effets.py`, `build_textures.py`, `build_piece.py` (lit le FBX neutre), `planche.py`, `rendre_effets.py`. Le Python de Blender suffit (numpy, pas de PIL).

## Repères
- Blender (x, y, z) -> code (-x, z, y) : une rotation autour de X change de signe, celles autour de Y et de Z Blender le gardent. Gauche du Capitaine (G) = +X Blender.
- Les groupes sont dessinés librement puis mis à la taille exacte du contrat par `agrandir()`.

## Tours
- 1 : pièce, coffre, premier Capitaine. Défauts : jabot en barbe, orbites aplaties par la simplification automatique, dégradé du drap inversé.
- 2 : crâne redessiné à la main, dents courbes, poing fermé, or terni ; coffre à flancs de coque et serrure en crâne.
- 3 : dos du Capitaine (mèches dans le col, catogan, martingale) ; mèches par-dessus le col essayées puis retirées (nattes, trop proche d'un personnage connu). Rose à cercles lisses, fissures brisées et irrégulières.
- 4 : textures. Fumée refaite trois fois (roche, puis couture visible, puis volute tordue), flamme sans double contour, bouche du spectre décousue.
- 5 : finisher. Groupe tourné de 32°, mains de prise (l'ancienne pose avait l'air d'une reddition), mains posées sur le couvercle par calcul de contact.
- Contrôle final : deux écarts trouvés et corrigés, Capitaine à 0,95 de haut et coffre à 1,011 de large.

## À savoir
- Dans Blender, les deux faces d'un ruban se superposent et scintillent ; `sans_dos()` retire la face cachée DU RENDU seulement.
- `rendre_effets.py` a aussi : `statue_fissuree`, `mains`, `capitaine_tete`, `capitaine_face`, `coffre_face`, `neutres` (avec l'argument « neutre »).
