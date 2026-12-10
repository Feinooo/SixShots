# Contrat des SKINS SIMPLES du Sheriff (2026-12-10)

Ce document dit ce qu'un **skin simple** peut porter et ce que son auteur (un sous-agent, ou plus tard le user)
doit livrer. Le code qui lit ces champs est déjà en place dans le jeu : **personne d'autre ne touche au code ni à
Studio**. Le pilote de la mission fait les uploads, l'installation dans Studio et les tests en jeu.

## 1. Ce qu'est un skin simple

- Il garde le **modèle RGX** (`ReplicatedStorage.SheriffMesh`), ses animations, ses sons, son écran de compteur de
  kills, et il prend le **finisher « Ragdoll »**. Pas de nouveau modèle 3D.
- Seule l'**apparence** change :
  1. **4 cartes PBR** (couleur, métal, rugosité, normale), + une carte **émissive** facultative, cuites sur
     l'**atlas UV commun** des 11 pièces texturées du RGX ;
  2. la couleur des **néons** (champ `accent`), ou des néons **éteints** (champ `neonMat`) ;
  3. la teinte du **verre fumé** (facultatif) ;
  4. le **couteau assorti** : couleurs/matières de la garde, du manche, des stries, des plaquettes et des vis,
     + facultatif : 4 cartes PBR pour le **plat de la lame**.
- « Applique-toi bien » : une palette précise par zone, des matières choisies, du détail dans les textures
  (gravure, motif, usure des arêtes, veinage). Pas trois couleurs plates.

## 2. Les zones de l'arme (atlas RGX)

Le modèle est dans `blender/rgx/Sheriff_RGX.blend` (même UV que le jeu, vérifié). Chaque face porte un matériau
d'origine ; le skin remplace chaque matériau par le sien, puis on cuit tout dans les mêmes 4 images.

| Zone du skin    | Matériau d'origine | Surface | Où on la voit |
|-----------------|--------------------|---------|---------------|
| `corps`         | RGX_Anthracite     | ~59 %   | carcasse, carénages haut/bas, ailes, barillet : c'est LA couleur du skin |
| `detail`        | RGX_Titane         | ~19 %   | chanfreins et arêtes, chien, grue, crêtes du barillet, cadre du pontet |
| `cuivre`        | RGX_CuivreOr       | ~15 %   | bobines du canon (visibles par les fentes), cartouches, détente, vis et inserts |
| `crosse`        | RGX_Grip           | ~5 %    | panneau de prise de la crosse (gros plan en vue FPS) |
| `interne`       | RGX_Carbone        | ~2 %    | mécanique interne (peu visible) — facultatif |
| `interne_clair` | RGX_AcierClair     | <1 %    | canon interne (peu visible) — facultatif |

Pièces SANS UV (couleur unie dans Roblox, pas de texture) :
- **néons** : `Neon_Lueurs` (grosses lueurs internes), `Barillet_Neon_Core`, `Chien_Neon`, `Aile_*_Neon`,
  `Shroud_*_Neon`. Couleur = `accent`, animée en LED par le jeu (s'éteignent au dégainé, pulsent au tir).
- **verre fumé** : `Verre_Coque`, `Aile_*_Verre`, `Shroud_*_Verre`. Par défaut (16, 26, 32), transparence 0,62.
- L'écran du compteur (kills à vie) est ajouté par le jeu et s'affiche dans la couleur `accent`.

Repères Blender : mètres, X = flanc gauche vu en jeu, -Y = avant (canon), Z = haut ; l'arme fait ~0,31 m.

## 3. Les champs de la fiche (`fiche.json`)

Couleurs en sRGB 0-255 `[r, g, b]` (le pilote les convertit en `Color3.fromRGB`). Matières = noms
d'`Enum.Material` : `Metal`, `SmoothPlastic`, `Wood`, `WoodPlanks`, `Marble`, `Granite`, `Slate`, `Basalt`,
`Foil`, `DiamondPlate`, `Fabric`, `Leather`, `Rubber`, `Glass`, `Plastic`, `Concrete`, `Pebble`...

```json
{
  "id": "Damascus",               // identifiant unique, lettres seulement (aussi le nom du dossier de textures)
  "nom": "Damascus",              // nom affiché (LOADOUT, carte d'arme du HUD), en anglais
  "prix": 6500, "niveau": 18,     // proposés par le pilote, à confirmer par le user
  "corps": [r,g,b], "matCorps": "Metal",       // couleur dominante (sert aussi à l'interface et en secours)
  "crosse": [r,g,b], "matCrosse": "Wood",
  "detail": [r,g,b],
  "accent": [r,g,b],              // néons + compteur + touche du finisher Ragdoll (poussière au sol)
  "finisher": "Ragdoll",
  "textures": "Damascus",         // = id
  "neonMat": "Metal",             // FACULTATIF : néons éteints, incrustés dans cette matière, couleur = accent
  "verre": [r,g,b], "transVerre": 0.62,        // FACULTATIF : verre teinté
  "couteau": {                    // couteau assorti (toutes les clés sont facultatives)
    "garde": [r,g,b], "matGarde": "Metal", "refletGarde": 0.12,   // garde, anneau, bride, capot, ergot
    "manche": [r,g,b], "matManche": "SmoothPlastic",               // âme, virole, arrière du manche
    "stries": [r,g,b], "matStries": "DiamondPlate",                // blocs striés + pommeau (défaut : couleur du manche)
    "plaquettes": [r,g,b], "matPlaquettes": "Metal",               // 2 plaquettes latérales du manche
    "vis": [r,g,b], "matVis": "Metal"                              // 4 vis
  },
  "sa_arme": { "couleur": "Damascus_Couleur.png", "metal": "Damascus_Metal.png",
               "rugosite": "Damascus_Rugosite.png", "normale": "Damascus_Normale.png",
               "emissif": null, "emissifForce": 0, "emissifTeinte": [r,g,b] },
  "sa_lame": null                 // ou { "couleur": "Damascus_Lame_Couleur.png", "metal": ..., "rugosite": ..., "normale": ... }
}
```

(Le JSON réel n'a pas de commentaires.)

## 4. Formats des textures

- **Arme** : 4 PNG **1024 × 1024**, 8 bits RGB, noms `<Id>_Couleur.png` (sRGB), `<Id>_Metal.png`,
  `<Id>_Rugosite.png`, `<Id>_Normale.png` (Non-Color ; normale **tangente OpenGL, Y+**, c'est ce que fait le bake
  de Blender et ce que lit Roblox). Facultatif : `<Id>_Emissif.png` (masque gris : blanc = brille, couleur donnée
  par `emissifTeinte`, force `emissifForce` entre 0,5 et 3).
- **Lame du couteau** (facultatif) : 4 PNG **1024 × 256** `<Id>_Lame_*.png`, cuits sur l'UV de `Teinte_Lame`
  (`blender/Knife.fbx`). Attention : dans le jeu la lame est retournée haut/bas (V inversé) par rapport à
  `Knife.fbx` : fais un motif qui marche dans les deux sens (pas de liseré seulement d'un côté).
- Roblox réduit toute image à 1024 px max : inutile d'aller plus haut.

## 5. L'outil commun : `blender/skins_simples/commun_skin.py`

Il fait le gros du travail. Ton script `skin_<id>.py` ne fait que créer les matériaux de zones.

```python
import os, bpy
P = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)
ID = "Damascus"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Damascus"

objs = C["preparer"](ID)                 # scène « Skin_Damascus » en direct / scène vide en headless
m_corps, n, l, b = C["nouveau_mat"]("DAM_Corps")   # UN Principled BSDF : branche des nœuds sur ses entrées
...                                      # (Base Color, Metallic, Roughness, Normal via Bump, Emission Strength)
C["appliquer_zones"](objs, {"corps": m_corps, "detail": m_detail, "cuivre": m_cuivre, "crosse": m_crosse},
                     accent=(200, 160, 90), neon_mat=None, verre=(16, 26, 32))
if C["EN_DIRECT"]:
    C["montrer"](objs)                   # le user voit le skin dans SON Blender (mode Matériau)
else:
    C["cuire"](objs, D, ID, res=1024)    # -> Damascus_Couleur/Metal/Rugosite/Normale.png (+ emissif=True)
    C["appliquer_cuit"](objs, D, ID)     # relit les cartes cuites = ce que Roblox affichera
    C["rendu_vue_jeu"](objs, os.path.join(D, "rendus", "vue_jeu.png"))
    k = C["charger_couteau"](fiche["couteau"], lame_dossier=D, lame_prefixe=ID + "_Lame")
    C["rendu_vitrine"](objs, os.path.join(D, "rendus"), couteau_objs=k)
```

- **Règle du bake** : un seul Principled BSDF par matériau de zone. Mélange les ENTRÉES (Mix Color, Map Range,
  ColorRamp, Noise/Voronoi/Wave, Bump), jamais deux shaders avec un Mix Shader (le bake ne lit que le Principled).
  Les motifs qui doivent être continus d'une pièce à l'autre : coordonnées **Object** ou **Generated** plutôt que
  UV (l'atlas est fait d'îlots découpés, un motif en UV a des coutures).
- Lame : assigne ton matériau à l'objet `Teinte_Lame` renvoyé par `charger_couteau`, puis
  `C["cuire"](objs, D, ID + "_Lame", cibles=[teinte], taille=(1024, 256))`.
- Headless (bake + rendus, peut tourner en parallèle des autres) :
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <skin_id.py>`
  (~40 s de bake, ~1-3 min de rendus). Python avec numpy (pour une texture calculée) :
  `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.

## 6. Couleurs qui marchent dans Roblox (pièges connus)

- **Néon trop clair = blanc brûlé** à l'écran (bloom) : garder le canal le plus fort ≤ ~235 et au moins un canal
  ≤ ~140 (ex. cyan (0, 138, 232) et pas (40, 224, 255)). Un néon très sombre devient gris : canal fort ≥ 150.
- **Métal sombre = noir** en jeu (il reflète un ciel souvent sombre) : pour un métal qui doit rester lisible,
  couleur de base ≥ ~90/255 ou baisser `Metal` à 0,6-0,8 ; garder du contraste entre `corps` et `detail`.
- **Lumières des maps** : GRIDLOCK est très claire et plate (tout paraît pâle et un peu bleu), d'autres sont plus
  sombres et contrastées. Les couleurs saturées de Blender ressortent souvent ternes : pousser la saturation de
  10-15 % dans la carte couleur plutôt que la luminosité.
- La vue FPS montre surtout : le **flanc droit** du carénage haut, le **dessus du barillet** et l'**arrière de
  la crosse** (voir `rendus/vue_jeu.png`). Le motif doit être lisible à cette distance (pas de détails < 2 px).
- **Rugosité** : 0,15-0,35 = poli / satiné (reflets nets), 0,5-0,8 = mat. Roblox affiche bien les variations de
  rugosité : c'est la meilleure façon de faire « gravé » ou « usé » sans exagérer la normale.
- Pas de texte, pas de logo de marque, rien de copié d'un skin existant (jeu ou arme réelle).

## 7. Caméras de rendu

- **Vue jeu** (`rendu_vue_jeu`) : exactement la caméra FPS du jeu (SHERIFF_HANCHE d'ArenaJeu, FOV vertical 80°,
  1280 × 720) avec le bras du jeu, ciel bleu-gris et soleil. C'est le rendu de référence de l'auto-critique.
- **Vitrine** (`rendu_vitrine`, studio de la skill `blender-armes`) : `vitrine_hero/profil/detail.png` pour
  l'arme, `vitrine_couteau_profil/hero.png` pour le couteau assorti (1920 × 1080, Cycles 96 échantillons).

## 8. Ce que tu livres (dans `blender/skins_simples/<Id>/`)

1. `skin_<id>.py` : génère TOUT (aperçu en direct + bake + rendus en headless), relançable ;
2. les PNG des textures (arme, + lame si tu en fais une) ;
3. `fiche.json` (champs du §3, valeurs finales) ;
4. `rendus/vue_jeu.png`, `rendus/vitrine_hero.png`, `rendus/vitrine_profil.png`, `rendus/vitrine_detail.png`,
   `rendus/vitrine_couteau_profil.png`, `rendus/vitrine_couteau_hero.png` ;
5. `COMPTE_RENDU.md` : 10 lignes max (intention, palette, matières, ce qui a été corrigé à l'auto-critique, points
   à surveiller en jeu).

## 9. Règles de travail

- **Une seule main sur le code, Studio et git : celle du pilote.** Ne modifie AUCUN fichier hors de ton dossier
  `blender/skins_simples/<Id>/` (ni `commun_skin.py` : si un outil manque, écris-le dans ton script et signale-le
  dans ton compte rendu). Pas de Studio, pas d'upload, pas de `git`.
- **Blender en direct** (le user veut voir le travail dans SON Blender, il n'y en a qu'un) : un seul skin à la
  fois. Avant d'y toucher, crée le fichier verrou `blender/skins_simples/.verrou_blender` contenant ton id ; s'il
  existe déjà, attends (vérifie toutes les 30-60 s, fais ton travail headless en attendant) ; supprime-le en
  sortant, même en cas d'erreur. Travaille dans ta scène `Skin_<Id>` (créée par `preparer`) et ne vide que ta
  collection. Jamais `read_factory_settings`, jamais de sauvegarde du .blend ouvert. Reste peu de temps en
  direct : construire l'aperçu, 1-2 `look`, puis rends la main.
- **Auto-critique** avant de livrer : compare `vue_jeu.png` à ton intention. Corrige ce qui est fade, illisible,
  trop chargé, trop sombre, ou un néon qui brûle. Au moins une itération de correction.
