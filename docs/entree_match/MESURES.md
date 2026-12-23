# Entrée dans un match : map chargée avant, bots sans saccade (2026-12-23)

Demande : « lorsque l'on rejoint une game, fais en sorte que les bots ne saccadent pas dans leurs déplacements, que la map soit
bien chargée avant ».

## Les deux causes trouvées

1. **Rien n'était chargé avant.** Les maps sont à plus de 3 000 studs du lobby (streaming) : le joueur était placé dans l'arène à
   0,4 s, pendant que les pièces, les images et les bots arrivaient encore (jusqu'à 2,5 s).
2. **Les bots étaient confiés à l'ordinateur du joueur.** `Humanoid:EquipTool` efface `SetNetworkOwner(nil)`. Le verrou était posé
   juste avant de donner le revolver, donc perdu : à l'arrivée d'un joueur, la physique de tous les bots se figeait ~0,4 s (le
   passage de main), puis la moitié restait calculée chez lui pendant tout le match. Un tricheur pouvait aussi les déplacer.

## Ce qui a changé

- `ServerScriptService.EntreeMatch` + `ReplicatedStorage.ChargementMap` : la map en tête du vote charge pendant les 10 dernières
  secondes ; à l'entrée, le joueur attend au lobby derrière l'écran (barre = vraie progression) jusqu'à ce que les pièces, les
  images et les bots soient là (8 s au plus), puis il est placé. Protégé 3,5 s au lieu de 2, car l'écran s'ouvre après l'arrivée.
- `ZONE_COUTEAU.auServeur(modele)` (ArenaServer) : à appeler APRÈS chaque `EquipTool` d'un bot.

## Mesures (Studio, Wi-Fi simulé : 30 ms + 12 à 15 ms de variation, 0,2 à 0,3 % de pertes, ping ~75 ms)

« Gros à-coups » = images où la vitesse affichée d'un bot s'écarte de plus de 35 % de sa vitesse moyenne sur 5 images.
Les maps ne sont pas les mêmes d'une ligne à l'autre : c'est un ordre de grandeur.

| Moment | Gros à-coups, 3 premières secondes | Ensuite |
|---|---|---|
| Avant, en rejoignant (GRIDLOCK) | 28 % | 2 à 8 % |
| Écran seul, départ de match (PORT CARGO) | 31 % | 1 à 5 % |
| Écran + bots au serveur, départ (PORT CARGO) | 5 % | 1 à 3 % |
| Écran + bots au serveur, en rejoignant (PORT CARGO, 6 fois) | 2 à 16 % | 0 à 15 % |

- Bots confiés au joueur après la correction : 0 sur 12 247 mesures.
- Tirs sur des bots qui courent : 24 acceptés sur 24 (ping 76 ms).
- Écran de chargement : 2 à 3,5 s (AGE_BOTS est passé de 1,2 à 1,8 s après les mesures « en rejoignant » : environ +0,5 s).
- Cas vérifiés : réapparition (pas d'écran), quitter pendant le chargement, match qui finit pendant le chargement, iPhone simulé.
- Pas essayé : un vrai téléphone, un vrai serveur en ligne, plusieurs vrais joueurs, un duel classé.
