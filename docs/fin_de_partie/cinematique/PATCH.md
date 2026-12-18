# PATCH — cinématique de fin (chantier « cinematique »)

Un seul changement dans un script existant : l'écran de fin d'ArenaJeu s'efface devant la cinématique.
Rien à changer dans ArenaServer : c'est `ServerScriptService.PartieAuto` (chantier « partie_auto ») qui appelle
`CinematiqueFinServeur.jouer(infos)` puis `attendreFin(duree)` entre `finirMatch()` et `retourMenu()`, et ses patchs
empêchent déjà le renvoi au lobby pendant l'état "Fin" (voir `docs/fin_de_partie/partie_auto/INTERFACE_FIN.md`).

Vérifié contre la copie de travail du 2026-12-18 ~20:30 (fichier modifié non commité par la session « Requiem » : l'ancre
est hors de ses morceaux ; elle est unique dans le fichier, fins de ligne LF, indentation = tabulations).

---

## 1. `src/StarterPlayerScripts/ArenaJeu.client.lua` (Studio : StarterPlayerScripts.« ClientJeu »)

Dans `RE.Fin.OnClientEvent:Connect(function(data)` (vers la ligne 7031 aujourd'hui).

Pourquoi : `finirMatch` envoie `R.Fin` (l'ancien écran de fin) juste AVANT que PartieAuto lance la cinématique. Si la
cinématique est installée (`ReplicatedStorage.CinematiqueFinActive`), on attend que le serveur dise si CE joueur la
regarde (attribut joueur `CinematiqueFin` : "prep" pendant qu'il la prépare, "oui" = elle se joue, rien = pas de
cinématique). Si elle se joue, pas d'ancien écran (ni ses sons) : les gains (pièces, XP, place, série, LEVEL UP) sont
montrés DANS la cinématique avec les mêmes textes. Sinon (pas installée, joueur resté au lobby, pas de lieu libre),
l'écran habituel s'affiche comme avant (1,5 s plus tard au pire). Les séries de sons de kill sont remises à 0 avant,
comme avant.

### Ancre EXACTE (texte unique à remplacer)
```lua
	UI.mort.Visible = false
	UI.tableau.Visible = false
	for _, c in ipairs(UI.finListe:GetChildren()) do
```

### Nouveau texte
```lua
	UI.mort.Visible = false
	UI.tableau.Visible = false
	-- (2026-12-18, FIN DE PARTIE) la cinématique des deux premiers (StarterPlayerScripts.CinematiqueFinClient) remplace
	-- cet écran : si elle est installée, on attend que le serveur dise si ce joueur la regarde (attribut joueur
	-- « CinematiqueFin » : "prep" = il la prépare, "oui" = elle se joue) ; sinon, l'écran de fin habituel.
	if ReplicatedStorage:GetAttribute("CinematiqueFinActive") then
		local debutAttente = os.clock()
		while joueur:GetAttribute("CinematiqueFin") == nil and os.clock() - debutAttente < 1.5 do task.wait() end
		while joueur:GetAttribute("CinematiqueFin") == "prep" and os.clock() - debutAttente < 6 do task.wait() end
		if joueur:GetAttribute("CinematiqueFin") == "oui" then
			S.finId = {}
			UI.fin.Visible = false
			return
		end
	end
	for _, c in ipairs(UI.finListe:GetChildren()) do
```

Notes :
- `ReplicatedStorage`, `joueur`, `S`, `UI` sont des locaux déjà définis en haut d'ArenaJeu (l. 14 et 26) : aucun nouveau
  local au niveau du fichier (limite des 200 locaux respectée).
- `S.finId = {}` coupe un éventuel compte à rebours « NEXT VOTE IN » d'un écran précédent.

---

## Rien d'autre
- `ArenaMenu` (texte « Match ending... ») : son ScreenGui est éteint pendant la scène puis rallumé (par le client de la
  cinématique) ; pas de patch.
- HUD (ArenaHUD), barre du passe, joystick, menus du lobby : éteints pendant la scène et rallumés à la fin par
  `CinematiqueFinClient` (il retient l'état voulu, même si un script les rallume entre-temps).
- `RE.Niveau` (LEVEL UP d'ArenaJeu) : sa fête se joue dans le HUD éteint ; la cinématique affiche « LEVEL UP » + le
  niveau dans sa bande du bas. Pas de patch.
