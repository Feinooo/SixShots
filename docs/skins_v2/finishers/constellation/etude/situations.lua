-- toutes les situations demandées, pour les DEUX finishers ; le tueur est au sud (+Z), à 14 studs, il regarde vers -Z
local V = Vector3.new
local function boite(nom, a, b) return { a, b, nom } end
local SOL = boite("sol", V(-60, -4, -60), V(60, 0, 60))
local function mur(nom, x0, z0, x1, z1, h) return boite(nom, V(x0, 0, z0), V(x1, h or 14, z1)) end
local FOND = function(d) return mur("mur du fond", -30, -d - 6, 30, -d) end
local GAUCHE = function(d) return mur("mur de gauche", -d - 6, -30, -d, 30) end
local DROITE = function(d) return mur("mur de droite", d, -30, d + 6, 30) end
local PLAFOND = function(h) return boite("plafond", V(-60, h, -60), V(60, h + 6, 60)) end
local ok, nb = true, 0
local face = { lacet = math.pi }
local RS = game:GetService("ReplicatedStorage")
local function un(o)
	local x, err = pcall(JOUER, o)
	nb = nb + 1
	if not x then print(("%-34s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
local function essai(o) -- joué deux fois : 2 kills, puis 6
	o.victime = o.victime or face
	local base = o.nom
	for _, s in ipairs({ 2, 6 }) do
		if not o.seul or o.seul == s then
			local p = table.clone(o)
			p.serie, p.nom = s, (s == 2 and "1-4 " or "5+  ") .. base
			if o.fichier then
				p.fichier, p.photos = TMP .. "/" .. (s == 2 and "c_" or "p_") .. o.fichier .. ".json", {}
				for i = 0, s == 2 and 54 or 114 do p.photos[i + 1] = i / 30 end
			elseif COURT ~= "" then return end
			un(p)
		end
	end
end
if COURT == "" then -- les chemins de secours : modèle absent, incomplet, panne ; images pas encore en ligne
	local effets = RS:FindFirstChild("SheriffAndromedaEffets")
	local dossier, corps = Instance.new("Folder"), VICTIME(face)
	dossier.Parent = workspace
	BOITES = { SOL }
	workspace.CurrentCamera.CFrame = CFrame.lookAt(V(0, 4.6, 14), V(0, 3, 0))
	effets.Name = "Absent"
	local mod = require(RS.FinisherSheriffAndromeda)
	local function lance(serie) return mod.demarrer(corps, V(0, 3, 0), V(0, 3, 14), serie, dossier, 0) end
	local function dit(quoi, bon) print(quoi .. (bon and " : bon" or " : !!! MAUVAIS")) ok = ok and bon end
	dit("modèle absent, nil sans erreur", lance(1) == nil and lance(5) == nil and mod.eclat(1) == .55 and mod.eclat(5) == .5 and mod.SERIE_SPECIAL == 5)
	effets.Name = "SheriffAndromedaEffets"
	local p = effets:FindFirstChild("Lune")
	p.Name = "PasEncore"
	dit("modèle incomplet, nil sans erreur", lance(1) == nil and lance(5) == nil)
	p.Name = "Lune"
	for _, s in ipairs({ 1, 5 }) do
		PANNE = s == 1 and 5 or 14 -- (la constellation ne lance que 5 rayons au départ)
		local x = pcall(lance, s)
		PANNE = nil
		dit("panne au départ, série " .. s .. " : l'erreur remonte, rien ne reste", not x and #dossier:GetChildren() == 0)
		local g = lance(s) -- (Finishers appelle maj sous pcall : en cas d'erreur, il cache le corps et détruit le dossier)
		PANNE = 2
		x = pcall(function() for i = 0, 12 do g.maj(g, i / 60, 1 / 60) end end)
		PANNE = nil
		g.dossier:Destroy()
		dit("panne pendant le départ étalé, série " .. s .. " : l'erreur remonte par maj", not x and #dossier:GetChildren() == 0)
	end
	local a, b, c = lance(4), lance(5), lance(nil)
	dit("4 kills : la constellation ; 5 : la planète ; série absente : la constellation", not a.C.special and b.C.special and not c.C.special)
	a.dossier:Destroy() b.dossier:Destroy() c.dossier:Destroy()
	corps:Destroy() dossier:Destroy()
	-- tant que les images ne sont pas en ligne (ids à 0) : tout doit aller au bout
	RS:FindFirstChild("FinisherSheriffAndromeda"):Destroy()
	MODULE("FinisherSheriffAndromeda", S_BRUT)
	essai({ nom = "images pas encore en ligne", boites = { SOL } })
	RS:FindFirstChild("FinisherSheriffAndromeda"):Destroy()
	MODULE("FinisherSheriffAndromeda", S_ANDRO)
end
essai({ nom = "plein air, 14 studs", boites = { SOL }, victime = { lacet = math.pi + .35, habits = true }, fichier = "plein_air" })
essai({ nom = "vu à 40 studs", boites = { SOL }, tueur = V(0, 3, 40), fichier = "loin" })
essai({ nom = "vu de côté", boites = { SOL }, camera = V(17, 6, 10), fichier = "cote" })
essai({ nom = "tueur à 2 studs", boites = { SOL }, tueur = V(0, 3, 2.2), fichier = "deux_studs" })
essai({ nom = "tueur à 5,5 studs", boites = { SOL }, tueur = V(0, 3, 5.5), fichier = "pres" })
essai({ nom = "mur à droite à 3", boites = { SOL, DROITE(3) }, fichier = "mur_droite" })
essai({ nom = "mur à gauche à 1,5", boites = { SOL, GAUCHE(1.5) }, fichier = "mur_gauche" })
essai({ nom = "mur du fond à 1,5", boites = { SOL, FOND(1.5) }, fichier = "mur_fond" })
essai({ nom = "couloir large de 6", boites = { SOL, GAUCHE(3), DROITE(3) }, fichier = "couloir" })
essai({ nom = "plafond à 6,5", boites = { SOL, PLAFOND(6.5) }, fichier = "plafond_bas" })
essai({ nom = "plafond à 10", boites = { SOL, PLAFOND(10) }, fichier = "plafond" })
essai({ nom = "en l'air (6 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 6, 0) }, fichier = "en_l_air" })
essai({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi + .7, glisse = true }, impact = V(0, 1.5, 0), fichier = "glissade" })
essai({ nom = "avatar trapu", boites = { SOL }, victime = { lacet = math.pi, gabarit = V(1.25, .72, 1.2) }, fichier = "trapu" })
essai({ nom = "avatar très grand", boites = { SOL }, victime = { lacet = math.pi, gabarit = V(1.15, 1.5, 1.1) }, fichier = "grand" })
essai({ nom = "R6", boites = { SOL }, victime = { lacet = math.pi, r6 = true }, fichier = "r6" })
essai({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 }, fichier = "dos" })
essai({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 }, fichier = "profil" })
essai({ nom = "adversaire derrière", boites = { SOL }, adversaire = function(t) return V(-7 + 5 * t, 3, -16) end, fichier = "adversaire" })
essai({ nom = "adversaire en hauteur, derrière", boites = { SOL, boite("estrade", V(-20, 0, -30), V(20, 7, -14)) }, adversaire = function() return V(1, 10, -20) end, fichier = "adversaire_haut" })
essai({ nom = "tueur juste au-dessus", boites = { SOL }, tueur = V(0, 9, .3) })
essai({ nom = "tueur en bas, victime sur un toit", boites = { SOL, boite("toit", V(-6, 0, -12), V(6, 9, 2)) }, victime = { lacet = math.pi, pos = V(0, 9, 0) }, tueur = V(0, 3, 18) })
for _, d in ipairs({ 7, 3, 1.5 }) do
	essai({ nom = "mur à gauche à " .. d, boites = { SOL, GAUCHE(d) } })
	essai({ nom = "mur à droite à " .. d, boites = { SOL, DROITE(d) } })
	essai({ nom = "mur du fond à " .. d, boites = { SOL, FOND(d) } })
	essai({ nom = "mur devant à " .. d, boites = { SOL, mur("mur de devant", -30, d, 30, d + 6) }, tueur = V(1, 3, math.min(d - .8, 5)) })
end
essai({ nom = "mur du fond à 1", boites = { SOL, FOND(1) } })
for _, d in ipairs({ 10, 8, 5, 4, 3 }) do essai({ nom = "couloir large de " .. d, boites = { SOL, GAUCHE(d / 2), DROITE(d / 2) } }) end
essai({ nom = "coin (fond et droite)", boites = { SOL, FOND(2), DROITE(2) } })
essai({ nom = "placard", boites = { SOL, FOND(1.1), GAUCHE(1.2), DROITE(1.2) } })
for _, h in ipairs({ 5.6, 7.5, 8.5, 12, 16 }) do essai({ nom = "plafond à " .. h, boites = { SOL, PLAFOND(h) } }) end
essai({ nom = "pièce fermée 12 x 12 x 9", boites = { SOL, PLAFOND(9), FOND(6), GAUCHE(6), DROITE(6), mur("mur de devant", -30, 6, 30, 12) }, tueur = V(3, 3, 5) })
essai({ nom = "caisse basse derrière", boites = { SOL, boite("caisse", V(-2, 0, -3.5), V(2, 1.6, -1.4)) } })
essai({ nom = "au-dessus du vide", boites = {} })
essai({ nom = "au milieu d'un saut (2 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 1.6, 0) } })
essai({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) } })
essai({ nom = "glissade sous un plafond", boites = { SOL, PLAFOND(5) }, victime = { lacet = math.pi, glisse = true } })
essai({ nom = "grand chapeau", boites = { SOL, PLAFOND(8) }, victime = { lacet = math.pi, chapeau = true } })
essai({ nom = "ailes", boites = { SOL }, victime = { lacet = math.pi, ailes = true } })
essai({ nom = "chapeau d'avant, blouson en couches", boites = { SOL }, victime = { lacet = math.pi, ancien = true, habits = true } })
essai({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
essai({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
essai({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
essai({ nom = "touché au pied", boites = { SOL }, impact = V(.5, .3, 0) })
for i = 1, 5 do essai({ nom = "charge " .. i, boites = { SOL }, charge = i }) end
essai({ nom = "vu de 200 studs", boites = { SOL }, camera = V(0, 5, 200) })
essai({ nom = "gros ralentissement, 5 images/s", boites = { SOL }, pas = 1 / 5 })
essai({ nom = "téléphone, 12 images/s", boites = { SOL, DROITE(5) }, pas = 1 / 12 })
essai({ nom = "un bot : son corps part à 3 s", boites = { SOL }, reapparait = 3, seul = 6 })
essai({ nom = "son corps part à 1 s", boites = { SOL }, reapparait = 1 })
essai({ nom = "son corps part à 0,2 s", boites = { SOL }, reapparait = .2 })
essai({ nom = "adversaire immobile derrière", boites = { SOL }, adversaire = function() return V(1, 3, -9) end })
essai({ nom = "adversaire tout près, derrière", boites = { SOL }, adversaire = function(t) return V(5 - 5 * t, 3, -3.2) end })
essai({ nom = "adversaire derrière un mur", boites = { SOL, FOND(6) }, adversaire = function() return V(1, 3, -16) end, trahit = true })
essai({ nom = "mort prédite : la victime court", boites = { SOL }, adversaire = function(t) return V(.2, 3, -.4 - 16 * math.min(t, .4)) end, invisible = true })
if COURT == "" then
	for _, s in ipairs({ 1, 5 }) do
		local x, err = pcall(RAFALE, s)
		if not x then ok = false print("RAFALE : " .. tostring(err)) end
	end
	for _, t in ipairs({ .01, .03, .05, .1, .3, .5, .56, .7, 1.2, 1.3, 1.7, 2.1, 2.6, 3.2, 3.7 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, coupe = t, muet = true }) end
	for i = 1, HASARD do -- murs, plafond, caisses, tueur et victime au hasard (toujours la même suite)
		GRAINE(i)
		local a, b = math.random() * 6.28, { SOL }
		if math.random() < .5 then b[#b + 1] = FOND(1.2 + math.random() * 8) end
		if math.random() < .5 then b[#b + 1] = GAUCHE(1.5 + math.random() * 9) end
		if math.random() < .5 then b[#b + 1] = DROITE(1.5 + math.random() * 9) end
		if math.random() < .4 then b[#b + 1] = PLAFOND(5.5 + math.random() * 12) end
		if math.random() < .5 then
			local x, z, l = (math.random() < .5 and -1 or 1) * (2.2 + math.random() * 6), -4 + math.random() * 5, .5 + math.random() * 2
			b[#b + 1] = boite("caisse", V(x - l / 2, 0, z - l / 2), V(x + l / 2, 1 + math.random() * 9, z + l / 2))
		end
		essai({ nom = "hasard " .. i, boites = b, victime = { lacet = a, glisse = math.random() < .15, habits = true, r6 = math.random() < .15 }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 24), pas = 1 / (15 + math.random() * 45),
			charge = math.random() < .3 and 1 or 0, muet = true, adversaire = math.random() < .5 and (function() local x, y, z, v = (math.random() - .5) * 12, 3 + (math.random() < .3 and math.random() * 6 or 0), -5 - math.random() * 24, (math.random() - .5) * 14 return function(t) return V(x + v * t, y, z) end end)() or nil })
	end
	-- les maillages arrivent tournés dans leur propre repère : rien ne doit changer
	RS:FindFirstChild("SheriffAndromedaEffets"):Destroy()
	MODELE(true)
	RS:FindFirstChild("FinisherSheriffAndromeda"):Destroy()
	MODULE("FinisherSheriffAndromeda", S_ANDRO)
	essai({ nom = "maillages tournés", boites = { SOL, DROITE(5) } })
	for _, n in ipairs({ "constel", "planete" }) do
		for i = 0, 3 do
			local c = n .. i
			print(("%s, charge %d%s  pièces %d, triangles %d, particules %d, déplacées par image %d, rayons au départ %d"):format(n, i, i == 3 and "+" or " ", RECORDS["pieces" .. c] or 0, RECORDS["triangles" .. c] or 0, RECORDS["particules" .. c] or 0, RECORDS["bulk" .. c] or 0, RECORDS["rayons" .. c] or 0))
		end
	end
	print(("adversaire caché à plus de la moitié : %.3f s au pire ; pose à %.3f près au pire ; planète refusée %d fois sur %d, la plus petite : %.2f ; sans ciel %d fois ; tailles changées au plus %d"):format(RECORDS.cache, RECORDS.pose, RECORDS.repli or 0, RECORDS.demandes or 0, RECORDS.R or 0, RECORDS.court or 0, RECORDS.tailles))
end
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
