# Six Shots

Jeu **Roblox** de combat en arène à la première personne : chaque joueur n'a qu'un **revolver** (le « Sheriff », 6 balles) et un **couteau**. Match à mort, vitesse et précision.

![Sheriff, skin Gaia](blender/gaia/rendus/gaia_34.png)

## Le jeu

- **Match à mort** à 8 combattants (les places libres sont prises par des bots).
- **Sheriff** : revolver de 6 balles, rechargées une par une ; vrai trajet des balles (vitesse, gravité, ricochets, traversée des matériaux) et compensation du lag côté serveur.
- **Couteau** : enchaînement de 4 coups au clic gauche, sortie lancée en l'air.
- **Pas de régénération** : chaque kill rend +20 PV.
- À la mort : 10 s de spectateur, Espace pour réapparaître, sinon retour au menu.
- **Menu 3D** : PLAY, LOADOUT (skins), LEADERBOARDS (top 100 : kills, meilleures séries), SETTINGS (touches modifiables, sauvegardées).
- **Vote** entre deux maps au début de chaque match.

### Touches par défaut (PC)

| Action | Touche |
|---|---|
| Tirer / frapper | Clic gauche |
| Viser | Clic droit |
| Glissade | Ctrl |
| Inspecter l'arme | T |
| Sheriff / couteau | 1 / 2 |
| Se déplacer | Z Q S D (W A S D) |

## Contenu du dépôt

```
src/
  ServerScriptService/ArenaServer.server.lua   serveur : matchs, maps, tirs, bots, scores, sauvegardes
  StarterPlayerScripts/ArenaJeu.client.lua     client en jeu : caméra FPS, armes, gestes, interface
  StarterPlayerScripts/ArenaMenu.client.lua    client menu : scène 3D, loadout, classements, réglages
  ReplicatedStorage/AnimsSkins.lua             animations et réglages des skins
blender/
  sheriff.py, couteau.py, map_arcade.py        scripts Blender qui modélisent les armes, les bras et la map
  *.fbx                                        modèles exportés, prêts à importer dans Roblox Studio
  gaia/, neo_cyber/                            skins du Sheriff (modèles, textures, animations)
  rendus/                                      rendus de contrôle
sons/                                          scripts de génération des sons
```

Les armes et la map sont modélisées **par script** dans Blender, puis exportées en FBX et importées dans Studio.

## Installer dans Roblox Studio

1. Créer une place vide dans Roblox Studio.
2. Mettre les scripts aux bons endroits :
   - `ArenaServer.server.lua` → un **Script** dans `ServerScriptService`
   - `ArenaJeu.client.lua` et `ArenaMenu.client.lua` → deux **LocalScript** dans `StarterPlayer > StarterPlayerScripts`
   - `AnimsSkins.lua` → un **ModuleScript** dans `ReplicatedStorage`
3. Importer les modèles (Fichier → Importer 3D) et les renommer :
   - `blender/Sheriff.fbx` → `SheriffMesh` dans `ReplicatedStorage`
   - `blender/Knife.fbx` → `KnifeMesh` dans `ReplicatedStorage`
   - `blender/Bras.fbx` → `BrasMesh` dans `ReplicatedStorage`
   - `blender/map_arcade.fbx` → `MapArcade` dans `ServerStorage`
4. Lancer un test. Sans les modèles, le jeu utilise des blocs de remplacement.

En Studio, un **mode admin** est actif (F2 invincible, F3 poser un mannequin, Maj+F3 poser un mannequin invulnérable avec le bouclier, F4 retirer les mannequins, F5 mettre les bots en pause).

## Régénérer un modèle avec Blender

```
blender --background --factory-startup --python blender/sheriff.py -- <dossier_rendus> <fichier.fbx>
```

Utiliser des chemins absolus. Même chose avec `map_arcade.py`. Pour `couteau.py`, le 2e argument est le **dossier** où écrire `Knife.fbx` et `Bras.fbx`.

## Passation

Pour reprendre le projet (autre développeur ou autre IA) : [docs/PASSATION_GEMINI.md](docs/PASSATION_GEMINI.md).

## Note

Le code et les commentaires sont en français, le jeu est en anglais. Les sons et images qui n'appartiennent pas au projet ne sont pas inclus dans le dépôt.
