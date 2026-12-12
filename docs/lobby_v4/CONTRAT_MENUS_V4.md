# Contrat : les MENUS hors combat, amélioration globale du design (mission LOBBY v4, 2026-12-12, nuit)

Lis d'abord `docs/lobby_v4/COMMUN.md`, la mission (`SixShots_fichiers_prives/prompt_agent_lobby_v4.md`, §6 surtout,
et §3 pour le ménage), `docs/lobby/CONTRAT_UI.md`, `docs/lobby_v2/CONTRAT_UI_V2.md` + `UI_A/B/C.md` (la DA « façon
Arène » posée en v2), `docs/lobby_v3/*` (ce qui a été ajouté en v3), `docs/lobby_v4/menage/FORMAT_LOTS.md` (les
« lots » : pièces / XP / caisse qui sortent désormais des caisses). Captures du lobby en jeu :
`SixShots_fichiers_prives/captures_lobby_v3/` et `captures_lobby_v4/`. Références d'Arène :
`SixShots_fichiers_prives/references_arene/`.

## Ce que veut le user
> « Faire une amélioration globale de tout ça, concentre-toi bien. » (§6 de la mission : repasser sur TOUS les menus
> du lobby : barre du bas, JOUER, inventaire, caisses, passe, boutique, récompenses, classements, classé, paramètres :
> alignements, espacements, hiérarchie, finitions, animations d'ouverture, cohérence. Règle d'Arène : un « juste
> milieu », pas trop de choses partout sur l'écran. Le HUD du match n'est pas touché.)

## Tes fichiers (toi seul les écris)
`src/StarterPlayerScripts/ClientLobby/Style.lua`, `Panneaux.lua`, `Hud.lua`, `Passe.lua`, `Boutique.lua`,
`Connexion.lua`, `Classements.lua`, `Classe.lua` (le menu RANKED côté client), `SonsBoutons.lua`.
Notes : `docs/lobby_v4/menus/` (COMPTE_RENDU.md, avant/après). Patchs ailleurs : `docs/lobby_v4/menus/patchs/`
(ex. le panneau des réglages « PARAMÈTRES » vit dans `ArenaMenu.client.lua` : propose son embellissement en patch).
- **Style.lua est utilisé par TOUS les menus** (Inventaire + Vitrine : agent VITRINE ; Caisses + Ouverture : agent
  OUVERTURE ; Monde / Zones : agent MONDE ; Admin, Glisse, BarrePasse...) : tu peux changer l'APPARENCE et AJOUTER des
  fonctions, mais **ne supprime, ne renomme et ne change la signature d'AUCUNE fonction existante** ni d'aucune clé
  de `S.THEME` / `S.IMAGES` / `S.SONS`. Écris dans ton compte rendu ce que tu as ajouté pour que les autres agents
  s'en servent.
- **Hud.lua** : le pilote y a mis la règle du portail (`M.portailFerme`, `M.entrerPortail`, commit e1fdc59) : garde-la
  telle quelle. Le bouton JOUER garde ses rôles (PLAY, JOIN MATCH, CANCEL, RANKED DUEL).

## Ce que tu fais
1. **Regarde d'abord** les menus tels qu'ils sont (lis le code, les captures) et fais la liste de ce qui fait « pas
   fini » : alignements, marges incohérentes, titres qui changent de taille d'un menu à l'autre, boutons de styles
   différents, textes trop petits sur téléphone, trop de choses à l'écran, animations d'ouverture absentes ou sèches.
2. **Une grammaire commune** pour tous les menus (cadre du panneau, en-tête, onglets, cartes d'objets, boutons
   principaux / secondaires, pilules, fermer), une animation d'ouverture / fermeture douce et vive (pas lente), un
   rythme d'espacements unique. Applique-la à tes menus, et expose-la dans Style pour que Inventaire / Caisses /
   Ouverture (autres agents) s'alignent.
3. **Ménage des skins dans tes menus** : plus aucune trace des skins supprimés (Skin Shop, offre STARTER PACK qui
   donnait K_Rookie, passe gratuit / premium, cartes). Le relevé précis sera dans `docs/lobby_v4/menage/RELEVE.md`
   (sections de tes fichiers) dès que l'agent MÉNAGE l'aura écrit ; le nouveau contenu du passe et des offres arrive
   par `LobbyCommun` (patch du ménage appliqué par le pilote) : ton code doit lire le catalogue, sans liste en dur.
   Les cartes doivent savoir afficher un **lot** (`FORMAT_LOTS.md` §5 : `S.carteObjet` / `decrireCarte`).
4. **Vitrine façon Valorant** (agent VITRINE) : dans le PASSE (et la boutique si un skin y est montré), un clic sur un
   skin ouvre `ctx.modules.Vitrine and ctx.modules.Vitrine.ouvrir(id, { arme = "sheriff" | "couteau", retour = "passe" })`
   (module chargé après Inventaire ; s'il est absent, rien ne casse).
5. **Téléphone** : tout au doigt (>= 44 px), lisible à 800 x 400, rien ne déborde ; `S.tactile()` /
   `UserInputService.PreferredInput`.
6. Tout nouveau texte affiché : liste-le (le pilote l'ajoute aux 15 langues ; le user voit le jeu en français : garde
   des textes courts, le français est ~30 % plus long).

## Livraison
`COMPTE_RENDU.md` : liste « avant -> après » par menu, ce que tu as ajouté à Style, tes patchs, textes nouveaux, et
une liste de contrôle pour le pilote (quel menu ouvrir, quoi regarder, à quelle taille d'écran) + extraits Luau.
