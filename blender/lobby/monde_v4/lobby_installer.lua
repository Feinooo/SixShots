-- INSTALLEUR DU LOBBY v4 (généré par blender/lobby/monde_v4/lobby_installer_gen.py) : Studio, mode Edit
-- Même DA que GRIDLOCK / VERTEX : mêmes images (IDs de GRIDLOCK), familles en plus = mêmes images teintées.
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Lobby_v4")
assert(src, "insérer d'abord le modèle Map_Lobby_v4.fbx dans ServerStorage sous le nom Map_Lobby_v4")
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
	lavande = "rbxassetid://111471146470267",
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
	lavande = Color3.fromRGB(138, 152, 255),
	verre = Color3.fromRGB(205, 240, 255),
	fond = Color3.fromRGB(24, 30, 52),
	neon = Color3.fromRGB(255, 255, 255),
}
-- couleur des pièces de collision (éclats d'impact) : celle qu'on voit à l'écran
local COULEUR_COL = { caisse = Color3.fromRGB(248, 124, 40) }
-- néons (Material Neon) : couleur selon la clé (nom « Neon_<clé> » ; « Toit_Neon » = lampes du toit -> NEON.Toit)
local NEON = { Jouer = Color3.fromRGB(255, 168, 70), Classe = Color3.fromRGB(178, 112, 255), Grille = Color3.fromRGB(200, 150, 255), Passe = Color3.fromRGB(255, 110, 50), Inventaire = Color3.fromRGB(70, 220, 255), Toit = Color3.fromRGB(255, 244, 222), Starter = Color3.fromRGB(70, 230, 120), Outlaw = Color3.fromRGB(70, 150, 255), Bounty = Color3.fromRGB(185, 100, 255), Vault = Color3.fromRGB(255, 165, 40), Noel = Color3.fromRGB(255, 60, 80), Guirlande = Color3.fromRGB(255, 214, 90), Voyant = Color3.fromRGB(255, 64, 56) }
local FAM = { Sol = "sol", Mur = "mur", Bleu = "bleu", Orange = "orange", Caisse = "caisse", Blanc = "blanc",
	Violet = "violet", Or = "or", Vert = "vert", Rose = "rose", Cyan = "cyan", Rouge = "rouge", Gris = "gris",
	Lavande = "lavande", Verre = "verre", Fond = "fond" }
-- pièces spéciales (nom exact -> { famille, secteur }) : lames du diaphragme, voyant, décor animé (Anim_*)
local SPEC = {
	["Anim_Coupe_Podium"] = {"or", "Anim"},
	["Anim_Etoile_Sapin"] = {"or", "Noel"},
	["Anim_Soleil_Inventaire"] = {"cyan", "Anim"},
	["Portail_Jouer_Lame_1"] = {"blanc", "Portail"},
	["Portail_Jouer_Lame_2"] = {"gris", "Portail"},
	["Portail_Jouer_Lame_3"] = {"blanc", "Portail"},
	["Portail_Jouer_Lame_4"] = {"gris", "Portail"},
	["Portail_Jouer_Lame_5"] = {"blanc", "Portail"},
	["Portail_Jouer_Lame_6"] = {"gris", "Portail"},
	["Portail_Jouer_Voyant"] = {"neon", "Portail"},
}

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

-- marqueurs : { nom, centre de la Part, taille, regard (LookVector) ou false, rotY (degrés) ou false, attributs,
--              haut (UpVector) ou false } ; attributs Vector3 = dans le repère du marqueur
local MARQ = {
	{"Marqueur_Zone_Jouer",{0,0,-36.8},{1,1,1},{0,0,-1},false,{},false},
	{"Portail_Jouer",{0,4,-41},{10.4,8,3},{0,0,-1},false,{},false},
	{"Portail_Jouer_Vortex",{0,4.6,-44.25},{14.6,14.6,0.2},{0,0,1},false,{Rayon = 7.2, SousLeSol = 2.6},false},
	{"Portail_Jouer_Barriere",{0,5.65,-43.53},{11,11.3,0.7},{0,0,1},false,{},false},
	{"Marqueur_Pivot_Lame_1",{1.028,16.355,-43.35},{0.4,0.4,0.4},{-0.0872,-0.9962,0},false,{Lame = "Portail_Jouer_Lame_1", OuvertureAxe = Vector3.new(0, 1, 0), OuvertureAngle = 50, OuvertureDuree = 0.9, OuvertureDecalage = 0},{0,0,1}},
	{"Marqueur_Pivot_Lame_2",{-9.666,11.368,-43.73},{0.4,0.4,0.4},{0.8192,-0.5736,0},false,{Lame = "Portail_Jouer_Lame_2", OuvertureAxe = Vector3.new(0, 1, 0), OuvertureAngle = 50, OuvertureDuree = 0.9, OuvertureDecalage = 0},{0,0,1}},
	{"Marqueur_Pivot_Lame_3",{-10.694,-0.387,-43.35},{0.4,0.4,0.4},{0.9063,0.4226,0},false,{Lame = "Portail_Jouer_Lame_3", OuvertureAxe = Vector3.new(0, 1, 0), OuvertureAngle = 50, OuvertureDuree = 0.9, OuvertureDecalage = 0},{0,0,1}},
	{"Marqueur_Pivot_Lame_4",{-1.028,-7.155,-43.73},{0.4,0.4,0.4},{0.0872,0.9962,0},false,{Lame = "Portail_Jouer_Lame_4", OuvertureAxe = Vector3.new(0, 1, 0), OuvertureAngle = 50, OuvertureDuree = 0.9, OuvertureDecalage = 0},{0,0,1}},
	{"Marqueur_Pivot_Lame_5",{9.666,-2.168,-43.35},{0.4,0.4,0.4},{-0.8192,0.5736,0},false,{Lame = "Portail_Jouer_Lame_5", OuvertureAxe = Vector3.new(0, 1, 0), OuvertureAngle = 50, OuvertureDuree = 0.9, OuvertureDecalage = 0},{0,0,1}},
	{"Marqueur_Pivot_Lame_6",{10.694,9.587,-43.73},{0.4,0.4,0.4},{-0.9063,-0.4226,0},false,{Lame = "Portail_Jouer_Lame_6", OuvertureAxe = Vector3.new(0, 1, 0), OuvertureAngle = 50, OuvertureDuree = 0.9, OuvertureDecalage = 0},{0,0,1}},
	{"Lumiere_Portail_Jouer",{0,5.6,-41.4},{1,1,1},{0,0,1},false,{Portee = 16},false},
	{"Marqueur_Zone_Classe",{27.961,0,-31.365},{1,1,1},{0.6428,0,-0.766},false,{},false},
	{"Portail_Classe",{33.232,4,-37.647},{7,8,3},{0.6428,0,-0.766},false,{},false},
	{"Portail_Classe_Vortex",{31.432,3.4,-35.502},{10.2,10.2,0.2},{-0.6428,0,0.766},false,{Rayon = 5, SousLeSol = 1.6},false},
	{"Socle_Wyrmfire",{38.042,5.4,-12.361},{1,1,1},{-0.9511,0,0.309},false,{},false},
	{"Rond_Passe",{30.814,-0.1,-10.012},{7.6,0.2,7.6},{0.9511,0,-0.309},false,{Diametre = 7.6, Zone = "Passe", Menu = "passe"},false},
	{"Marqueur_Zone_Passe",{30.814,0,-10.012},{1,1,1},{0.9511,0,-0.309},false,{},false},
	{"Rond_Boutique",{40.301,-0.1,8.666},{7.6,0.2,7.6},{0.9703,0,0.2419},false,{Diametre = 7.6, Zone = "Boutique", Menu = "boutique"},false},
	{"Marqueur_Zone_Boutique",{40.301,0,8.666},{1,1,1},{0.9703,0,0.2419},false,{},false},
	{"Marqueur_Zone_Classements",{0,0,39},{1,1,1},{0,0,1},false,{},false},
	{"Presentoir_Arme",{-48.177,5.9,14.691},{1,1,1},{0.9703,0,-0.2419},false,{},false},
	{"Presentoir_Couteau",{-41.994,6.2,17.582},{1,1,1},{0.9703,0,-0.2419},false,{},false},
	{"Presentoir_Collection",{-44.075,6.2,9.237},{1,1,1},{0.9703,0,-0.2419},false,{},false},
	{"Rond_Inventaire",{-34.302,-0.1,11.232},{7.6,0.2,7.6},{-0.9703,0,0.2419},false,{Diametre = 7.6, Zone = "Inventaire", Menu = "inventaire"},false},
	{"Marqueur_Zone_Inventaire",{-34.302,0,11.232},{1,1,1},{-0.9703,0,0.2419},false,{},false},
	{"Socle_Caisse_Starter",{-38.457,3.2,1.814},{1,1,1},{0.9989,0,-0.0471},false,{Caisse = "Starter"},false},
	{"Socle_Caisse_Outlaw",{-37.436,3.2,-8.988},{1,1,1},{0.9724,0,0.2334},false,{Caisse = "Outlaw"},false},
	{"Socle_Caisse_Bounty",{-24.489,3.2,-29.708},{1,1,1},{0.6361,0,0.7716},false,{Caisse = "Bounty"},false},
	{"Socle_Caisse_Vault",{-15.229,3.2,-35.36},{1,1,1},{0.3955,0,0.9184},false,{Caisse = "Vault"},false},
	{"Socle_Caisse_Noel",{-29.682,3.8,-18.547},{1,1,1},{0.848,0,0.5299},false,{Caisse = "Noel"},false},
	{"Deco_Caisse_1",{-48.055,1.65,-7.583},{4.5,3.3,3.6},{0.9397,0,0.342},250,{Type = "Starter", Echelle = 1, Pile = 1, Niveau = 0},false},
	{"Deco_Caisse_2",{-47.67,4.95,-7.762},{4.5,3.3,3.6},{0.9744,0,0.225},257,{Type = "Outlaw", Echelle = 1, Pile = 1, Niveau = 1},false},
	{"Deco_Caisse_3",{-27.067,1.65,-40.711},{4.5,3.3,3.6},{0.7193,0,0.6947},226,{Type = "Bounty", Echelle = 1, Pile = 2, Niveau = 0},false},
	{"Deco_Caisse_4",{-27.059,4.95,-40.286},{4.5,3.3,3.6},{0.7986,0,0.6018},233,{Type = "Starter", Echelle = 1, Pile = 2, Niveau = 1},false},
	{"Deco_Caisse_5",{53.472,8.61,10.61},{1.8,1.32,1.44},{-0.9703,0,-0.2419},76,{Type = "Vault", Echelle = 0.4, Pile = 3, Niveau = 0},false},
	{"Deco_Caisse_6",{52.843,8.61,13.133},{1.8,1.32,1.44},{-0.9703,0,-0.2419},76,{Type = "Bounty", Echelle = 0.4, Pile = 3, Niveau = 0},false},
	{"Rond_Caisses",{-22.049,-0.1,-13.778},{7.6,0.2,7.6},{-0.848,0,-0.5299},false,{Diametre = 7.6, Zone = "Caisses", Menu = "caisses"},false},
	{"Marqueur_Zone_Caisses",{-22.049,0,-13.778},{1,1,1},{-0.848,0,-0.5299},false,{},false},
	{"Marqueur_Pivot_Soleil_Inventaire",{-52.776,5.6,15.838},{0.4,0.4,0.4},{0,1,0},false,{Piece = "Anim_Soleil_Inventaire", Axe = Vector3.new(0, 1, 0), Angle = 360, Deplacement = Vector3.new(0, 0, 0), Duree = 40, VaEtVient = false, Phase = 0},{0.9703,0,-0.2419}},
	{"Marqueur_Pivot_Coupe_Podium",{35.992,12.2,29.058},{0.4,0.4,0.4},{-0.766,0,-0.6428},false,{Piece = "Anim_Coupe_Podium", Axe = Vector3.new(0, 1, 0), Angle = 360, Deplacement = Vector3.new(0, 0, 0), Duree = 16, VaEtVient = false, Phase = 0},{0,1,0}},
	{"Marqueur_Pivot_Etoile_Sapin",{-38.417,17.1,-24.005},{0.4,0.4,0.4},{0.848,0,0.5299},false,{Piece = "Anim_Etoile_Sapin", Axe = Vector3.new(0, 1, 0), Angle = 360, Deplacement = Vector3.new(0, 0, 0), Duree = 7, VaEtVient = false, Phase = 0, Secteur = "Noel"},{0,1,0}},
	{"Lumiere_Toit_1",{23.473,35.232,-26.96},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_2",{33.826,35.232,-10.991},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_3",{34.972,35.232,7.753},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_4",{28.126,35.232,22.776},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_5",{18.272,35.232,31.648},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_6",{0,35.232,36.724},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_7",{-18.272,35.232,31.648},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_8",{-28.126,35.232,22.776},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_9",{-34.867,35.232,6.326},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_10",{-34.072,35.232,-11.877},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_11",{-25.125,35.232,-25.716},{1,1,1},false,false,{},false},
	{"Lumiere_Toit_12",{-1.3,35.232,-32.528},{1,1,1},false,false,{},false},
	{"Puits_Lumiere",{0,38.919,0},{29,0.2,46},false,false,{Rayon = 23, DemiFente = 14.5, HautVolets = 5.8},false},
	{"Marqueur_Spawn_1",{0,1,-7.6},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_2",{6.582,1,-3.8},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_3",{6.582,1,3.8},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_4",{0,1,7.6},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_5",{-6.582,1,3.8},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_6",{-6.582,1,-3.8},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_7",{5.75,1,-9.959},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_8",{11.5,1,0},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_9",{5.75,1,9.959},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_10",{-5.75,1,9.959},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_11",{-11.5,1,0},{2,1,2},{0,0,-1},false,{},false},
	{"Marqueur_Spawn_12",{-5.75,1,-9.959},{2,1,2},{0,0,-1},false,{},false},
	{"Portail_Jouer_Ecran",{0,19.35,-39},{11,3,0.2},{0,0,1},false,{},false},
	{"Enseigne_Jouer",{0,25.6,-42.35},{16,4.4,0.2},{0,0,1},false,{},false},
	{"Enseigne_Titre",{0,32.7,-42.35},{27,6.2,0.2},{0,0,1},false,{},false},
	{"Enseigne_Classe",{31.4,15.2,-35.464},{12,2.8,0.2},{-0.6428,0,0.766},false,{},false},
	{"Tableau_Passe",{45.033,7.6,-14.632},{18,10,0.2},{-0.9511,0,0.309},false,{},false},
	{"Enseigne_Passe",{45.033,15.9,-14.632},{14,3,0.2},{-0.9511,0,0.309},false,{},false},
	{"Enseigne_Boutique",{46.268,15.6,10.154},{13,3,0.2},{-0.9703,0,-0.2419},false,{},false},
	{"Tableau_Classe",{22.229,9.4,41.808},{10,16,0.2},{-0.4695,0,-0.8829},false,{},false},
	{"Tableau_Kills",{11.455,9.4,45.944},{10,16,0.2},{-0.2419,0,-0.9703},false,{},false},
	{"Tableau_Serie",{0,9.4,47.35},{10,16,0.2},{0,0,-1},false,{},false},
	{"Tableau_Victoires",{-11.455,9.4,45.944},{10,16,0.2},{0.2419,0,-0.9703},false,{},false},
	{"Tableau_SuiteVictoires",{-22.229,9.4,41.808},{10,16,0.2},{0.4695,0,-0.8829},false,{},false},
	{"Enseigne_Classements",{0,22.4,48.95},{22,4.2,0.2},{0,0,-1},false,{},false},
	{"Enseigne_Inventaire",{-45.315,14.4,13.978},{13,3,0.2},{0.9703,0,-0.2419},false,{},false},
	{"Enseigne_Caisses",{-47.243,14.6,-14.491},{13,3,0.2},{0.9397,0,0.342},false,{},false},
	{"Ecran_Noel",{-37.012,27.369,-35.742},{20,11.25,0.2},{0.7036,-0.2079,0.6795},false,{},false},
	{"Ecran_Classe",{32.77,27.369,-37.038},{20,11.25,0.2},{-0.6482,-0.2079,0.7326},false,{},false},
	{"Ecran_Passe",{47.538,27.369,-13.631},{20,11.25,0.2},{-0.9403,-0.2079,0.2696},false,{},false},
}
-- collisions : {"b", centre, taille, famille, zone} | {"o", centre, taille, rotY (degrés), famille, zone} (boîte
--              tournée autour du haut) | {"c", centre, hauteur, diamètre, famille, zone}
--              | {"w", centre, taille (largeur, hauteur, longueur), direction du côté HAUT, famille, zone} (rampe)
local COLS = {
	{"b",{-17.759,9.6,-47.25},{19.718,19.2,6.5},"mur","Enceinte"},
	{"b",{-2.39,9.6,-51.25},{50.455,19.2,1.5},"mur","Enceinte"},
	{"b",{0,15.8,-47.25},{15.8,6.8,6.5},"mur","Enceinte"},
	{"b",{15.369,9.6,-47.25},{14.938,19.2,6.5},"mur","Enceinte"},
	{"b",{-17.759,1.1,-44.075},{19.718,2.2,0.85},"mur","Enceinte"},
	{"b",{15.369,1.1,-44.075},{14.938,2.2,0.85},"mur","Enceinte"},
	{"o",{26.375,9.6,-43.792},{7.806,19.2,5},320,"mur","Enceinte"},
	{"o",{35.996,9.6,-40.941},{26.211,19.2,3},320,"mur","Enceinte"},
	{"o",{33.424,14.05,-37.877},{10.6,10.3,5},320,"mur","Enceinte"},
	{"o",{40.474,9.6,-31.961},{7.806,19.2,5},320,"mur","Enceinte"},
	{"o",{24.816,1.1,-41.934},{7.806,2.2,0.85},320,"mur","Enceinte"},
	{"o",{38.916,1.1,-30.103},{7.806,2.2,0.85},320,"mur","Enceinte"},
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
	{"o",{-47.493,9.6,22.808},{2.082,19.2,7.2},104,"mur","Enceinte"},
	{"o",{-54.816,9.6,9.972},{30.533,19.2,0.8},104,"mur","Enceinte"},
	{"o",{-49.438,14.6,15.006},{14,9.2,7.2},104,"mur","Enceinte"},
	{"o",{-52.88,9.6,1.203},{14.452,19.2,7.2},104,"mur","Enceinte"},
	{"o",{-44.073,1.1,21.955},{2.082,2.2,0.85},104,"mur","Enceinte"},
	{"o",{-49.46,1.1,0.35},{14.452,2.2,0.85},104,"mur","Enceinte"},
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
	{"b",{-12.8,21,-46.5},{10.4,42,7},"bleu","Jouer"},
	{"b",{0,21,-55},{36,42,10},"bleu","Jouer"},
	{"b",{0,27,-46.5},{15.2,30,7},"bleu","Jouer"},
	{"b",{12.8,21,-46.5},{10.4,42,7},"bleu","Jouer"},
	{"b",{0,42.7,-51.5},{36.8,1.4,17.8},"orange","Jouer"},
	{"c",{38.042,3.6,-12.361},7.2,5.8,"blanc","Passe"},
	{"o",{48.543,5.4,2.888},{1.6,10.8,0.8},256,"rose","Boutique"},
	{"o",{46.705,10,10.263},{13.6,1.6,0.8},256,"rose","Boutique"},
	{"o",{44.866,5.4,17.637},{1.6,10.8,0.8},256,"rose","Boutique"},
	{"o",{47.287,1.7,10.408},{14.4,3.4,4.4},256,"rose","Boutique"},
	{"o",{47.19,3.65,10.384},{14.4,0.5,4.6},256,"blanc","Boutique"},
	{"o",{39.826,1,23.79},{6.5,2,4.8},230,"blanc","Podium"},
	{"o",{35.648,1.5,28.769},{6.5,3,4.8},230,"or","Podium"},
	{"o",{31.47,0.5,33.748},{6.5,1,4.8},230,"orange","Podium"},
	{"c",{-37.333,0.5,30.183},1,13.2,"blanc","Fontaine"},
	{"c",{-35.495,2,28.64},4,4.4,"bleu","Fontaine"},
	{"o",{-43.913,5.7,21.461},{1.6,11.4,0.8},104,"bleu","Inventaire"},
	{"o",{-45.751,10.6,14.087},{13.6,1.6,0.8},104,"bleu","Inventaire"},
	{"o",{-47.59,5.7,6.712},{1.6,11.4,0.8},104,"bleu","Inventaire"},
	{"o",{-48.035,4.3,21.046},{1.8,8.6,7.2},104,"blanc","Inventaire"},
	{"o",{-51.035,4.3,9.014},{1.8,8.6,7.2},104,"blanc","Inventaire"},
	{"c",{-38.457,3.3,1.814},6.6,6.4,"blanc","Caisses"},
	{"c",{-37.436,3.3,-8.988},6.6,6.4,"blanc","Caisses"},
	{"c",{-24.489,3.3,-29.708},6.6,6.4,"blanc","Caisses"},
	{"c",{-15.229,3.3,-35.36},6.6,6.4,"blanc","Caisses"},
	{"c",{-29.682,0.4,-18.547},0.8,9.2,"blanc","Noel"},
	{"c",{-29.682,4.75,-18.547},7.9,8,"rouge","Noel"},
	{"c",{-38.417,8.5,-24.005},17,12.8,"rouge","Noel"},
	{"c",{0,0.5,0},1,30,"blanc","Place"},
	{"b",{-0.561,-1,2},{117.565,2,108},"sol","Sol"},
	{"b",{-6.55,6,-47.05},{2.3,12,6.3},"bleu","Jouer"},
	{"b",{6.55,6,-47.05},{2.3,12,6.3},"bleu","Jouer"},
	{"b",{-11.4,9,-41.4},{12,18,5.2},"orange","Jouer"},
	{"b",{0,14.5,-41.4},{10.8,7,5.2},"orange","Jouer"},
	{"b",{11.4,9,-41.4},{12,18,5.2},"orange","Jouer"},
	{"o",{30.138,4.45,-40.961},{1.8,8.9,4.9},320,"violet","Classe"},
	{"o",{37.032,4.45,-35.176},{1.8,8.9,4.9},320,"violet","Classe"},
	{"o",{24.62,6.3,-39.912},{8.906,12.6,4},320,"violet","Classe"},
	{"o",{30.789,10.4,-34.736},{7.2,4.4,4},320,"violet","Classe"},
	{"o",{36.958,6.3,-29.56},{8.906,12.6,4},320,"violet","Classe"},
	{"o",{30.789,4.3,-34.736},{7.3,8.6,4},320,"or","Grille"},
	{"o",{47.19,6.65,10.384},{14,5.5,4.6},256,"blanc","Boutique"},
	{"o",{39.826,2.09,23.79},{6.5,0.18,4.8},230,"blanc","Podium"},
	{"o",{35.648,3.09,28.769},{6.5,0.18,4.8},230,"or","Podium"},
	{"o",{31.47,1.09,33.748},{6.5,0.18,4.8},230,"orange","Podium"},
	{"o",{-36.349,5.5,27.856},{7.7,9,4.9},130,"or","Fontaine"},
	{"o",{-49.438,4.8,15.006},{14,9.6,7.2},104,"blanc","Inventaire"},
	{"o",{-48.08,3.3,-7.512},{5.85,6.6,4.9},70,"caisse","Caisses"},
	{"o",{-27.014,3.3,-40.765},{5.85,6.6,4.9},46,"caisse","Caisses"},
	{"c",{-45.945,4.8,14.135},9.6,14,"blanc","Inventaire"},
	{"w",{16.8,0.5,0},{3.81,1,3.6},{-1,0,0},"blanc","Place"},
	{"w",{16.477,0.5,-3.278},{3.81,1,3.6},{-0.9808,0,0.1951},"blanc","Place"},
	{"w",{15.521,0.5,-6.429},{3.81,1,3.6},{-0.9239,0,0.3827},"blanc","Place"},
	{"w",{13.969,0.5,-9.334},{3.81,1,3.6},{-0.8315,0,0.5556},"blanc","Place"},
	{"w",{11.879,0.5,-11.879},{3.81,1,3.6},{-0.7071,0,0.7071},"blanc","Place"},
	{"w",{9.334,0.5,-13.969},{3.81,1,3.6},{-0.5556,0,0.8315},"blanc","Place"},
	{"w",{6.429,0.5,-15.521},{3.81,1,3.6},{-0.3827,0,0.9239},"blanc","Place"},
	{"w",{3.278,0.5,-16.477},{3.81,1,3.6},{-0.1951,0,0.9808},"blanc","Place"},
	{"w",{0,0.5,-16.8},{3.81,1,3.6},{0,0,1},"blanc","Place"},
	{"w",{-3.278,0.5,-16.477},{3.81,1,3.6},{0.1951,0,0.9808},"blanc","Place"},
	{"w",{-6.429,0.5,-15.521},{3.81,1,3.6},{0.3827,0,0.9239},"blanc","Place"},
	{"w",{-9.334,0.5,-13.969},{3.81,1,3.6},{0.5556,0,0.8315},"blanc","Place"},
	{"w",{-11.879,0.5,-11.879},{3.81,1,3.6},{0.7071,0,0.7071},"blanc","Place"},
	{"w",{-13.969,0.5,-9.334},{3.81,1,3.6},{0.8315,0,0.5556},"blanc","Place"},
	{"w",{-15.521,0.5,-6.429},{3.81,1,3.6},{0.9239,0,0.3827},"blanc","Place"},
	{"w",{-16.477,0.5,-3.278},{3.81,1,3.6},{0.9808,0,0.1951},"blanc","Place"},
	{"w",{-16.8,0.5,0},{3.81,1,3.6},{1,0,0},"blanc","Place"},
	{"w",{-16.477,0.5,3.278},{3.81,1,3.6},{0.9808,0,-0.1951},"blanc","Place"},
	{"w",{-15.521,0.5,6.429},{3.81,1,3.6},{0.9239,0,-0.3827},"blanc","Place"},
	{"w",{-13.969,0.5,9.334},{3.81,1,3.6},{0.8315,0,-0.5556},"blanc","Place"},
	{"w",{-11.879,0.5,11.879},{3.81,1,3.6},{0.7071,0,-0.7071},"blanc","Place"},
	{"w",{-9.334,0.5,13.969},{3.81,1,3.6},{0.5556,0,-0.8315},"blanc","Place"},
	{"w",{-6.429,0.5,15.521},{3.81,1,3.6},{0.3827,0,-0.9239},"blanc","Place"},
	{"w",{-3.278,0.5,16.477},{3.81,1,3.6},{0.1951,0,-0.9808},"blanc","Place"},
	{"w",{0,0.5,16.8},{3.81,1,3.6},{0,0,-1},"blanc","Place"},
	{"w",{3.278,0.5,16.477},{3.81,1,3.6},{-0.1951,0,-0.9808},"blanc","Place"},
	{"w",{6.429,0.5,15.521},{3.81,1,3.6},{-0.3827,0,-0.9239},"blanc","Place"},
	{"w",{9.334,0.5,13.969},{3.81,1,3.6},{-0.5556,0,-0.8315},"blanc","Place"},
	{"w",{11.879,0.5,11.879},{3.81,1,3.6},{-0.7071,0,-0.7071},"blanc","Place"},
	{"w",{13.969,0.5,9.334},{3.81,1,3.6},{-0.8315,0,-0.5556},"blanc","Place"},
	{"w",{15.521,0.5,6.429},{3.81,1,3.6},{-0.9239,0,-0.3827},"blanc","Place"},
	{"w",{16.477,0.5,3.278},{3.81,1,3.6},{-0.9808,0,-0.1951},"blanc","Place"},
}

local map = Instance.new("Model")
map.Name = "MapLobby_v4"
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
	local nom, c, s, regard, rotY, attrs, haut = m[1], Vector3.new(table.unpack(m[2])), m[3], m[4], m[5], m[6], m[7]
	local cube = parNom[nom]
	assert(cube, "absent du FBX : " .. nom)
	ecartMax = math.max(ecartMax, (cube.Position - (O + c)).Magnitude)
	cube:Destroy()
	parNom[nom] = nil
	local p = Instance.new("Part")
	p.Name = nom
	p.Size = Vector3.new(s[1], s[2], s[3])
	local q = O + c
	if rotY then
		p.CFrame = CFrame.new(q) * CFrame.Angles(0, math.rad(rotY), 0)     -- X = longueur de la caisse
	elseif regard and haut then
		-- pivots : LookVector = regard, UpVector = haut (axe Y = axe de rotation)
		local look, up = Vector3.new(table.unpack(regard)).Unit, Vector3.new(table.unpack(haut)).Unit
		p.CFrame = CFrame.fromMatrix(q, look:Cross(up), up)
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

-- 2) décor : familles texturées, néons, verre, fond des panneaux, pièces spéciales
local nv, np, nn, ns = 0, 0, 0, 0
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		local nom = p.Name
		local pre, suite = string.match(nom, "^(%a+)_(.+)$")
		if pre == "Toit" then pre, suite = suite, "Toit" end      -- « Toit_Blanc » -> famille Blanc, secteur Toit
		local sp = SPEC[nom]
		if sp then                                                -- pièce spéciale : famille et secteur donnés
			ns += 1
			if sp[1] == "neon" then
				pre, suite = "Neon", (nom == "Portail_Jouer_Voyant" and "Voyant" or sp[2])
			else
				pre = string.upper(string.sub(sp[1], 1, 1)) .. string.sub(sp[1], 2)
				suite = sp[2]
			end
		end
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.DoubleSided = false
		for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
		if pre == "Neon" then
			assert(NEON[suite], "néon inconnu : " .. nom)
			p.Material = Enum.Material.Neon
			p.Color = NEON[suite]
			p.CastShadow = false
			p:SetAttribute("Famille", "neon")
			p:SetAttribute("Zone", suite)
			p:SetAttribute("Secteur", sp and sp[2] ~= "" and sp[2] or suite) -- « Noel », « Grille », « Toit », clé du néon
			nn += 1
		elseif FAM[pre] == "verre" or FAM[pre] == "fond" then
			local fam = FAM[pre]
			p.Material = fam == "verre" and Enum.Material.Glass or Enum.Material.SmoothPlastic
			p.Color = TEINTE[fam]
			p.Transparency = fam == "verre" and 0.55 or 0
			p.CastShadow = fam ~= "verre"
			p:SetAttribute("Famille", fam)
			p:SetAttribute("Secteur", suite)
			if fam == "fond" then np += 1 else nv += 1 end
		else
			local fam = FAM[pre]
			assert(fam, "famille inconnue : " .. nom)
			p.CastShadow = fam ~= "sol"                  -- toit compris : le pilote dose ses ombres (Secteur « Toit »)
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
local nb, no, nc, nw = 0, 0, 0, 0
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
	elseif e[1] == "w" then
		-- rampe : le côté HAUT d'une WedgePart est vers son +Z local ; lookAt(c, c - d) met +Z local sur d
		p = Instance.new("WedgePart")
		p.Size = Vector3.new(e[3][1], e[3][2], e[3][3])
		local dv = Vector3.new(table.unpack(e[4])).Unit
		p.CFrame = CFrame.lookAt(c, c - dv)
		fam, zone = e[5], e[6]
		nw += 1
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
local ancien = SS:FindFirstChild("MapLobby_v4")
if ancien then ancien.Name = "MapLobby_v4_ancien" end
map.Parent = SS
return string.format("MapLobby_v4 : %d MeshParts (dont %d spéciales : lames, voyant, Anim_*) + %d fond des panneaux + %d néons ; %d marqueurs (écart FBX max %.3f) ; collisions : %d boîtes droites, %d boîtes tournées, %d cylindres, %d rampes ; %s",
	nv, ns, np, nn, nm, ecartMax, nb, no, nc, nw, rapport)
