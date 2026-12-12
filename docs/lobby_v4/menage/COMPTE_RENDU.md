# COMPTE RENDU — agent MÉNAGE, mission LOBBY v4 (2026-12-12, nuit)

**Fait** : FORMAT_LOTS.md, RELEVE.md (traces par propriétaire, objets de la place, contrôles Luau), 6 patchs vérifiés
(chaque `old_string` présent une fois, aussi après les blocs précédents ; blocs équilibrés ; copies patchées : 14 skins,
16 lots, 6 caisses à 100 %, aucun id inconnu, aucune trace de skin supprimé), docs/lobby/ECONOMIE.md § « LOBBY v4 ».

**Patchs, dans cet ordre** (détail bloc par bloc : RELEVE.md §1) — installer 1 à 4 dans le même pack :
1. `patchs/LobbyCommun.lua.json` : catalogue nettoyé, `C.LOTS`, nouvelles caisses, `C.chances` avec lots, passe, STARTER PACK, `retire`, doublons 2 500 / 5 000, `C.estLot / C.entree / C.nomEntree`.
2. `patchs/ArenaServer.server.lua.json` : Classic = fiche recopiée de Stock dans `CONFIG.COUTEAU_BASE`, SKINS des camos retirées, Gaia / RGX / Water Gun -> Classic (`couteauBase`), `BORDURES` retirée (une locale de moins), migration sans Stock.
3. `patchs/Economie.lua.json` : migration versionSkins 3 (supprimés retirés, équipé -> Service / Classic, exemplaires et kills intacts), ouverture d'un lot, `lot` dans les cotes, profil TestAncien v4, plus de `nil` en pays restreint.
4. `patchs/AdminLobby.lua.json` : noms des lots dans l'historique admin.
5. `patchs/Admin.lua.json` : filtre KNIFE (bundle) et texte des caisses sans prix.
6. `patchs/Etat.lua.json` : `retire` jamais proposé.

**À faire par le pilote** : AVANT d'installer, lancer le contrôle du Classic (RELEVE §9), garder l'empreinte ; après :
`Knife_Service` identique, Gaia / RGX / Water Gun = CLASSIC. Retirer `ReplicatedStorage.SkinsSA` (RELEVE §7, scan
fourni). Descriptions Open Cloud (ECONOMIE § v4.4). Transmettre RELEVE §2-5 à VITRINE, MENUS, OUVERTURE, MONDE
(surtout : message de la STARTER non vendue dans `Caisses.lua`).

**Nouveaux textes** : « Coins, XP and crates », « Chance of GAIA », « Best Mythic odds » ; proposés à OUVERTURE :
« Earn it in the Battle Pass and Daily Rewards! », « Added to your crates! ». Textes devenus inutiles : RELEVE §8.

**Économie (à valider par le user)** : STARTER plus vendue (cadeau, 286 pièces-équivalent) ; OUTLAW / BOUNTY / VAULT
gardent GAIA 1 / 4,5 / 10 %, RGX et Water Gun 0,71 / 2,86 %, rendu 28 à 34 % ; CHRISTMAS : HOLLYQUILL 0,2 % + une vraie
caisse 1 fois sur 4 (X2 : 0,4 % et VAULT x2) ; passe gratuit 14 / 20 / 25 / 35 / 44 = 250 / BOUNTY / 2x STARTER ;
premium +5 400 pièces (12 000 + WYRMFIRE) ; STARTER PACK 2 500 + OUTLAW.

**Checklist en jeu** (Luau : RELEVE §9-10) : Classic avant / après ; catalogue (6 caisses à 100 %, 50 / 50) ; TestAncien
(sans erreur, Service + Classic, HOLLYQUILL #37) ; chaque caisse (lot pièces, XP, caisse, skin, doublon, OPEN ALL, X2) ;
une partie avec le Classic, un RGX de couleur et le Hollyquill ; bots en skins de base.
