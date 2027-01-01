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
	local x, err = pcall(JOUER, o)
	nb = nb + 1
	if not x then print(("%-30s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
local function images(o, pas)
	o.photos = {}
	for i = 0, math.floor(2.8 / pas + .001) do o.photos[i + 1] = i * pas end
	o.fichier = TMP .. "/" .. o.fichier .. ".json"
	return o
end
-- les chemins de secours : le modèle d'effets absent ou incomplet (nil, sans erreur), puis une panne en pleine préparation
do
	local RS = game:GetService("ReplicatedStorage")
	local effets = RS:FindFirstChild("SheriffWingbeatEffets")
	local dossier, corps = Instance.new("Folder"), VICTIME({ lacet = math.pi })
	dossier.Parent = workspace
	BOITES = { SOL }
	effets.Name = "Absent"
	local mod = require(RS.FinisherSheriffWingbeat)
	local r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	print("modèle absent : " .. (r == nil and "nil, sans erreur" or "!!!") .. " ; éclat à " .. mod.eclat(1) .. " s")
	effets.Name = "SheriffWingbeatEffets"
	-- (un joueur qui arrive : le modèle peut être là avant toutes ses pièces ; il ne doit jamais être gardé incomplet)
	local manque = 0
	for _, piece in ipairs(PIECES) do
		local q = effets:FindFirstChild(piece[1])
		q.Name = "PasEncore"
		r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 5), 5, dossier, 0)
		if r ~= nil then manque = manque + 1 print("!!! sans " .. piece[1] .. " : il démarre quand même") end
		q.Name = piece[1]
	end
	print("modèle incomplet (" .. #PIECES .. " pièces, une à la fois) : " .. (manque == 0 and "nil, sans erreur" or "!!!"))
	ok = ok and manque == 0
	PANNE = 30 -- (le 30e rayon échoue)
	local x = pcall(mod.demarrer, corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	PANNE = nil
	print("panne en préparation : erreur " .. (x and "!!! avalée" or "remontée") .. ", dossiers restants : " .. #dossier:GetChildren())
	ok = ok and not x and #dossier:GetChildren() == 0
	corps:Destroy() dossier:Destroy()
end
local face = { lacet = math.pi }
essai(images({ nom = "plein air", boites = { SOL }, victime = face, fichier = "plein_air" }, 1 / 60))
essai(images({ nom = "vu de côté", boites = { SOL }, victime = face, camera = V(15, 6, 9), fichier = "de_cote" }, 1 / 60))
essai(images({ nom = "tueur à 40 studs", boites = { SOL }, victime = face, tueur = V(6, 3, 39.5), fichier = "a_40" }, 1 / 60))
essai(images({ nom = "de dos, tueur à 9", boites = { SOL }, victime = { lacet = 0.3 }, tueur = V(0, 3, 9), fichier = "de_dos" }, 1 / 60))
essai({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 } })
essai(images({ nom = "tueur à 2 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 2), fichier = "a_2" }, 1 / 60))
essai({ nom = "tueur à 4 studs", boites = { SOL }, victime = face, tueur = V(0, 3, 4) })
essai({ nom = "tueur juste au-dessus", boites = { SOL }, victime = face, tueur = V(0, 9, 0) })
for _, d in ipairs({ 7, 3, 1.5 }) do
	essai({ nom = "mur à gauche à " .. d, boites = { SOL, GAUCHE(d) }, victime = face })
	essai({ nom = "mur à droite à " .. d, boites = { SOL, DROITE(d) }, victime = face })
	essai({ nom = "mur du fond à " .. d, boites = { SOL, FOND(d) }, victime = face })
	essai({ nom = "murs des deux côtés à " .. d, boites = { SOL, GAUCHE(d), DROITE(d) }, victime = face })
end
essai(images({ nom = "mur à droite à 1,5", boites = { SOL, DROITE(1.5) }, victime = face, tueur = V(-3, 3, 11), fichier = "mur_droite" }, 1 / 60))
essai(images({ nom = "couloir de face, large de 5", boites = { SOL, GAUCHE(2.5), DROITE(2.5) }, victime = face, fichier = "couloir" }, 1 / 60))
essai({ nom = "couloir de face, large de 4", boites = { SOL, GAUCHE(2), DROITE(2) }, victime = face })
essai({ nom = "couloir en travers, large de 6", boites = { SOL, FOND(2), mur("mur d'en face", -30, 4, 30, 10) }, victime = face, tueur = V(8, 3, 1) })
essai({ nom = "coin (fond et droite)", boites = { SOL, FOND(1.5), DROITE(1.5) }, victime = face })
essai({ nom = "placard", boites = { SOL, FOND(1.6), GAUCHE(1.7), DROITE(1.7) }, victime = face })
essai(images({ nom = "plafond à 7", boites = { SOL, PLAFOND(7) }, victime = face, fichier = "plafond" }, 1 / 60))
essai({ nom = "plafond à 5,8", boites = { SOL, PLAFOND(5.8) }, victime = face })
essai({ nom = "plafond à 9", boites = { SOL, PLAFOND(9) }, victime = face })
essai(images({ nom = "plafond à 12", boites = { SOL, PLAFOND(12) }, victime = face, fichier = "plafond12" }, 1 / 60))
essai({ nom = "poutre au-dessus d'une aile", boites = { SOL, boite("poutre", V(1.5, 8, -8), V(3, 9, 8)) }, victime = face })
essai({ nom = "caisse basse à gauche", boites = { SOL, boite("caisse", V(-4, 0, -2), V(-2, 2.4, 1)) }, victime = face })
essai({ nom = "poteau fin à droite", boites = { SOL, boite("poteau", V(2.6, 0, -.2), V(3, 12, .2)) }, victime = face })
essai(images({ nom = "en l'air (8 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 8, 0) }, fichier = "en_l_air" }, 1 / 60))
essai({ nom = "en l'air (2 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 2, 0) } })
essai({ nom = "au-dessus du vide", boites = {}, victime = face })
essai({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) }, victime = face })
essai({ nom = "au bord du toit", boites = { boite("toit", V(-60, -1, -60), V(.8, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) }, victime = face })
essai(images({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi, glisse = true }, fichier = "glissade" }, 1 / 60))
essai(images({ nom = "avatar trapu", boites = { SOL }, victime = { lacet = math.pi, avatar = { 1.25, .72, 1.25, 1.1 } }, fichier = "trapu" }, 1 / 60))
essai(images({ nom = "avatar très grand", boites = { SOL }, victime = { lacet = math.pi, avatar = { 1.1, 1.45, 1.1, 1.0 } }, fichier = "grand" }, 1 / 60))
essai({ nom = "très grand, plafond à 8", boites = { SOL, PLAFOND(8) }, victime = { lacet = math.pi, avatar = { 1.1, 1.45, 1.1, 1.0 } } })
essai({ nom = "grand chapeau", boites = { SOL, PLAFOND(8) }, victime = { lacet = math.pi, chapeau = true } })
for i = 1, 5 do essai(images({ nom = "charge " .. i, boites = { SOL }, victime = face, charge = i, fichier = "charge" .. i }, 1 / 30)) end
essai({ nom = "vu de 200 studs", boites = { SOL }, victime = face, camera = V(0, 5, 200) })
essai({ nom = "spectateur tout contre", boites = { SOL }, victime = face, camera = V(1.8, 4.5, -1.6) })
essai({ nom = "caché par un mur", boites = { SOL, boite("écran", V(-3, 0, 8), V(3, 12, 9)) }, victime = face, camera = V(0, 5, 20) })
essai(images({ nom = "adversaire immobile derrière", boites = { SOL }, victime = face, adversaire = function() return V(0, 3, -9) end, fichier = "adversaire" }, 1 / 60))
essai({ nom = "adversaire qui passe derrière", boites = { SOL }, victime = face, adversaire = function(t) return V(-5 + 7 * t, 3, -6) end })
essai({ nom = "adversaire tout près, derrière", boites = { SOL }, victime = face, adversaire = function(t) return V(3 - 4 * t, 3, -3.2) end })
essai({ nom = "adversaire derrière un mur", boites = { SOL, FOND(6) }, victime = face, adversaire = function() return V(.5, 3, -16) end, trahit = true })
essai({ nom = "adversaire à côté du tueur", boites = { SOL }, victime = face, adversaire = function() return V(2, 3, 9) end, trahit = true })
essai({ nom = "mort prédite : la victime court", boites = { SOL }, victime = face, adversaire = function(t) return V(.2, 3, -.4 - 16 * math.min(t, .4)) end, invisible = true })
essai({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
essai({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
essai({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
essai({ nom = "12 images/s", boites = { SOL, DROITE(5) }, victime = face, pas = 1 / 12 })
for _, t in ipairs({ .1, .35, .5, .85, 1.1, 1.5, 2.2, 2.5 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, victime = face, coupe = t, muet = true }) end
ok = QUATRE({ SOL }) and ok
for i = 1, HASARD do -- murs, plafond, caisses, tueur et victime au hasard (toujours la même suite)
	GRAINE(i)
	local a = math.random() * 6.28
	local b = { SOL }
	if math.random() < .5 then b[#b + 1] = FOND(1.3 + math.random() * 8) end
	if math.random() < .5 then b[#b + 1] = GAUCHE(1.5 + math.random() * 7) end
	if math.random() < .5 then b[#b + 1] = DROITE(1.5 + math.random() * 7) end
	if math.random() < .4 then b[#b + 1] = PLAFOND(5.8 + math.random() * 12) end
	if math.random() < .5 then
		local x, z, l = (math.random() < .5 and -1 or 1) * (2.6 + math.random() * 4), -3 + math.random() * 3, .5 + math.random() * 2
		b[#b + 1] = boite("caisse", V(x - l / 2, 0, z - l / 2), V(x + l / 2, 1 + math.random() * 4, z + l / 2))
	end
	local k, e = .8 + math.random() * .5, .9 + math.random() * .3
	if b[#b][3] == "plafond" or (b[#b - 1] and b[#b - 1][3] == "plafond") then k = math.min(k, 1) end
	essai({ nom = "hasard " .. i, boites = b, victime = { lacet = a, avatar = { e, k, e, 1 } }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 20), pas = 1 / (15 + math.random() * 45), charge = math.random() < .3 and 1 or 0, muet = true })
end
-- les maillages arrivent tournés dans leur propre repère : rien ne doit changer
do
	local RS = game:GetService("ReplicatedStorage")
	RS:FindFirstChild("SheriffWingbeatEffets"):Destroy()
	MODELE(true)
	RS:FindFirstChild("FinisherSheriffWingbeat"):Destroy()
	MODULE("FinisherSheriffWingbeat", S_MODULE)
end
essai(images({ nom = "maillages tournés", boites = { SOL, DROITE(5) }, victime = face, fichier = "tournes" }, 1 / 30))
for k = 0, 5 do
	print(("charge %d  pièces %d, triangles %d, particules %d, déplacées par image %d, rayons %d"):format(k, RECORDS.pieces[k] or 0, RECORDS.triangles[k] or 0, RECORDS.particules[k] or 0, RECORDS.bulk[k] or 0, RECORDS.rayons[k] or 0))
end
print(("adversaire caché par la coquille : %.3f s au pire"):format(RECORDS.cache or 0))
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
