-- toutes les situations demandées ; le tueur est au sud (+Z), il regarde vers -Z
local V = Vector3.new
local function boite(nom, a, b) return { a, b, nom } end
local SOL = boite("sol", V(-60, -4, -60), V(60, 0, 60))
local function mur(nom, x0, z0, x1, z1, h) return boite(nom, V(x0, 0, z0), V(x1, h or 14, z1)) end
local FOND = function(d, h) return mur("mur du fond", -30, -d - 6, 30, -d, h) end
local GAUCHE = function(d, h) return mur("mur de gauche", -d - 6, -30, -d, 30, h) end
local DROITE = function(d, h) return mur("mur de droite", d, -30, d + 6, 30, h) end
local PLAFOND = function(h) return boite("plafond", V(-60, h, -60), V(60, h + 6, 60)) end
local T = { 0, .15, .30, .333, .367, .40, .433, .467, .50, .533, .567, .60, .65, .70, .75, .80, .85, .90, .95, .983, 1.0, 1.05, 1.10, 1.167, 1.20, 1.30, 1.35, 1.45, 1.55 }
local ok, nEssais, nBons = true, 0, 0
local function essai(o)
	local x, err = pcall(JOUER, o)
	if not x then print(("%-28s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
	nEssais, nBons = nEssais + 1, nBons + ((x and err) and 1 or 0)
end
-- le chemin de secours : une panne en pleine préparation (l'erreur remonte, rien ne reste)
do
	local dossier, corps = Instance.new("Folder"), VICTIME({ lacet = math.pi })
	dossier.Parent = workspace
	BOITES = { SOL }
	local mod = require(game:GetService("ReplicatedStorage").FinisherBigCatch)
	print("éclat à " .. mod.eclat(1) .. " s ; version spéciale : " .. tostring(mod.SERIE_SPECIAL))
	PANNE = 40 -- (le 40e rayon échoue)
	local x = pcall(mod.demarrer, corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	PANNE = nil
	print("panne en préparation : erreur " .. (x and "!!! avalée" or "remontée") .. ", dossiers restants : " .. #dossier:GetChildren())
	ok = ok and not x and #dossier:GetChildren() == 0
	corps:Destroy() dossier:Destroy()
end
essai({ nom = "plein air", boites = { SOL }, victime = { lacet = math.pi }, photos = T, fichier = TMP .. "/plein_air.json" })
local fluide = {}
for i = 0, 48 do fluide[i + 1] = i / 30 end
essai({ nom = "plein air, 30 images/s", boites = { SOL }, victime = { lacet = math.pi }, pas = 1 / 30, photos = fluide, fichier = TMP .. "/film.json" })
essai({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 }, photos = T, fichier = TMP .. "/dos.json" })
essai({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 }, photos = T, fichier = TMP .. "/profil.json" })
essai({ nom = "tuée en glissade", boites = { SOL }, victime = { lacet = 2.6, glisse = true }, photos = T, fichier = TMP .. "/glissade.json" })
essai({ nom = "grand chapeau", boites = { SOL }, victime = { lacet = math.pi, chapeau = true } })
essai({ nom = "mur du fond à 3", boites = { SOL, FOND(3) }, victime = { lacet = math.pi } })
essai({ nom = "mur du fond à 1,2", boites = { SOL, FOND(1.2) }, victime = { lacet = math.pi }, photos = T, fichier = TMP .. "/mur.json" })
essai({ nom = "mur du fond à 1,2, de profil", boites = { SOL, FOND(1.2) }, victime = { lacet = 1.6 } })
essai({ nom = "coin (fond et droite à 1,5)", boites = { SOL, FOND(1.5), DROITE(1.5) }, victime = { lacet = math.pi } })
essai({ nom = "couloir large de 4", boites = { SOL, GAUCHE(2), DROITE(2) }, victime = { lacet = math.pi } })
essai({ nom = "couloir large de 3", boites = { SOL, GAUCHE(1.5), DROITE(1.5) }, victime = { lacet = math.pi } })
essai({ nom = "trois côtés bouchés, 1,3", boites = { SOL, FOND(1.3), GAUCHE(1.8), DROITE(1.8) }, victime = { lacet = math.pi } })
for _, h in ipairs({ 5.6, 6, 6.5, 7, 8, 10, 14, 20, 28 }) do
	essai({ nom = "plafond à " .. h, boites = { SOL, PLAFOND(h) }, victime = { lacet = math.pi }, photos = (h == 7 or h == 14) and T or nil, fichier = h == 7 and TMP .. "/plafond.json" or h == 14 and TMP .. "/plafond14.json" or nil })
	essai({ nom = "plafond à " .. h .. ", 20 images/s", boites = { SOL, PLAFOND(h) }, victime = { lacet = math.pi }, pas = 1 / 20 })
end
essai({ nom = "plafond à 7, grand chapeau", boites = { SOL, PLAFOND(7) }, victime = { lacet = math.pi, chapeau = true } })
essai({ nom = "plafond à 5,5, glissade", boites = { SOL, PLAFOND(5.5) }, victime = { lacet = math.pi, glisse = true } })
essai({ nom = "sous le bord d'un toit", boites = { SOL, boite("plafond (toit)", V(.6, 9, -30), V(30, 10, 30)) }, victime = { lacet = math.pi } })
essai({ nom = "toit derrière elle", boites = { SOL, boite("plafond (toit)", V(-30, 11, -30), V(30, 12, -1)) }, victime = { lacet = math.pi } })
essai({ nom = "mur et plafond à 9", boites = { SOL, FOND(1.2), PLAFOND(9) }, victime = { lacet = math.pi } })
essai({ nom = "en l'air (8 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 8, 0) }, tueur = V(0, 6, 5), photos = T, fichier = TMP .. "/en_l_air.json" })
essai({ nom = "au-dessus du vide", boites = {}, victime = { lacet = math.pi } })
essai({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) }, victime = { lacet = math.pi } })
essai({ nom = "tueur collé (2 studs)", boites = { SOL }, victime = { lacet = math.pi }, tueur = V(0, 3, 2), photos = T, fichier = TMP .. "/colle.json" })
essai({ nom = "tueur juste au-dessus", boites = { SOL }, victime = { lacet = math.pi }, tueur = V(0, 9, 0) })
essai({ nom = "caméra dans l'axe", boites = { SOL }, victime = { lacet = math.pi }, camera = V(0, 20, 0.01) })
for i = 1, 400 do -- murs, plafond, tueur et victime au hasard (toujours la même suite)
	local b = { SOL }
	if math.random() < .6 then b[#b + 1] = FOND(1.3 + math.random() * 6, 6 + math.random() * 30) end
	if math.random() < .5 then b[#b + 1] = GAUCHE(1.7 + math.random() * 5, 6 + math.random() * 30) end
	if math.random() < .5 then b[#b + 1] = DROITE(1.7 + math.random() * 5, 6 + math.random() * 30) end
	if math.random() < .5 then b[#b + 1] = PLAFOND(5.8 + math.random() ^ 2 * 30) end
	essai({ nom = "hasard " .. i, boites = b, victime = { lacet = math.random() * 6.28, glisse = math.random() < .15 }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 4), pas = 1 / (15 + math.random() * 45), charge = math.floor(math.random() * 5) })
end
for i = 0, 5 do essai({ nom = "charge " .. i, boites = { SOL }, victime = { lacet = math.pi }, charge = i }) end
essai({ nom = "vu de 200 studs", boites = { SOL }, victime = { lacet = math.pi }, camera = V(0, 5, 200) })
essai({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
essai({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
essai({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
essai({ nom = "téléphone, 12 images/s", boites = { SOL, FOND(5) }, victime = { lacet = math.pi }, pas = 1 / 12 })
for _, t in ipairs({ .1, .4, .55, .7, .9, 1.05, 1.3 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, victime = { lacet = math.pi }, coupe = t }) end
print(("\n%d situations sur %d sans faute. %s"):format(nBons, nEssais, ok and "TOUT EST BON" or "!!! À CORRIGER"))
