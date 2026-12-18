# PATCH - décalage au kill (mission FIN DE PARTIE / kills, 2026-12-18)

Pour le pilote (seul à toucher à `src/`, Studio et git). Six morceaux, trois fichiers, aucun nouveau module.
Chaque morceau = un fichier, un TEXTE EXACT À TROUVER (ancre, unique dans la copie de travail actuelle, Requiem non
commité compris) et le TEXTE QUI LE REMPLACE. Aucune ancre ne tombe dans un morceau Requiem non commité.

Vérifié par l'agent (sans rien écrire dans `src/` ni dans Studio) :
- les 6 ancres trouvées UNE seule fois chacune dans la copie de travail (application sur des copies avec perl) ;
- les textes de remplacement compilent (`loadstring` dans Studio en mode Edit, texte vérifié octet par octet = ce fichier) ;
- ClientJeu (J2) testé à blanc dans Studio Edit avec des objets factices (rien de créé dans la place) : kill prédit puis
  confirmé (un seul son de kill), kill prédit non confirmé (série remise 2 -> 1 après 1 s), confirmation tardive (série
  reprise, pas de son rejoué), cible protégée (pas de prédiction, kill joué à la réponse), couteau (1er coup touché,
  2e coup tue : chiffre et son une seule fois, boost seulement à la réponse), vitrine du lobby (inchangée), baril
  (inchangé), dernier instant du chrono, ping + 0,15 s (pas de prédiction) ;
- aucune nouvelle variable locale au niveau 0 des scripts (ClientJeu 255, Script 183, ClientMenu 115 : inchangés).

Ordre : PATCH 1 (serveur) et PATCH 2 (client) ensemble, dans la même publication (le client se sert de la 6e valeur
de RE.Touche et de `Config.degats` ; sans elles il marche quand même : il retombe sur 667/100/100/50 et sur la
recherche du kill en attente, voir `S.confirmerKill`). PATCH 3 est indépendant.

ATTENTION fins de ligne : `ArenaMenu.client.lua` est en CRLF (les deux autres en LF). Garder CRLF dans ce fichier.

Noms dans Studio : ArenaServer = ServerScriptService.« Script » ; ArenaJeu = StarterPlayerScripts.« ClientJeu » ;
ArenaMenu = StarterPlayerScripts.« ClientMenu ».

---

## PATCH 1 - serveur : `src/ServerScriptService/ArenaServer.server.lua` (Studio : ServerScriptService.Script)

### S1 - Config : les dégâts envoyés au client (ligne ~396)
Ancre :
```lua
	dureeMatch = CONFIG.DUREE_MATCH, -- (2026-12-09) jauge du chrono en haut de l'écran
```
Remplacer par :
```lua
	dureeMatch = CONFIG.DUREE_MATCH, -- (2026-12-09) jauge du chrono en haut de l'écran
	-- (2026-12-18, FIN DE PARTIE / kills) dégâts du serveur : l'écran du tireur sait d'avance si son coup tue (le kill
	-- est joué tout de suite chez lui, voir S.killProbable dans ClientJeu)
	degats = { tete = CONFIG.SHERIFF.TETE, corps = CONFIG.SHERIFF.CORPS, membre = CONFIG.SHERIFF.MEMBRE, couteau = CONFIG.COUTEAU.DEGATS },
```

### S2 - infliger : RE.Touche donne aussi le modèle touché (ligne ~3758)
Ancre :
```lua
		R.Touche:FireClient(attaquant.joueur, zone == "tete", tue, degats, point or (tete and tete.Position) or nil, arme)
```
Remplacer par :
```lua
		-- (2026-12-18, FIN DE PARTIE / kills) nouvelle valeur (6e reçue par le client) = le modèle touché : le tireur relie cette réponse au coup (et au
		-- kill) qu'il a déjà joués à son écran au moment du tir, pour ne pas les rejouer
		R.Touche:FireClient(attaquant.joueur, zone == "tete", tue, degats, point or (tete and tete.Position) or nil, arme, cible.modele)
```

### S3 - infliger : la mort traitée dès le coup qui tue (fin de `infliger`, ligne ~3762)
Ancre :
```lua
		R.Degat:FireClient(cible.joueur, r and r.Position or nil, degats)
	end
	return true
end
```
Remplacer par :
```lua
		R.Degat:FireClient(cible.joueur, r and r.Position or nil, degats)
	end
	-- (2026-12-18, FIN DE PARTIE / kills) LA MORT TOUT DE SUITE : surMort (finisher, score, pièces, « Eliminated », fil
	-- des kills) attendait Humanoid.Died. Pour un JOUEUR touché, son Humanoid est piloté par SON client : Died n'arrive
	-- au serveur qu'après que ce client a reçu ses PV à 0 et renvoyé l'état « mort » (son aller-retour réseau en plus,
	-- davantage s'il rame) ; pour un bot, une étape plus tard. Ici, le coup qui tue lance surMort dans la même image que
	-- RE.Touche. Le Died qui suit ne fait plus rien (surMort : « if fiche.mort then return end ») ; la réapparition du
	-- joueur reste branchée sur son Died (inchangée). task.spawn : une erreur dans surMort ne casse pas ce coup.
	if tue then task.spawn(surMort, cible) end
	return true
end
```

---

## PATCH 2 - client : `src/StarterPlayerScripts/ArenaJeu.client.lua` (Studio : StarterPlayerScripts.ClientJeu)

### J1 - coup de couteau qui touche : retour local tout de suite (dans `envoyer`, ligne ~5248)
Ancre :
```lua
				RE.CouteauTouche:FireServer(trouve.partie, trouve.partie.Position, oeil, trouve.dir, workspace:GetServerTimeNow())
```
Remplacer par :
```lua
				RE.CouteauTouche:FireServer(trouve.partie, trouve.partie.Position, oeil, trouve.dir, workspace:GetServerTimeNow())
				-- (2026-12-18, FIN DE PARTIE / kills) le coup touche : retour tout de suite à l'écran (S.toucheCouteauLocale)
				if S.toucheCouteauLocale then S.toucheCouteauLocale(trouve.partie) end
```

### J2 - touché / kill du tireur (bloc entier, lignes ~6508 à ~6554 : de « -- touché décidé par notre écran » jusqu'à la connexion de RE.Touche comprise)
Ancre (47 lignes) :
```lua
-- touché décidé par notre écran (Sheriff) : hitmarker + son + chiffre tout de suite. Le serveur confirme
-- ensuite (RE.Touche) : on n'y rejoue alors que le kill.
afficherToucheLocal = function(touche)
	local tete = touche.zone == "tete"
	hitmarker(tete, false)
	jouerSon(tete and "tete" or "touche")
	nombreDegat(touche.point, tete and HITBOX.DEGATS_TETE or HITBOX.DEGATS_CORPS, tete)
end

-- (LOBBY v4) la réaction à un touché est rangée dans S.reactionTouche (mêmes lignes qu'avant) : la vitrine d'armes du
-- lobby la rejoue pour ses kills de démonstration ; en match, c'est toujours le remote du serveur qui l'appelle
S.reactionTouche = function(tete, tue, degats, point, arme)
	if arme == "Sheriff" then
		-- déjà affiché au moment du tir (afficherToucheLocal)
		if tue then
			hitmarker(tete, true)
			-- le son de kill normal TOUJOURS (c'est lui qu'on reconnaît à l'oreille, selon la série) + la touche du skin par-dessus
			local aceSkin = jouerSonKill(true)
			if not aceSkin and animsSkins and animsSkins.kill then pcall(animsSkins.kill, S.vue, REG.volEffets) end
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
		end
		return
	end
	hitmarker(tete, tue)
	-- coup de couteau qui touche : la lame « mord » (le geste se fige 40 ms) + petit coup de caméra
	if S.outil and S.outil.Name == "Knife" and S.coupDebut and not S.coupGel then
		S.coupGel = { debut = os.clock() }
		S.secousse = math.max(S.secousse, 0.7)
	end
	-- headshot = « ding », sinon « tock » ; si ça tue, le carillon du kill s'ajoute par-dessus
	-- (couteau qui tue : son son de kill SEUL, il a déjà son impact : un seul son par kill)
	if not (tue and arme == "Knife") then jouerSon(tete and "tete" or "touche") end
	if tue then
		jouerSonKill(false, arme == "Knife")
		if arme == "Knife" then S.boostCouteau = os.clock() + BOOST_COUTEAU.DUREE end -- petit boost de vitesse
		-- KILL : coup de recul satisfaisant (caméra qui claque vers le haut, petit zoom, l'arme rue)
		S.killPunch = 1
		S.killCote = (math.random() < 0.5) and -1 or 1
		S.recul = math.max(S.recul, 1.5)
	end
	if point and degats then nombreDegat(point, degats, tete) end
end
RE.Touche.OnClientEvent:Connect(function(tete, tue, degats, point, arme)
	S.reactionTouche(tete, tue, degats, point, arme)
end)
```
Remplacer par :
```lua
-- touché décidé par notre écran (Sheriff) : hitmarker + son + chiffre tout de suite. Le serveur confirme
-- ensuite (RE.Touche).
-- (2026-12-18, FIN DE PARTIE / kills) LE KILL AUSSI, TOUT DE SUITE : en ligne, le son du kill, la croix de kill, le coup
-- d'arme et la touche de kill du skin attendaient la réponse du serveur (RE.Touche = un aller-retour réseau : 150 à
-- 184 ms à l'écran sur le clip du user). Quand notre écran SAIT que le coup tue (S.killProbable : cible vivante, pas
-- protégée, pas invincible, ses PV moins les dégâts de l'arme <= 0 ; un tir de Sheriff tue toujours), tout part au
-- moment du coup. Le serveur reste seul juge du reste (score, pièces, « Eliminated », fil des kills, finisher : ils
-- viennent toujours de lui). S'il ne confirme pas (rare : la cible venait d'être tuée par un autre, tir refusé), rien
-- n'est rejoué et la série de sons de kill revient où elle en était (le kill suivant garde le bon son).
S.killsPredits = setmetatable({}, { __mode = "k" }) -- [modèle de la victime] = { t, perso, arme, expire }
S.touchesCouteau = setmetatable({}, { __mode = "k" }) -- [modèle] = os.clock() du coup de couteau déjà montré
-- dégâts du serveur (Config « degats »), sinon ceux du jeu
S.degatsArme = function(zone, arme)
	local d = type(CFG.degats) == "table" and CFG.degats or {}
	if arme == "Knife" then return tonumber(d.couteau) or 50 end
	if zone == "tete" then return tonumber(d.tete) or HITBOX.DEGATS_TETE end
	if zone == "membre" then return tonumber(d.membre) or HITBOX.DEGATS_CORPS end
	return tonumber(d.corps) or HITBOX.DEGATS_CORPS
end
-- vrai si ce coup tue à coup sûr d'après notre écran (jamais dans la vitrine du lobby ni hors match, ni dans les
-- derniers instants du chrono : le serveur y bloque les dégâts)
S.killProbable = function(modele, degats)
	if S.vitrine or not enMatch() or typeof(modele) ~= "Instance" or not modele.Parent then return false end
	local p = S.killsPredits[modele]
	if p and not p.expire then return false end -- déjà tué par notre coup d'avant (la réponse du serveur est en route)
	local hum = modele:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 or modele:FindFirstChild("ArenaProtection") then return false end
	local pj = Players:GetPlayerFromCharacter(modele)
	if pj and pj:GetAttribute("Invincible") then return false end
	local fin = ReplicatedStorage:GetAttribute("Fin") or 0
	if fin > 0 and workspace:GetServerTimeNow() + joueur:GetNetworkPing() + 0.15 >= fin then return false end
	return hum.Health - (degats or 0) <= 0
end
-- la série de sons de kill revient d'un cran (kill joué d'avance que le serveur n'a pas confirmé)
S.annulerSerie = function(p)
	if p.perso ~= joueur.Character then return end -- mort ou nouveau perso entre-temps : la série est déjà repartie de 0
	S.serieKills = math.max(0, (S.serieKills or 0) - 1)
	S.serieKillsRGX = math.max(0, (S.serieKillsRGX or 0) - 1)
end
-- note un kill joué d'avance ; sans réponse du serveur à temps (3 pings, au moins 1 s), la série revient comme avant
S.noterKillPredit = function(modele, arme)
	local p = { t = os.clock(), perso = joueur.Character, arme = arme }
	S.killsPredits[modele] = p
	task.delay(math.max(1, joueur:GetNetworkPing() * 3 + 0.5), function()
		if S.killsPredits[modele] ~= p or p.expire then return end
		p.expire = true
		S.annulerSerie(p)
	end)
end
-- le serveur annonce un kill : vrai s'il a déjà été joué au moment du coup (alors on ne le rejoue pas)
S.confirmerKill = function(modele, arme)
	local p = modele and S.killsPredits[modele]
	if not p and not modele and not S.vitrine then
		-- (modèle perdu en route, très rare) : le plus ancien kill de cette arme encore en attente
		for m, q in pairs(S.killsPredits) do
			if q.arme == arme and not q.expire and os.clock() - q.t < 3 and (not p or q.t < p.t) then modele, p = m, q end
		end
	end
	if not p then return false end
	S.killsPredits[modele] = nil
	if p.expire and p.perso == joueur.Character then
		-- confirmé après l'attente (gros ralentissement du réseau) : la série reprend ce kill, sans rejouer le son
		S.serieKills = (S.serieKills or 0) + 1
		S.serieKillsRGX = (S.serieKillsRGX or 0) + 1
	end
	return true
end
-- le serveur dit « touché, pas tué » alors que le kill a été joué (très rare) : la série revient comme avant
S.annulerKill = function(modele)
	local p = modele and S.killsPredits[modele]
	if not p then return end
	S.killsPredits[modele] = nil
	if not p.expire then S.annulerSerie(p) end
end

afficherToucheLocal = function(touche)
	local tete = touche.zone == "tete"
	local tue = S.killProbable(touche.modele, S.degatsArme(touche.zone, "Sheriff"))
	hitmarker(tete, tue)
	jouerSon(tete and "tete" or "touche")
	nombreDegat(touche.point, tete and HITBOX.DEGATS_TETE or HITBOX.DEGATS_CORPS, tete)
	if tue then
		S.noterKillPredit(touche.modele, "Sheriff")
		-- dans la MÊME image, juste après la fin de tirer() (qui pose le recul du tir après cet appel)
		task.defer(function()
			-- le son de kill normal TOUJOURS (c'est lui qu'on reconnaît à l'oreille, selon la série) + la touche du skin par-dessus
			local aceSkin = jouerSonKill(true)
			if not aceSkin and animsSkins and animsSkins.kill then pcall(animsSkins.kill, S.vue, REG.volEffets) end
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
		end)
	end
end

-- (2026-12-18) COUP DE COUTEAU QUI TOUCHE (décidé par notre écran et envoyé par RE.CouteauTouche) : croix, « morsure »
-- de la lame, son et chiffre tout de suite, et le kill s'il est sûr. Le petit boost de vitesse du kill au couteau
-- attend toujours le serveur (S.reactionTouche) : rien ne change au jeu.
S.toucheCouteauLocale = function(partie)
	if S.vitrine or typeof(partie) ~= "Instance" then return end
	local modele = partie.Parent
	if not (modele and modele:IsA("Model")) then return end
	local degats = S.degatsArme("corps", "Knife")
	local tue = S.killProbable(modele, degats)
	S.touchesCouteau[modele] = os.clock()
	hitmarker(false, tue)
	-- la lame « mord » (le geste se fige 40 ms) + petit coup de caméra
	if S.outil and S.outil.Name == "Knife" and S.coupDebut and not S.coupGel then
		S.coupGel = { debut = os.clock() }
		S.secousse = math.max(S.secousse, 0.7)
	end
	if tue then
		S.noterKillPredit(modele, "Knife")
		jouerSonKill(false, true) -- couteau qui tue : son son de kill SEUL (un seul son par kill)
		S.killPunch = 1
		S.killCote = (math.random() < 0.5) and -1 or 1
		S.recul = math.max(S.recul, 1.5)
	else
		jouerSon("touche")
	end
	nombreDegat(partie.Position, degats, false)
end

-- (LOBBY v4) la réaction à un touché est rangée dans S.reactionTouche (mêmes lignes qu'avant) : la vitrine d'armes du
-- lobby la rejoue pour ses kills de démonstration ; en match, c'est toujours le remote du serveur qui l'appelle
-- (2026-12-18) 6e valeur = le modèle touché (envoyé par le serveur) : relie la réponse au coup déjà montré à l'écran
S.reactionTouche = function(tete, tue, degats, point, arme, modele)
	if arme == "Sheriff" then
		-- déjà affiché au moment du tir (afficherToucheLocal), le kill aussi s'il était sûr
		if tue then
			if S.confirmerKill(modele, "Sheriff") then return end
			hitmarker(tete, true)
			-- le son de kill normal TOUJOURS (c'est lui qu'on reconnaît à l'oreille, selon la série) + la touche du skin par-dessus
			local aceSkin = jouerSonKill(true)
			if not aceSkin and animsSkins and animsSkins.kill then pcall(animsSkins.kill, S.vue, REG.volEffets) end
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
		elseif modele then
			S.annulerKill(modele)
		end
		return
	end
	-- (2026-12-18) coup de couteau déjà montré au moment du coup (S.toucheCouteauLocale) : pas remontré
	local vu = arme == "Knife" and modele ~= nil and S.touchesCouteau[modele] ~= nil and os.clock() - S.touchesCouteau[modele] < 3
	if vu then S.touchesCouteau[modele] = nil end
	local dejaJoue = tue and S.confirmerKill(modele, arme)
	if not vu then
		hitmarker(tete, tue)
		-- coup de couteau qui touche : la lame « mord » (le geste se fige 40 ms) + petit coup de caméra
		if S.outil and S.outil.Name == "Knife" and S.coupDebut and not S.coupGel then
			S.coupGel = { debut = os.clock() }
			S.secousse = math.max(S.secousse, 0.7)
		end
		-- headshot = « ding », sinon « tock » ; si ça tue, le carillon du kill s'ajoute par-dessus
		-- (couteau qui tue : son son de kill SEUL, il a déjà son impact : un seul son par kill)
		if not (tue and arme == "Knife") then jouerSon(tete and "tete" or "touche") end
	elseif tue and not dejaJoue then
		hitmarker(tete, true) -- montré « touché » au coup, le serveur dit « tué »
	end
	if tue then
		if not dejaJoue then jouerSonKill(false, arme == "Knife") end
		if arme == "Knife" then S.boostCouteau = os.clock() + BOOST_COUTEAU.DUREE end -- petit boost de vitesse
		if not dejaJoue then
			-- KILL : coup de recul satisfaisant (caméra qui claque vers le haut, petit zoom, l'arme rue)
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
		end
	elseif modele then
		S.annulerKill(modele)
	end
	if point and degats and not vu then nombreDegat(point, degats, tete) end
end
RE.Touche.OnClientEvent:Connect(function(tete, tue, degats, point, arme, modele)
	S.reactionTouche(tete, tue, degats, point, arme, typeof(modele) == "Instance" and modele or nil)
end)
```

---

## PATCH 3 - client : `src/StarterPlayerScripts/ArenaMenu.client.lua` (Studio : StarterPlayerScripts.ClientMenu) - fichier en CRLF

### M1 - plus de mise à jour des ~45 cartes du LOADOUT caché à chaque kill (ligne ~2085)
Ancre :
```lua
	joueur:GetAttributeChangedSignal(nom):Connect(function()
		majProfil()
		majSkins()
	end)
```
Remplacer par :
```lua
	joueur:GetAttributeChangedSignal(nom):Connect(function()
		majProfil()
		-- (2026-12-18, FIN DE PARTIE / kills) les ~45 cartes du LOADOUT seulement s'il est ouvert : chaque kill change 3 à 6
		-- de ces attributs (pièces, XP, kills...) et refaisait les cartes cachées (+ leurs textes à traduire) dans l'image
		-- du kill. Le LOADOUT se remet à jour à son ouverture (ouvrirPanneau -> majSkins), rien ne change à l'écran.
		if P.loadout.Visible then majSkins() end
	end)
```

---

## MESURES (temporaires, à retirer ensuite) - pas des patchs du jeu

Deux scripts complets dans ce dossier, à installer tels quels le temps des mesures (détail dans COMPTE_RENDU.md, § 5) :
- `MesureKills.client.lua` -> StarterPlayer.StarterPlayerScripts, **LocalScript** « MesureKills » ;
- `MesureKillsServeur.server.lua` -> ServerScriptService, **Script** « MesureKillsServeur ».
Ils n'agissent sur rien (écoute + `print`). Les supprimer après.

Option (temporaire aussi) pour chiffrer le coût du finisher dans l'image du kill : dans
`src/StarterPlayerScripts/Finishers.client.lua` (hors morceaux Requiem), remplacer la ligne unique
`remote.OnClientEvent:Connect(lancerFinisher)` par :
```lua
remote.OnClientEvent:Connect(function(...) -- MESURE TEMPORAIRE (FIN DE PARTIE / kills) : remettre la ligne d'origine après
	local t0 = os.clock()
	lancerFinisher(...)
	print(string.format("[MesureKills] finisher %s : %.2f ms", tostring((...)), (os.clock() - t0) * 1000))
end)
```
et la remettre comme avant après la mesure.
