-- INSTALLEUR DU LOBBY v2 (généré par blender/lobby/monde_v2/lobby_installer_gen.py) : Studio, mode Edit
-- Même DA que GRIDLOCK / VERTEX : mêmes images (IDs de GRIDLOCK), familles en plus = mêmes images teintées.
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Lobby_v2")
assert(src, "insérer d'abord le modèle Map_Lobby_v2.fbx dans ServerStorage sous le nom Map_Lobby_v2")
local TEX = {
	sol = "rbxassetid://137837774134668",
	mur = "rbxassetid://111471146470267",
	bleu = "rbxassetid://109731399312651",
	orange = "rbxassetid://105414216855619",
	blanc = "rbxassetid://111471146470267",
	violet = "rbxassetid://109731399312651",
	["or"] = "rbxassetid://105414216855619",
	vert = "rbxassetid://109731399312651",
	rose = "rbxassetid://105414216855619",
	cyan = "rbxassetid://109731399312651",
	rouge = "rbxassetid://105414216855619",
	gris = "rbxassetid://111471146470267",
	caisse = "rbxassetid://92499916364706",
}
-- relief (normal map OpenGL) : seulement les caisses en bois
local RELIEF = { caisse = "rbxassetid://123589441375235" }
-- teinte de chaque famille (SurfaceAppearance.Color) : celles de GRIDLOCK pour sol / mur / bleu / orange / caisse
local TEINTE = {
	sol = Color3.fromRGB(165, 190, 255),
	mur = Color3.fromRGB(156, 180, 255),
	bleu = Color3.fromRGB(62, 130, 255),
	orange = Color3.fromRGB(255, 121, 38),
	blanc = Color3.fromRGB(236, 240, 255),
	violet = Color3.fromRGB(120, 64, 240),
	["or"] = Color3.fromRGB(255, 188, 40),
	vert = Color3.fromRGB(40, 200, 100),
	rose = Color3.fromRGB(255, 80, 165),
	cyan = Color3.fromRGB(25, 195, 235),
	rouge = Color3.fromRGB(235, 45, 65),
	gris = Color3.fromRGB(130, 142, 175),
	caisse = Color3.fromRGB(255, 255, 255),
	neon = Color3.fromRGB(255, 255, 255),
}
-- couleur des pièces de collision (éclats d'impact) : celle qu'on voit à l'écran
local COULEUR_COL = { caisse = Color3.fromRGB(248, 124, 40) }
-- néons (Material Neon) : couleur selon la zone (nom « Neon_<zone> »)
local NEON = { Jouer = Color3.fromRGB(255, 168, 70), Classe = Color3.fromRGB(178, 112, 255), Grille = Color3.fromRGB(200, 150, 255), Passe = Color3.fromRGB(255, 110, 50) }
local FAM = { Sol = "sol", Mur = "mur", Bleu = "bleu", Orange = "orange", Caisse = "caisse", Blanc = "blanc",
	Violet = "violet", Or = "or", Vert = "vert", Rose = "rose", Cyan = "cyan", Rouge = "rouge", Gris = "gris" }

for _, d in src:GetDescendants() do
	if d:IsA("PackageLink") then d:Destroy() end
end
-- l'insertion peut poser le modèle tourné : on le remet droit, origine en (0, 0, 0), grâce aux marqueurs
-- (Blender X -> Roblox X, Blender Z -> haut, Blender Y -> Roblox -Z)
do
	local function pos(n) return src:FindFirstChild(n, true).Position end
	local o = pos("Marqueur_Origine")
	local F = CFrame.fromMatrix(o, (pos("Marqueur_X") - o).Unit, (pos("Marqueur_Z") - o).Unit, -(pos("Marqueur_Y") - o).Unit)
	src.WorldPivot = F
	src:PivotTo(CFrame.new())
end
-- vérifier l'axe (Blender (x, y, z) -> Roblox (x, z, -y)) et l'échelle (100 studs), puis supprimer ces 4 marqueurs
local mk = {}
for _, n in { "Marqueur_Origine", "Marqueur_X", "Marqueur_Y", "Marqueur_Z" } do
	local p = src:FindFirstChild(n, true)
	assert(p, n .. " manquant")
	mk[n] = p.Position
end
local O = mk.Marqueur_Origine
local ax, ay, az = mk.Marqueur_X - O, mk.Marqueur_Y - O, mk.Marqueur_Z - O
local rapport = string.format("X->%s  Y->%s  Z->%s", tostring(ax), tostring(ay), tostring(az))
assert((ax - Vector3.new(100, 0, 0)).Magnitude < 0.5 and (ay - Vector3.new(0, 0, -100)).Magnitude < 0.5
	and (az - Vector3.new(0, 50, 0)).Magnitude < 0.5, "axes/échelle inattendus : " .. rapport)
assert(O.Magnitude < 0.05, "origine mal placée : " .. tostring(O))
for _, n in { "Marqueur_Origine", "Marqueur_X", "Marqueur_Y", "Marqueur_Z" } do
	src:FindFirstChild(n, true):Destroy()
end

-- panneaux : couleur, centre du panneau visible (repère du lobby), texte provisoire (indication pour le pilote)
local PAN = {
	["Enseigne_Jouer"] = {{255,121,38}, {0,20.7,-42.8}, "PLAY"},
	["Enseigne_Titre"] = {{255,202,24}, {0,28.4,-42.8}, "SIXSHOT REVOLVERS"},
	["Enseigne_Classe"] = {{120,64,240}, {31.689,15.85,-35.808}, "RANKED"},
	["Enseigne_Passe"] = {{25,195,235}, {45.461,15.9,-14.771}, "BATTLE PASS"},
	["Enseigne_Boutique"] = {{255,80,165}, {46.705,15.6,10.263}, "SHOP"},
	["Enseigne_Reglages"] = {{130,142,175}, {37.18,14.2,30.054}, "SETTINGS"},
	["Enseigne_Classements"] = {{255,188,40}, {0,22.4,49.4}, "LEADERBOARDS"},
	["Enseigne_Recompenses"] = {{235,45,65}, {-37.18,14.3,30.054}, "DAILY REWARDS"},
	["Enseigne_Inventaire"] = {{62,130,255}, {-45.896,14.4,13.504}, "INVENTORY"},
	["Enseigne_Caisses"] = {{255,202,24}, {-47.666,14.6,-14.645}, "CRATES"},
	["Tableau_Passe"] = {{24,30,52}, {45.461,7.6,-14.771}, "BATTLE PASS TIERS"},
	["Tableau_Classe"] = {{24,30,52}, {22.441,9.4,42.205}, "TOP RANK"},
	["Tableau_Kills"] = {{24,30,52}, {11.564,9.4,46.38}, "TOP KILLS"},
	["Tableau_Serie"] = {{24,30,52}, {0,9.4,47.8}, "TOP STREAK"},
	["Tableau_Victoires"] = {{24,30,52}, {-11.564,9.4,46.38}, "TOP WINS"},
	["Tableau_SuiteVictoires"] = {{24,30,52}, {-22.441,9.4,42.205}, "TOP WIN STREAK"},
	["Ecran_Noel"] = {{24,30,52}, {-37.435,27.494,-36.15}, "CHRISTMAS CRATE\nHOLLYQUILL BUNDLE"},
	["Ecran_Classe"] = {{24,30,52}, {33.158,27.494,-37.477}, "RANKED\nOPENS IN 10 DAYS"},
	["Ecran_Passe"] = {{24,30,52}, {48.102,27.494,-13.793}, "PREMIUM PASS\nWYRMFIRE"},
}
-- marqueurs : { nom, centre de la Part, taille, regard (LookVector) ou false, rotY (degrés) ou false, attributs }
local MARQ = {
	{"Marqueur_Zone_Jouer",{0,0,-43},{1,1,1},{0,0,-1},false,{}},
	{"Portail_Jouer",{0,4,-44.5},{15,8,3},{0,0,-1},false,{}},
	{"Marqueur_Zone_Classe",{29.632,0,-33.357},{1,1,1},{0.6428,0,-0.766},false,{}},
	{"Portail_Classe",{33.264,4,-37.685},{9,8,3},{0.6428,0,-0.766},false,{}},
	{"Socle_Wyrmfire",{38.042,5.4,-12.361},{1,1,1},{-0.9511,0,0.309},false,{}},
	{"Marqueur_Zone_Passe",{33.287,0,-10.816},{1,1,1},{0.9511,0,-0.309},false,{}},
	{"Marqueur_Zone_Boutique",{42.047,0,9.101},{1,1,1},{0.9703,0,0.2419},false,{}},
	{"Marqueur_Zone_Reglages",{33.196,0,26.712},{1,1,1},{0.766,0,0.6428},false,{}},
	{"Marqueur_Zone_Classements",{0,0,39},{1,1,1},{0,0,1},false,{}},
	{"Marqueur_Zone_Recompenses",{-32.584,0,26.198},{1,1,1},{-0.766,0,0.6428},false,{}},
	{"Marqueur_Zone_Inventaire",{-34.253,0,10.601},{1,1,1},{-0.9703,0,0.2419},false,{}},
	{"Socle_Caisse_Starter",{-38.457,3.2,1.814},{1,1,1},{0.9989,0,-0.0471},false,{Caisse = "Starter"}},
	{"Socle_Caisse_Outlaw",{-37.436,3.2,-8.988},{1,1,1},{0.9724,0,0.2334},false,{Caisse = "Outlaw"}},
	{"Socle_Caisse_Bounty",{-24.489,3.2,-29.708},{1,1,1},{0.6361,0,0.7716},false,{Caisse = "Bounty"}},
	{"Socle_Caisse_Vault",{-15.229,3.2,-35.36},{1,1,1},{0.3955,0,0.9184},false,{Caisse = "Vault"}},
	{"Socle_Caisse_Noel",{-29.682,3.8,-18.547},{1,1,1},{0.848,0,0.5299},false,{Caisse = "Noel"}},
	{"Deco_Caisse_1",{-48.055,1.65,-7.583},{4.5,3.3,3.6},{0.9397,0,0.342},250,{Type = "Starter", Echelle = 1, Pile = 1, Niveau = 0}},
	{"Deco_Caisse_2",{-47.67,4.95,-7.762},{4.5,3.3,3.6},{0.9744,0,0.225},257,{Type = "Outlaw", Echelle = 1, Pile = 1, Niveau = 1}},
	{"Deco_Caisse_3",{-27.067,1.65,-40.711},{4.5,3.3,3.6},{0.7193,0,0.6947},226,{Type = "Bounty", Echelle = 1, Pile = 2, Niveau = 0}},
	{"Deco_Caisse_4",{-27.059,4.95,-40.286},{4.5,3.3,3.6},{0.7986,0,0.6018},233,{Type = "Starter", Echelle = 1, Pile = 2, Niveau = 1}},
	{"Deco_Caisse_5",{53.472,8.61,10.61},{1.8,1.32,1.44},{-0.9703,0,-0.2419},76,{Type = "Vault", Echelle = 0.4, Pile = 3, Niveau = 0}},
	{"Deco_Caisse_6",{52.843,8.61,13.133},{1.8,1.32,1.44},{-0.9703,0,-0.2419},76,{Type = "Bounty", Echelle = 0.4, Pile = 3, Niveau = 0}},
	{"Marqueur_Zone_Caisses",{-22.049,0,-13.778},{1,1,1},{-0.848,0,-0.5299},false,{}},
	{"Marqueur_Spawn_1",{0,1,-7.6},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_2",{6.582,1,-3.8},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_3",{6.582,1,3.8},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_4",{0,1,7.6},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_5",{-6.582,1,3.8},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_6",{-6.582,1,-3.8},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_7",{5.75,1,-9.959},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_8",{11.5,1,0},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_9",{5.75,1,9.959},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_10",{-5.75,1,9.959},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_11",{-11.5,1,0},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_12",{-5.75,1,-9.959},{2,1,2},{0,0,-1},false,{}},
	{"Enseigne_Jouer",{0,20.7,-42.35},{16,4.4,0.2},{0,0,1},false,{}},
	{"Enseigne_Titre",{0,28.4,-42.35},{28,6.6,0.2},{0,0,1},false,{}},
	{"Enseigne_Classe",{31.4,15.85,-35.464},{12,2.8,0.2},{-0.6428,0,0.766},false,{}},
	{"Tableau_Passe",{45.033,7.6,-14.632},{18,10,0.2},{-0.9511,0,0.309},false,{}},
	{"Enseigne_Passe",{45.033,15.9,-14.632},{14,3,0.2},{-0.9511,0,0.309},false,{}},
	{"Enseigne_Boutique",{46.268,15.6,10.154},{13,3,0.2},{-0.9703,0,-0.2419},false,{}},
	{"Enseigne_Reglages",{36.835,14.2,29.765},{10,2.6,0.2},{-0.766,0,-0.6428},false,{}},
	{"Tableau_Classe",{22.229,9.4,41.808},{10,16,0.2},{-0.4695,0,-0.8829},false,{}},
	{"Tableau_Kills",{11.455,9.4,45.944},{10,16,0.2},{-0.2419,0,-0.9703},false,{}},
	{"Tableau_Serie",{0,9.4,47.35},{10,16,0.2},{0,0,-1},false,{}},
	{"Tableau_Victoires",{-11.455,9.4,45.944},{10,16,0.2},{0.2419,0,-0.9703},false,{}},
	{"Tableau_SuiteVictoires",{-22.229,9.4,41.808},{10,16,0.2},{0.4695,0,-0.8829},false,{}},
	{"Enseigne_Classements",{0,22.4,48.95},{22,4.2,0.2},{0,0,-1},false,{}},
	{"Enseigne_Recompenses",{-36.835,14.3,29.765},{12,2.8,0.2},{0.766,0,-0.6428},false,{}},
	{"Enseigne_Inventaire",{-45.46,14.4,13.396},{13,3,0.2},{0.9703,0,-0.2419},false,{}},
	{"Enseigne_Caisses",{-47.243,14.6,-14.491},{13,3,0.2},{0.9397,0,0.342},false,{}},
	{"Ecran_Noel",{-37.012,27.369,-35.742},{20,11.25,0.2},{0.7036,-0.2079,0.6795},false,{}},
	{"Ecran_Classe",{32.77,27.369,-37.038},{20,11.25,0.2},{-0.6482,-0.2079,0.7326},false,{}},
	{"Ecran_Passe",{47.538,27.369,-13.631},{20,11.25,0.2},{-0.9403,-0.2079,0.2696},false,{}},
}
-- collisions : {"b", centre, taille, famille, zone} | {"o", centre, taille, rotY (degrés), famille, zone} (boîte
--              tournée autour du haut) | {"c", centre, hauteur, diamètre, famille, zone}
local COLS = {
	{"b",{-18.059,9.6,-47.75},{19.118,19.2,7.5},"mur","Enceinte"},
	{"b",{-2.39,9.6,-51.75},{50.455,19.2,0.5},"mur","Enceinte"},
	{"b",{0,17.35,-47.75},{17,3.7,7.5},"mur","Enceinte"},
	{"b",{15.669,9.6,-47.75},{14.338,19.2,7.5},"mur","Enceinte"},
	{"b",{-18.059,1.1,-44.075},{19.118,2.2,0.85},"mur","Enceinte"},
	{"b",{15.669,1.1,-44.075},{14.338,2.2,0.85},"mur","Enceinte"},
	{"o",{27.003,9.6,-43.918},{8.606,19.2,6},320,"mur","Enceinte"},
	{"o",{36.317,9.6,-41.324},{26.211,19.2,2},320,"mur","Enceinte"},
	{"o",{33.746,15.1,-38.26},{9,8.2,6},320,"mur","Enceinte"},
	{"o",{40.489,9.6,-32.601},{8.606,19.2,6},320,"mur","Enceinte"},
	{"o",{25.122,1.1,-41.677},{8.606,2.2,0.85},320,"mur","Enceinte"},
	{"o",{38.609,1.1,-30.361},{8.606,2.2,0.85},320,"mur","Enceinte"},
	{"o",{49.455,9.6,-16.069},{28.728,19.2,8},288,"mur","Enceinte"},
	{"o",{45.722,1.1,-14.856},{28.728,2.2,0.85},288,"mur","Enceinte"},
	{"o",{52.814,9.6,1.468},{6.023,19.2,7.2},256,"mur","Enceinte"},
	{"o",{54.273,9.6,12.15},{26.045,19.2,0.8},256,"mur","Enceinte"},
	{"o",{50.392,14.3,11.182},{14,9.8,7.2},256,"mur","Enceinte"},
	{"o",{47.97,9.6,20.896},{6.023,19.2,7.2},256,"mur","Enceinte"},
	{"o",{49.393,1.1,0.615},{6.023,2.2,0.85},256,"mur","Enceinte"},
	{"o",{44.549,1.1,20.043},{6.023,2.2,0.85},256,"mur","Enceinte"},
	{"o",{40.397,9.6,32.754},{21.612,19.2,8},230,"mur","Enceinte"},
	{"o",{37.39,1.1,30.231},{21.612,2.2,0.85},230,"mur","Enceinte"},
	{"o",{25.93,9.6,45.107},{16.424,19.2,8},208,"mur","Enceinte"},
	{"o",{24.087,1.1,41.641},{16.424,2.2,0.85},208,"mur","Enceinte"},
	{"o",{12.58,9.6,50.455},{12.987,19.2,8},194,"mur","Enceinte"},
	{"o",{11.63,1.1,46.647},{12.987,2.2,0.85},194,"mur","Enceinte"},
	{"b",{0,9.6,52},{12.987,19.2,8},"mur","Enceinte"},
	{"b",{0,1.1,48.075},{12.987,2.2,0.85},"mur","Enceinte"},
	{"o",{-12.58,9.6,50.455},{12.987,19.2,8},166,"mur","Enceinte"},
	{"o",{-11.63,1.1,46.647},{12.987,2.2,0.85},166,"mur","Enceinte"},
	{"o",{-25.93,9.6,45.107},{16.424,19.2,8},152,"mur","Enceinte"},
	{"o",{-24.087,1.1,41.641},{16.424,2.2,0.85},152,"mur","Enceinte"},
	{"o",{-40.397,9.6,32.754},{21.612,19.2,8},130,"mur","Enceinte"},
	{"o",{-37.39,1.1,30.231},{21.612,2.2,0.85},130,"mur","Enceinte"},
	{"o",{-47.566,9.6,22.517},{2.682,19.2,7.2},104,"mur","Enceinte"},
	{"o",{-54.816,9.6,9.972},{30.533,19.2,0.8},104,"mur","Enceinte"},
	{"o",{-49.583,14.6,14.424},{14,9.2,7.2},104,"mur","Enceinte"},
	{"o",{-52.952,9.6,0.912},{13.852,19.2,7.2},104,"mur","Enceinte"},
	{"o",{-44.145,1.1,21.664},{2.682,2.2,0.85},104,"mur","Enceinte"},
	{"o",{-49.532,1.1,0.059},{13.852,2.2,0.85},104,"mur","Enceinte"},
	{"o",{-50.928,9.6,-17.961},{23.538,19.2,8},70,"mur","Enceinte"},
	{"o",{-47.24,1.1,-16.618},{23.538,2.2,0.85},70,"mur","Enceinte"},
	{"o",{-38.061,9.6,-38.323},{24.711,19.2,8},46,"mur","Enceinte"},
	{"o",{-35.238,1.1,-35.596},{24.711,2.2,0.85},46,"mur","Enceinte"},
	{"o",{22.46,8.75,-44.611},{2,17.5,2.7},160,"bleu","Enceinte"},
	{"o",{41.936,8.75,-28.286},{2,17.5,2.7},124,"bleu","Enceinte"},
	{"o",{50.554,8.75,-1.765},{2,17.5,2.7},92,"bleu","Enceinte"},
	{"o",{44.472,8.75,22.66},{2,17.5,2.7},63,"bleu","Enceinte"},
	{"o",{31.182,8.75,38.506},{2,17.5,2.7},39,"bleu","Enceinte"},
	{"o",{-31.182,8.75,38.506},{2,17.5,2.7},321,"bleu","Enceinte"},
	{"o",{-44.472,8.75,22.66},{2,17.5,2.7},297,"bleu","Enceinte"},
	{"b",{-12,17,-47},{8,34,8},"bleu","Jouer"},
	{"b",{0,17,-55.5},{32,34,9},"bleu","Jouer"},
	{"b",{0,24.5,-47},{16,19,8},"bleu","Jouer"},
	{"b",{12,17,-47},{8,34,8},"bleu","Jouer"},
	{"b",{0,34.7,-51.5},{32.8,1.4,17.8},"orange","Jouer"},
	{"b",{-9.1,8.7,-43.2},{2.6,17.4,2},"orange","Jouer"},
	{"b",{0,16.1,-43.2},{15.6,2.6,2},"orange","Jouer"},
	{"b",{9.1,8.7,-43.2},{2.6,17.4,2},"orange","Jouer"},
	{"o",{26.512,6.9,-40.218},{1,13.8,0.7},320,"or","Classe"},
	{"o",{31.721,13.3,-35.847},{12.6,1,0.7},320,"or","Classe"},
	{"o",{36.93,6.9,-31.476},{1,13.8,0.7},320,"or","Classe"},
	{"o",{27.533,6.4,-39.1},{2,12.8,1.1},320,"violet","Classe"},
	{"o",{31.593,11.8,-35.693},{8.6,2,1.1},320,"violet","Classe"},
	{"o",{35.653,6.4,-32.287},{2,12.8,1.1},320,"violet","Classe"},
	{"c",{38.042,3.6,-12.361},7.2,5.6,"orange","Passe"},
	{"o",{48.543,5.4,2.888},{1.6,10.8,0.8},256,"rose","Boutique"},
	{"o",{46.705,10,10.263},{13.6,1.6,0.8},256,"rose","Boutique"},
	{"o",{44.866,5.4,17.637},{1.6,10.8,0.8},256,"rose","Boutique"},
	{"o",{47.287,1.7,10.408},{14.4,3.4,4.4},256,"rose","Boutique"},
	{"o",{47.19,3.65,10.384},{14.4,0.5,4.6},256,"blanc","Boutique"},
	{"o",{36.567,2.7,29.54},{3.2,5.4,2.4},230,"gris","Reglages"},
	{"o",{36.452,5.6,29.444},{3.6,0.4,2.7},230,"blanc","Reglages"},
	{"o",{-36.031,1.6,29.09},{9,3.2,3.8},130,"rouge","Recompenses"},
	{"o",{-35.954,3.45,29.026},{9,0.5,4},130,"blanc","Recompenses"},
	{"o",{-32.246,6.55,31.267},{0.8,5.7,0.8},130,"or","Recompenses"},
	{"o",{-37.517,6.55,24.985},{0.8,5.7,0.8},130,"or","Recompenses"},
	{"o",{-33,9.8,31.769},{2,0.8,5},130,"rouge","Recompenses"},
	{"o",{-34.286,9.8,30.237},{2,0.8,5},130,"blanc","Recompenses"},
	{"o",{-35.571,9.8,28.705},{2,0.8,5},130,"rouge","Recompenses"},
	{"o",{-36.857,9.8,27.172},{2,0.8,5},130,"blanc","Recompenses"},
	{"o",{-38.142,9.8,25.64},{2,0.8,5},130,"rouge","Recompenses"},
	{"o",{-44.058,5.7,20.879},{1.6,11.4,0.8},104,"bleu","Inventaire"},
	{"o",{-45.896,10.6,13.504},{13.6,1.6,0.8},104,"bleu","Inventaire"},
	{"o",{-47.735,5.7,6.13},{1.6,11.4,0.8},104,"bleu","Inventaire"},
	{"o",{-48.181,4.3,20.464},{1.8,8.6,7.2},104,"bleu","Inventaire"},
	{"o",{-51.18,4.3,8.432},{1.8,8.6,7.2},104,"bleu","Inventaire"},
	{"c",{-38.716,3.6,11.714},7.2,4.8,"cyan","Inventaire"},
	{"c",{-38.457,3.3,1.814},6.6,6.4,"vert","Caisses"},
	{"c",{-37.436,3.3,-8.988},6.6,6.4,"bleu","Caisses"},
	{"c",{-24.489,3.3,-29.708},6.6,6.4,"violet","Caisses"},
	{"c",{-15.229,3.3,-35.36},6.6,6.4,"orange","Caisses"},
	{"c",{-29.682,0.4,-18.547},0.8,9.2,"blanc","Noel"},
	{"c",{-29.682,4.75,-18.547},7.9,8,"rouge","Noel"},
	{"c",{-38.417,8.5,-24.005},17,12.8,"rouge","Noel"},
	{"c",{0,0.25,0},0.5,33.6,"blanc","Place"},
	{"c",{0,0.5,0},1,30,"blanc","Place"},
	{"b",{-0.561,-1,2},{117.565,2,108},"sol","Sol"},
	{"o",{31.705,5.5,-35.827},{9,11,1.85},320,"or","Grille"},
	{"o",{47.19,6.65,10.384},{14,5.5,4.6},256,"blanc","Boutique"},
	{"o",{-35.954,6.95,29.026},{9,6.5,4},130,"blanc","Recompenses"},
	{"o",{-48.08,3.3,-7.512},{5.85,6.6,4.9},70,"caisse","Caisses"},
	{"o",{-27.014,3.3,-40.765},{5.85,6.6,4.9},46,"caisse","Caisses"},
}

local map = Instance.new("Model")
map.Name = "MapLobby_v2"
local visuel = Instance.new("Folder"); visuel.Name = "Visuel"; visuel.Parent = map
local col = Instance.new("Folder"); col.Name = "Collisions"; col.Parent = map
local marq = Instance.new("Folder"); marq.Name = "Marqueurs"; marq.Parent = map

local parNom = {}
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		assert(not parNom[p.Name], "nom en double dans le FBX : " .. p.Name)
		parNom[p.Name] = p
	end
end

-- 1) marqueurs : on vérifie le cube du FBX (ou le panneau du même nom), puis Part propre aux conventions du pilote
local ecartMax, nm = 0, 0
for _, m in MARQ do
	local nom, c, s, regard, rotY, attrs = m[1], Vector3.new(table.unpack(m[2])), m[3], m[4], m[5], m[6]
	local cube = parNom[nom]
	assert(cube, "absent du FBX : " .. nom)
	local attendu = PAN[nom] and Vector3.new(table.unpack(PAN[nom][2])) or c
	ecartMax = math.max(ecartMax, (cube.Position - (O + attendu)).Magnitude)
	if not PAN[nom] then
		cube:Destroy()
		parNom[nom] = nil
	end
	local p = Instance.new("Part")
	p.Name = nom
	p.Size = Vector3.new(s[1], s[2], s[3])
	local q = O + c
	if rotY then
		p.CFrame = CFrame.new(q) * CFrame.Angles(0, math.rad(rotY), 0)     -- X = longueur de la caisse
	elseif regard then
		p.CFrame = CFrame.lookAt(q, q + Vector3.new(table.unpack(regard)))
	else
		p.CFrame = CFrame.new(q)
	end
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Material = Enum.Material.SmoothPlastic
	for k, v in attrs do p:SetAttribute(k, v) end
	p.Parent = marq
	nm += 1
end
assert(ecartMax < 0.3, string.format("marqueurs du FBX décalés de %.2f stud par rapport aux données", ecartMax))

-- 2) décor : familles texturées, néons, panneaux
local nv, np, nn = 0, 0, 0
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		local nom = p.Name
		local pre, suite = string.match(nom, "^(%a+)_(.+)$")
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.DoubleSided = false
		for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
		if PAN[nom] then
			p.Name = "Panneau_" .. nom
			p.Material = Enum.Material.SmoothPlastic
			p.Color = Color3.fromRGB(table.unpack(PAN[nom][1]))
			p.CastShadow = true
			p:SetAttribute("Panneau", nom)
			np += 1
		elseif pre == "Neon" then
			assert(NEON[suite], "néon inconnu : " .. nom)
			p.Material = Enum.Material.Neon
			p.Color = NEON[suite]
			p.CastShadow = false
			p:SetAttribute("Famille", "neon")
			p:SetAttribute("Zone", suite)
			nn += 1
		else
			local fam = FAM[pre]
			assert(fam, "famille inconnue : " .. nom)
			p.CastShadow = fam ~= "sol"
			p.Material = Enum.Material.SmoothPlastic
			p.Color = COULEUR_COL[fam] or TEINTE[fam]
			p:SetAttribute("Famille", fam)
			p:SetAttribute("Secteur", suite)            -- « Noel » : le décor de Noël (à retirer après les fêtes)
			local sa = Instance.new("SurfaceAppearance")
			sa.ColorMap = TEX[fam]
			sa.Color = TEINTE[fam]
			if RELIEF[fam] then sa.NormalMap = RELIEF[fam] end
			sa.Parent = p
			nv += 1
		end
		p.Parent = visuel
	end
end
src:Destroy()

-- 3) collisions invisibles (repère : origine du lobby en O)
local nb, no, nc = 0, 0, 0
for _, e in COLS do
	local c = O + Vector3.new(table.unpack(e[2]))
	local p, fam, zone
	if e[1] == "b" then
		p = Instance.new("Part")
		p.Size = Vector3.new(e[3][1], e[3][2], e[3][3])
		p.CFrame = CFrame.new(c)
		fam, zone = e[4], e[5]
		nb += 1
	elseif e[1] == "o" then
		p = Instance.new("Part")
		p.Size = Vector3.new(e[3][1], e[3][2], e[3][3])
		p.CFrame = CFrame.new(c) * CFrame.Angles(0, math.rad(e[4]), 0)
		fam, zone = e[5], e[6]
		no += 1
	elseif e[1] == "c" then
		-- cylindre vertical : l'axe d'une Part Cylinder est son X local -> on le couche sur Y
		p = Instance.new("Part")
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(e[3], e[4], e[4])
		p.CFrame = CFrame.new(c) * CFrame.Angles(0, 0, math.pi / 2)
		fam, zone = e[5], e[6]
		nc += 1
	else
		error("collision inconnue : " .. tostring(e[1]))
	end
	p.Name = "Col_" .. fam
	p.Anchored = true
	p.CanCollide = true
	p.CanQuery = true
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Material = Enum.Material.SmoothPlastic
	p.Color = COULEUR_COL[fam] or TEINTE[fam] or Color3.new(1, 1, 1)   -- couleur des éclats d'impact éventuels
	p:SetAttribute("Famille", fam)
	p:SetAttribute("Zone", zone)
	p.Parent = col
end

map.WorldPivot = CFrame.new(0, 0, 0)          -- centre de la place, dessus du sol à Y = 0
local ancien = SS:FindFirstChild("MapLobby_v2")
if ancien then ancien.Name = "MapLobby_v2_ancien" end
map.Parent = SS
return string.format("MapLobby_v2 : %d MeshParts texturés + %d panneaux (enseignes, tableaux, écrans) + %d néons ; %d marqueurs (écart FBX max %.3f) ; collisions : %d boîtes droites, %d boîtes tournées, %d cylindres ; %s",
	nv, np, nn, nm, ecartMax, nb, no, nc, rapport)
