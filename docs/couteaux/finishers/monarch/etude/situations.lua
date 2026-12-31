-- toutes les situations demandées ; le tueur est au sud (+Z), il regarde vers -Z
local V = Vector3.new
local function boite(nom, a, b) return { a, b, nom } end
local SOL = boite("sol", V(-60, -4, -60), V(60, 0, 60))
local function mur(nom, x0, z0, x1, z1, h) return boite(nom, V(x0, 0, z0), V(x1, h or 14, z1)) end
local FOND = function(d) return mur("mur du fond", -30, -d - 6, 30, -d) end
local GAUCHE = function(d) return mur("mur de gauche", -d - 6, -30, -d, 30) end
local DROITE = function(d) return mur("mur de droite", d, -30, d + 6, 30) end
local PLAFOND = function(h) return boite("plafond", V(-60, h, -60), V(60, h + 6, 60)) end
local T = { 0, .15, .30, .50, .60, .70, .82, .95, 1.15, 1.35, 1.45, 1.50, 1.533, 1.567, 1.60, 1.65, 1.70, 1.75, 1.80, 1.85, 1.90, 1.95, 2.05, 2.20, 2.35, 2.60 }
local ok = true
local function essai(o)
	local x, err = pcall(JOUER, o)
	if not x then print(("%-28s ERREUR : %s"):format(o.nom, tostring(err))) end
	ok = ok and x and err
end
-- les deux chemins de secours : le modèle d'effets absent (nil, sans erreur), puis une panne en pleine préparation (l'erreur remonte, rien ne reste)
do
	local RS = game:GetService("ReplicatedStorage")
	local effets = RS:FindFirstChild("MonarchEffets")
	local dossier, corps = Instance.new("Folder"), VICTIME({ lacet = math.pi })
	dossier.Parent = workspace
	BOITES = { SOL }
	effets.Name = "Absent"
	local mod = require(RS.FinisherMonarch)
	local r = mod.demarrer(corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	print("modèle absent : " .. (r == nil and "nil, sans erreur" or "!!!") .. " ; éclat à " .. mod.eclat(1) .. " s")
	effets.Name = "MonarchEffets"
	PANNE = 40 -- (le 40e rayon échoue)
	local x, err = pcall(mod.demarrer, corps, V(0, 3, 0), V(0, 3, 5), 1, dossier, 0)
	PANNE = nil
	print("panne en préparation : erreur " .. (x and "!!! avalée" or "remontée") .. ", dossiers restants : " .. #dossier:GetChildren())
	ok = ok and r == nil and not x and #dossier:GetChildren() == 0
	corps:Destroy() dossier:Destroy()
end
essai({ nom = "plein air", boites = { SOL }, victime = { lacet = math.pi }, photos = T, fichier = TMP .. "/plein_air.json" })
local fluide = {}
for i = 0, 78 do fluide[i + 1] = i / 30 end
essai({ nom = "plein air, 30 images/s", boites = { SOL }, victime = { lacet = math.pi }, pas = 1 / 30, photos = fluide, fichier = TMP .. "/film.json" })
essai({ nom = "de dos", boites = { SOL }, victime = { lacet = 0 } })
essai({ nom = "de profil", boites = { SOL }, victime = { lacet = 1.6 } })
essai({ nom = "mur du fond à 3", boites = { SOL, FOND(3) }, victime = { lacet = math.pi }, photos = T, fichier = TMP .. "/mur.json" })
essai({ nom = "mur du fond à 1,2", boites = { SOL, FOND(1.2) }, victime = { lacet = math.pi } })
essai({ nom = "mur du fond à 7", boites = { SOL, FOND(7) }, victime = { lacet = math.pi } })
essai({ nom = "fond et droite (coin)", boites = { SOL, FOND(2), DROITE(2) }, victime = { lacet = math.pi } })
essai({ nom = "couloir large de 4", boites = { SOL, GAUCHE(2), DROITE(2) }, victime = { lacet = math.pi } })
essai({ nom = "trois côtés bouchés, 2,5", boites = { SOL, FOND(2.5), GAUCHE(2.5), DROITE(2.5) }, victime = { lacet = math.pi }, photos = T, fichier = TMP .. "/coin.json" })
essai({ nom = "trois côtés bouchés, 2", boites = { SOL, FOND(1.3), GAUCHE(2), DROITE(2) }, victime = { lacet = math.pi } })
essai({ nom = "plafond à 6", boites = { SOL, PLAFOND(6) }, victime = { lacet = math.pi }, photos = T, fichier = TMP .. "/plafond.json" })
essai({ nom = "plafond à 7,5", boites = { SOL, PLAFOND(7.5) }, victime = { lacet = math.pi } })
essai({ nom = "plafond à 10", boites = { SOL, PLAFOND(10) }, victime = { lacet = math.pi } })
essai({ nom = "en l'air (8 studs)", boites = { SOL }, victime = { lacet = math.pi, pos = V(0, 8, 0) }, photos = T, fichier = TMP .. "/en_l_air.json" })
essai({ nom = "au-dessus du vide", boites = {}, victime = { lacet = math.pi } })
essai({ nom = "étage vide dessous", boites = { boite("plancher", V(-60, -1, -60), V(60, 0, 60)), boite("sol du bas", V(-60, -20, -60), V(60, -14, 60)) }, victime = { lacet = math.pi } })
essai({ nom = "tueur collé (2 studs)", boites = { SOL }, victime = { lacet = math.pi }, tueur = V(0, 3, 2) })
essai({ nom = "tueur juste au-dessus", boites = { SOL }, victime = { lacet = math.pi }, tueur = V(0, 9, 0) })
essai({ nom = "de travers", boites = { SOL, FOND(4) }, victime = { lacet = 2.2 }, tueur = V(3.5, 3, 4) })
for i = 1, 300 do -- murs, plafond, tueur et victime au hasard (toujours la même suite)
	local a = math.random() * 6.28
	local b, h = { SOL }, 1.7 + math.random() * 8
	if math.random() < .6 then b[#b + 1] = FOND(h) end
	if math.random() < .5 then b[#b + 1] = GAUCHE(2 + math.random() * 6) end
	if math.random() < .5 then b[#b + 1] = DROITE(2 + math.random() * 6) end
	if math.random() < .4 then b[#b + 1] = PLAFOND(6 + math.random() * 5) end
	essai({ nom = "hasard " .. i, boites = b, victime = { lacet = a }, tueur = V((math.random() - .5) * 3, 3, 2 + math.random() * 4), pas = 1 / (15 + math.random() * 45) })
end
for i = 0, 5 do essai({ nom = "charge " .. i, boites = { SOL }, victime = { lacet = math.pi }, charge = i }) end
essai({ nom = "vu de 200 studs", boites = { SOL }, victime = { lacet = math.pi }, camera = V(0, 5, 200) })
essai({ nom = "sans tête", boites = { SOL }, victime = { lacet = math.pi, sansTete = true } })
essai({ nom = "sans repères R15", boites = { SOL }, victime = { lacet = math.pi, sansReperes = true } })
essai({ nom = "cheveux sans soudure", boites = { SOL }, victime = { lacet = math.pi, sansSoudure = true } })
essai({ nom = "téléphone, 12 images/s", boites = { SOL, FOND(5) }, victime = { lacet = math.pi }, pas = 1 / 12 })
for _, t in ipairs({ .1, .7, 1.2, 1.6, 1.9, 2.2 }) do essai({ nom = "kill refusé à " .. t, boites = { SOL }, victime = { lacet = math.pi }, coupe = t }) end
print(ok and "\nTOUT EST BON" or "\n!!! À CORRIGER")
