--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : LA CHORÉGRAPHIE (ModuleScript ReplicatedStorage.« CinematiqueChoregraphie »,
	lu par le client CinematiqueFinClient et par le serveur CinematiqueFinServeur pour la durée). 2026-12-18, mission
	FIN DE PARTIE (docs/fin_de_partie/cinematique/).

	Calcul PUR (aucune instance créée ici) de la scène des deux premiers : où ils se tiennent, la pose de chaque
	articulation à chaque instant, et la caméra. Tous les clients calculent la même chose (mêmes avatars, même lieu,
	même horloge serveur) : la tape dans la main tombe au même moment chez tout le monde.

	LE CHECK PARFAIT : les deux paumes droites se touchent VRAIMENT. Pour chaque bras, une IK à deux os exacte sur le
	vrai rig (pivots d'épaule, de coude et de poignet lus dans les AnimationConstraint / Motor6D du perso) : on choisit
	le point de contact G, l'orientation de la main (paume vers l'autre, doigts en haut), on en déduit le poignet,
	puis l'angle du coude (charnière) et l'orientation de l'épaule (coude vers le bas-dehors). La cinématique directe
	(parent * C0 * Transform * C1:Inverse(), comme le moteur) donne alors la paume EXACTEMENT sur G. Les positions des
	deux persos sont calculées pour que chacun atteigne G le coude un peu plié (93 % de l'allonge), quelle que soit
	sa taille (R15 classique, Rthro, petit, grand).

	Conventions des articulations (repère de l'articulation : X = droite, Y = haut, Z = arrière) : rotation X positive
	= jambe ou bras vers l'AVANT, buste vers l'ARRIÈRE (Root, Waist), genou plié = X négatif, avant-bras vers l'avant =
	coude X positif ; bras droit écarté = Z positif, bras gauche écarté = Z négatif ; Y positif = tourner à gauche.

	Repère du lieu (CFrame « lieu » envoyé par le serveur) : origine au sol au milieu ; X = ligne des deux persos
	(le 1er côté +X, le 2e côté -X) ; LookVector (-Z) = côté caméra ; le fond est en +Z.

	(2027-01-01) LE CHECK SIGNATURE : à deux, le check parfait est précédé d'un long check de 19 contacts calé sur la musique
	(ReplicatedStorage.CinematiqueCheck : la partition). Il s'insère AVANT l'ancienne scène : « plan.decal » = sa durée (0 pour
	un joueur seul). Dans ce module, t = tau - plan.decal est le temps de l'ancienne scène (T ci-dessous) ; avant T.IMPACT,
	à deux, tout vient de CinematiqueCheck ; à T.IMPACT ils sont EN L'AIR et les deux paumes se touchent, sur le drop.

	API :
	  local rig = Choreo.rig(modele)                       -- nil si ce n'est pas un R15 complet
	  local plan = Choreo.plan(lieu, rig1, rig2, options) -- options = { egalite = bool, cam = distance libre }
	  local tau = Choreo.tempsScene(secondesReelles, plan.decal) -- temps de la chorégraphie (ralenti du check compris)
	  local poses = Choreo.poses(plan, tau)               -- { [1] = { racine = CFrame, T = { [nom] = CFrame } }, [2] = ... }
	  Choreo.appliquer(rig, pose)                          -- écrit HRP.CFrame et les Transform (dans PreSimulation)
	  local cf, fov, focus = Choreo.camera(plan, tau)
	  plan.DUREE_REELLE, plan.IMPACT_REEL (secondes réelles ; le serveur, sans plan : Choreo.duree(nombre d'acteurs)),
	  plan.contactMonde (point du check parfait), plan.check.coups (les contacts du long check), Choreo.T (instants clés)
	Vérifié dans Studio (mode Edit, rigs R15 hors du jeu, 2026-12-18) : au contact, distance entre les deux paumes
	= 0,0000 stud, normales opposées (produit scalaire -1,000), avatars de tailles différentes (1,00 et 1,12 x).
]]

local Check = require(script.Parent:WaitForChild("CinematiqueCheck"))

local Choreo = {}

---------------------------------------------------------------------------
-- INSTANTS CLÉS (temps de chorégraphie, en secondes)
---------------------------------------------------------------------------
local T = {
	ETIQUETTES = 0.3,             -- petits noms au-dessus des têtes
	MARCHE0 = 0.30, MARCHE1 = 1.35, -- approche
	ARMER0 = 1.10, ARMER1 = 1.56,  -- le bras monte et s'arme derrière
	IMPACT = 1.80,                -- LES MAINS SE TOUCHENT
	COLLE = 1.91,                 -- (à deux) les paumes restent collées, en l'air, pendant le ralenti
	SOL = 2.18,                   -- (à deux) ils retombent au sol
	REBOND = 2.05, BAISSE = 2.45,  -- les mains rebondissent puis le bras redescend
	REACTION0 = 2.10, REACTION1 = 2.95,
	CARTES = 3.00,                -- les cartes de stats s'ouvrent (la caméra a reculé)
	TOURNE0 = 2.75, TOURNE1 = 3.40, -- (seul) il se tourne vers la caméra
	-- (2026-12-19, demande du user) à deux : après le check ils se tournent et se mettent DOS À DOS, bras croisés
	DOS0 = 2.80, DOS1 = 3.75,      -- le demi-tour (en passant face caméra) puis le petit pas l'un vers l'autre
	BRAS0 = 3.00, BRAS1 = 3.70,    -- les bras se croisent (pendant le demi-tour)
	FIN = 6.90,
	-- ralenti autour du contact : vitesse 1 -> 0,25 (1,66 -> 1,76), tenue (-> 1,95), retour à 1 (-> 2,10)
	RALENTI = { 1.66, 1.76, 1.95, 2.10, 0.25 },
}
Choreo.T = T

local MARCHE = 2.4      -- chaque perso fait 2,4 studs vers l'autre
local ECART_FIN = 0.8   -- chacun recule de 0,8 stud en se tournant (les coudes ne se croisent pas)
local ALLONGE = 0.985   -- au contact : distance épaule -> poignet = 98,5 % du bras tendu (93 % avant le 2027-01-01)
local DECALAGE_Z = 0.3  -- les épaules droites à ±0,3 stud du plan du contact (chacun tend un peu vers le milieu)
local LACET_FIN = 0.40  -- (seul) en fin de scène : tourné vers la caméra, à 0,4 rad de face
-- DOS À DOS (2026-12-19) : chacun regarde vers l'extérieur, tourné de ANGLE_DOS vers la caméra ; le buste et la tête
-- se tournent encore un peu plus vers elle. Les deux se touchent (épaules / dos) : CONTACT_DOS = ce que les boîtes des
-- pièces peuvent se chevaucher (les vraies pièces sont plus rondes que leurs boîtes).
local ANGLE_DOS = 0.08
local TORSION_DOS = 0.10
local TETE_DOS = 0.75
local CONTACT_DOS = 0.0 -- (0,10 -> 0 : les cheveux des vrais avatars se touchaient trop)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function clamp01(x) return math.clamp(x, 0, 1) end
local function seg(x, a, b) return clamp01((x - a) / (b - a)) end
local function lisse(u) return u * u * (3 - 2 * u) end
local function sortie(u) return 1 - (1 - u) ^ 3 end
local function entree(u) return u * u * u end
local function cloche(x, a, b) -- 0 -> 1 -> 0 entre a et b
	local u = seg(x, a, b)
	return math.sin(math.pi * u)
end
local function A(x, y, z) return CFrame.Angles(x or 0, y or 0, z or 0) end
local function melange(a, b, w)
	if w <= 0 then return a end
	if w >= 1 then return b end
	return a:Lerp(b, w)
end
-- interpolation Catmull-Rom sur une liste de clés { t, valeur } (valeur = Vector3 ou nombre)
local function cles(liste, t)
	if t <= liste[1][1] then return liste[1][2] end
	local n = #liste
	if t >= liste[n][1] then return liste[n][2] end
	local i = 1
	while i < n - 1 and t > liste[i + 1][1] do i += 1 end
	local a, b = liste[i], liste[i + 1]
	local p0 = liste[math.max(1, i - 1)][2]
	local p1, p2 = a[2], b[2]
	local p3 = liste[math.min(n, i + 2)][2]
	local u = lisse(seg(t, a[1], b[1]))
	return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u)
end

---------------------------------------------------------------------------
-- RIG
---------------------------------------------------------------------------
local ARTS = {
	{ "Root", "HumanoidRootPart", "LowerTorso" },
	{ "Waist", "LowerTorso", "UpperTorso" },
	{ "Neck", "UpperTorso", "Head" },
	{ "RightShoulder", "UpperTorso", "RightUpperArm" },
	{ "RightElbow", "RightUpperArm", "RightLowerArm" },
	{ "RightWrist", "RightLowerArm", "RightHand" },
	{ "LeftShoulder", "UpperTorso", "LeftUpperArm" },
	{ "LeftElbow", "LeftUpperArm", "LeftLowerArm" },
	{ "LeftWrist", "LeftLowerArm", "LeftHand" },
	{ "RightHip", "LowerTorso", "RightUpperLeg" },
	{ "RightKnee", "RightUpperLeg", "RightLowerLeg" },
	{ "RightAnkle", "RightLowerLeg", "RightFoot" },
	{ "LeftHip", "LowerTorso", "LeftUpperLeg" },
	{ "LeftKnee", "LeftUpperLeg", "LeftLowerLeg" },
	{ "LeftAnkle", "LeftLowerLeg", "LeftFoot" },
}

local function fk(rig, racine, Ts)
	local w = { HumanoidRootPart = racine }
	for _, a in ipairs(rig.arts) do
		w[a.enfant] = w[a.parent] * a.C0 * (Ts[a.nom] or CFrame.identity) * a.C1inv
	end
	return w
end
Choreo.fk = fk

-- point le plus bas des pieds (4 coins du dessous de chaque pied)
local function piedBas(rig, w)
	local bas = math.huge
	for _, nom in ipairs({ "RightFoot", "LeftFoot" }) do
		local cf, h = w[nom], rig.tailles[nom] / 2
		for _, c in ipairs({ Vector3.new(h.X, -h.Y, h.Z), Vector3.new(-h.X, -h.Y, h.Z), Vector3.new(h.X, -h.Y, -h.Z), Vector3.new(-h.X, -h.Y, -h.Z) }) do
			local y = (cf * c).Y
			if y < bas then bas = y end
		end
	end
	return bas
end

-- données d'un bras pour l'IK
local function preparerBras(rig, cote)
	local nom = cote == 1 and "Right" or "Left"
	local js, je, jw = rig.parArt[nom .. "Shoulder"], rig.parArt[nom .. "Elbow"], rig.parArt[nom .. "Wrist"]
	local main = rig.tailles[nom .. "Hand"]
	local b = {
		cote = cote, js = js, je = je, jw = jw,
		a_u = js.C1.Position,           -- pivot de l'épaule (repère du haut du bras)
		e_u = je.C0.Position,           -- pivot du coude (repère du haut du bras)
		w_l = jw.C0.Position,           -- pivot du poignet (repère de l'avant-bras)
		w_h = jw.C1.Position,           -- pivot du poignet (repère de la main)
		-- point de la paume (repère de la main) : face intérieure (-X pour la main droite, +X pour la gauche)
		p_h = Vector3.new(-cote * main.X * 0.5, -main.Y * 0.1, 0),
	}
	-- poignet (repère du haut du bras) en fonction de l'angle du coude
	function b.poignetLocal(theta)
		return (je.C0 * A(theta, 0, 0) * je.C1inv) * b.w_l
	end
	b.max = (b.poignetLocal(0) - b.a_u).Magnitude
	b.min = (b.poignetLocal(2.6) - b.a_u).Magnitude
	return b
end

function Choreo.rig(modele)
	if not modele then return nil end
	local rig = { modele = modele, arts = {}, parArt = {}, parts = {}, tailles = {} }
	for _, a in ipairs(ARTS) do
		local nom, parent, enfant = a[1], a[2], a[3]
		local pP, pE = modele:FindFirstChild(parent), modele:FindFirstChild(enfant)
		if not (pP and pE and pP:IsA("BasePart") and pE:IsA("BasePart")) then return nil end
		local j = pE:FindFirstChild(nom)
		if not j or not (j:IsA("AnimationConstraint") or j:IsA("Motor6D")) then return nil end
		-- C0 dans le parent, C1 dans l'enfant (AnimationConstraint : lus sur les attachments, comme le moteur)
		local C0, C1, q0, q1
		if j:IsA("Motor6D") then
			C0, C1, q0, q1 = j.C0, j.C1, j.Part0, j.Part1
		else
			local a0, a1 = j.Attachment0, j.Attachment1
			if not (a0 and a1) then return nil end
			C0, C1, q0, q1 = a0.CFrame, a1.CFrame, a0.Parent, a1.Parent
		end
		if q0 == pE and q1 == pP then C0, C1 = C1, C0 end -- articulation montée à l'envers (rare)
		local e = { nom = nom, parent = parent, enfant = enfant, j = j, C0 = C0, C1 = C1, C1inv = C1:Inverse() }
		table.insert(rig.arts, e)
		rig.parArt[nom] = e
		rig.parts[parent], rig.parts[enfant] = pP, pE
		rig.tailles[parent], rig.tailles[enfant] = pP.Size, pE.Size
	end
	rig.hrp = rig.parts.HumanoidRootPart
	rig.brasD = preparerBras(rig, 1)
	rig.brasG = preparerBras(rig, -1)
	-- au repos (racine à l'origine, face -Z) : hauteur de la racine au-dessus du sol, haut de la tête
	local w = fk(rig, CFrame.identity, {})
	rig.hauteurRacine = -piedBas(rig, w)
	rig.hautTete = (w.Head * Vector3.new(0, rig.tailles.Head.Y / 2, 0)).Y + rig.hauteurRacine
	rig.demiLargeur = rig.tailles.UpperTorso.X / 2
	return rig
end

---------------------------------------------------------------------------
-- IK D'UN BRAS (exacte) : la paume sur G, orientée (normale n, doigts f), coude vers « pole »
---------------------------------------------------------------------------
-- cfTorse = CFrame monde de UpperTorso ; renvoie les Transform { épaule, coude, poignet } et la paume atteinte
local function ikBras(b, cfTorse, G, n, f, pole)
	local J = cfTorse * b.js.C0
	local S = J.Position
	n = n.Unit
	local fp = f - n * f:Dot(n)
	if fp.Magnitude < 1e-4 then fp = Vector3.yAxis - n * n.Y end
	fp = fp.Unit
	local Xw = n * (-b.cote)
	local Yw = -fp
	local Rmain = CFrame.fromMatrix(Vector3.zero, Xw, Yw, Xw:Cross(Yw))
	local W = G - Rmain:VectorToWorldSpace(b.p_h - b.w_h)
	local v = W - S
	local d = math.clamp(v.Magnitude, b.min + 1e-3, b.max - 1e-4)
	-- angle du coude : |poignet(theta) - pivot épaule| = d (décroissant sur [0 ; 2,6])
	local lo, hi = 0, 2.6
	for _ = 1, 22 do
		local mid = (lo + hi) / 2
		if (b.poignetLocal(mid) - b.a_u).Magnitude > d then lo = mid else hi = mid end
	end
	local theta = (lo + hi) / 2
	-- orientation du haut du bras : (poignet - épaule) local -> monde, coude tourné vers le pôle
	local vl = b.poignetLocal(theta) - b.a_u
	local el = b.e_u - b.a_u
	local x1 = vl.Unit
	local y1 = el - x1 * el:Dot(x1)
	y1 = y1.Magnitude > 1e-5 and y1.Unit or (Vector3.xAxis - x1 * x1.X).Unit
	local x2 = v.Magnitude > 1e-5 and v.Unit or -Vector3.yAxis
	local y2 = pole - x2 * pole:Dot(x2)
	if y2.Magnitude < 1e-5 then y2 = Vector3.xAxis - x2 * x2.X end
	y2 = y2.Unit
	local M1 = CFrame.fromMatrix(Vector3.zero, x1, y1, x1:Cross(y1))
	local M2 = CFrame.fromMatrix(Vector3.zero, x2, y2, x2:Cross(y2))
	local Ru = M2 * M1:Inverse()
	local Ts = J.Rotation:Inverse() * Ru * b.js.C1.Rotation
	local Te = A(theta, 0, 0)
	local Rl = Ru * b.je.C0.Rotation * Te * b.je.C1.Rotation:Inverse()
	local Tw = (Rl * b.jw.C0.Rotation):Inverse() * Rmain * b.jw.C1.Rotation
	return Ts, Te, Tw
end
Choreo.ikBras = ikBras

-- même IK, à partir du CENTRE de la main et de son orientation (le long check : paume, revers, poing, avant-bras)
local function ikMain(b, cfTorse, centre, R, pole)
	local n = R.RightVector * -b.cote
	return ikBras(b, cfTorse, centre + R:VectorToWorldSpace(b.p_h), n, -R.UpVector, pole)
end

---------------------------------------------------------------------------
-- POSES DIRECTES (angles)
---------------------------------------------------------------------------
-- jambes : phase de marche (rad), amplitude (rad), flexion des genoux (0..1)
local function jambes(Ts, phase, ampl, flex)
	local s, c = math.sin(phase), math.cos(phase)
	local kD = -(0.55 * ampl / 0.3) * math.max(0, c) - 0.5 * flex
	local kG = -(0.55 * ampl / 0.3) * math.max(0, -c) - 0.5 * flex
	Ts.RightHip = A(ampl * s + 0.25 * flex, 0, 0)
	Ts.LeftHip = A(-ampl * s + 0.25 * flex, 0, 0)
	Ts.RightKnee = A(kD, 0, 0)
	Ts.LeftKnee = A(kG, 0, 0)
	Ts.RightAnkle = A(-0.5 * kD * 0.5 + 0.25 * flex, 0, 0)
	Ts.LeftAnkle = A(-0.5 * kG * 0.5 + 0.25 * flex, 0, 0)
end

-- bras au repos (légèrement écartés), balancés par la marche
local function brasRepos(Ts, phase, ampl)
	local s = math.sin(phase)
	Ts.RightShoulder = A(-ampl * 1.1 * s, 0, 0.07)
	Ts.LeftShoulder = A(ampl * 1.1 * s, 0, -0.07)
	Ts.RightElbow = A(0.18 + 0.25 * math.max(0, -s) * ampl / 0.3, 0, 0)
	Ts.LeftElbow = A(0.18 + 0.25 * math.max(0, s) * ampl / 0.3, 0, 0)
	Ts.RightWrist = CFrame.identity
	Ts.LeftWrist = CFrame.identity
end

---------------------------------------------------------------------------
-- LE CORPS (sans les bras en IK) d'un rôle à l'instant tau
--   role = 1 (le 1er), 2 (le 2e), "solo" ; renvoie Ts (articulations), et { pos (repère du lieu), lacet, saut }
---------------------------------------------------------------------------
-- instant du long check (en temps de la musique, 0 = le drop) à l'instant tau
local function tempsCheck(plan, tau)
	return (tau - plan.decal - T.IMPACT - Choreo.AVANCE) / Check.TEMPS
end

local function corps(plan, role, tau)
	local duo = role ~= "solo"
	if duo and plan.check and tau < plan.decal + T.IMPACT then
		return Check.corps(plan, role, tempsCheck(plan, tau), tau)
	end
	tau -= plan.decal -- temps de l'ancienne scène
	local Ts = {}
	local P = plan.acteurs[role]
	local egal = plan.egalite
	local gagnant = role == 1 or role == "solo" or egal
	-- déplacement : approche puis (seul) petit recul en se tournant / (à deux) demi-tour puis pas vers l'autre : dos à dos
	local uM = lisse(seg(tau, T.MARCHE0, T.MARCHE1))
	local uR, uL
	if duo then
		uL = lisse(seg(tau, T.DOS0, T.DOS1 - 0.12))      -- le demi-tour (passe face caméra)
		uR = lisse(seg(tau, T.DOS0 + 0.35, T.DOS1))      -- le pas vers l'autre vient après (les épaules ne se croisent pas)
	else
		uR = lisse(seg(tau, T.TOURNE0, T.TOURNE1))
		uL = uR
	end
	local pos = P.depart:Lerp(P.contact, uM):Lerp(P.final, uR)
	local lacet = P.lacet0 + (P.lacetFin - P.lacet0) * uL
	-- marche : phase d'après la distance parcourue (pas de pieds qui glissent)
	local dist = (P.depart - P.contact).Magnitude * uM + (P.final - P.contact).Magnitude * uR
	local phase = dist / (2 * 1.2) * 2 * math.pi
	local enMarche = cloche(tau, T.MARCHE0 - 0.05, T.MARCHE1 + 0.08) * (1 - seg(tau, T.MARCHE1 - 0.1, T.MARCHE1 + 0.08))
	local enRecul = duo and cloche(tau, T.DOS0, T.DOS1) or cloche(tau, T.TOURNE0, T.TOURNE1)
	local ampl = 0.32 * math.max(math.min(1, enMarche * 1.6), enRecul * 0.6)
	-- penché / torsion / flexion selon le moment
	local armer = lisse(seg(tau, T.ARMER0, T.ARMER1))
	local frappe = sortie(seg(tau, T.ARMER1, T.IMPACT))
	local relache = lisse(seg(tau, T.REBOND, T.BAISSE + 0.2))
	local penche = (-0.07 * armer + 0.19 * frappe) * (1 - relache)   -- buste : en arrière à l'armé, en avant au contact
	local torsion = (-0.22 * armer + 0.42 * frappe) * (1 - relache)  -- épaule droite en arrière puis en avant
	local flex = 0.35 * armer * (1 - relache) + 0.1 * frappe * (1 - relache)
	local saut = 0
	if role == "solo" then penche, torsion = penche * 0.4, torsion * 0.2 end
	-- réaction
	if gagnant then
		-- petit saut de joie (2,30 -> 2,62), genoux pliés avant et à la réception
		local s = seg(tau, 2.30, 2.62)
		if s > 0 and s < 1 and not duo then saut = 0.55 * math.sin(math.pi * s) end
		flex += 0.55 * cloche(tau, 2.16, 2.32) + 0.45 * cloche(tau, 2.58, 2.80)
		penche += 0.08 * cloche(tau, 2.15, 2.85)
	else
		-- le 2e rigole : épaules qui sautillent, tête en arrière
		local rire = cloche(tau, 2.15, 3.0)
		penche += -0.12 * rire + 0.035 * math.sin(tau * 38) * rire
	end
	-- respiration de la pose finale
	local fin = duo and seg(tau, T.DOS1 - 0.35, T.DOS1 + 0.25) or seg(tau, T.TOURNE1 - 0.3, T.TOURNE1 + 0.3)
	local souffle = 0.02 * math.sin(tau * 2 * math.pi / 2.4 + (role == 2 and 1.3 or 0)) * fin
	-- poitrine bombée pour le 1er
	local fier = (gagnant and -0.07 or -0.03) * fin
	local tournerBuste, tournerTete, appui = 0, 0, 0
	if duo then
		-- dos à dos : buste et tête tournés vers la caméra (Y positif = vers la gauche ; la caméra est à gauche du 1er,
		-- à droite du 2e), menton un peu levé, les deux s'appuient légèrement l'un sur l'autre
		local s = (role == 1) and 1 or -1
		tournerBuste = s * TORSION_DOS * fin
		tournerTete = s * TETE_DOS * fin
		appui = 0.05 * fin
	end
	Ts.Root = A(penche * 0.6 + appui, 0, 0)
	Ts.Waist = A(penche * 0.4 + souffle + fier, torsion + tournerBuste, 0)
	-- tête : regarde l'autre, puis la caméra (le lacet du corps a tourné : on corrige un peu)
	local regardCam = duo and tournerTete or 0.18 * fin
	Ts.Neck = A(-penche * 0.5 - fier * 0.5 - appui * 0.6 - 0.06 * fin + (gagnant and 0 or -0.18 * cloche(tau, 2.15, 3.0)), -torsion * 0.6 + regardCam, 0)
	if duo then
		-- (2027-01-01) ils sont en l'air au check parfait, retombent et amortissent
		local u = seg(tau, T.IMPACT, T.SOL)
		saut = Check.SAUT * (1 - u * u)
		flex += 1.1 * cloche(tau, T.SOL - 0.08, T.SOL + 0.34)
	end
	jambes(Ts, phase, ampl, flex)
	brasRepos(Ts, phase, ampl)
	if duo then Check.jambesSaut(Ts, 1 - lisse(seg(tau, 1.93, T.SOL))) end
	if duo and fin > 0 then
		-- pieds un peu écartés, bien plantés
		Ts.RightHip = Ts.RightHip * A(0, 0, 0.07 * fin)
		Ts.LeftHip = Ts.LeftHip * A(0, 0, -0.07 * fin)
	end
	return Ts, pos, lacet, saut
end

---------------------------------------------------------------------------
-- LES BRAS (cibles d'IK en monde) d'un rôle à l'instant tau
---------------------------------------------------------------------------
-- repère monde d'un perso (pour exprimer des cibles « à sa droite », « devant lui »)
local function axes(cfRacine)
	return cfRacine.RightVector, cfRacine.UpVector, cfRacine.LookVector
end

-- pose « mains sur les hanches » d'un bras (cible, normale, doigts, pôle)
local function mainHanche(w, rig, cote)
	local lt = w.LowerTorso
	local dx = rig.tailles.LowerTorso.X / 2 + 0.12
	local G = lt * Vector3.new(cote * dx, rig.tailles.LowerTorso.Y * 0.6, 0.05)
	local droite, haut, avant = lt.RightVector, lt.UpVector, lt.LookVector
	local n = -droite * cote               -- paume vers le corps
	local f = (-avant * 0.65 - haut * 0.75) -- doigts vers l'arrière et le bas
	local pole = droite * cote * 1.0 - avant * 0.35
	return G, n, f, pole
end

local function brasRole(plan, role, tau, rig, w, Ts, cfRacine, wAutre, saut)
	if role ~= "solo" and wAutre and tau < plan.decal + T.IMPACT then
		Check.bras(plan, role, tempsCheck(plan, tau), w, wAutre, Ts)
		return
	end
	tau -= plan.decal
	local P = plan.acteurs[role]
	local egal = plan.egalite
	local gagnant = role == 1 or role == "solo" or egal
	local droite, haut, avant = axes(cfRacine)
	-- 1. BRAS DROIT : LE CHECK (ou le poing levé en solo)
	local wIK = seg(tau, T.ARMER0, T.ARMER0 + 0.3) * (1 - seg(tau, T.REBOND + 0.05, T.BAISSE))
	if wIK > 0 then
		local S = (w.UpperTorso * rig.brasD.js.C0).Position
		local G = plan.contactMonde
		local n = (role == "solo") and avant or P.normale
		if role == "solo" then G = P.poingSolo end
		local f = haut
		-- trajet de la main : du côté de la hanche -> armé derrière l'épaule -> G -> rebond
		local repos = S + droite * 0.35 - haut * 1.4 + avant * 0.1
		local arme = S + droite * 0.3 + haut * 0.95 - avant * 0.55
		local cible
		if tau < T.ARMER1 then
			cible = repos:Lerp(arme, sortie(seg(tau, T.ARMER0, T.ARMER1)))
		elseif tau < T.IMPACT then
			local u = entree(seg(tau, T.ARMER1, T.IMPACT))
			u = 0.25 * u + 0.75 * u * u -- accélère jusqu'au contact
			local ctrl = (arme + G) / 2 + haut * 0.45
			cible = arme * (1 - u) * (1 - u) + ctrl * 2 * u * (1 - u) + G * u * u
		else
			local duo = role ~= "solo"
			local u = sortie(seg(tau, duo and T.COLLE or T.IMPACT, T.REBOND))
			local rebond = G - n * 0.45 - haut * (0.12 + (duo and Check.SAUT - (saut or 0) or 0)) -- (la main retombe avec le corps)
			cible = G:Lerp(rebond, u)
			local u2 = lisse(seg(tau, T.REBOND, T.BAISSE))
			cible = cible:Lerp(repos, u2)
		end
		local pole = droite * 0.75 - haut * 0.6 - avant * 0.25
		local ts, te, tw = ikBras(rig.brasD, w.UpperTorso, cible, n, f, pole)
		Ts.RightShoulder = melange(Ts.RightShoulder, ts, wIK)
		Ts.RightElbow = melange(Ts.RightElbow, te, wIK)
		Ts.RightWrist = melange(Ts.RightWrist, tw, wIK)
	end
	-- 2. RÉACTION
	if gagnant then
		-- poing gauche (pompe) : 2,10 -> 2,95
		local wP = seg(tau, 2.05, 2.25) * (1 - seg(tau, 2.85, 3.15))
		if wP > 0 then
			local pompe = 0.5 + 0.5 * math.cos((seg(tau, 2.25, 2.85)) * math.pi * 4) -- haut, bas, haut, bas
			local epaule = A(1.25 - 0.6 * (1 - pompe), 0, -0.45 + 0.15 * (1 - pompe))
			local coude = A(1.95 + 0.3 * (1 - pompe), 0, 0)
			Ts.LeftShoulder = melange(Ts.LeftShoulder, epaule, wP)
			Ts.LeftElbow = melange(Ts.LeftElbow, coude, wP)
		end
	else
		-- le 2e montre le 1er du bras droit : 2,25 -> 2,95
		local wM = seg(tau, 2.25, 2.45) * (1 - seg(tau, 2.8, 3.1))
		if wM > 0 then
			local S = (w.UpperTorso * rig.brasD.js.C0).Position
			local versAutre = (plan.acteurs[1].poitrineMonde - S)
			local cible = S + versAutre.Unit * rig.brasD.max * 0.92
			local ts, te, tw = ikBras(rig.brasD, w.UpperTorso, cible, -haut, versAutre, droite * 0.6 - haut * 0.8)
			Ts.RightShoulder = melange(Ts.RightShoulder, ts, wM)
			Ts.RightElbow = melange(Ts.RightElbow, te, wM)
			Ts.RightWrist = melange(Ts.RightWrist, tw, wM)
		end
	end
	-- 3. POSE FINALE
	if role ~= "solo" then
		-- (2026-12-19) DOS À DOS : bras croisés sur la poitrine (avant-bras droit dessus, main sur le haut du bras gauche ;
		-- main gauche glissée sous le bras droit)
		local wC = lisse(seg(tau, T.BRAS0, T.BRAS1))
		if wC > 0 then
			local ut = w.UpperTorso
			local t = rig.tailles.UpperTorso
			local hx, hy, hz = t.X / 2, t.Y / 2, t.Z / 2
			local respire = 0.03 * math.sin(tau * 2 * math.pi / 2.4 + (role == 2 and 1.3 or 0))
			local GD = ut * Vector3.new(-(hx - 0.3), -0.05 * hy + respire, -(hz + 0.32))
			local nD = ut:VectorToWorldSpace(Vector3.new(-0.55, 0, 0.85))
			local fD = ut:VectorToWorldSpace(Vector3.new(-0.75, 0.15, 0.35))
			local poleD = ut:VectorToWorldSpace(Vector3.new(0.75, -0.6, -0.3))
			local ts, te, tw = ikBras(rig.brasD, ut, GD, nD, fD, poleD)
			Ts.RightShoulder = melange(Ts.RightShoulder, ts, wC)
			Ts.RightElbow = melange(Ts.RightElbow, te, wC)
			Ts.RightWrist = melange(Ts.RightWrist, tw, wC)
			local GG = ut * Vector3.new(hx - 0.2, -0.32 * hy + respire, -(hz + 0.12))
			local nG = ut:VectorToWorldSpace(Vector3.new(0.35, 0.2, 0.9))
			local fG = ut:VectorToWorldSpace(Vector3.new(1, 0, 0))
			local poleG = ut:VectorToWorldSpace(Vector3.new(-0.75, -0.6, -0.3))
			ts, te, tw = ikBras(rig.brasG, ut, GG, nG, fG, poleG)
			Ts.LeftShoulder = melange(Ts.LeftShoulder, ts, wC)
			Ts.LeftElbow = melange(Ts.LeftElbow, te, wC)
			Ts.LeftWrist = melange(Ts.LeftWrist, tw, wC)
		end
		return
	end
	-- (seul) le perso met les mains sur les hanches
	local wF = lisse(seg(tau, 2.95, 3.45))
	if wF > 0 then
		local G, n, f, pole = mainHanche(w, rig, 1)
		local ts, te, tw = ikBras(rig.brasD, w.UpperTorso, G, n, f, pole)
		Ts.RightShoulder = melange(Ts.RightShoulder, ts, wF)
		Ts.RightElbow = melange(Ts.RightElbow, te, wF)
		Ts.RightWrist = melange(Ts.RightWrist, tw, wF)
		if gagnant then
			G, n, f, pole = mainHanche(w, rig, -1)
			ts, te, tw = ikBras(rig.brasG, w.UpperTorso, G, n, f, pole)
		else
			-- poing gauche levé à hauteur de tête, coude plié (« yes ! »)
			local S = (w.UpperTorso * rig.brasG.js.C0).Position
			local battement = 0.06 * math.sin(tau * 5.5)
			local cible = S - droite * 0.55 + haut * (0.95 + battement) - avant * 0.15
			ts, te, tw = ikBras(rig.brasG, w.UpperTorso, cible, avant, haut, -droite * 0.9 - haut * 0.4)
		end
		Ts.LeftShoulder = melange(Ts.LeftShoulder, ts, wF)
		Ts.LeftElbow = melange(Ts.LeftElbow, te, wF)
		Ts.LeftWrist = melange(Ts.LeftWrist, tw, wF)
	end
end

---------------------------------------------------------------------------
-- POSE COMPLÈTE d'un rôle : racine (au sol) + toutes les articulations
---------------------------------------------------------------------------
-- le corps seul (sans les bras en IK) : pièces en monde
local function corpsMonde(plan, role, tau)
	local P = plan.acteurs[role]
	local rig = P.rig
	local Ts, pos, lacet, saut = corps(plan, role, tau)
	local lieu = plan.lieu
	local rot = lieu.Rotation * A(0, lacet, 0)
	local base = lieu * pos -- point au sol (monde)
	-- hauteur : le pied le plus bas touche le sol (+ saut)
	local w0 = fk(rig, CFrame.new(base) * rot, Ts)
	local dy = base.Y - piedBas(rig, w0)
	local cfRacine = CFrame.new(base + Vector3.new(0, dy + saut, 0)) * rot
	return { Ts = Ts, w = fk(rig, cfRacine, Ts), racine = cfRacine, saut = saut }
end

function Choreo.poses(plan, tau)
	local res, corpsDe = {}, {}
	for role in pairs(plan.acteurs) do corpsDe[role] = corpsMonde(plan, role, tau) end
	for role, c in pairs(corpsDe) do
		local autre = role ~= "solo" and corpsDe[3 - role] or nil
		brasRole(plan, role, tau, plan.acteurs[role].rig, c.w, c.Ts, c.racine, autre and autre.w, c.saut)
		res[role] = { racine = c.racine, T = c.Ts }
	end
	return res
end

-- écrit la pose dans le perso (à appeler dans RunService.PreSimulation)
function Choreo.appliquer(rig, pose)
	rig.hrp.CFrame = pose.racine
	for _, a in ipairs(rig.arts) do
		local t = pose.T[a.nom]
		a.j.Transform = t or CFrame.identity
	end
end

-- positions monde des pièces (pour les étiquettes au-dessus des têtes, la mise au point...)
function Choreo.monde(rig, pose)
	return fk(rig, pose.racine, pose.T)
end

---------------------------------------------------------------------------
-- LE PLAN : où chacun se tient pour que les paumes se touchent pile
---------------------------------------------------------------------------
-- options = { egalite = bool, cam = distance libre devant (studs, 8..15) }
function Choreo.plan(lieu, rig1, rig2, options)
	options = options or {}
	local plan = { lieu = lieu, acteurs = {}, egalite = options.egalite == true, cam = math.clamp(options.cam or 15, 6, 15) }
	local duo = rig1 ~= nil and rig2 ~= nil and rig1 ~= false and rig2 ~= false
	plan.decal = duo and Choreo.DECALAGE or 0 -- durée du long check, avant l'ancienne scène
	plan.contact = Vector3.new(0, 4.6, 0) -- (remplacé plus bas ; sert s'il n'y a aucun acteur animable)
	plan.contactMonde = lieu * plan.contact
	if rig1 and rig2 then
		-- pose du corps AU CONTACT (racine à l'origine face -Z) : pivot de l'épaule droite, hauteur de la racine
		local mesures = {}
		for i, rig in ipairs({ rig1, rig2 }) do
			plan.acteurs[i] = { rig = rig, depart = Vector3.zero, contact = Vector3.zero, final = Vector3.zero, lacet0 = 0, lacetFin = 0 }
		end
		for i, rig in ipairs({ rig1, rig2 }) do
			local Ts, _, _, saut = corps(plan, i, plan.decal + T.IMPACT)
			local w = fk(rig, CFrame.identity, Ts)
			local S = (w.UpperTorso * rig.brasD.js.C0).Position
			mesures[i] = { S = S, y0 = saut - piedBas(rig, w) } -- (en l'air)
		end
		-- hauteur du contact : un peu au-dessus de la plus basse des épaules (vers le haut des têtes)
		local yEpaule = math.min(mesures[1].y0 + mesures[1].S.Y, mesures[2].y0 + mesures[2].S.Y)
		local allonge = math.min(rig1.brasD.max, rig2.brasD.max)
		local G = Vector3.new(0, yEpaule + 0.62 * allonge, 0)
		plan.contact = G
		-- chacun : épaule à ±DECALAGE_Z du plan du contact, poignet à ALLONGE de l'épaule
		for i, rig in ipairs({ rig1, rig2 }) do
			local s = i == 1 and 1 or -1           -- le 1er côté +X, le 2e côté -X
			local lacet = s * math.pi / 2           -- le 1er regarde -X, le 2e +X
			local rot = A(0, lacet, 0)
			local n = Vector3.new(-s, 0, 0)         -- paume vers l'autre
			local Xw = n * -1                       -- main droite : X local = -normale
			local Rmain = CFrame.fromMatrix(Vector3.zero, Xw, -Vector3.yAxis, Xw:Cross(-Vector3.yAxis))
			local W = G - Rmain:VectorToWorldSpace(rig.brasD.p_h - rig.brasD.w_h)
			local Sloc = rot:VectorToWorldSpace(mesures[i].S) -- épaule par rapport à la racine (repère du lieu)
			local Sy = mesures[i].y0 + mesures[i].S.Y
			local Sz = -s * DECALAGE_Z
			local L = rig.brasD.max * ALLONGE
			local dy, dz = W.Y - Sy, W.Z - Sz
			local dx = math.sqrt(math.max(0.04, L * L - dy * dy - dz * dz))
			local Sx = W.X + s * dx
			local racine = Vector3.new(Sx - Sloc.X, 0, Sz - Sloc.Z)
			local P = plan.acteurs[i]
			P.contact = racine
			P.depart = racine + Vector3.new(s * MARCHE, 0, 0)
			P.final = racine + Vector3.new(s * ECART_FIN, 0, 0)
			P.lacet0 = lacet
			P.lacetFin = s * LACET_FIN
			P.normale = lieu:VectorToWorldSpace(n)
			P.cote = s
		end
		plan.contactMonde = lieu * G
		-- poitrine du 1er au moment où le 2e le montre du doigt (cible du geste)
		plan.acteurs[1].poitrineMonde = lieu * (plan.acteurs[1].contact + Vector3.new(0, rig1.hauteurRacine + mesures[1].S.Y - 0.3, 0))
		-- (2026-12-19) DOS À DOS : chacun tourné vers l'extérieur ; on mesure, dans la pose finale (bras croisés), jusqu'où
		-- son corps dépasse de sa racine vers l'autre, et on les place pour qu'ils se touchent sans se traverser
		for i, rig in ipairs({ rig1, rig2 }) do
			local s = i == 1 and 1 or -1
			local P = plan.acteurs[i]
			P.lacetFin = -s * (math.pi / 2 - ANGLE_DOS)
			local cfRacine = CFrame.Angles(0, P.lacetFin, 0)
			local Ts = corps(plan, i, plan.decal + T.FIN)
			local w = fk(rig, cfRacine, Ts)
			brasRole(plan, i, plan.decal + T.FIN, rig, w, Ts, cfRacine)
			w = fk(rig, cfRacine, Ts)
			local interieur = 0
			for nom, cf in pairs(w) do
				local t = rig.tailles[nom]
				if t and nom ~= "HumanoidRootPart" and nom ~= "LeftHand" and nom ~= "RightHand" then
					local h = t / 2
					for _, c in ipairs({ Vector3.new(h.X, h.Y, h.Z), Vector3.new(-h.X, h.Y, h.Z), Vector3.new(h.X, -h.Y, h.Z), Vector3.new(-h.X, -h.Y, h.Z),
						Vector3.new(h.X, h.Y, -h.Z), Vector3.new(-h.X, h.Y, -h.Z), Vector3.new(h.X, -h.Y, -h.Z), Vector3.new(-h.X, -h.Y, -h.Z) }) do
						local x = (cf * c).X
						interieur = math.max(interieur, -s * x) -- vers l'autre : -X pour le 1er, +X pour le 2e
					end
				end
			end
			P.final = Vector3.new(s * math.max(0.3, interieur - CONTACT_DOS), 0, 0)
		end
		-- (2027-01-01) le long check : places, mains, contacts
		Check.preparer(plan, {
			fk = fk, piedBas = piedBas, ikMain = ikMain, jambes = jambes,
			avanceImpact = Choreo.AVANCE, impactReel = Choreo.DECALAGE + Choreo.IMPACT_REEL,
			corpsFinal = function(role)
				local Ts = corps(plan, role, plan.decal + T.IMPACT)
				return Ts
			end,
		})
		plan.check.tetes = {}
		for i = 1, 2 do -- les visages pendant la charge (gros plans)
			local tau = plan.decal + T.IMPACT + Choreo.AVANCE - 1.5 * Check.TEMPS
			plan.check.tetes[i] = lieu:PointToObjectSpace(corpsMonde(plan, i, tau).w.Head.Position)
		end
	elseif rig1 or rig2 then
		-- SEUL : il avance vers la caméra, lève le poing (éclat au même moment que le check), mains sur les hanches
		local rig = rig1 or rig2
		plan.acteurs.solo = {
			rig = rig, depart = Vector3.new(0, 0, 2.2), contact = Vector3.zero, final = Vector3.zero,
			lacet0 = 0, lacetFin = 0, normale = lieu.LookVector,
		}
		local w = fk(rig, CFrame.identity, {})
		local S = (w.UpperTorso * rig.brasD.js.C0).Position
		local y0 = -piedBas(rig, w)
		plan.acteurs.solo.poingSolo = lieu * Vector3.new(-S.X - 0.25, y0 + S.Y + rig.brasD.max * 0.85, S.Z - 0.2)
		plan.contactMonde = plan.acteurs.solo.poingSolo
		plan.contact = lieu:PointToObjectSpace(plan.contactMonde)
		plan.solo = true
	end
	-- hauteur moyenne des têtes (cadrage)
	local h, n = 0, 0
	for _, P in pairs(plan.acteurs) do
		h += P.rig.hautTete
		n += 1
	end
	plan.hautTete = n > 0 and h / n or 5.2
	plan.DUREE_REELLE, plan.IMPACT_REEL = plan.decal + Choreo.DUREE_REELLE, plan.decal + Choreo.IMPACT_REEL
	return plan
end

-- RALENTI : table temps réel <-> temps de chorégraphie (la même pour tous, calculée une fois)
local tabReel, tabTau = { 0 }, { 0 }
do
	local R = T.RALENTI
	local function vitesse(tau)
		if tau <= R[1] or tau >= R[4] then return 1 end
		if tau < R[2] then return 1 + (R[5] - 1) * seg(tau, R[1], R[2]) end
		if tau < R[3] then return R[5] end
		return R[5] + (1 - R[5]) * seg(tau, R[3], R[4])
	end
	local pas, r, tau = 0.004, 0, 0
	while tau < T.FIN - 1e-9 do
		r += pas / vitesse(tau + pas / 2)
		tau += pas
		table.insert(tabReel, r)
		table.insert(tabTau, tau)
	end
end

-- temps de chorégraphie au temps réel r (s depuis le début de la scène) ; après la fin, le temps continue à vitesse 1
-- decal = plan.decal : le long check, joué avant, à vitesse réelle
function Choreo.tempsScene(r, decal)
	if decal and decal > 0 then return r <= decal and math.max(0, r) or decal + Choreo.tempsScene(r - decal) end
	if r <= 0 then return 0 end
	if r >= tabReel[#tabReel] then return tabTau[#tabTau] + (r - tabReel[#tabReel]) end
	local lo, hi = 1, #tabReel
	while hi - lo > 1 do
		local m = (lo + hi) // 2
		if tabReel[m] <= r then lo = m else hi = m end
	end
	local u = (r - tabReel[lo]) / math.max(1e-9, tabReel[hi] - tabReel[lo])
	return tabTau[lo] + (tabTau[hi] - tabTau[lo]) * u
end

-- temps réel d'un instant de la chorégraphie
function Choreo.tempsReel(tau)
	if tau <= 0 then return 0 end
	if tau >= tabTau[#tabTau] then return tabReel[#tabReel] + (tau - tabTau[#tabTau]) end
	local lo, hi = 1, #tabTau
	while hi - lo > 1 do
		local m = (lo + hi) // 2
		if tabTau[m] <= tau then lo = m else hi = m end
	end
	local u = (tau - tabTau[lo]) / math.max(1e-9, tabTau[hi] - tabTau[lo])
	return tabReel[lo] + (tabReel[hi] - tabReel[lo]) * u
end

-- (un joueur seul : sans le long check)
Choreo.DUREE_REELLE = tabReel[#tabReel]     -- environ 7,2 s
Choreo.IMPACT_REEL = Choreo.tempsReel(T.IMPACT) -- environ 2,0 s
Choreo.AVANCE = Choreo.IMPACT_REEL - T.IMPACT  -- ce que le ralenti a déjà ajouté à l'instant du contact
-- (à deux) le long check : 1,75 s d'approche puis 16 temps de musique avant le drop
Choreo.DECALAGE = 1.75 - Check.PREMIER * Check.TEMPS - Choreo.IMPACT_REEL

-- durée réelle de la scène selon le nombre d'acteurs (pour le serveur)
function Choreo.duree(acteurs)
	return Choreo.DUREE_REELLE + (acteurs >= 2 and Choreo.DECALAGE or 0)
end

---------------------------------------------------------------------------
-- CAMÉRA (repère du lieu ; côté caméra = -Z)
---------------------------------------------------------------------------
-- { tau, position, visée, fov } ; z multiplié par k (place libre devant), x/y gardés
-- (à deux, avant le saut : les plans de CinematiqueCheck)
local CAM_DUO = {
	{ 1.55, Vector3.new(-4.6, 1.5, -7.6), Vector3.new(0, 3.9, 0), 50 },   -- le saut, vu d'en bas
	{ 1.73, Vector3.new(-4.0, 3.6, -7.0), "contact", 38 },
	{ 1.80, Vector3.new(-3.5, 5.2, -6.6), "contact", 27 },                -- LE CHECK PARFAIT : la caméra monte avec eux et plonge sur les mains
	{ 1.90, Vector3.new(-2.6, 5.9, -6.4), "contact", 20 },
	{ 1.97, Vector3.new(-2.2, 5.7, -6.6), "contact", 24 },
	{ 2.22, Vector3.new(-0.6, 3.2, -9.6), Vector3.new(0, 3.7, 0), 50 },   -- puis elle est soufflée en arrière
	{ 2.45, Vector3.new(-0.2, 3.4, -9.2), Vector3.new(0, 3.6, 0), 46 },
	{ 3.45, Vector3.new(0.9, 3.9, -11.2), Vector3.new(-0.9, 3.5, 0), 46 },
	{ 3.90, Vector3.new(0.5, 3.8, -10.6), Vector3.new(-0.6, 3.45, 0), 45 },
	{ 6.90, Vector3.new(1.0, 3.9, -9.8), Vector3.new(-0.6, 3.45, 0), 44 }, -- (dos à dos) lente avancée
}
local CAM_SOLO = {
	{ 0.00, Vector3.new(-3.0, 4.0, -12.0), Vector3.new(0, 3.0, 0), 46 },
	{ 1.20, Vector3.new(-1.4, 3.4, -8.8), Vector3.new(0, 3.2, 0), 44 },
	{ 1.80, Vector3.new(-0.6, 2.9, -6.8), "contact", 44 },
	{ 2.45, Vector3.new(-0.3, 3.3, -7.8), Vector3.new(0, 3.4, 0), 45 },
	{ 3.45, Vector3.new(0.6, 3.8, -9.6), Vector3.new(-1.0, 3.3, 0), 46 },
	{ 6.90, Vector3.new(1.5, 4.0, -10.3), Vector3.new(-1.0, 3.3, 0), 46 },
}

-- renvoie : CFrame, focale, distance de mise au point, rayon de netteté (nil = celui d'avant : 8 studs)
function Choreo.camera(plan, tau)
	if plan.check then
		local p, v, f, net = Check.camera(plan, tempsCheck(plan, tau))
		if p then
			-- place libre devant plus courte que prévu : on se rapproche et on ouvre l'objectif
			local zMax = math.max(4, plan.cam - 0.8)
			if -p.Z > zMax then
				local k = zMax / -p.Z
				p = Vector3.new(p.X, p.Y, -zMax)
				f = math.min(80, math.deg(2 * math.atan(math.tan(math.rad(f) / 2) / k)))
			end
			local pw, vw = plan.lieu * p, plan.lieu * v
			return CFrame.lookAt(pw, vw), f, (vw - pw).Magnitude, net
		end
	end
	tau -= plan.decal
	local liste = plan.solo and CAM_SOLO or CAM_DUO
	local k = math.clamp((plan.cam - 0.8) / 14, 0.45, 1)
	local echH = math.clamp(plan.hautTete / 5.2, 0.8, 1.4) -- grands avatars : caméra et visée un peu plus haut
	local pos, vise, fov = {}, {}, {}
	for i, c in ipairs(liste) do
		local p = c[2]
		pos[i] = { c[1], Vector3.new(p.X, p.Y * echH, p.Z * k) }
		local v = c[3]
		if v == "contact" then v = plan.contact + Vector3.new(0, -0.35, 0) else v = Vector3.new(v.X, v.Y * echH, v.Z) end
		vise[i] = { c[1], v }
		-- moins de recul : objectif plus large pour garder le même cadre
		local f = math.deg(2 * math.atan(math.tan(math.rad(c[4]) / 2) / k))
		fov[i] = { c[1], math.min(f, 80) }
	end
	local p = cles(pos, tau)
	local v = cles(vise, tau)
	local f = cles(fov, tau)
	local lieu = plan.lieu
	local pw, vw = lieu * p, lieu * v
	return CFrame.lookAt(pw, vw), f, (vw - pw).Magnitude
end

return Choreo
