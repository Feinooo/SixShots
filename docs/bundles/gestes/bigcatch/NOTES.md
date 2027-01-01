# BIG CATCH, le Sheriff : notes pour le pilote

`AnimsSheriffBigCatch.lua` → ReplicatedStorage, ModuleScript `AnimsSheriffBigCatch` (`SkinsPremium` a déjà sa ligne).

## À poser
1. **Quatre images à envoyer**, leurs identifiants à écrire dans `M.IMAGES` (lignes 66 à 69 du module, à la place de `rbxassetid://0`) :
   `gerbe` = `SB_Gerbe.png` (ici) ; `goutte`, `bulle`, `cercle` = `SB_Goutte.png`, `SB_Bulle.png`, `SB_Cercle.png` de `docs/bundles/finishers/gulp/` (les mêmes que GULP : un seul envoi, mêmes identifiants aux deux endroits).
   Tant qu'elles sont à 0, le module prend des images de secours : la gerbe devient une lueur ronde, les gouttes des étincelles, la bulle un cercle. **Juger les effets après l'envoi.**
2. **Couleurs à 10 Robux** : une seule ligne pour l'arme et le finisher dans `CouleursSkins.ANCRES`. L'eau reste de l'eau ; seules la traînée et la lueur du coup changent :
   `BigCatch = { { 150, 220, 150, "principal" }, { 120, 205, 165, "garde" }, { 200, 235, 215, "garde" }, { 232, 218, 184, "garde" }, { 46, 98, 48, "garde" } },`
3. Les sons : identifiants remplis ; plusieurs étaient encore « Reviewing » dans `identifiants.json`.

## Teintes repères (4)
| Teinte | Constante | Rôle |
| --- | --- | --- |
| 150, 220, 150 | `LIGNE` | traînée de la balle, lueur du coup, fin de la gerbe (la même que le couteau) |
| 120, 205, 165 | `EAU` | bord des gouttes (GULP) |
| 200, 235, 215 | `EAU_CLAIRE` | gerbe, gouttes, bulle, cercles (GULP) |
| 232, 218, 184 | `CREME` | cœur de l'éclat, lumière qui court sur les écailles |

## Réglages, en haut du module
| Constante | Ce qu'elle fait |
| --- | --- |
| `REPOS`, `REPOS_SERIE`, `REPOS_VISEE` | nageoires au repos (20), à partir de 3 kills (34), en visée (20, jamais plus) |
| `PISTES` | tout ce qui bouge sur l'arme, geste par geste : secondes, valeurs, courbes |
| `CRANS`, `PLOC` | moments des battements de nageoires au kill (ceux des sons) et du « ploc » du 5e |
| `RACCORD` | temps pour remettre l'arme en place quand un geste est coupé (0,10) |
| `MONTEE` | hauteur de la bulle (0,20 m du modèle) |
| `hoche` (dans « LE KILL ») | le petit coup de tête de chaque bouchée, 1,7 et 1,2 degré ; 3,2 au « ploc » |

## Coût
- Particules : 0 au repos, 6 par tir à la hanche, 2 en visée, 6 ou 7 aux kills 1 à 3, 16 au 4e, 28 au 5e (moins d'une seconde), 8 pour la bulle, 5 à l'inspection.
- Aucun objet créé pendant un tir ou un kill (hors sons) : émetteurs et petites lumières du tir fabriqués une fois, gardés dans `Terrain`. Aucune pièce en plus.
- Calcul : 0,9 ms par image dans le banc, **toute la boucle de la vue comprise**, sans compilation ; à mesurer en jeu.

## Ce que fait la série
1 à 2 kills : il mâche deux fois, les nageoires battent une fois par cran du son et jettent une goutte. 3 : elles restent ouvertes à 34. 4 : deux gouttes par battement. 5 et plus : en plus, « ploc », éclaboussure, couronne de gouttes et
deux cercles autour de la gueule, nageoires grandes ouvertes ; et au repos un frisson de nageoires toutes les 2 à 3 s. Pas de lumière, pas de finisher spécial (EPIC). En visée : les nageoires bougent, aucune goutte.

## Écarts avec le contrat ou la direction artistique
1. **« Aucune particule à moins de 150 px du réticule » n'est pas tenable pour l'éclat du tir** : la bouche du canon est elle-même à 54 px du réticule à la hanche, 39 px en visée. À la hanche le bord de la gerbe passe à 9 px (0,12 s), les
   gouttes partent vers le bas. En visée, un petit éclat seul, dont le haut reste 20 px sous la ligne de mire : l'arme le cache presque entier. La bulle passe à 101 px au plus près.
2. Le barillet se referme PILE à 1,36 s (ailleurs il commence à 1,36) : c'est là que tombe le son. La main ne change pas.
3. Le chien finit d'être armé à 0,588 s (sortie) et 1,80 s (recharge), moments des sons ; il dépasse un peu l'horaire de l'animation commune. Aucun délai de tir n'est touché.
4. De dos on ne voit pas sa mâchoire : chaque bouchée est doublée d'un petit coup de tête, sinon le geste ne se voyait pas.
5. Le 5e kill de la banque commune joue 15 % plus fort : retiré ici (la montée est dans les fichiers).

## À essayer en jeu, dans l'ordre
1. La bulle de l'attente (rester 10 s sans bouger) : elle doit monter toute seule et rester en place si la main bouge. Si elle reste collée au canon ou part de travers, c'est `LockedToPart` dans `creerBulle`.
2. Tirer vite à la hanche : si la gerbe gêne, baisser les trois `Size` de `f.gerbe` (0,45 ; 0,92 ; 1,08).
3. Une série jusqu'à 5 : si le « ploc » se voit mal sur une carte claire, monter `w.eGerbe` (1,10).
4. Inspection : relancée en boucle avec V, coupée par un tir, par la visée, par la recharge.
5. Le « sursaut » : s'il lasse, baisser les 0,12 et 0,16 de la clé 0,385 dans `attenteSheriffBigCatchSursaut`.

## Pas vérifié
- Rien n'a tourné dans Studio : tout vient du vrai module joué dans un faux moteur (`banc/`), avec la boucle de la vue en main d'ArenaJeu.
- Les sons : jamais écoutés, seulement calés sur `contacts.json` (à 15 ms).
- Le rendu réel des particules (flou, profondeur : sur les planches elles passent devant l'arme, même quand l'arme les cacherait), la petite lumière du coup, le coût sur téléphone.
- Les planches viennent de `apercu.py` (sans Blender), pas de Blender : la file était pleine, le contrôle croisé a été retiré de la file avant de passer. `planches.py` se charge et rend, mais aucune planche Blender n'est allée au bout.
- Le modèle : géométrie du 1er janvier, 21 h 55 (celle de `_cache/geo.npz`) ; si son auteur retouche les nageoires ou la carcasse, relancer `simuler.py`.

## Le banc (`banc/`)
Python = celui de Blender : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B <script>`.
`simuler.py [geo.npz]` les preuves (1 min 30) · `apercu.py <travail> <sortie> [scènes]` les planches sans Blender (celles de `planches/`) · `planches.py` les mêmes dans Blender · `gerbe.py` dessine `SB_Gerbe.png` ·
`scenes.py`, `lua.py`, `jeu.lua`, `moteur.lua`, `maths.py` : le faux moteur, repris du banc du LAST TRAIN. `<travail>/modele/` = copie de `geo.npz`, du FBX et des cartes.
