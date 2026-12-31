-- toutes les situations demandées ; le tueur est au sud (+Z), il regarde vers -Z ; le train va de -X (gauche) vers +X (droite)
local V = Vector3.new
local function boite(nom, a, b) return { a, b, nom } end
local SOL = boite("sol", V(-60, -4, -60), V(60, 0, 60))
local function mur(nom, x0, z0, x1, z1, h) return boite(nom, V(x0, 0, z0), V(x1, h or 14, z1)) end
local FOND = function(d) return mur("mur du fond", -30, -d - 6, 30, -d) end
local GAUCHE = function(d) return mur("mur de gauche", -d - 6, -30, -d, 30) end
local DROITE = function(d) return mur("mur de droite", d, -30, d + 6, 30) end
local PLAFOND = function(h) return boite("plafond", V(-60, h, -60), V(60, h + 6, 60)) end
local ok, nb = true, 0
local function essai(o)
	local x, err = pcall(JOUER, o)
	nb = nb + 1
	if not x then print(("%-30s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
local function deux(o) -- (les deux finishers dans la même situation)
	for _, s in ipairs({ 1, 5 }) do
		local c = {}
		for k, v in pairs(o) do c[k] = v end
		c.serie = s
		if o.fichier then c.fichier, c.photos = TMP .. (s == 1 and "/aa_" or "/eol_") .. o.fichier .. ".json", {} for i = 0, s == 1 and 66 or 96 do c.photos[i + 1] = i / 30 end end
		essai(c)
	end
end
-- les deux chemins de secours : le modèle d'effets absent ou incomplet (nil, sans erreur), puis une panne en pleine préparation
do
	local RS = game:GetService("ReplicatedStorage")
	local effets = RS:FindFirstChild("LastTrainEffets")
	local dossier, corps = Instance.new("Folder"), VICTIME({ lacet = math.pi })
	dossier.Parent = workspace
	BOITES = { SOL }
	effets.Name = "Absent"
	local mod = require(RS.FinisherLastTrain)
	local r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	print("modèle absent : " .. (r == nil and "nil, sans erreur" or "!!!") .. " ; éclat à " .. mod.eclat(1) .. " s, puis " .. mod.eclat(5) .. " s à 5 kills")
	effets.Name = "LastTrainEffets"
	local roue = effets:FindFirstChild("Loco_Roue")
	roue.Name = "PasEncore"
	r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 5), 5, dossier, 0)
	print("modèle incomplet : " .. (r == nil and "nil, sans erreur" or "!!!"))
	ok = ok and r == nil
	roue.Name = "Loco_Roue"
	PANNE = 30 -- (le 30e rayon échoue)
	local x = pcall(mod.demarrer, corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	PANNE = nil
	print("panne en préparation : erreur " .. (x and "!!! avalée" or "remontée") .. ", dossiers restants : " .. #dossier:GetChildren())
	ok = ok and not x and #dossier:GetChildren() == 0
	corps:Destroy() dossier:Destroy()
end
local face = { lacet = math.pi }
deux({ nom = "plein air", boites = { SOL }, victime = face, fichier = "plein_air" })
-- (les écrans des autres joueurs : chacun calcule ses propres transparences ; mêmes places que les vues « cote » et « loin » d'etude.py)
deux({ nom = "plein air, vu de côté", boites = { SOL }, victime = face, camera = V(14, 6, 13), fichier = "vu_de_cote" })
deux({ nom = "plein air, vu à 40 studs", boites = { SOL }, victime = face, camera = V(9, 6.5, 39), fichier = "vu_de_loin" })
deux({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 } })
deux({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 } })
deux({ nom = "tueur à 9 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 9), fichier = "neuf_studs" })
deux({ nom = "tueur collé (2 studs)", boites = { SOL }, victime = face, tueur = V(0, 3, 2) })
deux({ nom = "tueur juste au-dessus", boites = { SOL }, victime = face, tueur = V(0, 9, 0) })
deux({ nom = "mur à gauche à 3", boites = { SOL, GAUCHE(3) }, victime = face, fichier = "mur_gauche" })
deux({ nom = "mur à droite à 3", boites = { SOL, DROITE(3) }, victime = face })
deux({ nom = "mur à droite à 7", boites = { SOL, DROITE(7) }, victime = face })
deux({ nom = "mur du fond à 1,2", boites = { SOL, FOND(1.2) }, victime = face })
deux({ nom = "mur du fond à 3", boites = { SOL, FOND(3) }, victime = face })
deux({ nom = "couloir de face, large de 6", boites = { SOL, GAUCHE(3), DROITE(3) }, victime = face, fichier = "couloir" })
deux({ nom = "couloir de face, large de 4", boites = { SOL, GAUCHE(2), DROITE(2) }, victime = face })
deux({ nom = "couloir en travers, large de 6", boites = { SOL, FOND(2), mur("mur d'en face", -30, 4, 30, 10) }, victime = face, tueur = V(3.2, 3, 2) })
deux({ nom = "coin (fond et droite)", boites = { SOL, FOND(2), DROITE(2) }, victime = face })
deux({ nom = "placard", boites = { SOL, FOND(1.4), GAUCHE(1.6), DROITE(1.6) }, victime = face, fichier = "placard" })
deux({ nom = "plafond à 5,6", boites = { SOL, PLAFOND(5.6) }, victime = face, fichier = "plafond" })
deux({ nom = "plafond à 6,5", boites = { SOL, PLAFOND(6.5) }, victime = face })
deux({ nom = "linteau à droite", boites = { SOL, boite("linteau", V(5, 4.2, -8), V(6, 9, 8)) }, victime = face })
deux({ nom = "caisse basse à gauche", boites = { SOL, boite("caisse", V(-6, 0, -4), V(-4.5, 1.4, 1)) }, victime = face })
deux({ nom = "poteau fin à droite", boites = { SOL, boite("poteau", V(6, 0, -1.9), V(6.4, 12, -1.5)) }, victime = face })
deux({ nom = "en l'air (8 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 8, 0) }, fichier = "en_l_air" })
deux({ nom = "au-dessus du vide", boites = {}, victime = face })
deux({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) }, victime = face })
deux({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi, glisse = true } })
deux({ nom = "grand chapeau", boites = { SOL, PLAFOND(8) }, victime = { lacet = math.pi, chapeau = true } })
for i = 1, 5 do deux({ nom = "charge " .. i, boites = { SOL }, victime = face, charge = i, fichier = i == 1 and "charge1" or nil }) end
deux({ nom = "vu de 200 studs", boites = { SOL }, victime = face, camera = V(0, 5, 200) })
deux({ nom = "spectateur sur la voie", boites = { SOL }, victime = face, camera = V(4, 4.5, -1.6) })
-- (équité) la caméra est derrière un mur : elle ne voit pas la victime, le train ne doit pas filer au coin
local ECRAN = boite("écran", V(-3, 0, 10), V(3, 12, 11))
deux({ nom = "caché par un mur", boites = { SOL, ECRAN }, victime = face, camera = V(0, 5, 20), cachee = true, fichier = "cachee" })
deux({ nom = "caché, mur à droite à 3", boites = { SOL, ECRAN, DROITE(3) }, victime = face, camera = V(0, 5, 20), cachee = true })
deux({ nom = "caché, couloir de 4", boites = { SOL, ECRAN, GAUCHE(2), DROITE(2) }, victime = face, camera = V(0, 5, 20), cachee = true })
deux({ nom = "caché, plafond à 5,6", boites = { SOL, ECRAN, PLAFOND(5.6) }, victime = face, camera = V(0, 5, 20), cachee = true })
deux({ nom = "caché, 12 images/s, charge 1", boites = { SOL, ECRAN }, victime = face, camera = V(0, 5, 20), cachee = true, pas = 1 / 12, charge = 1 })
deux({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
deux({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
deux({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
deux({ nom = "téléphone, 12 images/s", boites = { SOL, DROITE(5) }, victime = face, pas = 1 / 12 })
for _, t in ipairs({ .1, .45, .7, 1.05, 1.3, 1.6, 2.2 }) do deux({ nom = "kill refusé à " .. t, boites = { SOL }, victime = face, coupe = t, muet = true }) end
for i = 1, HASARD do -- murs, plafond, caisses, tueur et victime au hasard (toujours la même suite)
	GRAINE(i)
	local a = math.random() * 6.28
	local b = { SOL }
	if math.random() < .5 then b[#b + 1] = FOND(1.2 + math.random() * 8) end
	if math.random() < .5 then b[#b + 1] = GAUCHE(1.6 + math.random() * 9) end
	if math.random() < .5 then b[#b + 1] = DROITE(1.6 + math.random() * 9) end
	if math.random() < .4 then b[#b + 1] = PLAFOND(5.5 + math.random() * 6) end
	if math.random() < .5 then
		local x, z, l = (math.random() < .5 and -1 or 1) * (2.2 + math.random() * 7), -3 + math.random() * 3, .5 + math.random() * 2
		b[#b + 1] = boite("caisse", V(x - l / 2, 0, z - l / 2), V(x + l / 2, 1 + math.random() * 4, z + l / 2))
	end
	local cachee = i % 4 == 0
	if cachee then b[#b + 1] = ECRAN end
	deux({ nom = "hasard " .. i, boites = b, cachee = cachee, camera = cachee and V(0, 5, 20) or nil, libre = true, victime = { lacet = a }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 7), pas = 1 / (15 + math.random() * 45), charge = math.random() < .3 and 1 or 0, muet = true })
end
-- les maillages arrivent tournés dans leur propre repère : le train doit être le même
game:GetService("ReplicatedStorage"):FindFirstChild("LastTrainEffets"):Destroy()
MODELE(true)
do
	local RS = game:GetService("ReplicatedStorage")
	RS:FindFirstChild("FinisherLastTrain"):Destroy()
	MODULE("FinisherLastTrain", S_TRAIN)
end
deux({ nom = "maillages tournés", boites = { SOL, DROITE(5) }, victime = face })
for _, k in ipairs({ "normal0", "normal1", "special0", "special1", "special3", "special5" }) do
	print(("%-9s  pièces %d, triangles %d, bouffées %d, déplacées par image %d, rayons %d"):format(k, RECORDS.pieces[k] or 0, RECORDS.triangles[k] or 0, RECORDS.particules[k] or 0, RECORDS.bulk[k] or 0, RECORDS.rayons[k] or 0))
end
print(("écart de vitesse au contact, au pire : %.1f studs/s ; pénétration avant le contact, au pire : %.2f stud"):format(RECORDS.relatif, RECORDS.passage))
print(("locomotive pleine : un point caché %.3f s au plus (8 studs du modèle / vitesse) ; situations où la caméra ne voit pas la victime : %d"):format(RECORDS.passe or 0, RECORDS.cachees or 0))
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
