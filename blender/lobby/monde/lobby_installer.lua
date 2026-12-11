-- INSTALLEUR DU LOBBY (généré par lobby_installer_gen.py) : Studio, mode Edit
-- Même DA que GRIDLOCK / VERTEX : mêmes images (IDs de GRIDLOCK), familles en plus = mêmes images teintées.
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Lobby")
assert(src, "insérer d'abord le modèle Map_Lobby.fbx dans ServerStorage sous le nom Map_Lobby")
local TEX = {
	sol = "rbxassetid://137837774134668",
	mur = "rbxassetid://111471146470267",
	bleu = "rbxassetid://109731399312651",
	orange = "rbxassetid://105414216855619",
	caisse = "rbxassetid://92499916364706",
	blanc = "rbxassetid://111471146470267",
	violet = "rbxassetid://109731399312651",
	["or"] = "rbxassetid://105414216855619",
	vert = "rbxassetid://109731399312651",
	rose = "rbxassetid://105414216855619",
	cyan = "rbxassetid://109731399312651",
	rouge = "rbxassetid://105414216855619",
	gris = "rbxassetid://111471146470267",
}
-- relief (normal map OpenGL) : seulement les caisses en bois
local RELIEF = { caisse = "rbxassetid://123589441375235" }
-- teinte de chaque famille (SurfaceAppearance.Color) : celles de GRIDLOCK pour sol / mur / bleu / orange / caisse
local TEINTE = {
	sol = Color3.fromRGB(165, 190, 255),
	mur = Color3.fromRGB(156, 180, 255),
	bleu = Color3.fromRGB(62, 130, 255),
	orange = Color3.fromRGB(255, 121, 38),
	caisse = Color3.fromRGB(255, 255, 255),
	blanc = Color3.fromRGB(236, 240, 255),
	violet = Color3.fromRGB(120, 64, 240),
	["or"] = Color3.fromRGB(255, 188, 40),
	vert = Color3.fromRGB(40, 200, 100),
	rose = Color3.fromRGB(255, 80, 165),
	cyan = Color3.fromRGB(25, 195, 235),
	rouge = Color3.fromRGB(235, 45, 65),
	gris = Color3.fromRGB(130, 142, 175),
	neon = Color3.fromRGB(255, 255, 255),
}
-- couleur des pièces de collision (éclats d'impact) : celle qu'on voit à l'écran
local COULEUR_COL = { caisse = Color3.fromRGB(248, 124, 40) }
-- néons (Material Neon) : couleur selon la zone (nom « Neon_<zone> »)
local NEON = { Jouer = Color3.fromRGB(255, 168, 70), Classe = Color3.fromRGB(178, 112, 255), Projecteur = Color3.fromRGB(255, 250, 236) }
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
	["Enseigne_Titre"] = {{250,250,255}, {0,33.6,-47.8}, "SIXSHOT REVOLVERS"},
	["Enseigne_Jouer"] = {{255,121,38}, {0,23.6,-47.8}, "PLAY"},
	["Enseigne_Classe"] = {{120,64,240}, {38,19.8,-47.8}, "RANKED"},
	["Enseigne_Passe"] = {{25,195,235}, {-38,22,-47.8}, "BATTLE PASS"},
	["Enseigne_Boutique"] = {{255,80,165}, {55.8,19.4,0}, "SHOP"},
	["Enseigne_Inventaire"] = {{62,130,255}, {-55.8,19.4,0}, "INVENTORY"},
	["Enseigne_Classements"] = {{255,188,40}, {0,24.6,59.8}, "LEADERBOARDS"},
	["Enseigne_Caisses"] = {{40,200,100}, {71.8,13.4,38}, "CRATES"},
	["Enseigne_Recompenses"] = {{235,45,65}, {-35.8,12.8,-16}, "DAILY REWARDS"},
	["Enseigne_Reglages"] = {{130,142,175}, {35.4,6.6,-16}, "SETTINGS"},
	["Tableau_Passe"] = {{36,56,128}, {-38,10.6,-47.8}, "BATTLE PASS TIERS"},
	["Tableau_Classe"] = {{36,56,128}, {30,11,59.8}, "TOP RANK"},
	["Tableau_Kills"] = {{36,56,128}, {15,11,59.8}, "TOP KILLS"},
	["Tableau_Serie"] = {{36,56,128}, {0,11,59.8}, "TOP STREAK"},
	["Tableau_Victoires"] = {{36,56,128}, {-15,11,59.8}, "TOP WINS"},
	["Tableau_SuiteVictoires"] = {{36,56,128}, {-30,11,59.8}, "TOP WIN STREAK"},
}
-- marqueurs : { nom, centre de la Part, taille, regard (LookVector) ou false, rotY (degrés) ou false, attributs }
local MARQ = {
	{"Socle_Caisse_Starter",{63.786,3.2,24.938},{1,1,1},{-0.9903,0,0.1392},false,{Caisse = "Starter"}},
	{"Socle_Caisse_Outlaw",{61.939,3.2,37.298},{1,1,1},{-0.9063,0,-0.4226},false,{Caisse = "Outlaw"}},
	{"Socle_Caisse_Bounty",{41.616,3.2,49.997},{1,1,1},{0.0175,0,-0.9998},false,{Caisse = "Bounty"}},
	{"Socle_Caisse_Vault",{29.698,3.2,46.239},{1,1,1},{0.5592,0,-0.829},false,{Caisse = "Vault"}},
	{"Socle_Caisse_Noel",{53.658,3.8,46.657},{1,1,1},{-0.5299,0,-0.848},false,{Caisse = "Noel"}},
	{"Deco_Caisse_1",{70.1,1.6,70.6},{4.5,3.2,3.2},{-1,0,0},90,{Type = "Bounty", Echelle = 1, Pile = 1, Niveau = 0}},
	{"Deco_Caisse_2",{70.1,4.8,70.6},{4.5,3.2,3.2},{-0.9945,0,0.1045},96,{Type = "Outlaw", Echelle = 1, Pile = 1, Niveau = 1}},
	{"Deco_Caisse_3",{70.1,1.6,75.2},{4.5,3.2,3.2},{-1,0,0},90,{Type = "Starter", Echelle = 1, Pile = 2, Niveau = 0}},
	{"Deco_Caisse_4",{70.1,4.8,75.2},{4.5,3.2,3.2},{-0.9945,0,0.1045},96,{Type = "Starter", Echelle = 1, Pile = 2, Niveau = 1}},
	{"Deco_Caisse_5",{70.1,8,75.2},{4.5,3.2,3.2},{-1,0,0},90,{Type = "Vault", Echelle = 1, Pile = 2, Niveau = 2}},
	{"Deco_Caisse_6",{66,1.6,78.1},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Outlaw", Echelle = 1, Pile = 3, Niveau = 0}},
	{"Deco_Caisse_7",{66,4.8,78.1},{4.5,3.2,3.2},{-0.1045,0,-0.9945},6,{Type = "Starter", Echelle = 1, Pile = 3, Niveau = 1}},
	{"Deco_Caisse_8",{61.4,1.6,78.1},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Starter", Echelle = 1, Pile = 4, Niveau = 0}},
	{"Deco_Caisse_9",{56.8,1.6,78.1},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Starter", Echelle = 1, Pile = 5, Niveau = 0}},
	{"Deco_Caisse_10",{56.8,4.8,78.1},{4.5,3.2,3.2},{-0.1045,0,-0.9945},6,{Type = "Bounty", Echelle = 1, Pile = 5, Niveau = 1}},
	{"Deco_Caisse_11",{56.8,8,78.1},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Vault", Echelle = 1, Pile = 5, Niveau = 2}},
	{"Deco_Caisse_12",{52.2,1.6,78.1},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Outlaw", Echelle = 1, Pile = 6, Niveau = 0}},
	{"Deco_Caisse_13",{47.6,1.6,78.1},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Starter", Echelle = 1, Pile = 7, Niveau = 0}},
	{"Deco_Caisse_14",{47.6,4.8,78.1},{4.5,3.2,3.2},{-0.1045,0,-0.9945},6,{Type = "Starter", Echelle = 1, Pile = 7, Niveau = 1}},
	{"Deco_Caisse_15",{45.9,1.6,63},{4.5,3.2,3.2},{-1,0,0},90,{Type = "Starter", Echelle = 1, Pile = 8, Niveau = 0}},
	{"Deco_Caisse_16",{45.9,4.8,63},{4.5,3.2,3.2},{-0.9945,0,0.1045},96,{Type = "Outlaw", Echelle = 1, Pile = 8, Niveau = 1}},
	{"Deco_Caisse_17",{45.9,1.6,67.6},{4.5,3.2,3.2},{-1,0,0},90,{Type = "Bounty", Echelle = 1, Pile = 9, Niveau = 0}},
	{"Deco_Caisse_18",{59.1,1.6,74.9},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Starter", Echelle = 1, Pile = 10, Niveau = 0}},
	{"Deco_Caisse_19",{54.5,1.6,74.9},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Starter", Echelle = 1, Pile = 10, Niveau = 0}},
	{"Deco_Caisse_20",{56.8,4.8,74.9},{4.5,3.2,3.2},{0,0,-1},0,{Type = "Outlaw", Echelle = 1, Pile = 10, Niveau = 1}},
	{"Marqueur_Spawn_1",{0,0,-10.5},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_2",{9.093,0,-5.25},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_3",{9.093,0,5.25},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_4",{0,0,10.5},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_5",{-9.093,0,5.25},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_6",{-9.093,0,-5.25},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_7",{2.7,0,-4.677},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_8",{5.4,0,0},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_9",{2.7,0,4.677},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_10",{-2.7,0,4.677},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_11",{-5.4,0,0},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Spawn_12",{-2.7,0,-4.677},{2,1,2},{0,0,-1},false,{}},
	{"Marqueur_Zone_Jouer",{0,0,-48},{1,1,1},{0,0,-1},false,{}},
	{"Marqueur_Zone_Classe",{38,0,-48},{1,1,1},{0,0,-1},false,{}},
	{"Marqueur_Zone_Passe",{-38,0,-40},{1,1,1},{0,0,-1},false,{}},
	{"Marqueur_Zone_Boutique",{49,0,0},{1,1,1},{1,0,0},false,{}},
	{"Marqueur_Zone_Inventaire",{-42,0,0},{1,1,1},{-1,0,0},false,{}},
	{"Marqueur_Zone_Caisses",{42,0,28},{1,1,1},{0.5299,0,0.848},false,{}},
	{"Marqueur_Zone_Classements",{0,0,50},{1,1,1},{0,0,1},false,{}},
	{"Marqueur_Zone_Recompenses",{-34,0,-16},{1,1,1},{-1,0,0},false,{}},
	{"Marqueur_Zone_Reglages",{31.5,0,-16},{1,1,1},{1,0,0},false,{}},
	{"Presentoir_Arme",{-48,5.4,0},{1,1,1},{1,0,0},false,{}},
	{"Portail_Jouer",{0,4,-49.5},{16,8,3},{0,0,-1},false,{}},
	{"Portail_Classe",{38,4,-49.5},{12,8,3},{0,0,-1},false,{}},
	{"Enseigne_Titre",{0,33.6,-47.35},{50,8.6,0.2},{0,0,1},false,{}},
	{"Enseigne_Jouer",{0,23.6,-47.35},{20,6,0.2},{0,0,1},false,{}},
	{"Enseigne_Classe",{38,19.8,-47.35},{15,4.8,0.2},{0,0,1},false,{}},
	{"Tableau_Passe",{-38,10.6,-47.35},{26,13,0.2},{0,0,1},false,{}},
	{"Enseigne_Passe",{-38,22,-47.35},{17,4.8,0.2},{0,0,1},false,{}},
	{"Enseigne_Boutique",{55.35,19.4,0},{18,5.4,0.2},{-1,0,0},false,{}},
	{"Enseigne_Inventaire",{-55.35,19.4,0},{20,5.4,0.2},{1,0,0},false,{}},
	{"Tableau_Classe",{30,11,59.35},{12,16,0.2},{0,0,-1},false,{}},
	{"Tableau_Kills",{15,11,59.35},{12,16,0.2},{0,0,-1},false,{}},
	{"Tableau_Serie",{0,11,59.35},{12,16,0.2},{0,0,-1},false,{}},
	{"Tableau_Victoires",{-15,11,59.35},{12,16,0.2},{0,0,-1},false,{}},
	{"Tableau_SuiteVictoires",{-30,11,59.35},{12,16,0.2},{0,0,-1},false,{}},
	{"Enseigne_Classements",{0,24.6,59.35},{36,6.2,0.2},{0,0,-1},false,{}},
	{"Enseigne_Caisses",{71.35,13.4,38},{20,5.6,0.2},{-1,0,0},false,{}},
	{"Enseigne_Recompenses",{-35.35,12.8,-16},{12,3.6,0.2},{1,0,0},false,{}},
	{"Enseigne_Reglages",{34.95,6.6,-16},{8,2.6,0.2},{-1,0,0},false,{}},
}
-- collisions : {"b", centre, taille, famille, zone} | {"c", centre, hauteur, diamètre, famille, zone}
--              | {"r", centre, taille, famille, zone, côté haut}
local COLS = {
	{"b",{0,-1,0},{160,2,160},"sol","Centre"},
	{"b",{0,8,82},{168,16,4},"mur","Enceinte"},
	{"b",{-82,8,0},{4,16,160},"mur","Enceinte"},
	{"b",{0,8,-82},{168,16,4},"mur","Enceinte"},
	{"b",{82,8,0},{4,16,160},"mur","Enceinte"},
	{"b",{-11,9.5,-49},{2,19,2},"orange","Facade"},
	{"b",{0,18,-49},{20,2,2},"orange","Facade"},
	{"b",{11,9.5,-49},{2,19,2},"orange","Facade"},
	{"b",{0,8.5,-55.5},{20,17,1},"neon","Jouer"},
	{"b",{-20,21,-49},{16,42,2},"bleu","Facade"},
	{"b",{-19,21,-53},{18,42,6},"bleu","Facade"},
	{"b",{0,21,-68},{56,42,24},"bleu","Facade"},
	{"b",{0,30.5,-49},{24,23,2},"bleu","Facade"},
	{"b",{0,29.5,-53},{20,25,6},"bleu","Facade"},
	{"b",{19,21,-53},{18,42,6},"bleu","Facade"},
	{"b",{20,21,-49},{16,42,2},"bleu","Facade"},
	{"b",{0,43,-48.5},{56,2,1},"orange","Facade"},
	{"b",{-27.5,43,-64},{1,2,30},"orange","Facade"},
	{"b",{0,43,-79.5},{56,2,1},"orange","Facade"},
	{"b",{27.5,43,-64},{1,2,30},"orange","Facade"},
	{"b",{30.3,7.7,-49},{1.4,15.4,2},"violet","Classe"},
	{"b",{38,14.7,-49},{14,1.4,2},"violet","Classe"},
	{"b",{45.7,7.7,-49},{1.4,15.4,2},"violet","Classe"},
	{"b",{29.1,8.2,-49},{1,16.4,2},"or","Classe"},
	{"b",{38,15.9,-49},{16.8,1,2},"or","Classe"},
	{"b",{46.9,8.2,-49},{1,16.4,2},"or","Classe"},
	{"b",{38,7,-55.5},{14,14,1},"neon","Classe"},
	{"b",{28.3,14,-49},{0.6,28,2},"bleu","Facade"},
	{"b",{29.5,14,-53},{3,28,6},"bleu","Facade"},
	{"b",{54,14,-68},{52,28,24},"bleu","Facade"},
	{"b",{38,22.2,-49},{18.8,11.6,2},"bleu","Facade"},
	{"b",{38,21,-53},{14,14,6},"bleu","Facade"},
	{"b",{62.5,14,-53},{35,28,6},"bleu","Facade"},
	{"b",{63.7,14,-49},{32.6,28,2},"bleu","Facade"},
	{"b",{54,29,-48.5},{52,2,1},"orange","Facade"},
	{"b",{28.5,29,-64},{1,2,30},"orange","Facade"},
	{"b",{54,29,-79.5},{52,2,1},"orange","Facade"},
	{"b",{79.5,29,-64},{1,2,30},"orange","Facade"},
	{"b",{-54,14,-64},{52,28,32},"bleu","Facade"},
	{"b",{-54,29,-48.5},{52,2,1},"orange","Facade"},
	{"b",{-79.5,29,-64},{1,2,30},"orange","Facade"},
	{"b",{-54,29,-79.5},{52,2,1},"orange","Facade"},
	{"b",{-28.5,29,-64},{1,2,30},"orange","Facade"},
	{"b",{-20,15,-47.8},{5,18,0.6},"orange","Facade"},
	{"b",{-20,24.5,-47.75},{5,1,0.7},"blanc","Facade"},
	{"b",{20,15,-47.8},{5,18,0.6},"orange","Facade"},
	{"b",{20,24.5,-47.75},{5,1,0.7},"blanc","Facade"},
	{"b",{-25.5,33.6,-47.65},{1,10.6,0.9},"orange","Facade"},
	{"b",{0,28.8,-47.65},{50,1,0.9},"orange","Facade"},
	{"b",{0,38.4,-47.65},{50,1,0.9},"orange","Facade"},
	{"b",{25.5,33.6,-47.65},{1,10.6,0.9},"orange","Facade"},
	{"b",{-10.4,23.6,-47.65},{0.8,7.6,0.9},"blanc","Facade"},
	{"b",{0,20.2,-47.65},{20,0.8,0.9},"blanc","Facade"},
	{"b",{0,27,-47.65},{20,0.8,0.9},"blanc","Facade"},
	{"b",{10.4,23.6,-47.65},{0.8,7.6,0.9},"blanc","Facade"},
	{"b",{30.1,19.8,-47.65},{0.8,6.4,0.9},"or","Classe"},
	{"b",{38,17,-47.65},{15,0.8,0.9},"or","Classe"},
	{"b",{38,22.6,-47.65},{15,0.8,0.9},"or","Classe"},
	{"b",{45.9,19.8,-47.65},{0.8,6.4,0.9},"or","Classe"},
	{"b",{-51.6,10.6,-47.65},{1.2,15.4,0.9},"cyan","Passe"},
	{"b",{-38,3.5,-47.65},{26,1.2,0.9},"cyan","Passe"},
	{"b",{-38,17.7,-47.65},{26,1.2,0.9},"cyan","Passe"},
	{"b",{-24.4,10.6,-47.65},{1.2,15.4,0.9},"cyan","Passe"},
	{"b",{-46.9,22,-47.65},{0.8,6.4,0.9},"blanc","Passe"},
	{"b",{-38,19.2,-47.65},{17,0.8,0.9},"blanc","Passe"},
	{"b",{-38,24.8,-47.65},{17,0.8,0.9},"blanc","Passe"},
	{"b",{-29.1,22,-47.65},{0.8,6.4,0.9},"blanc","Passe"},
	{"b",{57,6.6,12.6},{2,13.2,1.2},"rose","Boutique"},
	{"b",{57,12.6,0},{2,1.2,24},"rose","Boutique"},
	{"b",{57,6.6,-12.6},{2,13.2,1.2},"rose","Boutique"},
	{"b",{68,12,14.6},{24,24,2.8},"blanc","Boutique"},
	{"b",{57,18.6,0},{2,10.8,26.4},"blanc","Boutique"},
	{"b",{68,12,-14.6},{24,24,2.8},"blanc","Boutique"},
	{"b",{69,12,12.6},{22,24,1.2},"blanc","Boutique"},
	{"b",{60.5,18,0},{5,12,24},"blanc","Boutique"},
	{"b",{69,12,-12.6},{22,24,1.2},"blanc","Boutique"},
	{"b",{71.5,12,0},{17,24,24},"blanc","Boutique"},
	{"b",{68,25,15.5},{24,2,1},"rose","Boutique"},
	{"b",{56.5,25,0},{1,2,30},"rose","Boutique"},
	{"b",{68,25,-15.5},{24,2,1},"rose","Boutique"},
	{"b",{79.5,25,0},{1,2,30},"rose","Boutique"},
	{"b",{58,1.7,0},{10,3.4,24},"rose","Boutique"},
	{"b",{58,3.7,0},{10,0.6,24},"blanc","Boutique"},
	{"b",{62,6.8,0},{2,0.4,24},"blanc","Boutique"},
	{"b",{62,9.8,0},{2,0.4,24},"blanc","Boutique"},
	{"b",{53,14,12},{6,0.8,4},"rose","Boutique"},
	{"b",{50.4,13.1,12},{0.8,1,4},"rose","Boutique"},
	{"b",{53,14,8},{6,0.8,4},"blanc","Boutique"},
	{"b",{50.4,13.1,8},{0.8,1,4},"blanc","Boutique"},
	{"b",{53,14,4},{6,0.8,4},"rose","Boutique"},
	{"b",{50.4,13.1,4},{0.8,1,4},"rose","Boutique"},
	{"b",{53,14,0},{6,0.8,4},"blanc","Boutique"},
	{"b",{50.4,13.1,0},{0.8,1,4},"blanc","Boutique"},
	{"b",{53,14,-4},{6,0.8,4},"rose","Boutique"},
	{"b",{50.4,13.1,-4},{0.8,1,4},"rose","Boutique"},
	{"b",{53,14,-8},{6,0.8,4},"blanc","Boutique"},
	{"b",{50.4,13.1,-8},{0.8,1,4},"blanc","Boutique"},
	{"b",{53,14,-12},{6,0.8,4},"rose","Boutique"},
	{"b",{50.4,13.1,-12},{0.8,1,4},"rose","Boutique"},
	{"b",{62,7.7,9.5},{1.4,1.4,1.4},"rouge","Boutique"},
	{"b",{62,10.7,-9.5},{1.4,1.4,1.4},"rouge","Boutique"},
	{"b",{62,7.7,5.5},{1.4,1.4,1.4},"cyan","Boutique"},
	{"b",{62,10.7,-5.5},{1.4,1.4,1.4},"cyan","Boutique"},
	{"b",{62,7.7,-5.5},{1.4,1.4,1.4},"vert","Boutique"},
	{"b",{62,10.7,5.5},{1.4,1.4,1.4},"vert","Boutique"},
	{"b",{62,7.7,-9.5},{1.4,1.4,1.4},"violet","Boutique"},
	{"b",{62,10.7,9.5},{1.4,1.4,1.4},"violet","Boutique"},
	{"b",{55.8,4.8,0},{2.4,1.6,4},"gris","Boutique"},
	{"b",{55.65,19.4,9.4},{0.9,7,0.8},"blanc","Boutique"},
	{"b",{55.65,16.3,0},{0.9,0.8,18},"blanc","Boutique"},
	{"b",{55.65,22.5,0},{0.9,0.8,18},"blanc","Boutique"},
	{"b",{55.65,19.4,-9.4},{0.9,7,0.8},"blanc","Boutique"},
	{"b",{-57,7.1,14.6},{2,14.2,1.2},"bleu","Inventaire"},
	{"b",{-57,13.6,0},{2,1.2,28},"bleu","Inventaire"},
	{"b",{-57,7.1,-14.6},{2,14.2,1.2},"bleu","Inventaire"},
	{"b",{-68,12,17.6},{24,24,4.8},"blanc","Inventaire"},
	{"b",{-69,12,14.6},{22,24,1.2},"blanc","Inventaire"},
	{"b",{-72,12,0},{16,24,28},"blanc","Inventaire"},
	{"b",{-69,12,-14.6},{22,24,1.2},"blanc","Inventaire"},
	{"b",{-68,12,-17.6},{24,24,4.8},"blanc","Inventaire"},
	{"b",{-61,18.5,0},{6,11,28},"blanc","Inventaire"},
	{"b",{-57,19.1,0},{2,9.8,30.4},"blanc","Inventaire"},
	{"b",{-68,25,19.5},{24,2,1},"bleu","Inventaire"},
	{"b",{-79.5,25,0},{1,2,38},"bleu","Inventaire"},
	{"b",{-68,25,-19.5},{24,2,1},"bleu","Inventaire"},
	{"b",{-56.5,25,0},{1,2,38},"bleu","Inventaire"},
	{"b",{-63.8,6.6,0},{0.6,9.2,18},"bleu","Inventaire"},
	{"b",{-61,4.5,13},{6,9,2},"bleu","Inventaire"},
	{"b",{-61,4.5,-13},{6,9,2},"bleu","Inventaire"},
	{"c",{-48,1.7,0},3.4,4.8,"cyan","Inventaire"},
	{"b",{-55.65,19.4,10.4},{0.9,7,0.8},"blanc","Inventaire"},
	{"b",{-55.65,16.3,0},{0.9,0.8,20},"blanc","Inventaire"},
	{"b",{-55.65,22.5,0},{0.9,0.8,20},"blanc","Inventaire"},
	{"b",{-55.65,19.4,-10.4},{0.9,7,0.8},"blanc","Inventaire"},
	{"b",{0,15,70},{88,30,20},"blanc","Classements"},
	{"b",{0,31,79.5},{88,2,1},"or","Classements"},
	{"b",{-43.5,31,70},{1,2,18},"or","Classements"},
	{"b",{0,31,60.5},{88,2,1},"or","Classements"},
	{"b",{43.5,31,70},{1,2,18},"or","Classements"},
	{"b",{23.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{30,2.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{30,19.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{36.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{8.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{15,2.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{15,19.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{21.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{-6.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{0,2.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{0,19.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{6.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{-21.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{-15,2.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{-15,19.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{-8.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{-36.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{-30,2.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{-30,19.5,59.65},{12,1,0.9},"or","Classements"},
	{"b",{-23.5,11,59.65},{1,18,0.9},"or","Classements"},
	{"b",{-18.4,24.6,59.65},{0.8,7.8,0.9},"blanc","Classements"},
	{"b",{0,21.1,59.65},{36,0.8,0.9},"blanc","Classements"},
	{"b",{0,28.1,59.65},{36,0.8,0.9},"blanc","Classements"},
	{"b",{18.4,24.6,59.65},{0.8,7.8,0.9},"blanc","Classements"},
	{"c",{63.786,1.6,24.938},3.2,7.2,"vert","Caisses"},
	{"c",{61.939,1.6,37.298},3.2,7.2,"bleu","Caisses"},
	{"c",{41.616,1.6,49.997},3.2,7.2,"violet","Caisses"},
	{"c",{29.698,1.6,46.239},3.2,7.2,"orange","Caisses"},
	{"c",{53.658,0.4,46.657},0.8,9.6,"blanc","Noel"},
	{"c",{53.658,2.3,46.657},3,8,"rouge","Noel"},
	{"c",{61.713,8,59.547},16,12.4,"rouge","Noel"},
	{"b",{72.6,4.6,46.6},{1.2,9.2,1.2},"vert","Caisses"},
	{"b",{72.6,8.6,38},{1.2,1.2,16},"vert","Caisses"},
	{"b",{72.6,4.6,29.4},{1.2,9.2,1.2},"vert","Caisses"},
	{"b",{76,10,63.6},{8,20,32.8},"blanc","Caisses"},
	{"b",{72.6,14.6,38},{1.2,10.8,18.4},"blanc","Caisses"},
	{"b",{76,10,22.4},{8,20,12.8},"blanc","Caisses"},
	{"b",{76.6,10,46.6},{6.8,20,1.2},"blanc","Caisses"},
	{"b",{73.9,14,38},{1.4,12,16},"blanc","Caisses"},
	{"b",{76.6,10,29.4},{6.8,20,1.2},"blanc","Caisses"},
	{"b",{77.3,10,38},{5.4,20,16},"blanc","Caisses"},
	{"b",{76,21,79.5},{8,2,1},"vert","Caisses"},
	{"b",{72.5,21,48},{1,2,62},"vert","Caisses"},
	{"b",{76,21,16.5},{8,2,1},"vert","Caisses"},
	{"b",{79.5,21,48},{1,2,62},"vert","Caisses"},
	{"b",{74.1,4,38},{1,8,16},"blanc","Caisses"},
	{"b",{71.65,13.4,48.4},{0.9,7.2,0.8},"blanc","Caisses"},
	{"b",{71.65,10.2,38},{0.9,0.8,20},"blanc","Caisses"},
	{"b",{71.65,16.6,38},{0.9,0.8,20},"blanc","Caisses"},
	{"b",{71.65,13.4,27.6},{0.9,7.2,0.8},"blanc","Caisses"},
	{"b",{-62,0.5,62},{36,1,36},"bleu","Tribune"},
	{"b",{-64,1.5,64},{32,1,32},"bleu","Tribune"},
	{"b",{-66,2.5,66},{28,1,28},"bleu","Tribune"},
	{"b",{-68,3.5,68},{24,1,24},"orange","Tribune"},
	{"c",{-77.1,12,77.1},16,5.72,"or","Tribune"},
	{"c",{-77.7,10,66.6},12,4.62,"or","Tribune"},
	{"c",{-66.6,10,77.7},12,4.62,"or","Tribune"},
	{"b",{-40,1.6,-16},{8,3.2,8},"rouge","Recompenses"},
	{"b",{-40,3.5,-16},{8,0.6,8},"blanc","Recompenses"},
	{"b",{-43.5,6.5,-16},{1,5.4,8},"blanc","Recompenses"},
	{"b",{-36.5,6.5,-12.5},{1,5.4,1},"or","Recompenses"},
	{"b",{-36.5,6.5,-19.5},{1,5.4,1},"or","Recompenses"},
	{"b",{-40,9.7,-12},{10,1,2},"rouge","Recompenses"},
	{"b",{-40,9.7,-14},{10,1,2},"blanc","Recompenses"},
	{"b",{-40,9.7,-16},{10,1,2},"rouge","Recompenses"},
	{"b",{-40,9.7,-18},{10,1,2},"blanc","Recompenses"},
	{"b",{-40,9.7,-20},{10,1,2},"rouge","Recompenses"},
	{"b",{-36.5,12,-13},{1,3.6,1},"or","Recompenses"},
	{"b",{-36.5,12,-19},{1,3.6,1},"or","Recompenses"},
	{"b",{-35.65,12.8,-9.6},{0.9,5.2,0.8},"blanc","Recompenses"},
	{"b",{-35.65,10.6,-16},{0.9,0.8,12},"blanc","Recompenses"},
	{"b",{-35.65,15,-16},{0.9,0.8,12},"blanc","Recompenses"},
	{"b",{-35.65,12.8,-22.4},{0.9,5.2,0.8},"blanc","Recompenses"},
	{"b",{-41,11.9,-16},{4,3.4,4},"rouge","Recompenses"},
	{"b",{-41,14.6,-16},{2.4,2,2.4},"vert","Recompenses"},
	{"b",{-38.3,4.5,-14.3},{1.4,1.4,1.4},"vert","Recompenses"},
	{"b",{-38.3,4.5,-17.9},{1.4,1.4,1.4},"cyan","Recompenses"},
	{"b",{36,2.2,-16},{2.4,4.4,2.4},"gris","Reglages"},
	{"b",{36,7.2,-16},{0.8,5.6,0.8},"gris","Reglages"},
	{"b",{35.25,6.6,-11.7},{0.9,3.8,0.6},"blanc","Reglages"},
	{"b",{35.25,5,-16},{0.9,0.6,8},"blanc","Reglages"},
	{"b",{35.25,8.2,-16},{0.9,0.6,8},"blanc","Reglages"},
	{"b",{35.25,6.6,-20.3},{0.9,3.8,0.6},"blanc","Reglages"},
	{"b",{-58,2,-46},{4,4,4},"caisse","TirO"},
	{"b",{-58,6,-46},{4,4,4},"caisse","TirO"},
	{"b",{-62,2,-46},{4,4,4},"caisse","TirO"},
	{"b",{58,2,-46},{4,4,4},"caisse","TirE"},
	{"b",{58,6,-46},{4,4,4},"caisse","TirE"},
	{"b",{62,2,-46},{4,4,4},"caisse","TirE"},
}

local map = Instance.new("Model")
map.Name = "MapLobby"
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
local DIR = { ["+x"] = Vector3.new(1, 0, 0), ["-x"] = Vector3.new(-1, 0, 0), ["+y"] = Vector3.new(0, 0, -1), ["-y"] = Vector3.new(0, 0, 1) }
local nb, nc, nr = 0, 0, 0
for _, e in COLS do
	local c = O + Vector3.new(table.unpack(e[2]))
	local p, fam, zone
	if e[1] == "b" then
		p = Instance.new("Part")
		p.Size = Vector3.new(e[3][1], e[3][2], e[3][3])
		p.CFrame = CFrame.new(c)
		fam, zone = e[4], e[5]
		nb += 1
	elseif e[1] == "c" then
		-- cylindre vertical : l'axe d'une Part Cylinder est son X local -> on le couche sur Y
		p = Instance.new("Part")
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(e[3], e[4], e[4])
		p.CFrame = CFrame.new(c) * CFrame.Angles(0, 0, math.pi / 2)
		fam, zone = e[5], e[6]
		nc += 1
	else
		-- WedgePart : monte vers +Z local -> on tourne +Z local vers le côté haut
		local s = e[3]
		p = Instance.new("WedgePart")
		local d = DIR[e[6]]
		local long = (math.abs(d.X) > 0) and s[1] or s[3]
		local large = (math.abs(d.X) > 0) and s[3] or s[1]
		p.Size = Vector3.new(large, s[2], long)
		p.CFrame = CFrame.lookAt(c, c - d)   -- LookVector = -d, donc +Z local = d
		fam, zone = e[4], e[5]
		nr += 1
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

map.WorldPivot = CFrame.new(0, 0, 0)          -- centre du sol, dessus du sol à Y = 0
local ancien = SS:FindFirstChild("MapLobby")
if ancien then ancien.Name = "MapLobby_ancien" end
map.Parent = SS
return string.format("MapLobby : %d MeshParts texturés + %d panneaux + %d néons ; %d marqueurs (écart FBX max %.3f) ; collisions : %d boîtes, %d cylindres, %d rampes ; %s",
	nv, np, nn, nm, ecartMax, nb, nc, nr, rapport)
