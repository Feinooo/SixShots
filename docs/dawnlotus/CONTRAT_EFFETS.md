# Contrat des objets d'effets : « DAWNLOTUS » (étang, lotus géant, koï, libellule)

À lire avec `docs/dawnlotus/DIRECTION_ARTISTIQUE.md` (surtout §4 palette et §8 finishers). Le pilote fait l'envoi,
l'installation, le code et les tests. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. À quoi ça sert

Les pièces détachées du finisher et d'une attente. Le jeu les **clone** (un pétale géant est cloné 8 fois autour du
centre), les anime par code et les fait disparaître en transparence. Donc : **peu de triangles, silhouettes superbes**.

## 2. Règles communes

- Blender en mètres, transformations appliquées. **Chaque objet est modélisé avec son point de pivot à l'origine (0, 0, 0)
  de la scène** : ils se superposent tous à l'origine, c'est voulu (le jeu recalcule le pivot de chacun).
- Haut = +Z, avant = -Y. Trois repères (cubes de 1 cm) : `Marqueur_Origine` (0,0,0), `Marqueur_Haut` (0,0,1),
  `Marqueur_Avant` (0,-1,0).
- **Aucune texture : les couleurs sont des COULEURS DE SOMMET** (attribut couleur actif, domaine coin, en sRGB, exporté
  dans le FBX avec `colors_type="SRGB"`), matériau blanc. Vérifie en réimportant le FBX que les couleurs y sont.
- Géométrie fermée ou à double face réelle (Roblox ne dessine pas l'arrière des faces), normales lisses sauf mention.
- Noms EXACTS.

## 3. Les objets

| Objet | Taille | Ce que c'est | Triangles |
|---|---|---|---|
| `Petale_Ext` | hauteur 1,0 | grand pétale extérieur du lotus géant : charnière à l'origine, il **monte le long de +Z**, face intérieure vers -Y, creusé en cuillère, pointe fine ; largeur ~0,55 ; épaisseur visible | ≤ 260 |
| `Petale_Mil` | 1,0 | pétale du rang du milieu, plus étroit (0,45), plus cambré | ≤ 240 |
| `Petale_Int` | 1,0 | pétale du cœur, étroit (0,34), presque droit | ≤ 200 |
| `Coeur_Lotus` | diamètre 1,0 | réceptacle doré (pomme d'arrosoir) avec sa couronne d'étamines, posé sur z = 0 | ≤ 900 |
| `Nenuphar` | diamètre 1,0 | feuille ronde fendue, bord légèrement relevé, nervures par la couleur, posée sur z = 0 | ≤ 220 |
| `Petit_Lotus` | diamètre 1,0 | petit lotus entier ouvert (2 rangs + cœur d'or), posé sur z = 0 | ≤ 700 |
| `Petale_Libre` | longueur 1,0 | un pétale tombé, vrillé avec grâce, centré sur l'origine | ≤ 60 |
| `Onde` | rayon extérieur 1,0 | anneau plat très fin (largeur 0,035, épaisseur 0,01), section douce, autour de Z | ≤ 400 |
| `Eau` | rayon 1,0 | disque d'eau bombé de 0,02 au centre, bord adouci irrégulier (berge ondulée), couleur de sommet : centre bleu-vert sombre, bord rose-or | ≤ 400 |
| `Koi_Tete`, `Koi_Corps`, `Koi_Hanche`, `Koi_Queue` | longueur totale 1,0 | carpe koï stylisée et élégante, en 4 tronçons qui s'emboîtent sans trou quand on les plie de ±25° (les bouts sont des demi-sphères qui rentrent dans le voisin) ; la carpe avance vers -Y, dos vers +Z ; **ici le pivot n'est PAS à l'origine** : la carpe est modélisée entière et droite, son milieu à l'origine | ≤ 1 100 en tout |
| `Koi_Voile_G`, `Koi_Voile_D` | | nageoires pectorales en voile, à leur place sur la carpe entière | ≤ 160 en tout |
| `Libellule_Corps` | longueur 1,0 | libellule (tête, thorax, long abdomen), avance vers -Y, pattes suggérées, posée sur z = 0 | ≤ 420 |
| `Libellule_Voile_AvG`, `_AvD`, `_ArG`, `_ArD` | | ses 4 ailes à plat, à leur place, charnière au thorax | ≤ 60 chacune |

- Repères de la carpe : `Marqueur_Koi_1` (entre tête et corps), `_2` (corps / hanche), `_3` (hanche / queue).
  Repères de la libellule : `Marqueur_Libellule_AvG`, `_AvD`, `_ArG`, `_ArD` (charnière de chaque aile).
- Koï : couleur de sommet **blanc nacré à taches roses et rouges orangées** (motif naturel, net). Le jeu fera la carpe d'or
  en teintant la même.
- Pétales géants : crème rosé à la base, rose franc, pointe magenta ; nervures par la couleur.

## 4. Livraison (dans `blender/dawnlotus/effets/`, nulle part ailleurs)

1. `build_effets.py` (relançable, en arrière-plan) ;
2. `Dawnlotus_Effets.fbx` (tous les objets + repères ; mêmes réglages d'export que les autres FBX du dépôt :
   `apply_scale_options="FBX_SCALE_ALL"`, `axis_forward="-Z"`, `axis_up="Y"`, sans texture) ;
3. `fiche.json` : pour chaque objet, sa boîte englobante `min` / `max` (repère Blender) et ses triangles ;
4. `rendus/` : `lotus_ferme.png`, `lotus_mi.png`, `lotus_ouvert.png` (les trois rangs montés en cercle : 8 ext + 8 mil + 6 int
   + cœur), `etang.png` (scène complète vue par un joueur à 12 m : étang, nénuphars, petits lotus, lotus géant), `koi.png`,
   `koi_pliee.png`, `libellule.png`, `silhouettes.png` ;
   dans `fiche.json`, donne aussi pour les trois rangs les **inclinaisons conseillées** (degrés depuis la verticale) en
   bouton fermé, à mi-ouverture et grand ouvert, et le rayon du cercle des charnières ;
5. `COMPTE_RENDU.md` (10 lignes max) et `JOURNAL.md` (pour reprendre).

## 5. Règles

Ne modifie AUCUN fichier hors de ce dossier. Pas de Studio, pas d'envoi, pas de `git`, rien de payant. Tout en
arrière-plan (`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`, chemins
ABSOLUS) : ne touche pas au Blender ouvert, un autre agent l'utilise. **Auto-critique, au moins 3 tours** sur les images : le
lotus fermé enferme vraiment un personnage (hauteur 6, largeur 3 quand le pétale fait 7 de haut), le lotus ouvert donne
envie, les pétales ne sont ni plats ni en plastique, la koï est belle et pas un poisson-jouet, tout se lit à 12 m.
