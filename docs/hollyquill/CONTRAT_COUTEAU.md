# Contrat du modèle : couteau « HOLLYQUILL » (bundle exclusif Noël 2026)

À lire avec `docs/hollyquill/DIRECTION_ARTISTIQUE.md`. Le couteau doit **aller avec** le Sheriff Hollyquill (même
univers, mêmes matières, mêmes motifs : piquants givrés, houx, or ciselé, givre, grelot), tout en restant un vrai
couteau de combat crédible et lisible en vue FPS.

Le pilote de la mission fait les uploads, l'installation dans Studio, le code et les tests en jeu. **Personne d'autre
ne touche au code, à Studio ni à git.**

## 1. Le couteau de base : la référence de forme (OBLIGATOIRE)

Le couteau actuel du jeu (« KnifeMesh ») est fait par `blender/couteau.py` ; son export est `blender/Knife.fbx`.
**Importe `blender/Knife.fbx` en headless pour relever ses repères et la boîte de sa lame** : le nouveau couteau
doit les reprendre, car le jeu en dépend :

- **Prise en main** : `Marqueur_Prise`, `Marqueur_Haut`, `Marqueur_Bout` aux MÊMES positions (±0,5 mm). Le jeu ramène
  la distance prise → `Marqueur_Bout` à 2,3 studs et place la main et le bras d'après ces repères : même position =
  même prise en main, même taille à l'écran.
- **Le touché suit la lame** : le jeu lance ses rayons de touché par la pointe, le milieu et la garde de la pièce
  **`Teinte_Lame`** (sa boîte : longueur le long de la lame, pointe côté canon/-Y). Pour que le touché reste
  **exactement aussi juste** qu'avec le couteau de base (décision du user), la boîte englobante de ta `Teinte_Lame`
  doit être **la même à 1 % près** (centre et dimensions) que celle du `Teinte_Lame` de `Knife.fbx`. Valeurs mesurées
  dans Studio pour contrôle (studs = unités Blender de ce modèle) : épaisseur 0,058, hauteur 0,318, longueur 1,820 ;
  centre à ~1,353 de la prise ; `Marqueur_Bout` à 2,300 de la prise.
- La **forme visible** de ta lame peut être différente (dos à piquants, contre-tranchant, motif de givre…), mais la
  pointe reste à `Marqueur_Bout` et la lame reste dans cette enveloppe (± quelques mm) : ce qu'on voit = ce qui touche.
- **Le manche** : même place, diamètre proche (0,20-0,26) et longueur proche (0,7-0,9) que le manche de base : le
  poing du jeu le recouvre comme aujourd'hui.

## 2. Les pièces (noms EXACTS : le jeu s'en sert)

| Pièce | Obligatoire | Ce que c'est | Ce que le jeu en fait |
|---|---|---|---|
| `Teinte_Lame` | oui | le **plat de la lame** (la plus grande partie de la lame), texturé | rayons du touché ; le jeu pose dessus une copie blanche lumineuse qui s'allume quand le soleil tape sur le plat ou quand la lame tourne vite |
| `Poli_<x>` / `Clair_<x>` | non | biseaux polis, fil de la lame (bandes collées bord à bord au plat) | le jeu les fait briller au soleil |
| `Corps_<x>` | au moins 1 | tout le reste, fixe : garde, manche, pommeau, décor | rien (suit la main) |
| `Grelot` (+ `Marqueur_AxeGrelot`) | non (recommandé) | un petit **grelot de traîneau** doré qui pend au pommeau par un anneau (anneau dans `Corps_`) | s'il existe, le jeu le fait balancer comme un pendule autour de `Marqueur_AxeGrelot` (axe parallèle à X) quand le couteau bouge ; il ne doit rien traverser jusqu'à ±35° |
| `Marqueur_Prise`, `_Haut`, `_Bout` | oui | les repères du §1 | lus par le jeu |

Noms interdits (sous-chaînes) hors des pièces ci-dessus : `Reflet`, `Eclat`, `Bras`, `Handle`, `Neon`, `Verre`,
`Aile`, `Wing`, `Reservoir`, `Eau_`, `Bordeaux`, `Noir`, `Rouge`, `Fonce`, `Acier`, `Bordure`.

## 3. Design (respecte l'intention, les détails sont à toi)

- Lame en **acier givré** (bleu-blanc froid, métal, motif de **givre en fougère** gravé plus clair, pas un dégradé
  plat), avec sur le **dos** une rangée de petits **piquants** givrés (rappel du hérisson, à la place des dents de
  scie d'une baïonnette) — ils restent dans l'enveloppe de la lame vue de profil (hauteur).
- **Garde** en or ciselé formée de **deux feuilles de houx** (bords dentelés, nervure) avec **3 baies** rouges au centre.
- **Manche** châtaigne / vert sapin travaillé en écailles de piquants couchés (relief), avec un **ruban rouge** enroulé.
- **Pommeau** doré + **grelot** qui pend.
- Lisible en vue FPS (on voit surtout le plat de la lame, la garde et le haut du manche) ; pas un jouet en plastique.

## 4. Budget, UV, textures

- **5 000 à 10 000 triangles** (repères exclus), aucune pièce au-dessus de 6 000.
- Un atlas UV, **2048**, 4 cartes PBR cuites : `HollyquillKnife_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`,
  `_Normale.png` (OpenGL Y+). Mêmes règles que `docs/skins_basiques/CONTRAT_MODELE.md` §4 (pièges Roblox : métal
  sombre = noir pur, métal trop lisse = ciel blanc ; rugosité ≥ 0,32 sur la lame).

## 5. Ce que tu livres (dans `blender/hollyquill/couteau/`, et nulle part ailleurs)

1. `build_hollyquill_couteau.py` (aperçu en direct + UV/bake/rendus/export en headless, relançable) ;
2. `Knife_Hollyquill.fbx` ;
3. les 4 PNG ;
4. `fiche.json` : `{ "id": "Hollyquill", "modele": "KnifeMesh_Hollyquill", "lame": {"centre": [...], "taille": [...]},
   "lame_base": {"centre": [...], "taille": [...]}, "grelot": {"axe": [...], "angle_max_deg": 35} | null,
   "textures": {...} }` (lame = ta Teinte_Lame, lame_base = celle de Knife.fbx : la preuve qu'elles concordent) ;
5. `triangles.txt` ;
6. `rendus/` : `vue_jeu.png` (même caméra que le jeu : la méthode de `blender/couteau.py`, rendu `couteau_jeu`,
   COUTEAU_MAIN / COUTEAU_DIR / bras), `comparaison_base.png` (ton couteau et le couteau de base superposés de
   profil : enveloppe de la lame), `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_detail.png` ;
7. `COMPTE_RENDU.md` (15 lignes max).

## 6. Règles de travail

Les mêmes que `docs/hollyquill/CONTRAT_SHERIFF.md` §7 : ton dossier seulement, pas de Studio / upload / git ; Blender
en direct seulement avec le verrou commun `C:\Users\User\Documents\SixShots\blender\.verrou_blender` (atomique, 15 min
max, rendu même en cas d'erreur ; scène `Hollyquill_Couteau`) ; le reste en headless ; au moins 2 itérations
d'auto-critique.
