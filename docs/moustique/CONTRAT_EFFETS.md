# Contrat des objets d'effets : « MOSQUITO » (la Reine, l'essaim, textures de particules)

À lire avec `docs/moustique/DIRECTION_ARTISTIQUE.md` (surtout §1, §2, §4 palette et §8 finishers) et l'annexe du prompt (cahier des
charges du user, il fait foi). Exemple complet du même genre de livraison : `blender/reckoning/effets/` et `blender/dawnlotus/effets/`
(réutilise leurs scripts), textures : `blender/reckoning/textures/`. Le pilote fait l'envoi, l'installation, le code et les tests.
**Personne d'autre ne touche au code, à Studio ni à git.**

## 1. À quoi ça sert

Les pièces détachées des deux finishers et de l'inspection. Le jeu les **clone**, les anime par code et les fait disparaître en
transparence. Donc : **triangles comptés, silhouettes nettes**, lisibles à 12 m comme à 40 m. Beau et inquiétant, **jamais dégoûtant** :
pas de poils, pas de gros plan de bouche, pas de sang.

## 2. Règles communes

- Blender en mètres, transformations appliquées. Haut = +Z, avant (la tête) = -Y. Trois repères (cubes de 1 cm) : `Marqueur_Origine`
  (0,0,0), `Marqueur_Haut` (0,0,1), `Marqueur_Avant` (0,-1,0).
- **Aucune texture sur les objets : COULEURS DE SOMMET** (attribut actif, domaine coin, sRGB, exporté avec `colors_type="SRGB"`),
  matériau blanc. Vérifie en réimportant le FBX que les couleurs y sont.
- Les pièces `Lueur_*` : blanc uni, le jeu les allume. Les pièces `Membrane_*` : le jeu les rend translucides.
- Géométrie fermée (visible des deux côtés), noms EXACTS, un pivot utile = un repère `Marqueur_<Nom>`.

## 3. Les objets (chaque GROUPE est modélisé monté, à l'origine ; les groupes se superposent, c'est voulu)

**Groupe REINE** (longueur du corps, trompe comprise, 1,0 ; envergure ailes ouvertes ~1,6 ; en vol, corps à l'horizontale, tête un peu
basse ; origine = centre du thorax)

| Objet | Ce que c'est | Triangles |
|---|---|---|
| `Reine_Corps` | tête fine à deux yeux à facettes, antennes plumeuses stylisées, thorax bossu à plaques, laque noire rayée d'argent | ≤ 1 600 |
| `Reine_Abdomen_1` … `_4` | abdomen effilé en 4 segments annelés, de l'attache (1) au bout (4), qui se recouvrent ; coque noire sur le dessus, ouverte dessous | ≤ 900 en tout |
| `Lueur_Abdomen_1` … `_4` | le ventre lumineux de chaque segment, un peu bombé : il se remplit | ≤ 500 en tout |
| `Reine_Trompe` | la trompe et ses deux palpes, pointe vers -Z et un peu vers l'avant ; pivot `Marqueur_Trompe` à la tête | ≤ 350 |
| `Lueur_Aiguille` | une aiguille de lumière très fine, longueur 1,0, base à l'ORIGINE, pointe vers -Z (posée à part) | ≤ 60 |
| `Reine_Membrane_G`, `Reine_Membrane_D` | ailes longues et étroites, ouvertes à l'horizontale ; couleurs de sommet fumé → grenat au bord ; pivots `Marqueur_AileReine_G`, `_D` | ≤ 500 chacune |
| `Reine_Nervure_G`, `Reine_Nervure_D` | leurs nervures en relief | ≤ 700 chacune |
| `Reine_Cuisse`, `Reine_Tibia`, `Reine_Tarse` | UNE patte en 3 tronçons, chacun modélisé attache à l'ORIGINE, tendu vers -Z, longueur 1,0 (le jeu les met à l'échelle et en fait 6) ; genoux et anneaux d'argent ; repères `Marqueur_Patte_1..6` = les 6 attaches sur le thorax | ≤ 220 chacun |
| `Lueur_Yeux` | les deux yeux lumineux (dômes à facettes), à leur place | ≤ 400 |

**Groupe ESSAIM** (un moustique de lumière, longueur du corps 1,0, tête vers -Y, origine = thorax)

| `Moustique` | corps complet stylisé (trompe, thorax bossu, abdomen, 6 pattes fines repliées en vol), une seule pièce, couleurs de sommet noir → grenat | ≤ 260 |
|---|---|---|
| `Moustique_Aile_G`, `Moustique_Aile_D` | une aile, attache à l'ORIGINE, tendue vers +X / -X (le jeu les fait battre) | ≤ 24 chacune |
| `Moustique_Pose` | le même, posé (pattes écartées vers le bas, ailes couchées), une seule pièce | ≤ 300 |

**À part**

| `Nervures_Corps` | un réseau de nervures fines en ruban, plaqué sur un cylindre vertical (rayon 0,5, hauteur 1,0), qui rayonne d'un point à mi-hauteur côté -Y ; le jeu l'habille autour de la victime | ≤ 600 |
|---|---|---|
| `Perle` | goutte de lumière allongée, longueur 1,0 | ≤ 120 |

## 4. Textures de particules (dans `blender/moustique/textures/`, PNG RGBA, blanc ou niveaux de gris sauf mention, fond transparent, bords doux)

`MQ_Silhouette.png` (planche 2×2 de 512 px : 4 poses de moustique en vol vues de profil et de 3/4, silhouettes nettes, ailes
semi-transparentes ; sert aux nuées), `MQ_Eclair.png` (éclat du tir : étoile fine à 5 branches courbes inégales, comme une goutte
percée ; ni losange, ni croix), `MQ_Onde.png` (anneau fin, bord irrégulier en nervures d'aile), `MQ_Perle.png` (goutte lumineuse),
`MQ_Lueur.png` (halo rond très doux), `MQ_Brume.png` (volute sombre), `MQ_Frisson.png` (éventail flou d'une aile qui bat). 256 px sauf
la planche. Tout est dessiné par script (numpy ou Blender), rien de téléchargé.

## 5. Livraison (dans `blender/moustique/effets/` et `blender/moustique/textures/`, nulle part ailleurs)

1. `build_effets.py` et `textures/build_textures.py` (relançables, en arrière-plan) ;
2. `Mosquito_Effets.fbx` (tous les objets + repères ; `apply_scale_options="FBX_SCALE_ALL"`, `axis_forward="-Z"`, `axis_up="Y"`) ;
3. `fiche.json` : pour chaque objet sa boîte englobante `min` / `max` et ses triangles ; la position de chaque repère ;
4. `rendus/` : `reine.png` (3/4, ailes ouvertes, abdomen plein), `reine_dos.png`, `reine_joueur.png` (vue par un joueur à 14 m : la
   Reine de 13 studs d'envergure au-dessus et derrière un personnage de 6 studs, les 6 pattes posées autour de lui comme une cage fine,
   l'aiguille de lumière qui le touche), `essaim.png` (15 moustiques autour d'un personnage), `moustique.png` (gros plan),
   `silhouettes.png`, `textures.png` (planche) ;
5. `COMPTE_RENDU.md` (10 lignes max) et `JOURNAL.md` (pour reprendre).

## 6. Règles

Ne modifie AUCUN fichier hors de ces deux dossiers. Pas de Studio, pas d'envoi, pas de `git`, rien de payant, aucune photo dans le
dépôt. Tout en arrière-plan (`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`, chemins
ABSOLUS) : ne touche pas au Blender ouvert, un autre agent l'utilise. Rendus d'aperçu petits et rapides, qualité finale à la fin.
**Auto-critique, au moins 3 tours** sur les images : la Reine est majestueuse et élégante (longues lignes, pas une mouche ni une
araignée), elle se lit en une seconde comme un moustique, elle laisse voir la victime et le décor, rien n'est répugnant ; le moustique
de l'essaim se lit à 20 pixels ; rien ne rappelle les ailes d'ange du Seraph, les rubans du Specter ni la libellule du Dawnlotus.
