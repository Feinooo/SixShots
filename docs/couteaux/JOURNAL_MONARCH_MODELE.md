# JOURNAL : modèle et textures du WINGBEAT (identifiants internes « Monarch »)

Dossier : `blender/couteaux/monarch/` (sauf `gestes/`, à l'agent des gestes). Contrat : `CONTRAT_COMMUN.md`, commande : `DIRECTION_ARTISTIQUE.md` §0 et §1.

## OÙ J'EN SUIS

- [x] Lectures (contrat, DA, silhouettes.py, gestes_pieces.py, couteau.py, Hollyquill, mots du user)
- [x] `formes_monarch.py` (contours, nervures, profils), `build_monarch.py` (pièces, UV, FBX, fiche, vérification)
- [x] FBX utilisable par l'agent des gestes
- [x] textures (`peindre_monarch.py`)
- [x] rendus (`rendre_monarch.py`), 4 tours d'autocritique à la taille du jeu, planche, icône
- [ ] Blender du user : injoignable (essayé 6 fois entre 02:50 et 03:52)

## Décisions

- Fichiers : `formes_monarch.py` = la seule source des formes (numpy), lue par le modèle ET par la peinture. Les textures sont peintes
  par calcul dans le plan de l'aile, pas cuites : chaque rectangle de l'atlas = un plan du couteau, donc aucune couture.
- Entretoises (la DA n'en parlait pas) : ouvert, les deux ailes se recouvrent près de la queue ; fermé, B rentre dans A. Un dos plein
  se ferait traverser. Donc A tient par son pivot, une goupille dans le creux des lobes et un pont de queue ; B par une entretoise
  là où la lame ne va pas.

## POUR L'AGENT DES GESTES (03:05)

**Le FBX est utilisable** : `blender/couteaux/monarch/Knife_Monarch.fbx` (couteau ouvert, 9 pièces, 8 870 triangles) et `fiche.json` (axes,
directions, groupes, courses). Pièces, pivots et axes ne bougeront plus ; la forme des cellules et les textures, oui.
Contrôle : 0 triangle en contact sur toute la course des deux pivots (`verification.txt`, 8 281 combinaisons).
Pour poser le couteau dans un script : `matrices(L, B, Av, Ro)` dans `build_monarch.py` (mêmes axes que la fiche).

## Étapes

- 03:15 : modèle, peinture et rendus tournent (`rendre_monarch.py`). Tour 1 d'autocritique, à corriger : noir trop gris au soleil, points d'or
  du jade éteints (métal dans l'ombre du canal), jade trop sombre, vis posées à cheval sur un panneau, petit trou au départ du biseau,
  bord haché là où le poing coupe l'aile (cellules trop creuses à y > -0,5), orange un peu saumon.
- 03:35 : tour 1 corrigé. **Contour changé un peu** (pivots et longueurs identiques) : le creux entre les deux lobes passe de y = -0,27 à
  y = -0,20, car le poing coupait juste après et laissait dépasser une épine noire. FBX réexporté, toujours 0 contact.
- Goupille de A : le passage est étroit (y -0,20 ; w 0,036 ; rayon 0,0108), entre B ouvert, B fermé et le dos de la lame rentrée. Ne pas
  la grossir : le contrôle l'attrape tout de suite.

- 03:28 / 03:31 : **version mise en jeu par le pilote** : FBX de 03:28 (548 300 octets, 8 870 triangles) + les 5 cartes de 03:31.
  **Le FBX ne bouge plus.** À 03:35 j'avais lissé un petit cran dans un panneau (8 902 triangles) : annulé. Le modèle refait à 03:41 a la
  même taille à l'octet près et le même compte de triangles que celui de 03:28 ; les 5 cartes refaites avec l'ancienne lame aussi.
- Retour du jeu (GRIDLOCK) : lame blanche. Cause principale dans le code (`Eclat_Lame`, copie blanche en néon posée sur Teinte_Lame, retirée par
  le pilote). Réglage léger de la peinture en plus : plat 117 à 183 (milieu 154), gravure 67 et un tiers plus large au départ des sillons, rugosité du plat autour de
  0,39, biseaux inchangés (220). Changent : **Couleur, Metal, Rugosite, Normale**, et seulement dans le rectangle de la lame. Emissif identique.
- Points noirs le long du biseau (visibles sur les captures) : ils viennent de l'étirement des pièces de lame dans `ArenaJeu.client.lua` (« LAME
  SANS POINTS NOIRS », Teinte_Lame x 1,05 et Poli_ x 1,08 / 1,03), réglé pour le Classic. Sur ce modèle il OUVRE une fente entre y = -1,41 et -1,21.
  Mesuré par rayons : 0 rayon sur 778 664 passe sans l'étirement, 180 passent avec. À couper pour ce couteau : les pièces se recouvrent déjà.
- Nouvel éclairage de contrôle « gridlock » dans `rendre_monarch.py` (soleil 4,2, ciel blanc et turquoise) : avec l'ancienne peinture il redonne
  bien la lame blanche du jeu. Icône : vue `icone` -> `Monarch_Icone.png` (512, fond transparent, même pose que les camouflages).
- Attention : `build_monarch.py` sans argument réexporte aussi le FBX. Pour ne refaire que les cartes : `python -I -B peindre_monarch.py`.
- 04:05 : 25 images dans `rendus/`, planche et icône regardées. **Livré.** Reste à voir en jeu : la nouvelle peinture de la lame.

## Retouche demandée par le pilote (31/12, 04:20) : la lame en un seul maillage soudé

- **NOUVEAU FBX À RENVOYER** (04:18, 10 448 triangles, 8 pièces). Les 5 cartes ne changent pas (identiques à l'octet près).
- `Poli_Biseau` n'existe plus : il est soudé dans `Teinte_Lame` (552 triangles, 1 volume, 0 arête ouverte). `Corps_Talon` reste à part ; la lame
  rentre de 0,024 dedans. Groupe Lame = `Teinte_Lame`, `Corps_Talon`. Les autres groupes, les axes, les repères et l'encombrement ne bougent pas.
- Toutes les autres pièces sont devenues des volumes fermés qui se rentrent dedans de 0,003 à 0,004 (constante `ENCASTRE`) : avant, le cadre laqué
  et le jade laissaient un jour de 0,002 au ras du chant, et la portée d'or du pivot A s'arrêtait à 0,0015 du talon.
- Preuves : `verification.txt` §3 (arêtes ouvertes, fentes par rayons). Pièces décalées exprès de 0,0015 : 8 fentes sur l'ancienne lame, 0 sur la
  nouvelle. 79 585 rayons ancien / nouveau : même point, même UV, même normale partout sur la lame.
- **Pour l'agent des gestes** : retirer `"Poli_Biseau"` de l'articulation Lame (`gestes/entete.lua` ligne 54, `gestes/AnimsMonarch.lua` ligne 54) et
  de `COUL` (`gestes/simuler.py` ligne 544). Rien ne casse sans ça : un nom absent est ignoré par `Couteaux.cadres`.
