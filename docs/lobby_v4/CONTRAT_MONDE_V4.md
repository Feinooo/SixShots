# Contrat : le MONDE vivant du lobby v4 (code client) — 2026-12-12, nuit

Lis d'abord `docs/lobby_v4/COMMUN.md`, la mission (`SixShots_fichiers_prives/prompt_agent_lobby_v4.md`, §2 et §5),
puis `docs/lobby_v4/CONTRAT_LOBBY_V4.md` (le monde 3D que fait l'agent LOBBY 3D EN MÊME TEMPS que toi : ses pièces et
marqueurs §2-§3), `docs/lobby_v3/CONTRAT_MONDE_V3.md` et `docs/lobby_v3/monde/COMPTE_RENDU.md` (ce que fait ton code
aujourd'hui), `docs/lobby/CONTRAT_UI.md`. Captures en jeu : `SixShots_fichiers_prives/captures_lobby_v3/` et
`SixShots_fichiers_prives/captures_lobby_v4/` (portail fermé / ouvert de ce soir), puis les rendus
`blender/lobby/monde_v4/rendus/` dès qu'ils existent.

## Tes fichiers (toi seul les écris)
- `src/StarterPlayerScripts/ClientLobby/Monde.lua` (caisses sur socles, présentoirs, Wyrmfire, tableaux, écrans,
  enseignes), `Zones.lua` (ronds au sol, portails, écran d'état), `Lumiere.lua` (lumière du lobby).
- Notes : `docs/lobby_v4/monde/` (COMPTE_RENDU.md). Patchs pour les autres fichiers : `docs/lobby_v4/monde/patchs/`.

## 1. Le PORTAIL JOUER : fermé / ouvert, superbe (la pièce maîtresse)
Le pilote a déjà branché la RÈGLE (commit e1fdc59, à garder telle quelle) : le serveur (`LobbyMonde.lua`) rend
`Portail_Jouer_Barriere` solide tant que `ReplicatedStorage.Etat ~= "Match"` ; dans `Zones.lua`, `majPortails` met le
vortex en palette « ferme » hors match et `entrerPortail` appelle `Hud.portailFerme()` (petit message) au lieu de
rejoindre ; `Hud.entrerPortail()` refait la vérification. Toi, tu fais le SPECTACLE :
- **Fermé** (attente, vote, fin) : les 6 lames du lobby v4 (`Portail_Jouer_Lame_1..6`, pivots `Marqueur_Pivot_Lame_i`
  avec attributs `Lame`, `OuvertureAxe`, `OuvertureAngle`, `OuvertureDeplacement`, `OuvertureDuree`,
  `OuvertureDecalage` posés par l'installeur ; lames posées FERMÉES dans le modèle) bouchent l'ouverture ; voyant
  (`Portail_Jouer_Voyant` s'il existe) rouge / orange ; derrière, le vortex endormi. On doit lire « fermé » de loin.
- **Ouverture** (passage à `Match`) : un moment qui donne envie (lames qui se retirent en cascade, déclic, éclat,
  souffle de particules, vortex qui s'allume en vert 140,230,50, son), puis vortex vivant ; l'écran d'état dit
  « JUMP IN! ». **Fermeture** (fin du match) : l'inverse, plus sobre.
- Un joueur qui arrive au lobby pendant un match voit le portail déjà ouvert (pas d'animation rejouée).
- **Secours** : si le lobby installé n'a pas de lames (lobby v3), garde le comportement actuel (palette fermée).
- Écran d'état (`Portail_Jouer_Ecran`) : textes clairs pour un enfant dans les 4 phases ; hors match, il dit de
  cliquer sur PLAY (le pilote a mis « PRESS PLAY TO START! » / « PRESS PLAY TO JOIN! » : tu peux améliorer).
- Le portail RANKED garde son fonctionnement (grille d'or jusqu'à sa date, palette fermée) ; même famille de style.

## 2. Les vitrines du lobby suivent le ménage des skins
Il ne reste que 14 Sheriff (Service, Frontier, Marshal, Ironclad, Tactical, RGX_Green, RGX_Crimson, RGX_Cobalt,
RGX_Gold, RGX_Violet, Gaia, WaterGun, Wyrmfire, Hollyquill) et 2 couteaux (Classic, Hollyquill). Les présentoirs
(`Presentoir_Arme` = Sheriff équipé, `Presentoir_Couteau` = couteau équipé, `Presentoir_Collection` = carrousel des
skins possédés) et `Socle_Wyrmfire` ne doivent jamais montrer un skin supprimé (un id inconnu du catalogue = ignoré,
jamais d'erreur). Le relevé des traces de skins supprimés dans tes fichiers sera dans
`docs/lobby_v4/menage/RELEVE.md` (section MONDE) quand l'agent MÉNAGE l'aura écrit : traite-les.
Option appréciée : un clic / toucher sur une arme du présentoir ouvre la vitrine façon Valorant :
`ctx.modules.Vitrine and ctx.modules.Vitrine.ouvrir(id, { arme = "sheriff" | "couteau" })` (module de l'agent VITRINE).

## 3. Un lobby encore plus vivant (amélioration globale, « tous les détails »)
- Anime les pièces `Anim_*` du lobby v4 (attributs sur leurs `Marqueur_Pivot_*` : `Piece`, `Axe`, `Angle`,
  `Deplacement`, `Duree`, `VaEtVient`).
- Les 5 caisses v4 arrivent (mêmes conventions que les v3 : `fiche.json`, `Anim_*`, `Marqueur_Eclat_*`, `Lueur`,
  `Jaillissement`) : leur vie sur le socle doit être encore plus belle (éclats, lueur qui respire, rythme). La
  CHRISTMAS CRATE reste la plus précieuse.
- Ronds au sol, enseignes, écrans, lumière (`Lumiere.lua`, `Lumiere_Toit_*`, `Puits_Lumiere`) : polis tout ce qui peut
  l'être ; petits détails qui récompensent celui qui se promène (sans rien de chargé).
- **Perfs PC et téléphone** : aucune chute d'images en se promenant. Pas de boucle par image qui parcourt tout le
  lobby ; regroupe les animations ; particules raisonnables ; rien qui tourne quand le joueur est en match.

## 4. À vérifier (le pilote le fera en Play, écris-lui une liste de contrôle et des extraits Luau)
Les 4 phases sur 2 parties enchaînées, arrivée au lobby pendant un match (portail déjà ouvert), retour au lobby après
un match, mobile, perfs (temps du script par image), aucune erreur dans la Sortie.
