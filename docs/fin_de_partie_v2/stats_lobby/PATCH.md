# PATCH — chantier « stats_lobby » (panneau MATCH RESULTS du lobby)

> **À lire d'abord.** Aucun de ces patchs ne touche les fichiers que le pilote modifie en ce moment
> (CinematiqueChoregraphie, CinematiqueFinClient, Effets, ClientLobby/Glisse.lua, ServerScriptService/PartieAuto.lua).
> Deux fichiers visés portent des modifs NON commitées d'autres sessions (skin Requiem / correctifs du pilote) :
> **ArenaServer.server.lua** (patch S1) et **ArenaJeu.client.lua** (patch J1). Les changements y sont minuscules
> (un champ ajouté sur une ligne ; 6 lignes au début d'un gestionnaire) et les ancres sont des textes uniques vérifiés
> contre la copie de travail du 2026-12-19 (`grep -c` = 1) ; les mêmes textes existent dans Studio
> (ServerScriptService.Script l.3537, StarterPlayerScripts.ClientJeu, ClientLobby l.79).

Ordre conseillé : **C1** (charge le module) → **J1** (l'ancien écran se tait au lobby) → **S1** (meilleure série du match).
Chaque patch est indépendant : sans S1, la colonne STREAK et l'encart BEST STREAK sont simplement cachés ; sans J1,
le joueur du lobby voit l'ancien écran de fin PAR-DESSUS le nouveau panneau pendant 10 s (à éviter).

---

## C1 — `src/StarterPlayerScripts/ClientLobby.client.lua` (Studio : StarterPlayer.StarterPlayerScripts.ClientLobby)

Ajoute le module à la liste ORDRE (en dernier : il se sert de SonsBoutons, déjà chargé).

**Ancre (unique, ligne 79) :**
```lua
	"SonsBoutons", "Admin", "Glisse", "TitreVIP", "CameraLobby", "PartieAuto" } -- (2026-12-13, LOBBY v5) TitreVIP ; (2026-12-16) ChoixDepart (5 Sheriffs basiques) ; (2026-12-18) CameraLobby (la caméra du lobby reste à l'intérieur)
```
**Remplacer par :**
```lua
	"SonsBoutons", "Admin", "Glisse", "TitreVIP", "CameraLobby", "PartieAuto", "ResultatsMatch" } -- (2026-12-13, LOBBY v5) TitreVIP ; (2026-12-16) ChoixDepart (5 Sheriffs basiques) ; (2026-12-18) CameraLobby (la caméra du lobby reste à l'intérieur) ; (2026-12-19) ResultatsMatch (résultats du match au lobby)
```

---

## J1 — `src/StarterPlayerScripts/ArenaJeu.client.lua` (Studio : StarterPlayer.StarterPlayerScripts.ClientJeu)

Dans `RE.Fin.OnClientEvent` : un joueur resté AU LOBBY ne reçoit plus l'ancien écran de fin (540×488 au centre, 10 s,
qui chevauchait le vote) quand le nouveau panneau est installé. Le module pose l'attribut LOCAL `ResultatsLobby = true`
sur le joueur dès qu'il écoute la fin : sans le module (ou s'il plante avant), l'ancien écran revient tout seul.
Les joueurs du match (cinématique ou écran habituel) ne changent pas.

**Ancre (unique, 2 lignes, vers la ligne 7038) :**
```lua
	UI.tableau.Visible = false
	-- (2026-12-18, FIN DE PARTIE) la cinématique des deux premiers (StarterPlayerScripts.CinematiqueFinClient) remplace
```
**Remplacer par :**
```lua
	UI.tableau.Visible = false
	-- (2026-12-19, FIN DE PARTIE v2, stats_lobby) joueur resté AU LOBBY pendant le match : le panneau « MATCH RESULTS »
	-- du lobby (ClientLobby/ResultatsMatch, qui pose l'attribut local « ResultatsLobby ») remplace cet écran
	if joueur:GetAttribute("EnArene") ~= true and joueur:GetAttribute("ResultatsLobby") == true then
		S.finId = {}
		UI.fin.Visible = false
		return
	end
	-- (2026-12-18, FIN DE PARTIE) la cinématique des deux premiers (StarterPlayerScripts.CinematiqueFinClient) remplace
```
(`S.finId = {}` arrête un éventuel compte à rebours d'un écran de fin précédent, comme la branche de la cinématique.)

---

## S1 — `src/ServerScriptService/ArenaServer.server.lua` (Studio : ServerScriptService.Script)

`publierScores` : l'attribut `Scores` emporte aussi la **meilleure série du match** de chacun (`b`), déjà calculée
(`sk.meilleure`, mise à jour juste avant `publierScores()` dans la mort, l.4952 → l.5006). Les autres lecteurs de
`Scores` (ArenaJeu l.4186, ArenaMenu l.1947, BarrePasse, ChatBots) lisent les champs par leur nom : un champ en plus
ne change rien pour eux. Quelques octets de plus par kill.

**Ancre (unique, ligne 3537 ; même texte dans Studio) :**
```lua
		table.insert(liste, { n = s.nom, k = s.kills, m = s.morts, u = s.userId, s = s.serie or 0, t = s.tKill or 0 }) -- s = série de kills en cours (badge sur les portraits)
```
**Remplacer par :**
```lua
		table.insert(liste, { n = s.nom, k = s.kills, m = s.morts, u = s.userId, s = s.serie or 0, t = s.tKill or 0, b = s.meilleure or 0 }) -- s = série de kills en cours (badge sur les portraits) ; b = meilleure série du match (résultats du lobby, 2026-12-19)
```

---

## Nouveau fichier (pas un patch)

`docs/fin_de_partie_v2/stats_lobby/ResultatsMatch.lua` → **`src/StarterPlayerScripts/ClientLobby/ResultatsMatch.lua`**
(Studio : **ModuleScript `ResultatsMatch`, enfant du LocalScript `StarterPlayer.StarterPlayerScripts.ClientLobby`**,
à côté de Style, Hud, PartieAuto...). Il crée lui-même son ScreenGui `ResultatsMatch` (DisplayOrder 8) : rien à poser
dans StarterGui.
