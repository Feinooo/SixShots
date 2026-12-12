# Contrat : le menu des CAISSES et l'OUVERTURE, un cran au-dessus (mission LOBBY v4, 2026-12-12, nuit)

Lis d'abord `docs/lobby_v4/COMMUN.md`, la mission (`SixShots_fichiers_prives/prompt_agent_lobby_v4.md`, §7 et §3),
`docs/lobby_v4/menage/FORMAT_LOTS.md` (OBLIGATOIRE : les caisses contiennent désormais des « lots » = pièces / XP /
une autre caisse, en plus des skins), `docs/lobby_v3/CONTRAT_OUVERTURE_V3.md` + `docs/lobby_v3/ouverture/COMPTE_RENDU.md`
(ce que fait ton code aujourd'hui), `docs/lobby/CONTRAT_UI.md`, `docs/lobby_v3/CONTRAT_CAISSES_V3.md` (conventions des
modèles de caisses : `fiche.json`, `Anim_*`, `Marqueur_Eclat_*`, `Lueur`, `Jaillissement`). Captures :
`SixShots_fichiers_prives/captures_lobby_v3/ouverture_5_caisses_recap.jpg`, `jour10_noel_5_caisses.jpg`.

## Ce que veut le user
> « Les caisses pareil » (= amélioration globale, en te basant sur ce qui existe ; concentre-toi bien). Mission §7 :
> « Le menu des caisses et l'ouverture montent aussi d'un cran (suspense, révélation, couleur de la rareté, sons),
> avec leur nouveau contenu. » La CHRISTMAS CRATE reste la plus précieuse de toutes.

## Tes fichiers (toi seul les écris)
`src/StarterPlayerScripts/ClientLobby/Caisses.lua`, `Ouverture.lua`. Sons NEUFS faits maison : script Python
(numpy, comme `audio/*.py` du dépôt) + WAV dans `audio/lobby_v4/ouverture/` (le pilote les envoie et te donne les
IDs) ; aucun son d'un autre jeu / clip / artiste. Notes : `docs/lobby_v4/ouverture/` (COMPTE_RENDU.md). Patchs
ailleurs (Style, LobbyCommun...) : `docs/lobby_v4/ouverture/patchs/`. Style.lua appartient à l'agent MENUS : ne le
patche que pour un AJOUT indispensable (sinon mets tes outils dans tes fichiers).

## Ce que tu fais
1. **Nouveau contenu** : les listes de contenu et les chances affichées viennent du catalogue (`C.chances`, action
   `Cotes`) : un lot s'affiche avec son nom (`C.nomEntree`), sa rareté, son icône (`FORMAT_LOTS.md` §5). Chances
   affichées JUSTES et lisibles (total 100 %), avant tout achat (règle Roblox des objets aléatoires payants ; le jeu
   vise des enfants : rien de trompeur). Le relevé des traces de skins supprimés dans tes fichiers sera dans
   `docs/lobby_v4/menage/RELEVE.md` (section OUVERTURE) : traite-les.
2. **Menu des caisses** : plus beau, plus clair (la caisse en grand, son contenu, son prix, OPEN / OPEN ALL, X2...).
   Un clic sur un SKIN du contenu ouvre la vitrine façon Valorant :
   `ctx.modules.Vitrine and ctx.modules.Vitrine.ouvrir(id, { arme = "sheriff" | "couteau", retour = "caisses" })`
   (module de l'agent VITRINE ; s'il est absent, rien ne casse ; jamais pour un lot).
3. **Ouverture** : suspense mieux rythmé, révélation plus forte, couleur de la rareté partout (lumière, particules
   2D, texte), sons mieux dosés (montée, déclic, éclat selon la rareté), récapitulatif d'OPEN ALL plus lisible. Un lot
   se révèle avec le même soin (icône au lieu de l'arme 3D, pas de NEW / DUPLICATE, « Added to your crates! » pour une
   caisse gagnée ; si l'XP fait passer un palier, l'annonce du palier vient APRÈS la révélation). Le HOLLYQUILL
   numéroté garde son moment unique (« CHRISTMAS 2026 #37 / 100 »).
4. Les modèles 3D des caisses v4 arrivent (mêmes noms de pièces que les v3) : ton code doit marcher avec les deux.
5. **Fluide** (aucune saccade à l'ouverture : prépare à l'avance), **téléphone** (au doigt, 800 x 400), **perfs**.

## Livraison
`COMPTE_RENDU.md` : avant -> après, sons à envoyer (fichiers + où les brancher), patchs, textes nouveaux, liste de
contrôle pour le pilote (chaque caisse, un lot de chaque sorte, un skin, un doublon, OPEN ALL, Noël X2, HOLLYQUILL
forcé) + extraits Luau (ex. `E.forcer` côté serveur en Studio).
