# LOBBY v5 : la nouvelle direction artistique (DA) du lobby 3D

Le user : « pour le lobby, fais quelque chose de moderne, vraiment : ne garde pas cette DA comme les maps ». Les maps
(GRIDLOCK, SANDBAR, VERTEX, SNOWGLOBE : cartoon épais et brillant, bleu / orange / lavande, contours noirs) NE changent
PAS. Seul le lobby 3D change de DA (et le menu SHOP, plus attractif). Il doit être **beau, cohérent et nettement plus
haut de gamme**, pas un simple changement de teinte. Le jeu est en **événement de Noël** jusqu'au 6 janvier 2027.

## L'idée : « le salon d'hiver » (Winter Lounge)
Un grand hall contemporain, lumineux et chaleureux, comme un showroom premium ou un salon VIP d'e-sport, posé dans un
paysage d'hiver à l'heure bleue. On y entre et on se dit « waouh, c'est propre ». Mots-clés :
- **Architecture épurée** : grands volumes clairs, courbes douces et rayons généreux, arêtes nettes et fines, pas de
  surcharge, peu de matières mais bien choisies, joints creux, détails fins (liserés, gorges lumineuses).
- **Lumière intégrée** : lignes LED dans le sol et les murs, gorges lumineuses, halos, éclairage indirect ; la lumière
  guide vers les stands. Contraste **intérieur chaud / dehors froid** (ciel d'hiver bleu, neige qui tombe derrière le
  verre).
- **Matières nobles** : sol en pierre claire polie (terrazzo, léger reflet), panneaux blanc ivoire satinés, structures
  graphite, liserés en **laiton champagne brossé** (la signature du lobby), touches de **bois clair** en lattes
  (chaleur), **verre** (dôme, vitrines, garde-corps), verre givré lumineux.
- **Noël moderne** : sapin stylisé et lumineux, guirlandes de lumières blanc chaud, rouge velours profond et vert sapin
  en petites touches, or, neige ; festif et beau, jamais chargé, jamais kitsch.
- **Ce qu'on N'utilise PLUS dans le lobby** : les textures GRIDLOCK (sol, bleu, orange, mur, caisse, normale), le bleu
  (62,130,255) / orange (255,121,38) / lavande en grands aplats, les contours noirs épais, le cartoon « jouet », les
  étoiles de shérif partout, la police Fredoka sur les enseignes 3D (une police propre et moderne à la place, voir
  plus bas).

## Palette (valeurs de départ ; l'agent LOBBY 3D peut les affiner dans sa planche et les publie dans son compte rendu)
| Famille | Couleur (RGB) | Rendu Roblox conseillé | Usage |
|---|---|---|---|
| `ivoire` | 236, 232, 224 | SmoothPlastic (satiné) | grands murs, panneaux, socles |
| `graphite` | 40, 44, 54 | SmoothPlastic ou Metal mat | structures, cadres, bandeaux, contrastes |
| `pierre` | 200, 200, 204 (terrazzo clair, grain fin) | SurfaceAppearance (texture de l'agent LOBBY 3D) | sol |
| `champagne` | 205, 175, 125 | Metal / SurfaceAppearance brossé | liserés, garde-corps, ornements, lettres |
| `bois` | 196, 156, 112 (chêne clair) | SurfaceAppearance lattes | lattes murales, assises, comptoirs |
| `verre` | 205, 228, 245, transparence 0,55-0,7 | Glass | dôme, vitrines, garde-corps |
| `givre` | 228, 240, 250, transparence 0,15-0,3 | SmoothPlastic / Glass givré | panneaux lumineux, diffuseurs |
| `led_chaud` | 255, 214, 170 | Neon | lumière d'ambiance (gorges, lignes) |
| `led_glace` | 140, 220, 255 | Neon | chemins au sol, détails froids |
| `eau` | 80, 185, 235 | Glass + texture animée par le code | eau de la fontaine |
| `noel_rouge` / `noel_vert` / `or` | 165, 22, 38 / 22, 86, 56 / 255, 200, 90 | SmoothPlastic / Metal | touches de Noël |
Chaque stand garde **sa couleur de repère** (celle de son menu dans le jeu), mais en **filet de lumière** (LED fine,
halo au sol, enseigne lumineuse), jamais en grands aplats : JOUER vert (80, 230, 120), CLASSÉ violet (160, 110, 255),
BOUTIQUE or (255, 196, 80), INVENTAIRE bleu (90, 160, 255), PASSE cyan (60, 220, 255), CAISSES : la couleur de chaque
caisse. Les ronds au sol et les portails restent lisibles d'un coup d'œil pour un enfant.

Proportion conseillée : ~60 % ivoire / pierre claire, ~25 % graphite et bois, ~10 % verre, ~5 % lumière et champagne.

## Ciel et ambiance
- Le lobby a **son propre ciel** (aujourd'hui on y voit celui de la dernière map) : **heure bleue d'hiver** (dégradé
  bleu nuit en haut -> bleu clair et lueur chaude pâle à l'horizon), étoiles discrètes, une aurore légère possible,
  silhouette lointaine de montagnes enneigées ; de la neige qui tombe dehors, vue à travers le verre. Il reste **clair
  et accueillant à l'intérieur** (le jeu vise des enfants : rien de sombre ou d'inquiétant).
- Lumière intérieure chaude et généreuse, reflets doux sur le sol, un peu de bloom sur les lumières (pas trop).

## Enseignes et lettres 3D
Police propre et moderne (bâton, géométrique, en capitales espacées), lettres en champagne ou en lumière, sur fond
graphite ou verre givré. Les SurfaceGui posés par le code (LobbyMonde, Monde) suivront la même DA.

## Règles de forme
- Pas de grand aplat vide : un grand mur a un rythme (lattes, joints creux, gorge lumineuse, panneaux).
- Les objets se posent proprement (socles, plinthes, joints), aucune pièce qui flotte ou traverse.
- Tout est original (on peut s'inspirer d'architecture réelle, jamais d'un autre jeu).
- Perfs : peu de matières, textures 1024 max (512 le plus souvent), les grandes surfaces en couleur unie + matière
  Roblox quand c'est aussi beau.
