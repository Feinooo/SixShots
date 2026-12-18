-- INSTALLEUR COMMUN DU LOBBY v5 (généré par blender/lobby/monde_v5/lobby_installer_gen.py, agent LOBBY 3D)
-- Studio, mode Edit, barre de commande. Avant : chaque FBX inséré dans ServerStorage sous le nom Import_<Piece>.
-- Relançable : détruit l'ancien ServerStorage.MapLobby_v5 ; les Import_* sont copiés, jamais modifiés.
local SS = game:GetService("ServerStorage")

-- ====== À REMPLIR PAR LE PILOTE après envoi des images (Asset Manager / Creator Hub) : "rbxassetid://123..." ======
-- (vide = repli sans image : couleur + matériau Roblox de la famille)
local IMAGES = {
	["LV5_bois_couleur.png"] = "rbxassetid://90926561269110",
	["LV5_champagne_couleur.png"] = "rbxassetid://123119118948826",
	["LV5_champagne_metal.png"] = "rbxassetid://100650242433606",
	["LV5_champagne_rugosite.png"] = "rbxassetid://118502048114391",
	["LV5_terrazzo_couleur.png"] = "rbxassetid://100966189164888",
	["LV5_terrazzo_rugosite.png"] = "rbxassetid://114204248483363",
	["Noel_Sapin_couleur.png"] = "rbxassetid://112105440940458",
}
-- ciel du DÔME (blender/lobby/v5_dome/ciel/Ciel_*.png) et flocon (v5_dome/textures/flocon.png) : attributs du
-- modèle lus par Lumiere.lua (agent MONDE) ; vide = rien n'est posé
local CIEL = { SkyboxBk = "rbxassetid://89182986058722", SkyboxDn = "rbxassetid://117740612226937", SkyboxFt = "rbxassetid://115029159718882", SkyboxLf = "rbxassetid://77952189782978", SkyboxRt = "rbxassetid://78107389681345", SkyboxUp = "rbxassetid://96013800934661" }
local TEXTURE_NEIGE = "rbxassetid://106226094323017"
-- ===================================================================================================================

-- familles (DA) : couleur, matériau, transparence, reflet, ombre portée, images de la SurfaceAppearance
local FAMILLES = {
	["bois"] = {rgb = {196, 156, 112}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "LV5_bois_couleur.png", rugosite = "", metal = ""},
	["champagne"] = {rgb = {205, 175, 125}, mat = "Metal", tr = 0, refl = 0, ombre = true, couleur = "LV5_champagne_couleur.png", rugosite = "LV5_champagne_rugosite.png", metal = "LV5_champagne_metal.png"},
	["ecran"] = {rgb = {14, 16, 22}, mat = "SmoothPlastic", tr = 0, refl = 0.08, ombre = true, couleur = "", rugosite = "", metal = ""},
	["givre"] = {rgb = {228, 240, 250}, mat = "Glass", tr = 0.2, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["graphite"] = {rgb = {40, 44, 54}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["ivoire"] = {rgb = {236, 228, 214}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["joint"] = {rgb = {138, 130, 120}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["led_chaud"] = {rgb = {255, 214, 170}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["led_glace"] = {rgb = {140, 220, 255}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["led_or"] = {rgb = {255, 196, 110}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["marbre"] = {rgb = {244, 242, 238}, mat = "SmoothPlastic", tr = 0, refl = 0.05, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neige"] = {rgb = {242, 246, 252}, mat = "Snow", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["neon_bounty"] = {rgb = {185, 100, 255}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_boutique"] = {rgb = {255, 196, 80}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_classe"] = {rgb = {160, 110, 255}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_grille"] = {rgb = {200, 150, 255}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_inventaire"] = {rgb = {90, 160, 255}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_jouer"] = {rgb = {80, 230, 120}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_noel"] = {rgb = {255, 60, 80}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_outlaw"] = {rgb = {70, 150, 255}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_passe"] = {rgb = {60, 220, 255}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_starter"] = {rgb = {80, 230, 120}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_vault"] = {rgb = {255, 165, 40}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["neon_voyant"] = {rgb = {255, 64, 56}, mat = "Neon", tr = 0, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
	["noel_rouge"] = {rgb = {165, 22, 38}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["noel_vert"] = {rgb = {22, 86, 56}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["or"] = {rgb = {255, 200, 90}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["pierre"] = {rgb = {200, 200, 204}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = false, couleur = "LV5_terrazzo_couleur.png", rugosite = "LV5_terrazzo_rugosite.png", metal = ""},
	["vegetal"] = {rgb = {44, 86, 64}, mat = "SmoothPlastic", tr = 0, refl = 0, ombre = true, couleur = "", rugosite = "", metal = ""},
	["verre"] = {rgb = {205, 228, 245}, mat = "Glass", tr = 0.6, refl = 0, ombre = false, couleur = "", rugosite = "", metal = ""},
}

-- pièces : parts = { [nom MeshPart] = {famille, secteur, centre attendu, taille attendue, attributs, propriétés} }
-- cols = {forme, ...} : "b" boîte {centre, taille, r (degrés, CFrame.fromOrientation)}, "c" cylindre (Part Cylinder,
-- taille (h, d, d), r), "w" rampe (WedgePart, côté HAUT vers son +Z local), "f" boîte en CFrame complet (12 nombres)
-- marqs = {nom, pièce, centre, taille, regard ou false, haut ou false, rotY ou false, attributs}
-- lums = {type, marqueur, couleur, portée, luminosité, angle, face, ombres}
local PIECES = {
	{
		nom = "Lobby", cubes = true, ancres = {"Anim_Soleil_Inventaire", "Bois_Est", "Ecran_Ouest"},
		parts = {
			["Anim_Soleil_Inventaire"] = {"champagne", "Anim", {-52.4462,5.9,15.7559}, {1.6453,6.4,6.2341}, {}, {}},
			["Bois_Est"] = {"bois", "Est", {45.8081,6.525,-14.8985}, {8.2456,11.75,24.5919}, {}, {}},
			["Bois_Nord"] = {"bois", "Nord", {-2.4989,6.525,-44.17}, {47.2979,11.75,0.3}, {}, {}},
			["Bois_Ouest"] = {"bois", "Ouest", {-41.2348,6.35,-11.5394}, {26.484,12.1,68.6351}, {}, {}},
			["Bois_Sud"] = {"bois", "Sud", {0,7.64,43.2602}, {53.7166,13.18,9.2796}, {}, {}},
			["Champagne_Centre"] = {"champagne", "Centre", {0,0.4775,-0}, {42,1.055,42}, {}, {}},
			["Champagne_Est"] = {"champagne", "Est", {38.6289,9.225,5.0975}, {23.2293,18.55,66.2573}, {}, {}},
			["Champagne_Grille"] = {"champagne", "Grille", {31.0462,4.25,-35.0422}, {8.1896,8.9,6.9852}, {}, {}},
			["Champagne_Noel"] = {"champagne", "Noel", {-29.6817,1.9,-18.5472}, {7.8,0.24,7.8}, {}, {}},
			["Champagne_Nord"] = {"champagne", "Nord", {7.3023,9.7858,-36.1185}, {68.6403,20.4084,16.483}, {}, {}},
			["Champagne_Ouest"] = {"champagne", "Ouest", {-31.5039,8.675,-10.8969}, {39.6508,17.95,66.6926}, {}, {}},
			["Champagne_Sud"] = {"champagne", "Sud", {-6.6122,9.175,33.875}, {75.0985,18.45,28.95}, {}, {}},
			["Ecran_Est"] = {"ecran", "Est", {45.4367,10.1,-14.7633}, {5.0632,17.4,14.4049}, {}, {}},
			["Ecran_Nord"] = {"ecran", "Nord", {21.8862,10.9875,-36.8243}, {25.7725,15.775,11.5514}, {}, {}},
			["Ecran_Ouest"] = {"ecran", "Ouest", {-31.5416,15.875,-39.4955}, {7.5482,5.85,7.7937}, {}, {}},
			["Ecran_Sud"] = {"ecran", "Sud", {0,7.65,43.7098}, {52.7905,12.2,8.1004}, {}, {}},
			["Givre_Est"] = {"givre", "Est", {41.3141,4.5799,-14.2124}, {12.6436,3.3599,22.3987}, {}, {}},
			["Givre_Noel"] = {"givre", "Noel", {-29.6817,2.15,-18.5472}, {7.3,0.3,7.3}, {}, {}},
			["Givre_Nord"] = {"givre", "Nord", {9.5628,7.1076,-35.5401}, {60.1108,6.9848,13.7808}, {}, {}},
			["Givre_Ouest"] = {"givre", "Ouest", {-32.9249,5.95,-11.638}, {41.9929,10.9,68.0811}, {}, {}},
			["Graphite_Est"] = {"graphite", "Est", {40.3025,9.235,5.3995}, {20.4475,20.47,66.954}, {}, {}},
			["Graphite_Noel"] = {"graphite", "Noel", {-29.6817,0.74,-18.5472}, {7.6188,1.88,6.9}, {}, {}},
			["Graphite_Nord"] = {"graphite", "Nord", {7.6202,9.5,-38.6082}, {69.2762,21,22.7837}, {}, {}},
			["Graphite_Ouest"] = {"graphite", "Ouest", {-33.3883,9.235,-11.5618}, {42.7148,20.47,69.4317}, {}, {}},
			["Graphite_Sud"] = {"graphite", "Sud", {-6.8577,9.235,35.1621}, {75.7305,20.47,27.0253}, {}, {}},
			["Ivoire_Est"] = {"ivoire", "Est", {40.5082,10.16,5.0975}, {19.4708,19.68,66.2573}, {}, {}},
			["Ivoire_Noel"] = {"ivoire", "Noel", {-29.6817,1.06,-18.5472}, {7.6,1.48,7.6}, {}, {}},
			["Ivoire_Nord"] = {"ivoire", "Nord", {7.3023,10.3,-36.1365}, {68.6403,19.4,16.4271}, {}, {}},
			["Ivoire_Ouest"] = {"ivoire", "Ouest", {-31.5539,10.16,-10.8969}, {39.5508,19.68,66.6926}, {}, {}},
			["Ivoire_Sud"] = {"ivoire", "Sud", {-6.6122,10.3,35.3574}, {75.0985,19.4,25.9853}, {}, {}},
			["Joint_Est"] = {"joint", "Est", {44.134,9.5,6.2817}, {27.5485,21,75.2557}, {}, {}},
			["Joint_Nord"] = {"joint", "Nord", {9.644,9.5,-39.755}, {75.3237,21,24.49}, {}, {}},
			["Joint_Ouest"] = {"joint", "Ouest", {-42.7665,9.5,-12.5031}, {32.4549,21,75.547}, {}, {}},
			["Joint_Sud"] = {"joint", "Sud", {-7.6265,9.5,38.8979}, {86.0759,21,34.2127}, {}, {}},
			["Marbre_Centre"] = {"marbre", "Centre", {0,0.25,-0}, {37.2,1.5,37.2}, {}, {}},
			["Marbre_Est"] = {"marbre", "Est", {33.7624,-0.0225,-1.1206}, {10.8963,0.055,22.7831}, {}, {}},
			["Marbre_Ouest"] = {"marbre", "Ouest", {-29.2428,-0.0225,-1.0069}, {19.387,0.055,30.5421}, {}, {}},
			["Neon_Bounty"] = {"neon_bounty", "Ouest", {-23.1447,1.58,-22.0133}, {9.2885,3.26,21.9885}, {}, {}},
			["Neon_Boutique"] = {"neon_boutique", "Est", {33.9421,9.385,10.299}, {29.9626,18.87,16.4125}, {}, {}},
			["Neon_Chaud_Centre"] = {"led_chaud", "Centre", {0,0.977,-0}, {29.4,0.054,29.4}, {}, {}},
			["Neon_Chaud_Est"] = {"led_chaud", "Est", {40.3456,9.925,5.0972}, {19.7135,18.79,66.1429}, {}, {}},
			["Neon_Chaud_Nord"] = {"led_chaud", "Nord", {7.2985,10.175,-35.9891}, {68.5327,19.29,16.6618}, {}, {}},
			["Neon_Chaud_Ouest"] = {"led_chaud", "Ouest", {-33.8463,9.635,-10.8963}, {34.8836,19.37,66.58}, {}, {}},
			["Neon_Chaud_Sud"] = {"led_chaud", "Sud", {-6.6137,9.685,35.2251}, {74.9851,19.27,26.1898}, {}, {}},
			["Neon_Classe"] = {"neon_classe", "Nord", {25.8455,9.3084,-28.7058}, {26.0066,19.3333,28.569}, {}, {}},
			["Neon_Grille"] = {"neon_grille", "Grille", {31.6729,4.1469,-35.7891}, {7.9101,8.7062,6.6713}, {}, {}},
			["Neon_Inventaire"] = {"neon_inventaire", "Ouest", {-34.7027,8.96,14.1021}, {32.5374,18.02,16.4541}, {}, {}},
			["Neon_Jouer"] = {"neon_jouer", "Nord", {3.025,8.21,-34.69}, {24.95,16.52,30.58}, {}, {}},
			["Neon_Noel"] = {"neon_noel", "Noel", {-26.7237,1.13,-16.2125}, {13.2159,2.36,11.9693}, {}, {}},
			["Neon_Outlaw"] = {"neon_outlaw", "Ouest", {-32.2423,1.58,-10.1922}, {16.9878,3.26,9.0091}, {}, {}},
			["Neon_Passe"] = {"neon_passe", "Est", {33.4873,9.425,-14.8174}, {30.1292,18.95,17.9935}, {}, {}},
			["Neon_Starter"] = {"neon_starter", "Ouest", {-31.9739,1.58,-6.1047}, {19.5667,3.26,22.4366}, {}, {}},
			["Neon_Vault"] = {"neon_vault", "Ouest", {-16.9182,1.58,-26.7028}, {9.9794,3.26,23.9147}, {}, {}},
			["Pierre_Centre"] = {"pierre", "Centre", {-0.5605,-0,2}, {116.9398,2,107.4}, {}, {}},
			["Portail_Jouer_Lame_1"] = {"champagne", "Portail", {2.7267,10.9775,-43.285}, {6.752,12.7551,0.43}, {}, {}},
			["Portail_Jouer_Lame_2"] = {"ivoire", "Portail", {-4.92,8.4841,-43.7}, {11.4919,7.7682,0.36}, {}, {}},
			["Portail_Jouer_Lame_3"] = {"champagne", "Portail", {-5.8472,3.2062,-43.285}, {11.6944,9.1862,0.43}, {}, {}},
			["Portail_Jouer_Lame_4"] = {"ivoire", "Portail", {-2.7267,-1.7776,-43.7}, {6.752,12.7551,0.36}, {}, {}},
			["Portail_Jouer_Lame_5"] = {"champagne", "Portail", {4.92,0.7159,-43.285}, {11.4919,7.7682,0.43}, {}, {}},
			["Portail_Jouer_Lame_6"] = {"ivoire", "Portail", {5.8472,5.9938,-43.7}, {11.6944,9.1862,0.36}, {}, {}},
			["Portail_Jouer_Voyant"] = {"neon_voyant", "Portail", {0,6.0624,-42.565}, {16,13.0751,0.17}, {}, {}},
			["Vegetal_Est"] = {"vegetal", "Est", {43.7514,3.8299,-14.2425}, {8.5761,4.7599,23.2266}, {}, {}},
			["Vegetal_Nord"] = {"vegetal", "Nord", {-0.0118,3.7999,-41.7787}, {41.8649,4.6998,1.4981}, {}, {}},
			["Vegetal_Ouest"] = {"vegetal", "Ouest", {-48.923,3.7179,-4.1739}, {1.6351,4.5357,2.5397}, {}, {}},
			["Verre_Ouest"] = {"verre", "Ouest", {-39.1799,5.2,-10.9494}, {22.5896,9.8,64.8491}, {}, {}}
		},
		cols = {
			{"b", {0,-1,2}, {124,2,116}, {0,0,0}, "Col_pierre", "pierre", "Sol", "", "Lobby", {}},
			{"c", {0,0.5,0}, {1,30,30}, {0,0,90}, "Col_pierre", "pierre", "Place", "", "Lobby", {}},
			{"w", {16.8,0.5,0}, {5.093,1,3.6}, {0,-90,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {16.228,0.5,-4.348}, {5.093,1,3.6}, {0,-75,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {14.549,0.5,-8.4}, {5.093,1,3.6}, {0,-60,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {11.879,0.5,-11.879}, {5.093,1,3.6}, {0,-45,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {8.4,0.5,-14.549}, {5.093,1,3.6}, {0,-30,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {4.348,0.5,-16.228}, {5.093,1,3.6}, {0,-15,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {0,0.5,-16.8}, {5.093,1,3.6}, {0,0,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-4.348,0.5,-16.228}, {5.093,1,3.6}, {0,15,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-8.4,0.5,-14.549}, {5.093,1,3.6}, {0,30,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-11.879,0.5,-11.879}, {5.093,1,3.6}, {0,45,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-14.549,0.5,-8.4}, {5.093,1,3.6}, {0,60,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-16.228,0.5,-4.348}, {5.093,1,3.6}, {0,75,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-16.8,0.5,0}, {5.093,1,3.6}, {0,90,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-16.228,0.5,4.348}, {5.093,1,3.6}, {0,105,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-14.549,0.5,8.4}, {5.093,1,3.6}, {0,120,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-11.879,0.5,11.879}, {5.093,1,3.6}, {0,135,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-8.4,0.5,14.549}, {5.093,1,3.6}, {0,150,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {-4.348,0.5,16.228}, {5.093,1,3.6}, {0,165,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {0,0.5,16.8}, {5.093,1,3.6}, {0,180,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {4.348,0.5,16.228}, {5.093,1,3.6}, {0,-165,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {8.4,0.5,14.549}, {5.093,1,3.6}, {0,-150,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {11.879,0.5,11.879}, {5.093,1,3.6}, {0,-135,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {14.549,0.5,8.4}, {5.093,1,3.6}, {0,-120,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"w", {16.228,0.5,4.348}, {5.093,1,3.6}, {0,-105,0}, "Col_marbre", "marbre", "Place", "", "Lobby", {}},
			{"b", {-2.39,9,-51}, {50.455,22,2}, {0,0,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-17.609,9,-47}, {20.018,22,6}, {0,0,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {0,16,-47}, {15.2,8,6}, {0,0,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {15.219,9,-47}, {15.238,22,6}, {0,0,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {35.996,9,-40.941}, {26.211,22,3}, {0,-40,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {26.375,9,-43.792}, {7.806,22,5}, {0,-40,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {33.424,14.45,-37.877}, {10.6,11.1,5}, {0,-40,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {40.474,9,-31.961}, {7.806,22,5}, {0,-40,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-19.6,0.8,-41.7}, {2.8,1.6,1.6}, {0,0,0}, "Col_graphite", "graphite", "Jouer", "", "Lobby", {}},
			{"b", {19.6,0.8,-41.7}, {2.8,1.6,1.6}, {0,0,0}, "Col_graphite", "graphite", "Jouer", "", "Lobby", {}},
			{"b", {-10.7,10,-43.45}, {10.6,20,1.7}, {0,0,0}, "Col_graphite", "graphite", "Jouer", "", "Lobby", {}},
			{"b", {0,15.5,-43.45}, {10.8,9,1.7}, {0,0,0}, "Col_graphite", "graphite", "Jouer", "", "Lobby", {}},
			{"b", {10.7,10,-43.45}, {10.6,20,1.7}, {0,0,0}, "Col_graphite", "graphite", "Jouer", "", "Lobby", {}},
			{"b", {-6.55,6,-47.25}, {2.3,12,5.9}, {0,0,0}, "Col_graphite", "graphite", "Jouer", "", "Lobby", {}},
			{"b", {6.55,6,-47.25}, {2.3,12,5.9}, {0,0,0}, "Col_graphite", "graphite", "Jouer", "", "Lobby", {}},
			{"b", {26.957,10,-39.192}, {4.4,20,1.9}, {0,-40,0}, "Col_graphite", "graphite", "Classe", "", "Lobby", {}},
			{"b", {31.4,14.1,-35.464}, {7.2,11.8,1.9}, {0,-40,0}, "Col_graphite", "graphite", "Classe", "", "Lobby", {}},
			{"b", {35.843,10,-31.735}, {4.4,20,1.9}, {0,-40,0}, "Col_graphite", "graphite", "Classe", "", "Lobby", {}},
			{"b", {30.138,4.45,-40.961}, {1.8,8.9,4.9}, {0,-40,0}, "Col_graphite", "graphite", "Classe", "", "Lobby", {}},
			{"b", {37.032,4.45,-35.176}, {1.8,8.9,4.9}, {0,-40,0}, "Col_graphite", "graphite", "Classe", "", "Lobby", {}},
			{"b", {31.4,4.3,-35.464}, {7.3,8.6,1.9}, {0,-40,0}, "Col_champagne", "champagne", "Grille", "", "Lobby", {}},
			{"b", {49.455,9,-16.069}, {28.728,22,8}, {0,-72,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {54.176,9,12.125}, {26.045,22,1}, {0,-104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {53.043,9,0.134}, {3.323,22,7}, {0,-104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {50.295,16.65,11.158}, {19.4,6.7,7}, {0,-104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {47.546,9,22.182}, {3.323,22,7}, {0,-104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {41.623,9,33.783}, {21.612,22,4.8}, {0,-130,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {44.378,9,24.276}, {3.506,22,3.2}, {0,-130,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {38.559,18.95,31.211}, {14.6,2.1,3.2}, {0,-130,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {32.74,9,38.146}, {3.506,22,3.2}, {0,-130,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"c", {38.042,3.45,-12.361}, {6.9,6.5,6.5}, {0,0,90}, "Col_ivoire", "ivoire", "Passe", "", "Lobby", {}},
			{"b", {40.38,0.8,-24.581}, {2.8,1.6,1.6}, {0,-72,0}, "Col_graphite", "graphite", "Passe", "", "Lobby", {}},
			{"b", {47.117,0.8,-3.848}, {2.8,1.6,1.6}, {0,-72,0}, "Col_graphite", "graphite", "Passe", "", "Lobby", {}},
			{"b", {25.93,9,45.107}, {16.424,22,8}, {0,-152,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {12.58,9,50.455}, {12.987,22,8}, {0,-166,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {0,9,52}, {12.987,22,8}, {0,180,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-12.58,9,50.455}, {12.987,22,8}, {0,166,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-25.93,9,45.107}, {16.424,22,8}, {0,152,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-40.397,9,32.754}, {21.612,22,8}, {0,130,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {10.137,0.75,40.655}, {8,1.5,2.2}, {0,-166,0}, "Col_bois", "bois", "Classements", "", "Lobby", {}},
			{"b", {-10.137,0.75,40.655}, {8,1.5,2.2}, {0,166,0}, "Col_bois", "bois", "Classements", "", "Lobby", {}},
			{"b", {-54.816,9,9.972}, {30.533,22,0.8}, {0,104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-47.433,9,23.051}, {1.582,22,7.2}, {0,104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-49.438,15.2,15.006}, {15,9.6,7.2}, {0,104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-52.94,9,0.96}, {13.952,22,7.2}, {0,104,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-52.996,9,-18.713}, {23.538,22,3.6}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-52.799,9,-7.559}, {2.71,22,4.4}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-51.446,-1.05,-11.276}, {5.2,1.9,4.4}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-51.446,13.85,-11.276}, {5.2,12.3,4.4}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-50.352,9,-14.283}, {1.2,22,4.4}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-49.257,-1.05,-17.29}, {5.2,1.9,4.4}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-49.257,13.85,-17.29}, {5.2,12.3,4.4}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-46.79,9,-24.068}, {9.228,22,4.4}, {0,70,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-39.644,9,-39.851}, {24.711,22,3.6}, {0,46,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-39.157,9,-34.597}, {17.828,22,4.4}, {0,46,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-31.159,-1.05,-42.879}, {5.2,1.9,4.4}, {0,46,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-31.159,13.85,-42.879}, {5.2,12.3,4.4}, {0,46,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-28.768,9,-45.355}, {1.683,22,4.4}, {0,46,0}, "Col_mur", "mur", "Enceinte", "", "Lobby", {}},
			{"b", {-46.164,5.2,14.189}, {15,10.4,0.45}, {0,104,0}, "Col_verre", "verre", "Inventaire", "", "Lobby", {}},
			{"b", {-47.053,0.75,1.013}, {7.2,1.5,2.2}, {0,104,0}, "Col_bois", "bois", "Inventaire", "", "Lobby", {}},
			{"b", {-48.868,0.8,-4.203}, {2.8,1.6,1.6}, {0,104,0}, "Col_graphite", "graphite", "Inventaire", "", "Lobby", {}},
			{"b", {-49.59,3.8,-10.6}, {5.2,7.8,0.45}, {0,70,0}, "Col_verre", "verre", "Caisses", "", "Lobby", {}},
			{"b", {-47.401,3.8,-16.614}, {5.2,7.8,0.45}, {0,70,0}, "Col_verre", "verre", "Caisses", "", "Lobby", {}},
			{"b", {-29.738,3.8,-41.507}, {5.2,7.8,0.45}, {0,46,0}, "Col_verre", "verre", "Caisses", "", "Lobby", {}},
			{"c", {-38.457,3.35,1.814}, {6.7,7,7}, {0,0,90}, "Col_ivoire", "ivoire", "Caisses", "", "Lobby", {}},
			{"c", {-37.436,3.35,-8.988}, {6.7,7,7}, {0,0,90}, "Col_ivoire", "ivoire", "Caisses", "", "Lobby", {}},
			{"c", {-29.682,3.5,-18.547}, {7,7.7,7.7}, {0,0,90}, "Col_ivoire", "ivoire", "Noel", "", "Lobby", {}},
			{"c", {-24.489,3.35,-29.708}, {6.7,7,7}, {0,0,90}, "Col_ivoire", "ivoire", "Caisses", "", "Lobby", {}},
			{"c", {-15.229,3.35,-35.36}, {6.7,7,7}, {0,0,90}, "Col_ivoire", "ivoire", "Caisses", "", "Lobby", {}}
		},
		marqs = {
			{"Marqueur_Spawn_1", "Lobby", {0,1,-7.6}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_2", "Lobby", {6.582,1,-3.8}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_3", "Lobby", {6.582,1,3.8}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_4", "Lobby", {0,1,7.6}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_5", "Lobby", {-6.582,1,3.8}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_6", "Lobby", {-6.582,1,-3.8}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_7", "Lobby", {5.75,1,-9.959}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_8", "Lobby", {11.5,1,0}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_9", "Lobby", {5.75,1,9.959}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_10", "Lobby", {-5.75,1,9.959}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_11", "Lobby", {-11.5,1,0}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Spawn_12", "Lobby", {-5.75,1,-9.959}, {2,1,2}, {0,0,-1}, false, false, {}},
			{"Marqueur_Zone_Jouer", "Lobby", {0,0,-36.8}, {1,1,1}, {0,0,-1}, false, false, {}},
			{"Portail_Jouer", "Lobby", {0,4,-41}, {10.4,8,3}, {0,0,-1}, false, false, {}},
			{"Portail_Jouer_Vortex", "Lobby", {0,4.6,-44.25}, {14.6,14.6,0.2}, {0,0,1}, false, false, {["Rayon"] = 7.2, ["SousLeSol"] = 2.6}},
			{"Portail_Jouer_Barriere", "Lobby", {0,5.65,-43.53}, {11,11.3,0.7}, {0,0,1}, false, false, {}},
			{"Lumiere_Portail_Jouer", "Lobby", {0,5.6,-41.4}, {1,1,1}, {0,0,1}, false, false, {["Portee"] = 16}},
			{"Marqueur_Pivot_Lame_1", "Lobby", {1.028,16.355,-43.35}, {0.4,0.4,0.4}, {-0.0872,-0.9962,0}, {0,0,1}, false, {["Lame"] = "Portail_Jouer_Lame_1", ["OuvertureAxe"] = Vector3.new(0, 1, 0), ["OuvertureAngle"] = 50, ["OuvertureDuree"] = 0.9, ["OuvertureDecalage"] = 0}},
			{"Marqueur_Pivot_Lame_2", "Lobby", {-9.666,11.368,-43.73}, {0.4,0.4,0.4}, {0.8192,-0.5736,0}, {0,0,1}, false, {["Lame"] = "Portail_Jouer_Lame_2", ["OuvertureAxe"] = Vector3.new(0, 1, 0), ["OuvertureAngle"] = 50, ["OuvertureDuree"] = 0.9, ["OuvertureDecalage"] = 0}},
			{"Marqueur_Pivot_Lame_3", "Lobby", {-10.694,-0.387,-43.35}, {0.4,0.4,0.4}, {0.9063,0.4226,0}, {0,0,1}, false, {["Lame"] = "Portail_Jouer_Lame_3", ["OuvertureAxe"] = Vector3.new(0, 1, 0), ["OuvertureAngle"] = 50, ["OuvertureDuree"] = 0.9, ["OuvertureDecalage"] = 0}},
			{"Marqueur_Pivot_Lame_4", "Lobby", {-1.028,-7.155,-43.73}, {0.4,0.4,0.4}, {0.0872,0.9962,0}, {0,0,1}, false, {["Lame"] = "Portail_Jouer_Lame_4", ["OuvertureAxe"] = Vector3.new(0, 1, 0), ["OuvertureAngle"] = 50, ["OuvertureDuree"] = 0.9, ["OuvertureDecalage"] = 0}},
			{"Marqueur_Pivot_Lame_5", "Lobby", {9.666,-2.168,-43.35}, {0.4,0.4,0.4}, {-0.8192,0.5736,0}, {0,0,1}, false, {["Lame"] = "Portail_Jouer_Lame_5", ["OuvertureAxe"] = Vector3.new(0, 1, 0), ["OuvertureAngle"] = 50, ["OuvertureDuree"] = 0.9, ["OuvertureDecalage"] = 0}},
			{"Marqueur_Pivot_Lame_6", "Lobby", {10.694,9.587,-43.73}, {0.4,0.4,0.4}, {-0.9063,-0.4226,0}, {0,0,1}, false, {["Lame"] = "Portail_Jouer_Lame_6", ["OuvertureAxe"] = Vector3.new(0, 1, 0), ["OuvertureAngle"] = 50, ["OuvertureDuree"] = 0.9, ["OuvertureDecalage"] = 0}},
			{"Marqueur_Zone_Classe", "Lobby", {27.961,0,-31.365}, {1,1,1}, {0.6428,0,-0.766}, false, false, {}},
			{"Portail_Classe", "Lobby", {33.232,4,-37.647}, {7,8,3}, {0.6428,0,-0.766}, false, false, {}},
			{"Portail_Classe_Vortex", "Lobby", {31.432,3.4,-35.502}, {10.2,10.2,0.2}, {-0.6428,0,0.766}, false, false, {["Rayon"] = 5, ["SousLeSol"] = 1.6}},
			{"Socle_Wyrmfire", "Lobby", {38.042,5.4,-12.361}, {1,1,1}, {-0.9511,0,0.309}, false, false, {}},
			{"Rond_Passe", "Lobby", {30.814,-0.1,-10.012}, {7.6,0.2,7.6}, {0.9511,0,-0.309}, false, false, {["Diametre"] = 7.6, ["Zone"] = "Passe", ["Menu"] = "passe"}},
			{"Marqueur_Zone_Passe", "Lobby", {30.814,0,-10.012}, {1,1,1}, {0.9511,0,-0.309}, false, false, {}},
			{"Rond_Boutique", "Lobby", {36.711,-0.1,7.771}, {7.6,0.2,7.6}, {0.9703,0,0.2419}, false, false, {["Diametre"] = 7.6, ["Zone"] = "Boutique", ["Menu"] = "boutique"}},
			{"Marqueur_Zone_Boutique", "Lobby", {36.711,0,7.771}, {1,1,1}, {0.9703,0,0.2419}, false, false, {}},
			{"Marqueur_Zone_Classements", "Lobby", {0,0,39}, {1,1,1}, {0,0,1}, false, false, {}},
			{"Presentoir_Arme", "Lobby", {-49.826,5.9,15.103}, {1,1,1}, {0.9703,0,-0.2419}, false, false, {}},
			{"Presentoir_Couteau", "Lobby", {-47.525,5.6,19.785}, {1,1,1}, {0.9703,0,-0.2419}, false, false, {}},
			{"Presentoir_Collection", "Lobby", {-49.993,5.6,9.888}, {1,1,1}, {0.9703,0,-0.2419}, false, false, {}},
			{"Marqueur_Pivot_Soleil_Inventaire", "Lobby", {-52.446,5.9,15.756}, {0.4,0.4,0.4}, {0,1,0}, {0.9703,0,-0.2419}, false, {["Piece"] = "Anim_Soleil_Inventaire", ["Axe"] = Vector3.new(0, 1, 0), ["Angle"] = 360, ["Deplacement"] = Vector3.new(0, 0, 0), ["Duree"] = 40, ["VaEtVient"] = false, ["Phase"] = 0}},
			{"Marqueur_Lobby_Lumiere_Vitrine", "Lobby", {-49.05,9,14.909}, {0.4,0.4,0.4}, {0.9703,0,-0.2419}, false, false, {}},
			{"Rond_Inventaire", "Lobby", {-36.436,-0.1,11.764}, {7.6,0.2,7.6}, {-0.9703,0,0.2419}, false, false, {["Diametre"] = 7.6, ["Zone"] = "Inventaire", ["Menu"] = "inventaire"}},
			{"Marqueur_Zone_Inventaire", "Lobby", {-36.436,0,11.764}, {1,1,1}, {-0.9703,0,0.2419}, false, false, {}},
			{"Deco_Caisse_1", "Lobby", {-51.54,2.502,-11.31}, {3.825,2.805,3.06}, {0.9397,0,0.342}, false, 250, {["Type"] = "Starter", ["Echelle"] = 0.85, ["Pile"] = 1, ["Niveau"] = 0}},
			{"Deco_Caisse_2", "Lobby", {-51.499,5.348,-11.423}, {3.825,2.805,3.06}, {0.9744,0,0.225}, false, 257, {["Type"] = "Outlaw", ["Echelle"] = 0.85, ["Pile"] = 1, ["Niveau"] = 1}},
			{"Deco_Caisse_3", "Lobby", {-49.351,2.502,-17.324}, {3.825,2.805,3.06}, {0.9397,0,0.342}, false, 250, {["Type"] = "Bounty", ["Echelle"] = 0.85, ["Pile"] = 2, ["Niveau"] = 0}},
			{"Deco_Caisse_4", "Lobby", {-49.31,5.348,-17.437}, {3.825,2.805,3.06}, {0.9744,0,0.225}, false, 257, {["Type"] = "Vault", ["Echelle"] = 0.85, ["Pile"] = 2, ["Niveau"] = 1}},
			{"Deco_Caisse_5", "Lobby", {-31.231,2.502,-42.949}, {3.825,2.805,3.06}, {0.7193,0,0.6947}, false, 226, {["Type"] = "Outlaw", ["Echelle"] = 0.85, ["Pile"] = 3, ["Niveau"] = 0}},
			{"Deco_Caisse_6", "Lobby", {-31.147,5.348,-43.035}, {3.825,2.805,3.06}, {0.7986,0,0.6018}, false, 233, {["Type"] = "Starter", ["Echelle"] = 0.85, ["Pile"] = 3, ["Niveau"] = 1}},
			{"Socle_Caisse_Starter", "Lobby", {-38.457,3.2,1.814}, {1,1,1}, {0.9989,0,-0.0471}, false, false, {["Caisse"] = "Starter"}},
			{"Socle_Caisse_Outlaw", "Lobby", {-37.436,3.2,-8.988}, {1,1,1}, {0.9724,0,0.2334}, false, false, {["Caisse"] = "Outlaw"}},
			{"Socle_Caisse_Noel", "Lobby", {-29.682,2.3,-18.547}, {1,1,1}, {0.848,0,0.5299}, false, false, {["Caisse"] = "Noel"}},
			{"Socle_Caisse_Bounty", "Lobby", {-24.489,3.2,-29.708}, {1,1,1}, {0.6361,0,0.7716}, false, false, {["Caisse"] = "Bounty"}},
			{"Socle_Caisse_Vault", "Lobby", {-15.229,3.2,-35.36}, {1,1,1}, {0.3955,0,0.9184}, false, false, {["Caisse"] = "Vault"}},
			{"Rond_Caisses", "Lobby", {-22.049,-0.1,-13.778}, {7.6,0.2,7.6}, {-0.848,0,-0.5299}, false, false, {["Diametre"] = 7.6, ["Zone"] = "Caisses", ["Menu"] = "caisses"}},
			{"Marqueur_Zone_Caisses", "Lobby", {-22.049,0,-13.778}, {1,1,1}, {-0.848,0,-0.5299}, false, false, {}},
			{"Portail_Jouer_Ecran", "Lobby", {12.2,4.9,-42}, {6.4,3.6,0.2}, {0,0,1}, false, false, {}},
			{"Enseigne_Jouer", "Lobby", {0,14.45,-41.85}, {18,3.2,0.2}, {0,0,1}, false, false, {}},
			{"Enseigne_Titre", "Lobby", {0,18,-41.85}, {30,2.8,0.2}, {0,0,1}, false, false, {}},
			{"Enseigne_Classe", "Lobby", {30.307,11,-34.161}, {14,3.2,0.2}, {-0.6428,0,0.766}, false, false, {}},
			{"Ecran_Classe", "Lobby", {30.403,15.95,-34.276}, {10.4,5.85,0.2}, {-0.6428,0,0.766}, false, false, {}},
			{"Tableau_Passe", "Lobby", {45.08,5.2,-14.647}, {15,7.6,0.2}, {-0.9511,0,0.309}, false, false, {}},
			{"Enseigne_Passe", "Lobby", {44.937,11,-14.601}, {18,3,0.2}, {-0.9511,0,0.309}, false, false, {}},
			{"Ecran_Passe", "Lobby", {45.413,15.875,-14.756}, {10.4,5.85,0.2}, {-0.9511,0,0.309}, false, false, {}},
			{"Enseigne_Boutique", "Lobby", {46.171,16.9,10.13}, {16,3,0.2}, {-0.9703,0,-0.2419}, false, false, {}},
			{"Tableau_Classe", "Lobby", {22.14,7.65,41.64}, {9,12.2,0.2}, {-0.4695,0,-0.8829}, false, false, {}},
			{"Tableau_Kills", "Lobby", {11.409,7.65,45.759}, {9,12.2,0.2}, {-0.2419,0,-0.9703}, false, false, {}},
			{"Tableau_Serie", "Lobby", {0,7.65,47.16}, {9,12.2,0.2}, {0,0,-1}, false, false, {}},
			{"Tableau_Victoires", "Lobby", {-11.409,7.65,45.759}, {9,12.2,0.2}, {0.2419,0,-0.9703}, false, false, {}},
			{"Tableau_SuiteVictoires", "Lobby", {-22.14,7.65,41.64}, {9,12.2,0.2}, {0.4695,0,-0.8829}, false, false, {}},
			{"Enseigne_Classements", "Lobby", {0,16.6,45.25}, {26,3.4,0.2}, {0,0,-1}, false, false, {}},
			{"Enseigne_Inventaire", "Lobby", {-45.217,15.85,13.954}, {16,3.4,0.2}, {0.9703,0,-0.2419}, false, false, {}},
			{"Enseigne_Caisses", "Lobby", {-47.169,15.85,-14.401}, {16,3.4,0.2}, {0.9397,0,0.342}, false, false, {}},
			{"Ecran_Noel", "Lobby", {-31.272,15.875,-39.235}, {10.4,5.85,0.2}, {0.7193,0,0.6947}, false, false, {["Secteur"] = "Noel"}}
		},
		lums = {
			{"PointLight", "Marqueur_Lobby_Lumiere_Vitrine", {255,226,190}, 14, 1.3, 90, "Front", false}
		},
	},
	{
		nom = "Boutique", cubes = false, ancres = {"Boutique_Champagne", "Boutique_Pierre", "Boutique_Or"},
		parts = {
			["Anim_Boutique_Halo"] = {"champagne", "", {49.8095,4.8,11.0368}, {4.8989,1.32,5.0299}, {["AnimePar"] = "LobbyBoutique3D", ["Pivot"] = "Marqueur_Pivot_Boutique_Halo"}, {}},
			["Boutique_Bois"] = {"bois", "", {49.6507,6.37,10.8744}, {11.8644,13.14,19.8109}, {}, {}},
			["Boutique_Champagne"] = {"champagne", "", {48.9886,7.44,10.2022}, {10.8915,15.28,21.5405}, {}, {}},
			["Boutique_Graphite"] = {"graphite", "", {49.6155,7.4,10.2606}, {12.684,15.2,21.7149}, {}, {}},
			["Boutique_Ivoire"] = {"ivoire", "", {50.3189,6.875,11.1638}, {11.415,12.85,20.4833}, {}, {}},
			["Boutique_LedChaud"] = {"led_chaud", "", {49.5233,6.87,10.929}, {8.9534,12.3,19.2307}, {["Ombre"] = false}, {}},
			["Boutique_Or"] = {"or", "", {52.3349,3.525,11.7287}, {5.5945,1.05,17.89}, {}, {}},
			["Boutique_Pierre"] = {"pierre", "", {50.2364,0.15,11.1432}, {11.2432,0.7,19.8963}, {}, {}},
			["Boutique_Verre"] = {"verre", "", {49.7283,4.84,10.9665}, {11.2254,7.76,19.7109}, {}, {}},
			["Neon_Boutique"] = {"neon_boutique", "", {47.4548,6.71,10.0673}, {7.969,13.82,19.458}, {["Ombre"] = false}, {}}
		},
		cols = {
			{"b", {48.999,8,0.297}, {1.65,16,1.37}, {0,256,0}, "Col_Boutique", "", "", "", "Boutique", {["Role"] = "montant_gauche"}},
			{"b", {44.051,8,20.139}, {1.65,16,1.37}, {0,256,0}, "Col_Boutique", "", "", "", "Boutique", {["Role"] = "montant_droit"}},
			{"b", {46.525,14.5,10.218}, {18.8,3,1.37}, {0,256,0}, "Col_Boutique", "", "", "", "Boutique", {["Role"] = "linteau"}},
			{"b", {46.413,1.625,10.19}, {18.8,3.25,0.96}, {0,256,0}, "Col_Boutique", "", "", "", "Boutique", {["Role"] = "garde_corps"}},
			{"b", {46.413,8.125,10.19}, {18.8,9.75,0.4}, {0,256,0}, "Col_Boutique", "", "", "", "Boutique", {["Role"] = "vitre_invisible"}}
		},
		marqs = {
			{"Marqueur_Boutique_Sol", "Boutique", {45.831,14,10.045}, {0.4,0.4,0.4}, {-0.5409,-0.8302,-0.1349}, false, false, {["Role"] = "lumiere_sol", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Spot", "Boutique", {49.81,12.7,11.037}, {0.4,0.4,0.4}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "lumiere_vedette", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Lumiere", "Boutique", {48.063,11.4,10.601}, {0.4,0.4,0.4}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "lumiere_niche", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Ecran", "Boutique", {52.827,9.4,11.789}, {10,5.625,0.2}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "ecran", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Etagere_G1", "Boutique", {54.068,6.82,4.292}, {3.15,2.6,1.7}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "etagere", ["Cote"] = "G", ["Niveau"] = 1, ["Contenu"] = "caisse", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Etagere_G2", "Boutique", {54.068,10.02,4.292}, {3.15,2.6,1.7}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "etagere", ["Cote"] = "G", ["Niveau"] = 2, ["Contenu"] = "caisse", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Etagere_D1", "Boutique", {50.403,6.82,18.992}, {3.15,2.6,1.7}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "etagere", ["Cote"] = "D", ["Niveau"] = 1, ["Contenu"] = "arme", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Etagere_D2", "Boutique", {50.403,10.02,18.992}, {3.15,2.6,1.7}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "etagere", ["Cote"] = "D", ["Niveau"] = 2, ["Contenu"] = "arme", ["Stand"] = "Boutique"}},
			{"Marqueur_Boutique_Vedette", "Boutique", {49.81,4.8,11.037}, {3.4,3.4,3.4}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "vedette", ["Socle"] = 2.9, ["Stand"] = "Boutique"}},
			{"Marqueur_Pivot_Boutique_Halo", "Boutique", {49.81,4.8,11.037}, {0.4,0.4,0.4}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "pivot_halo", ["Inclinaison"] = 14, ["Stand"] = "Boutique", ["Piece"] = "Anim_Boutique_Halo"}},
			{"Marqueur_Boutique_Balayage", "Boutique", {46.297,2.025,10.161}, {18.5,2.1,0.1}, {-0.9703,0,-0.2419}, false, false, {["Role"] = "balayage", ["Stand"] = "Boutique"}}
		},
		lums = {
			{"SpotLight", "Marqueur_Boutique_Spot", {255,236,214}, 14, 3, 48, "Bottom", false},
			{"PointLight", "Marqueur_Boutique_Lumiere", {255,214,170}, 18, 1.1, 90, "Front", false},
			{"SurfaceLight", "Marqueur_Boutique_Ecran", {150,190,255}, 10, 0.9, 110, "Front", false},
			{"SpotLight", "Marqueur_Boutique_Sol", {255,196,80}, 24, 1.4, 50, "Front", false}
		},
	},
	{
		nom = "Dome", cubes = false, ancres = {"Dome_Bois", "Dome_Neige", "Anim_Dome_Cristal"},
		parts = {
			["Anim_Dome_Anneau2"] = {"champagne", "", {0,37.5,-0}, {15.3765,7.3588,16.52}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Anim_Dome_Anneau2_Neon"] = {"led_chaud", "", {0,37.5,-0}, {14.749,6.9036,15.94}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Anim_Dome_Anneau3"] = {"champagne", "", {0,37.5,-0}, {11.4868,7.4448,10.4963}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Anim_Dome_Anneau3_Neon"] = {"led_chaud", "", {0,37.5,-0}, {10.9386,6.9567,9.9437}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Anim_Dome_Cristal"] = {"givre", "", {0,37.3,-0}, {1.9919,4.6,2.3}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 0.25}},
			["Anim_Dome_Cristal_Coeur"] = {"led_glace", "", {0,37.404,-0}, {0.9561,2.208,1.104}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Dome_Bois"] = {"bois", "", {-0.5624,26.11,2}, {118.607,0.22,109}, {}, {CastShadow = true, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Dome_Champagne"] = {"champagne", "", {0,39.65,-0}, {86.12,28.2,86.12}, {}, {CastShadow = true, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Dome_Givre"] = {"givre", "", {-0.5429,28.525,2}, {100.9353,16.75,92.04}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 0.25}},
			["Dome_Lumiere"] = {"led_chaud", "", {0,38.045,-0}, {87.3,24.15,87.3}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Dome_Neige"] = {"neige", "", {-0.5613,40.2707,2}, {117.6692,25.7414,108.1}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Dome_Nervures"] = {"graphite", "", {0,38.5349,-0}, {85.768,22.8539,85.768}, {}, {CastShadow = true, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Dome_Structure"] = {"graphite", "", {-0.5627,36.7671,2}, {118.8571,33.5342,109.24}, {}, {CastShadow = true, CanCollide = false, CanQuery = false, CanTouch = false}},
			["Dome_Verre"] = {"verre", "", {-0.5431,36.765,2}, {101.102,33.53,92.2}, {}, {CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 0.7}}
		},
		cols = {
			{"b", {-2.617,38.75,-48.35}, {57.169,38.5,6.3}, {0,-0,0}, "Col_Dome_Mur_Jouer", "", "", "", "Dome", {}},
			{"b", {34.392,38.75,-39.48}, {31.892,38.5,6.3}, {0,-40,0}, "Col_Dome_Mur_Classe", "", "", "", "Dome", {}},
			{"b", {49.788,38.75,-16.177}, {33.829,38.5,6.3}, {0,-72,0}, "Col_Dome_Mur_Passe", "", "", "", "Dome", {}},
			{"b", {51.17,38.75,11.16}, {30.728,38.5,6.3}, {0,-104,0}, "Col_Dome_Mur_Boutique", "", "", "", "Dome", {}},
			{"b", {40.753,38.75,32.874}, {25.601,38.5,6.3}, {0,-130,0}, "Col_Dome_Mur_Podium", "", "", "", "Dome", {}},
			{"b", {26.331,38.75,45.29}, {19.603,38.5,6.3}, {0,-152,0}, "Col_Dome_Mur_T_Classe", "", "", "", "Dome", {}},
			{"b", {12.665,38.75,50.795}, {15.629,38.5,6.3}, {0,-166,0}, "Col_Dome_Mur_T_Kills", "", "", "", "Dome", {}},
			{"b", {-0,38.75,52.35}, {15.629,38.5,6.3}, {0,-180,0}, "Col_Dome_Mur_T_Serie", "", "", "", "Dome", {}},
			{"b", {-12.665,38.75,50.795}, {15.629,38.5,6.3}, {0,166,0}, "Col_Dome_Mur_T_Victoires", "", "", "", "Dome", {}},
			{"b", {-26.331,38.75,45.29}, {19.603,38.5,6.3}, {0,152,0}, "Col_Dome_Mur_T_SuiteVictoires", "", "", "", "Dome", {}},
			{"b", {-40.753,38.75,32.874}, {25.601,38.5,6.3}, {0,130,0}, "Col_Dome_Mur_Fontaine", "", "", "", "Dome", {}},
			{"b", {-51.73,38.75,8.914}, {35.358,38.5,6.3}, {0,104,0}, "Col_Dome_Mur_Inventaire", "", "", "", "Dome", {}},
			{"b", {-51.377,38.75,-17.752}, {28.225,38.5,6.3}, {0,70,0}, "Col_Dome_Mur_Caisses_O", "", "", "", "Dome", {}},
			{"b", {-37.761,38.75,-39.137}, {30.288,38.5,6.3}, {0,46,0}, "Col_Dome_Mur_Caisses_N", "", "", "", "Dome", {}},
			{"b", {-0.564,56.5,2}, {119.649,3,110}, {0,0,0}, "Col_Dome_Couvercle", "", "", "", "Dome", {}}
		},
		marqs = {
			{"Lumiere_Toit_1", "Dome", {13.75,33.6,-23.816}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Portee"] = 24, ["Eclat"] = 0.9}},
			{"Lumiere_Toit_2", "Dome", {27.5,33.6,-0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Portee"] = 24, ["Eclat"] = 0.9}},
			{"Lumiere_Toit_3", "Dome", {13.75,33.6,23.816}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Portee"] = 24, ["Eclat"] = 0.9}},
			{"Lumiere_Toit_4", "Dome", {-13.75,33.6,23.816}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Portee"] = 24, ["Eclat"] = 0.9}},
			{"Lumiere_Toit_5", "Dome", {-27.5,33.6,0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Portee"] = 24, ["Eclat"] = 0.9}},
			{"Lumiere_Toit_6", "Dome", {-13.75,33.6,-23.816}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Portee"] = 24, ["Eclat"] = 0.9}},
			{"Marqueur_Pivot_Dome_Anneau2", "Dome", {0,37.5,-0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Piece"] = "Anim_Dome_Anneau2", ["Axe"] = "0,1,0", ["Angle"] = 360, ["Duree"] = 70}},
			{"Marqueur_Pivot_Dome_Anneau2_Neon", "Dome", {0,37.5,-0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Piece"] = "Anim_Dome_Anneau2_Neon", ["Axe"] = "0,1,0", ["Angle"] = 360, ["Duree"] = 70}},
			{"Marqueur_Pivot_Dome_Anneau3", "Dome", {0,37.5,-0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Piece"] = "Anim_Dome_Anneau3", ["Axe"] = "0,1,0", ["Angle"] = -360, ["Duree"] = 52}},
			{"Marqueur_Pivot_Dome_Anneau3_Neon", "Dome", {0,37.5,-0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Piece"] = "Anim_Dome_Anneau3_Neon", ["Axe"] = "0,1,0", ["Angle"] = -360, ["Duree"] = 52}},
			{"Marqueur_Pivot_Dome_Cristal", "Dome", {0,37.5,-0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Piece"] = "Anim_Dome_Cristal", ["Axe"] = "0,1,0", ["Angle"] = 360, ["Duree"] = 36}},
			{"Marqueur_Pivot_Dome_Cristal_Coeur", "Dome", {0,37.5,-0}, {0.4,0.4,0.4}, {0,0,-1}, false, false, {["Piece"] = "Anim_Dome_Cristal_Coeur", ["Axe"] = "0,1,0", ["Angle"] = 360, ["Duree"] = 36}},
			{"Puits_Lumiere", "Dome", {0,34.8,-0}, {6,0.2,6}, {0,0,-1}, false, false, {}},
			{"Marqueur_Dome_Neige_Haut", "Dome", {0,80,2}, {150,1,150}, {0,0,-1}, false, false, {}},
			{"Marqueur_Dome_Neige_Nord", "Dome", {0,52,-80}, {190,1,34}, {0,0,-1}, false, false, {}},
			{"Marqueur_Dome_Neige_Sud", "Dome", {0,52,82}, {190,1,34}, {0,0,-1}, false, false, {}},
			{"Marqueur_Dome_Neige_Est", "Dome", {80,52,1}, {32,1,128}, {0,0,-1}, false, false, {}},
			{"Marqueur_Dome_Neige_Ouest", "Dome", {-82,52,1}, {34,1,128}, {0,0,-1}, false, false, {}}
		},
		lums = {
			
		},
	},
	{
		nom = "Fontaine", cubes = true, ancres = {"Fontaine_Led_Chaud", "Fontaine_Led_Glace", "Fontaine_Pierre"},
		parts = {
			["Fontaine_Bois"] = {"bois", "", {-33.7403,1.345,27.1683}, {18.1143,0.15,19.2286}, {["Piece"] = "Fontaine"}, {}},
			["Fontaine_Champagne"] = {"champagne", "", {-33.1198,8.36,26.6476}, {16.9499,16.22,17.6229}, {["Piece"] = "Fontaine"}, {}},
			["Fontaine_Graphite"] = {"graphite", "", {-33.3304,8.2,26.8244}, {19.1254,16.4,19.9697}, {["Piece"] = "Fontaine"}, {}},
			["Fontaine_Ivoire"] = {"ivoire", "", {-33.3275,8.5,26.8369}, {19.4526,17,20.3277}, {["Piece"] = "Fontaine"}, {}},
			["Fontaine_Led_Chaud"] = {"led_chaud", "", {-33.2693,8.69,26.7762}, {19.095,17.28,19.9652}, {["Piece"] = "Fontaine"}, {}},
			["Fontaine_Led_Glace"] = {"led_glace", "", {-30.4869,0.33,24.4271}, {10.0022,0.14,11.6797}, {["Piece"] = "Fontaine"}, {}},
			["Fontaine_Pierre"] = {"pierre", "", {-33.4262,0.24,26.9048}, {17.4555,0.04,18.0471}, {["Piece"] = "Fontaine"}, {}}
		},
		cols = {
			{"b", {-36.854,8.2,29.781}, {10,16.4,1.25}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "stele (colonne, dessus 16,4 hors d'atteinte)"}},
			{"b", {-33.244,3.5,32.528}, {1.15,7,0.75}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "pied de la lame gauche"}},
			{"b", {-38.933,3.5,25.749}, {1.15,7,0.75}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "pied de la lame droite"}},
			{"b", {-34.077,0.125,27.451}, {15,0.25,8.5}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "fond du bassin"}},
			{"b", {-29.902,0.13,23.948}, {15,0.26,1}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "fond de la rigole"}},
			{"b", {-30.554,0.565,24.494}, {15,1.13,0.7}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "muret avant (fil d'eau)"}},
			{"b", {-29.328,0.23,23.466}, {17.8,0.46,0.5}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "bordure avant"}},
			{"b", {-33.541,0.37,27.001}, {2.3,0.74,2.3}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "medaillon"}},
			{"b", {-28.538,0.71,33.508}, {1.4,1.42,9.2}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "banc gauche"}},
			{"b", {-24.632,0.23,30.229}, {1.4,0.46,1}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "bordure gauche"}},
			{"b", {-33.009,0.66,34.714}, {2.5,1.32,0.8}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "muret arriere gauche"}},
			{"b", {-39.08,0.71,20.945}, {1.4,1.42,9.2}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "banc droit"}},
			{"b", {-35.173,0.23,17.666}, {1.4,0.46,1}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "bordure droit"}},
			{"b", {-41.044,0.66,25.138}, {2.5,1.32,0.8}, {0,130,0}, "Col_Fontaine", "", "", "", "Fontaine", {["Role"] = "muret arriere droit"}}
		},
		marqs = {
			{"Marqueur_Fontaine_Eau", "Fontaine", {-33.771,1.15,27.194}, {15,0.05,7.7}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "15,0.05,7.7", ["Fond"] = -0.888, ["Role"] = "surface du bassin (le fond = Fond studs plus bas)"}},
			{"Marqueur_Fontaine_Rigole", "Fontaine", {-29.902,0.36,23.948}, {15,0.05,1}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "15,0.05,1", ["Role"] = "surface de la rigole"}},
			{"Marqueur_Fontaine_Lame", "Fontaine", {-36.452,7.86,29.444}, {7.2,13.42,0.05}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "7.2,13.42,0.05", ["Role"] = "lame d'eau du mur (face avant vers la place)"}},
			{"Marqueur_Fontaine_Debord", "Fontaine", {-30.239,0.755,24.231}, {15,0.79,0.05}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "15,0.79,0.05", ["Role"] = "nappe du débordement (face avant vers la place)"}},
			{"Marqueur_Fontaine_Couronne", "Fontaine", {-33.541,1.15,27.001}, {6.6,0.1,6.6}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "6.6,0.1,6.6", ["RayonBuse"] = 0.86, ["RayonChute"] = 3.3, ["Hauteur"] = 5, ["HauteurSalve"] = 6.3, ["Torsion"] = 35, ["Nombre"] = 6, ["AngleDepart"] = 30, ["ChambreZ"] = -0.46, ["ChambreRayon"] = 0.19, ["Role"] = "centre du barillet au niveau de l'eau ; angle 0 = vers la place, 90 = vers la droite"}},
			{"Marqueur_Fontaine_Son", "Fontaine", {-35.341,2.4,28.512}, {1,1,1}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "1,1,1", ["Role"] = "son d'eau en boucle (AudioEmitter)"}},
			{"Marqueur_Fontaine_Lumiere_Source", "Fontaine", {-36.337,14.32,29.347}, {0.4,0.4,0.4}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "0.4,0.4,0.4", ["Type"] = "SpotLight", ["Couleur"] = "255,214,170", ["Portee"] = 16, ["Luminosite"] = 2.4, ["Role"] = "lumière de la fontaine (ondule, coupée en match)", ["Angle"] = 75, ["Face"] = "Bottom"}},
			{"Marqueur_Fontaine_Lumiere_Bassin_G", "Fontaine", {-30.199,0.75,30.985}, {0.4,0.4,0.4}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "0.4,0.4,0.4", ["Type"] = "PointLight", ["Couleur"] = "110,205,255", ["Portee"] = 11, ["Luminosite"] = 1.6, ["Role"] = "lumière de la fontaine (ondule, coupée en match)"}},
			{"Marqueur_Fontaine_Lumiere_Bassin_D", "Fontaine", {-36.884,0.75,23.018}, {0.4,0.4,0.4}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "0.4,0.4,0.4", ["Type"] = "PointLight", ["Couleur"] = "110,205,255", ["Portee"] = 11, ["Luminosite"] = 1.6, ["Role"] = "lumière de la fontaine (ondule, coupée en match)"}},
			{"Marqueur_Fontaine_Lumiere_Couronne", "Fontaine", {-33.541,1.7,27.001}, {0.4,0.4,0.4}, {0.766,0,-0.6428}, false, false, {["Regard"] = "0.766,0,-0.6428", ["Taille"] = "0.4,0.4,0.4", ["Type"] = "PointLight", ["Couleur"] = "170,230,255", ["Portee"] = 9, ["Luminosite"] = 1.1, ["Role"] = "lumière de la fontaine (ondule, coupée en match)"}}
		},
		lums = {
			{"SpotLight", "Marqueur_Fontaine_Lumiere_Source", {255,214,170}, 16, 2.4, 75, "Bottom", false},
			{"PointLight", "Marqueur_Fontaine_Lumiere_Bassin_G", {110,205,255}, 11, 1.6, 90, "Front", false},
			{"PointLight", "Marqueur_Fontaine_Lumiere_Bassin_D", {110,205,255}, 11, 1.6, 90, "Front", false},
			{"PointLight", "Marqueur_Fontaine_Lumiere_Couronne", {170,230,255}, 9, 1.1, 90, "Front", false}
		},
	},
	{
		nom = "Noel", cubes = false, ancres = {"Anim_Etoile_Sapin", "Noel_Rouge", "Noel_Led"},
		parts = {
			["Anim_Etoile_Sapin"] = {"led_or", "Noel", {-37.7381,20.55,-23.5814}, {2.76,2.6,2.76}, {["Secteur"] = "Noel"}, {}},
			["Anim_Noel_Lumieres_1"] = {"led_chaud", "Noel", {-0.488,10.672,-12.0011}, {98.4375,15.3299,63.6178}, {["Secteur"] = "Noel", ["Scintille"] = 1}, {}},
			["Anim_Noel_Lumieres_2"] = {"led_chaud", "Noel", {-0.5397,10.6465,-11.5204}, {99.4379,15.2789,64.5793}, {["Secteur"] = "Noel", ["Scintille"] = 2}, {}},
			["Anim_Noel_Lumieres_3"] = {"led_chaud", "Noel", {-0.5333,10.672,-11.9055}, {98.9457,15.3299,63.809}, {["Secteur"] = "Noel", ["Scintille"] = 3}, {}},
			["Noel_Champagne"] = {"champagne", "Noel", {-0.5429,10.0485,-11.205}, {99.7039,20.103,64.93}, {["Secteur"] = "Noel"}, {}},
			["Noel_Graphite"] = {"graphite", "Noel", {-33.968,3.45,-23.5814}, {16.3402,7.7,8.8}, {["Secteur"] = "Noel"}, {}},
			["Noel_Ivoire"] = {"ivoire", "Noel", {-28.7888,9.175,-29.6051}, {30.8376,18.35,28.3897}, {["Secteur"] = "Noel"}, {}},
			["Noel_Led"] = {"led_chaud", "Noel", {-37.7381,0.05,-23.5814}, {7.86,0.07,7.86}, {["Secteur"] = "Noel"}, {}},
			["Noel_Neige"] = {"neige", "Noel", {-0.5316,8.2557,-12.4062}, {98.7232,16.5114,62.6089}, {["Secteur"] = "Noel"}, {}},
			["Noel_Or"] = {"or", "Noel", {-37.671,8.1453,-23.0184}, {9.0254,12.4891,8.9702}, {["Secteur"] = "Noel"}, {}},
			["Noel_Rouge"] = {"noel_rouge", "Noel", {-0.4971,7.2318,-12.922}, {99.2571,14.4637,61.646}, {["Secteur"] = "Noel"}, {}},
			["Noel_Sapin"] = {"noel_vert", "Noel", {-0.5059,9.725,-11.7834}, {98.9281,19.45,63.5333}, {["Secteur"] = "Noel"}, {TEX_couleur = "Noel_Sapin_couleur.png"}},
			["Noel_Verre"] = {"verre", "Noel", {-37.6115,7.4975,-23.3016}, {6.9364,10.905,8.8085}, {["Secteur"] = "Noel"}, {}}
		},
		cols = {
			{"c", {-37.738,1.5,-23.581}, {3,9,9}, {0,0,90}, "Col_Noel_Sapin", "noel_vert", "Noel", "Noel", "Noel", {["Secteur"] = "Noel", ["Zone"] = "Noel", ["Famille"] = "noel_vert"}},
			{"c", {-37.738,12.425,-23.581}, {18.85,11.2,11.2}, {0,0,90}, "Col_Noel_Sapin", "noel_vert", "Noel", "Noel", "Noel", {["Secteur"] = "Noel", ["Zone"] = "Noel", ["Famille"] = "noel_vert"}},
			{"b", {-31.516,0.55,-14.007}, {1.3,1.1,1.3}, {0,-98,0}, "Col_Noel_Cadeau", "noel_rouge", "Noel", "Noel", "Noel", {["Secteur"] = "Noel", ["Zone"] = "Noel", ["Famille"] = "noel_rouge"}},
			{"b", {-34.14,0.4,-15.975}, {1,0.8,1}, {0,-172,0}, "Col_Noel_Cadeau", "ivoire", "Noel", "Noel", "Noel", {["Secteur"] = "Noel", ["Zone"] = "Noel", ["Famille"] = "ivoire"}},
			{"b", {-26.53,0.45,-22.304}, {1.4,0.9,1.2}, {0,78,0}, "Col_Noel_Cadeau", "graphite", "Noel", "Noel", "Noel", {["Secteur"] = "Noel", ["Zone"] = "Noel", ["Famille"] = "graphite"}},
			{"b", {-29.504,0.65,-23.597}, {1.1,1.3,1.1}, {0,76,0}, "Col_Noel_Cadeau", "noel_vert", "Noel", "Noel", "Noel", {["Secteur"] = "Noel", ["Zone"] = "Noel", ["Famille"] = "noel_vert"}}
		},
		marqs = {
			{"Marqueur_Pivot_Etoile_Sapin", "Noel", {-37.738,20.3,-23.581}, {0.4,0.4,0.4}, {0.848,0,0.53}, false, false, {["Piece"] = "Anim_Etoile_Sapin", ["Axe"] = "0,1,0", ["Angle"] = 360, ["Duree"] = 26, ["Secteur"] = "Noel"}},
			{"Marqueur_Noel_Etoile", "Noel", {-37.738,20.3,-23.581}, {0.4,0.4,0.4}, {0.848,0,0.53}, false, false, {["Secteur"] = "Noel"}},
			{"Marqueur_Noel_Sapin", "Noel", {-37.738,10,-23.581}, {9,16,9}, {0.848,0,0.53}, false, false, {["Secteur"] = "Noel", ["Hauteur"] = 21.85, ["Rayon"] = 5.8}},
			{"Marqueur_Noel_Cadeaux", "Noel", {-33.498,2.2,-20.932}, {0.4,0.4,0.4}, {0.848,0,0.53}, false, false, {["Secteur"] = "Noel"}}
		},
		lums = {
			{"PointLight", "Marqueur_Noel_Sapin", {255,196,140}, 22, 0.9, 90, "Front", false},
			{"PointLight", "Marqueur_Noel_Etoile", {255,222,175}, 14, 1.4, 90, "Front", false},
			{"PointLight", "Marqueur_Noel_Cadeaux", {255,186,130}, 11, 0.8, 90, "Front", false}
		},
	},
	{
		nom = "Podium", cubes = false, ancres = {"LV5_Podium_Bois", "LV5_Podium_Pierre", "LV5_Podium_Led"},
		parts = {
			["LV5_Podium_Bois"] = {"bois", "", {39.612,8.7099,32.0953}, {8.6126,17.4198,10.2235}, {}, {}},
			["LV5_Podium_Champagne"] = {"champagne", "", {36.4356,8.84,29.3613}, {14.8776,17.12,15.6948}, {}, {}},
			["LV5_Podium_Graphite"] = {"graphite", "", {36.6307,8.75,29.5546}, {15.7166,17.7,16.5301}, {}, {}},
			["LV5_Podium_Halo_Led"] = {"led_chaud", "", {39.5373,7.35,32.0326}, {5.3105,8.22,6.3194}, {["Role"] = "Halo"}, {}},
			["LV5_Podium_Ivoire"] = {"ivoire", "", {37.7525,9.2,30.3763}, {13.3198,18.6,14.7582}, {}, {}},
			["LV5_Podium_Led"] = {"led_chaud", "", {36.298,8.9775,29.2194}, {15.091,17.875,15.8995}, {}, {}},
			["LV5_Podium_Pierre"] = {"pierre", "", {36.3268,0.225,29.2482}, {15.4279,0.15,16.2364}, {}, {}}
		},
		cols = {
			{"b", {37.697,1.45,30.488}, {4.9,2.9,4.75}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {35.686,1.45,28.801}, {3.9,2.9,0.5}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"c", {37.131,1.45,27.468}, {2.9,1,1}, {0,0,90}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"c", {34.624,1.45,30.455}, {2.9,1,1}, {0,0,90}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {40.954,1.05,27.151}, {4.2,2.1,4.05}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {38.91,1.05,25.893}, {3.5,2.1,0.7}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"c", {40.303,1.05,24.777}, {2.1,1.4,1.4}, {0,0,90}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {34.976,0.725,34.275}, {4.2,1.45,4.05}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {33.382,0.725,32.481}, {3.5,1.45,0.7}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"c", {32.525,0.725,34.046}, {1.45,1.4,1.4}, {0,0,90}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {42.016,10,23.995}, {1.7,20,1.08}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {43.161,8,25.805}, {0.4,16,3.1}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {32.053,10,35.869}, {1.7,20,1.08}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {34.033,8,36.682}, {0.4,16,3.1}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {37.034,18.65,29.932}, {17.2,2.7,1.08}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {33.695,11.795,36.285,0.125402,-0.630437,0.766044,0.980785,0.19509,0,-0.149448,0.751325,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {34.381,14.372,35.467,0.357114,-0.534458,0.766044,0.83147,0.55557,0,-0.425591,0.636943,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {35.649,16.345,33.956,0.534458,-0.357114,0.766044,0.55557,0.83147,0,-0.636943,0.425591,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {37.306,17.413,31.981,0.630437,-0.125402,0.766044,0.19509,0.980785,0,-0.751325,0.149448,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {39.099,17.413,29.844,0.630437,0.125402,0.766044,-0.19509,0.980785,0,-0.751325,-0.149448,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {40.756,16.345,27.87,0.534458,0.357114,0.766044,-0.55557,0.83147,0,-0.636943,-0.425591,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {42.024,14.372,26.358,0.357114,0.534458,0.766044,-0.83147,0.55557,0,-0.425591,-0.636943,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"f", {42.71,11.795,25.541,0.125402,0.630437,0.766044,-0.980785,0.19509,0,-0.149448,-0.751325,0.642788}, {2.995,0.5,4.13}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {38.18,0.15,30.893}, {13.72,0.3,3.79}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {35.728,0.15,28.836}, {16.6,0.3,2.61}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"b", {33.886,0.15,27.29}, {12.2,0.3,2.2}, {0,-130,0}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"c", {38.649,0.15,23.325}, {0.3,4.4,4.4}, {0,0,90}, "Col_Podium", "", "Podium", "", "Podium", {}},
			{"c", {30.807,0.15,32.67}, {0.3,4.4,4.4}, {0,0,90}, "Col_Podium", "", "Podium", "", "Podium", {}}
		},
		marqs = {
			{"Marqueur_Podium_Place_1", "Podium", {37.486,2.8,30.312}, {2,0.2,2}, {-0.766,0,-0.6428}, false, false, {["Rang"] = 1, ["Hauteur"] = 2.9}},
			{"Marqueur_Podium_Place_2", "Podium", {40.667,2,26.91}, {2,0.2,2}, {-0.8572,0,-0.515}, false, false, {["Rang"] = 2, ["Hauteur"] = 2.1}},
			{"Marqueur_Podium_Place_3", "Podium", {34.689,1.35,34.034}, {2,0.2,2}, {-0.6561,0,-0.7547}, false, false, {["Rang"] = 3, ["Hauteur"] = 1.45}},
			{"Marqueur_Podium_Plaque", "Podium", {39.459,13.05,31.967}, {6,1.4,0.05}, {-0.766,0,-0.6428}, false, false, {}},
			{"Marqueur_Podium_Lumiere_Champion", "Podium", {31.588,17.2,25.362}, {1,1,1}, {0.4703,-0.7894,0.3946}, false, false, {}},
			{"Marqueur_Podium_Lumiere_Scene", "Podium", {29.29,15.5,23.434}, {1,1,1}, {0.5174,-0.7374,0.4342}, false, false, {}},
			{"Marqueur_Podium_Lumiere_Halo", "Podium", {38.789,7.65,31.404}, {1,1,1}, {-0.766,0,-0.6428}, false, false, {}},
			{"Marqueur_Podium_Lumiere_Voute", "Podium", {38.329,16.85,31.019}, {6,0.2,3}, {-0.766,0,-0.6428}, false, false, {}},
			{"Marqueur_Podium_Confettis", "Podium", {37.793,15.7,30.569}, {11,0.4,2.4}, {-0.766,0,-0.6428}, false, false, {}}
		},
		lums = {
			{"SpotLight", "Marqueur_Podium_Lumiere_Champion", {255,232,200}, 26, 3.2, 30, "Front", true},
			{"SpotLight", "Marqueur_Podium_Lumiere_Scene", {226,234,255}, 26, 1.3, 70, "Front", false},
			{"PointLight", "Marqueur_Podium_Lumiere_Halo", {255,198,132}, 9, 1.6, 90, "Front", false},
			{"SurfaceLight", "Marqueur_Podium_Lumiere_Voute", {255,228,196}, 14, 0.7, 110, "Bottom", false}
		},
	}
}

local function rgb(t) return Color3.fromRGB(t[1], t[2], t[3]) end
local function V(t) return Vector3.new(t[1], t[2], t[3]) end
local rapport, alertes = {}, {}
local function alerte(s) table.insert(alertes, s); warn("[LOBBY v5] " .. s) end

local ancien = SS:FindFirstChild("MapLobby_v5")
if ancien then ancien:Destroy() end
local map = Instance.new("Model")
map.Name = "MapLobby_v5"
local visuel = Instance.new("Folder"); visuel.Name = "Visuel"; visuel.Parent = map
local colDossier = Instance.new("Folder"); colDossier.Name = "Collisions"; colDossier.Parent = map
local marqDossier = Instance.new("Folder"); marqDossier.Name = "Marqueurs"; marqDossier.Parent = map

local function poserImage(sa, prop, fichier)
	local id = fichier ~= "" and IMAGES[fichier] or ""
	if id == nil or id == "" then return false end
	local ok = pcall(function() sa[prop .. "Content"] = Content.fromUri(id) end)
	if not ok then ok = pcall(function() sa[prop] = id end) end
	return ok
end

local function habiller(p, fam, secteur, piece, attrs, props)
	local F = FAMILLES[fam]
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
	if F then
		local okMat, mat = pcall(function() return Enum.Material[F.mat] end)
		p.Material = okMat and mat or Enum.Material.SmoothPlastic
		p.Color = rgb(F.rgb)
		p.Transparency = F.tr
		p.Reflectance = F.refl
		p.CastShadow = F.ombre
		if F.mat ~= "Neon" and F.mat ~= "Glass" and (F.couleur ~= "" or F.rugosite ~= "" or F.metal ~= "") then
			local sa = Instance.new("SurfaceAppearance")
			local a = poserImage(sa, "ColorMap", F.couleur)
			local b = poserImage(sa, "RoughnessMap", F.rugosite)
			local c = poserImage(sa, "MetalnessMap", F.metal)
			if a or b or c then
				sa.Parent = p
			else
				sa:Destroy()
			end
		end
	else
		alerte("famille inconnue « " .. tostring(fam) .. " » : " .. piece .. "/" .. p.Name)
	end
	-- images propres à un objet (ex. Noel_Sapin)
	if props.TEX_couleur or props.TEX_rugosite or props.TEX_normale or props.TEX_metal then
		local sa = Instance.new("SurfaceAppearance")
		local ok = false
		ok = poserImage(sa, "ColorMap", props.TEX_couleur or "") or ok
		ok = poserImage(sa, "RoughnessMap", props.TEX_rugosite or "") or ok
		ok = poserImage(sa, "NormalMap", props.TEX_normale or "") or ok
		ok = poserImage(sa, "MetalnessMap", props.TEX_metal or "") or ok
		if ok then
			for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") and s ~= sa then s:Destroy() end end
			sa.Parent = p
		else
			sa:Destroy()
		end
	end
	for k, v in props do
		if string.sub(k, 1, 4) ~= "TEX_" then
			local ok = pcall(function() p[k] = v end)
			if not ok then alerte("propriété refusée " .. k .. " sur " .. p.Name) end
		end
	end
	p:SetAttribute("Famille", fam)
	p:SetAttribute("PieceLobby", piece)
	if secteur ~= "" then p:SetAttribute("Secteur", secteur) end
	for k, v in attrs do p:SetAttribute(k, v) end
end

-- remet un modèle importé à sa place (repère du lobby, échelle 1)
local function placer(modele, P)
	for _, d in modele:GetDescendants() do
		if d:IsA("PackageLink") then d:Destroy() end
	end
	local parNom = {}
	for _, d in modele:GetDescendants() do
		if d:IsA("MeshPart") then
			if parNom[d.Name] then alerte(P.nom .. " : nom en double dans le FBX : " .. d.Name) end
			parNom[d.Name] = d
		end
	end
	local function pos(nm) return parNom[nm] and parNom[nm].Position end
	if P.cubes and pos("Marqueur_Origine") and pos("Marqueur_X") and pos("Marqueur_Y") and pos("Marqueur_Z") then
		local k = 100 / (pos("Marqueur_X") - pos("Marqueur_Origine")).Magnitude
		if math.abs(k - 1) > 0.002 then modele:ScaleTo(modele:GetScale() * k) end
		local o = pos("Marqueur_Origine")
		local F = CFrame.fromMatrix(o, (pos("Marqueur_X") - o).Unit, (pos("Marqueur_Z") - o).Unit, -(pos("Marqueur_Y") - o).Unit)
		modele.WorldPivot = F
		modele:PivotTo(CFrame.new())
	else
		local A, B, C = P.ancres[1], P.ancres[2], P.ancres[3]
		assert(A and B and parNom[A] and parNom[B], P.nom .. " : MeshParts de référence absentes (" .. tostring(A) .. ", " .. tostring(B) .. ")")
		local eA, eB = V(P.parts[A][3]), V(P.parts[B][3])
		local k = (eB - eA).Magnitude / (pos(B) - pos(A)).Magnitude
		if math.abs(k - 1) > 0.002 then modele:ScaleTo(modele:GetScale() * k) end
		local function repere(a, b, c)
			local e1 = (b - a).Unit
			local v = c - a
			v = v - e1 * v:Dot(e1)
			return CFrame.fromMatrix(a, e1, v.Unit)
		end
		local corr
		if C and parNom[C] then
			corr = repere(eA, eB, V(P.parts[C][3])) * repere(pos(A), pos(B), pos(C)):Inverse()
		else
			-- pièces de révolution (centres alignés) : on prend la rotation des MeshParts (identité à l'export)
			local R = parNom[A].CFrame.Rotation
			corr = CFrame.new(eA) * R:Inverse() * CFrame.new(-pos(A))
		end
		modele:PivotTo(corr * modele:GetPivot())
	end
	-- contrôle : toutes les MeshParts à leur place (centre et taille)
	local ecart, ecartT = 0, 0
	for nm, e in P.parts do
		local p = parNom[nm]
		if not p then
			alerte(P.nom .. " : MeshPart absente de l'import : " .. nm)
		else
			ecart = math.max(ecart, (p.Position - V(e[3])).Magnitude)
			local s = p.Size
			ecartT = math.max(ecartT, math.abs(s.X - e[4][1]), math.abs(s.Y - e[4][2]), math.abs(s.Z - e[4][3]))
		end
	end
	if ecart > 0.3 then alerte(string.format("%s : MeshParts décalées de %.2f stud (pièce mal placée ?)", P.nom, ecart)) end
	return parNom, ecart, ecartT
end

-- ------------------------------------------------------------------ pièces (visuel)
local nPieces, nParts = 0, 0
for _, P in PIECES do
	local imp = SS:FindFirstChild("Import_" .. P.nom)
	if not imp then
		alerte("Import_" .. P.nom .. " absent de ServerStorage : pièce " .. P.nom .. " NON installée (visuel, collisions, marqueurs)")
		P.absente = true
		continue
	end
	local modele = imp:Clone()
	local parNom, ecart, ecartT = placer(modele, P)
	local dossier = Instance.new("Folder")
	dossier.Name = P.nom
	if P.nom == "Noel" then dossier:SetAttribute("Secteur", "Noel") end
	dossier.Parent = visuel
	local n = 0
	for nm, p in parNom do
		if string.sub(nm, 1, 9) == "Marqueur_" then
			p:Destroy()
		else
			local e = P.parts[nm]
			if not e then
				alerte(P.nom .. " : MeshPart inattendue (pas dans le JSON) : " .. nm)
				e = {"", P.nom == "Noel" and "Noel" or "", {0, 0, 0}, {0, 0, 0}, {}, {}}
			end
			habiller(p, e[1], e[2], P.nom, e[5], e[6])
			p.Parent = dossier
			n += 1
		end
	end
	modele:Destroy()
	nPieces += 1
	nParts += n
	table.insert(rapport, string.format("%s %d MeshParts (écart %.3f, taille %.3f)", P.nom, n, ecart, ecartT))
end

-- ------------------------------------------------------------------ collisions
local nCol = 0
for _, P in PIECES do
	if P.absente then continue end
	for _, e in P.cols do
		local forme = e[1]
		local p
		local nom, fam, zone, secteur, piece, attrs
		if forme == "f" then
			p = Instance.new("Part")
			p.Size = V(e[3])
			p.CFrame = CFrame.new(table.unpack(e[2]))
			nom, fam, zone, secteur, piece, attrs = e[4], e[5], e[6], e[7], e[8], e[9]
		else
			local c, s, r = V(e[2]), V(e[3]), e[4]
			if forme == "w" then
				p = Instance.new("WedgePart")
			else
				p = Instance.new("Part")
				if forme == "c" then p.Shape = Enum.PartType.Cylinder end
			end
			p.Size = s
			p.CFrame = CFrame.new(c) * CFrame.fromOrientation(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
			nom, fam, zone, secteur, piece, attrs = e[5], e[6], e[7], e[8], e[9], e[10]
		end
		p.Name = nom
		p.Anchored = true
		p.CanCollide = true
		p.CanQuery = true
		p.CanTouch = false
		p.CastShadow = false
		p.Transparency = 1
		p.Material = Enum.Material.SmoothPlastic
		local F = FAMILLES[fam]
		p.Color = F and rgb(F.rgb) or Color3.new(1, 1, 1)   -- couleur des éclats d'impact éventuels
		p:SetAttribute("Famille", fam)
		p:SetAttribute("PieceLobby", piece)
		if zone ~= "" then p:SetAttribute("Zone", zone) end
		if secteur ~= "" then p:SetAttribute("Secteur", secteur) end
		for k, v in attrs do p:SetAttribute(k, v) end
		p.Parent = colDossier
		nCol += 1
	end
end

-- ------------------------------------------------------------------ marqueurs (+ lumières)
local nMarq, nLum = 0, 0
local parMarq = {}
for _, P in PIECES do
	if P.absente then continue end
	for _, m in P.marqs do
		local nom, piece, c, s, regard, haut, rotY, attrs = m[1], m[2], V(m[3]), m[4], m[5], m[6], m[7], m[8]
		if parMarq[nom] then
			alerte("marqueur en double : " .. nom .. " (" .. parMarq[nom]:GetAttribute("PieceLobby") .. " et " .. piece .. ") : le 2e gagne")
			parMarq[nom]:Destroy()
		end
		local p = Instance.new("Part")
		p.Name = nom
		p.Size = Vector3.new(s[1], s[2], s[3])
		if rotY then
			p.CFrame = CFrame.new(c) * CFrame.Angles(0, math.rad(rotY), 0)
		elseif regard and haut then
			local look, up = V(regard).Unit, V(haut).Unit
			p.CFrame = CFrame.fromMatrix(c, look:Cross(up), up)
		elseif regard then
			local look = V(regard).Unit
			if math.abs(look.Y) > 0.99 then
				p.CFrame = CFrame.lookAt(c, c + look, Vector3.new(0, 0, -1))
			else
				p.CFrame = CFrame.lookAt(c, c + look)
			end
		else
			p.CFrame = CFrame.new(c)
		end
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Transparency = 1
		p.Material = Enum.Material.SmoothPlastic
		p:SetAttribute("PieceLobby", piece)
		for k, v in attrs do p:SetAttribute(k, v) end
		p.Parent = marqDossier
		parMarq[nom] = p
		nMarq += 1
	end
end
for _, P in PIECES do
	if P.absente then continue end
	for _, l in P.lums do
		local typ, mn, couleur, portee, lum, angle, face, ombres = l[1], l[2], l[3], l[4], l[5], l[6], l[7], l[8]
		local m = parMarq[mn]
		if not m then
			alerte("lumière sans marqueur : " .. mn)
			continue
		end
		local L = Instance.new(typ)
		L.Color = rgb(couleur)
		L.Range = portee
		L.Brightness = lum
		L.Shadows = ombres
		if typ ~= "PointLight" then
			L.Angle = angle
			local okF, f = pcall(function() return Enum.NormalId[face] end)
			if okF and f then L.Face = f end
		end
		L.Parent = m
		nLum += 1
	end
end

-- ------------------------------------------------------------------ modèle
map:SetAttribute("VersionLobby", 5)
map:SetAttribute("SortieDistance", 57)
map:SetAttribute("SortieBas", -8)
map:SetAttribute("SortieHaut", 80)
local nCiel = 0
for k, v in CIEL do
	if v ~= "" then map:SetAttribute(k, v); nCiel += 1 end
end
if TEXTURE_NEIGE ~= "" then map:SetAttribute("TextureNeige", TEXTURE_NEIGE) end
local nImg, nImgVide = 0, 0
for _, v in IMAGES do if v ~= "" then nImg += 1 else nImgVide += 1 end end
map.WorldPivot = CFrame.new(0, 0, 0)          -- centre de la place, dessus du sol à Y = 0
map.Parent = SS
return string.format("MapLobby_v5 : %d pièces, %d MeshParts, %d collisions, %d marqueurs, %d lumières ; images %d posées / %d à remplir ; ciel %d/6 ; [%s] ; %d alerte(s)%s",
	nPieces, nParts, nCol, nMarq, nLum, nImg, nImgVide, nCiel, table.concat(rapport, " | "), #alertes,
	#alertes > 0 and (" : " .. table.concat(alertes, " / ")) or "")
