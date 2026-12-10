# Ajouter un 6e skin de base (profil « Basique »)

Les skins de base (Service, Frontier, Marshal, Ironclad, Tactical) sont de **vrais modèles 3D différents** qui se
comportent **exactement pareil** en jeu : mêmes gestes, mêmes pièces animées, mêmes sons « revolver classique », même
finisher « Ragdoll », même couteau (celui de base). Tout ça vient du champ `profil = "Basique"` de la fiche du skin,
jamais des noms de pièces. Ajouter un skin de base = **un modèle + une ligne dans `SKINS`**. Rien d'autre à coder.

## 1. Le modèle (Blender)

Suivre `docs/skins_basiques/CONTRAT_MODELE.md` à la lettre, avec l'outil commun
`blender/skins_basiques/commun_basique.py` (repères, vérification, UV, bake, rendus, export) :

- les **repères** (`Marqueur_Prise`, `Haut`, `Bout`, `Centre`, `Visee`, `AxeChien`, `AxeDetente`, `AxeGrue`) aux
  positions du contrat : la prise en main du jeu (`sortieSheriff`) et la visée ADS tombent juste toutes seules ;
- les **pièces** aux noms exacts : `Corps_*` (fixe), `Barillet`, `Barillet_Cartouches`, `Grue`, `Chien`, `Detente`
  (`exporter_fbx` découpe tout seul `Barillet_Cartouches` en 6 cartouches entières `Barillet_Cartouche_1..6`, corps de
  douille compris : c'est ce qui permet de voir les balles partir une par une et tomber à la recharge) ;
- `B["verifier"](objs)` doit afficher **0 erreur** (noms, repères, budget 4 000-8 500 triangles, transformations) ;
- livrer dans `blender/skins_basiques/<Id>/` : `build_<id>.py`, `Sheriff_<Id>.fbx`, les 4 cartes
  `<Id>_Couleur/Metal/Rugosite/Normale.png`, `fiche.json`, `triangles.txt`, les rendus et `COMPTE_RENDU.md`.

Regarder les rendus `vue_jeu.png`, `vue_ads.png` et `vue_jeu_sombre.png` : un métal sombre sort NOIR dans Roblox
(couleur de base ≥ ~85/255) et une rugosité < 0,32 renvoie le ciel en blanc.

## 2. L'import dans Studio

1. Copier le FBX et les 4 PNG dans `C:\Users\User\Documents\RobloxImports\skins_basiques\<Id>\`.
2. Open Cloud (`POST /assets/v1/assets`, compte 1582569757) : le FBX en **Model**, chaque PNG en **Image** (l'ID
   d'une Image se met directement dans une SurfaceAppearance). Attendre chaque opération (`done = true`).
3. `insert_asset` du modèle dans `ReplicatedStorage`, supprimer le `PackageLink`, renommer le modèle
   **`SheriffMesh_<Id>`**, lui mettre l'attribut **`CouleursFixes = true`** (le serveur garde alors ses matières).
4. **En mode Edit** (une SurfaceAppearance ne se règle pas en jeu), sur chaque MeshPart sauf les `Marqueur_*` :

```lua
local m = game.ReplicatedStorage["SheriffMesh_<Id>"]
local cartes = { ColorMap = "rbxassetid://<couleur>", MetalnessMap = "rbxassetid://<metal>",
	RoughnessMap = "rbxassetid://<rugosite>", NormalMap = "rbxassetid://<normale>" }
for _, p in ipairs(m:GetDescendants()) do
	if p:IsA("MeshPart") and not string.find(p.Name, "Marqueur", 1, true) then
		for _, sa in ipairs(p:GetChildren()) do if sa:IsA("SurfaceAppearance") then sa:Destroy() end end
		local sa = Instance.new("SurfaceAppearance")
		for k, v in pairs(cartes) do sa[k] = v end
		sa.Parent = p
	end
end
m:SetAttribute("CouleursFixes", true)
```

## 3. La ligne `SKINS` (ArenaServer, en haut, avec les autres skins de base)

```lua
{ id = "<Id>", nom = "<Nom>", prix = 600, niveau = 4, famille = "<Id>", profil = "Basique", finisher = "Ragdoll",
  modele = "SheriffMesh_<Id>", corps = Color3.fromRGB(...), matCorps = "Metal", crosse = Color3.fromRGB(...),
  matCrosse = "Wood", detail = Color3.fromRGB(...), accent = Color3.fromRGB(...) },
```

- `corps`, `crosse`, `detail`, `accent` = les couleurs principales du modèle (repli si le modèle manque, couleur
  d'accent du finisher) : reprendre celles de `fiche.json`.
- Pas de table `couteau` : le couteau garde l'apparence du couteau de base (`CONFIG.COUTEAU_BASE`) et la carte du
  HUD affiche « KNIFE » seul.
- La rareté vient du prix (`RARETES` dans ArenaMenu). L'ordre de `SKINS` = l'ordre du LOADOUT.
- Le skin de départ reste `CONFIG.SKIN_DEPART` (premier de `SKINS`, prix 0) : ne pas mettre le nouveau avant lui.

C'est tout : la carte du LOADOUT, la carte d'arme du HUD, l'avatar du lobby, la vue FPS, la 3e personne, les
animations du barillet / de la grue / du chien / de la détente, les douilles, les sons et le finisher suivent seuls.

## 4. Vérifier en Play

- vue FPS, ADS (guidon dégagé), tir (le barillet tourne de 60°, le chien s'abat, la détente part, **une balle disparaît
  du barillet à chaque tir**), recharge (la grue bascule à gauche, les 6 balles **entières** tombent, les nouvelles
  rentrent une par une), inspection (T), sortie ; les captures d'écran ratent souvent la chute (0,4 s) : filmer
  (`video_capture`) et regarder les images ;
- 3e personne, avatar du lobby, carte du LOADOUT, carte du HUD ;
- un vrai kill (finisher Ragdoll) ; sons identiques aux autres skins de base ;
- sur GRIDLOCK et sur une map plus sombre ;
- pour essayer un skin sans réapparaître : côté serveur, cloner `ArenaModeles.Sheriff_<Id>` dans le Backpack sous le
  nom `Sheriff`, puis `EquipTool`.

Puis sauver la place (Ctrl+S) et la publier.
