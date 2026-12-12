# Contrat : la VITRINE D'ARMES « comme sur Valorant » (mission LOBBY v4, 2026-12-12) — LE point le plus important

Lis d'abord `docs/lobby_v4/COMMUN.md`, la mission entière (`SixShots_fichiers_prives/prompt_agent_lobby_v4.md`, §4
surtout), l'état des lieux (`SixShots_fichiers_prives/etat_des_lieux_lobby_v4.md`, §D et §E : TOUTES les animations,
finishers, sons et effets qui existent, et les pièges), `docs/PASSATION_GEMINI.md` (règles et pièges Roblox / Studio),
`docs/lobby/CONTRAT_UI.md` (format de `Et.etat`, actions, événements du lobby).

## Ce que veut le user (mot pour mot)
> « Je veux que lorsque l'on clique sur un gun on puisse voir les animations comme sur Valorant, applique-toi
> là-dessus. »

Dans la collection de Valorant : on choisit un skin, il s'affiche en grand, on le fait tourner, on choisit ses
variantes, et on lance un aperçu de chacune de ses animations et effets, avec le son. Chez nous, pour CHAQUE arme
qui reste (les 10 revolvers, les 4 couleurs RGX, le Classic, le couteau Hollyquill) :
- l'arme en GRAND, belle, qu'on fait tourner (glisser) et qu'on regarde de près (molette / pincer), avec ses VRAIES
  matières (pas la version terne des ViewportFrame : le métal PBR y sort noir) et ses effets (néons, particules) ;
- des boutons pour JOUER, AVEC LES SONS, tout ce qui fait ce skin en match : sortie, inspection, tir, recharge,
  série de kills (1 à 5), finisher (et sa version spéciale 5+ s'il en a une). Couteaux : sortie, inspection, coups,
  finisher. À toi de choisir quels aperçus ont du sens pour chaque arme (ex. les attentes du Hollyquill / Wyrmfire) ;
- pour le RGX : les 5 couleurs (Cyber, Crimson, Cobalt, Gold, Violet) en PASTILLES, comme les variantes de Valorant ;
  on passe de l'une à l'autre dans la vitrine (et on équipe celle qu'on possède) ;
- le nom, la rareté (couleurs / dégradés de `C.RARETES`), comment l'avoir (`source`), le bouton « où l'avoir »
  (GET IT / va au menu qui le donne) et EQUIP si on le possède.

**EXACTEMENT ce qu'on voit en match** : mêmes gestes, mêmes effets, mêmes sons, vus comme en match (vue FPS pour les
gestes ; la victime vue d'en face pour le finisher). **Aucune copie** des gestes, des pistes, des sons ou des
finishers : la vitrine APPELLE le code du match (table `GESTES` et machinerie de la vue FPS d'ArenaJeu, modules
`Anims*`, `Finisher*`, finishers Gaia / RGX de `Finishers.client.lua`, sons des tables `SON`). Si une animation
change un jour en match, la vitrine suit sans travail en plus. Si le code du match ne permet pas l'appel tel quel,
tu l'ouvres PROPREMENT (patch), sans rien changer à son comportement en match.

- On peut tout regarder **même d'une arme qu'on ne possède pas** (ça donne envie d'ouvrir une caisse ou de prendre
  le passe).
- On l'ouvre depuis l'**inventaire** (clic sur une arme) ; idéalement aussi depuis le **contenu des caisses** et le
  **passe** : expose pour cela une API simple que les agents de la 2e vague appelleront :
  `ctx.modules.Vitrine.ouvrir(id, { arme = "sheriff" | "couteau", retour = "<nom du menu à rouvrir en fermant>" })`
  (`id` = id du catalogue `C.OBJET`, ou l'id du Classic tel que le catalogue le désigne aujourd'hui), et
  `ctx.modules.Vitrine.fermer()`. Écris-la en tête de ton module et dans ton compte rendu.
- **Fluide** (aucune saccade : prépare / précharge ce qu'il faut, pas de gros calcul dans une image), **mobile**
  (tout au doigt, glisser = tourner, pincer = zoom, boutons >= 44 px, écran 800 x 400 lisible), et **ne casse jamais
  rien en match** : finisher joué sur un MANNEQUIN (clone R15 posé sur une petite scène), jamais sur le perso du
  joueur (le module le cache !) ; si une partie appelle le joueur (téléportation, `EnArene`), la vitrine se ferme
  proprement (caméra, souris, sons, objets, attributs d'état d'ArenaJeu : tout revient comme avant).
- Hors du lobby (en match), la vitrine ne s'ouvre pas.

## Tes fichiers
- `src/StarterPlayerScripts/ClientLobby/Vitrine.lua` (nouveau ModuleScript, `init(ctx)` comme les autres ; le pilote
  l'ajoute à l'ORDRE de chargement de `ClientLobby.client.lua` juste après « Inventaire »).
- `src/StarterPlayerScripts/ClientLobby/Inventaire.lua` (le menu INVENTORY : clic sur une arme = la vitrine ; profites-en
  pour le rendre plus beau et plus clair, il ne contient plus que 14 Sheriff — dont les 5 RGX à regrouper en une carte
  à pastilles si c'est plus clair — et 2 couteaux).
- Tout NOUVEAU module dont tu as besoin (ex. un module partagé `ReplicatedStorage/...` qui expose la vue FPS ou les
  gestes au lobby) : dis-le dans ton compte rendu (où le créer dans Studio, type).
- Patchs (`docs/lobby_v4/vitrine/patchs/<Fichier>.json`) pour ce qui doit changer ailleurs (ArenaJeu,
  Finishers.client.lua, ClientLobby.client.lua, Style...). ArenaJeu fait ~460 Ko et est à la limite des 200
  registres locaux : chaque `local` ajouté au niveau du script compte ; préfère ranger dans une table existante.
  Le pilote modifie de son côté le bloc admin du haut d'ArenaJeu (l. ~39-112, le texte jaune) : ne le patche pas.
  Les blender `blender/apercu_sheriff.py` et `blender/couteau.py` lisent `GESTES` dans ArenaJeu par expression
  régulière : si tu déplaces `GESTES`, recâble-les (ce sont des fichiers à toi pour l'occasion).
- Notes : `docs/lobby_v4/vitrine/` (COMPTE_RENDU.md + toute note utile).

## Méthode conseillée
1. Lis comment ArenaJeu construit la vue FPS (bras + arme du skin), joue les gestes (sortie, inspection, recharge,
   tir, attentes, série de kills) et leurs sons / effets (AnimsSkins et modules `Anims*`), et comment les finishers
   sont lancés (serveur -> `Finishers.client.lua` / modules). Dresse le tableau arme par arme de ce qui existe
   (l'état des lieux §E t'aide). Note ce qui dépend du serveur (outil `Tool`, attributs, remotes) et ce qui est local.
2. Choisis l'architecture qui réutilise ce code tel quel (ex. ArenaJeu inscrit un petit « service vitrine » que le
   lobby appelle, ou les gestes et la vue FPS passent dans un module partagé ; une petite scène privée, locale au
   client, loin de tout, avec un fond soigné dans la DA, sa lumière, et la caméra du jeu). Écris ce choix et pourquoi.
3. Code. Relis chaque ligne. Vérifie la limite des registres, les nettoyages, les cas limites (ouvrir / fermer vite,
   changer d'arme pendant un aperçu, cliquer deux fois, partie qui démarre, mort, mobile).
4. Écris pour le pilote un **plan de test en Play** précis (arme par arme, aperçu par aperçu, ce qu'on doit voir et
   entendre) et des extraits Luau qu'il peut lancer côté Client pour ouvrir la vitrine sur une arme et déclencher un
   aperçu sans cliquer (pour ses captures).

Le user a dit « applique-toi » : c'est la pièce qu'il attend le plus. Fais une vitrine dont il sera fier.
