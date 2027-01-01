-- les situations demandées par le contrat (et d'autres) ; le tueur est au sud (+Z), il regarde vers -Z ; la voie part à sa gauche (-X)
local V = Vector3.new
local function boite(nom, a, b, invisible) return { a, b, nom, invisible } end
local SOL = boite("sol", V(-80, -4, -80), V(80, 0, 80))
local function mur(nom, x0, z0, x1, z1, h) return boite(nom, V(x0, 0, z0), V(x1, h or 24, z1)) end
local function FOND(d, h) return mur("mur du fond", -40, -d - 6, 40, -d, h) end
local function GAUCHE(d, h) return mur("mur de gauche", -d - 6, -40, -d, 40, h) end
local function DROITE(d, h) return mur("mur de droite", d, -40, d + 6, 40, h) end
local function PLAFOND(h) return boite("plafond", V(-80, h, -80), V(80, h + 6, 80)) end
local ok, nb = true, 0
local function essai(o)
	if SEUL ~= "" and not o.nom:find(SEUL, 1, true) then return end
	if o.fichier then local n = o.finesse or 30 o.photos = {} for i = 0, 3.9 * n do o.photos[i + 1] = i / n end end
	local x, err = pcall(JOUER, o)
	nb = nb + 1
	if not x then
		print(("%-32s ERREUR : %s"):format(o.nom, tostring(err)))
		for _, d in ipairs(workspace:GetChildren()) do if d.Name == "ArenaFinishers" or d.Name == "Cible" then d:Destroy() end end
	end
	ok = ok and x and err
end
-- modèle absent ou incomplet (nil, sans erreur, corps intact), puis une panne en pleine préparation
if SEUL == "" then
	local RS = game:GetService("ReplicatedStorage")
	RS:FindFirstChild("LastTrainEffets").Name = "Absent" -- (avant le tout premier chargement du module)
	local mod = require(RS.FinisherSheriffLastTrainNuit)
	RS:FindFirstChild("Absent").Name = "LastTrainEffets"
	local dossier, corps = Instance.new("Folder"), VICTIME({ lacet = math.pi })
	dossier.Parent = workspace
	BOITES = { SOL }
	for _, nom in ipairs({ "LastTrainEffets", "SheriffLastTrainNuitEffets" }) do
		local e = RS:FindFirstChild(nom)
		e.Name = "Absent"
		local r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 14), 5, dossier, 0)
		print(nom .. " absent : " .. (r == nil and "nil, sans erreur" or "!!!"))
		e.Name = nom
		ok = ok and r == nil
	end
	local h = RS.SheriffLastTrainNuitEffets:FindFirstChild("Helice_G")
	h.Name = "PasEncore"
	local r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 14), 5, dossier, 0)
	print("modèle incomplet : " .. (r == nil and "nil, sans erreur" or "!!!") .. " ; éclat à " .. mod.eclat(5) .. " s")
	h.Name = "Helice_G"
	ok = ok and r == nil
	PANNE = 30 -- (le 30e rayon échoue)
	local x = pcall(mod.demarrer, corps, V(0, 3, 0), V(0, 3, 14), 5, dossier, 0)
	PANNE = nil
	print("panne en préparation : erreur " .. (x and "!!! avalée" or "remontée") .. ", dossiers restants : " .. #dossier:GetChildren())
	ok = ok and not x and #dossier:GetChildren() == 0
	corps:Destroy() dossier:Destroy()
end
local face = { lacet = math.pi }
essai({ nom = "plein air, 14 studs", boites = { SOL }, victime = face, fichier = "plein_air" })
essai({ nom = "couverture, 14 studs", boites = { SOL }, victime = face, finesse = 60, fichier = "couverture14" })
essai({ nom = "couverture, 9 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 9), finesse = 60, fichier = "couverture9" })
essai({ nom = "plein air, vu de côté", boites = { SOL }, victime = face, camera = V(24, 7, 14), fichier = "vu_de_cote" })
essai({ nom = "plein air, vu à 40 studs", boites = { SOL }, victime = face, camera = V(10, 6.5, 39), fichier = "vu_de_loin" })
essai({ nom = "tueur à 40 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 40), fichier = "tueur_40" })
essai({ nom = "tueur à 24 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 24) })
essai({ nom = "tueur à 9 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 9), fichier = "neuf_studs" })
essai({ nom = "tueur à 5,5 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 5.5) })
essai({ nom = "tueur à 2 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 2), fichier = "deux_studs" })
essai({ nom = "tueur juste au-dessus", boites = { SOL }, victime = face, tueur = V(0, 12, 0) })
essai({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 }, fichier = "de_dos" })
essai({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 } })
for _, d in ipairs({ 7, 3, 2.4, 1.5 }) do
	local nul = d < 2.7 or nil
	essai({ nom = "mur à gauche à " .. d, boites = { SOL, GAUCHE(d) }, victime = face, nul = nul, fichier = d == 3 and "mur_gauche" or nil })
	essai({ nom = "mur à droite à " .. d, boites = { SOL, DROITE(d) }, victime = face, nul = nul })
	essai({ nom = "mur du fond à " .. d, boites = { SOL, FOND(d) }, victime = face, nul = nul })
	essai({ nom = "couloir, murs à " .. d, boites = { SOL, GAUCHE(d), DROITE(d) }, victime = face, nul = d < 4 or nil, fichier = d == 7 and "couloir" or nil })
end
essai({ nom = "ruelle basse, murs à 7", boites = { SOL, GAUCHE(7, 9), DROITE(7, 9), FOND(8, 9) }, victime = face, fichier = "ruelle" })
essai({ nom = "coin (fond et droite à 4)", boites = { SOL, FOND(4), DROITE(4) }, victime = face })
essai({ nom = "placard", boites = { SOL, FOND(1.6), GAUCHE(1.6), DROITE(1.6) }, victime = face, nul = true })
for _, h in ipairs({ 20, 14, 12, 10, 9, 8, 7 }) do essai({ nom = "plafond à " .. h, boites = { SOL, PLAFOND(h) }, victime = face, fichier = (h == 14 or h == 9 or h == 7) and "plafond" .. h or nil }) end
essai({ nom = "plafond à 6,2", boites = { SOL, PLAFOND(6.2) }, victime = face, nul = true })
essai({ nom = "plafond à 5,4", boites = { SOL, PLAFOND(5.4) }, victime = face, nul = true })
essai({ nom = "couloir couvert, 6 et 10", boites = { SOL, GAUCHE(6), DROITE(6), PLAFOND(10) }, victime = face })
essai({ nom = "toit invisible à 15", boites = { SOL, boite("invisible", V(-80, 15, -80), V(80, 16, 80), true) }, victime = face })
essai({ nom = "linteau à droite", boites = { SOL, boite("linteau", V(5, 4.2, -8), V(6, 9, 8)) }, victime = face })
essai({ nom = "caisse basse à gauche", boites = { SOL, boite("caisse", V(-6, 0, -4), V(-4.5, 1.4, 1)) }, victime = face })
essai({ nom = "poteau fin à droite", boites = { SOL, boite("poteau", V(5, 0, -1.9), V(5.4, 12, -1.5)) }, victime = face })
essai({ nom = "en l'air (8 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 8, 0) }, fichier = "en_l_air" })
essai({ nom = "au-dessus du vide", boites = {}, victime = face })
essai({ nom = "au bord d'un toit", boites = { boite("toit", V(-3, -12, -40), V(40, 0, 40)), boite("sol du bas", V(-80, -20, -80), V(80, -12, 80)) }, victime = face })
essai({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi, glisse = true }, fichier = "glissade" })
essai({ nom = "grand chapeau", boites = { SOL }, victime = { lacet = math.pi, chapeau = true } })
essai({ nom = "avatar trapu", boites = { SOL }, victime = { lacet = math.pi, echelle = .75, large = 1.25 } })
essai({ nom = "avatar très grand", boites = { SOL }, victime = { lacet = math.pi, echelle = 1.35 }, fichier = "tres_grand" })
for i = 1, 5 do essai({ nom = "charge " .. i, boites = { SOL }, victime = face, charge = i, fichier = i == 1 and "charge1" or nil }) end
essai({ nom = "charge 1, plafond à 12", boites = { SOL, PLAFOND(12) }, victime = face, charge = 1 })
essai({ nom = "vu de 200 studs", boites = { SOL }, victime = face, camera = V(0, 5, 200) })
essai({ nom = "spectateur sur la voie", boites = { SOL }, victime = face, camera = V(4, 4.5, 2.6) })
essai({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true }, nul = true })
essai({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
essai({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
essai({ nom = "téléphone, 12 images/s", boites = { SOL, DROITE(9) }, victime = face, pas = 1 / 12 })
essai({ nom = "240 images/s", boites = { SOL }, victime = face, pas = 1 / 240 })
if SEUL == "" then
	for _, t in ipairs({ .01, .1, .3, .45, .7, 1.05, 1.3, 1.6, 1.8, 1.98, 2.2, 2.8, 3.2 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, victime = face, coupe = t, muet = true }) end
	for i = 1, HASARD do -- murs, plafond, caisses, tueur et victime au hasard (toujours la même suite)
		GRAINE(i)
		local b = { SOL }
		if math.random() < .4 then b[#b + 1] = FOND(1.6 + math.random() * 12, 5 + math.random() * 20) end
		if math.random() < .4 then b[#b + 1] = GAUCHE(1.6 + math.random() * 12, 5 + math.random() * 20) end
		if math.random() < .4 then b[#b + 1] = DROITE(1.6 + math.random() * 12, 5 + math.random() * 20) end
		local haut = 99
		if math.random() < .35 then haut = 5.5 + math.random() * 14 b[#b + 1] = PLAFOND(haut) end
		for _ = 1, math.random(0, 3) do
			local x, z, l = (math.random() < .5 and -1 or 1) * (2.4 + math.random() * 8), -8 + math.random() * 14, .5 + math.random() * 3
			local y = math.random() < .3 and 3 + math.random() * 6 or 0
			b[#b + 1] = boite("caisse", V(x - l / 2, y, z - l / 2), V(x + l / 2, y + 1 + math.random() * 5, z + l / 2))
		end
		local y = math.random() < .2 and haut > 15 and math.random() * 9 or 0
		essai({ nom = "hasard " .. i, boites = b, victime = { lacet = math.random() * 6.28, pos = V(0, y, 0), glisse = math.random() < .2 }, tueur = V((math.random() - .5) * 20, 3, 2 + math.random() * 30), pas = 1 / (15 + math.random() * 45), charge = math.random() < .3 and 1 or 0, muet = true })
	end
	-- les maillages arrivent tournés dans leur propre repère : le train doit être le même
	local RS = game:GetService("ReplicatedStorage")
	RS:FindFirstChild("LastTrainEffets"):Destroy() RS:FindFirstChild("SheriffLastTrainNuitEffets"):Destroy() RS:FindFirstChild("FinisherSheriffLastTrainNuit"):Destroy()
	MODELE("LastTrainEffets", PIECES_TRAIN, true) MODELE("SheriffLastTrainNuitEffets", PIECES_VOIE, true)
	MODULE("FinisherSheriffLastTrainNuit", S_NUIT)
	essai({ nom = "maillages tournés", boites = { SOL }, victime = face })
	local cles = {}
	for k in pairs(RECORDS.pieces) do cles[#cles + 1] = k end
	table.sort(cles)
	for _, k in ipairs(cles) do print(("%-8s  pièces %d, triangles %d, particules %d, déplacées par image %d"):format(k, RECORDS.pieces[k] or 0, RECORDS.triangles[k] or 0, RECORDS.particules[k] or 0, RECORDS.bulk[k] or 0)) end
	print(("vers le ciel : %d, second rond : %d, nil : %d ; au départ %d rayons et blocs au plus"):format(RECORDS.modes.ciel or 0, RECORDS.modes.court or 0, RECORDS.nuls or 0, RECORDS.rayons.depart))
	print(("le train la frôle au plus à %.2f stud ; module : %.2f ms au départ au plus, %.3f ms par image en moyenne au plus"):format(RECORDS.frole, RECORDS.ms, RECORDS.moyen))
end
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
