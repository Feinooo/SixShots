# CHRISTMAS CRATE v4 (Id Noel) : compte rendu

**Même modèle que la v3** : même silhouette, même taille (4,879 x 4,668 x 3,938 studs), mêmes pièces, même charnière (A-B = 3,2), mêmes marqueurs. Le code actuel marche sans changement.

## Ce qui change, et pourquoi
- **Netteté** : l'atlas est refait, chaque zone est dépliée à part avec la densité qu'il lui faut. Les panneaux passent de 63 à environ 117 px/stud : le filigrane ne bave plus quand le menu montre la caisse en très grand. La neige du dessus, qui prenait 30 % de l'atlas, en prend beaucoup moins.
- **Matières** : le noeud est maintenant en or satiné (liserés, reflet au centre, intérieur ambré) et son coeur est plissé. Le filigrane d'or est cerné de bordeaux, la laque a deux reflets de vitrine et un halo chaud sous le liseré lumineux. La neige est pailletée (fini les points bleus qui faisaient sale). Le houx est verni avec de vraies nervures, les baies ont un calice et les grelots sont nets (ceinture + fente à trous, plus de tache brune).
- **Détails en gros plan** : un rang de perles d'or serti sur le couvercle, des glaçons aussi à l'arrière (la caisse tourne au lobby, voir rendus/dos.png), des boucles du noeud plus lisses et des grelots à 12 côtés. Le flocon est peint pareil des deux côtés : vu de dos, il n'est plus bleu nuit.
- **Éclat** : nouveau `Marqueur_Eclat_7_C`, à la pointe d'un glaçon de devant (il suit le couvercle).
- **Vie** : le flocon tourne « à la brise » (rotation + oscillation sur le même axe, entre 11 et 69 degrés/s, jamais à l'arrêt). Les grelots balancent (11 degrés, 2,6 s) et frissonnent (3,5 degrés, 0,65 s). Ce sont plusieurs entrées pour une même pièce : Monde.lua et Ouverture.lua les additionnent déjà (`r = r * pose`).
- **Budget** : les marqueurs sont des tétraèdres (4 triangles au lieu de 12, même centre et même boîte de 0,1 stud) et les perles des pilastres des calottes.

## Triangles
10 822 pour les pièces + 68 pour les 17 marqueurs = **10 890 / 11 000**. La v3 en avait 10 642 + 192.

## À envoyer (blender/lobby/caisses_v4/Noel/)
`Caisse_Noel.fbx`, `Noel_Couleur.png`, `Noel_Normale.png`, `Noel_Rugosite.png`, `Noel_Metal.png` (le même atlas 1024 pour toutes les pièces texturées) et `icone_Noel.png`. Tout le reste est dans `fiche.json`. **Aucun nouveau texte.**

## À vérifier en jeu
1. Vitrine et menu : le filigrane est net en très grand, les perles sont visibles sur le couvercle et le satin brille sur le noeud.
2. Lobby : quand la caisse tourne, le dos montre ses glaçons et le flocon n'est pas sombre.
3. Le flocon accélère puis ralentit sans jamais repartir en arrière. Les grelots balancent et frissonnent, sans toucher le flocon (0 contact vérifié).
4. Les étincelles partent aussi du `Marqueur_Eclat_7_C` et suivent le couvercle à l'ouverture.
5. Ouverture : rien ne traverse le couvercle (libre jusqu'à 180 degrés) et les néons s'allument.

Rendus : `rendus/` (vitrine, vitrine_sombre, ouverte, gros_plan, gros_plan_noeud, lobby, dos, comparaison_v3_v4). Script : `caisse_Noel_v4.py`. En direct dans Blender : scène `CV4_Noel`.
