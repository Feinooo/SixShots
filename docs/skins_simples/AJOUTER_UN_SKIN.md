# Ajouter un skin simple au Sheriff (pas à pas)

Un « skin simple » = le revolver RGX (`ReplicatedStorage.SheriffMesh`) avec **sa propre apparence** (textures PBR +
couleurs), les mêmes animations et sons, le **finisher Ragdoll** et un **couteau assorti**. Le détail des zones, des
champs et des pièges de couleurs est dans [CONTRAT.md](CONTRAT.md). Ici : la marche à suivre, de Blender au jeu.

## 1. Fabriquer l'apparence (Blender)

1. Créer `blender/skins_simples/<Id>/skin_<id>.py` en partant d'un skin existant (`Sunset` = le plus simple, palette
   seule ; `Obsidian` = carte émissive + lame ; `Damascus` = lame + néons en métal). Le script utilise
   `blender/skins_simples/commun_skin.py` : `preparer()`, `appliquer_zones()`, `cuire()`, `charger_couteau()`,
   `rendu_vue_jeu()`, `rendu_vitrine()`.
2. Le lancer en headless (Blender 5.3) : il cuit les cartes 1024×1024 de l'arme (`<Id>_Couleur/Metal/Rugosite/Normale`,
   + `<Id>_Emissif` si quelque chose brille), éventuellement celles de la lame 1024×256 (`<Id>_Lame_*`), écrit
   `fiche.json` et les rendus (`rendus/vue_jeu.png` = la vue du joueur en jeu, à regarder en premier).
3. Motifs : en coordonnées **monde** (Geometry > Position) ou dans le repère d'une seule pièce, sinon ils sautent d'une
   pièce du RGX à l'autre.

## 2. Envoyer les textures sur Roblox

1. Copier les PNG dans `C:\Users\User\Documents\RobloxImports\skins_simples\<Id>\` (dossier autorisé pour l'envoi).
2. Les envoyer une par une en **assetType "Image"** (Open Cloud `POST /assets/v1/assets`, puis attendre l'opération) :
   on obtient directement l'ID d'image.

## 3. Installer dans Studio (mode Edit)

1. Ajouter une entrée dans `CARTES` de [`blender/skins_simples/installer_skins_sa.lua`](../../blender/skins_simples/installer_skins_sa.lua)
   (les ID d'images ; `emissif`, `force`, `teinte` si besoin ; `Lame = {...}` si la lame a ses cartes) et le lancer
   dans Studio **en mode Edit** (barre de commande ou `execute_luau`). Il crée `ReplicatedStorage.SkinsSA.<Id>.Arme`
   (et `.Lame`) : des SurfaceAppearance « modèles ». Un script en jeu ne peut pas régler les cartes d'une
   SurfaceAppearance, il ne peut que les cloner : c'est pour ça qu'on les prépare ici.
2. Ajouter la ligne du skin dans la table `SKINS` de `ArenaServer.server.lua` (dans le dépôt ET dans
   `ServerScriptService.Script`), **triée par prix**. Exemple (Sunset) :

```lua
{ id = "Sunset", nom = "Sunset", prix = 1800, niveau = 9, corps = Color3.fromRGB(244, 108, 34), matCorps = "Metal",
  crosse = Color3.fromRGB(60, 62, 72), matCrosse = "Metal", detail = Color3.fromRGB(150, 156, 166),
  accent = Color3.fromRGB(235, 100, 74), finisher = "Ragdoll", textures = "Sunset",
  couteau = { garde = Color3.fromRGB(222, 34, 138), matGarde = "Metal", refletGarde = 0.15,
              manche = Color3.fromRGB(58, 60, 70), matManche = "SmoothPlastic",
              stries = Color3.fromRGB(40, 42, 50), matStries = "DiamondPlate" } },
```

   Champs utiles : `textures` (nom du dossier dans `SkinsSA`), `finisher` (voir plus bas), `accent` (néons, LED,
   compteur RGX, couleur du finisher), `neonMat` (néons dans une autre matière, ex. `"Metal"` : plus de lueur),
   `verre` + `transVerre` (verres teintés), `couteau = {...}` (garde, manche, stries, plaquettes, vis : couleur,
   matière `mat...`, reflet `reflet...`). Les couleurs `corps` / `crosse` / `detail` ne servent que si l'arme n'a pas
   de textures (elles restent le secours).
3. Rien d'autre à toucher : le serveur fabrique `ArenaModeles.Sheriff_<Id>` et `Knife_<Id>` au démarrage, le menu
   (LOADOUT, boutique, raretés selon le prix) et le HUD les clonent avec leurs SurfaceAppearance.

## 4. Le finisher d'un skin

- Champ `finisher` de la ligne SKINS -> attribut « Finisher » de l'outil Sheriff -> lu en premier par
  `lancerFinisher` (serveur). Valeurs : `"Ragdoll"` (skins simples), `"RGX"`, `"Eau"`, `"Gaia"`. Sans le champ,
  l'ancienne détection par les pièces du modèle s'applique (Gaia = ailes, Water Gun = réservoir, sinon RGX).
- Le couteau garde toujours son finisher « Couteau » (le même pour tous les couteaux).
- **Ragdoll** (`ReplicatedStorage.FinisherRagdoll`, appelé par `StarterPlayerScripts/Finishers`) : vrai ragdoll
  physique sur une copie du corps, poussée dans le sens du tir (plus forte en headshot, radiale après un baril), son
  de chute fait maison (`audio/ragdoll_sons.py`, ID 83556972324149), poussière teintée par l'`accent`, fondu à 2,4 s.
  Groupe de collision `ArenaRagdoll` (créé par le serveur) : touche le décor, pas les joueurs ni les tirs.

## 5. Vérifier en jeu (Play)

- Sans acheter : côté serveur, cloner `ArenaModeles.Sheriff_<Id>` / `Knife_<Id>` renommés `Sheriff` / `Knife` dans
  le sac du joueur, puis les équiper (un changement de skin dans le menu ne s'applique qu'à la réapparition).
- Regarder : vue FPS (et l'inspection, touche T), 3e personne, menu LOADOUT, carte d'arme du HUD, couteau, sur
  GRIDLOCK (claire) et une map plus sombre. Défauts typiques : néon qui brûle en blanc, couleurs ternes, motif qui
  saute entre deux pièces, compteur RGX ou LED de la mauvaise couleur.
- Kill réel pour voir le finisher : mode admin (F2), mannequin (F3 ou `AdminTest("mannequin", regard)`), tir
  `RE.Tir:FireServer(origine, dir, partie, zone, GetServerTimeNow(), partie.Position)`. Pour une capture : attribut du
  joueur `TestFinisherFige = <secondes>` (fige l'effet ET la physique du ragdoll), à retirer ensuite.
