# Contrat : GLISSER dans le lobby — 2026-12-12

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby/CONTRAT_UI.md`, `src/StarterPlayerScripts/ClientLobby.client.lua`
(le chargeur, `ctx`), `ClientLobby/Style.lua`, `ClientLobby/Hud.lua`, et dans `src/StarterPlayerScripts/ArenaJeu.client.lua`
la glissade du combat (`appuiGlisser`, `MVT.GLISSE_*`, le bouton tactile `UI.mAccroupi` « SLIDE », la lecture des
réglages `ReglagesActifs` -> `touches.Glisser`, défaut `LeftControl`) et dans `ArenaMenu.client.lua` les réglages
(`DEFAUTS.touches`).

## Ce que veut le user
> « Je veux que dans le lobby on puisse slide comme en game : fais un truc assez simple, un slide drôle au visuel dans
> le lobby. »

## Ton fichier
`src/StarterPlayerScripts/ClientLobby/Glisse.lua` (nouveau module, `M.init(ctx)` ; le pilote l'ajoute à l'ORDRE du
chargeur). Sons neufs si besoin : faits maison (outil `audio/lobby_sons.py`, ne le modifie pas ; ton script
`audio/lobby_v3/glisse_sons.py`, sortie `audio/lobby_v3/glisse/`) ; le pilote les envoie et te donne les IDs.
Notes : `docs/lobby_v3/glisse/COMPTE_RENDU.md`.

## Ce qu'il fait
- Dans le lobby seulement (`ctx.dansLobby()` vrai, joueur PAS en match : `EnArene` faux) : la **même touche** que la
  glissade du combat (lue dans `ReglagesActifs`, mise à jour si le joueur la change ; manette : la même que le combat
  si elle existe) et, au doigt, un **bouton SLIDE** à la même place et du même look que celui du combat (visible
  seulement au lobby et seulement au doigt : `UserInputService.PreferredInput`).
- Mouvement simple : un élan vers l'avant (direction où l'on court ; à l'arrêt, rien ou une petite glissade sur
  place), qui ralentit en ~0,8 s, puis on se relève. Pas de saut-glissade compliqué. On peut reglisser vite.
- **Visuel drôle** (le cœur de la demande) : par exemple le perso part à plat ventre comme un pingouin sur la
  banquise, ou sur les fesses jambes en l'air, petites étoiles / traînée de poussière / lignes de vitesse cartoon,
  un « boing » en se relevant... Original, lisible en vue à la 3e personne, et si possible visible des AUTRES joueurs
  (une animation jouée sur son propre perso par l'Animator se voit des autres ; une animation doit être un asset en
  ligne : si tu en fabriques une, décris précisément au pilote ce qu'il doit envoyer et comment ; sinon une solution
  sans asset qui se voit au moins chez soi). Règles Roblox à jour : ne modifie pas les jointures (Motor6D C0/C1) à la
  main.
- Sûreté : on ne sort JAMAIS du lobby, on ne traverse pas les murs, on ne reste coincé nulle part, rien ne casse
  si le joueur meurt / réapparaît / entre dans un portail / ouvre un menu pendant la glissade (elle s'arrête proprement,
  le perso est remis debout, vitesse et animations normales). Ne touche à rien du combat (le combat garde sa glissade
  à lui) ; dès que le joueur entre en match, ta glissade est coupée et ne peut plus partir.
- Traverser un rond au sol en glissant ouvre son menu (c'est normal).
- Textes : le bouton « SLIDE » (déjà traduit). Aucun emoji.
