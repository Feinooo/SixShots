# PATCH — caméra du lobby

Un nouveau module + UNE ligne à changer dans un script existant (ClientLobby.client.lua n'est PAS dans la liste des
fichiers modifiés par une autre session : le patch s'applique sur la copie de travail actuelle).

## 1. Nouveau module (fichier complet fourni)

| Fichier fourni | Où l'installer dans le dépôt | Type dans Studio | Parent dans Studio |
|---|---|---|---|
| `docs/fin_de_partie/camera_lobby/CameraLobby.lua` | `src/StarterPlayerScripts/ClientLobby/CameraLobby.lua` | **ModuleScript** nommé `CameraLobby` | `StarterPlayer.StarterPlayerScripts.ClientLobby` (le LocalScript `ClientLobby`, avec ses autres modules `Glisse`, `Zones`...) |

Copier le fichier tel quel (aucune dépendance : il n'utilise ni `ctx`, ni Etat, ni les autres modules ; il lit
seulement `workspace.Lobby`, `ReplicatedStorage.LobbyMonde`, `Player.EnArene`, `Player.VitrineOuverte`,
`Player.OuvertureCaisse`).

## 2. Modification de `src/StarterPlayerScripts/ClientLobby.client.lua`

Ligne 78-79 (liste `ORDRE` du chargeur de modules). Texte à trouver (unique dans le fichier) :

```lua
"SonsBoutons", "Admin", "Glisse", "TitreVIP" } -- (2026-12-13, LOBBY v5) TitreVIP ; (2026-12-16) ChoixDepart (5 Sheriffs basiques)
```

Texte de remplacement :

```lua
"SonsBoutons", "Admin", "Glisse", "TitreVIP", "CameraLobby" } -- (2026-12-13, LOBBY v5) TitreVIP ; (2026-12-16) ChoixDepart (5 Sheriffs basiques) ; (2026-12-18) CameraLobby (la caméra du lobby reste à l'intérieur)
```

Rien d'autre : le chargeur appelle déjà `require` (dans un `pcall`) puis `mod.init(ctx)` (dans un `pcall`) pour chaque
nom de la liste ; `CameraLobby.init` accroche une étape de rendu `SixShotsCameraLobby` (priorité Camera + 4). Si le
module avait une erreur, le chargeur affiche un `warn("[LOBBY] module CameraLobby : ...")` et le reste du lobby marche
(on retrouve alors la caméra normale de Roblox).

## 3. Ce qui n'est PAS touché

`ArenaServer`, `ArenaJeu.client.lua`, `ArenaMenu.client.lua`, `Vitrine.lua`, `Ouverture*.lua`, `Glisse.lua`, `LobbyMonde.lua`,
la map du lobby (aucun décor ni collision n'est ajouté, retiré ou déplacé), `StarterPlayer.CameraMaxZoomDistance` (reste 20).

## 4. Retour arrière

Retirer `, "CameraLobby"` de la liste `ORDRE` (ou mettre `ACTIF = false` dans le bloc `R` du module) : la caméra du lobby
redevient celle de Roblox, exactement comme avant.
