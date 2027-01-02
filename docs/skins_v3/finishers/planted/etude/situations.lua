-- toutes les situations demandées ; le tueur est au sud (+Z), à 14 studs, il regarde vers -Z
local V = Vector3.new
BANC = QUI == "planted" and {
	module = N_MODULE, eclat = .40, coins = { Lame = .62, Biseau = .62, Garde = .6, Manche = .7, Boulons = .7, Fantome = .6, Dalle = .7, Caillou = .5, Fissure = .6, Ombre = .65, Copeau = .5 },
	enterre = { Lame = true, Biseau = true, Garde = true, Manche = true, Boulons = true, Fantome = true, Dalle = true, Caillou = true },
	dire = function(f) return ("couteau x %.2f, chute %.1f, enfoncé de %.2f, elle monte de %.1f%s"):format(f.k, f.chute, f.enterre, f.saut, f.roue == 1 and " et fait la roue" or "") end,
} or {
	module = N_MODULE, eclat = .70, coins = { Quart = .7, Boucle = .7, Noeud = .7, Bout = .6 }, enterre = {},
	dire = function(f) return ("corde x %.2f, elle monte de %.1f"):format(f.k, f.leve) end,
}
local function boite(nom, a, b) return { a, b, nom } end
local SOL = boite("sol", V(-60, -4, -60), V(60, 0, 60))
local function mur(nom, x0, z0, x1, z1, h) return boite(nom, V(x0, 0, z0), V(x1, h or 14, z1)) end
local FOND = function(d) return mur("mur du fond", -30, -d - 6, 30, -d) end
local GAUCHE = function(d) return mur("mur de gauche", -d - 6, -30, -d, 30) end
local DROITE = function(d) return mur("mur de droite", d, -30, d + 6, 30) end
local PLAFOND = function(h) return boite("plafond", V(-60, h, -60), V(60, h + 6, 60)) end
local ok, nb = true, 0
local face = { lacet = math.pi }
local PHOTOS = {}
do
	local fin = require(game:GetService("ReplicatedStorage")[N_MODULE]).NORMAL.FIN
	for i = 0, math.floor(fin * 60) do PHOTOS[i + 1] = i / 60 end
end
local function essai(o)
	o.victime = o.victime or face
	if o.fichier then
		o.fichier, o.photos = TMP .. "/" .. QUI .. "_" .. o.fichier .. ".json", PHOTOS
	elseif COURT ~= "" then return end
	local x, err = pcall(JOUER, o)
	nb = nb + 1
	if not x then print(("%-34s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
if COURT == "" then -- les chemins de secours : modèle absent, incomplet, panne
	local RS = game:GetService("ReplicatedStorage")
	local effets = RS:FindFirstChild(N_EFFETS)
	local dossier, corps = Instance.new("Folder"), VICTIME(face)
	dossier.Parent = workspace
	BOITES = { SOL }
	effets.Name = "Absent"
	RS:FindFirstChild(N_MODULE):Destroy()
	MODULE(N_MODULE, S_MODULE)
	local mod = require(RS[N_MODULE])
	local function lance(serie) return mod.demarrer(corps, V(0, 3, 0), V(0, 3, 14), serie, dossier, 0) end
	local function dit(quoi, bon) print(quoi .. (bon and " : bon" or " : !!! MAUVAIS")) ok = ok and bon end
	dit("modèle absent, nil sans erreur", lance(1) == nil and mod.eclat(1) == BANC.eclat and mod.eclat(5) == BANC.eclat)
	effets.Name = N_EFFETS
	local p = effets:GetChildren()[5]
	local nom = p.Name
	p.Name = "PasEncore"
	dit("modèle incomplet, nil sans erreur", lance(1) == nil)
	p.Name = nom
	for _, n in ipairs({ 2, 4, 9 }) do
		PANNE = n
		local x = pcall(lance, 1)
		PANNE = nil
		dit("panne au départ (" .. n .. ") : l'erreur remonte, rien ne reste", x or #dossier:GetChildren() == 0)
		dossier:Destroy() dossier = Instance.new("Folder") dossier.Parent = workspace
	end
	corps:Destroy() dossier:Destroy()
	RS:FindFirstChild(N_MODULE):Destroy()
	MODULE(N_MODULE, S_MODULE)
end
essai({ nom = "plein air, 14 studs", boites = { SOL }, victime = { lacet = math.pi, habits = true }, fichier = "plein_air" })
essai({ nom = "tueur à 6 studs", boites = { SOL }, tueur = V(0, 3, 6), fichier = "six_studs" })
essai({ nom = "tueur à 2 studs", boites = { SOL }, tueur = V(0, 3, 2.2), fichier = "deux_studs" })
essai({ nom = "vu à 40 studs", boites = { SOL }, camera = V(9, 6.5, 39), fichier = "vu_de_loin" })
essai({ nom = "vu de côté", boites = { SOL }, camera = V(14, 6, 9), fichier = "vu_de_cote" })
essai({ nom = "de dos", boites = { SOL }, victime = { lacet = .3 }, fichier = "de_dos" })
essai({ nom = "mur à droite à 1,5", boites = { SOL, DROITE(1.5) }, fichier = "mur_droite" })
essai({ nom = "couloir large de 5", boites = { SOL, GAUCHE(2.5), DROITE(2.5) }, fichier = "couloir" })
essai({ nom = "plafond à 6,5", boites = { SOL, PLAFOND(6.5) }, fichier = "plafond" })
essai({ nom = "mur du fond à 1,5", boites = { SOL, FOND(1.5) }, fichier = "mur_fond" })
essai({ nom = "en l'air (6 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 6, 0) }, fichier = "en_l_air" })
essai({ nom = "en pleine glissade", boites = { SOL }, victime = { lacet = math.pi, glisse = true }, fichier = "glissade" })
essai({ nom = "adversaire derrière", boites = { SOL }, adversaire = function(t) return V(-7 + 6 * t, 3, -12) end, fichier = "adversaire" })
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
essai({ nom = "adversaire immobile derrière", boites = { SOL }, adversaire = function() return V(.4, 3, -9) end })
essai({ nom = "adversaire tout près, derrière", boites = { SOL }, adversaire = function(t) return V(5 - 5 * t, 3, -3.2) end })
essai({ nom = "adversaire derrière un mur", boites = { SOL, FOND(6) }, adversaire = function() return V(1, 3, -16) end, trahit = true })
essai({ nom = "mort prédite : la victime court", boites = { SOL }, adversaire = function(t) return V(.2, 3, -.4 - 16 * math.min(t, .4)) end, invisible = true })
if COURT == "" then
	local x, err = pcall(RAFALE)
	if not x then ok = false print("RAFALE : " .. tostring(err)) end
	for _, t in ipairs({ .01, .03, .05, .1, .3, .41, .5, .6, .7, 1.0, 1.2, 1.5 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, coupe = t, muet = true }) end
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
	RS:FindFirstChild(N_EFFETS):Destroy()
	MODELE(true)
	RS:FindFirstChild(N_MODULE):Destroy()
	MODULE(N_MODULE, S_MODULE)
	essai({ nom = "maillages tournés", boites = { SOL, DROITE(5) } })
	for i = 0, 3 do
		local c = "charge" .. i
		print(("%s%s  pièces %d, triangles %d, rubans %d, étincelles %d, déplacées par image %d, rayons et blocs au départ %d"):format(c, i == 3 and "+" or " ", RECORDS["pieces" .. c] or 0, RECORDS["triangles" .. c] or 0, RECORDS["rubans" .. c] or 0, RECORDS["particules" .. c] or 0, RECORDS["bulk" .. c] or 0, RECORDS["rayons" .. c] or 0))
	end
	print(("adversaire caché à plus de la moitié : %.3f s au pire ; pas la place %d fois ; échelle la plus petite x %.2f ; tailles changées au plus %d"):format(RECORDS.cache, RECORDS.bouches or 0, RECORDS.kMin or 0, RECORDS.tailles))
end
print(nb .. " situations. " .. (ok and "TOUT EST BON" or "!!! À CORRIGER"))
