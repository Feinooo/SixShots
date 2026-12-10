# SANDBAR (id `Sandbar`) : compte rendu (passe 2 : intérieur restructuré en zones)
**Gardé** : mer, plage du sud (ponton, épis, barque à flot, bouées), falaises calcaire + herbe + palmiers, tour de maître-nageur au centre, textures, lumière.
**Nouveau plan** (200 x 200, symétrie 180°, sud décrit ; le nord est la rotation). Moins d'éléments, plus grands, voulus, séparés par des allées de sable de 12 à 30 :
- **Place de la Vigie** : la tour, sa remise, ses 2 rampes, du sable autour. **Village** (SO / NE) : trame de 12, ruelles de 8, 5 cabanes (2 où l'on entre), 2 rangées de cabines, un râtelier de surf.
- **Plage du sud** : rangée de cabines de bain, barque échouée, kiosque à glaces (cornet géant sur le toit) + chariot, dune basse, glacière, serviettes à plat.
- **Dunes du sud-est** : 2 longues dunes basses (4) avec touffes d'oyats (1,2-1,8, sans collision, ne cachent personne).
- **4 rochers à gradins** (4 → 8, perchoir) : éperons est / ouest soudés à la falaise, rochers sud-est / nord-ouest. **2 grandes rangées de 6 cabines** autour de la place.
- Plus de parasol dans l'arène. Tout couvert est solide (cabines, glacières, barque, kiosque, rochers, dunes). Promenades (4) = voies.
**Méthode** : les blocs ont été placés d'après les lignes de vue restantes, mais seulement avec de vrais éléments de zone, à 8 au moins du reste.
**Auto-critique** :
- Tour 1 (vue de haut) : zones et allées lisibles, sable dominant. Les dunes sable sur sable ne se lisaient pas → oyats. Une caméra repointée.
- Tour 2 : densité proche de GRIDLOCK, gros plans propres. Corrigé en route : remise de la tour remise en place, 2 spawns déplacés.
**Chiffres** :
- Collisions 255 (avant 339), 55 MeshParts, 41 506 triangles.
- Ligne de vue au sol 169,9 au plus (avant 208). 5 727 lignes de plus de 120, contre 22 920 sur GRIDLOCK.
- Exception : de promenade à promenade (sol 4 → sol 4) 233.
**À vérifier en jeu** :
- Teintes SurfaceAppearance (GRIDLOCK : environ +15 %). Mer = MeshPart mince.
- La diagonale entre promenades (si elle gêne : un kiosque au bout est de la promenade sud). Le perchoir des éperons (sol 8) voit la place.
