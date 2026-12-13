# Contrat : agent PODIUM — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/DA.md`, `docs/lobby_v5/INTERFACES.md` (§5),
`docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), le prompt §4 et §5, l'état des lieux §C.3 (le podium v4 :
`blender/lobby/monde_v4/lobby_v4.py` l.~817-868, rendu `details_2.png`). Plan v5 : `docs/lobby_v5/lobby3d/PLAN.md`
(quand il existe) ; d'ici là, le podium garde son pan de mur v4 (cap 130, apothème 48, sud-est ; emprise max ~18 x 11,
hauteur libre jusqu'à 18). Code qui pourrait fournir des joueurs : `src/ServerScriptService/ArenaServer.server.lua`
(fin de match, classement), `src/ServerScriptService/Economie.lua` (classements, attribut `Lobby`),
`src/StarterPlayerScripts/ClientLobby/Monde.lua` (tableaux du top 100 au lobby), `Classements.lua`.

Tes fichiers : `blender/lobby/v5_podium/`, `docs/lobby_v5/podium/`, scène `LV5_Podium` (préfixe `LV5_Podium_`), le
module client NEUF `src/StarterPlayerScripts/ClientLobby/LobbyPodium.lua`, et des patchs (serveur) si besoin.

## Ce que veut le user
> « Pareil pour le podium » (= « vraiment améliorer le design, la beauté, car là c'est vraiment moche »).
Prompt §4 : beau, moderne, dans la nouvelle DA. À toi de voir s'il montre quelque chose (par exemple le top 3) ; s'il
montre des joueurs, ça doit marcher et être joli. Pas de marche qui serve de tremplin pour sortir.

## Ce que tu fais
- Le dessin : un podium moderne et élégant (pierre claire, champagne, verre givré lumineux, filets de lumière), 3
  places nettes (1 au centre, plus haute), un fond / une arche qui le met en scène, une lumière qui fait briller le n°1.
- **Je te conseille de le faire vivre** : les 3 meilleurs **du dernier match joué sur ce serveur** debout sur leurs
  marches (copie de leur avatar en pose de victoire, leur pseudo et leur score au-dessus), avec un repli joli quand
  aucun match n'a encore été joué (par exemple le top 3 des kills du classement, ou des silhouettes / trophées). Les
  bots peuvent y être (ils font partie du classement du match) mais jamais avec un skin interdit. Choisis ce qui est le
  plus beau ET le plus fiable, et explique ton choix. Le serveur a ce qu'il faut (fin de match, classement) : si tu as
  besoin d'une donnée en plus, fais un PATCH court (ArenaServer est à la limite des variables locales : aucun `local`
  au niveau du script, voir COMMUN) et publie-la dans un attribut (ex. `ReplicatedStorage` attribut `PodiumDernierMatch`
  = JSON). Les avatars : construits côté client ou serveur, comme tu juges le plus sûr (Players:CreateHumanoidModelFromUserId
  / HumanoidDescription ; ancrés, sans collision, sans script ; pas de copie d'outils ; pas de pseudo affiché pour un
  bot s'il n'en a pas). ClientTraduction ignore les BillboardGui dans les persos : les textes y restent en anglais
  (pseudos, chiffres : très bien).
- **Collision** : les marches ne servent pas de tremplin (prompt §5) : collisions décrites dans ton JSON, vérifiées.
- Module `LobbyPodium.lua` (INTERFACES §5) : il ne lit que tes pièces et marqueurs (`LV5_Podium_*`, `Anim_Podium_*`,
  `Marqueur_Podium_*`), s'arrête en match, se met à jour au retour au lobby.
- Perfs : <= 15 MeshParts, <= 20 000 triangles (hors avatars), <= 4 lumières.

## Livrables
`blender/lobby/v5_podium/` : `podium.py`, `LV5_Podium.fbx`, `podium_donnees.json`, textures, `LV5_Podium.blend`,
`rendus/` (`face.png`, `trois_quarts.png`, `avec_joueurs.png` avec 3 mannequins posés, `detail.png`) ;
`ClientLobby/LobbyPodium.lua` ; patchs ; `docs/lobby_v5/podium/COMPTE_RENDU.md` (+ liste de contrôle en Play).
Auto-critique (3 tours) : beau ? moderne ? lisible (qui est 1er) ? fiable (que se passe-t-il quand un joueur quitte,
avatar qui ne charge pas, aucun match joué, bots) ?
