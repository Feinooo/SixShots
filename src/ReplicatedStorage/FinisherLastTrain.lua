--[[
	SIX SHOTS — LES DEUX FINISHERS DU « LAST TRAIN » (le Bowie MYTHIC, id LastTrain, 2026-12-31). ModuleScript « FinisherLastTrain »
	dans ReplicatedStorage, lancé par Finishers via le registre Couteaux (nom « CouteauLastTrain »). Objets : ReplicatedStorage.
	LastTrainEffets (docs/couteaux/finishers/lasttrain/train.py) ; moments : docs/couteaux/DIRECTION_ARTISTIQUE.md §4.7 à §4.9, les
	sons LT_AllAboard et LT_EndOfLine sont calés dessus (audio/couteaux/lasttrain/SONS.md).
	  NORMAL « ALL ABOARD » (2 s) : la victime part mollement en arrière et se fige (0,30). À gauche, un rond de vapeur s'ouvre (0,36) ;
	    un coussin de vapeur la soulève, une petite locomotive de fonte se glisse sous elle (0,62, la cloche) : la voilà assise à
	    l'avant, bras en l'air. Elles entrent dans un second rond (0,85). Cinq bouffées montent, la dernière fait un anneau.
	  À 5 KILLS ET PLUS « END OF THE LINE » (3,20 s) : deux rails de lumière filent de gauche à droite, les traverses se posent une à une
	    (0,34 à 0,79). Le sifflet (0,70), un fanal grandit à gauche, elle tourne la tête (0,95), saute dans une bouffée... Le train
	    entier passe (1,20 à 1,65) et on la retrouve à la fenêtre du dernier wagon, qui fait signe. Les rails s'effacent.
	LE TRAIN EMMÈNE, IL NE HEURTE JAMAIS : le siège la rejoint à vitesse relative nulle (voir trajet), et le grand train passe quand elle
	n'est déjà plus là. Rien n'existe hors des deux ronds, posés à 1 stud des murs : une pièce qui en traverse un est raccourcie au plan
	du rond. Tout est local, sans collision ni ombre, et disparaît à la fin.
	ÉQUITÉ (audit du 2026-12-31) : le train n'est jamais un écran entre deux joueurs. Seule la LOCOMOTIVE est pleine, et elle ne cache un
	point de l'écran que 0,12 s au plus (etude/couverture.py) ; trop lente pour ça (voie courte), elle est translucide. Les wagons ne
	dépassent pas 0,22. Et qui ne voit pas la victime n'a qu'une voie courte (CONFORT) : rien ne file au coin du mur.
	Coût : 15 pièces (normal), 45 (spécial), 5 ou 6 émetteurs sans débit, 1 lumière, 1 voile ; aucune connexion à lui. Chiffres : NOTES.md.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, doux, outBack, pic = O.seg, O.out3, O.doux, O.outBack, O.pic
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = {
	normal = "rbxassetid://109542134069731", -- LT_AllAboard.wav (« rbxassetid://0 » : un souffle du jeu le remplace)
	special = "rbxassetid://81685983695502", -- LT_EndOfLine.wav (idem)
}
local VOLUME = { normal = 1.19, special = 1.22 } -- (les volumes conseillés dans audio/couteaux/lasttrain/SONS.md)
local IMAGES = {
	bouffee = "rbxassetid://124907795471858", -- LT_Bouffee.png (« rbxassetid://0 » : la fumée de base de Roblox la remplace)
	rond = "rbxassetid://80901117081598",    -- LT_Rond.png (idem : l'onde du Dawnlotus, déjà en ligne, le remplace)
}
M.SERIE_SPECIAL = 5
local NORMAL = {
	FIN = 2.20, SON = "normal", ECLAT = 0.85, FIGE = 0.30, LAME = 0.50, -- (le son dure 2,00 s ; 0,20 s de plus pour que l'anneau s'efface)
	HAUT = 4.5, PORTEE = 10, ROND = { 0.35, 0.43 }, SORT = 0.395,
	SOULEVE = { 0.40, 0.57 }, ASSISE = 0.62, SAUT = 0.52, -- SAUT : tout est bouché, elle part dans une bouffée
	TCHOUF = { 0.42, 0.52, 0.72, 0.80, 0.88 }, BOUFFEES = { 1.03, 1.18, 1.35, 1.54, 1.75 }, ANNEAUX = 1,
	LUMIERE = { 0.40, 0.24, 0.40 },
}
local SPECIAL = {
	special = true,
	FIN = 3.20, SON = "special", ECLAT = 1.55, FIGE = 0.30, LAME = 0.50,
	HAUT = 6, PORTEE = 18, ROND = { 0.70, 0.84 }, SORT = 0.88,
	RAILS = 0.30, TRAVERSES = { 0.34, 0.41, 0.475, 0.535, 0.59, 0.64, 0.685, 0.725, 0.76, 0.79 }, EFFACE = { 1.90, 2.40 },
	REGARD = { 0.87, 0.95 }, SAUT = 0.99, TRAIN = 1.20, DEFILE = 0.45, RENTRE = 1.87,
	-- (DEFILE : durée du passage, les « ta-tac » du son ; RENTRE : la queue est dans le rond de droite)
	TCHOUF = { 0.90, 0.95, 1.01, 1.07, 1.138, 1.20, 1.262, 1.324, 1.386, 1.448, 1.51 }, BOUFFEES = { 2.02, 2.32, 2.62 }, ANNEAUX = 3,
	LUMIERE = { 0.86, 0.34, 0.65 },
}
M.NORMAL, M.SPECIAL, M.IMAGES = NORMAL, SPECIAL, IMAGES

local PRES = { 5, 8, normal = 0.90, special = 0.75 } -- tueur à moins de 5 studs de la victime : tout à 90 % ou 75 % ; pleine taille à 8
local DERRIERE = 1.5             -- (studs) la voie passe à cette distance derrière elle (moins si un mur est là)
local MARGE = 1                  -- (studs) entre un rond et le mur
local CONFORT, MINIMUM = 4, 1.5  -- (studs) moins que CONFORT d'un côté : la voie pivote ; moins que MINIMUM partout : pas de train
local ANGLES = { 0, 30, 60, -30, -60 } -- (degrés) les voies essayées, en travers de la vue du tueur. En positif, le train s'éloigne de lui
local PENCHE = { normal = 0.5, special = 1.3 } -- (studs) ce qui dépasse du train côté tueur : ses genoux, elle à la fenêtre
local VITESSE = { 18, 50 }       -- (studs par seconde) ALL ABOARD
local PASSAGE = { 8, 0.1201 }    -- la locomotive est PLEINE si ses 8 studs (du modèle) qui cachent vraiment passent en 0,12 s au plus
local FROLE = 4                  -- (studs) la voie passe plus près que ça des yeux (elle a pivoté, au pied d'un mur) : locomotive « lente » aussi
local TOUR_ROUE = 21             -- (rad/s) au plus : au-delà, à 60 images par seconde, on ne voit plus tourner une roue à cinq rayons
local WAGONS = 3
-- opacités. La locomotive est un objet plein (fonte, laiton, roues) quand elle passe assez vite, sinon « lente ». Les wagons défilent
-- longtemps devant le tueur : on doit lire d'un coup d'oeil un adversaire 5 ou 10 studs derrière (équité : ne pas les remonter)
local OPACITE = { loco = 1, lente = 0.45, traitLent = 0.60, wagon = 0.22, vitre = 0.22, trait = 1, traitWagon = 0.45, phare = 1, rond = 0.62, traverse = 0.45, rail = 1 }

local NUIT = Color3.fromRGB(70, 84, 110)      -- la fonte (les volumes ; le modèle l'assombrit)
-- (réglé en jeu le 2026-12-31 : le néon éclaircit beaucoup ; à 235, 140, 50 les arêtes viraient au jaune citron)
local ORANGE = Color3.fromRGB(200, 90, 20)    -- les lignes de lumière, le foyer, les rails
local BRAISE = Color3.fromRGB(200, 54, 15)    -- les roues (pleines, sans néon), les lanternes
local AMBRE = Color3.fromRGB(200, 118, 44)    -- le fanal, les fenêtres, la bielle ; le laiton (sans néon)
local VAPEUR = Color3.fromRGB(246, 249, 255)  -- (blanche : la teinte repère « vapeur » de CouleursSkins ; elle était à 206, 212, 222)
local HAUT = Vector3.yAxis
local PI = math.pi

-- les cotes du modèle (train.py), pour un train de 6 studs de haut : distances depuis la pointe du chasse-pierres, vers l'arrière
local LOCO, WAGON, HAUTEUR, DEMI = 9, 7, 6, 1.94
local PONT, DOSSIER, CHEMINEE = 1.50, 2.95, 3.62  -- le siège (hauteur), la boîte à fumée (son dossier), la cheminée
local ROUES, AXE_ROUE, MANETON = { 5.35, 7.75 }, 0.98, 0.52
local FENETRE = { recul = WAGON - 2.26, appui = 2.45, mur = 1.70 } -- la grande fenêtre de la queue, depuis l'avant du dernier wagon
local VOIE = { sol = 0.11, rail = 0.26 }          -- dessus des traverses, dessus des rails
local COURONNE = { bord = 0.90, tour = 0.78 }      -- LT_Rond.png : où finit la vapeur, où est le milieu de l'anneau (1 = le bord de l'image)

local AUCUNE = "rbxassetid://0"
local SECOURS = { bouffee = "rbxasset://textures/particles/smoke_main.dds", rond = "rbxassetid://80535389390886" }
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or SECOURS[nom] end

local function fiche(serie) return (tonumber(serie) or 1) >= M.SERIE_SPECIAL and SPECIAL or NORMAL end
function M.eclat(serie) return fiche(serie).ECLAT end

local B = O.banque("LastTrainFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local NOMS = {
	"Loco_Proue_Corps", "Loco_Proue_Traits", "Loco_Chaudiere_Corps", "Loco_Chaudiere_Traits", "Loco_Cabine_Corps", "Loco_Cabine_Traits",
	"Loco_Chaudiere_Laiton", "Loco_Vitre", "Loco_Phare", "Loco_Roue", "Loco_Bielle", "Wagon_Corps", "Wagon_Traits", "Wagon_Vitres",
	"Queue_Corps", "Queue_Traits", "Queue_Lanternes", "Rails", "Traverse",
}
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("LastTrainEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans train)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("LastTrainEffets", 20) then
		pcall(O.precharger, ReplicatedStorage.LastTrainEffets, { image("bouffee"), image("rond") })
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (comme la coupe commune des couteaux)
-- angles en radians : rx > 0 = le bras ou la cuisse vers l'avant, le torse et la tête vers l'arrière ; rz = le bras s'écarte
---------------------------------------------------------------------------
-- figée : partie en arrière, bras ouverts, genoux mous (s'ajoute à sa pose du moment)
local FIGEE = {
	Waist = { 0.18, 0.08, -0.04 }, Neck = { 0.06, 0.10, -0.06 },
	RightShoulder = { 0.35, 0, 0.80 }, LeftShoulder = { 0.30, 0, -0.90 }, RightElbow = { 0.65, 0, 0 }, LeftElbow = { 0.65, 0, 0 },
	RightWrist = { 0.3, 0, 0 }, LeftWrist = { 0.3, 0, 0 }, RightHip = { 0.30, 0, 0.08 }, LeftHip = { 0.24, 0, -0.10 },
	RightKnee = { -0.65, 0, 0 }, LeftKnee = { -0.60, 0, 0 }, RightAnkle = { 0.28, 0, 0 }, LeftAnkle = { 0.26, 0, 0 },
}
-- les trois suivantes sont des poses entières. Assise à l'avant de la locomotive, bras en l'air, comme sur un manège
local ASSISE = {
	Waist = { 0.12, 0, 0 }, Neck = { 0.05, 0, 0 },
	RightShoulder = { 2.85, 0, 0.62 }, LeftShoulder = { 2.85, 0, -0.62 }, RightElbow = { 0.10, 0, 0 }, LeftElbow = { 0.10, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 1.42, 0, 0.14 }, LeftHip = { 1.42, 0, -0.14 },
	RightKnee = { -0.62, 0, 0 }, LeftKnee = { -0.90, 0, 0 }, RightAnkle = { 0.15, 0, 0 }, LeftAnkle = { 0.15, 0, 0 },
}
-- elle saute dans la bouffée
local SAUTE = {
	Waist = { -0.10, 0, 0 }, Neck = { 0.10, 0, 0 },
	RightShoulder = { 2.70, 0, 0.35 }, LeftShoulder = { 2.50, 0, -0.40 }, RightElbow = { 0.35, 0, 0 }, LeftElbow = { 0.35, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 1.05, 0, 0.10 }, LeftHip = { 0.80, 0, -0.10 },
	RightKnee = { -1.35, 0, 0 }, LeftKnee = { -1.20, 0, 0 }, RightAnkle = { -0.2, 0, 0 }, LeftAnkle = { -0.2, 0, 0 },
}
-- penchée à la fenêtre : un grand signe du bras droit, l'autre main sur l'appui, à genoux sur la banquette
local FAIT_SIGNE = {
	Waist = { -0.22, 0, 0 }, Neck = { 0.25, 0, 0 },
	RightShoulder = { 0.25, 0, 2.55 }, LeftShoulder = { 0.95, 0, -0.50 }, RightElbow = { 0.15, 0, 0 }, LeftElbow = { 0.70, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 0.10, 0, 0.05 }, LeftHip = { 0.10, 0, -0.05 },
	RightKnee = { -1.60, 0, 0 }, LeftKnee = { -1.60, 0, 0 }, RightAnkle = { -0.4, 0, 0 }, LeftAnkle = { -0.4, 0, 0 },
}
local BRAS = { RightShoulder = true, LeftShoulder = true }
-- face à un mur, ses bras se lèvent moins vers l'avant (ces articulations-là)
local TENDUS = { RightShoulder = true, LeftShoulder = true, RightElbow = true, LeftElbow = true, RightWrist = true, LeftWrist = true }
-- près d'un mur, bras et jambes s'écartent moins : { distance du pivot au bord extérieur du membre, longueur du membre }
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

-- pose tout le corps (e.w) : sa racine, à quel point elle est figée (0 à 1), puis à quel point elle a pris la pose A (0 à 1)
-- f.ajout[articulation] = { rx, ry, rz } en plus (la tête qui se tourne, le bras qui fait signe)
local function poser(f, racine, pr, A, v)
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			local a, b, plus = FIGEE[e.nom], A and A[e.nom], f.ajout[e.nom]
			local px, py, pz = 0, 0, 0
			if plus then px, py, pz = plus[1], plus[2], plus[3] end
			local T = e.T0
			if a and v < 1 then
				local rx, rz = a[1] * pr, a[3] * pr
				local x = ECART[e.nom]
				if x and f.place < x[1] + x[2] then
					local m = math.asin(math.clamp((f.place - x[1]) / x[2], 0.03, 1))
					rz = math.clamp(rz, -m, m)
				end
				if TENDUS[e.nom] then rx = rx * f.tendus end
				T = CFrame.Angles(rx + px, a[2] * pr + py, rz + pz) * T
			end
			if b and v > 0 then
				local rx, rz = b[1], b[3] + pz
				if BRAS[e.nom] then -- (plafond bas : les bras se lèvent moins haut ; mur tout près : ils s'écartent moins)
					rx = math.min(rx, 1.5 + 1.25 * f.leve)
					local m = math.min(1.45 + 1.6 * f.leve, f.ecarte)
					rz = math.clamp(rz, -m, m)
				end
				local but = CFrame.Angles(rx + px, b[2] + py, rz)
				T = v >= 1 and but or T:Lerp(but, v)
			end
			e.w = e.parent.w * e.c0 * T * e.c1inv
		else
			e.w = e.parent.w * e.rel
		end
	end
end

-- applique la pose. fondu : 0 visible, 1 disparue ; ronds : rien ne dépasse des deux ronds ; murs : un membre qui atteindrait un
-- mur en s'agitant est déjà dans la vapeur
local function montrer(f, fondu, ronds, murs)
	for _, e in ipairs(f.squelette.ordre) do
		if e.p.Parent then
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, e.w)
			local k = fondu
			if ronds then
				local s = (e.w.Position - f.origine):Dot(f.sens)
				if s + e.r * 0.6 > f.dd or s - e.r * 0.6 < -f.dg then k = 1 end
			end
			if murs then
				local d = (e.w.Position - f.centre) * Vector3.new(1, 0, 1)
				local libre = d.Magnitude > 0.5 and O.libreVers(f.autour, d.Unit) or 4
				if libre < 4 and d.Magnitude > libre - e.r * 0.8 then k = 1 end
			end
			if (ronds or murs) and e.suit and e.parent.k == 1 then k = 1 end -- (cheveux et chapeau partent avec la tête)
			if e.k ~= k then
				e.k = k
				e.p.Transparency = e.t0 + (1 - e.t0) * k
				for _, x in ipairs(e.decals) do x.p.Transparency = x.t0 + (1 - x.t0) * k end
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
-- LA VOIE : où elle passe, jusqu'où elle est libre
---------------------------------------------------------------------------
local function rayon(f, p, d, portee)
	local r = workspace:Raycast(p, d * portee, f.params)
	return r and r.Distance or portee
end
local function tourner(v, degres) return CFrame.fromAxisAngle(HAUT, math.rad(degres)):VectorToWorldSpace(v) end

-- une voie possible : sens de la marche (de gauche à droite pour le tueur), recul derrière la victime, place libre de chaque côté.
-- On pousse toute la section du train (Blockcast), de sa place vers la gauche puis vers la droite. Un tir de forme ne voit pas ce
-- qu'il touche déjà au départ : il part donc d'un peu en arrière, et des rayons mesurent d'abord la place derrière et devant elle
local function mesurer(f, angle)
	local sens = tourner(f.cote, angle)
	local n = HAUT:Cross(sens) -- (à l'opposé du tueur)
	local derriere, devant = 5, 5
	local haut = math.min(f.plafond - 0.15, math.max(f.H * 1.12, 5.7))
	for _, y in ipairs({ 0.4, 1.6, 3.2, 4.6, haut - 0.1 }) do
		local p = Vector3.new(f.centre.X, f.pieds + math.min(y, haut), f.centre.Z)
		derriere, devant = math.min(derriere, rayon(f, p, n, 5)), math.min(devant, rayon(f, p, -n, 5))
	end
	local v = { angle = angle, sens = sens, n = n, dd = 0, dg = 0, kw = 1, e = 0, note = angle < 0 and angle * 0.05 or -angle * 0.025 } -- (droit devant d'abord ; vers le tueur, seulement s'il n'y a rien d'autre)
	local plein = DEMI * f.k * 1.2 -- (les ronds sont un peu plus larges que le train)
	v.kw = math.clamp((derriere + devant - 0.5 - f.penche) / (2 * plein), 0.55, 1) -- (couloir étroit : un train plus étroit)
	local demi = plein * v.kw
	local loin, pres = math.min(DERRIERE, derriere - demi - 0.25), -(devant - f.penche - demi - 0.25)
	if loin < pres then return v end
	v.e = loin
	v.marges = math.min(derriere - loin, devant + loin)
	local axe = Vector3.new(f.centre.X, f.pieds, f.centre.Z) + n * loin
	local depart = axe - n * (f.penche / 2) + HAUT * ((haut + 0.35) / 2)
	local cadre = CFrame.lookAt(depart, depart + sens)
	local bloc = Vector3.new(2 * demi + f.penche, math.max(haut - 0.35, 0.5), 0.1)
	local function libre(d)
		local portee = f.portee + MARGE
		local r = workspace:Blockcast(cadre - d * 0.5, bloc, d * (portee + 0.5), f.params)
		local l = r and r.Distance - 0.5 or portee
		for _, y in ipairs({ 0.8, 2.6, 4.4 }) do
			l = math.min(l, rayon(f, axe + HAUT * math.min(y, haut), d, portee))
		end
		return math.clamp(l - MARGE, 0, f.portee)
	end
	v.dd, v.dg = libre(sens), libre(-sens)
	local m = math.min(v.dd, v.dg)
	v.note = v.note + math.min(m, CONFORT) + (m >= MINIMUM and 10 or 0)
	return v
end
local function choisirVoie(f)
	local mieux
	for _, a in ipairs(ANGLES) do
		local v = mesurer(f, a)
		if not mieux or v.note > mieux.note then mieux = v end
		if a == 0 and math.min(v.dd, v.dg) >= CONFORT then break end
	end
	return mieux
end

---------------------------------------------------------------------------
-- LE TRAIN : des tronçons, chacun raccourci au plan du rond qu'il traverse
---------------------------------------------------------------------------
-- la place d'une pièce dans le train (avant = -Z, studs du modèle) ; retour : la seconde moitié d'un wagon est la première, retournée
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
		q.p.Size = etirer(q, f.k * f.kw, f.k, f.k)
	end)
	return q
end
local function fabriquer(f, t)
	local n = #f.chantier
	if f.fait >= n then return end
	local jusque = math.clamp(math.ceil(n * t / (f.C.SORT - 0.06)), math.min(f.fait + 2, n), n)
	for i = f.fait + 1, jusque do f.chantier[i]() end
	f.fait = jusque
end
local function troncon(f, recul, retour, pieces)
	local q = { pieces = {}, av = math.huge, ar = -math.huge }
	for _, x in ipairs(pieces) do
		local e = commander(f, decrire(x[1], recul, retour), x[2], x[3], x[4])
		table.insert(q.pieces, e)
		q.av, q.ar = math.min(q.av, e.av), math.max(q.ar, e.ar)
	end
	table.insert(f.train, q)
end
local function voir(q, tr)
	if q.p and q.tr ~= tr then
		q.tr = tr
		q.p.Transparency = tr
	end
end
-- jamais devant les yeux : tout s'efface à l'approche d'une caméra (s0 à s1 : la place de la pièce le long de la voie)
local function proximite(f, s0, s1)
	local c = f.camVoie
	local x, y, s = math.max(math.abs(c.X) - f.demi, 0), math.max(c.Y - f.H, -c.Y, 0), math.max(s0 + c.Z, -c.Z - s1, 0)
	return seg(math.sqrt(x * x + y * y + s * s), 0.7, 2.6)
end
local function bouger(f, q, cf)
	table.insert(f.bulkP, q.p)
	table.insert(f.bulkC, cf)
end
-- tete : place de la pointe du train le long de la voie (0 : en face de la victime)
local function poserTroncon(f, q, tete)
	local k = f.k
	local av, ar = tete - q.av * k, tete - q.ar * k
	local av2, ar2 = math.min(av, f.dd), math.max(ar, -f.dg)
	if av2 - ar2 < 0.04 then
		if q.vu then
			q.vu = false
			for _, x in ipairs(q.pieces) do voir(x, 1) end
		end
		return
	end
	q.vu = true
	local kz = k * (av2 - ar2) / (av - ar)
	local change = q.kz == nil or math.abs(q.kz - kz) > 0.002
	if change then q.kz = kz end
	local proche = proximite(f, ar2, av2)
	for _, x in ipairs(q.pieces) do
		if change then x.p.Size = etirer(x, k * f.kw, k, kz) end
		voir(x, 1 - x.op * proche)
		bouger(f, x, f.voie * CFrame.new(x.x * k * f.kw, f.rail + x.y * k, -av2 + (x.z - q.av) * kz) * x.rot)
	end
end
-- une pièce qui tourne (roue, bielle) : elle se montre ou se cache d'un coup. demi : sa demi-longueur
local function poserTournante(f, q, s, demi, cf)
	if s + demi > f.dd or s - demi < -f.dg then
		voir(q, 1)
		return
	end
	voir(q, 1 - q.op * proximite(f, s - demi, s + demi))
	bouger(f, q, cf)
end
local function poserTrain(f, t)
	local tete, k = f.tete(t), f.k
	for _, q in ipairs(f.train) do poserTroncon(f, q, tete) end
	-- les roues et la bielle (vers l'avant : le haut de la roue va vers -Z)
	local a = f.tourne * (t - f.t0Train)
	for i, q in ipairs(f.roues) do
		local s = tete - ROUES[i] * k
		poserTournante(f, q, s, AXE_ROUE * k, f.voie * CFrame.new(0, f.rail + AXE_ROUE * k, -s) * CFrame.Angles(-a, 0, 0) * q.rot)
	end
	if f.bielle then
		local s = tete - (ROUES[1] + ROUES[2]) / 2 * k
		local y, z = math.cos(a) * MANETON * k, -math.sin(a) * MANETON * k
		poserTournante(f, f.bielle, s - z, 1.42 * k, f.voie * CFrame.new(0, f.rail + AXE_ROUE * k + y, -s + z) * f.bielle.rot)
	end
	-- le fanal : il grandit d'abord dans le rond de gauche, puis part avec la locomotive
	local q = f.phare
	local s = math.max(tete - q.z * k, -f.dg + 0.08)
	local grandit = doux(seg(t, f.tSort - (f.C.special and 0.24 or 0.05), f.tSort + q.z * k / f.v))
	if not q.p or grandit <= 0 or s > f.dd - 0.05 then
		voir(q, 1)
	else
		if q.g ~= grandit then
			q.g = grandit
			q.p.Size = etirer(q, k * (0.15 + 0.85 * grandit), k * (0.15 + 0.85 * grandit), k)
		end
		voir(q, 1 - q.op * proximite(f, s, s))
		bouger(f, q, f.voie * CFrame.new(q.x * k, f.rail + q.y * k, -s) * q.rot)
	end
end

---------------------------------------------------------------------------
-- LES RONDS DE VAPEUR, LES RAILS
---------------------------------------------------------------------------
-- UN ROND, C'EST DE LA VAPEUR, pas un objet (en maillage, il faisait un rocher de verre) : une couronne douce peinte sur une plaque
-- invisible, dans le plan du rond, et des bouffées posées une à une sur son tour, qui regardent toujours la caméra. Le milieu reste vide
local function placerBouffee(f, r) -- (le repère est à sa place quand la bouffée naît, à la fin de l'image)
	local a = r.a0 + r.n * 2.4 -- (l'angle d'or : elles se répartissent toutes seules)
	r.a.CFrame = f.hC.CFrame:ToObjectSpace(f.voie * CFrame.new(COURONNE.tour * f.rondX * math.cos(a), f.rondH + COURONNE.tour * f.rondY * math.sin(a), -r.s) * r.vers)
	r.n = r.n + 1
end
local function poserRond(f, r, t)
	local ferme = seg(t, r.t2, r.t2 + 0.20)
	if t <= r.t0 or ferme >= 1 then
		if r.tr ~= 1 then
			r.tr = 1
			for _, d in ipairs(r.images) do d.Transparency = 1 end
		end
		return
	end
	local g = math.clamp(outBack(seg(t, r.t0, r.t1), 1.4), 0.05, 1) * (1 + 0.015 * math.sin(t * 13 + r.s)) * (1 - 0.12 * ferme) / 1.015
	if r.g == nil or math.abs(r.g - g) > 0.004 then
		r.g = g
		r.p.Size = Vector3.new(2 * f.rondX * g / COURONNE.bord, 2 * f.rondY * g / COURONNE.bord, 0.1)
	end
	-- (vue par la tranche, une image plate ne serait qu'un trait : elle s'efface, les bouffées font le rond)
	local c = f.camVoie
	local dx, dy, dz = c.X, c.Y - f.rondH, c.Z + r.s
	local face = seg(math.abs(dz) / math.max(math.sqrt(dx * dx + dy * dy + dz * dz), 0.1), 0.32, 0.60)
	local tr = 1 - OPACITE.rond * face * (1 - ferme) * math.min(1, seg(t, r.t0, r.t1) * 3) * proximite(f, r.s, r.s)
	if r.tr == nil or math.abs(r.tr - tr) > 0.004 then
		r.tr = tr
		for _, d in ipairs(r.images) do d.Transparency = tr end
	end
	-- son tour se dessine en s'ouvrant, une bouffée par image ; deux de plus quand le train passe, deux quand il se ferme
	local veut = math.floor(r.tour * seg(t, r.t0, r.t1 + 0.03) + 0.5)
	if r.n < veut then
		placerBouffee(f, r)
		emettre(r.e, 1)
	elseif r.n >= r.tour then
		if unique(r, "bref", 1) then r.e.Lifetime = nombre(0.24, 0.34) end -- (celles qui suivent sont brèves)
		local plus = (t >= r.t1 + 0.05 and r.passe or 0) + (t >= r.t2 - 0.05 and r.fin or 0)
		if r.n < r.tour + plus then
			placerBouffee(f, r)
			emettre(r.e, 1)
		end
	end
end

-- les rails avancent avec les traverses : à l'instant de chaque coup de bois, leur bout est sur elle
local function boutRails(f, t)
	local s0, t0 = -f.dg, SPECIAL.RAILS
	for _, x in ipairs(f.traverses) do
		if t < x.t then return s0 + (x.s - s0) * seg(t, t0, x.t) end
		s0, t0 = x.s, x.t
	end
	return s0 + (f.dd - s0) * seg(t, t0, t0 + 0.04)
end
local function poserVoie(f, t)
	local C, k = f.C, f.k
	local bout = boutRails(f, t)
	local debut = -f.dg + (f.dg + f.dd) * seg(t, C.EFFACE[1], C.EFFACE[2]) -- (ils s'effacent dans le même sens)
	local q = f.rails
	if not q.p or bout - debut < 0.05 then
		voir(q, 1)
	else
		if q.long == nil or math.abs(q.long - (bout - debut)) > 0.01 then
			q.long = bout - debut
			q.p.Size = etirer(q, k * f.kw, k, q.long)
		end
		voir(q, 1 - q.op)
		bouger(f, q, f.voie * CFrame.new(0, VOIE.sol * k + q.y * k, -(bout + debut) / 2) * q.rot)
	end
	for _, x in ipairs(f.traverses) do
		if not x.q.p or t < x.t - 0.05 or debut >= x.s then
			voir(x.q, 1)
		else
			local pose = seg(t, x.t - 0.05, x.t)
			if x.pose ~= pose then -- (posée, elle ne bouge plus)
				x.pose = pose
				bouger(f, x.q, f.voie * CFrame.new(0, VOIE.sol * k + x.q.y * k + 0.5 * (1 - pose * pose), -x.s) * x.q.rot)
			end
			voir(x.q, 1 - x.q.op * pose * seg(x.s - debut, 0, 1.5) * proximite(f, x.s, x.s))
		end
	end
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function jouerSon(f, t)
	if f.son or t > 0.32 or not B.pret(SON[f.C.SON]) then return end -- (le premier bruit des fichiers est à 0,33 s)
	f.son = B.jouer(SON[f.C.SON], VOLUME[f.C.SON] * f.volume, f.vitesse, f.C.FIN / f.vitesse + 0.5, f.dossier)
	if t > 0.02 then f.son.TimePosition = t end
end

-- figée : la racine du corps, penchée en arrière
local function racineFigee(f, pr)
	return CFrame.new(f.pied - HAUT * (CHUTE * pr)) * CFrame.fromAxisAngle(f.axeBascule, f.bascule * pr) * CFrame.new(-f.pied) * f.squelette.racine.w0
end

-- ALL ABOARD, le long de la voie : elle s'élance avant d'être rejointe, et le siège arrive sous elle exactement à sa vitesse.
-- Il reste entre eux (v / 2d)(d - x)² studs, x allant de 0 à d : jamais négatif, nul sans à-coup. Aucun choc possible
local function trajet(f, t)
	local x = t - (f.C.ASSISE - f.elan / 2)
	if x <= 0 then return 0 end
	if x < f.elan then return 0.5 * f.v / f.elan * x * x end
	return f.v * (t - f.C.ASSISE)
end

local function sauter(f, t) -- elle disparaît dans une bouffée (le grand train, ou quand tout est bouché)
	local x = t - f.C.SAUT
	local fondu = seg(x, 0.06, 0.11)
	if fondu >= 1 then
		effacer(f)
		return
	end
	local v = doux(seg(x, 0, 0.10))
	poser(f, CFrame.new(HAUT * (f.bond * out3(seg(x, 0, 0.11)))) * racineFigee(f, 1), 1, SAUTE, v)
	montrer(f, fondu, false, true)
end

local function dessinerVictime(f, t)
	local C, S = f.C, f.squelette
	local bouge = C.special and C.REGARD[1] or f.bouche and C.SAUT or C.SOULEVE[1]
	if t < bouge then
		local pr = 0.94 * out3(seg(t, 0, C.FIGE)) + 0.06 * seg(t, C.FIGE, C.LAME + 0.2)
		if pr < 1 or f.pr ~= 1 then -- (figée : plus rien n'est recalculé)
			f.pr = pr
			poser(f, racineFigee(f, pr), pr, nil, 0)
			montrer(f, 0)
		end
	elseif C.special and not f.bouche and t >= C.TRAIN - 0.05 then
		-- À LA FENÊTRE DU DERNIER WAGON
		effacer(f)
		local s = f.tete(t) - f.fenetre * f.k
		if s < -f.dg - 1.5 or s > f.dd + 1.5 then
			if f.dedans then
				f.dedans = false
				for _, e in ipairs(S.ordre) do e.w = CFrame.new(f.centre) end
				montrer(f, 1)
			end
			return
		end
		f.dedans = true
		-- elle regarde le tueur, et lui fait de grands signes
		local vers = S.torse.w:VectorToObjectSpace(f.salut - S.torse.w.Position)
		f.ajout.Neck = { 0, math.clamp(math.atan2(-vers.X, -vers.Z), -0.9, 0.9), 0 }
		f.ajout.RightShoulder = { 0, 0, 0.50 * math.sin((t - C.TRAIN) * 27) }
		local racine = f.voie * CFrame.new(FENETRE.mur * f.k * f.kw - 0.30, f.rail + FENETRE.appui * f.k + 0.30, -s) * CFrame.Angles(0, -PI / 2, 0) * CFrame.Angles(-0.30, 0, 0)
		poser(f, racine, 1, FAIT_SIGNE, 1)
		montrer(f, 0, true)
	elseif C.special or f.bouche then
		if t < C.SAUT then -- elle tourne juste la tête vers la lueur
			f.ajout.Neck = { 0, f.regard * doux(seg(t, C.REGARD[1], C.REGARD[2])), 0 }
			poser(f, racineFigee(f, 1), 1, nil, 0)
			montrer(f, 0)
		else
			sauter(f, t)
		end
	else
		-- ALL ABOARD : soulevée, assise, emmenée
		local s = trajet(f, t)
		if s > f.dd + 1.6 then
			effacer(f)
			return
		end
		local v = doux(seg(t, C.SOULEVE[1], C.SOULEVE[2]))
		local pose = 1 - doux(seg(t, C.ASSISE - 0.03, C.ASSISE + f.elan / 2)) -- (1 : elle flotte encore au-dessus du siège)
		local rebond = 0.12 * math.sin(PI * seg(t, C.ASSISE + f.elan / 2, C.ASSISE + f.elan / 2 + 0.09))
		local assise = f.voie * CFrame.new(0, f.siege + 0.40 * pose + rebond, -s) * CFrame.Angles(0, -0.60, 0) -- (un peu tournée vers le tueur)
		local racine = v >= 1 and assise or racineFigee(f, 1):Lerp(assise, v) + HAUT * (0.45 * math.sin(PI * v))
		local agite = seg(t, C.ASSISE - 0.1, C.ASSISE)
		f.ajout.RightShoulder = { 0, 0, 0.22 * agite * math.sin(t * 31) }
		f.ajout.LeftShoulder = { 0, 0, 0.22 * agite * math.sin(t * 31 + 1.4) }
		poser(f, racine, 1, ASSISE, v)
		montrer(f, 0, true, v < 1)
	end
end

local function dessiner(f, t, dt)
	local C = f.C
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.camVoie = f.voie:Inverse() * f.cam
	jouerSon(f, t)
	fabriquer(f, t)
	dessinerVictime(f, t)

	-- le voile : un arrêt sur image, puis la lueur du fanal sur elle
	if f.voile then
		local fin = C.special and C.SAUT + 0.02 or f.bouche and C.SAUT or C.SOULEVE[2]
		if t >= fin then
			f.voile:Destroy()
			f.voile = nil
		else
			local fige = seg(t, C.FIGE - 0.08, C.FIGE + 0.10) * (1 - seg(t, fin - 0.12, fin))
			local lueur = C.special and seg(t, 0.88, 1.02) or 0
			f.voile.FillTransparency = 1 - (0.20 + 0.18 * lueur) * fige
			f.voile.OutlineTransparency = 1 - 0.45 * fige
		end
	end

	-- la bouffée qui l'emporte (ou le coussin qui la soulève)
	local saut = (C.special or f.bouche) and C.SAUT or C.SOULEVE[1]
	if t >= saut - ((C.special or f.bouche) and 0.02 or 0) and unique(f, "bouffee", 1) then
		if C.special or f.bouche then emettre(f.eSaut, 6) else emettre(f.eCoussin, math.max(4 * f.lod, 2)) end
	end
	if (C.special or f.bouche) and t >= saut + 0.03 and unique(f, "bouffee2", 1) then emettre(f.eSaut, 5) end

	if not f.bouche then
		if C.special then poserVoie(f, t) end
		for _, r in ipairs(f.ronds) do poserRond(f, r, t) end
		if t >= f.tSort - 0.26 and t < f.tFin then
			poserTrain(f, t)
			-- la cheminée souffle, tant qu'elle est entre les deux ronds
			local s = f.tete(t) - CHEMINEE * f.k
			f.aCheminee.CFrame = CFrame.new(f.hC.CFrame:PointToObjectSpace(f.voie * Vector3.new(0, f.rail + HAUTEUR * f.k + 0.1, -s)))
			while C.TCHOUF[f.souffle] and t >= C.TCHOUF[f.souffle] do
				f.souffle = f.souffle + 1
				if s > -f.dg + 0.7 and s < f.dd - 0.7 and (f.lod > 0.7 or f.souffle % 2 == 0) then emettre(f.eCheminee, 1) end
			end
		elseif t >= f.tFin and unique(f, "parti", 1) then
			for _, q in ipairs(f.train) do
				for _, x in ipairs(q.pieces) do voir(x, 1) end
			end
			for _, q in ipairs(f.roues) do voir(q, 1) end
			if f.bielle then voir(f.bielle, 1) end
			voir(f.phare, 1)
		end
	end
	if f.lum then f.lum.Brightness = 0.7 * pic(t - C.LUMIERE[1], C.LUMIERE[2], C.LUMIERE[3]) end
	if not f.son and t >= (C.TRAIN or C.ASSISE) - 0.15 and unique(f, "secours", 1) then B.jouer(O.PSE.WHOOSH, 0.5 * f.volume, 0.6, 1.4, f.dossier) end

	-- les dernières bouffées : elles montent là où il est passé (le repère attend toujours à la place de la suivante)
	local n = f.reste
	if C.BOUFFEES[n] and t >= C.BOUFFEES[n] then
		emettre(n > #C.BOUFFEES - C.ANNEAUX and f.eAnneau or f.eReste, 1)
		f.reste = n + 1
		f.placer(f.reste)
	end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local function preparerTrain(f)
	local N, P = Enum.Material.Neon, Enum.Material.SmoothPlastic
	local C = f.C
	local leger = f.lod < 0.9 -- (un autre finisher joue déjà, ou il est loin)
	local function volume(nom, op) return { nom .. "_Corps", P, NUIT, op } end
	local function aretes(nom, op) return { nom .. "_Traits", N, ORANGE, op } end
	if C.special then
		f.rails = commander(f, decrire("Rails", 0, false), N, ORANGE, OPACITE.rail)
		local n = #C.TRAVERSES
		for i, t in ipairs(C.TRAVERSES) do
			if not leger or i % 2 == 0 then
				table.insert(f.traverses, { t = t, s = -f.dg + (f.dg + f.dd) * (i - 0.5) / n, q = commander(f, decrire("Traverse", 0, false), N, AMBRE, OPACITE.traverse) })
			end
		end
	end
	local loco, trait = OPACITE.loco, OPACITE.trait
	if not f.pleine then loco, trait = OPACITE.lente, OPACITE.traitLent end
	troncon(f, 0, false, { volume("Loco_Proue", loco), aretes("Loco_Proue", trait) })
	troncon(f, 0, false, { volume("Loco_Chaudiere", loco), aretes("Loco_Chaudiere", trait), { "Loco_Chaudiere_Laiton", P, AMBRE, loco } })
	troncon(f, 0, false, { volume("Loco_Cabine", loco), aretes("Loco_Cabine", trait), { "Loco_Vitre", N, AMBRE, loco } })
	f.phare = commander(f, decrire("Loco_Phare", 0, false), N, AMBRE, OPACITE.phare)
	for i = 1, 2 do f.roues[i] = commander(f, decrire("Loco_Roue", 0, false), P, BRAISE, trait) end
	if not leger then f.bielle = commander(f, decrire("Loco_Bielle", 0, false), N, AMBRE, trait) end
	for i, s in ipairs({ -f.dg, f.dd }) do f.ronds[i] = { s = s, faits = {}, n = 0 } end -- (en vapeur : voir preparerVapeur)
	if not C.special then return end

	for i = 1, f.wagons do
		local recul = LOCO + WAGON * (i - 1)
		for _, retour in ipairs({ false, true }) do
			if retour and i == f.wagons then -- la queue : sa grande fenêtre, son balcon, ses deux lanternes
				troncon(f, recul, true, { volume("Queue", OPACITE.wagon), aretes("Queue", OPACITE.traitWagon), { "Queue_Lanternes", N, BRAISE, OPACITE.trait } })
			else
				local w = { volume("Wagon", OPACITE.wagon), aretes("Wagon", OPACITE.traitWagon) }
				if not leger then table.insert(w, { "Wagon_Vitres", N, AMBRE, OPACITE.vitre }) end
				troncon(f, recul, retour, w)
			end
		end
	end
end

local function preparerVapeur(f)
	local D, C = f.dossier, f.C
	-- un seul repère invisible au milieu de la voie, avec des attaches ; et un dans chaque rond
	f.hC = O.hote(f.voie * CFrame.new(0, 2.4, 0), nil, D)
	local function attache(p)
		local a = Instance.new("Attachment")
		a.CFrame = CFrame.new(f.hC.CFrame:PointToObjectSpace(p))
		a.Parent = f.hC
		return a
	end
	local gros = math.clamp((math.min(f.marges or 0.5, f.serre, f.plafond - 2.6) + 0.2) / 2.9, 0.25, 1) -- (près d'un mur, des bouffées plus petites, et plus lentes)
	local function vapeur(parent, props)
		local p = {
			Texture = image("bouffee"), Color = ColorSequence.new(VAPEUR), LightEmission = 0, LightInfluence = 0.7, Drag = 3,
			EmissionDirection = Enum.NormalId.Top, Rotation = nombre(-14, 14), RotSpeed = nombre(-16, 16),
		}
		for k, v in pairs(props) do p[k] = v end
		return O.emetteur(parent, p)
	end
	-- jusqu'où ça peut monter sans toucher le plafond
	local libre = math.max(f.plafond - f.H, 0.3)
	local nuage = math.min(1.9 * f.k + 0.2, 1.45 * libre + 0.4)
	f.aCheminee = attache(f.voie.Position + HAUT * f.H)
	f.eCheminee = vapeur(f.aCheminee, {
		Lifetime = nombre(0.38, 0.52), Speed = nombre(math.min(libre, 3) * 1.1, math.min(libre, 3) * 1.6), SpreadAngle = Vector2.new(12, 12),
		Size = suite(0, 0.4 * nuage, 0.35, 0.8 * nuage, 1, nuage), Transparency = suite(0, 0.35, 0.5, 0.50, 1, 1),
	})
	local milieu = Vector3.new(f.c1.X, f.pieds + 2.6, f.c1.Z)
	if C.special or f.bouche then
		-- (cette bouffée-là est plus dense : elle ne couvre que la place de son corps, le temps qu'il disparaisse)
		local g = math.min(gros, (f.plafond - 2.3) / 3.9)
		f.eSaut = vapeur(O.hote(CFrame.new(milieu + HAUT * 0.3 * g), Vector3.new(1.5, 3, 1.5) * g, D), {
			Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward,
			Lifetime = nombre(0.20, 0.30), Speed = nombre(1.5 * g, 4 * g), SpreadAngle = Vector2.new(180, 180), Drag = 5, ZOffset = 1.2,
			Size = suite(0, 1.6 * g, 0.25, 2.4 * g, 1, 2.8 * g), Transparency = suite(0, 0.36, 0.4, 0.42, 1, 1),
		})
	end
	if not C.special and not f.bouche then
		f.eCoussin = vapeur(attache(Vector3.new(f.c1.X, f.pieds + 0.7, f.c1.Z)), {
			Lifetime = nombre(0.24, 0.34), Speed = nombre(gros, 3.5 * gros), SpreadAngle = Vector2.new(75, 75), Size = suite(0, 0.7 * gros, 0.4, 1.7 * gros, 1, 2.0 * gros),
			Transparency = suite(0, 0.40, 0.5, 0.52, 1, 1),
		})
	end
	-- les dernières bouffées : de sa place vers le rond de droite ; le grand train laisse trois anneaux au-dessus de la voie
	local n = #C.BOUFFEES
	local monte = math.clamp(f.plafond - 4.6, 0, 1.8)
	local loin = f.bouche and 0 or math.min(f.dd - 0.9, C.special and 4 or 6.5)
	local aReste = attache(milieu)
	function f.placer(i)
		if i > n then return end
		local u = (i - 1) / math.max(n - 1, 1)
		local s = C.special and (u - 0.5) * 2 * math.min(loin, f.bouche and 0 or f.dg - 0.9) or loin * (0.1 + 0.9 * u)
		aReste.CFrame = CFrame.new(f.hC.CFrame:PointToObjectSpace(f.voie * Vector3.new(0, 3.1 + monte * 0.4 * (i % 2), -s)))
	end
	f.placer(1)
	f.eReste = n > C.ANNEAUX and vapeur(aReste, {
		Lifetime = nombre(0.55, 0.62), Speed = nombre(1 + monte, 1.4 + monte), SpreadAngle = Vector2.new(6, 6), Drag = 1.6,
		Size = suite(0, 0.7 * gros, 0.18, 1.6 * gros, 1, 2.2 * gros), Transparency = suite(0, 0.40, 0.6, 0.48, 1, 1),
	}) or nil
	f.eAnneau = vapeur(aReste, {
		Texture = image("rond"), Lifetime = C.special and nombre(0.55, 0.57) or nombre(0.42, 0.44), Speed = nombre(1 + monte, 1.2 + monte), SpreadAngle = Vector2.new(2, 2), Drag = 1.2,
		Size = suite(0, 1.0 * gros, 0.3, 2.4 * gros, 1, 3.4 * gros), Transparency = suite(0, 0.36, 0.6, 0.45, 1, 1),
	})
	for i, r in ipairs(f.ronds) do
		-- la couronne : une plaque invisible, son image devant et derrière
		r.p = O.hote(f.voie * CFrame.new(0, f.rondH, -r.s), Vector3.new(0.2, 0.2, 0.1), D)
		r.images = {}
		for k, face in ipairs({ Enum.NormalId.Front, Enum.NormalId.Back }) do
			local d = Instance.new("Decal")
			d.Texture, d.Color3, d.Face, d.Transparency = image("rond"), VAPEUR, face, 1
			d.Parent = r.p
			r.images[k] = d
		end
		-- les bouffées de son tour : petites, denses, elles durent autant que lui et dérivent à peine, vers le milieu de la voie (jamais vers le mur)
		r.vers = CFrame.Angles(0, i == 1 and 0 or PI, 0)
		r.a, r.a0 = attache(f.voie * Vector3.new(0, f.rondH, -r.s)), i * 1.3
		r.tour, r.passe, r.fin = f.lod < 0.9 and 4 or C.special and 6 or 7, f.lod >= 0.9 and 2 or 0, f.lod >= 0.9 and 2 or 1
		local taille = math.min(0.75 * f.rondX, 0.34 * f.H, 1.9) * math.max(gros, 0.6)
		local vie = r.t2 - r.t0 + 0.10
		r.e = vapeur(r.a, {
			EmissionDirection = Enum.NormalId.Front, Lifetime = nombre(vie * 0.94, vie), Speed = nombre(0.3, 0.9), SpreadAngle = Vector2.new(12, 12), Drag = 1.5,
			Size = suite(0, 0.55 * taille, 0.18, taille, 0.8, 1.06 * taille, 1, 1.25 * taille), Transparency = suite(0, 0.55, 0.12, 0.30, 0.72, 0.36, 1, 1),
		})
	end
	if f.lod >= 0.9 then f.lum = O.lumiereFinisher(f, f.hC, AMBRE, 12) end
	O.retenir(f)
end

local function preparer(f, modele, posTueur)
	local C = f.C
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.chantier, f.fait, f.train, f.roues, f.ronds, f.traverses, f.ajout = {}, 0, {}, {}, {}, {}, {}
	f.souffle, f.reste = 1, 1
	f.pieds = math.max(f.bas, f.ySol) -- (en l'air : la voie flotte à la hauteur de ses pieds)
	f.pied = Vector3.new(f.centre.X, f.bas, f.centre.Z)
	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)

	-- la place autour d'elle : en se figeant, ni sa tête ni ses bras ne traversent un mur (comme le finisher du papillon)
	local autour = {}
	for i = 1, ANNEAU do
		local a = (i - 1) / ANNEAU * 2 * PI
		local d = Vector3.new(math.cos(a), 0, math.sin(a))
		autour[i] = math.min(rayon(f, Vector3.new(f.centre.X, math.max(f.haut - 1.4, f.centre.Y), f.centre.Z), d, 4), rayon(f, f.centre - HAUT * 0.2, d, 4))
	end
	f.autour, f.serre = autour, 4
	f.bascule = BASCULE * math.clamp((O.libreVers(autour, f.away) - 1.6) / 1.4, 0, 1)
	f.axeBascule = HAUT:Cross(f.away).Unit
	f.c1 = CFrame.new(f.pied - HAUT * CHUTE) * CFrame.fromAxisAngle(f.axeBascule, f.bascule) * CFrame.new(-f.pied) * f.centre
	local epaules = f.cote
	for _, m in ipairs(f.corps.membres) do
		if m.p.Name == "UpperTorso" or m.p.Name == "Torso" then
			local v = m.cf0.RightVector * Vector3.new(1, 0, 1)
			if v.Magnitude > 0.1 then epaules = v.Unit end
		end
	end
	f.place = 9
	local face, devant = HAUT:Cross(epaules), 9
	for i = 1, ANNEAU do
		if autour[i] < 4 then
			local a = (i - 1) / ANNEAU * 2 * PI
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			local libre = autour[i] - 0.12 - math.max((f.c1 - f.centre):Dot(d), 0)
			f.serre = math.min(f.serre, libre)
			local c = math.abs(epaules:Dot(d))
			if c > 0.2 then f.place = math.min(f.place, (libre - 0.75 * math.sqrt(math.max(1 - c * c, 0))) / c) end
			if math.abs(face:Dot(d)) > 0.3 then devant = math.min(devant, (libre - 0.6 * c) / math.abs(face:Dot(d))) end
		end
	end
	f.tendus = math.clamp((devant - 1.5) / 1.2, 0, 1)

	-- LA TAILLE : un peu plus petit quand le tueur est tout près, et sous le plafond
	local ecart = typeof(posTueur) == "Vector3" and ((posTueur - f.centre) * Vector3.new(1, 0, 1)).Magnitude or PRES[1]
	f.plafond = f.centre.Y - f.pieds + O.plafond(f, f.centre, 14)
	local petit = C.special and PRES.special or PRES.normal
	f.H = math.min(C.HAUT * (petit + (1 - petit) * seg(ecart, PRES[1], PRES[2])), f.plafond - 0.5)
	f.k = math.max(f.H, 0.5) / (HAUTEUR + (C.special and VOIE.rail or 0))
	f.rail = C.special and VOIE.rail * f.k or 0.02
	f.leve = seg(f.plafond, 5.3, 6.9)
	f.bond = math.clamp(f.plafond - (f.haut - f.pieds) - 1.2, 0, 1)
	f.penche = C.special and PENCHE.special or PENCHE.normal

	-- LA VOIE. (équité) un mur entre cet écran et elle : une voie courte, rien ne file au coin du mur
	f.squelette = squelette(f)
	f.portee = O.libre(f, f.cam, f.centre) and C.PORTEE or math.min(CONFORT, C.PORTEE)
	local v = choisirVoie(f)
	-- (pas la place d'un train, ou un corps sans articulations, qui ne pourrait pas s'asseoir : elle part dans une bouffée)
	f.bouche = f.plafond < 5 or math.min(v.dd, v.dg) < MINIMUM or f.squelette.articules < 10
	f.sens, f.kw, f.demi, f.marges, f.dd, f.dg, f.angle = v.sens, v.kw, DEMI * f.k * v.kw, v.marges, v.dd, v.dg, v.angle
	f.origine = Vector3.new(f.centre.X, f.pieds, f.centre.Z) + v.n * v.e
	f.voie = CFrame.fromMatrix(f.origine, -v.n, HAUT, -f.sens) -- (-Z : l'avant du train ; +X : vers le tueur)
	-- les ronds : du sol à un peu plus haut que le train
	local h = math.min(1.12 * f.H, f.plafond - 0.12)
	f.rondX, f.rondY, f.rondH = 1.2 * f.demi, h / 2, h / 2 + 0.03

	f.ecarte = C.special and 9 or math.asin(math.clamp(((f.marges or 0) - 1.95) / 2.2, 0.05, 1)) -- (rad) ses bras levés, sur le siège

	-- LE TEMPS
	f.wagons = C.special and math.max(WAGONS - (f.lod < 0.9 and 1 or 0) - (f.lod < 0.6 and 1 or 0), 1) or 0
	if C.special then
		-- (la vitesse du train entier : ses jonctions passent sur les « ta-tac » ; un train allégé roule à la même)
		f.v = (LOCO + WAGONS * WAGON) * f.k / C.DEFILE
		f.t0Train = C.TRAIN
		f.dd = math.min(f.dd, (C.RENTRE - C.TRAIN - C.DEFILE) * f.v)
	else
		f.v = math.clamp(math.min(math.max(f.dd, f.dg) / 0.18, f.dd / 0.085), VITESSE[1], VITESSE[2]) -- (rond de droite tout près : plus doux)
		f.recul = DOSSIER * f.k - 0.8 -- (son dos contre la boîte à fumée)
		f.t0Train = C.ASSISE - f.recul / f.v
		f.elan = math.clamp(0.7 * f.dd / f.v, 0.02, 0.16)
	end
	f.dg = math.min(f.dg, (f.t0Train - C.SORT) * f.v) -- (elle ne sort pas avant que le rond soit ouvert)
	local c = f.voie:PointToObjectSpace(f.cam)
	local ecartVoie = Vector3.new(math.max(math.abs(c.X) - f.demi, 0), math.max(c.Y - f.H, -c.Y, 0), math.max(-c.Z - f.dd, c.Z - f.dg, 0)).Magnitude
	f.pleine = PASSAGE[1] * f.k / f.v <= PASSAGE[2] and ecartVoie >= FROLE
	function f.tete(t) return (t - f.t0Train) * f.v end
	local long = (LOCO + WAGON * f.wagons) * f.k
	f.tSort = f.t0Train - f.dg / f.v
	f.tFin = f.t0Train + (f.dd + long) / f.v + 0.02
	f.tourne = math.min(f.v / (AXE_ROUE * f.k), TOUR_ROUE)
	f.fenetre = LOCO + WAGON * (f.wagons - 1) + FENETRE.recul
	f.salut = typeof(posTueur) == "Vector3" and posTueur + HAUT * 1.5 or f.centre - f.away * 5

	local S = f.squelette
	f.siege = f.rail + PONT * f.k + S.racine.p.Size.Y / 2 + 0.32
	poser(f, racineFigee(f, 1), 1, nil, 0)
	-- là d'où vient la lueur, pour sa tête
	local g = S.torse.w:VectorToObjectSpace(-f.sens)
	f.regard = math.clamp(math.atan2(-g.X, -g.Z), -1.2, 1.2)
	-- là où la lame du tueur passe (ArenaJeu cale sa coupe sur cet attribut) : la taille, un peu devant. Elle ne coupe rien
	f.pointCoupe = Vector3.new(f.c1.X, S.racine.w.Position.Y + S.racine.p.Size.Y * 0.5, f.c1.Z) - f.away * 0.35
	pcall(function() modele:SetAttribute("CoupeCouteau", f.pointCoupe) end)

	-- LES PIÈCES
	if not f.bouche then
		preparerTrain(f)
		local G, R = f.ronds[1], f.ronds[2]
		local ouvre = f.t0Train + f.dd / f.v
		G.t0, G.t1, G.t2 = C.ROND[1], C.ROND[2], f.t0Train + (long - f.dg) / f.v + 0.03
		R.t0, R.t1, R.t2 = ouvre - 0.17, ouvre - 0.05, f.tFin + 0.02
	end
	preparerVapeur(f)
	if f.lod >= 0.7 then f.voile = O.voile(f, AMBRE, AMBRE) end
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherLastTrain", fiche(serie), modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, err = pcall(preparer, f, modele, posTueur)
	if not ok then -- (rien ne reste derrière ; Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		error(err, 0)
	end
	jouerSon(f, 0)
	return f
end

return M
