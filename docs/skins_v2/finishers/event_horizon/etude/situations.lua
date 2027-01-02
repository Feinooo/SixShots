-- toutes les situations demandées ; le tueur est au sud (+Z), il regarde vers -Z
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
	if SEUL ~= "" and not o.nom:find(SEUL, 1, true) then return end
	local x, err = xpcall(function() return JOUER(o) end, function(e) return SEUL ~= "" and debug.traceback(e) or e end)
	nb = nb + 1
	if not x then print(("%-30s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
local function deux(o) -- (les deux finishers dans la même situation)
	for _, s in ipairs({ 1, 5 }) do
		local c = {}
		for k, v in pairs(o) do c[k] = v end
		c.serie = s
		if o.fichier then c.fichier, c.photos = (s == 1 and "eh_" or "mw_") .. o.fichier, {} for i = 0, s == 1 and 51 or 108 do c.photos[i + 1] = i / 30 end end
		essai(c)
	end
end
local face = { lacet = math.pi }
if SEUL == "" then -- les chemins de secours : modèle absent, incomplet (nil, sans erreur), puis une panne en pleine préparation
	local RS = game:GetService("ReplicatedStorage")
	local effets = RS:FindFirstChild("AndromedaEffets")
	local dossier, corps = Instance.new("Folder"), VICTIME(face)
	dossier.Parent = workspace
	BOITES = { SOL }
	effets.Name = "Absent"
	local mod = require(RS.FinisherAndromeda)
	local r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	print("modèle absent : " .. (r == nil and "nil, sans erreur" or "!!!") .. " ; éclat à " .. mod.eclat(1) .. " s, puis " .. mod.eclat(5) .. " s à 5 kills")
	ok = ok and r == nil
	effets.Name = "AndromedaEffets"
	local b = effets:FindFirstChild("Bille")
	b.Name = "PasEncore"
	r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 5), 5, dossier, 0)
	print("modèle incomplet : " .. (r == nil and "nil, sans erreur" or "!!!"))
	ok = ok and r == nil
	b.Name = "Bille"
	for _, s in ipairs({ 1, 5 }) do
		PANNE = 20
		local x = pcall(mod.demarrer, corps, V(0, 3, 0), V(0, 3, 5), s, dossier, 0)
		PANNE = nil
		print("panne en préparation : erreur " .. (x and "!!! avalée" or "remontée") .. ", dossiers restants : " .. #dossier:GetChildren())
		ok = ok and not x and #dossier:GetChildren() == 0
	end
	corps:Destroy() dossier:Destroy()
end
deux({ nom = "plein air", boites = { SOL }, victime = face, fichier = "plein_air", tueur = V(0, 3, 6.5) })
deux({ nom = "plein air, tueur à 4 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 4), fichier = "quatre" })
deux({ nom = "vu de côté", boites = { SOL }, victime = face, tueur = V(0, 3, 6.5), camera = V(13, 5, 9), vise = V(0, 5, -1), fichier = "cote" })
deux({ nom = "vu à 40 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 6.5), camera = V(9, 5, 39), vise = V(0, 4.6, 0), fichier = "loin" })
deux({ nom = "vu de dessus", boites = { SOL }, victime = face, tueur = V(0, 3, 6.5), camera = V(-7, 17, -13), fichier = "dessus" })
essai({ nom = "un adversaire derrière le trou", boites = { SOL }, victime = face, tueur = V(0, 3, 6.5), serie = 1, bot = V(0, 0, -12) })
essai({ nom = "un adversaire à côté du trou", boites = { SOL }, victime = face, tueur = V(0, 3, 6.5), serie = 1, bot = V(7, 0, -12), effacer = false })
essai({ nom = "un adversaire derrière un mur", boites = { SOL, FOND(7) }, victime = face, tueur = V(0, 3, 6.5), serie = 1, bot = V(0, 0, -15), effacer = false })
essai({ nom = "un adversaire sous la galaxie", boites = { SOL }, victime = face, tueur = V(0, 3, 6.5), camera = V(-7, 17, -13), serie = 5, bot = V(3.5, 0, -2) })
essai({ nom = "un adversaire devant le tueur", boites = { SOL }, victime = face, tueur = V(0, 3, 6.5), serie = 5, bot = V(3, 0, -12), effacer = false })
local toutes = {} for i = 0, 108 do toutes[i + 1] = i / 30 end
essai({ nom = "un adversaire sous un plafond bas", boites = { SOL, PLAFOND(5.6) }, victime = face, tueur = V(0, 3, 6.5), serie = 5, bot = V(0, 0, -18), fichier = "mw_plafond_adv", photos = toutes })
deux({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 }, tueur = V(0, 3, 6.5), fichier = "dos" })
deux({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 } })
deux({ nom = "tueur à 9 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 9) })
deux({ nom = "tueur collé (2 studs)", boites = { SOL }, victime = face, tueur = V(0, 3, 2) })
deux({ nom = "tueur juste au-dessus", boites = { SOL }, victime = face, tueur = V(0, 9, 0) })
deux({ nom = "mur à gauche à 1,5", boites = { SOL, GAUCHE(1.6) }, victime = face, fichier = "mur_gauche" })
for _, d in ipairs({ 1.6, 3, 7 }) do
	deux({ nom = "mur à droite à " .. d, boites = { SOL, DROITE(d) }, victime = face })
	deux({ nom = "mur du fond à " .. d, boites = { SOL, FOND(d) }, victime = face, fichier = d == 1.6 and "mur_fond" or nil })
end
deux({ nom = "couloir de face, large de 6", boites = { SOL, GAUCHE(3), DROITE(3) }, victime = face, fichier = "couloir" })
deux({ nom = "couloir en travers, large de 6", boites = { SOL, FOND(2), mur("mur d'en face", -30, 4, 30, 10) }, victime = face, tueur = V(3.2, 3, 2) })
deux({ nom = "coin (fond et droite)", boites = { SOL, FOND(2), DROITE(2) }, victime = face })
deux({ nom = "placard", boites = { SOL, FOND(1.4), GAUCHE(1.6), DROITE(1.6) }, victime = face })
deux({ nom = "plafond à 5,6", boites = { SOL, PLAFOND(5.6) }, victime = face, fichier = "plafond" })
deux({ nom = "plafond à 9", boites = { SOL, PLAFOND(9) }, victime = face })
deux({ nom = "linteau à droite", boites = { SOL, boite("linteau", V(3, 6.2, -8), V(4, 9, 8)) }, victime = face })
deux({ nom = "en l'air (8 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 8, 0) }, tueur = V(0, 11, 6), vise = V(0, 11.4, 0), fichier = "en_l_air" })
deux({ nom = "au-dessus du vide", boites = {}, victime = face })
deux({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) }, victime = face })
deux({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi, glisse = true }, tueur = V(0, 3, 6), fichier = "glissade" })
deux({ nom = "trapu", boites = { SOL }, victime = { lacet = math.pi, echelle = .7, large = 1.4 } })
deux({ nom = "très grand", boites = { SOL }, victime = { lacet = math.pi, echelle = 1.5 }, tueur = V(0, 3, 7) })
deux({ nom = "grand chapeau (SpecialMesh)", boites = { SOL, PLAFOND(8) }, victime = { lacet = math.pi, chapeau = true, vieux = true } })
deux({ nom = "vêtement 3D", boites = { SOL }, victime = { lacet = math.pi, veste = true } })
for i = 1, 5 do deux({ nom = "charge " .. i, boites = { SOL }, victime = face, charge = i }) end
deux({ nom = "vu de 200 studs", boites = { SOL }, victime = face, camera = V(0, 5, 200) })
local ECRAN = boite("écran", V(-3, 0, 10), V(3, 12, 11))
deux({ nom = "caché par un mur", boites = { SOL, ECRAN }, victime = face, camera = V(0, 5, 20) })
deux({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
deux({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
deux({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
deux({ nom = "téléphone, 12 images/s", boites = { SOL, DROITE(5) }, victime = face, pas = 1 / 12 })
for _, t in ipairs({ .05, .3, .6, .9, 1.2, 1.6, 2.7, 3.1 }) do deux({ nom = "kill refusé à " .. t, boites = { SOL }, victime = face, coupe = t, muet = true }) end
for i = 1, HASARD do -- murs, plafond, caisses, tueur et victime au hasard (toujours la même suite)
	GRAINE(i)
	local a, b = math.random() * 6.28, { SOL }
	if math.random() < .5 then b[#b + 1] = FOND(1.5 + math.random() * 8) end
	if math.random() < .5 then b[#b + 1] = GAUCHE(1.6 + math.random() * 9) end
	if math.random() < .5 then b[#b + 1] = DROITE(1.6 + math.random() * 9) end
	if math.random() < .4 then b[#b + 1] = PLAFOND(5.5 + math.random() * 6) end
	deux({ nom = "hasard " .. i, boites = b, victime = { lacet = a, glisse = math.random() < .2 }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 7), pas = 1 / (15 + math.random() * 45), charge = math.random() < .3 and 1 or 0, muet = true })
end
if SEUL == "" then -- les maillages arrivent tournés dans leur propre repère : les finishers doivent être les mêmes
	local RS = game:GetService("ReplicatedStorage")
	RS:FindFirstChild("AndromedaEffets"):Destroy()
	MODELE(true)
	RS:FindFirstChild("FinisherAndromeda"):Destroy()
	MODULE("FinisherAndromeda", S_MODULE)
end
deux({ nom = "maillages tournés", boites = { SOL, DROITE(5) }, victime = face, fichier = "tournes" })
local l = {}
for k, v in pairs(RECORDS) do l[#l + 1] = ("%s %.5g"):format(k, v) end
table.sort(l)
if SEUL == "" then print(table.concat(l, "\n")) end
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
