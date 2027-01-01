-- toutes les situations demandées ; le tueur est au sud (+Z), il regarde vers -Z ; sa droite est +X ; par défaut le leurre va de +X vers -X
local V = Vector3.new
local function boite(nom, a, b) return { a, b, nom } end
local SOL = boite("sol", V(-60, -4, -60), V(60, 0, 60))
local function mur(nom, x0, z0, x1, z1, h) return boite(nom, V(x0, 0, z0), V(x1, h or 14, z1)) end
local FOND = function(d) return mur("mur du fond", -30, -d - 6, 30, -d) end
local GAUCHE = function(d) return mur("mur de gauche", -d - 6, -30, -d, 30) end
local DROITE = function(d) return mur("mur de droite", d, -30, d + 6, 30) end
local PLAFOND = function(h) return boite("plafond", V(-60, h, -60), V(60, h + 6, 60)) end
local ECRAN = boite("écran", V(-5, 0, 10), V(5, 12, 11))
local ok, nb = true, 0
local function essai(o)
	if o.fichier then
		o.fichier, o.photos = TMP .. "/gulp_" .. o.fichier .. ".json", {}
		for i = 0, 2 * (o.ips or 60) do o.photos[i + 1] = i / (o.ips or 60) end
		if o.ips then o.pas = 1 / o.ips end
	end
	local x, err = pcall(JOUER, o)
	nb = nb + 1
	if not x then print(("%-32s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
-- les chemins de secours : modèle absent ou incomplet (nil, sans erreur), puis une panne en pleine préparation
do
	local RS = game:GetService("ReplicatedStorage")
	local effets = RS:FindFirstChild("SheriffBigCatchEffets")
	local dossier, corps = Instance.new("Folder"), VICTIME({ lacet = math.pi })
	dossier.Parent = workspace
	BOITES = { SOL }
	effets.Name = "Absent"
	local mod = require(RS.FinisherSheriffBigCatch)
	local r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 14), 1, dossier, 0)
	print("modèle absent : " .. (r == nil and "nil, sans erreur" or "!!!") .. " ; éclat à " .. mod.eclat(1) .. " s")
	effets.Name = "SheriffBigCatchEffets"
	local q = effets:FindFirstChild("Leurre_Queue")
	q.Name = "PasEncore"
	r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 14), 5, dossier, 0)
	print("modèle incomplet : " .. (r == nil and "nil, sans erreur" or "!!!"))
	ok = ok and r == nil
	q.Name = "Leurre_Queue"
	PANNE = 12 -- (le 12e rayon échoue)
	local x = pcall(mod.demarrer, corps, V(0, 3, 0), V(0, 3, 14), 1, dossier, 0)
	PANNE = nil
	print("panne en préparation : erreur " .. (x and "!!! avalée" or "remontée") .. ", dossiers restants : " .. #dossier:GetChildren())
	ok = ok and not x and #dossier:GetChildren() == 0
	corps:Destroy() dossier:Destroy()
end
local face = { lacet = math.pi }
essai({ nom = "plein air", boites = { SOL }, victime = face, fichier = "plein_air", attendu = "arche" })
essai({ nom = "plein air, vu de côté", boites = { SOL }, victime = face, camera = V(8.5, 4.6, 10.5), fichier = "vu_de_cote" })
essai({ nom = "plein air, tueur à 40 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 40), fichier = "quarante_studs" })
for _, x in ipairs({ { "14", V(0, 3, 14) }, { "7", V(0, 3, 7) }, { "4", V(0, 3, 4) }, { "2", V(0, 3, 2) } }) do essai({ nom = "équité, tueur à " .. x[1], boites = { SOL }, victime = face, tueur = x[2], ips = 120, muet = true, fichier = "equite_" .. x[1] }) end
essai({ nom = "équité, à la verticale", boites = { SOL, ECRAN }, victime = face, camera = V(0, 5, 24), tueur = V(0, 3, 6), ips = 120, muet = true, fichier = "equite_puits" })
essai({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 } })
essai({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 } })
essai({ nom = "tueur à 7 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 7), fichier = "sept_studs" })
essai({ nom = "tueur à 4 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 4), fichier = "quatre_studs" })
essai({ nom = "tueur collé (2 studs)", boites = { SOL }, victime = face, tueur = V(0, 3, 2), fichier = "deux_studs" })
essai({ nom = "tueur juste au-dessus", boites = { SOL }, victime = face, tueur = V(0, 9, 0) })
for _, d in ipairs({ 7, 3, 1.5 }) do
	essai({ nom = "mur à gauche à " .. d, boites = { SOL, GAUCHE(d) }, victime = face, fichier = d == 3 and "mur_gauche" or d == 1.5 and "mur_gauche_15" or nil })
	essai({ nom = "mur à droite à " .. d, boites = { SOL, DROITE(d) }, victime = face })
	essai({ nom = "mur du fond à " .. d, boites = { SOL, FOND(d) }, victime = face, attendu = "arche", fichier = d == 1.5 and "mur_fond" or nil })
end
essai({ nom = "couloir de face, large de 7", boites = { SOL, GAUCHE(3.5), DROITE(3.5) }, victime = face, fichier = "couloir" })
essai({ nom = "couloir de face, large de 4", boites = { SOL, GAUCHE(2), DROITE(2) }, victime = face })
essai({ nom = "couloir en travers, large de 6", boites = { SOL, FOND(2), mur("mur d'en face", -30, 4, 30, 10) }, victime = face, tueur = V(3.2, 3, 2) })
essai({ nom = "coin (fond et droite)", boites = { SOL, FOND(2), DROITE(2) }, victime = face })
essai({ nom = "placard", boites = { SOL, FOND(1.8), GAUCHE(1.8), DROITE(1.8) }, victime = face, tueur = V(0, 3, 6), fichier = "placard", attendu = "puits" })
essai({ nom = "placard serré", boites = { SOL, FOND(1.5), GAUCHE(1.5), DROITE(1.5) }, victime = face, tueur = V(0, 3, 5), attendu = "puits" })
essai({ nom = "plafond à 6", boites = { SOL, PLAFOND(6) }, victime = face, fichier = "plafond" })
essai({ nom = "plafond à 7,5", boites = { SOL, PLAFOND(7.5) }, victime = face })
essai({ nom = "plafond à 5,4", boites = { SOL, PLAFOND(5.4) }, victime = face })
essai({ nom = "linteau à gauche", boites = { SOL, boite("linteau", V(-6, 4.2, -8), V(-5, 9, 8)) }, victime = face })
essai({ nom = "caisse basse à droite", boites = { SOL, boite("caisse", V(3, 0, -3), V(5.5, 1.4, 1)) }, victime = face })
essai({ nom = "poteau fin à gauche", boites = { SOL, boite("poteau", V(-6.4, 0, -1.2), V(-6, 12, -.8)) }, victime = face })
essai({ nom = "marche à gauche (+1)", boites = { SOL, boite("sol", V(-60, 0, -60), V(-5.5, 1, 60)) }, victime = face })
essai({ nom = "bord d'un toit à gauche", boites = { boite("sol", V(-3, -4, -60), V(60, 0, 60)), boite("sol", V(-60, -14, -60), V(-3, -10, 60)) }, victime = face })
essai({ nom = "petite plate-forme", boites = { boite("sol", V(-2.5, -4, -2.5), V(2.5, 0, 2.5)), boite("sol", V(-60, -14, -60), V(60, -10, 60)) }, victime = face })
essai({ nom = "en l'air (2 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 2, 0) } })
essai({ nom = "en l'air (8 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 8, 0) }, tueur = V(0, 8, 14), fichier = "en_l_air" })
essai({ nom = "au-dessus du vide", boites = {}, victime = face })
essai({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol", V(-60, -20, -60), V(60, -14, 60)) }, victime = face, fichier = "etage" })
essai({ nom = "étage vide, placard", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol", V(-60, -20, -60), V(60, -14, 60)), FOND(1.8), GAUCHE(1.8), DROITE(1.8) }, victime = face, tueur = V(0, 3, 6) })
essai({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi, glisse = true }, fichier = "glissade" })
essai({ nom = "grand chapeau", boites = { SOL, PLAFOND(8) }, victime = { lacet = math.pi, chapeau = true } })
essai({ nom = "avatar trapu", boites = { SOL }, victime = { lacet = math.pi, echelle = { 1.25, .72 } } })
essai({ nom = "avatar très grand", boites = { SOL }, victime = { lacet = math.pi, echelle = { 1.1, 1.45 } }, fichier = "grand" })
for i = 1, 5 do essai({ nom = "charge " .. i, boites = { SOL }, victime = face, charge = i, fichier = i == 1 and "charge1" or nil }) end
essai({ nom = "vu de 200 studs", boites = { SOL }, victime = face, camera = V(0, 5, 200) })
essai({ nom = "spectateur sur la voie", boites = { SOL }, victime = face, camera = V(-6, 4.5, -.6) })
essai({ nom = "caché par un mur", boites = { SOL, ECRAN }, victime = face, camera = V(0, 5, 24), cachee = true, tueur = V(0, 3, 6), fichier = "cachee" })
essai({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
essai({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
essai({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
essai({ nom = "téléphone, 12 images/s", boites = { SOL, DROITE(5) }, victime = face, pas = 1 / 12 })
for _, t in ipairs({ .1, .3, .5, .65, .8, 1.1, 1.6 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, victime = face, coupe = t, muet = true }) end
for i = 1, HASARD do -- murs, plafond, caisses, tueur et victime au hasard (toujours la même suite)
	GRAINE(i)
	local a = math.random() * 6.28
	local b = { SOL }
	if math.random() < .5 then b[#b + 1] = FOND(1.5 + math.random() * 8) end
	if math.random() < .5 then b[#b + 1] = GAUCHE(1.6 + math.random() * 9) end
	if math.random() < .5 then b[#b + 1] = DROITE(1.6 + math.random() * 9) end
	if math.random() < .4 then b[#b + 1] = PLAFOND(5.5 + math.random() * 6) end
	if math.random() < .6 then
		local x, z, l = (math.random() < .5 and -1 or 1) * (2.4 + math.random() * 8), -3 + math.random() * 5, .5 + math.random() * 2
		b[#b + 1] = boite("caisse", V(x - l / 2, 0, z - l / 2), V(x + l / 2, 1 + math.random() * 4, z + l / 2))
	end
	essai({ nom = "hasard " .. i, boites = b, victime = { lacet = a }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 14), pas = 1 / (15 + math.random() * 45), charge = math.random() < .3 and 1 or 0, muet = true })
end
-- les maillages arrivent tournés dans leur propre repère : le leurre doit être le même
game:GetService("ReplicatedStorage"):FindFirstChild("SheriffBigCatchEffets"):Destroy()
MODELE(true)
do
	local RS = game:GetService("ReplicatedStorage")
	RS:FindFirstChild("FinisherSheriffBigCatch"):Destroy()
	MODULE("FinisherSheriffBigCatch", S_MODULE)
end
essai({ nom = "maillages tournés", boites = { SOL, DROITE(5) }, victime = face, fichier = "tourne" })
-- QUATRE KILLS EN DEUX SECONDES, côte à côte, joués ensemble : ce que le jeu porte d'un coup
do
	BOITES = { SOL }
	local arene = Instance.new("Folder") arene.Parent = workspace
	local fin = require(game:GetService("ReplicatedStorage").FinisherSheriffBigCatch)
	local l, mxP, mxG, mxMs = {}, 0, 0, 0
	local function compter()
		local n = 0
		for _, d in ipairs(arene:GetDescendants()) do if d:IsA("BasePart") then n = n + 1 end end
		return n
	end
	local x, err = pcall(function()
		for im = 0, 60 * 4 do
			local t = im / 60
			HORLOGE = t
			for i = 1, 4 do
				if not l[i] and t >= (i - 1) * .5 then
					local p = V(-18 + 12 * (i - 1), 0, -6 * (i % 2))
					l[i] = { t0 = t, m = VICTIME({ lacet = math.pi, pos = p }) }
					l[i].f = fin.demarrer(l[i].m, p + V(0, 3.4, 0), V(0, 3, 16), i, arene, i - 1)
				end
			end
			local c0 = VRAI_TEMPS()
			for i = 1, 4 do
				local q = l[i]
				if q and q.f then
					local u = t - q.t0
					q.f.maj(q.f, u, 1 / 60)
					if u >= q.f.fin then q.f.dossier:Destroy() q.m:Destroy() q.f = false end
				end
			end
			mxMs = math.max(mxMs, (VRAI_TEMPS() - c0) * 1000)
			mxP = math.max(mxP, compter())
			AVANCER(1 / 60)
		end
	end)
	for i = 1, 4 do if x and l[i].f ~= false then x, err = false, "le kill " .. i .. " n'est pas allé au bout" end end
	if x and compter() > 0 then x, err = false, compter() .. " pièces oubliées" end
	print(("quatre kills en deux secondes : %s ; %d pièces au plus en tout, pire image %.1f ms"):format(x and "tous au bout, rien ne reste" or ("ERREUR : " .. tostring(err)), mxP, mxMs))
	ok = ok and x
	arene:Destroy()
end
for i = 0, 5 do
	local k = "charge" .. i
	print(("%-9s pièces %d, triangles %d, particules %d, déplacées par image %d, rayons %d, %.3f ms par image"):format(k, RECORDS.pieces[k] or 0, RECORDS.triangles[k] or 0, RECORDS.particules[k] or 0, RECORDS.bulk[k] or 0, RECORDS.rayons[k] or 0, RECORDS.ms[k] or 0))
end
print(("arches %d, puits %d"):format(RECORDS.modes.arche or 0, RECORDS.modes.puits or 0))
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
