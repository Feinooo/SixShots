--[[
	SIX SHOTS — « NIGHT EXPRESS », LE FINISHER DU SHERIFF LAST TRAIN À 5 KILLS D'AFFILÉE ET PLUS (MYTHIC, 2027-01-01). ModuleScript
	« FinisherSheriffLastTrainNuit » dans ReplicatedStorage, appelé par FinisherSheriffLastTrain (série 1 à 4 : ONE WAY TICKET).
	Objets : ReplicatedStorage.LastTrainEffets (le train du couteau, tel quel) et SheriffLastTrainNuitEffets (un tronçon de voie en
	hélice, docs/bundles/finishers/night_express/voie.py). Moments : docs/bundles/DIRECTION_ARTISTIQUE.md §3.7, le son est calé dessus.
	  0,00 elle se fige, une flaque de nuit étoilée s'ouvre sous elle. 0,25 à 0,95 une voie de lumière monte en hélice autour d'elle.
	  0,90 le sifflet, un rond de vapeur s'ouvre à gauche, un fanal y grandit. 1,06 la locomotive en sort, passe devant elle, derrière,
	  puis encore devant, plus haut. 1,74 elle saute pour attraper le dernier wagon du dernier train. 2,00 elle est à sa fenêtre et fait
	  signe. Le train quitte l'hélice, file vers un coin de nuit ouvert dans le ciel, minuscule. 3,15 une étoile s'allume.
	LE TRAIN EMMÈNE, IL NE HEURTE JAMAIS : il tourne autour d'elle, et c'est elle qui saute à bord, par le côté, à sa vitesse.
	TOUT EST À UNE SEULE ÉCHELLE k : rayon de l'hélice 10 k, train k. La place libre, le plafond et la distance du tueur la fixent.
	  - ciel libre : il part vers le ciel (preparerCiel) ; - plafond ou murs hauts : il finit dans un second rond (f.court) et l'étoile
	    s'allume là ; - pas la place d'une hélice autour d'elle : `demarrer` rend nil, l'appelant joue ONE WAY TICKET.
	ÉQUITÉ : etude/couverture.py. Tout est local, sans collision ni ombre, et disparaît à la fin. Chiffres : NOTES.md.
]]
local M = {}
local CIEL = Color3.fromRGB(20, 28, 84) -- la nuit : la même pour toutes les couleurs du skin (d'où sa place, avant la ligne suivante)
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, pic = O.seg, O.out3, O.in2, O.doux, O.outBack, O.pic
local nombre, suite, emettre, unique, hasard = O.nombre, O.suite, O.emettre, O.unique, O.hasard

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = { special = "rbxassetid://108468859582808" } -- SL_Finisher_Special.wav (« rbxassetid://0 » : un souffle du jeu le remplace)
local VOLUME = { special = 1.2 }
local IMAGES = {
	bouffee = "rbxassetid://124907795471858", -- LT_Bouffee.png, LT_Rond.png : la vapeur du couteau, déjà en ligne
	rond = "rbxassetid://80901117081598",
	nuit = "rbxassetid://128425914901008",     -- NE_Nuit.png (à 0 : pas de nuit)
	semis = "rbxassetid://76580705873735",    -- NE_Semis.png (à 0 : pas de semis)
	etoile = "rbxassetid://100816090658727",   -- NE_Etoile.png (à 0 : l'étincelle de base de Roblox)
	faisceau = "rbxassetid://136568921748119", -- NE_Faisceau.png (à 0 : pas de faisceau)
}
M.SERIE_SPECIAL = 5
local C = {
	special = true,
	FIN = 3.90, SON = "special", ECLAT = 2.00, FIGE = 0.30, LAME = 0.50,
	NUIT = { 0.02, 0.36 }, RAILS = { 0.25, 0.95 }, ROND = { 0.84, 1.00 }, REGARD = 0.92, SORT = 1.06,
	PLIE = 1.56, SAUT = 1.74, DEDANS = 1.97, LENT = 2.25, PART = 3.10, ETOILE = 3.15,
	TCHOUF = { 1.12, 1.23, 1.33, 1.42, 1.50, 1.58, 1.65, 1.72, 1.79, 1.86, 1.93, 2.00, 2.08, 2.17, 2.27, 2.38, 2.50 },
}
M.NORMAL, M.SPECIAL, M.IMAGES = C, C, IMAGES
function M.eclat() return C.ECLAT end

-- L'ÉCHELLE. k = 0,50 : rayon 5 studs, locomotive de 4,5 studs sur 3. Le tueur tout près : 75 % ; loin : un peu plus grand
local TAILLE = { pres = 0.375, normal = 0.50, loin = 0.58, D = { 6, 14, 20, 36 } }
local K_MIN = 0.32                -- (rayon de 3,2 studs : ses épaules tiennent tout juste à l'intérieur) en dessous : pas de train
local RAYON, PAS = 10, { 6.95, 11.2 } -- (x k) le rayon ; la montée par tour : au moins (deux tours ne se touchent pas), au mieux
local DEVERS = 0.23               -- pente de la voie en travers (celle du maillage, pour un pas de 11,2)
local DEPART, ARC, N_ARC = -90, 60, 8 -- (degrés depuis « devant elle, côté tueur ») d'où part la voie ; un tronçon ; combien
-- où est le dernier wagon quand elle l'attrape (2,00 s), et son allure à cet instant (x k par seconde)
local ATTRAPE = { ciel = 320, court = 285 }
local ALLURE = { ciel = 66, court = 38 }
-- le ciel : il continue de tourner, de plus en plus large, le traverse de profil et rapetisse jusqu'à l'étoile
local LOIN = { 44, 30 }           -- (studs) jusqu'où il file, et le moins qu'il faut de ciel libre
local SITES = { 33, 41, 27, 50, 62 } -- (degrés) hauteurs essayées pour l'étoile, vues de l'oeil du tueur
local AZIMUTS = { -12, 6, -28, 22 } -- (degrés) et de combien sur le côté (> 0 : du côté où il quitte l'hélice)
local ELANS = { 0.48, 0.28, 0.10 } -- il quitte l'hélice en prenant large, ou en se cabrant (un mur tout près)
local AISE, POUSSEE = 2.05, 1.5   -- (studs) ce qu'il lui faut autour d'elle ; de combien le tir peut la pousser vers le milieu de l'hélice
local WAGONS, JEU = 2, 0.9        -- (x k) entre deux voitures : dans la courbe, leurs bouts ne se touchent pas
local PLIURE = 0.5                -- la locomotive se plie un peu en deux endroits : son nez et sa cabine suivent la courbe
local TOUR_ROUE = 21              -- (rad/s) au plus : au-delà, à 60 images par seconde, on ne voit plus tourner une roue à cinq rayons
-- opacités. Près du sol, on voit à travers les wagons (équité) ; dans le ciel, plus personne derrière : ils deviennent pleins
local OPACITE = { loco = 1, trait = 1, wagon = 0.36, vitre = 0.50, traitWagon = 0.55, ciel = 0.92, voie = 0.85, rond = 0.62, tunnel = 0.34, nuit = 0.80, nuitCiel = 0.94 }

local NUIT = Color3.fromRGB(70, 84, 110)      -- la fonte (les volumes ; le modèle l'assombrit)
local ORANGE = Color3.fromRGB(200, 90, 20)    -- les lignes de lumière, le foyer, la voie
local BRAISE = Color3.fromRGB(200, 54, 15)    -- les roues, les lanternes
local AMBRE = Color3.fromRGB(200, 118, 44)    -- le fanal, les fenêtres, la bielle, le laiton, la lueur
local VAPEUR = Color3.fromRGB(246, 249, 255)  -- la vapeur, les étoiles
local HAUT = Vector3.yAxis
local PI = math.pi

-- les cotes du train (train.py), distances depuis la pointe du chasse-pierres, vers l'arrière
local LOCO, WAGON, DEMI, HAUTEUR = 9, 7, 2.15, 6.1
local CHEMINEE, NEZ, CABINE = 3.62, 2.95, 6.60
local ROUES, AXE_ROUE, MANETON = { 5.35, 7.75 }, 0.98, 0.52
local FENETRE = { recul = WAGON - 2.26, appui = 2.45, mur = 1.70 } -- la grande fenêtre de la queue
local TAILLE_BORD = 0.80                           -- (x k) sa taille à bord : elle tient dans le wagon, buste dehors
local COURONNE = { bord = 0.90, tour = 0.78 }      -- LT_Rond.png : où finit la vapeur, où est le milieu de l'anneau

local AUCUNE = "rbxassetid://0"
local SECOURS = { bouffee = "rbxasset://textures/particles/smoke_main.dds", rond = "rbxassetid://80535389390886", etoile = "rbxasset://textures/particles/sparkles_main.dds" }
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or SECOURS[nom] end

local B = O.banque("LastTrainNuitFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois) : le train du couteau, et la voie
local NOMS = {
	"Loco_Proue_Corps", "Loco_Proue_Traits", "Loco_Chaudiere_Corps", "Loco_Chaudiere_Traits", "Loco_Cabine_Corps", "Loco_Cabine_Traits",
	"Loco_Chaudiere_Laiton", "Loco_Vitre", "Loco_Phare", "Loco_Roue", "Loco_Bielle", "Wagon_Corps", "Wagon_Traits", "Wagon_Vitres",
	"Queue_Corps", "Queue_Traits", "Queue_Lanternes", "Rails", "Helice_D", "Helice_G",
}
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("LastTrainEffets"))
		local v = O.gabarits(ReplicatedStorage:FindFirstChild("SheriffLastTrainNuitEffets"))
		if not (g and v) then return nil end
		for nom, x in pairs(v) do g[nom] = x end
		for _, nom in ipairs(NOMS) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans train)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	local voie = ReplicatedStorage:WaitForChild("SheriffLastTrainNuitEffets", 20)
	if voie and ReplicatedStorage:WaitForChild("LastTrainEffets", 20) then
		local images = {}
		for nom in pairs(IMAGES) do table.insert(images, image(nom)) end
		pcall(O.precharger, voie, images)
		pcall(O.precharger, ReplicatedStorage.LastTrainEffets, {})
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (comme le finisher du couteau)
-- angles en radians : rx > 0 = le bras ou la cuisse vers l'avant, le torse et la tête vers l'arrière ; rz = le bras s'écarte
---------------------------------------------------------------------------
-- figée : partie en arrière, bras ouverts, genoux mous (s'ajoute à sa pose du moment)
local FIGEE = {
	Waist = { 0.18, 0.08, -0.04 }, Neck = { 0.06, 0.10, -0.06 },
	RightShoulder = { 0.35, 0, 0.80 }, LeftShoulder = { 0.30, 0, -0.90 }, RightElbow = { 0.65, 0, 0 }, LeftElbow = { 0.65, 0, 0 },
	RightWrist = { 0.3, 0, 0 }, LeftWrist = { 0.3, 0, 0 }, RightHip = { 0.30, 0, 0.08 }, LeftHip = { 0.24, 0, -0.10 },
	RightKnee = { -0.65, 0, 0 }, LeftKnee = { -0.60, 0, 0 }, RightAnkle = { 0.28, 0, 0 }, LeftAnkle = { 0.26, 0, 0 },
}
-- les trois suivantes sont des poses entières. Ramassée, les bras en arrière : elle va sauter
local RAMASSEE = {
	Waist = { -0.55, 0, 0 }, Neck = { 0.50, 0, 0 },
	RightShoulder = { -0.95, 0, 0.25 }, LeftShoulder = { -0.95, 0, -0.25 }, RightElbow = { 0.45, 0, 0 }, LeftElbow = { 0.45, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 1.25, 0, 0.10 }, LeftHip = { 1.10, 0, -0.10 },
	RightKnee = { -1.75, 0, 0 }, LeftKnee = { -1.60, 0, 0 }, RightAnkle = { 0.55, 0, 0 }, LeftAnkle = { 0.50, 0, 0 },
}
-- en plein saut : un bras tendu vers le train, une jambe qui traîne
local SAUTE = {
	Waist = { -0.15, 0, 0 }, Neck = { 0.30, 0, 0 },
	RightShoulder = { 2.95, 0, 0.15 }, LeftShoulder = { 1.90, 0, -0.55 }, RightElbow = { 0.10, 0, 0 }, LeftElbow = { 0.45, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 0.95, 0, 0.08 }, LeftHip = { -0.35, 0, -0.08 },
	RightKnee = { -1.25, 0, 0 }, LeftKnee = { -0.55, 0, 0 }, RightAnkle = { -0.3, 0, 0 }, LeftAnkle = { -0.6, 0, 0 },
}
-- penchée à la fenêtre : un grand signe du bras droit, l'autre main sur l'appui, à genoux sur la banquette
local FAIT_SIGNE = {
	Waist = { -0.22, 0, 0 }, Neck = { 0.25, 0, 0 },
	RightShoulder = { 0.25, 0, 2.55 }, LeftShoulder = { 0.95, 0, -0.50 }, RightElbow = { 0.15, 0, 0 }, LeftElbow = { 0.70, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 0.10, 0, 0.05 }, LeftHip = { 0.10, 0, -0.05 },
	RightKnee = { -1.60, 0, 0 }, LeftKnee = { -1.60, 0, 0 }, RightAnkle = { -0.4, 0, 0 }, LeftAnkle = { -0.4, 0, 0 },
}
local TENDUS = { RightShoulder = true, LeftShoulder = true, RightElbow = true, LeftElbow = true, RightWrist = true, LeftWrist = true }
local RAMASSEE_SERREE, SAUTE_SERREE = table.clone(RAMASSEE), table.clone(SAUTE) -- (la même chose, bras le long du corps : hélice étroite)
RAMASSEE_SERREE.RightShoulder, RAMASSEE_SERREE.LeftShoulder = { -0.35, 0, 0.03 }, { -0.35, 0, -0.03 }
RAMASSEE_SERREE.Waist, RAMASSEE_SERREE.Neck = { -0.35, 0, 0 }, { 0.30, 0, 0 }
SAUTE_SERREE.RightShoulder, SAUTE_SERREE.LeftShoulder = { 3.05, 0, 0.02 }, { 2.95, 0, -0.02 }
SAUTE_SERREE.RightHip, SAUTE_SERREE.RightKnee = { 0.45, 0, 0.02 }, { -0.75, 0, 0 }
-- près d'un mur (ou du train), bras et jambes s'écartent moins : { distance du pivot au bord extérieur du membre, longueur du membre }
local ECART = { RightShoulder = { 2.0, 2.2 }, LeftShoulder = { 2.0, 2.2 }, RightHip = { 1.0, 2.8 }, LeftHip = { 1.0, 2.8 } }
local BASCULE, CHUTE = 0.32, 0.40 -- (rad) penchée en arrière ; (studs) elle s'affaisse
local ANNEAU = 16                 -- directions mesurées autour d'elle

-- { ordre = { membre... } parents d'abord, torse, bassin } ; chaque membre : p, w0 (place au kill), w (place du moment),
-- c0 / c1inv (l'articulation chez le parent, chez lui), T0 (son angle au kill)
local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, t0 = m.t0, decals = {}, r = math.clamp(math.max(m.p.Size.X, m.p.Size.Y, m.p.Size.Z) / 2, 0.15, 0.8) }
		parPiece[m.p] = e
		table.insert(liste, e)
		if m.p.Name == "LowerTorso" then racine = e end
	end
	for _, d in ipairs(f.corps.decals) do
		local e = parPiece[d.p.Parent]
		if e then table.insert(e.decals, d) end
	end
	if not racine then
		for _, e in ipairs(liste) do
			if e.p.Name == "UpperTorso" or e.p.Name == "Torso" then racine = e end
		end
	end
	racine = racine or liste[1]

	-- articulations : les repères « ...RigAttachment » (une paire par articulation, même quand les joints ont été retirés)
	local joints, paires = {}, {}
	for _, e in ipairs(liste) do
		-- (les membres seulement : un vêtement 3D peut porter des repères du même nom)
		for _, a in ipairs(e.p.Parent == f.modele and e.p:GetChildren() or {}) do
			if a:IsA("Attachment") and string.sub(a.Name, -13) == "RigAttachment" then
				local nom = string.sub(a.Name, 1, -14)
				local p = paires[nom]
				if p then
					table.insert(joints, { nom = nom, a = p.e, b = e, ca = p.cf, cb = a.CFrame })
				else
					paires[nom] = { e = e, cf = a.CFrame }
				end
			end
		end
	end
	if #joints < 3 then
		for _, d in ipairs(f.modele:GetDescendants()) do
			if d:IsA("Motor6D") and FIGEE[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
				table.insert(joints, { nom = d.Name, a = parPiece[d.Part0], b = parPiece[d.Part1], ca = d.C0, cb = d.C1 })
			end
		end
	end
	local S = { ordre = { racine }, racine = racine, torse = racine }
	racine.pose = true
	local i = 1
	while S.ordre[i] do
		local e = S.ordre[i]
		for _, j in ipairs(joints) do
			local autre, c0, c1
			if j.a == e and not j.b.pose then
				autre, c0, c1 = j.b, j.ca, j.cb
			elseif j.b == e and not j.a.pose then
				autre, c0, c1 = j.a, j.cb, j.ca
			end
			if autre then
				autre.pose, autre.parent, autre.nom, autre.c0, autre.c1inv = true, e, j.nom, c0, c1:Inverse()
				autre.T0 = c0:Inverse() * (e.w0:Inverse() * autre.w0) * c1
				table.insert(S.ordre, autre)
			end
		end
		i = i + 1
	end
	-- le reste (cheveux, chapeau, vêtements 3D, arme) suit le membre auquel il est attaché, sinon le plus proche
	local articules = #S.ordre
	for _, e in ipairs(liste) do
		if not e.pose then
			local w = e.p:FindFirstChildWhichIsA("Weld")
			local q = w and ((w.Part1 and parPiece[w.Part1]) or (w.Part0 and parPiece[w.Part0]))
			if not q or q == e or (q ~= racine and not q.c0) then
				local dMin = math.huge
				for k = 1, articules do
					local d = (S.ordre[k].w0.Position - e.w0.Position).Magnitude
					if d < dMin then q, dMin = S.ordre[k], d end
				end
			end
			e.parent, e.rel, e.suit = q, q.w0:Inverse() * e.w0, true
			table.insert(S.ordre, e)
		end
	end
	for _, e in ipairs(S.ordre) do
		if e.p.Name == "UpperTorso" then S.torse = e end
	end
	S.articules = articules
	return S
end

-- l'angle d'une articulation dans une pose (nil : figée, c'est-à-dire sa pose du moment, un peu partie en arrière)
local function angle(f, e, P, pr)
	local plus = f.ajout[e.nom]
	local px, py, pz = 0, 0, 0
	if plus then px, py, pz = plus[1], plus[2], plus[3] end
	if P then
		local b = P[e.nom]
		if not b then return e.T0 end
		return CFrame.Angles(b[1] + px, b[2] + py, b[3] + pz)
	end
	local a = FIGEE[e.nom]
	if not a then return e.T0 end
	local rx, rz = a[1] * pr, a[3] * pr
	local x = ECART[e.nom]
	if x and f.place < x[1] + x[2] then
		local m = math.asin(math.clamp((f.place - x[1]) / x[2], 0.03, 1))
		rz = math.clamp(rz, -m, m)
	end
	if TENDUS[e.nom] then rx = rx * f.tendus end
	return CFrame.Angles(rx + px, a[2] * pr + py, rz + pz) * e.T0
end
local function reduire(cf, k) return k == 1 and cf or CFrame.new(cf.Position * k) * cf.Rotation end
-- pose tout le corps (e.w) : sa racine, d'une pose A à une pose B (v de 0 à 1), à l'échelle k (elle rapetisse en sautant à bord)
-- f.ajout[articulation] = { rx, ry, rz } en plus (la tête qui suit le train, le bras qui fait signe)
local function poser(f, racine, pr, A, Q, v, k)
	k = k or 1
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			local T = angle(f, e, A, pr)
			if v > 0 then
				local but = angle(f, e, Q, pr)
				T = v >= 1 and but or T:Lerp(but, v)
			end
			e.w = e.parent.w * reduire(e.c0, k) * T * reduire(e.c1inv, k)
		else
			e.w = e.parent.w * reduire(e.rel, k)
		end
	end
end
local function grandeur(f, k) -- (la taille des membres n'est réécrite que par crans : c'est ce qui coûte)
	if math.abs(f.kCorps - k) < 0.035 and k ~= f.kBord and k ~= 1 or f.kCorps == k then return end
	f.kCorps = k
	for _, e in ipairs(f.squelette.ordre) do
		if e.p.Parent then
			e.p.Size = e.taille * k
			if e.maille then e.maille.Scale = e.echelle * k end
		end
	end
end
local function montrer(f, fondu0, buste) -- (à la fenêtre, on ne voit que son buste : les jambes sont dans le wagon)
	for _, e in ipairs(f.squelette.ordre) do
		if e.p.Parent then
			local fondu = buste and e.jambe and 1 or fondu0
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, e.w)
			if e.k ~= fondu then
				e.k = fondu
				e.p.Transparency = e.t0 + (1 - e.t0) * fondu
				for _, x in ipairs(e.decals) do x.p.Transparency = x.t0 + (1 - x.t0) * fondu end
			end
		end
	end
end
local function effacer(f)
	if not unique(f, "cache", 1) then return end
	O.cacherCorps(f.modele)
	for _, e in ipairs(f.squelette.ordre) do e.k = 1 end
end

---------------------------------------------------------------------------
-- LE CHEMIN : une seule ligne, de s = 0 (le rond de vapeur) à l'étoile. Avant : tout droit ; puis l'hélice ; puis le ciel
-- point(f, s) -> place (dessus du rail), direction, le haut du train (penché vers le dedans de la courbe)
---------------------------------------------------------------------------
local function helice(f, a) -- a : degrés depuis « devant elle » ; renvoie place et vers le dehors, à plat
	local r = math.rad(a)
	local dehors = f.droite * (f.sens * math.sin(r)) + f.devant * math.cos(r)
	return f.pivot + dehors * f.R + HAUT * (f.monte * (a - DEPART) / 360), dehors
end
local function point(f, s)
	if s > f.long and not f.court then
		local T = f.table
		local x = math.min(s - f.long, T.long)
		local i = math.clamp(math.floor(x / T.long * 24) + 1, 1, #T - 1) -- (un départ proche, puis on avance)
		while i > 1 and T[i].s > x do i = i - 1 end
		while i < #T - 1 and T[i + 1].s < x do i = i + 1 end
		local a, b = T[i], T[i + 1]
		local u = seg(x, a.s, b.s)
		local d = a.d:Lerp(b.d, u).Unit
		return a.p:Lerp(b.p, u) + d * math.max(s - f.long - T.long, 0), d, a.h:Lerp(b.h, u)
	end
	local x = math.clamp(s, 0, f.long)
	local a = DEPART + x / f.tour * 360
	local p, dehors = helice(f, a)
	local r = math.rad(a)
	local plat = f.droite * (f.sens * math.cos(r)) - f.devant * math.sin(r)
	local d = (plat * f.plat + HAUT * f.pente)
	local haut = (HAUT - dehors * f.devers).Unit
	if s < 0 then return p + plat * s, plat, haut end
	return p + d * (s - x), d, haut -- (après le second rond : tout droit)
end
-- une voiture posée sur la voie par deux points (ses bogies) : son repère, l'origine à la pointe du train, -Z l'avant
local function repere(p, d, haut)
	local x = d:Cross(haut).Unit
	return CFrame.fromMatrix(p, x, x:Cross(d), -d)
end
local function voiture(f, tete, r0, long)
	local k = f.kt
	local a, b = r0 + 0.2 * long, r0 + 0.8 * long
	local pa, _, ha = point(f, tete - a * k)
	local pb, _, hb = point(f, tete - b * k)
	return repere(pa, (pa - pb).Unit, ha + hb) * CFrame.new(0, 0, -a * k)
end
-- la locomotive se plie : autour d'un point z de sa caisse, l'avant (ou l'arrière) vise la voie
local function plier(f, cf, z, s, avant)
	local h = cf * Vector3.new(0, 0, z * f.kt)
	local p = point(f, s)
	local d = avant and (p - h).Unit or (h - p).Unit
	d = cf.LookVector:Lerp(d, PLIURE).Unit
	return repere(h, d, cf.UpVector) * CFrame.new(0, 0, -z * f.kt)
end

---------------------------------------------------------------------------
-- LES PIÈCES (comme le finisher du couteau) : des tronçons, chacun raccourci au plan du rond qu'il traverse
---------------------------------------------------------------------------
-- la place d'une pièce dans le train (avant = -Z, unités du modèle) ; retour : la seconde moitié d'un wagon est la première, retournée
local function decrire(nom, recul, retour)
	local g = gab[nom]
	local c = CFrame.new(0, 0, recul + (retour and WAGON or 0)) * (retour and CFrame.Angles(0, PI, 0) or CFrame.identity) * g.rel
	local r, u, l, T = c.RightVector, c.UpVector, c.LookVector, g.taille
	local demi = (math.abs(r.Z) * T.X + math.abs(u.Z) * T.Y + math.abs(l.Z) * T.Z) / 2
	return { nom = nom, x = c.X, y = c.Y, z = c.Z, rot = c.Rotation, r = r, u = u, l = l, T = T, av = c.Z - demi, ar = c.Z + demi }
end
local function etirer(q, kx, ky, kz) -- (taille de la pièce quand le train est étiré de kx, ky, kz)
	local function k(v) return math.abs(v.X) * kx + math.abs(v.Y) * ky + math.abs(v.Z) * kz end
	return Vector3.new(math.max(q.T.X * k(q.r), 0.02), math.max(q.T.Y * k(q.u), 0.02), math.max(q.T.Z * k(q.l), 0.02))
end
-- les pièces sont fabriquées quelques-unes par image, avant d'être utiles : le kill lui-même ne coûte presque rien
local function commander(f, q, matiere, couleur, opacite)
	q.op = opacite
	table.insert(f.chantier, function()
		q.p = O.cloner(gab, q.nom, f.dossier, { Transparency = 1, Material = matiere, Color = couleur }).p
		q.p.Size = etirer(q, f.k, q.ky or f.k, f.k)
	end)
	return q
end
local function fabriquer(f, t)
	local n = #f.chantier
	if f.fait >= n then return end
	local jusque = math.clamp(math.ceil(n * t / (C.SORT - 0.10)), math.min(f.fait + 2, n), n)
	for i = f.fait + 1, jusque do f.chantier[i]() end
	f.fait = jusque
end
local function voir(q, tr)
	if q.p and q.tr ~= tr then
		q.tr = tr
		q.p.Transparency = tr
	end
end
local function bouger(f, q, cf)
	table.insert(f.bulkP, q.p)
	table.insert(f.bulkC, cf)
end
-- jamais devant les yeux : tout s'efface à l'approche d'une caméra (r : la demi-taille de l'objet)
local function proximite(f, p, r) return seg((p - f.cam).Magnitude - r, 0.8, 3.2) end

-- cf : le repère de la voiture ; tete : la place de la pointe du train sur la voie
local function poserTroncon(f, q, cf, tete, fondu)
	local k = f.kt
	local av, ar = tete - q.av * k, tete - q.ar * k
	local av2, ar2 = math.min(av, f.bout), math.max(ar, 0)
	if av2 - ar2 < 0.03 or fondu <= 0 then
		if q.vu then
			q.vu = false
			for _, x in ipairs(q.pieces) do voir(x, 1) end
		end
		return
	end
	q.vu = true
	local kz = k * (av2 - ar2) / (av - ar)
	local change = q.kz == nil or math.abs(q.kz - kz) > 0.002 or q.kx ~= k
	if change then q.kz, q.kx = kz, k end
	local z0 = tete - av2
	local proche = proximite(f, cf * Vector3.new(0, HAUTEUR / 2 * k, z0 + (av2 - ar2) / 2), HAUTEUR / 2 * k) * fondu
	for _, x in ipairs(q.pieces) do
		if change then x.p.Size = etirer(x, k, k, kz) end
		voir(x, 1 - (x.op + ((x.opCiel or x.op) - x.op) * f.plein) * proche)
		bouger(f, x, cf * CFrame.new(x.x * k, x.y * k, z0 + (x.z - q.av) * kz) * x.rot)
	end
end
-- une pièce qui tourne (roue, bielle) ou qui ne se coupe pas : elle se montre ou se cache d'un coup
local function poserEntiere(f, q, s, demi, cf, fondu)
	if s + demi > f.bout or s - demi < 0 or fondu <= 0 then
		voir(q, 1)
		return
	end
	local k = f.kt
	if q.kx ~= k then
		q.kx = k
		q.p.Size = etirer(q, k, k, k)
	end
	voir(q, 1 - q.op * fondu * proximite(f, cf.Position, demi))
	bouger(f, q, cf)
end
local function poserTrain(f, t, tete)
	local k = f.kt
	local fondu = 1 - seg(t, C.PART - 0.07, C.PART)
	-- la locomotive, en trois
	local corps = voiture(f, tete, 0, LOCO)
	local proue = plier(f, corps, NEZ, tete - 0.2 * k, true)
	local cabine = plier(f, corps, CABINE, tete - LOCO * k, false)
	f.cfLoco = corps
	poserTroncon(f, f.train[1], proue, tete, fondu)
	poserTroncon(f, f.train[2], corps, tete, fondu)
	poserTroncon(f, f.train[3], cabine, tete, fondu)
	for i, w in ipairs(f.voitures) do
		w.cf = voiture(f, tete, w.r0, WAGON)
		poserTroncon(f, w[1], w.cf, tete, fondu)
		poserTroncon(f, w[2], w.cf, tete, fondu)
	end
	-- les roues et la bielle (vers l'avant : le haut de la roue va vers -Z)
	local a = f.tourne * (t - C.SORT)
	local centres = {}
	for i, q in ipairs(f.roues) do
		local cf = (i == 1 and corps or cabine) * CFrame.new(0, AXE_ROUE * k, ROUES[i] * k)
		centres[i] = cf
		poserEntiere(f, q, tete - ROUES[i] * k, AXE_ROUE * k, cf * CFrame.Angles(-a, 0, 0) * q.rot, fondu)
	end
	if f.bielle then
		local c1, c2 = centres[1].Position, centres[2].Position
		local cf = repere((c1 + c2) / 2, (c1 - c2).Unit, corps.UpVector)
		poserEntiere(f, f.bielle, tete - (ROUES[1] + ROUES[2]) / 2 * k, 1.9 * k, cf * CFrame.new(0, math.cos(a) * MANETON * k, -math.sin(a) * MANETON * k) * f.bielle.rot, fondu)
	end
	-- la voie de lumière qu'il emporte sous lui, une fois l'hélice quittée
	for i, q in ipairs(f.lisses) do
		local r0, l = i == 1 and 0 or f.voitures[i - 1].r0, i == 1 and LOCO or WAGON
		local av = tete - (r0 - (i == 1 and 2.5 or JEU)) * k
		local ar = math.max(tete - (r0 + l) * k, f.long)
		if f.court or av - ar < 0.1 or fondu <= 0 then
			voir(q, 1)
		else
			local cf = i == 1 and corps or f.voitures[i - 1].cf
			local d = av - ar
			if q.kx ~= k or math.abs((q.d or 0) - d) > 0.05 then
				q.kx, q.d = k, d
				q.p.Size = etirer(q, k, k, d)
			end
			voir(q, 1 - q.op * fondu)
			bouger(f, q, cf * CFrame.new(0, (q.y - 0.16) * k, tete - (av + ar) / 2) * q.rot)
		end
	end
end
-- le fanal : il grandit d'abord dans le rond, puis part avec la locomotive. Son faisceau va avec lui
local function poserPhare(f, t, tete)
	local k, q = f.kt, f.phare
	local s = math.max(tete - q.z * k, 0.08)
	local grandit = doux(seg(t, C.ROND[2] - 0.10, C.SORT + 0.03))
	local fondu = 1 - seg(t, C.PART - 0.07, C.PART)
	if not q.p or grandit <= 0 or s > f.bout - 0.05 or fondu <= 0 then
		voir(q, 1)
		if f.faisceau then f.faisceau.Enabled = false end
		return
	end
	local cf = f.cfLoco * CFrame.new(q.x * k, q.y * k, tete - s)
	if q.g ~= grandit or q.kx ~= k then
		q.g, q.kx = grandit, k
		q.p.Size = etirer(q, k * (0.15 + 0.85 * grandit), k * (0.15 + 0.85 * grandit), k)
	end
	voir(q, 1 - q.op * fondu * proximite(f, cf.Position, 0.3))
	bouger(f, q, cf * q.rot)
	if f.faisceau then
		-- (vu de face, il n'éblouit pas : il s'efface quand il vise la caméra)
		local vers = f.cam - cf.Position
		local face = vers.Magnitude > 0.1 and math.abs(vers.Unit:Dot(cf.LookVector)) or 1
		f.faisceau.Enabled = true
		f.aPhare.CFrame = f.hC.CFrame:ToObjectSpace(CFrame.new(cf * Vector3.new(0, 0, -0.1 * k)))
		f.aLoin.CFrame = f.hC.CFrame:ToObjectSpace(CFrame.new(cf * Vector3.new(0, -0.10 * f.portee, -f.portee * grandit)))
		f.faisceau.Width0, f.faisceau.Width1 = 0.7 * k, 0.62 * f.portee
		local op = math.floor(40 * 0.50 * grandit * fondu * (1 - 0.85 * seg(face, 0.75, 0.97)) + 0.5) / 40
		if f.opFaisceau ~= op then
			f.opFaisceau = op
			f.faisceau.Transparency = NumberSequence.new(1 - op)
		end
	end
end

---------------------------------------------------------------------------
-- L'HÉLICE : chaque tronçon glisse le long du précédent (une hélice se superpose à elle-même) : sa pointe avance sans à-coup
---------------------------------------------------------------------------
local function pointe(t) -- (degrés parcourus) elle jaillit, et ralentit à peine en haut
	local u = seg(t, C.RAILS[1], C.RAILS[2])
	return N_ARC * ARC * (1.25 * u - 0.25 * u * u)
end
local function poserVoie(f, t, tete)
	local queue = tete - f.longTrain * f.kt
	local va = pointe(t)
	for i, q in ipairs(f.voie) do
		local a0 = (i - 1) * ARC
		local part = seg(queue - (a0 + ARC * 0.6) / 360 * f.tour, 0, 7 * f.k)
		if f.bouge == false or not q.p or va <= a0 or part >= 1 then
			voir(q, 1)
		else
			q.ne = q.ne or t
			local glisse = i > 1 and math.min(va - a0 - ARC, 0) or 0
			if q.glisse ~= glisse then -- (posé, il ne bouge plus)
				q.glisse = glisse
				local a = a0 + glisse
				bouger(f, q, f.cadre * CFrame.new(0, f.monte * a / 360, 0) * CFrame.Angles(0, f.sens * math.rad(DEPART + a), 0) * CFrame.new(q.x * f.k, q.y * q.ky, q.z * f.k) * q.rot)
			end
			local apparait = i == 1 and seg(t, q.ne, q.ne + 0.07) or 1
			-- (il naît presque blanc, puis refroidit ; il se rallume quand le train lui passe dessus)
			local s = (a0 + ARC / 2) / 360 * f.tour
			local sous = t >= C.SORT and 1 - seg(math.abs(tete - LOCO * 0.5 * f.kt - s), 2 * f.k, 9 * f.k) or 0
			local chaud = math.max(0.75 * (1 - seg(t, q.ne + 0.04, q.ne + 0.30)), 0.40 * sous)
			if q.chaud == nil or math.abs(q.chaud - chaud) > 0.03 then
				q.chaud = chaud
				q.p.Color = ORANGE:Lerp(AMBRE, 0.25 + chaud)
			end
			voir(q, 1 - q.op * apparait * (1 - part) * math.min(proximite(f, q.m1, 0.6 * f.k), proximite(f, q.m2, 0.6 * f.k), proximite(f, q.m3, 0.6 * f.k)))
		end
	end
end

---------------------------------------------------------------------------
-- LES RONDS DE VAPEUR (ceux du couteau) : une couronne douce peinte sur une plaque invisible, et des bouffées posées sur son tour.
-- Au milieu, la nuit, très transparente : le train en sort, et il y retourne
---------------------------------------------------------------------------
local function placerBouffee(f, r)
	local a = r.a0 + r.n * 2.4 -- (l'angle d'or : elles se répartissent toutes seules)
	r.a.CFrame = f.hC.CFrame:ToObjectSpace(r.cf * CFrame.new(COURONNE.tour * f.rondX * math.cos(a), COURONNE.tour * f.rondY * math.sin(a), 0) * r.vers)
	r.n = r.n + 1
end
local function poserRond(f, r, t)
	local ferme = seg(t, r.t2, r.t2 + 0.20)
	if t <= r.t0 or ferme >= 1 then
		if r.tr ~= 1 then
			r.tr = 1
			for _, d in ipairs(r.images) do d.Transparency = 1 end
			for _, d in ipairs(r.tunnel) do d.Transparency = 1 end
		end
		return
	end
	local g = math.clamp(outBack(seg(t, r.t0, r.t1), 1.4), 0.05, 1.04) * (1 - 0.12 * ferme)
	if r.g == nil or math.abs(r.g - g) > 0.004 then
		r.g = g
		r.p.Size = Vector3.new(2 * f.rondX * g / COURONNE.bord, 2 * f.rondY * g / COURONNE.bord, 0.1)
	end
	-- (vue par la tranche, une image plate ne serait qu'un trait : elle s'efface, les bouffées font le rond)
	local c = r.cf:PointToObjectSpace(f.cam)
	local face = seg(math.abs(c.Z) / math.max(c.Magnitude, 0.1), 0.32, 0.60)
	local vu = face * (1 - ferme) * math.min(1, seg(t, r.t0, r.t1) * 3) * proximite(f, r.cf.Position, f.rondX)
	local tr = 1 - OPACITE.rond * vu
	if r.tr == nil or math.abs(r.tr - tr) > 0.004 then
		r.tr = tr
		for _, d in ipairs(r.images) do d.Transparency = tr end
		for _, d in ipairs(r.tunnel) do d.Transparency = 1 - OPACITE.tunnel * vu end
	end
	local veut = math.floor(r.tour * seg(t, r.t0, r.t1 + 0.03) + 0.5)
	if r.n < veut then
		placerBouffee(f, r)
		emettre(r.e, 1)
	elseif r.n >= r.tour then
		if unique(r, "bref", 1) then r.e.Lifetime = nombre(0.24, 0.34) end -- (celles qui suivent sont brèves)
		local plus = (t >= r.passe0 and r.passe or 0) + (t >= r.t2 - 0.05 and r.fin or 0)
		if r.n < r.tour + plus then
			placerBouffee(f, r)
			emettre(r.e, 1)
		end
	end
end

-- une plaque invisible et ses images ({ nom, couleur, face }), la première dessous
local function plaque(f, cf, images)
	local q = { p = O.hote(cf, Vector3.new(0.2, 0.2, 0.05), f.dossier), d = {} }
	for i, x in ipairs(images) do
		if image(x[1]) then
			local d = Instance.new("Decal")
			d.Texture, d.Color3, d.Face, d.Transparency, d.ZIndex = image(x[1]), x[2], x[3], 1, i
			d.Parent = q.p
			table.insert(q.d, d)
		end
	end
	return q
end
local function opacites(q, ...)
	for i, op in ipairs({ ... }) do
		local d = q.d[i]
		if d and math.abs(d.Transparency - (1 - op)) > 0.004 then d.Transparency = 1 - op end
	end
end
-- LA NUIT : une flaque étoilée sous l'hélice, puis un coin de nuit dans le ciel, où le train s'en va
local function poserNuit(f, t)
	local q = f.flaque
	if q then
		local g = outBack(seg(t, C.NUIT[1], C.NUIT[2]), 0.9)
		local fin = seg(t, 2.00, 2.45)
		if fin >= 1 then
			opacites(q, 0, 0)
		else
			local r = math.floor(40 * f.rayonNuit * 2 * math.max(g, 0.05) * (1 - 0.35 * in2(fin))) / 40
			if q.r ~= r then
				q.r = r
				q.p.Size = Vector3.new(math.max(r, 0.2), 0.05, math.max(r, 0.2))
			end
			local o = seg(t, C.NUIT[1], C.NUIT[1] + 0.15) * (1 - fin)
			opacites(q, OPACITE.nuit * o, (0.80 + 0.20 * math.sin(t * 9)) * o * seg(t, 0.12, 0.40))
		end
	end
	q = f.ciel
	if q then
		local nuit = seg(t, 2.20, 2.42) * (1 - seg(t, C.ETOILE + 0.06, C.ETOILE + 0.36))
		local u = t - C.ETOILE
		local etoile = u >= 0 and 1 - seg(t, 3.55, 3.84) or 0
		if nuit <= 0 and etoile <= 0 then
			opacites(q, 0, 0, 0)
		else
			local r
			if u < 0 then -- elle s'ouvre, puis se referme sur lui
				r = f.rayonCiel * 2 * (outBack(seg(t, 2.20, 2.70), 0.8) - 0.72 * in2(seg(t, C.ETOILE - 0.28, C.ETOILE)))
			else -- et de ce point naît l'étoile : un éclat, puis elle palpite
				r = f.rayonCiel * (0.88 + 0.90 * pic(u, 0.05, 0.16) + 0.26 * pic(u - 0.28, 0.07, 0.15)) * (1 - 0.45 * in2(seg(t, 3.45, 3.84)))
			end
			r = math.max(r, 0.3)
			if math.abs((q.r or 0) - r) > 0.02 * r then
				q.r = r
				q.p.Size = Vector3.new(r, r, 0.05)
			end
			opacites(q, OPACITE.nuitCiel * nuit, (0.75 + 0.25 * math.sin(t * 11)) * nuit, etoile)
			bouger(f, q, CFrame.lookAt(f.etoile, f.cam))
		end
	end
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function jouerSon(f, t)
	if f.son or t > 0.24 or not B.pret(SON.special) then return end -- (le premier bruit est à 0,25 s)
	f.son = B.jouer(SON.special, VOLUME.special * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, f.dossier)
	if t > 0.02 then f.son.TimePosition = t end
end

-- figée : la racine du corps, penchée en arrière (et poussée un peu vers le milieu de l'hélice, si un mur la serre)
local function racineFigee(f, pr)
	return CFrame.new(f.pied + f.recul * pr + HAUT * ((f.couchee > 0 and f.couchee or -CHUTE) * pr)) * CFrame.fromAxisAngle(f.axeBascule, f.bascule * pr) * CFrame.new(-f.pied) * f.squelette.racine.w0
end
-- la tête suit quelque chose (à peu près : elle est polie, pas élastique)
local function suivre(f, racine, p, dt, force)
	local v = racine:VectorToObjectSpace(p - racine.Position)
	local but = math.abs(v.X) + math.abs(v.Z) > 0.01 and math.clamp(math.atan2(-v.X, -v.Z), -1.15, 1.15) or 0
	local leve = math.clamp(math.atan2(v.Y - 2, math.sqrt(v.X * v.X + v.Z * v.Z)), -0.3, 0.7)
	local u = math.min(1, dt * 16)
	f.lacet = f.lacet + (but * force - f.lacet) * u
	f.nez = f.nez + (leve * 0.7 * force - f.nez) * u
	f.ajout.Neck = { f.nez, f.lacet, 0 }
end

local function dessinerVictime(f, t, dt)
	local S = f.squelette
	if t < C.REGARD then
		local pr = 0.94 * out3(seg(t, 0, C.FIGE)) + 0.06 * seg(t, C.FIGE, C.LAME + 0.2)
		if pr < 1 or f.pr ~= 1 then -- (figée : plus rien n'est recalculé)
			f.pr = pr
			poser(f, racineFigee(f, pr), pr, nil, nil, 0)
			montrer(f, 0)
		end
	elseif t < C.SAUT then
		-- le sifflet : elle tourne la tête, et ne quitte plus le train des yeux ; puis elle se ramasse
		local r = racineFigee(f, 1)
		suivre(f, r, t < C.SORT and f.entree or f.cfLoco.Position + HAUT * 2 * f.k, dt, seg(t, C.REGARD, C.REGARD + 0.10))
		local v = doux(seg(t, C.PLIE, C.SAUT - 0.05))
		poser(f, v > 0 and r:Lerp(f.ramassee, v) or r, 1, nil, f.POSE1, v)
		montrer(f, 0)
	elseif t < C.DEDANS then
		-- ELLE SAUTE vers le dernier wagon : droit en l'air d'abord, puis dans son sillage, par le côté du dedans. Elle se met à sa taille
		local u = seg(t, C.SAUT, C.DEDANS)
		local w = f.voitures[#f.voitures]
		local k = f.kt
		local but = w.cf * Vector3.new(-f.sens * (FENETRE.mur * k + 0.25), (FENETRE.appui + 0.2) * k, (w.r0 + FENETRE.recul) * k)
		local p0 = f.ramassee.Position
		local h, v = u ^ 2.8, 1 - (1 - u) ^ 1.7
		local p = Vector3.new(p0.X + (but.X - p0.X) * h, p0.Y + (but.Y - p0.Y) * v, p0.Z + (but.Z - p0.Z) * h)
		local vers = (but - p) * Vector3.new(1, 0, 1)
		local face = vers.Magnitude > 0.2 and CFrame.lookAt(p, p + vers) * CFrame.Angles(-0.30 * u, 0, 0) or CFrame.new(p) * f.ramassee.Rotation
		local tourne = doux(math.min(u / 0.55, 1))
		local cf = CFrame.new(p) * f.ramassee.Rotation:Lerp(face.Rotation, tourne)
		local kc = 1 + (f.kBord - 1) * doux(seg(u, 0.05, 0.85))
		f.ajout.Neck = { 0.2 * u, 0, 0 }
		grandeur(f, kc)
		poser(f, cf, 1, f.POSE1, f.POSE2, doux(math.min(u / 0.35, 1)), f.kCorps)
		montrer(f, seg(t, C.DEDANS - 0.035, C.DEDANS))
	else
		-- À LA FENÊTRE DU DERNIER WAGON : elle en jaillit, se penche, et fait de grands signes à celui qu'elle laisse
		effacer(f)
		local w = f.voitures[#f.voitures]
		local k = f.kt
		local recul = w.r0 + FENETRE.recul
		-- (elle se montre à la fenêtre du côté de celui qui regarde ; quand le train tourne, elle court à l'autre)
		local x = w.cf:PointToObjectSpace(f.cam).X
		if not f.bord then
			f.bord, f.tBord = x < 0 and -1 or 1, C.DEDANS
		elseif x * f.bord < -1.5 then
			f.bord, f.tBord, f.vire = -f.bord, t, 0
		end
		local sx = f.bord
		local s = f.tete(t) - recul * k
		if t >= C.PART or s > f.bout - 0.2 then
			if f.dedans ~= false then
				f.dedans = false
				for _, e in ipairs(S.ordre) do e.w = CFrame.new(f.centre) end
				montrer(f, 1)
				grandeur(f, 1) -- (le corps retrouve sa taille, caché)
			end
			return
		end
		grandeur(f, k * TAILLE_BORD)
		local kc = f.kCorps
		local sort = outBack(seg(t, f.tBord, f.tBord + 0.15), 1.5)
		local place = w.cf * Vector3.new(sx * (FENETRE.mur * k * sort + (-0.50 + 0.25 * seg(t, f.tBord + 0.05, f.tBord + 0.25)) * kc * sort), FENETRE.appui * k - 0.15 * kc, recul * k)
		-- elle se tourne vers lui : un peu le corps, le reste avec la tête
		local v = w.cf:VectorToObjectSpace(f.salut - place)
		local a = math.atan2(-v.X, -v.Z) + sx * PI / 2
		a = math.clamp((a + PI) % (2 * PI) - PI, -1.9, 1.9)
		f.vire = f.vire + (math.clamp(a * 0.7, -1.05, 1.05) - f.vire) * math.min(1, dt * 12)
		local racine = CFrame.new(place) * w.cf.Rotation * CFrame.Angles(0, -sx * PI / 2 + f.vire, 0) * CFrame.Angles(f.court and -0.30 or -0.62, 0, 0)
		f.ajout.Neck = { f.court and 0 or 0.30, math.clamp(a - f.vire, -0.9, 0.9), 0 }
		f.ajout.RightShoulder = { 0, 0, 0.50 * math.sin((t - C.DEDANS) * 25) }
		poser(f, racine, 1, FAIT_SIGNE, nil, 0, kc)
		montrer(f, math.max(1 - seg(t, f.tBord, f.tBord + 0.04), seg(t, C.PART - 0.08, C.PART)), true)
	end
end

local function placer(f, a, p) a.CFrame = CFrame.new(f.hC.CFrame:PointToObjectSpace(p)) end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	fabriquer(f, t)
	local tete = f.tete(t)
	-- dans le ciel, il rapetisse plus vite que la distance ne le ferait (par crans de 5 % : réécrire une taille coûte)
	local petit = f.court and 0 or seg(t, 2.35, C.PART - 0.02)
	f.kt = f.k * 0.95 ^ math.floor(28 * petit * petit)
	f.plein = f.court and 0 or doux(seg(t, 1.90, 2.12)) -- (loin au-dessus des têtes : les wagons deviennent pleins)

	poserNuit(f, t)
	if t >= C.RAILS[1] and f.bouge ~= false then
		poserVoie(f, t, tete)
		if tete > f.long + f.longTrain * f.kt + 8 * f.k then f.bouge = false for _, q in ipairs(f.voie) do voir(q, 1) end end
	end
	for _, r in ipairs(f.ronds) do poserRond(f, r, t) end
	if t >= C.ROND[2] - 0.12 and not f.parti then
		f.parti = t >= f.tFin
		poserTrain(f, t, tete)
		poserPhare(f, t, tete)
	end
	dessinerVictime(f, t, dt)

	-- le voile : un arrêt sur image, puis la lueur du fanal sur elle
	if f.voile then
		if t >= C.SAUT then
			f.voile:Destroy()
			f.voile = nil
		else
			local fige = seg(t, C.FIGE - 0.08, C.FIGE + 0.10) * (1 - seg(t, C.SAUT - 0.12, C.SAUT))
			f.voile.FillTransparency = 1 - (0.16 + 0.10 * seg(t, 0.95, 1.1)) * fige
			f.voile.OutlineTransparency = 1 - 0.45 * fige
		end
	end

	-- les escarbilles à la pointe de la voie, et les étoiles qui montent dans l'hélice
	if t >= C.RAILS[1] and t < C.RAILS[2] then
		local a = DEPART + pointe(t)
		placer(f, f.aPointe, (helice(f, a)))
		if unique(f, "escarbille", math.floor(t * 45 * f.lod)) then emettre(f.ePointe, 1) end
	end
	if t >= 0.30 and t < 1.5 and unique(f, "etincelle", math.floor((t - 0.30) / (0.12 / f.lod))) then emettre(f.eMonte, 1) end
	-- la cheminée
	while C.TCHOUF[f.souffle] and t >= C.TCHOUF[f.souffle] do
		f.souffle = f.souffle + 1
		local s = tete - CHEMINEE * f.kt
		if s > 0.5 * f.k and s < f.bout - f.k and f.cfLoco and (f.lod > 0.7 or f.souffle % 2 == 0) then
			placer(f, f.aCheminee, f.cfLoco * Vector3.new(0, HAUTEUR * f.kt, CHEMINEE * f.kt))
			emettre(f.eCheminee, 1)
		end
	end
	-- l'élan, puis « ding ding » : à bord
	if t >= C.SAUT and unique(f, "elan", 1) then emettre(f.eElan, math.max(5 * f.lod, 3)) end
	if t >= C.DEDANS - 0.05 and t < C.ECLAT + 0.20 then
		local w = f.voitures[#f.voitures]
		placer(f, f.aBord, w.cf * Vector3.new(f.sens * 1.2 * f.kt, 3.3 * f.kt, (w.r0 + FENETRE.recul) * f.kt))
		if t >= C.DEDANS - 0.03 and unique(f, "bord", 1) then emettre(f.eBord, 4) end
		if unique(f, "ding", t >= C.ECLAT + 0.12 and 2 or t >= C.ECLAT and 1 or nil) then emettre(f.eDing, 5) end
	end
	if f.lanternes and f.lanternes.p then
		local b = math.max(pic(t - C.ECLAT, 0.02, 0.09), pic(t - C.ECLAT - 0.12, 0.02, 0.16))
		if b > 0 or f.sonne then
			f.sonne = b > 0
			f.lanternes.p.Color = BRAISE:Lerp(AMBRE, b)
		end
	end
	-- la traîne : les deux rails s'éteignent derrière le dernier wagon
	if f.traines then
		local queue = tete - f.longTrain * f.kt
		local actif = queue > f.long and t < C.PART - 0.06
		if actif or f.trainait then
			local w = f.voitures[#f.voitures]
			for i, x in ipairs({ -1, 1 }) do
				for j, e in ipairs({ -1, 1 }) do
					placer(f, f.attaches[i][j], w.cf * Vector3.new(1.6 * x * f.kt + 0.22 * e * math.max(f.kt, 0.6 * f.k), -0.08 * f.kt, (w.r0 + WAGON) * f.kt))
				end
				if f.trainait ~= actif then f.traines[i].Enabled = actif end
			end
			f.trainait = actif
		end
	end
	if f.lum then
		f.lum.Brightness = 0.55 * seg(t, 0.30, 0.90) * (1 - seg(t, 2.05, 2.5)) + 0.35 * pic(t - C.ECLAT, 0.04, 0.3)
	end
	if not f.son and t >= C.SORT - 0.1 and unique(f, "secours", 1) then B.jouer(O.PSE.WHOOSH, 0.5 * f.volume, 0.6, 1.4, f.dossier) end

	-- UNE ÉTOILE S'ALLUME
	if t >= C.ETOILE and unique(f, "etoile", 1) then
		emettre(f.eHalo, 1)
		emettre(f.eEtoile, 1)
		emettre(f.ePoussiere, 6)
	end
end
local function maj(f, t, dt)
	if f.reste and t > 0.02 then -- (la vapeur, la nuit, le faisceau : fabriqués juste après l'image du kill)
		local r = f.reste
		f.reste = nil
		r(f)
	end
	O.image(f, dessiner, t, dt)
end

---------------------------------------------------------------------------
-- LA PLACE : où tient l'hélice, et où part le train
---------------------------------------------------------------------------
local function rayon(f, p, d, portee)
	local r = workspace:Raycast(p, d * portee, f.params)
	return r and r.Distance or portee
end
-- vers le ciel (sur nos maps, les collisions des bâtiments SONT des pièces invisibles ; l'enceinte, elle, n'arrête aucun rayon)
local function libreCiel(f, a, b)
	local d = b - a
	local long = d.Magnitude
	if long < 0.05 then return long end
	local r = workspace:Raycast(a, d, f.params)
	return r and r.Distance or long
end

-- une hélice d'échelle k, montant dans le sens donné : son pied (écarté des murs, et du tueur s'il est tout près), ou nil
local function essayer(f, k, sens, doucement)
	local monte = math.clamp((f.plafond - 1 - 7.6 * k) / (N_ARC * ARC / 360), PAS[1] * k, PAS[2] * k)
	local q = monte / (PAS[2] * k)
	f.k, f.kt, f.sens, f.R, f.monte, f.q = k, k, sens, RAYON * k, monte, q
	f.devers = DEVERS * q
	f.tour = math.sqrt((2 * PI * f.R) ^ 2 + monte ^ 2)
	f.plat, f.pente = 2 * PI * f.R / f.tour, monte / f.tour
	f.long = f.tour * N_ARC * ARC / 360
	local pied = Vector3.new(f.centre.X, f.pieds + 0.86 * k * q + 0.02, f.centre.Z)
	f.pivot = pied
	local besoin = f.R + 2.9 * k + 0.1 -- (le rond de vapeur est plus large que la voie)
	f.dedans = f.R - (DEMI + 1.2 * q) * k -- (ce que le train laisse libre à l'intérieur : il penche vers le dedans)
	-- elle reste dans l'hélice, sans que le train la frôle ; le tir la pousse un peu vers son milieu
	local aise = math.max(f.dedans - AISE * math.clamp((f.haut - f.bas) / 5.4, 1, 1.4), 0)
	local ecartMax = aise + POUSSEE
	if ecartMax < 0 then return false end
	-- la place libre dans 12 directions, à la hauteur où la voie y passe (une ou deux fois)
	local D = {}
	for i = 0, 11 do
		local a = 30 * i
		local _, d = helice(f, a)
		local l = besoin + ecartMax + 2
		for _, tour in ipairs({ a - 360, a, a + 360 }) do
			if tour >= DEPART - 10 and tour <= DEPART + N_ARC * ARC + 10 then
				local y = monte * (tour - DEPART) / 360
				for _, h in ipairs({ 0.3, 5.9 }) do l = math.min(l, rayon(f, pied + HAUT * math.max(y + h * k, 0.2), d, l)) end
			end
		end
		D[i + 1] = { d = d, l = l < besoin + ecartMax + 2 and l * 0.97 or l } -- (entre deux rayons, un mur plat est un peu plus près)
	end
	-- on pousse le pied de l'hélice loin de ce qui gêne
	local function caler(tueur)
		local c = Vector3.zero
		for _ = 1, 40 do
			local bouge = false
			for _, x in ipairs(D) do
				local trop = besoin - (x.l - c:Dot(x.d))
				if trop > 0.005 then c, bouge = c - x.d * (trop * 0.55), true end
			end
			if tueur then
				local trop = besoin - (f.ecart - 0.9 - c:Dot(f.devant))
				if trop > 0.005 then c, bouge = c - f.devant * (trop * 0.25), true end
			end
			if c.Magnitude > ecartMax then c = c.Unit * ecartMax end
			if not bouge then break end
		end
		local pire = 0
		for _, x in ipairs(D) do pire = math.max(pire, besoin - (x.l - c:Dot(x.d))) end
		return pire < 0.12 and c or nil
	end
	local c = f.ecart < besoin + 0.9 and f.ecart > 1 and caler(true) or caler(false)
	if not c then return false end
	f.pivot = pied + c
	f.recul = c.Magnitude > aise and c.Unit * (c.Magnitude - aise) or Vector3.zero
	f.decale = c - f.recul -- (d'elle, une fois figée, au milieu de l'hélice)
	local pousse = f.recul.Magnitude
	if pousse > 0.05 and rayon(f, f.centre - HAUT * 1.5, f.recul.Unit, pousse + 1.5) < pousse + 1.4 then return false end
	f.libre = math.huge
	for _, x in ipairs(D) do f.libre = math.min(f.libre, x.l - c:Dot(x.d)) end
	if doucement then return true end
	-- on pousse la section du train tout le long (ce que les rayons n'ont pas vu : linteau, poteau, caisse)
	local bloc = Vector3.new(5 * k, 6.3 * k, 0.1)
	local function gene(a, b)
		local p0, p1 = helice(f, a), helice(f, b)
		local o, d = p0 + HAUT * (3.35 * k), (p1 - p0) * 1.25
		return workspace:Blockcast(CFrame.lookAt(o, o + d), bloc, d, f.params) ~= nil
	end
	if gene(DEPART + 24, DEPART) then return false end -- (à rebours, puis d'un pas avant : un bloc ne voit pas ce dans quoi il commence)
	for i = -1, 19 do
		if gene(DEPART + i * 24, DEPART + i * 24 + 24) then return false end
	end
	return true
end
local function chercher(f, kMax, sens) -- rend l'échelle qui tient, ou nil
	if essayer(f, kMax, sens) then return kMax end
	if kMax < K_MIN + 0.01 or not essayer(f, K_MIN, sens, true) then return nil end -- (même la plus petite ne tient pas)
	local k = kMax
	while k > K_MIN do
		k = math.max(k * 0.80, K_MIN)
		if essayer(f, k, sens) then return k end
	end
	return nil
end

-- le départ vers le ciel : une courbe de Bézier, de la fin de l'hélice à l'endroit où s'allumera l'étoile
local function preparerCiel(f)
	local p0, d0, h0 = point(f, f.long)
	local oeil = f.oeil
	local essais = 0 -- (tout se décide dans l'image du kill : au-delà, le second rond)
	for _, h in ipairs(SITES) do
		for _, az in ipairs(AZIMUTS) do
			local r, e = math.rad(az) * f.sens, math.rad(h)
			local vers = (-f.devant * math.cos(r) + f.droite * math.sin(r)) * math.cos(e) + HAUT * math.sin(e)
			local q = oeil + vers * (LOIN[1] + f.ecart)
			local long = (q - p0).Magnitude
			local libre = libreCiel(f, p0 + HAUT * 3 * f.k, q)
			if libre < long - 0.1 then long = libre - 6 end
			if long >= LOIN[2] then
				local dir = (q - p0).Unit
				q = p0 + dir * long
				for _, elan in ipairs(ELANS) do
				essais = essais + 1
				if essais > 18 then return false end
				local p1 = p0 + d0 * (elan * long)
				local p2 = q - ((q - oeil).Unit * 0.4 - f.droite * (0.6 * f.sens)).Unit * (0.5 * long) -- (à la fin : de trois quarts, il s'éloigne)
				local T = { long = 0 }
				local avant
				local h = h0 -- (le haut du train : il suit la courbe sans vriller, même s'il se cabre, et se redresse peu à peu)
				for i = 0, 24 do
					local u = (i / 24) ^ 1.3 -- (plus serré au début, là où ça tourne)
					local v = 1 - u
					local p = p0 * (v * v * v) + p1 * (3 * v * v * u) + p2 * (3 * v * u * u) + q * (u * u * u)
					local d = (p1 - p0) * (3 * v * v) + (p2 - p1) * (6 * v * u) + (q - p2) * (3 * u * u)
					if avant then T.long = T.long + (p - avant).Magnitude end
					d = d.Unit
					h = (h - d * h:Dot(d)).Unit
					local droit = HAUT - d * d.Y
					if droit.Magnitude > 0.5 then h = h:Lerp(droit.Unit, 0.2).Unit end
					table.insert(T, { p = p, d = d, h = h, s = T.long })
					avant = p
				end
				local bon = true
				for _, b in ipairs({ { 1, 4 }, { 4, 6 }, { 6, 8 }, { 8, 10 }, { 10, 12 }, { 12, 15 }, { 15, 20 }, { 20, 25 } }) do
					-- on pousse la section du train (un peu plus loin que le tronçon : un bloc ne voit pas ce dans quoi il commence)
					local a, z = T[b[1]], T[b[2]]
					local d = (z.p - a.p) * (b[2] < 25 and 1.3 or 1)
					local o = a.p + a.h * (3.3 * f.k)
					local x = workspace:Blockcast(CFrame.lookAt(o, o + d, a.h), Vector3.new(5.8 * f.k, 6.8 * f.k, 0.1), d, f.params)
					local cote = d:Cross(a.h).Unit
					if x then bon = false end
					if bon and b[1] < 12 then -- (et de la place pour elle, penchée au dehors, le bras levé)
						o = z.p + z.h * (3.5 * f.k)
						if libreCiel(f, o, o + cote * (f.sens * 5.2 * f.k)) < 5.2 * f.k - 0.05 then bon = false end
					end
					if not bon then break end
				end
				if bon then
					f.table, f.etoile = T, q
					return true
				end
				end
			end
		end
	end
	return false
end

-- rien ne dépasse du sol : la flaque de nuit s'arrête au bord d'un vide ou d'une marche
local function rayonFlaque(f)
	if f.pieds - f.ySol > 0.8 then return 0 end
	local r = math.min(f.R * 1.35, f.libre - 0.05)
	while r > 1.5 do
		local bon = true
		for i = 0, 7 do
			local a = i / 8 * 2 * PI
			local p = Vector3.new(f.pivot.X + math.cos(a) * r * 0.85, f.ySol + 0.5, f.pivot.Z + math.sin(a) * r * 0.85)
			local s = workspace:Raycast(p, HAUT * -0.9, f.params)
			if not (s and math.abs(s.Position.Y - f.ySol) < 0.25) then bon = false break end
		end
		if bon then return r end
		r = r - 0.15 * f.R
	end
	return 0
end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local function troncon(f, recul, retour, pieces)
	local q = { pieces = {}, av = math.huge, ar = -math.huge }
	for _, x in ipairs(pieces) do
		local e = commander(f, decrire(x[1], recul, retour), x[2], x[3], x[4])
		e.opCiel = x[5]
		table.insert(q.pieces, e)
		q.av, q.ar = math.min(q.av, e.av), math.max(q.ar, e.ar)
	end
	return q
end
local function preparerTrain(f)
	local N, P = Enum.Material.Neon, Enum.Material.SmoothPlastic
	local leger = f.lod < 0.9 -- (un autre finisher joue déjà, ou il est loin)
	f.voie, f.train, f.roues, f.voitures, f.lisses = {}, {}, {}, {}, {}
	-- la voie d'abord : elle sert la première
	for i = 1, N_ARC do
		local q = decrire(f.sens > 0 and "Helice_D" or "Helice_G", 0, false)
		q.ky = f.k * f.q
		f.voie[i] = commander(f, q, N, ORANGE, OPACITE.voie)
		local a = DEPART + (i - 1) * ARC
		q.m1, q.m2, q.m3 = helice(f, a + 8), helice(f, a + ARC / 2), helice(f, a + ARC - 8)
	end
	local function volume(nom, op, ciel) return { nom .. "_Corps", P, NUIT, op, ciel } end
	local function aretes(nom, op, ciel) return { nom .. "_Traits", N, ORANGE, op, ciel } end
	local W, V, A, K = OPACITE.wagon, OPACITE.vitre, OPACITE.traitWagon, OPACITE.ciel
	f.train[1] = troncon(f, 0, false, { volume("Loco_Proue", OPACITE.loco), aretes("Loco_Proue", OPACITE.trait) })
	f.train[2] = troncon(f, 0, false, { volume("Loco_Chaudiere", OPACITE.loco), aretes("Loco_Chaudiere", OPACITE.trait), { "Loco_Chaudiere_Laiton", P, AMBRE, OPACITE.loco } })
	f.train[3] = troncon(f, 0, false, { volume("Loco_Cabine", OPACITE.loco), aretes("Loco_Cabine", OPACITE.trait), { "Loco_Vitre", N, AMBRE, OPACITE.loco } })
	f.phare = commander(f, decrire("Loco_Phare", 0, false), N, AMBRE, 1)
	for i = 1, 2 do f.roues[i] = commander(f, decrire("Loco_Roue", 0, false), P, BRAISE, OPACITE.loco) end
	if not leger then f.bielle = commander(f, decrire("Loco_Bielle", 0, false), N, AMBRE, OPACITE.trait) end
	for i = 1, f.wagons do
		local r0 = LOCO + JEU * i + WAGON * (i - 1)
		local function demi(nom, retour)
			local w = { volume(nom, W, K), aretes(nom, A, K) }
			if nom == "Wagon" then table.insert(w, { "Wagon_Vitres", N, AMBRE, V, K }) else table.insert(w, { "Queue_Lanternes", N, BRAISE, 1, 1 }) end
			return troncon(f, r0, retour, w)
		end
		f.voitures[i] = { r0 = r0, demi("Wagon", false), demi(i == f.wagons and "Queue" or "Wagon", true) }
	end
	f.lanternes = f.voitures[f.wagons][2].pieces[3]
	if not f.court then
		for i = 1, f.wagons + 1 do f.lisses[i] = commander(f, decrire("Rails", 0, false), N, ORANGE, 0.85) end
	end
end

local function preparerVapeur(f)
	local D, k = f.dossier, f.k
	f.hC = O.hote(CFrame.new(f.pivot + HAUT * (3.2 * k)), nil, D)
	local function attache(p)
		local a = Instance.new("Attachment")
		a.CFrame = CFrame.new(f.hC.CFrame:PointToObjectSpace(p))
		a.Parent = f.hC
		return a
	end
	local function vapeur(parent, props)
		local p = {
			Texture = image("bouffee"), Color = ColorSequence.new(VAPEUR), LightEmission = 0, LightInfluence = 0.7, Drag = 3,
			EmissionDirection = Enum.NormalId.Top, Rotation = nombre(-14, 14), RotSpeed = nombre(-16, 16),
		}
		for c, v in pairs(props) do p[c] = v end
		return O.emetteur(parent, p)
	end
	local function lueur(parent, props)
		local p = {
			Texture = image("etoile"), Color = ColorSequence.new(VAPEUR, AMBRE), LightEmission = 0.35, LightInfluence = 0, Drag = 2, Rotation = nombre(-20, 20),
			RotSpeed = nombre(-40, 40), SpreadAngle = Vector2.new(180, 180),
		}
		for c, v in pairs(props) do p[c] = v end
		return O.emetteur(parent, p)
	end
	-- la cheminée laisse une hélice de bouffées derrière elle : petites, vite transparentes (équité)
	f.aCheminee = attache(f.pivot)
	f.eCheminee = vapeur(f.aCheminee, {
		Lifetime = nombre(0.55, 0.75), Speed = nombre(1.6 * k, 2.6 * k), SpreadAngle = Vector2.new(12, 12), Drag = 1.5,
		Size = suite(0, 0.9 * k, 0.25, 2.2 * k, 1, 3.3 * k), Transparency = suite(0, 0.30, 0.25, 0.48, 0.5, 0.72, 1, 1),
	})
	-- la pointe de la voie crache des escarbilles ; des étoiles montent dans l'hélice
	f.aPointe = attache(f.pivot)
	f.ePointe = lueur(f.aPointe, {
		Lifetime = nombre(0.22, 0.38), Speed = nombre(3, 7), Size = suite(0, 1.5 * k, 0.4, 0.9 * k, 1, 0), Transparency = suite(0, 0, 0.6, 0.2, 1, 1), Acceleration = Vector3.new(0, -9, 0),
	})
	f.eMonte = lueur(O.hote(CFrame.new(f.pivot + HAUT * 0.3), Vector3.new(f.R * 1.1, 0.3, f.R * 1.1), D), {
		Lifetime = nombre(0.9, 1.3), Speed = nombre(2.4, 4.4), SpreadAngle = Vector2.new(4, 4), Drag = 0.4, EmissionDirection = Enum.NormalId.Top,
		Size = suite(0, 0, 0.2, 1.3 * k, 0.45, 0.7 * k, 0.65, 1.2 * k, 1, 0), Transparency = suite(0, 0.2, 0.8, 0.2, 1, 1),
	})
	-- son élan, et la bouffée par laquelle elle monte à bord
	f.eElan = vapeur(attache(f.pied + f.recul + HAUT * 0.5), {
		Lifetime = nombre(0.24, 0.36), Speed = nombre(3, 6), SpreadAngle = Vector2.new(80, 80), Size = suite(0, 0.7, 0.4, 1.5, 1, 1.9), Transparency = suite(0, 0.40, 0.5, 0.58, 1, 1), Drag = 5,
	})
	f.aBord = attache(f.pivot)
	f.eBord = vapeur(f.aBord, {
		Lifetime = nombre(0.24, 0.34), Speed = nombre(2 * k, 6 * k), SpreadAngle = Vector2.new(180, 180), Drag = 5, Size = suite(0, 1.8 * k, 0.3, 3.0 * k, 1, 3.8 * k), Transparency = suite(0, 0.30, 0.4, 0.45, 1, 1),
	})
	f.eDing = lueur(f.aBord, {
		Lifetime = nombre(0.30, 0.50), Speed = nombre(6 * k, 15 * k), Size = suite(0, 2.4 * k, 0.4, 1.5 * k, 1, 0), Transparency = suite(0, 0, 0.6, 0.1, 1, 1), ZOffset = 0.6,
	})
	-- l'étoile : un halo ambré, un coeur clair qui palpite deux fois, quelques poussières. (10 studs au plus : au loin, elle reste petite)
	local a = attache(f.etoile)
	local loin = f.court and 5.2 * k or math.clamp(0.16 * (f.etoile - f.cam).Magnitude, 2, 10)
	local vie = C.FIN - C.ETOILE - 0.06
	f.eHalo = lueur(a, {
		Texture = image("nuit") or image("bouffee"), Color = ColorSequence.new(AMBRE), LightEmission = 0.55, Lifetime = nombre(vie, vie), Speed = nombre(0, 0), Rotation = nombre(0, 0), RotSpeed = nombre(0, 0),
		Size = suite(0, 0.1 * loin, 0.08, 0.90 * loin, 0.3, 0.55 * loin, 0.5, 0.66 * loin, 1, 0.2 * loin), Transparency = suite(0, 0.25, 0.1, 0.45, 0.7, 0.60, 1, 1), ZOffset = f.court and 0.5 or 2,
	})
	f.eEtoile = lueur(a, {
		Color = ColorSequence.new(VAPEUR), LightEmission = 0.6, Brightness = 2, Lifetime = nombre(vie, vie), Speed = nombre(0, 0), Rotation = nombre(0, 0), RotSpeed = nombre(0, 0),
		Size = suite(0, 0.1 * loin, 0.07, loin, 0.28, 0.62 * loin, 0.46, 0.84 * loin, 0.7, 0.60 * loin, 1, 0), Transparency = suite(0, 0, 0.75, 0.05, 1, 1), ZOffset = f.court and 0.8 or 3,
	})
	f.ePoussiere = lueur(a, {
		Lifetime = nombre(0.35, 0.65), Speed = nombre(0.3 * loin, 0.9 * loin), Size = suite(0, 0.20 * loin, 1, 0), Transparency = suite(0, 0, 0.6, 0.2, 1, 1), ZOffset = f.court and 0.6 or 2.5,
	})
	-- les ronds
	f.rondX, f.rondY = 2.9 * k, 3.6 * k
	local function rond(s, vers)
		local p, d, _ = point(f, s)
		local plat = (d * Vector3.new(1, 0, 1)).Unit
		local r = { s = s, n = 0, a0 = s * 1.3, vers = CFrame.Angles(0, vers, 0), faits = {} }
		r.cf = repere(p + HAUT * math.max(2.95 * k, s == 0 and 3.6 * k - 0.86 * k * f.q or 0), plat, HAUT)
		local q = plaque(f, r.cf, { { "nuit", CIEL, Enum.NormalId.Front }, { "nuit", CIEL, Enum.NormalId.Back } })
		r.p, r.tunnel, r.images = q.p, q.d, {}
		for i, face in ipairs({ Enum.NormalId.Front, Enum.NormalId.Back }) do
			local d = Instance.new("Decal")
			d.Texture, d.Color3, d.Face, d.Transparency, d.ZIndex = image("rond"), VAPEUR, face, 1, 3
			d.Parent = r.p
			r.images[i] = d
		end
		r.a = attache(r.cf.Position)
		return r
	end
	local function bouffees(r) -- (elles durent autant que lui : ses moments d'abord)
		r.tour, r.passe, r.fin = f.lod < 0.9 and 5 or 8, f.lod >= 0.9 and 2 or 0, f.lod >= 0.9 and 2 or 1
		local taille = 1.9 * k
		local vie = r.t2 - r.t0 + 0.10
		r.e = vapeur(r.a, {
			EmissionDirection = Enum.NormalId.Front, Lifetime = nombre(vie * 0.94, vie), Speed = nombre(0.3, 0.9), SpreadAngle = Vector2.new(12, 12), Drag = 1.5,
			Size = suite(0, 0.55 * taille, 0.18, taille, 0.8, 1.06 * taille, 1, 1.25 * taille), Transparency = suite(0, 0.55, 0.12, 0.30, 0.72, 0.36, 1, 1),
		})
		table.insert(f.ronds, r)
	end
	f.ronds = {}
	local function quand(s) -- (l'instant où la pointe du train est en s)
		local a, b = C.SORT - 1, C.FIN + 2
		for _ = 1, 24 do
			local m = (a + b) / 2
			if f.tete(m) < s then a = m else b = m end
		end
		return (a + b) / 2
	end
	local r = rond(0, 0)
	r.t0, r.t1, r.t2, r.passe0 = C.ROND[1], C.ROND[2], quand(f.longTrain * k) + 0.04, C.SORT + 0.04
	f.entree = r.cf.Position
	bouffees(r)
	if f.court then
		r = rond(f.long, PI)
		local ouvre = quand(f.long)
		r.t0, r.t1, r.t2, r.passe0 = ouvre - 0.20, ouvre - 0.05, quand(f.long + f.longTrain * k) + 0.04, ouvre
		bouffees(r)
		f.tFin = r.t2
	else
		f.tFin = C.PART + 0.02
	end
	-- la nuit
	f.rayonNuit = rayonFlaque(f)
	if f.rayonNuit > 0 and image("nuit") then
		f.flaque = plaque(f, CFrame.new(f.pivot.X, f.ySol + 0.07, f.pivot.Z), { { "nuit", CIEL, Enum.NormalId.Top }, { "semis", VAPEUR, Enum.NormalId.Top } })
	end
	if not f.court and image("nuit") then
		-- (rond, face à nous, sans toucher un toit ni le sol)
		f.rayonCiel = 0.36 * math.min((f.etoile - f.cam).Magnitude, (f.etoile - f.oeil).Magnitude)
		local face = CFrame.lookAt(f.etoile, f.cam)
		for i = 0, 15 do
			local a = i / 16 * 2 * PI
			local l = rayon(f, f.etoile, face.RightVector * math.cos(a) + face.UpVector * math.sin(a), f.rayonCiel)
			if l < f.rayonCiel then f.rayonCiel = l * 0.88 end
		end
		f.ciel = plaque(f, CFrame.new(f.etoile), { { "nuit", CIEL, Enum.NormalId.Front }, { "semis", VAPEUR, Enum.NormalId.Front }, { "etoile", VAPEUR, Enum.NormalId.Front } })
	end
	-- le faisceau du fanal, et la traîne des rails
	local complet = f.lod >= 0.9
	f.portee = math.min(11 * k, math.sqrt(math.max(f.libre * f.libre - f.R * f.R, 0)) - 0.4)
	if complet and f.portee > 1.5 and image("faisceau") then
		f.aPhare, f.aLoin = attache(f.pivot), attache(f.pivot + HAUT)
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1, b.FaceCamera, b.Segments = f.aPhare, f.aLoin, true, 4
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = image("faisceau"), Enum.TextureMode.Stretch, 1, 0
		b.Color, b.LightEmission, b.LightInfluence, b.Transparency, b.Enabled = ColorSequence.new(AMBRE), 0.5, 0, NumberSequence.new(1), false
		b.Parent = f.hC
		f.faisceau = b
	end
	if not f.court then
		f.traines, f.attaches = {}, {}
		for i = 1, 2 do
			local a0, a1 = attache(f.pivot), attache(f.pivot + HAUT * 0.1)
			local q = Instance.new("Trail")
			q.Attachment0, q.Attachment1, q.FaceCamera, q.Lifetime, q.MinLength = a0, a1, true, 0.55, 0.1
			q.Color, q.LightEmission, q.LightInfluence = ColorSequence.new(AMBRE, ORANGE), 0.4, 0
			q.Transparency, q.Enabled = suite(0, 0.10, 0.5, 0.45, 1, 1), false
			q.Parent = f.hC
			f.attaches[i], f.traines[i] = { a0, a1 }, q
		end
	end
	if complet then f.lum = O.lumiereFinisher(f, f.hC, AMBRE, 12) end
	O.retenir(f)
end

-- rend false s'il n'y a pas la place (rien n'a été touché)
local function preparer(f, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.chantier, f.fait, f.ajout = {}, 0, {}
	f.souffle, f.lacet, f.nez, f.vire, f.plein, f.kCorps = 1, 0, 0, 0, 0, 1
	f.pieds = math.max(f.bas, f.ySol) -- (en l'air : l'hélice flotte à la hauteur de ses pieds)
	f.pied = Vector3.new(f.centre.X, f.bas, f.centre.Z)
	f.droite, f.devant = f.cote, -f.away -- (vus du tueur)
	f.squelette = squelette(f)
	if f.squelette.articules < 10 then return false end -- (un corps sans articulations ne saute pas dans un train)
	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z))

	-- LA TAILLE
	local tueur = typeof(posTueur) == "Vector3" and posTueur or f.cam - HAUT * 1.6
	f.oeil, f.salut = tueur + HAUT * 1.6, tueur + HAUT * 1.5
	f.ecart = ((tueur - f.centre) * Vector3.new(1, 0, 1)).Magnitude
	f.plafond = f.centre.Y - f.pieds + O.plafond(f, f.centre, 40)
	local E, D = TAILLE, TAILLE.D
	local kMax = E.pres + (E.normal - E.pres) * seg(f.ecart, D[1], D[2]) + (E.loin - E.normal) * seg(f.ecart, D[3], D[4])
	kMax = math.min(kMax, (f.plafond - 1) / 16.9)
	if kMax < K_MIN then return false end

	-- LA PLACE : le départ à droite ou à gauche, vers le ciel ; sinon il finit dans un second rond
	local trouve, sens, kSens
	f.court = false
	for _, x in ipairs({ 1, -1 }) do
		local k = chercher(f, kMax, x)
		if k then
			if preparerCiel(f) then
				trouve = true
				break
			end
			if not sens then sens, kSens = x, k end
		end
	end
	if not trouve then
		if not sens then return false end
		essayer(f, kSens, sens, true) -- (déjà vérifié : remet ses mesures, sans repousser les blocs)
		f.court = true
	end

	-- (elle glissait : le tir la relève, sinon ses jambes dépliées passeraient sous le sol)
	local r0, jambe = f.squelette.racine.w0, 0
	for _, e in ipairs(f.squelette.ordre) do
		if e.nom == "RightHip" or e.nom == "RightKnee" or e.nom == "RightAnkle" then jambe = jambe + e.p.Size.Y end
	end
	f.couchee = r0.Position.Y - f.bas < 0.6 * jambe and 0.95 * jambe - (r0.Position.Y - f.bas) or 0
	-- autour d'elle : en se figeant, ni sa tête ni ses bras ne touchent un mur, ni la place du train
	local autour, place = {}, f.centre + f.recul
	local dedans = f.dedans - 0.10
	for i = 1, ANNEAU do
		local a = (i - 1) / ANNEAU * 2 * PI
		local d = Vector3.new(math.cos(a), 0, math.sin(a))
		local l = math.min(rayon(f, Vector3.new(place.X, math.max(f.haut - 1.4, f.centre.Y), place.Z), d, 4), rayon(f, place - HAUT * 0.2, d, 4))
		local b = f.decale:Dot(d)
		autour[i] = math.min(l, b + math.sqrt(math.max(b * b + dedans * dedans - f.decale:Dot(f.decale), 0)))
	end
	local epaules = f.cote
	for _, m in ipairs(f.corps.membres) do
		if m.p.Name == "UpperTorso" or m.p.Name == "Torso" then
			local v = m.cf0.RightVector * Vector3.new(1, 0, 1)
			if v.Magnitude > 0.1 then epaules = v.Unit end
		end
	end
	local face, devant = HAUT:Cross(epaules), 9
	-- (penchée en arrière : de dos ou de face elle est mince, de profil ses épaules prennent deux studs)
	local taille = math.max(f.haut - f.bas, 2)
	local demi = (2.0 * math.abs(epaules:Dot(f.away)) + 0.7 * math.abs(face:Dot(f.away))) * taille / 5.4
	f.bascule = math.clamp((O.libreVers(autour, f.away) - demi - 0.45) / taille, 0, BASCULE)
	-- (hélice étroite : ses épaules ne peuvent pas reculer non plus)
	local large = f.dedans - f.decale.Magnitude
	f.bascule = math.min(f.bascule, math.max(math.sqrt(math.max(large * large - 4.2, 0)) - 0.5, 0) / (0.75 * taille))
	f.axeBascule = HAUT:Cross(f.away).Unit
	local c1 = CFrame.new(f.pied - HAUT * CHUTE) * CFrame.fromAxisAngle(f.axeBascule, f.bascule) * CFrame.new(-f.pied) * f.centre
	f.place = 9
	for i = 1, ANNEAU do
		if autour[i] < 4 then
			local a = (i - 1) / ANNEAU * 2 * PI
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			local libre = autour[i] - 0.35 - math.max((c1 - f.centre):Dot(d), 0)
			local c = math.abs(epaules:Dot(d))
			if c > 0.2 then f.place = math.min(f.place, (libre - 0.75 * math.sqrt(math.max(1 - c * c, 0))) / c) end
			if math.abs(face:Dot(d)) > 0.3 then devant = math.min(devant, (libre - 0.6 * c) / math.abs(face:Dot(d))) end
		end
	end
	f.tendus = math.clamp((devant - 1.5) / 1.2, 0, 1)
	local serre = f.dedans - f.decale.Magnitude < 2.7
	f.POSE1, f.POSE2 = serre and RAMASSEE_SERREE or RAMASSEE, serre and SAUTE_SERREE or SAUTE
	-- ramassée, prête à sauter : debout (même si elle glissait), tournée comme elle l'était
	local vers = r0.LookVector * Vector3.new(1, 0, 1)
	vers = vers.Magnitude > 0.1 and vers.Unit or -f.away
	local h = math.clamp(jambe > 0 and jambe or 2.7, 1.2, 4.5) * 0.60
	local pr = Vector3.new(r0.Position.X, f.pied.Y + h, r0.Position.Z) + f.recul
	f.ramassee = CFrame.lookAt(pr, pr + vers) * CFrame.Angles(-0.25, 0, 0)
	for _, e in ipairs(f.squelette.ordre) do
		e.taille = e.p.Size
		e.jambe = string.find(e.p.Name, "Leg", 1, true) ~= nil or string.find(e.p.Name, "Foot", 1, true) ~= nil
		local m = e.p:FindFirstChildWhichIsA("SpecialMesh")
		if m and m.MeshType == Enum.MeshType.FileMesh then e.maille, e.echelle = m, m.Scale end
	end

	-- LE TEMPS. Le dernier wagon est à sa place à 2,00 s ; ensuite le train garde son allure, puis s'envole
	local k = f.k
	f.kBord = k * TAILLE_BORD
	f.wagons = f.lod < 0.9 and 1 or WAGONS
	f.longTrain = LOCO + (JEU + WAGON) * f.wagons
	f.bout = f.court and f.long or math.huge
	local mode = f.court and "court" or "ciel"
	local dernier = LOCO + JEU * f.wagons + WAGON * (f.wagons - 1) + FENETRE.recul
	local sBord = (ATTRAPE[mode] - DEPART) / 360 * f.tour + dernier * k
	local vb = ALLURE[mode] * k
	local duree = C.ECLAT - C.SORT
	local va = 2 * sBord / duree - vb
	local sLent = sBord + vb * (C.LENT - C.ECLAT)
	local g = 0
	if not f.court then
		-- (il arrive à l'étoile pile à l'heure)
		local but, a, b = f.long + f.table.long - sLent, 0.01, 14
		for _ = 1, 30 do
			g = (a + b) / 2
			if vb / g * (math.exp(g * (C.PART - C.LENT)) - 1) < but then a = g else b = g end
		end
	end
	function f.tete(t)
		local x = t - C.SORT
		if x <= 0 then return va * x end
		if x <= duree then return va * x + (vb - va) / (2 * duree) * x * x end
		if f.court or t <= C.LENT then return sBord + vb * (t - C.ECLAT) end
		return sLent + vb / g * (math.exp(g * (math.min(t, C.PART + 0.05) - C.LENT)) - 1)
	end
	f.va, f.vb, f.g = va, vb, g
	f.tourne = math.min(va / (AXE_ROUE * k), TOUR_ROUE)
	f.cadre = CFrame.fromMatrix(f.pivot, f.droite, HAUT, f.devant)
	if f.court then
		local p = point(f, f.long)
		f.etoile = p + HAUT * (2.95 * k)
	end
	preparerTrain(f)
	f.ronds, f.reste = {}, preparerVapeur
	f.cfLoco = voiture(f, 0, 0, LOCO)
	if f.lod >= 0.7 then f.voile = O.voile(f, AMBRE, AMBRE) end
	return true
end

-- nil : modèle absent, ou pas la place d'une hélice (murs à moins de 2,5 studs, plafond trop bas) : l'appelant joue ONE WAY TICKET.
-- Dans ce cas rien n'a été touché : ni le corps, ni le son, et aucun objet ne reste
function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherNightExpress", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, r = pcall(preparer, f, posTueur)
	if not (ok and r) then
		f.dossier:Destroy()
		if not ok then error(r, 0) end
		return nil
	end
	jouerSon(f, 0)
	return f
end

return M
