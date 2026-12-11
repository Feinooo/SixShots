# Contrat : 2 camos de Noël pour la CHRISTMAS CRATE — 2026-12-11

La caisse de Noël (seule source du bundle HOLLYQUILL, 100 exemplaires) contient aussi des objets de Noël qu'on ne
trouve que là, jusqu'à la fin de l'événement. Il en faut **deux**, faits avec la chaîne des **skins simples** (le
revolver RGX avec sa propre apparence PBR + un couteau assorti), exactement comme Sunset / Sakura / Jade / Damascus /
Obsidian Ember.

| Id | Nom en jeu | Rareté | Idée |
|---|---|---|---|
| `CandyCane` | Candy Cane | EPIC | sucre d'orge : rayures rouges et blanches en spirale propres, vernis brillant, détails vert sapin |
| `Frostbite` | Frostbite | LEGENDARY | givre : acier bleu glacier, cristaux de glace, reflets nacrés, néons bleu glace (carte émissive) |

- Originaux, beaux, « pas IA » ; ils ne doivent pas copier le Hollyquill (hérisson, piquants, ampoules) : il reste
  au-dessus de tout. Lisibles en jeu (pas trop sombres : Damascus v1 sortait noir pur ; pas de miroir qui renvoie le
  ciel). Le couteau assorti (garde, manche, stries, plaquettes, vis, + lame texturée si tu veux) va avec le Sheriff.

## Lis d'abord
- `docs/skins_simples/CONTRAT.md` et `docs/skins_simples/AJOUTER_UN_SKIN.md` (marche à suivre complète),
  `blender/skins_simples/commun_skin.py`, les 5 dossiers existants (`Sunset` = palette seule, `Obsidian` = émissif +
  lame, `Damascus` = lame + néons en métal), leurs `rendus/` et `fiche.json`.

## Livrables (dans `blender/skins_simples/CandyCane/` et `blender/skins_simples/Frostbite/`)
- `skin_<id>.py`, les cartes cuites (`<Id>_Couleur/Metal/Rugosite/Normale` [+ `_Emissif`] [+ `_Lame_*`]),
  `fiche.json`, `rendus/vue_jeu.png` + `rendus/vitrine*.png`, et pour chacun **la ligne SKINS** à coller (dans un
  fichier `ligne_skins.lua`, au format des lignes Sunset… de `src/ServerScriptService/ArenaServer.server.lua`,
  avec `camo = true`, `famille = "RGX"`, `provenance = "noel"`, `finisher = "Ragdoll"`, `textures = "<Id>"`,
  `couteau = {...}`) et **l'entrée** à ajouter dans `CARTES` de `blender/skins_simples/installer_skins_sa.lua`
  (dans un fichier `entree_installer.lua`, avec des `__ID_...__` à la place des IDs d'images : le pilote envoie les
  images et remplit).
- `COMPTE_RENDU.md` (10 lignes max par skin).

## Règles
- N'écris que dans ces deux dossiers. Ne modifie PAS `commun_skin.py` ni `installer_skins_sa.lua` ni le serveur
  (propose tes changements dans ton compte rendu si besoin). Pas de Studio, pas d'upload, pas de git.
- Blender **headless** (le Blender ouvert est celui du user, d'autres agents l'utilisent) :
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script> -- <args>` (chemins
  ABSOLUS). Python numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.
- Auto-critique (au moins 2 tours) sur `vue_jeu.png` et la vitrine : lisible ? beau ? festif sans être chargé ?
