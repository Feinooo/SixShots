-- toutes les situations demandées ; le tueur est au sud (+Z), à 14 studs, il regarde vers -Z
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
local function essai(o)
	o.victime = o.victime or face
	if o.fichier then
		o.fichier, o.photos = TMP .. "/" .. o.fichier .. ".json", {}
		for i = 0, 69 do o.photos[i + 1] = i / 30 end
	elseif COURT ~= "" then return end
	local x, err = pcall(JOUER, o)
	nb = nb + 1
	if not x then print(("%-32s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
if COURT == "" then -- les chemins de secours : modèle absent, incomplet, panne ; et NIGHT EXPRESS : là, absent, sans place, en erreur
	local RS = game:GetService("ReplicatedStorage")
	local effets = RS:FindFirstChild("SheriffLastTrainEffets")
	local dossier, corps = Instance.new("Folder"), VICTIME(face)
	dossier.Parent = workspace
	BOITES = { SOL }
	effets.Name = "Absent"
	local mod = require(RS.FinisherSheriffLastTrain)
	local function lance(serie) return mod.demarrer(corps, V(0, 3, 0), V(0, 3, 14), serie, dossier, 0) end
	local function dit(quoi, bon) print(quoi .. (bon and " : bon" or " : !!! MAUVAIS")) ok = ok and bon end
	dit("modèle absent, nil sans erreur", lance(1) == nil and mod.eclat(1) == .62 and mod.eclat(5) == .62)
	effets.Name = "SheriffLastTrainEffets"
	local p = effets:FindFirstChild("Confetti")
	p.Name = "PasEncore"
	dit("modèle incomplet, nil sans erreur", lance(1) == nil)
	p.Name = "Confetti"
	PANNE = 8
	local x = pcall(lance, 1)
	PANNE = nil
	dit("panne au départ : l'erreur remonte, rien ne reste", not x and #dossier:GetChildren() == 0)
	local g = lance(1) -- (Finishers appelle maj sous pcall : en cas d'erreur, il cache le corps et détruit le dossier)
	PANNE = 8
	x = pcall(function() for i = 0, 5 do g.maj(g, i / 60, 1 / 60) end end)
	PANNE = nil
	g.dossier:Destroy()
	dit("panne pendant le départ étalé : l'erreur remonte par maj", not x and #dossier:GetChildren() == 0)
	local f = lance(7)
	dit("5 kills sans NIGHT EXPRESS : le billet", f and f.place ~= nil)
	f.dossier:Destroy()
	ROUGES = { GoldenSpike = 186, Snowplow = 206, Turquoise = 200, NightOwl = 176 } -- (le « rouge » de chaque billet, composante R)
	local mode = "va"
	local s = MODULE("FinisherSheriffLastTrainNuit", { SERIE_SPECIAL = 5, eclat = function() return 2 end, demarrer = function() if mode == "va" then return { nuit = true } elseif mode == "erreur" then error("panne") end end })
	dit("5 kills avec NIGHT EXPRESS : il passe la main", lance(5).nuit == true and mod.eclat(5) == 2 and mod.eclat(4) == .62)
	-- les quatre couleurs : la copie de ce module passe la main à la copie de NIGHT EXPRESS de la MÊME couleur
	local COUL = require(RS.CouleursSkins)
	local n2 = MODULE("FinisherSheriffLastTrainNuit", "local id = script:GetAttribute('Variante') return { eclat = function() return 2 end, demarrer = function() if REFUS then return nil end return { nuit = true, id = id } end }")
	s:Destroy()
	for _, c in ipairs({ "GoldenSpike", "Snowplow", "Turquoise", "NightOwl" }) do
		local id = "LastTrain_" .. c
		local copie = COUL.choisir(mod, "FinisherSheriffLastTrain", id)
		local function jouer(serie) return copie.demarrer(corps, V(0, 3, 0), V(0, 3, 14), serie, dossier, 0) end
		local f5, f4 = jouer(5), jouer(4)
		REFUS = true
		local f6 = jouer(6)
		REFUS = nil
		local image, rouge = f4.bandes[1].p.TextureID, nil
		for i = 0, 5 do f4.maj(f4, i / 60, 1 / 60) end
		rouge = f4.tampon.p.Color
		dit(id .. " : à 5 kills NIGHT EXPRESS de la même couleur ; à 4, et s'il refuse, le billet " .. image, copie ~= mod and f5.nuit and f5.id == id and copie.eclat(5) == 2 and copie.eclat(4) == .62 and f6.place ~= nil and image == "rbxassetid://ow_" .. c and math.abs(rouge.R * 255 - ROUGES[c]) < .6)
		f4.dossier:Destroy() f6.dossier:Destroy()
	end
	n2:Destroy()
	s = MODULE("FinisherSheriffLastTrainNuit", { eclat = function() return 2 end })
	local g = lance(4)
	dit("4 kills : le billet", g and g.place ~= nil) g.dossier:Destroy()
	for _, m in ipairs({ "pas de place", "erreur" }) do
		mode = m
		local h = lance(6)
		dit("NIGHT EXPRESS, " .. m .. " : le billet", h and h.place ~= nil)
		h.dossier:Destroy()
	end
	s:Destroy()
	corps:Destroy() dossier:Destroy()
	RS:FindFirstChild("FinisherSheriffLastTrain"):Destroy()
	MODULE("FinisherSheriffLastTrain", S_TRAIN)
end
essai({ nom = "plein air, 14 studs", boites = { SOL }, victime = { lacet = math.pi, habits = true }, fichier = "plein_air" })
essai({ nom = "vu à 40 studs", boites = { SOL }, camera = V(9, 6.5, 39), fichier = "vu_de_loin" })
essai({ nom = "vu de côté", boites = { SOL }, camera = V(14, 6, 9), fichier = "vu_de_cote" })
essai({ nom = "tueur à 5,5 studs", boites = { SOL }, tueur = V(0, 3, 5.5), fichier = "pres" })
essai({ nom = "tueur à 2 studs", boites = { SOL }, tueur = V(0, 3, 2), fichier = "deux_studs" })
essai({ nom = "mur à droite à 3", boites = { SOL, DROITE(3) }, fichier = "mur_droite" })
essai({ nom = "couloir large de 6", boites = { SOL, GAUCHE(3), DROITE(3) }, fichier = "couloir" })
essai({ nom = "plafond à 6,5", boites = { SOL, PLAFOND(6.5) }, fichier = "plafond" })
essai({ nom = "mur du fond à 1,5", boites = { SOL, FOND(1.5) }, fichier = "mur_fond" })
essai({ nom = "en l'air (6 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 6, 0) }, fichier = "en_l_air" })
essai({ nom = "adversaire derrière", boites = { SOL }, adversaire = function(t) return V(-7 + 6 * t, 3, -12) end, fichier = "adversaire" })
essai({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 } })
essai({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 } })
essai({ nom = "tueur juste au-dessus", boites = { SOL }, tueur = V(0, 9, 0) })
for _, d in ipairs({ 7, 3, 1.5 }) do
	essai({ nom = "mur à gauche à " .. d, boites = { SOL, GAUCHE(d) } })
	essai({ nom = "mur à droite à " .. d, boites = { SOL, DROITE(d) } })
	essai({ nom = "mur du fond à " .. d, boites = { SOL, FOND(d) } })
	essai({ nom = "mur devant à " .. d, boites = { SOL, mur("mur de devant", -30, d, 30, d + 6) }, tueur = V(1, 3, math.min(d - .8, 5)) })
end
essai({ nom = "mur du fond à 1", boites = { SOL, FOND(1) } })
essai({ nom = "couloir large de 4", boites = { SOL, GAUCHE(2), DROITE(2) } })
essai({ nom = "couloir large de 3", boites = { SOL, GAUCHE(1.5), DROITE(1.5) } })
essai({ nom = "couloir en travers, large de 5", boites = { SOL, FOND(2), mur("mur de devant", -30, 3, 30, 9) }, tueur = V(4, 3, 1) })
essai({ nom = "coin (fond et droite)", boites = { SOL, FOND(2), DROITE(2) } })
essai({ nom = "placard", boites = { SOL, FOND(1.1), GAUCHE(1.2), DROITE(1.2) } })
essai({ nom = "plafond à 5,6", boites = { SOL, PLAFOND(5.6) } })
essai({ nom = "plafond à 10", boites = { SOL, PLAFOND(10) } })
essai({ nom = "caisse basse derrière", boites = { SOL, boite("caisse", V(-2, 0, -3.5), V(2, 1.6, -1.4)) } })
essai({ nom = "au-dessus du vide", boites = {} })
essai({ nom = "au milieu d'un saut (2 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 1.6, 0) } })
essai({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) } })
essai({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi, glisse = true } })
essai({ nom = "avatar trapu", boites = { SOL }, victime = { lacet = math.pi, gabarit = V(1.25, .72, 1.2) } })
essai({ nom = "avatar très grand", boites = { SOL }, victime = { lacet = math.pi, gabarit = V(1.15, 1.5, 1.1) } })
essai({ nom = "grand chapeau", boites = { SOL, PLAFOND(8) }, victime = { lacet = math.pi, chapeau = true } })
essai({ nom = "ailes", boites = { SOL }, victime = { lacet = math.pi, ailes = true } })
essai({ nom = "chapeau d'avant, blouson en couches", boites = { SOL }, victime = { lacet = math.pi, ancien = true, habits = true } })
essai({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
essai({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
essai({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
for i = 1, 5 do essai({ nom = "charge " .. i, boites = { SOL }, charge = i }) end
essai({ nom = "vu de 200 studs", boites = { SOL }, camera = V(0, 5, 200) })
essai({ nom = "gros ralentissement, 5 images/s", boites = { SOL }, pas = 1 / 5 })
essai({ nom = "téléphone, 12 images/s", boites = { SOL, DROITE(5) }, pas = 1 / 12 })
essai({ nom = "adversaire immobile derrière", boites = { SOL }, adversaire = function() return V(1, 3, -9) end })
essai({ nom = "adversaire tout près, derrière", boites = { SOL }, adversaire = function(t) return V(5 - 5 * t, 3, -3.2) end })
essai({ nom = "adversaire derrière un mur", boites = { SOL, FOND(6) }, adversaire = function() return V(1, 3, -16) end, trahit = true })
essai({ nom = "mort prédite : la victime court", boites = { SOL }, adversaire = function(t) return V(.2, 3, -.4 - 16 * math.min(t, .4)) end, invisible = true })
if COURT == "" then
	local x, err = pcall(RAFALE)
	if not x then ok = false print("RAFALE : " .. tostring(err)) end
	for _, t in ipairs({ .01, .03, .05, .1, .3, .5, .6, .7, 1.2, 1.3, 1.7, 2.1 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, coupe = t, muet = true }) end
	for i = 1, HASARD do -- murs, plafond, caisses, tueur et victime au hasard (toujours la même suite)
		GRAINE(i)
		local a, b = math.random() * 6.28, { SOL }
		if math.random() < .5 then b[#b + 1] = FOND(1.2 + math.random() * 8) end
		if math.random() < .5 then b[#b + 1] = GAUCHE(1.5 + math.random() * 9) end
		if math.random() < .5 then b[#b + 1] = DROITE(1.5 + math.random() * 9) end
		if math.random() < .4 then b[#b + 1] = PLAFOND(5.5 + math.random() * 9) end
		if math.random() < .5 then
			local x, z, l = (math.random() < .5 and -1 or 1) * (2.2 + math.random() * 6), -4 + math.random() * 5, .5 + math.random() * 2
			b[#b + 1] = boite("caisse", V(x - l / 2, 0, z - l / 2), V(x + l / 2, 1 + math.random() * 5, z + l / 2))
		end
		essai({ nom = "hasard " .. i, boites = b, victime = { lacet = a, glisse = math.random() < .15, habits = true }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 14), pas = 1 / (15 + math.random() * 45),
			charge = math.random() < .3 and 1 or 0, muet = true, adversaire = math.random() < .5 and (function() local x, z, v = (math.random() - .5) * 12, -5 - math.random() * 14, (math.random() - .5) * 14 return function(t) return V(x + v * t, 3, z) end end)() or nil })
	end
	-- les maillages arrivent tournés dans leur propre repère : rien ne doit changer
	local RS = game:GetService("ReplicatedStorage")
	RS:FindFirstChild("SheriffLastTrainEffets"):Destroy()
	MODELE(true)
	RS:FindFirstChild("FinisherSheriffLastTrain"):Destroy()
	MODULE("FinisherSheriffLastTrain", S_TRAIN)
	essai({ nom = "maillages tournés", boites = { SOL, DROITE(5) } })
	for i = 0, 3 do
		local c = "charge" .. i
		print(("%s%s  pièces %d, triangles %d, bouffées %d, déplacées par image %d, rayons et blocs au départ %d"):format(c, i == 3 and "+" or " ", RECORDS["pieces" .. c] or 0, RECORDS["triangles" .. c] or 0, RECORDS["particules" .. c] or 0, RECORDS["bulk" .. c] or 0, RECORDS["rayons" .. c] or 0))
	end
	print(("adversaire caché à plus de la moitié : %.3f s au pire ; sans billet %d fois, sans pince %d fois ; billet le plus petit x %.2f ; tailles changées au plus %d"):format(RECORDS.cache, RECORDS.bouches or 0, RECORDS.sansPince or 0, RECORDS.kMin or 0, RECORDS.tailles))
end
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
