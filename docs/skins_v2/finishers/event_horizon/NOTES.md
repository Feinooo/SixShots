# EVENT HORIZON et MILKY WAY : les deux finishers du couteau ANDROMEDA (id interne Andromeda)

- **EVENT HORIZON** (kills 1 à 4, 1,70 s) : un trou noir s'ouvre sur sa poitrine, cerné d'un disque d'or et de feu. La victime s'étire comme un
  spaghetti, s'enroule et file dedans ; la bille rote, se referme, un anneau de lumière file à plat. Il reste une étoile.
- **MILKY WAY** (5 kills d'affilée et plus, 3,60 s) : une étoile s'allume sur son cœur, elle se lève, bras écartés, devient un morceau de nuit cerné
  d'or et part en poussière d'étoiles, des pieds à la tête. La poussière s'ouvre en une galaxie spirale au-dessus des têtes, le noyau bat, tout se
  replie en un trait qui monte.

**Moments : ceux de la direction artistique, rien n'a bougé.** Une précision : le noyau bat deux fois, à 2,60 **et 2,76**. Les sons
`KA_Finisher` et `KA_Finisher_Special` (`audio/skins_v2/andromeda/`) sont déjà calés sur ces constantes, second battement compris.

**État : jamais vu dans Roblox.** Tout est jugé au banc d'essai et sur des images calculées.

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherAndromeda.lua` | le module, pour ReplicatedStorage (ModuleScript « FinisherAndromeda ») |
| `Andromeda_Effets.fbx` | 11 maillages et 3 repères, en gris (le code pose la teinte). Fait par `decors.py` à partir de `formes.py` ; mesures dans `fiche.json` |
| `MW_Galaxie.png` | 1024 x 1024, **en couleurs** : la galaxie, peinte par calcul (noyau, deux bras, poussières sombres, nébuleuses, étoiles) |
| `EH_Disque.png`, `EH_Lentille.png` | le disque (1024) et l'arche de lumière autour de la bille (512), **en couleurs** |
| `EH_Onde.png`, `AN_Etoile.png`, `AN_Semis.png`, `MW_Trait.png` | en blanc, teintés par le code : l'anneau qui file, l'étoile, une poignée d'étoiles, le trait |
| `couleurs/` | les trois images en couleurs, pour Red Giant, Pulsar, Stardust et Wormhole |
| `textures.py` | fait toutes les images |
| `etude/1_` à `6_*.jpg`, `etude/film.mp4` | écran du tueur, 40 studs, de côté, cas difficiles, ombre et nuit, les 4 couleurs ; le film passe à vitesse réelle puis trois fois plus lent |
| `etude/*.py`, `etude/*.lua` | banc d'essai, mesure d'équité, images (outils, rien à mettre dans le jeu) |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherAndromeda`.
2. **Modèle** : importer `Andromeda_Effets.fbx`, le nommer `AndromedaEffets`, dans ReplicatedStorage. Garder les noms et les trois `Marqueur_*`. Sans lui,
   ou incomplet, `demarrer` rend nil : le corps disparaît au bon moment, sans erreur.
3. **Registre**, `Couteaux.lua` (`M.FICHES`) : `Andromeda = { anims = "AnimsAndromeda", finisher = "FinisherAndromeda", cache = 0.70 },`
   (`cache` ne sert que si le module manque ; sinon `M.eclat(serie)` répond 0,70 ou 1,35.)
4. **Images** : envoyer les 7 PNG en type Image, mettre les ids dans `IMAGES`. Les 12 de `couleurs/` vont dans `PEINTURES` (id à 0 : la couleur garde
   l'image de base).
5. **Sons** : ids dans `SON`. Les volumes (1,40 et 1,48) viennent de `audio/skins_v2/andromeda/SONS.md`. Tant qu'un id est à 0, un souffle du jeu le remplace.
6. **Couleurs** : les repères du §6, dans `CouleursSkins`.

## 3. Le déroulé, pour le son

| EVENT HORIZON | | MILKY WAY | |
|---|---|---|---|
| 0,02 | le point noir s'ouvre | 0,04 | une étoile s'allume sur son cœur |
| 0,05 à 0,34 | le disque se déploie | 0,06 à 0,62 | elle se lève, bras écartés ; la nuit la prend |
| 0,07 à 0,69 | elle s'étire et s'enroule | 0,42 à 1,58 | deux volutes d'étoiles montent autour d'elle |
| 0,36 / 0,47 / 0,58 | trois bouchées, la bille gonfle | 0,55 à 1,20 | poussière, des pieds à la tête |
| **0,70** | avalée : la bille s'élargit (`ECLAT`) | 1,15 | l'étoile flambe, le buste part |
| 0,835 | elle rote | 1,05 à 1,85 | la galaxie s'ouvre (1,35 : `ECLAT`) |
| 0,95 à 1,05 | elle se referme | **2,60 et 2,76** | le noyau bat |
| 0,96 à 1,42 | l'anneau file, 6 studs | **2,90 à 3,14** | elle se replie en tournant plus vite |
| 0,97 à 1,70 | l'étoile ; elle brille à 1,22 | 3,02 à 3,34 | le trait monte ; l'étoile flambe en haut à 3,32 |
| | | 3,02 à 3,55 | quelques étoiles d'or retombent |
| | | 3,60 | fin |

## 4. Réglages, en tête du module

| Réglage | Valeur | Effet |
|---|---|---|
| `PLAQUES` | `"gui"` | comment les images sont posées. `"decal"` si `"gui"` scintille de loin ou passe devant les murs (§7, point 1) |
| `BILLE`, `DISQUE`, `ONDE` | 0,60 / 2,15 / 6 | rayons, en studs |
| `DIGERE` | 0,55 | opacité du disque une fois la victime avalée. **Ne pas monter (équité)** |
| `TOURS` | 0,72 | tours de la victime. Au-dessus de 1, on ne suit plus |
| `CHAINE`, `MINCE` | par membre | qui est pris en premier ; l'épaisseur des spaghettis |
| `GALAXIE` | rayon 5,6, penche 18°, recul 4,2, dessous 5,1 | 5,6 est le bord de l'image : les bras font 9 studs. `dessous` : hauteur de son bord le plus bas. **Ne pas baisser (équité)** |
| `VOILEE` | 0,45 | opacité de la galaxie quand un adversaire visible passe derrière |
| `TABLEAU`, `BASSE` | rayon 2,9 et 2 | la galaxie devant un mur proche, et sous un plafond bas (§9) |
| `LEVEE`, `DERIVE` | 2 / 1,5 | elle se lève de 2 studs et recule de 1,5. Tueur à moins de 6,5 studs, ou mur derrière elle : 0,8 à 1,2 stud, sinon sa tête sort de l'écran |
| `ORDRE`, `FOND` | par membre | qui devient poussière, et quand |

## 5. Coût (mesuré par le banc) et équité

| | EVENT HORIZON seul | 3 effets déjà en cours | MILKY WAY seule | 3 effets déjà en cours |
|---|---|---|---|---|
| Pièces | 10 | 9 | 14 | 10 |
| Triangles | 2 516 | 2 244 | 4 060 | 3 020 |
| Particules vivantes, au plus | 14 | 6 | 51 | 23 |
| Déplacées par image (corps compris) | 22 | 21 | 25 | 22 |
| `Size` changées par image, au plus | 22 | 21 | 12 | 10 |
| Lumière | 1 | 0 | 1 | 0 |

Zéro connexion, un seul `BulkMoveTo` par image, 55 à 137 rayons au départ et presque aucun ensuite. **Le coût le moins connu** : EVENT HORIZON change la taille des
membres de la victime à chaque image pendant 0,6 s. À regarder au MicroProfiler, avec un avatar très habillé.

**Équité, calculée** (`etude/equite.py` : des rayons de la caméra vers un corps placé de 3 à 40 studs derrière ; caché = les trois quarts du corps
derrière plus de 60 % d'opacité) :

- EVENT HORIZON, du début à 0,70 : il ne cache personne que la victime, debout, ne cachait déjà. Une fois la victime avalée, un adversaire pile dans l'axe
  reste caché 0,10 s. Seul cas plus long : 0,33 s à 40 studs, vu d'en haut, à cause de la bille. D'où la règle suivante.
- **La bille repue et la galaxie s'effacent à moitié (`VOILEE`) dès qu'un adversaire visible est derrière** (`O.adversaireDerriere`). Essayé au banc : la bille à
  0,72 s, la galaxie 0,08 s après son ouverture. Derrière un mur ou à côté : rien ne bouge, l'effet ne dénonce personne.
- MILKY WAY ne cache personne, de face, de côté ou à 40 studs. Deux cas où elle le ferait sans `VOILEE` : vue d'un toit, et sous un plafond bas, où elle flotte
  à hauteur de tête. Essayé sous un plafond à 5,6 avec un adversaire dans l'axe : 1,63 s caché sans la règle, 0,00 s avec elle. S'il arrive derrière une galaxie déjà ouverte, l'effacement prend environ 0,2 s (estimé, pas mesuré).

## 6. Teintes repères (`K_Andromeda`) et couleurs à 10 R$

```lua
K_Andromeda = { { 212, 162, 74, "oro" }, { 255, 226, 178, "noyau" }, { 190, 92, 26, "braise" }, { 22, 26, 70, "voile_nuit" }, { 96, 168, 226, "bras" },
	{ 58, 92, 190, "bras_fonce" }, { 196, 62, 140, "neb_foncee" }, { 190, 134, 62, "noyau_dore" } },
```

À réunir avec les repères des gestes du couteau s'ils ont la même ligne. Mêmes noms de rôles que `constellation/NOTES.md` quand la teinte est la même.
**`voile_nuit` de Red Giant est une nuit prune, pas le rouge de son ciel (70,20,20)** : sur la victime, il ferait un voile rouge, interdit par le contrat. Les valeurs vont dans `lumieres` de chaque palette ; l'ambre et la lueur du module suivent toutes seules le repère le plus proche.

| | oro | noyau | braise | voile_nuit | bras | bras_fonce | neb_foncee | noyau_dore |
|---|---|---|---|---|---|---|---|---|
| Rôle | anneau, pépites, onde | étoiles, trait | pépites du bord | la nuit sur la victime | étoiles du bord | étoiles du dedans, volute | nébuleuses | noyau, volute |
| Red Giant | 214,138,108 | 255,236,190 | 150,42,24 | 44,28,40 | 232,118,40 | 176,46,18 | 190,26,52 | 214,140,70 |
| Pulsar | 178,186,198 | 236,246,250 | 30,92,124 | 10,24,42 | 70,196,226 | 30,84,150 | 60,140,200 | 120,190,214 |
| Stardust | 222,190,132 | 255,240,214 | 176,84,120 | 84,60,128 | 232,152,186 | 150,84,160 | 206,84,140 | 214,164,120 |
| Wormhole | 176,122,74 | 236,246,214 | 84,42,150 | 12,54,48 | 64,214,178 | 16,128,112 | 130,60,200 | 150,200,120 |

La variante se lit dans l'attribut `Variante` du module (`K_Andromeda_RedGiant`, etc.).

## 7. À regarder en jeu, dans cet ordre

1. **Les images posées dans l'espace** (SurfaceGui sur une plaque invisible : jamais essayé ici). La galaxie et le disque sont-ils à leur place, à l'endroit,
   sans bord carré, cachés par les murs ? À 40 studs, les étoiles scintillent-elles ? Sinon `PLAQUES = "decal"`.
2. **La bille** : du néon noir, sans aucun reflet. Si elle est grise, passer en SmoothPlastic noir.
3. **L'ordre des transparences** : l'arche devant la bille, le bas du disque devant la bille, le haut derrière.
4. **Le spaghetti avec de vrais avatars** : R15 habillé, cheveux larges, vêtement 3D (il ne peut pas s'étirer, il s'efface en 0,10 s), R6.
5. **La nuit sur la victime** (`Highlight`) : à 1,10 à 1,20 s, le buste s'efface-t-il en bleu nuit, sans repasser par ses couleurs ?
6. **Le néon des étoiles en plein soleil** : s'il vire au blanc, assombrir `BRAS`, `BLEU`, `ROSE`, `NOYAU`.
7. Un adversaire derrière le trou, puis derrière la galaxie ; mur à 1,5 stud ; plafond bas ; victime en glissade ; 4 kills en 2 s au téléphone.
8. Kill refusé à 0,3 s puis à 0,9 s (latence simulée) : le corps revient entier, à sa taille.
9. Le 5e kill lance bien MILKY WAY, et les sons tombent sur l'image.

## 8. Ce qui est vérifié, et comment

`etude/banc.py` fait tourner **le vrai module et le vrai OutilsPremium.lua** hors de Roblox, dans un faux moteur sévère. **710 situations sur 710** sont bonnes :
110 choisies (murs à 1,5, 3 et 7 studs, couloirs, placard, plafonds, vide, glissade, trapu, très grand, chapeau, vêtement 3D, tueur de 2 à 9 studs, 12 images/s, 8 kills
refusés à divers moments, 5 charges, un adversaire derrière) et 600 tirages au hasard. À chaque image : rien dans un mur, un sol ou un plafond, pièces inertes, budgets tenus ; à la fin ou
après une interruption : plus rien. Modèle absent, incomplet, panne au démarrage : sans dégât. Encore 230 bonnes sur 230 avec `"decal"`.

**Pas vérifié** : tout ce qui est au §7, le coût réel au téléphone, le son avec l'image. Les images d'étude viennent d'un petit moteur maison (`apercu.py`) : bonnes places,
bons moments, bonnes textures ; néon, flou et voile approchés.

## 9. Écarts avec la direction artistique

- **La galaxie est au-dessus des têtes** (bord le plus bas à 5,1 studs des pieds), pas « au-dessus du sol » : c'est ce qui garde les adversaires visibles.
- **Elle se lève de 1,2 stud seulement quand le tueur est tout près** (2 studs à 6,5 studs et plus).
- **Elle penche son bord proche vers le haut** : le tueur la voit d'en dessous, tout entière. Chaque joueur la voit de sa belle face.
- **Le buste ne s'effrite pas jusqu'au bout** : tête, épaules et buste s'effacent ensemble sous l'éclat de l'étoile. Membre par membre, il restait une tête seule en l'air.
- **Un mur juste derrière la victime** : la galaxie se dresse devant lui comme un tableau, plus petite et plus basse. À plat, elle passait au-dessus du tueur,
  hors de l'écran. **Plafond bas** : petite (4 studs), de face, à la place où la victime flottait ; le trait ne monte presque pas. **Mur de côté** : elle se pousse,
  puis rétrécit (1,35 stud de rayon au fond d'un placard).
- **Qui ne voit pas la victime** n'a qu'une galaxie de 2,2 studs, plus basse : sinon elle dénoncerait le combat par-dessus les murs.
