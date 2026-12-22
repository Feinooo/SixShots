# Contrat des objets d'effets : « RECKONING » (balance géante, maillet, Juge, sceaux)

À lire avec `docs/reckoning/DIRECTION_ARTISTIQUE.md` (surtout §1, §2, §4 palette et §8 finishers). Le pilote fait l'envoi,
l'installation, le code et les tests. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. À quoi ça sert

Les pièces détachées des deux finishers. Le jeu les **clone**, les anime par code et les fait disparaître en
transparence. Donc : **triangles comptés, silhouettes monumentales**, lisibles à 12 m comme à 40 m.

## 2. Règles communes

- Blender en mètres, transformations appliquées. Haut = +Z, avant (vers la victime) = -Y. Trois repères (cubes de 1 cm) :
  `Marqueur_Origine` (0,0,0), `Marqueur_Haut` (0,0,1), `Marqueur_Avant` (0,-1,0).
- **Aucune texture : COULEURS DE SOMMET** (attribut couleur actif, domaine coin, sRGB, exporté dans le FBX avec
  `colors_type="SRGB"`), matériau blanc : marbre veiné, or, cramoisi peints par sommet (les veines suivent les arêtes ou une
  découpe volontaire du maillage). Vérifie en réimportant le FBX que les couleurs y sont.
- Les pièces `Lueur_*` : blanc uni, le jeu les allume.
- Géométrie fermée ou à double face réelle, noms EXACTS. Pas de croix, d'ailes, de plumes, de halo, de texte, d'ogive ni
  de cloche.
- Un pivot utile à l'animation = un repère `Marqueur_<Nom>` dont la position est dans `fiche.json`.

## 3. Les objets (chaque GROUPE est modélisé monté, à l'origine ; les groupes se superposent, c'est voulu)

**Groupe BALANCE** (hauteur totale 1,0 ; largeur ~0,9 ; se place derrière la victime)

| Objet | Ce que c'est | Triangles |
|---|---|---|
| `Balance_Pied` | socle de marbre noir et colonne cannelée de marbre blanc, bagues d'or, jusqu'au pivot du fléau | ≤ 1 100 |
| `Balance_Fleau` | le fléau d'or, ouvragé, horizontal, centré sur son pivot (`Marqueur_Fleau`) ; au centre un médaillon en **amande** qui porte l'œil | ≤ 700 |
| `Balance_Paupiere_H`, `Balance_Paupiere_B`, `Lueur_Balance_Oeil` | l'œil du médaillon : paupières d'or (fermées dans la pose modélisée, elles pivotent autour de X) et iris | ≤ 400 en tout |
| `Balance_Plateau` | UN plateau avec ses 3 chaînes stylisées et son crochet, crochet à l'ORIGINE, il pend vers -Z (le jeu le clone deux fois) ; repères `Marqueur_Crochet_G`, `Marqueur_Crochet_D` aux bouts du fléau ; hauteur 0,42, diamètre 0,34 | ≤ 700 |

**Groupe MAILLET** (longueur totale du manche 1,0 ; tête à l'origine, face de frappe vers -Z, manche vers +Y)

| `Maillet_Tete` | tête de marbre blanc à deux bagues d'or, large (diamètre 0,42, longueur 0,62) | ≤ 700 |
|---|---|---|
| `Maillet_Manche` | manche de marbre noir torsadé d'or, pommeau | ≤ 400 |
| `Lueur_Maillet` | anneau de lumière dans la tête | ≤ 160 |

**Groupe JUGE** (hauteur 1,0 du bas de la robe au sommet du capuchon ; en buste, il sort du sol ; face vers -Y)

| `Juge_Robe` | drapé de marbre blanc veiné, grands plis verticaux qui s'effacent vers le bas (bord déchiqueté en éclats) | ≤ 1 800 |
|---|---|---|
| `Juge_Capuchon` | capuchon profond ; dedans, **pas de visage** : un creux de marbre noir ; bord d'or | ≤ 900 |
| `Juge_Etole` | étole cramoisie bordée d'or, tombant devant | ≤ 400 |
| `Juge_Epaule_D`, `Juge_Bras_D` | le bras droit en deux tronçons (épaule → coude, coude → main fermée sur un manche) ; repères `Marqueur_Epaule_D`, `Marqueur_Coude_D`, `Marqueur_Main_D` ; pose modélisée : bras tendu vers l'avant à l'horizontale | ≤ 1 100 en tout |
| `Juge_Bras_G` | bras gauche tendu paume ouverte vers le sol, comme s'il pesait une âme | ≤ 700 |
| `Lueur_Juge_Oeil` | un seul œil en amande, dans le creux du capuchon | ≤ 120 |
| `Juge_Paupiere_H`, `Juge_Paupiere_B` | ses paupières de marbre noir (fermées dans la pose modélisée) | ≤ 200 en tout |

**À part**

| `Sceau` | grand sceau de cire cramoisie (diamètre 1,0 ; bord irrégulier ; relief = une balance très simple), face vers -Y | ≤ 350 |
|---|---|---|
| `Sceau_Eclat_1` … `_4` | le même sceau brisé en 4 morceaux jointifs, à leur place | ≤ 400 en tout |
| `Feuille_Or` | petite feuille d'or froissée, longueur 1,0 | ≤ 40 |
| `Eclat_Marbre` | éclat de marbre noir veiné d'or, longueur 1,0 | ≤ 40 |
| `Astre` | disque bombé noir (rayon 1,0), face vers -Z | ≤ 200 |
| `Lueur_Couronne` | couronne de flammes blanches fines et irrégulières autour de ce disque (rayon 0,98 à 1,5) : une éclipse, pas un soleil d'enfant | ≤ 500 |

Interdit : tout nom qui rappelle le Requiem (`Cloche`, `Ame_`, `Linceul`).

## 4. Livraison (dans `blender/reckoning/effets/`, nulle part ailleurs)

1. `build_effets.py` (relançable, en arrière-plan) ;
2. `Reckoning_Effets.fbx` (tous les objets + repères ; `apply_scale_options="FBX_SCALE_ALL"`, `axis_forward="-Z"`,
   `axis_up="Y"`, sans texture) ;
3. `fiche.json` : pour chaque objet sa boîte englobante `min` / `max` et ses triangles ; la position de chaque repère ; les
   angles signés des paupières (fermé → grand ouvert) ;
4. `rendus/` : `balance.png` (droite), `balance_penchee.png` (fléau à 22°, plateaux d'aplomb), `maillet.png`, `juge.png`
   (œil ouvert, bras levé avec le maillet), `juge_joueur.png` (vu par un joueur à 14 m, le Juge haut de 26 m derrière un
   personnage de 6 m), `sceaux.png`, `astre.png`, `silhouettes.png` ;
5. `COMPTE_RENDU.md` (10 lignes max) et `JOURNAL.md` (pour reprendre).

## 5. Règles

Ne modifie AUCUN fichier hors de ce dossier. Pas de Studio, pas d'envoi, pas de `git`, rien de payant. Tout en
arrière-plan (`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`, chemins
ABSOLUS) : ne touche pas au Blender ouvert, un autre agent l'utilise. **Auto-critique, au moins 3 tours** sur les images : le
Juge fait un peu peur et il est beau (majesté, pas fantôme d'Halloween ni moine), les plis du marbre se lisent, la balance
est crédible, on ne voit ni croix ni ailes, rien ne rappelle une faucheuse ou le Requiem.
