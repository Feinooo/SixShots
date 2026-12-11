# Contrat du modèle : la TÊTE DE DRAGON DE FEU du finisher « WYRM'S MAW » (Wyrmfire)

À lire avec `docs/wyrmfire/DIRECTION_ARTISTIQUE.md` (surtout §0 et §5). Le pilote fait l'upload, l'installation dans
Studio, le code du finisher et les tests en jeu. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. À quoi elle sert

Au 5e kill de série (et après), quand on tue au Wyrmfire : le sol se fend en cercle de lave sous la victime, cette
**tête de dragon géante** surgit du sol, se dresse, gueule grande ouverte, puis **referme ses mâchoires sur la
victime** et éclate en colonne de feu. En jeu, elle fait ~9-11 studs de long (la victime fait ~5 studs) ; le jeu la
rend en **feu** : matière Neon / champ de force translucide orange-jaune, particules de flammes et de braises. Elle
n'a donc **pas de texture** : c'est sa **silhouette** et ses **facettes** qui comptent.

## 2. Style

- **Tête de dragon stylisée « taillée dans le feu »** : grandes facettes nettes (façon gemme / flamme figée), pas un
  modèle réaliste plein de détails. Silhouette forte et lisible de loin, même en contre-jour : long museau, arcades
  sourcilières marquées, **deux grandes cornes** qui balaient vers l'arrière, **crocs** bien visibles (haut et bas),
  **collerette de flammes** à l'arrière du crâne (pointes effilées qui ondulent comme des langues de feu), un bout de
  **cou** sous la tête.
- Original : ce n'est la copie d'aucun dragon connu (film, jeu, logo). Ni mignon, ni « jouet ».
- **Rien du Hollyquill** : pas de piquants de hérisson, pas de spirale, pas de forme de sapin.

## 3. Repères, axes, échelle

- Blender en mètres, **longueur totale ≈ 1,0 m** (du bout du museau à l'arrière de la collerette ; le jeu met à
  l'échelle). Transformations appliquées.
- Orientation : le **museau pointe vers +Z** (la tête sort du sol vers le haut), la gueule s'ouvre dans le plan YZ :
  crâne et mâchoire du haut côté **-Y**, mâchoire du bas côté **+Y** ; charnière parallèle à X.
- Modèle **gueule FERMÉE**.

| Pièce / repère | Ce que c'est | Ce que le jeu en fait |
|---|---|---|
| `Tete_Crane` | crâne + mâchoire du haut + crocs du haut + cornes + collerette + cou | la tête entière (bouge en bloc) |
| `Tete_Machoire` | mâchoire du bas + ses crocs | tourne autour de `Marqueur_AxeMachoire` : s'ouvre grand, puis CLAQUE |
| `Tete_Yeux` | les deux yeux (une pièce) | blanc-jaune incandescent |
| `Tete_Gorge` | l'intérieur de la gueule / la gorge (une coque qui ferme le fond de la bouche) | le cœur le plus brillant du feu |
| `Marqueur_AxeMachoire` | petit cube sur l'axe de la charnière | lu par le jeu |
| `Marqueur_Gueule` | centre de la bouche quand elle est grande ouverte (là où la victime se retrouve) | lu par le jeu |
| `Marqueur_Base` | bas du cou (le point qui sort du sol en premier) | lu par le jeu |

- Gueule ouverte à l'angle proposé : la bouche doit être assez grande pour avaler un personnage (vue de face, ouverture
  ≥ ~45 % de la longueur de la tête), et la mâchoire ne traverse ni le crâne ni le cou.
- Les crocs du haut et du bas s'emboîtent quand la gueule est fermée (pas de croc qui traverse l'autre mâchoire).

## 4. Budget

- **2 500 à 6 000 triangles** au total, facettes plates (ombrage plat ou normales nettes), géométrie fermée (pas de
  trou visible, pas de face retournée). Un matériau uni par pièce (couleurs de prévisualisation : crâne / mâchoire
  orange (255, 110, 30), gorge jaune (255, 210, 90), yeux blanc-jaune (255, 245, 200)).

## 5. Ce que tu livres (dans `blender/wyrmfire/tete_finisher/`, et nulle part ailleurs)

1. `build_tete.py` : génère tout (aperçu en direct + rendus + export en headless), relançable ;
2. `Wyrmfire_TeteFinisher.fbx` (les 4 pièces + les 3 repères ; repères = petits cubes de 1 cm, cachés ou non) ;
3. `fiche.json` : `{ "longueur_m": ..., "axe_machoire": [x,y,z], "angle_ouvert_deg": ..., "angle_max_deg": ...,
   "gueule": [x,y,z], "base": [x,y,z], "triangles": { "Tete_Crane": n, ... } }` (`angle_ouvert_deg` = rotation signée
   autour de +X en Blender qui ouvre la gueule grand) ;
4. `rendus/` (fond sombre, matériaux émissifs pour voir ce que ça donnera en jeu) : `tete_34_fermee.png`,
   `tete_34_ouverte.png`, `tete_profil_ouverte.png`, `tete_face_ouverte.png`, `tete_silhouette.png` (en noir sur blanc,
   pour juger la silhouette) ;
5. `COMPTE_RENDU.md` (10 lignes max).

## 6. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/wyrmfire/tete_finisher/`. Pas de Studio, pas d'upload, pas de `git`.
- Travaille surtout en **headless** (`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`,
  chemins ABSOLUS). Pour montrer la tête au user dans SON Blender (une fois, à la fin, c'est apprécié) : verrou
  **commun** `C:\Users\User\Documents\SixShots\blender\.verrou_blender` pris de façon atomique (Git Bash :
  `( set -o noclobber; echo wyrmfire_tete > /c/Users/User/Documents/SixShots/blender/.verrou_blender )` ; si la
  commande échoue, un autre agent l'a : n'insiste pas), ta scène à toi `Wyrmfire_Tete`, ne vide que ta collection,
  jamais `read_factory_settings`, jamais de sauvegarde du .blend ouvert ; supprime le verrou en sortant, même en cas
  d'erreur, et ne le garde pas plus de 5 minutes.
- **Auto-critique** (au moins 2 itérations) sur la silhouette et les vues ouvertes : corrige une tête molle, ronde,
  mignonne, illisible en silhouette, des crocs qui se traversent, une gueule trop petite.
