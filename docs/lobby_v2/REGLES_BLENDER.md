# Règles communes : travailler dans LE Blender du user (mission LOBBY v2, 2026-12-12)

Il n'y a qu'un Blender ouvert : celui du user. Il aime **voir le travail se monter en direct** dedans. Pendant cette
mission, **6 agents** y travaillent EN MÊME TEMPS (5 caisses + le lobby), chacun dans **sa propre scène**. Les appels
MCP (`execute_blender_code`) passent un par un : un appel long bloque tout le monde. D'où ces règles.

## Ta scène, ton préfixe, rien d'autre
- Tu crées UNE scène à ton nom (ex. `CV2_Starter`, `LV2_Lobby`) avec UNE collection racine du même nom. Tout ce que
  tu crées (objets, maillages, matériaux, images, nœuds, caméras, lampes) porte ton préfixe (`CV2_Starter_...`).
- Désigne TOUJOURS ta scène explicitement : `sc = bpy.data.scenes["CV2_Starter"]`, `sc.collection.objects.link(o)`.
  N'utilise jamais `bpy.context.scene`, `bpy.context.collection`, la sélection ou l'objet actif d'un autre.
- **Ne change JAMAIS la scène affichée** (`bpy.context.window.scene`) : c'est le user qui choisit quelle scène il
  regarde (menu des scènes en haut à droite). Ne touche pas aux fenêtres, aux vues 3D, au mode d'édition.
- Interdits : `read_factory_settings`, `wm.read_homefile`, ouvrir/sauvegarder le .blend du user,
  `bpy.data.orphans_purge` / `outliner.orphans_purge` (ça efface le travail des autres), supprimer ou renommer un
  datablock qui n'a pas TON préfixe, toucher aux scènes et collections des autres (ni les lier dans la tienne).
- Pour repartir de zéro : supprime seulement les objets/datablocks à TON préfixe (en partant de ta collection).

## Le direct pour le user, le lourd en arrière-plan
- **En direct** (son Blender) : la construction (formes, matériaux de prévisualisation), par étapes visibles, avec
  des appels COURTS (< 10 s chacun). C'est pour qu'il voie la caisse / le lobby se monter.
- **En arrière-plan** (headless, autant que tu veux, en parallèle des autres) : textures (numpy), bake, rendus
  Cycles/EEVEE, export FBX, vérifications. Ton script doit donc savoir construire la même chose seul :
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script> -- <args>`
  (chemins ABSOLUS). Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.
- **Un seul script relançable** qui construit la scène (`construire(nom_scene)`) : tu l'exécutes en direct avec
  `exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "direct"})` et en headless (`__main__`).
- N'utilise PAS l'outil `look` du MCP sur ta scène (il regarde la scène affichée, qui peut être celle d'un autre) :
  pour voir ton travail, fais tes rendus en headless et lis les PNG (outil Read).
- Si le MCP Blender ne répond pas / la connexion tombe : continue en headless, réessaie le direct plus tard.

## Rendus
- View transform **Standard** (AgX rend les rouges saumon). Cycles + débruitage, 64-128 échantillons ; la machine a
  une RTX 4060 (OptiX). Lumières de quelques watts à cette échelle (1 unité = 1 stud = ~0,28 m dans le jeu).
- Skill locale `C:\Users\User\.claude\skills\blender-armes` (SKILL.md + `scripts/studio_rendu.py`) : studio de rendu,
  goûts du user. Regarde VRAIMENT tes rendus (Read), au moins 2 tours d'auto-critique, compare à la référence.
