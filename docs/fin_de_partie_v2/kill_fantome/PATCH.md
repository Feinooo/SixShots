# PATCH — kill fantôme (2026-12-19)

Fichiers touchés : `src/StarterPlayerScripts/ArenaJeu.client.lua` (Studio : StarterPlayerScripts.**ClientJeu**) et
`src/ServerScriptService/ArenaServer.server.lua` (Studio : ServerScriptService.**Script**).
Aucun des fichiers que le pilote modifie en ce moment (CinematiqueChoregraphie, CinematiqueFinClient, Effets,
ClientLobby/Glisse.lua, PartieAuto.lua) n'est touché. Les deux fichiers ont des changements Requiem non commités :
aucune ancre ne passe par eux.

Règle d'application : chaque **ancre** est à remplacer par le **nouveau texte**. Chaque ancre apparaît UNE seule fois
dans la copie de travail du 2026-12-19 (vérifié par script) ; les ancres ne se chevauchent pas, l'ordre est libre.
Indentation = tabulations (comme les fichiers). Aucun nouveau texte affiché (pas de TEXTES.md). Aucun nouveau `local`
au niveau du fichier (les fonctions ajoutées sont des champs de `S` côté client, et des fonctions locales À L'INTÉRIEUR
des gestionnaires côté serveur) : pas de risque de dépasser la limite des 200 variables locales.

Ce que ça fait (détail dans COMPTE_RENDU.md) :
- **Client** : le kill ne part d'avance (au coup) que si le coup est SÛR d'être accepté par le serveur (`S.coupSur`
  refait sur notre écran les contrôles de `verifierTir`). Sinon : le touché reste instantané (croix, son de touché,
  chiffre) et le kill arrive avec la réponse du serveur (chemin existant de `S.reactionTouche`).
- **Serveur** : tout tir (ou coup de couteau) qui visait quelqu'un et qui est refusé ou ne fait rien est dit tout de
  suite au tireur : `RE.Touche` avec 0 dégât, le modèle visé et l'heure du coup.
- **Client** : sur ce refus, le kill joué d'avance est défait tout de suite : série remise (existant), ligne
  « Eliminated » retirée, queue du son de kill coupée (fondu 0,08 s).

---

## A. `src/StarterPlayerScripts/ArenaJeu.client.lua` (Studio : ClientJeu)

### A1. `testerTir` rend aussi la passe et la ligne de tir

#### Ancre
```lua
			meilleur.point = origine + dir * meilleur.d
			return meilleur
```

#### Nouveau texte
```lua
			meilleur.point = origine + dir * meilleur.d
			-- (2026-12-19, kill fantôme) pour S.coupSur : la passe qui a touché (2 = tolérance de bord) et la ligne de tir
			meilleur.passe, meilleur.origine, meilleur.dir = passe, origine, dir
			return meilleur
```

### A2. `S.coupSur` : le coup est-il sûr d'être accepté par le serveur ?

#### Ancre
```lua
	return hum.Health - (degats or 0) <= 0
end
```

#### Nouveau texte
```lua
	return hum.Health - (degats or 0) <= 0
end
-- (2026-12-19, KILL FANTÔME : clip du user, un kill entendu et affiché, mais la cible ne meurt pas) le serveur
-- (verifierTir) avait refusé un coup que notre écran acceptait au BORD de la silhouette, grâce aux marges du client
-- (passe 2, marges des membres, enveloppes, visibilité « point d'entrée OU centre »). Le kill ne part donc d'avance que
-- si le coup est SÛR : notre écran refait ici les contrôles du serveur. Sinon rien ne change au tir (croix, son de
-- touché, chiffre : tout de suite) et le kill arrive avec la réponse du serveur (RE.Touche), un aller-retour plus tard.
S.coupSur = function(touche)
	local modele, partie, origine, dir = touche.modele, touche.partie, touche.origine, touche.dir
	if touche.passe ~= 1 or typeof(origine) ~= "Vector3" or typeof(dir) ~= "Vector3" then return false end
	if typeof(modele) ~= "Instance" or typeof(partie) ~= "Instance" or not partie:IsA("BasePart") or not partie.Parent then return false end
	-- 1. cible en glissade : notre écran la dessine couchée (PosesPersos), le serveur la voit debout
	if modele:GetAttribute("Glisse") == true then return false end
	-- 2. tireur qui file (saut de baril, double satchel) : le serveur jette sans rien dire un tir parti à plus de
	--    24 studs de SA tête à lui (qui a du retard sur la nôtre)
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	local teteTireur = perso and perso:FindFirstChild("Head")
	if not hrp or not teteTireur then return false end
	if hrp.AssemblyLinearVelocity.Magnitude * (joueur:GetNetworkPing() + 0.1) + (teteTireur.Position - origine).Magnitude > 18 then return false end
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		paramsMurs.FilterDescendantsInstances = { cartes }
		pcall(function() paramsMurs.CollisionGroup = "ArenaRayonTir" end)
	end
	-- point vu depuis l'œil, rien de la carte devant (même seuil que le serveur)
	local function vu(pt)
		if not cartes then return true end
		local v = pt - origine
		if v.Magnitude < 0.05 then return true end
		local r = workspace:Raycast(origine, v, paramsMurs)
		return r == nil or r.Distance >= v.Magnitude - 0.05
	end
	-- 3. la ligne de tir traverse la VRAIE silhouette (pièces sans marge ni enveloppe), sans rien de la carte avant
	local dReel
	local function traverse(p)
		local d = rayonBoite(origine, dir, CFG.portee, p.CFrame, p.Size)
		if d and (not dReel or d < dReel) then dReel = d end
	end
	for _, p in ipairs(modele:GetChildren()) do
		if p:IsA("BasePart") then
			if p.Name ~= "HumanoidRootPart" and p.Transparency < 1 and p.LocalTransparencyModifier < 1 then traverse(p) end
		elseif p:IsA("Accessory") and ACCESSOIRES_TETE[p.AccessoryType] then
			local h = p:FindFirstChild("Handle")
			if h and h:IsA("BasePart") and h.Transparency < 1 and h.LocalTransparencyModifier < 1 then traverse(h) end
		end
	end
	if not dReel or not vu(origine + dir * dReel) then return false end
	-- 4. la pièce que le serveur teste (la tête sur un headshot), à son point le plus proche de la ligne de tir, est
	--    visible (verifierTir : « cible derrière un mur »)
	local test = partie
	if touche.zone == "tete" then test = modele:FindFirstChild("Head") or partie end
	local cf, demi = test.CFrame, test.Size * 0.5
	local o = cf:PointToObjectSpace(origine + dir * math.max(0, (cf.Position - origine):Dot(dir)))
	local q = cf * Vector3.new(math.clamp(o.X, -demi.X, demi.X), math.clamp(o.Y, -demi.Y, demi.Y), math.clamp(o.Z, -demi.Z, demi.Z))
	if not vu(q) then return false end
	-- 5. pièce qui rentre dans la carte alors que le cœur du perso est caché (verifierTir : « pièce enfoncée dans un mur »)
	if cartes then
		local op = OverlapParams.new()
		op.FilterType = Enum.RaycastFilterType.Include
		op.FilterDescendantsInstances = { cartes }
		pcall(function() op.CollisionGroup = "ArenaRayonTir" end)
		if #workspace:GetPartBoundsInBox(cf, test.Size, op) > 0 then
			local coeur = {}
			for _, nom in ipairs({ "HumanoidRootPart", "Head" }) do
				local p = modele:FindFirstChild(nom)
				if p then table.insert(coeur, p.Position) end
			end
			local up = modele:FindFirstChild("UpperTorso")
			if up then
				table.insert(coeur, (up.CFrame * CFrame.new(0.8, 0, 0)).Position)
				table.insert(coeur, (up.CFrame * CFrame.new(-0.8, 0, 0)).Position)
			end
			local unVu = false
			for _, pt in ipairs(coeur) do
				if vu(pt) then
					unVu = true
					break
				end
			end
			if not unVu then return false end
		end
	end
	return true
end
```

### A3. `S.noterKillPredit` garde l'heure du coup et rend la fiche du kill

#### Ancre
```lua
S.noterKillPredit = function(modele, arme)
	local p = { t = os.clock(), perso = joueur.Character, arme = arme }
	S.killsPredits[modele] = p
	task.delay(math.max(1, joueur:GetNetworkPing() * 3 + 0.5), function()
		if S.killsPredits[modele] ~= p or p.expire then return end
		p.expire = true
		S.annulerSerie(p)
	end)
end
```

#### Nouveau texte
```lua
S.noterKillPredit = function(modele, arme)
	-- (2026-12-19) heure = celle du coup (la même que celle envoyée au serveur, à la milliseconde près) : un refus du
	-- serveur retrouve ce coup-là (S.refuserKill) ; p.sons et p.elim sont remplis par l'appelant
	local p = { t = os.clock(), perso = joueur.Character, arme = arme, heure = workspace:GetServerTimeNow() }
	S.killsPredits[modele] = p
	task.delay(math.max(1, joueur:GetNetworkPing() * 3 + 0.5), function()
		if S.killsPredits[modele] ~= p or p.expire then return end
		p.expire = true
		S.annulerSerie(p)
	end)
	return p
end
```

### A4. `S.annulerKill` défait tout (son, ligne) + `S.refuserKill` + `S.sonsLances`

#### Ancre
```lua
S.annulerKill = function(modele)
	local p = modele and S.killsPredits[modele]
	if not p then return end
	S.killsPredits[modele] = nil
	if not p.expire then S.annulerSerie(p) end
end
```

#### Nouveau texte
```lua
S.annulerKill = function(modele)
	local p = modele and S.killsPredits[modele]
	if not p then return end
	S.killsPredits[modele] = nil
	if not p.expire then S.annulerSerie(p) end
	-- (2026-12-19, kill fantôme) ce qui reste du kill joué d'avance s'efface tout de suite : la queue du son de kill est
	-- coupée (fondu de 0,08 s) et la ligne « Eliminated NOM » / « HEADSHOT NOM » s'en va (avant : ~1 s à l'écran)
	for _, son in ipairs(p.sons or {}) do
		if son.Parent then
			TweenService:Create(son, TweenInfo.new(0.08), { Volume = 0 }):Play()
			Debris:AddItem(son, 0.1)
		end
	end
	p.sons = nil
	local e = p.elim
	p.elim = nil
	if e then
		if S.elimsPredites[e.nom] == e then S.elimsPredites[e.nom] = nil end
		if e.ligne and S.retirerElim then S.retirerElim(e.ligne) end
	end
end
-- (2026-12-19, kill fantôme) le serveur a REFUSÉ un coup (RE.Touche avec 0 dégât : tir ou coup de couteau non validé,
-- cible protégée ou déjà morte...) : si CE coup-là avait joué un kill d'avance, il est défait tout de suite.
-- heure = l'heure du coup renvoyée par le serveur : le refus d'un coup plus ancien ne défait pas un kill plus récent.
S.refuserKill = function(modele, arme, heure)
	local p = S.killsPredits[modele]
	if not p or p.arme ~= arme then return end
	if type(heure) == "number" and p.heure and math.abs(p.heure - heure) > 0.15 then return end
	S.annulerKill(modele)
end
-- (2026-12-19) joue fn() et rend la liste des sons qu'elle vient de lancer (tous les sons de kill, de jouerSon comme
-- des modules des skins, sont posés dans SoundService au moment même) : un kill refusé peut ainsi couper sa queue
S.sonsLances = function(fn)
	local avant = {}
	for _, o in ipairs(SoundService:GetChildren()) do avant[o] = true end
	local ok, err = pcall(fn)
	if not ok then warn("[Kill] son :", err) end
	local sons = {}
	for _, o in ipairs(SoundService:GetChildren()) do
		if o:IsA("Sound") and not avant[o] then table.insert(sons, o) end
	end
	return sons
end
```

### A5. `S.predireElimination` rend sa ligne (pour l'effacer sur un refus)

#### Ancre
```lua
	local e = { t = os.clock(), ligne = ligne }
	S.elimsPredites[nom] = e
	task.delay(math.max(1, joueur:GetNetworkPing() * 3 + 0.5), function()
		if S.elimsPredites[nom] ~= e then return end
		S.elimsPredites[nom] = nil
		if ligne and S.retirerElim then S.retirerElim(ligne) end
	end)
end
```

#### Nouveau texte
```lua
	local e = { t = os.clock(), ligne = ligne, nom = nom }
	S.elimsPredites[nom] = e
	task.delay(math.max(1, joueur:GetNetworkPing() * 3 + 0.5), function()
		if S.elimsPredites[nom] ~= e then return end
		S.elimsPredites[nom] = nil
		if ligne and S.retirerElim then S.retirerElim(ligne) end
	end)
	return e -- (2026-12-19) gardée dans la fiche du kill : effacée tout de suite si le serveur refuse le coup
end
```

### A6. `afficherToucheLocal` : kill d'avance seulement si le coup est sûr ; sons et ligne gardés

#### Ancre
```lua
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
			S.predireElimination(touche.modele, tete)
		end)
	end
end
```

#### Nouveau texte
```lua
afficherToucheLocal = function(touche)
	local tete = touche.zone == "tete"
	-- (2026-12-19, kill fantôme) le kill ne part d'avance que si le coup est SÛR d'être accepté (S.coupSur) ; sinon il
	-- arrive avec la réponse du serveur (S.reactionTouche), le touché, lui, reste instantané
	local tue = S.killProbable(touche.modele, S.degatsArme(touche.zone, "Sheriff")) and S.coupSur(touche)
	hitmarker(tete, tue)
	jouerSon(tete and "tete" or "touche")
	nombreDegat(touche.point, tete and HITBOX.DEGATS_TETE or HITBOX.DEGATS_CORPS, tete)
	if tue then
		local p = S.noterKillPredit(touche.modele, "Sheriff")
		-- dans la MÊME image, juste après la fin de tirer() (qui pose le recul du tir après cet appel)
		task.defer(function()
			-- le son de kill normal TOUJOURS (c'est lui qu'on reconnaît à l'oreille, selon la série) + la touche du skin par-dessus
			-- (2026-12-19) les sons lancés sont gardés (p.sons) : coupés si le serveur refuse le coup
			p.sons = S.sonsLances(function()
				local aceSkin = jouerSonKill(true)
				if not aceSkin and animsSkins and animsSkins.kill then pcall(animsSkins.kill, S.vue, REG.volEffets) end
			end)
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
			p.elim = S.predireElimination(touche.modele, tete)
		end)
	end
end
```

### A7. `S.toucheCouteauLocale` : sons et ligne du kill d'avance gardés

#### Ancre
```lua
	if tue then
		S.noterKillPredit(modele, "Knife")
		jouerSonKill(false, true) -- couteau qui tue : son son de kill SEUL (un seul son par kill)
		S.killPunch = 1
		S.killCote = (math.random() < 0.5) and -1 or 1
		S.recul = math.max(S.recul, 1.5)
		S.predireElimination(modele, false)
	else
```

#### Nouveau texte
```lua
	if tue then
		local p = S.noterKillPredit(modele, "Knife")
		-- couteau qui tue : son son de kill SEUL (un seul son par kill) ; (2026-12-19) gardé pour être coupé si le serveur refuse
		p.sons = S.sonsLances(function() jouerSonKill(false, true) end)
		S.killPunch = 1
		S.killCote = (math.random() < 0.5) and -1 or 1
		S.recul = math.max(S.recul, 1.5)
		p.elim = S.predireElimination(modele, false)
	else
```

### A8. `RE.Touche` : la réponse « refusé » (0 dégât) défait le kill d'avance

#### Ancre
```lua
RE.Touche.OnClientEvent:Connect(function(tete, tue, degats, point, arme, modele)
	S.reactionTouche(tete, tue, degats, point, arme, typeof(modele) == "Instance" and modele or nil)
end)
```

#### Nouveau texte
```lua
RE.Touche.OnClientEvent:Connect(function(tete, tue, degats, point, arme, modele, heure)
	modele = typeof(modele) == "Instance" and modele or nil
	-- (2026-12-19, kill fantôme) 0 dégât = le serveur a REFUSÉ ce coup (ou il n'a rien fait) : rien à montrer (le touché
	-- était déjà affiché au coup) ; s'il avait joué un kill d'avance, celui-ci est défait tout de suite
	if not tue and degats == 0 then
		if modele then S.refuserKill(modele, arme, heure) end
		return
	end
	S.reactionTouche(tete, tue, degats, point, arme, modele)
end)
```

---

## B. `src/ServerScriptService/ArenaServer.server.lua` (Studio : Script)

### B1. `R.Tir` : la réponse « refusé »

#### Ancre
```lua
R.Tir.OnServerEvent:Connect(function(joueur, origine, direction, partie, zone, heureTir, posVue)
	if manche.etat ~= "Match" then return end
```

#### Nouveau texte
```lua
R.Tir.OnServerEvent:Connect(function(joueur, origine, direction, partie, zone, heureTir, posVue)
	-- (2026-12-19, KILL FANTÔME) le client joue le kill AU COUP quand il le croit sûr (prédiction, 2026-12-18) : un tir
	-- qui visait quelqu'un mais que le serveur refuse, ou qui ne fait rien, lui est dit TOUT DE SUITE (RE.Touche avec
	-- 0 dégât, le modèle visé et l'heure du tir) pour qu'il défasse ce kill (son, ligne « Eliminated », série) au lieu
	-- d'attendre ~1 s. Rien n'est envoyé pour un tir qui ne visait personne. Ne change rien aux dégâts.
	local function refus()
		if typeof(partie) ~= "Instance" then return end
		local m = partie:FindFirstAncestorOfClass("Model")
		if m and m ~= joueur.Character then
			R.Touche:FireClient(joueur, false, false, 0, nil, "Sheriff", m, (typeof(heureTir) == "number" and heureTir == heureTir) and heureTir or nil)
		end
	end
	if manche.etat ~= "Match" then refus() return end
```

### B2. `R.Tir` : perso / arme

#### Ancre
```lua
	if not fiche or fiche.mort or not perso:FindFirstChild("Sheriff") then return end
```

#### Nouveau texte
```lua
	if not fiche or fiche.mort or not perso:FindFirstChild("Sheriff") then refus() return end
```

### B3. `R.Tir` : départ du tir loin de la tête

#### Ancre
```lua
	if not tete or (tete.Position - origine).Magnitude > 24 then return end
```

#### Nouveau texte
```lua
	if not tete or (tete.Position - origine).Magnitude > 24 then refus() return end
```

### B4. `R.Tir` : plus de balles / recharge en cours

#### Ancre
```lua
	if not e or e.rechargeFin or e.balles <= 0 then return end
```

#### Nouveau texte
```lua
	if not e or e.rechargeFin or e.balles <= 0 then refus() return end
```

### B5. `R.Tir` : cadence

#### Ancre
```lua
	if now < (e.tirAutorise or 0) - cad * 0.6 then return end
```

#### Nouveau texte
```lua
	if now < (e.tirAutorise or 0) - cad * 0.6 then refus() return end
```

### B6. `R.Tir` : dégâts refusés (cible protégée, déjà morte, invincible, chrono fini)

#### Ancre
```lua
			infliger(fiche, cible, degatsZone(z), z, "Sheriff", point)
```

#### Nouveau texte
```lua
			if not infliger(fiche, cible, degatsZone(z), z, "Sheriff", point) then refus() end
```

### B7. `R.Tir` : tir refusé par `verifierTir`

#### Ancre
```lua
			warn("[Tir] refusé pour", joueur.Name, "->", z or "cible invalide", string.format("(ping %d ms)", math.floor(joueur:GetNetworkPing() * 1000)))
```

#### Nouveau texte
```lua
			warn("[Tir] refusé pour", joueur.Name, "->", z or "cible invalide", string.format("(ping %d ms)", math.floor(joueur:GetNetworkPing() * 1000)))
			refus()
```

### B8. Couteau (`R.CouteauTouche`) : le contrôle d'avant, inchangé, est rangé dans une fonction ; refus dit tout de suite

Le corps du gestionnaire ne change pas (ses `return` sans valeur veulent dire « refusé ») : seuls son début et sa fin
changent (B8 et B9). L'indentation du corps reste celle d'avant (Luau s'en moque).

#### Ancre
```lua
R.CouteauTouche.OnServerEvent:Connect(function(joueur, partie, posVue, oeil, look, heureTouche)
	if manche.etat ~= "Match" then return end
```

#### Nouveau texte
```lua
R.CouteauTouche.OnServerEvent:Connect(function(joueur, partie, posVue, oeil, look, heureTouche)
	-- (2026-12-19, KILL FANTÔME) même règle que les tirs (R.Tir) : un coup refusé ou sans effet est dit tout de suite au
	-- client (RE.Touche avec 0 dégât), qui a peut-être déjà joué ce kill à son écran (S.toucheCouteauLocale). Le contrôle
	-- ci-dessous est celui d'avant, rangé dans une fonction : « return » sans valeur = refusé.
	local accepte = (function()
	if manche.etat ~= "Match" then return end
```

### B9. Couteau : fin du gestionnaire

#### Ancre
```lua
	coup.touche = true
	infliger(fiche, cible, C.DEGATS, "corps", "Knife", q)
end)
```

#### Nouveau texte
```lua
	coup.touche = true
	return infliger(fiche, cible, C.DEGATS, "corps", "Knife", q)
	end)()
	if not accepte and typeof(partie) == "Instance" then
		local m = partie:FindFirstAncestorOfClass("Model")
		if m and m ~= joueur.Character then
			R.Touche:FireClient(joueur, false, false, 0, nil, "Knife", m, (typeof(heureTouche) == "number" and heureTouche == heureTouche) and heureTouche or nil)
		end
	end
end)
```

---

## Ce qui n'est PAS dans ce patch (exprès)

- Aucune règle de touché ne change : marges du client, `verifierTir`, dégâts, portée, couteau, finishers, bots : tout
  est identique. Un coup « au bord » touche ou non exactement comme avant ; seul le moment où le KILL est annoncé change.
- Option à décider par le user, PAS faite (ce serait toucher au gameplay) : rendre le serveur aussi large que le
  client sur la visibilité (accepter aussi le point d'entrée de la ligne dans la pièce, comme `visible()` du client).
  Ça ferait passer plus de coups au bord (dont celui du clip, si c'est bien la cause n° 1 du COMPTE_RENDU).
