# Contrat des modèles : les 5 SKINS DE BASE du Sheriff (2026-12-10)

Ce document dit ce qu'un **modèle de skin de base** doit être et ce que son auteur (un sous-agent, ou plus tard le
user) doit livrer. Le pilote de la mission fait les uploads, l'installation dans Studio, le code et les tests en jeu :
**personne d'autre ne touche au code, à Studio ni à git**.

## 1. Ce qu'est un skin de base

- Un **vrai modèle 3D** de revolver, différent des 4 autres : carcasse, canon, crosse, pontet, visée, chien… Ce
  n'est **pas** une recoloration.
- Les 5 se comportent **exactement pareil** en jeu : mêmes animations (sortie, tir, recharge, inspection), mêmes
  sons (« revolver classique », communs aux 5), même finisher « Ragdoll ». Seul le modèle change.
- « **Basique, bien mais pas trop** » : propre, crédible, matières réalistes (acier bronzé, inox satiné, laiton,
  bois, polymère, caoutchouc) avec un peu d'usure sur les arêtes. **Pas** de néon, pas d'écran, pas de pièce animée
  en plus (ni ailes ni volets), pas de verre.
- **Revolver à barillet de 6 coups** (le HUD, les douilles et les animations l'attendent).
- Design **original** : pas la copie d'une arme de marque ni d'un skin d'un autre jeu. Pas de texte, pas de logo.
- Lisible en vue FPS : on voit surtout le **flanc droit** de la carcasse, le **dessus du barillet**, le **canon** et
  le haut de la crosse (le reste est caché par le bras). La silhouette doit se reconnaître à cette distance.

## 2. Convention d'axes, d'échelle et proportions (OBLIGATOIRE)

- Blender en **mètres**. **X = flanc GAUCHE** vu en jeu (le barillet sort de ce côté), **-Y = avant** (canon),
  **Z = haut**. Arme entière ≈ 0,33 m.
- Le serveur ramène la distance **prise → bout du canon** (à l'horizontale) à 2,3 studs. Tous les modèles gardent donc
  les **mêmes repères que le Sheriff actuel** (le RGX) : même prise en main, même barillet, même ligne de tir, même
  taille à l'écran, et la prise en main du jeu (`sortieSheriff`, à laquelle le user tient énormément) rend pareil.
- Toutes les transformations sont **appliquées** (location 0, rotation 0, échelle 1 : la géométrie est en place).

| Repère (objet `Marqueur_<nom>`) | Position (m)            | Tolérance (x, y, z)    | Rôle |
|---------------------------------|-------------------------|------------------------|------|
| `Marqueur_Prise`                | (0, 0.028, -0.014)      | ±0.5 mm                | là où la main tient l'arme (doit être DANS la crosse, vers l'avant-haut de la poignée) |
| `Marqueur_Haut`                 | (0, 0.028, 0.106)       | x, y ±0.5 mm ; z ±30 mm | juste au-dessus de la prise : définit le haut |
| `Marqueur_Bout`                 | (0, -0.235, 0.060)      | x ±0.5 ; y ±8 ; z ±6 mm | centre de la bouche du canon (flamme, départ des balles, échelle) |
| `Marqueur_Centre`               | (0, -0.0185, 0.0465)    | x ±0.5 ; y ±4 ; z ±3 mm | sur l'axe du barillet (axe parallèle à Y) |
| `Marqueur_Visee`                | (0, 0.0285, 0.0942)     | x ±0.5 ; y ±30 ; z ±6 mm | hauteur de la ligne de mire = sommet du guidon = fond du cran de mire |
| `Marqueur_AxeChien`             | (0, 0.021, 0.041)       | x ±0.5 ; y, z ±6 mm     | axe du chien (axe parallèle à X) |
| `Marqueur_AxeDetente`           | libre (≈ (0, -0.0075, 0.0115)) | x = 0           | axe de la détente (axe parallèle à X), en haut de la détente |
| `Marqueur_AxeGrue`              | Centre + (0.002…0.012, libre, -0.020…-0.034) | voir colonne | axe de la grue (axe parallèle à Y) : sous le barillet, côté flanc GAUCHE |

- Un repère = petit cube de 3 mm (`B["marqueur"](nom, pos)`), caché, exporté avec le FBX (Roblox lit le centre du
  MeshPart).
- **Ligne de tir** : la bouche est 13,5 mm au-dessus de l'axe du barillet. La chambre du haut (rayon du cercle des
  chambres ≈ 13,5 mm) est donc alignée sur le canon, comme un vrai revolver.
- **Proportions de référence** (le RGX ; les tiens peuvent varier de quelques mm mais la silhouette doit tenir dans
  la même enveloppe) : barillet Ø ≈ 43 mm (rayon 21-22 mm), longueur ≈ 46-48 mm (face arrière vers Y = 0.006),
  **il déborde des deux côtés de la carcasse** (demi-largeur de la carcasse 12-16 mm) ; avant de la carcasse vers
  Y = -0.05 ; dessus de l'arme ≈ Z 0.08-0.095 ; bas de la crosse Z -0.105 … -0.125 ; arrière de la crosse
  Y ≈ 0.06-0.09 ; détente vers Y -0.014…-0.004, Z -0.017…0.012.
- **Visée ADS** : la caméra de visée est posée à la hauteur de `Marqueur_Visee`, pile dans l'axe : le guidon doit
  apparaître au centre, dégagé dans le cran de mire, et rien ne doit cacher la cible (rendu `vue_ads.png`).

## 3. Les pièces (noms EXACTS : le jeu s'en sert)

Toutes les pièces partagent **un seul atlas UV** (une seule série de 4 cartes dans Roblox).

| Pièce                 | Obligatoire | Ce que c'est | Ce que le jeu en fait |
|-----------------------|-------------|--------------|-----------------------|
| `Corps_*`             | au moins 1  | tout ce qui est FIXE : `Corps_Carcasse` (carcasse, pontet, pont), `Corps_Canon` (canon, bande, guidon, tenon d'éjecteur), `Corps_Crosse` (plaquettes/poignée, vis, médaillon)… | rien (suit la main) |
| `Barillet`            | oui | le barillet : 6 chambres **percées** (trous visibles à l'avant et à l'arrière), cannelures si le design en a, étoile d'éjection, tige d'éjection **coaxiale** (dans l'axe du barillet) | tourne de 60° à chaque tir autour de l'axe du barillet ; bascule à gauche à la recharge ; tourne pendant la recharge et l'inspection |
| `Barillet_Cartouche_1` … `_6` | oui | **une pièce par chambre** (2026-12-10 soir) : la cartouche ENTIÈRE d'un seul tenant, culot (laiton, amorce au centre) + corps de douille (cylindre 12 côtés, ~92 % du rayon du culot, dans la chambre) + pointe de balle si le design en a. Rien à faire à la main : `commun_basique.exporter_fbx` découpe tout seul l'ancienne pièce `Barillet_Cartouches` et ajoute les corps (`separer_cartouches.py`) | tourne avec le barillet ; **au tir**, la balle de la chambre qui vient de partir disparaît (le compte baisse une par une) ; **à la recharge**, les 6 sont poussées hors du barillet puis tombent en tournoyant, et les 6 nouvelles rentrent **une par une** (clics du son de recharge) avant que le barillet se referme. Repli : un modèle qui n'a que `Barillet_Cartouches` (un seul bloc) marche encore, mais sans ces animations |
| `Grue`                | oui | la grue (le bras qui porte le barillet, à l'avant du barillet, sous le canon, qui pivote sur l'axe `Marqueur_AxeGrue`) | bascule à gauche avec le barillet à la recharge, **sans** tourner sur l'axe du barillet |
| `Chien`               | oui | le chien, modelé **ABATTU** (au repos sur la carcasse) | pivote autour de `Marqueur_AxeChien` : armé = crête partie de **24° vers l'arrière** (pose de repos en jeu), abattu au tir puis réarmé |
| `Detente`             | oui | la détente seule (le pontet est dans `Corps_Carcasse`) | pivote autour de `Marqueur_AxeDetente` : le bas part vers l'arrière de ~26° au tir |
| `Marqueur_*`          | oui | les 8 repères du §2 | lus par le serveur |

Règles sur les noms :
- Pièces fixes : préfixe `Corps_` uniquement. Pièces en plus qui bougent avec une pièce animée : `Barillet_<x>`,
  `Grue_<x>`, `Chien_<x>`, `Detente_<x>` (ex. `Barillet_Ejecteur`). Rien d'autre.
- **Interdits** (sous-chaînes) : ils déclenchent la détection d'un autre skin (RGX / Gaia / Water Gun), une couleur
  forcée par le serveur ou un effet du client : `Aile`, `Shroud`, `Wing`, `Crystal`, `Reservoir`, `Eau_`, `Neon`,
  `Verre`, `Teinte`, `Reflet`, `Eclat`, `Poli`, `Clair`, `Compteur`, `Bordure`, `Bordeaux`, `Rouge`, `Noir`, `Fonce`,
  `Acier`, `Crosse_`, `Trigger`, `Crane`, `Handle`, `Bras`, `Interne`, `Flux`, `Piston`, `Pompe`.
  « Chien » seulement au début du nom. `B["verifier"]` contrôle tout ça.
- **Pas de collision dans les animations** : le chien armé (24°) et abattu ne traverse rien ; la détente tirée ne
  traverse pas le pontet ; le barillet tourné de 30° ne dépasse pas de la carcasse ; barillet + grue basculés de 80°
  autour de `Marqueur_AxeGrue` sortent proprement sur le flanc gauche (la tige d'éjection ne reste pas prise dans un
  tenon : prévois un passage ouvert côté gauche-bas si le canon a une sous-garde). `B["rendu_planche_mecanique"]`.

## 4. Budget, UV, textures

- **4 000 à 8 500 triangles** pour toute l'arme (repères exclus) ; aucune pièce au-dessus de 9 500. Afficher le compte
  par pièce (`B["compter"]`). Où mettre les triangles : barillet (chambres, cannelures), arrondis de la carcasse et de la
  crosse, chien, visée. Vis : 8 côtés sans biseau.
- Modélisation (skill `blender-armes` §2) : profils extrudés, booléens EXACT (donner au coupeur le matériau de la
  cible), Bevel (limite par angle) → WeightedNormal (keep sharp) → Triangulate, puis figer et joindre par pièce.
- **Atlas UV** : `B["uv_atlas"](objs)` (smart project + pack, toutes les pièces). Texture 1024.
- **4 cartes PBR** cuites (`B["cuire_atlas"]`) : `<Id>_Couleur.png` (sRGB), `<Id>_Metal.png`, `<Id>_Rugosite.png`,
  `<Id>_Normale.png` (tangente OpenGL Y+, ce que lit Roblox), 1024 × 1024. Un seul Principled BSDF par matériau
  (mélanger les ENTRÉES : ColorRamp, Noise, Mix ; jamais un Mix Shader). Usure des arêtes : Pointiness / AO de Cycles
  (le bake se fait en Cycles) ; motifs (quadrillage, veinage du bois, brossage) en coordonnées Object.
- **Pièges Roblox (vérifiés au lot précédent, à respecter)** :
  - un **métal sombre sort NOIR PUR** en jeu (il reflète un ciel souvent sombre) : acier bronzé = couleur de base
    ≥ ~85/255 (ex. bleu-gris (78, 84, 96)) et/ou métal 0,6-0,85 ; garder du contraste entre carcasse et détails ;
  - un **métal très lisse (rugosité < 0,3) renvoie le ciel en blanc-bleu** : rugosité ≥ 0,32 sur les grandes surfaces
    (0,25 toléré sur de petites arêtes polies) ;
  - un noir mat non métallique (polymère, caoutchouc) reste lisible s'il est ≥ ~45/255 et rugueux (0,6-0,85) ;
  - GRIDLOCK est très claire et plate (tout pâlit) : pousser la saturation de 10-15 % (laiton, bois) plutôt que la
    luminosité.

## 5. Les 5 designs (choisis par le pilote ; respecte l'intention, les détails sont à toi)

Tous : 6 coups, mêmes repères, même enveloppe. Les silhouettes DOIVENT être différentes (comparer les profils).

1. **`Service` — « Service »** (skin de DÉPART, prix 0) : le revolver de service le plus sobre et le plus « revolver
   classique ». Acier bronzé bleu-noir satiné, canon **rond effilé** avec tige d'éjection **apparente** sous le canon
   (petit tenon à l'avant), carcasse moyenne arrondie, cran de mire creusé dans le pont, guidon en rampe, barillet à
   cannelures courtes, pontet rond, chien à crête quadrillée, crosse **arrondie en polymère noir** finement quadrillée.
   Zéro fantaisie : c'est l'arme qu'on a en arrivant, propre et crédible.
2. **`Frontier` — « Frontier »** (prix 250) : esprit western. Barillet et canon en acier patiné bleu-gris, **carcasse de
   poignée et pontet en LAITON**, crosse **« manche de charrue » en noyer** (courbe, bois veiné chaud), canon rond avec
   **logement d'éjecteur fermé** sous le canon, dessus de carcasse rond avec cran de mire en fente, guidon lame fin,
   **grand chien à large crête**, barillet lisse sans cannelures avec une gorge à l'arrière, vis apparentes.
3. **`Marshal` — « Marshal »** (prix 450) : élégant et sombre. **Canon OCTOGONAL**, carcasse fine aux arêtes nettes,
   acier gris anthracite légèrement prune (pas noir !), crosse **« tête d'oiseau »** (bout arrondi en crochet) en bois
   très foncé (ébène / palissandre) avec 2 goupilles en laiton, barillet cannelé, pontet ovale, guidon demi-lune.
4. **`Ironclad` — « Ironclad »** (prix 700) : massif et inox. **Sous-garde PLEINE sur toute la longueur du canon**
   (canon épais à flancs plats), **bande ventilée** sur le dessus avec **hausse réglable** carrée, inox satiné
   (gris clair (165-180), rugosité 0,35-0,45, pas miroir), gros barillet cannelé, grosse crosse **caoutchouc noir à
   empreintes de doigts**, chien et détente noircis. Passage ouvert à gauche sous le barillet pour la tige.
5. **`Tactical` — « Tactical »** (prix 1000) : moderne et anguleux. **Manchon de canon carré à pans coupés** avec un court
   **rail** sur le dessus (sans optique), carcasse cerakote **gris graphite mat** (non métallique, (60-70) rugosité
   0,6-0,7), **pontet à l'avant carré**, **cannelures anguleuses** sur le barillet, **chien ajouré** (crête évidée),
   crosse polymère texturée avec **panneaux couleur sable** (FDE), petites vis six pans.

Prix et niveaux : **à confirmer par le user** (la rareté vient du prix : 0 Standard, 300 Uncommon, 1000 Rare).

## 6. L'outil commun : `blender/skins_basiques/commun_basique.py`

```python
import os, bpy, math
P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)
ID, D = "Service", r"C:\Users\User\Documents\SixShots\blender\skins_basiques\Service"
coll = B["preparer"](ID)            # scène « Skin_Service » en direct / scène vide en headless ; ne vide que sa collection
# ... construire les pièces : B["obj_bm"](nom, bm) ou bpy.data.objects.new + B["lier"](o) ; B["marqueur"](nom, pos)
# matériaux : B["nouveau_mat"](nom) -> (mat, nodes, links, bsdf) ; B["srgb"]((r, g, b)) ; B["mat_uni"](...)
B["appliquer_transformations"](liste)   # si tu as posé des objets avec location/rotation
objs = B["objets"]()
assert not B["verifier"](objs)          # noms, repères, triangles, transformations, matériaux
B["compter"](objs)
if B["EN_DIRECT"]:
    B["montrer"]()                       # le user voit l'arme dans SON Blender (mode Matériau)
else:
    B["uv_atlas"](objs)
    B["cuire_atlas"](objs, D, ID)                                  # 4 PNG 1024
    B["appliquer_cuit"](objs, D, ID)                               # = ce que Roblox affichera
    B["rendu_jeu"](objs, os.path.join(D, "rendus", "vue_jeu.png"))              # caméra FPS du jeu (hanche)
    B["rendu_jeu"](objs, os.path.join(D, "rendus", "vue_ads.png"), mode="ads")  # visée
    B["rendu_jeu"](objs, os.path.join(D, "rendus", "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
    B["rendu_planche_mecanique"](objs, os.path.join(D, "rendus"))  # repos / tir / barillet 30° / ouvert
    B["rendu_vitrine"](objs, os.path.join(D, "rendus"))            # vitrine_hero / profil / detail
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
```

- `B["poser"](objs, chien=0.42, detente=0.45, barillet=math.radians(60), ouverture=math.radians(80))` pose les pièces
  animées comme le jeu (renvoie une fonction qui remet tout en place) : utile pour vérifier une collision.
- Headless (bake, rendus, export ; peut tourner en parallèle des autres skins) :
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <build_id.py>`
  (chemins ABSOLUS). Python avec numpy pour une texture calculée :
  `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.
- Caméras : `vue_jeu` = exactement la caméra FPS du jeu (SHERIFF_HANCHE, FOV vertical 80°, 1280 × 720, bras du jeu) ;
  `vue_ads` = la caméra de visée du jeu. Ce sont les rendus de référence de l'auto-critique. La vitrine utilise le
  studio de la skill `blender-armes`.

## 7. Ce que tu livres (dans `blender/skins_basiques/<Id>/`)

1. `build_<id>.py` : génère TOUT (aperçu en direct + UV/bake/rendus/export en headless), relançable ;
2. `Sheriff_<Id>.fbx` (pièces + repères) ;
3. les 4 PNG `<Id>_Couleur/Metal/Rugosite/Normale.png` ;
4. `fiche.json` : l'entrée SKINS (voir ci-dessous) ;
5. `triangles.txt` : le compte par pièce (sortie de `B["compter"]`) + la sortie de `B["verifier"]` (0 erreur) ;
6. `rendus/` : `vue_jeu.png`, `vue_ads.png`, `vue_jeu_sombre.png`, `meca_repos_profil.png`, `meca_tir_profil.png`,
   `meca_barillet30_profil.png`, `meca_ouvert_hero.png`, `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_detail.png` ;
7. `COMPTE_RENDU.md` : 10 lignes max (intention, silhouette, matières, ce qui a été corrigé à l'auto-critique,
   triangles, points à surveiller en jeu).

`fiche.json` (couleurs sRGB 0-255 ; `corps` / `crosse` / `detail` = couleurs dominantes, pour l'interface ; `accent` =
la poussière du finisher Ragdoll, une teinte de l'arme) :

```json
{ "id": "Service", "nom": "Service", "prix": 0, "niveau": 1, "famille": "Service", "profil": "Basique",
  "finisher": "Ragdoll", "modele": "SheriffMesh_Service",
  "corps": [78, 84, 96], "matCorps": "Metal", "crosse": [40, 41, 44], "matCrosse": "SmoothPlastic",
  "detail": [150, 155, 165], "accent": [150, 155, 165],
  "textures": { "couleur": "Service_Couleur.png", "metal": "Service_Metal.png",
                "rugosite": "Service_Rugosite.png", "normale": "Service_Normale.png" } }
```

## 8. Règles de travail

- **Une seule main sur le code, Studio et git : celle du pilote.** Ne modifie AUCUN fichier hors de ton dossier
  `blender/skins_basiques/<Id>/` (ni `commun_basique.py` : si un outil manque, écris-le dans ton script et signale-le
  dans ton compte rendu). Pas de Studio, pas d'upload, pas de `git`.
- **Blender en direct** (le user veut voir le travail dans SON Blender ; il n'y en a qu'un) : un seul skin à la fois.
  Verrou : crée `blender/skins_basiques/.verrou_blender` **de façon atomique** (Git Bash :
  `( set -o noclobber; echo <Id> > /c/Users/User/Documents/SixShots/blender/skins_basiques/.verrou_blender )` ;
  si la commande échoue, le verrou est pris : attends en vérifiant toutes les 30-60 s et avance en headless pendant ce
  temps). **Supprime-le en sortant, même en cas d'erreur.** Travaille dans ta scène `Skin_<Id>` (créée par
  `preparer`), ne vide que ta collection. Jamais `read_factory_settings`, jamais de sauvegarde du .blend ouvert. Reste
  peu de temps en direct : construire l'aperçu pièce par pièce, 1-2 `look`, puis rends la main. Bake, rendus et
  export se font en headless.
- **Auto-critique** avant de livrer : compare `vue_jeu.png`, `vue_ads.png` et la vitrine à l'intention du §5. Corrige
  ce qui est fade, illisible, trop chargé, trop sombre (métal noir), trop brillant (ciel blanc), une silhouette trop
  proche des autres, une mire bouchée. Au moins une itération de correction.
