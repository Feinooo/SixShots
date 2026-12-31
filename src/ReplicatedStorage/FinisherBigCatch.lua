--[[
	SIX SHOTS — LE FINISHER DU « BIG CATCH » (karambit leurre de pêche, id BigCatch, 2026-12-31). ModuleScript « FinisherBigCatch »
	dans ReplicatedStorage, lancé par Finishers via le registre Couteaux (nom « CouteauBigCatch »). Moments :
	docs/couteaux/DIRECTION_ARTISTIQUE.md §2.6 ; le son BC_Finisher est calé dessus. Banc d'essai et images :
	docs/couteaux/finishers/bigcatch.
	  « REELED IN » (1,60 s) : la victime part mollement en arrière et se fige (0,30). Une ligne de lumière tombe du ciel ; sa
	    boucle passe autour d'elle jusqu'à la taille (0,44), remonte et se serre sous ses bras (0,50) : la ligne se tend et
	    vibre, elle sursaute, toute raide. Un instant suspendu. Et hop, remontée d'un coup vers le ciel en frétillant (0,62),
	    jusqu'à une surface de l'eau qu'on ne voit pas : « ploc », un rond de lumière (1,00). Quelques gouttes retombent.
	La boucle tient la POITRINE, jamais le cou ; la ligne part du côté, vers une épaule, et passe à côté de la tête. Aucun hameçon.
	Un seul finisher : skin EPIC. Tout est local, sans collision, borné par les murs et le plafond, et disparaît à la fin.
	Coût : 1 pièce (invisible), 7 Beam, 5 émetteurs, 1 voile ; ni lumière, ni modèle, ni connexion à lui.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, pic = O.seg, O.out3, O.in2, O.doux, O.outBack, O.pic
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = { normal = "rbxassetid://84964132101933" } -- BC_Finisher (audio/couteaux/bigcatch/BC_Finisher.wav ; 0 : pas encore en ligne)
local VOLUME = 1.10                       -- (le volume conseillé dans audio/couteaux/bigcatch/SONS.md)
local IMAGES = {                          -- (deux images déjà en ligne, blanches : celles du Dawnlotus. Rien à envoyer)
	onde = "rbxassetid://80535389390886",
	lueur = "rbxassetid://113374688455200",
}
local C = {
	FIN = 1.60, FIGE = 0.30, LANCER = { 0.30, 0.44 }, SERRE = { 0.45, 0.50 }, FERRAGE = 0.50, RAIDE = 0.57,
	MONTE = { 0.62, 1.00 }, ECLAT = 1.00, RENTRE = 1.12,
}
local HAUTEUR = 30       -- (studs) la surface de l'eau, au-dessus de sa poitrine, en plein air
local SURFACE = 1        -- (studs) le « ploc » se fait à cette distance sous un plafond...
local FOND = 2           -- (studs) ... et elle s'efface sur les derniers studs avant la surface...
local FONDU = { 0.06, 0.20 } -- (s) ... en ce temps-là, au moins et au plus, fini pile au « ploc »
local SAUT = 0.4         -- (studs) le sursaut
local CIEL = 44          -- (studs) longueur de la ligne en plein air (son bout se perd dans le ciel)
local BOUCLE = 1.5       -- (studs) rayon de la boucle ouverte
local ROND = 4           -- (studs) diamètre du rond, au « ploc »
local EPAIS = 0.06       -- (studs) épaisseur de la ligne de près...
local LOINTAIN = 0.0038  -- ... et part de la distance : de loin, elle garde environ 2,5 pixels
local FRETILLE = math.rad(20) -- elle se tortille de tant, de chaque côté...
local ALLERS = 3              -- ... tant de fois
local PESANTEUR = 46     -- (studs/s2) les gouttes
-- les 8 gouttes : fin (s), hauteur où elle s'éteint au-dessus des pieds (studs), place (vers la droite, vers le tueur), et
-- « rond » : elle finit en petit rond, à l'instant exact d'une goutte du son
local GOUTTES = {
	{ fin = 1.17, y = 2.6, x = 0.9, z = 0.5, rond = true }, { fin = 1.29, y = 1.9, x = -0.8, z = 0.2, rond = true },
	{ fin = 1.44, y = 1.3, x = 0.3, z = 0.9, rond = true }, { fin = 0.99, y = 3.4, x = -0.4, z = 0.7 },
	{ fin = 1.08, y = 6.5, x = 0.5, z = -0.3 }, { fin = 1.22, y = 10, x = -0.6, z = -0.2 },
	{ fin = 1.36, y = 14, x = 0.2, z = 0.4 }, { fin = 1.50, y = 18, x = -0.2, z = -0.5 },
}
local ECLATS = 14        -- gouttelettes au « ploc »
local BORD = 0.42        -- opacité du bord foncé de la ligne et de la boucle (il se perd vers le haut)...
local LARGE = 2.1        -- ... et sa largeur, en fois celle de la ligne

M.SERIE_SPECIAL = nil -- (skin EPIC : une seule version)
M.NORMAL, M.IMAGES = C, IMAGES
function M.eclat() return C.ECLAT end

local LIGNE = Color3.fromRGB(150, 220, 150) -- la ligne et la boucle
local OMBRE = Color3.fromRGB(58, 128, 84)   -- leur bord plus foncé : sans lui, une ligne claire se perd sur un mur blanc au soleil
local EAU = Color3.fromRGB(120, 205, 165)   -- ronds et gouttes, à 60 % au plus
local HAUT = Vector3.yAxis
local PI = math.pi
local TOUR = 2 * PI

local B = O.banque("BigCatchFinisher", SON, {}, {})
task.spawn(function() pcall(O.precharger, nil, IMAGES) end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15. Tout part de la POITRINE : c'est elle que tient la
-- boucle. Angles en radians : rx > 0 = le membre vers l'avant, la tête vers l'arrière ; rz = le bras s'écarte
---------------------------------------------------------------------------
-- figée : partie en arrière, bras ouverts (la boucle doit pouvoir passer dessous), genoux mous
local FIGEE = {
	Waist = { -0.12, 0, 0 }, Neck = { 0.12, -0.12, 0.10 },
	RightShoulder = { 0.25, 0, 0.95 }, LeftShoulder = { 0.10, 0, -1.05 }, RightElbow = { 0.55, 0, 0 }, LeftElbow = { 0.45, 0, 0 },
	RightWrist = { 0.3, 0, 0 }, LeftWrist = { 0.3, 0, 0 }, RightHip = { 0.35, 0, 0.08 }, LeftHip = { 0.22, 0, -0.10 },
	RightKnee = { -0.75, 0, 0 }, LeftKnee = { -0.55, 0, 0 }, RightAnkle = { 0.30, 0, 0 }, LeftAnkle = { 0.25, 0, 0 },
}
-- ferrée : raide comme un piquet, jambes serrées, pointes de pieds en bas, bras le long du corps mais mains relevées (un
-- pingouin), le nez en l'air. Ces angles-là partent de la position neutre, pas de sa pose au moment du kill
local FERREE = {
	Waist = { 0.05, 0, 0 }, Neck = { 0.42, 0, 0 },
	RightShoulder = { -0.05, 0, 0.36 }, LeftShoulder = { -0.05, 0, -0.36 }, RightElbow = { 0.18, 0, 0 }, LeftElbow = { 0.18, 0, 0 },
	RightWrist = { 0, 0, 0.75 }, LeftWrist = { 0, 0, -0.75 }, RightHip = { 0.04, 0, -0.03 }, LeftHip = { 0.04, 0, 0.03 },
	RightKnee = { -0.08, 0, 0 }, LeftKnee = { -0.08, 0, 0 }, RightAnkle = { -0.75, 0, 0 }, LeftAnkle = { -0.75, 0, 0 },
}
-- sous un plafond trop bas pour elle debout : genoux remontés, nez droit (ce qui change par rapport à FERREE)
local PLIEE = {
	Neck = { 0.10, 0, 0 }, RightHip = { 1.75, 0, -0.03 }, LeftHip = { 1.75, 0, 0.03 }, RightKnee = { -2.10, 0, 0 }, LeftKnee = { -2.10, 0, 0 },
}
-- le frétillement est une onde de poisson qui part de la poitrine et finit dans les pieds : { ampleur, retard } de chaque
-- étage du corps, en part de FRETILLE et en radians ; une articulation prend la différence entre son étage et celui du dessus
local ONDE = { poitrine = { 1, 0 }, tete = { -0.45, 0.3 }, bassin = { 0.8, 1.1 }, cuisses = { 1.5, 2.0 }, pieds = { 2.1, 2.9 } }
local ETAGES = { -- articulation = { étage du dessus, son étage }
	Waist = { "poitrine", "bassin" }, Neck = { "poitrine", "tete" }, RightHip = { "bassin", "cuisses" }, LeftHip = { "bassin", "cuisses" },
	RightKnee = { "cuisses", "pieds" }, LeftKnee = { "cuisses", "pieds" },
}
local AILERONS = { RightShoulder = 1, LeftShoulder = -1 } -- (ses bras battent comme des nageoires)
-- face à un mur, ses bras se lèvent moins vers l'avant (ces articulations-là)
local TENDUS = { RightShoulder = true, LeftShoulder = true, RightElbow = true, LeftElbow = true, RightWrist = true, LeftWrist = true }
-- près d'un mur, ses bras s'écartent moins : distance du pivot au bord extérieur du bras, longueur du bras
local ECART = { RightShoulder = { 2.0, 2.2 }, LeftShoulder = { 2.0, 2.2 } }
local BASCULE, CHUTE = 0.30, 0.40 -- (rad) penchée en arrière ; (studs) elle s'affaisse
local PENCHE = 0.20               -- (rad) pendue par un côté de la poitrine, elle penche de l'autre
local ANNEAU = 16                 -- directions mesurées autour d'elle

-- { ordre = { membre... } parents d'abord, racine, tete } ; chaque membre : p, w0 (place au kill), w (place du moment)
local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, t0 = m.t0, decals = {}, k = 0, r = math.clamp(math.max(m.p.Size.X, m.p.Size.Z) / 2 - 0.05, 0.2, 0.7) }
		parPiece[m.p] = e
		table.insert(liste, e)
	end
	for _, nom in ipairs({ "UpperTorso", "Torso", "LowerTorso" }) do
		for _, e in ipairs(liste) do
			if not racine and e.p.Name == nom and e.p.Parent == f.modele then racine = e end
		end
	end
	racine = racine or liste[1]
	for _, d in ipairs(f.corps.decals) do
		local e = parPiece[d.p.Parent]
		if e then table.insert(e.decals, d) end
	end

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
	local S = { ordre = { racine }, racine = racine }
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
				autre.pose, autre.parent, autre.nom = true, e, j.nom
				autre.c0, autre.c1inv = c0, c1:Inverse()
				autre.j0 = c0:Inverse() * (e.w0:Inverse() * autre.w0) * c1 -- (l'angle de l'articulation au moment du kill)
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
		if e.p.Name == "Head" and not S.tete then S.tete = e end
	end
	return S
end

-- l'angle d'un étage du corps dans l'onde, à la phase x
local function onde(etage, x)
	local o = ONDE[etage]
	return o[1] * math.sin(x - o[2])
end
-- pose de tout le corps au temps t : e.w
local function poser(f, t)
	local S = f.squelette
	local pr = out3(seg(t, 0, C.FIGE))
	local k = out3(seg(t, C.FERRAGE, C.RAIDE))
	local u = seg(t, C.MONTE[1], C.MONTE[2])
	local x = u * ALLERS * TOUR
	local ampleur = f.ampleur * FRETILLE * seg(u, 0, 0.12)
	local racine = S.racine
	if k <= 0 then
		racine.w = CFrame.new(f.pied - HAUT * (f.chute * pr)) * CFrame.fromAxisAngle(f.axeBascule, f.bascule * pr) * CFrame.new(-f.pied) * racine.w0
	else
		-- pendue à la ligne : tout tourne autour du nœud, qui reste à l'aplomb
		local tourne = CFrame.fromAxisAngle(f.away, ampleur * onde("poitrine", x)) * CFrame.fromAxisAngle(HAUT, 0.30 * f.ampleur * math.sin(x * 0.5))
		local y = f.yFige + (f.ySaut - f.yFige) * outBack(seg(t, C.FERRAGE, C.RAIDE), 1.4) + f.monte * u ^ f.elan
		f.noeud = Vector3.new(f.axe.X, y, f.axe.Z)
		racine.w = CFrame.new(f.noeud) * (tourne * f.rotFigee:Lerp(f.rotPendue, k)) * CFrame.new(-f.noeudLocal)
	end
	for _, e in ipairs(S.ordre) do
		if e.c0 then
			local a, b = FIGEE[e.nom], f.pliee and PLIEE[e.nom] or FERREE[e.nom]
			local rx, ry, rz = 0, 0, 0
			if a and b then
				local ka = pr * (1 - k)
				rx, ry, rz = a[1] * ka + b[1] * k, a[2] * ka + b[2] * k, a[3] * ka + b[3] * k
				local aileron = AILERONS[e.nom]
				if aileron and u > 0 then rz = rz + aileron * 0.42 * f.ampleur * math.sin(x - 0.6) ^ 2 end
				local ecart = ECART[e.nom]
				if ecart and f.place < ecart[1] + ecart[2] then
					local m = math.asin(math.clamp((f.place - ecart[1]) / ecart[2], 0.03, 1))
					rz = math.clamp(rz, -m, m)
				end
				if TENDUS[e.nom] then rx = rx * f.tendus end
			end
			local pivot = e.parent.w * e.c0
			local et = ETAGES[e.nom]
			if et and ampleur > 0 then -- (l'onde se lit toujours dans le plan de l'écran du tueur, de face comme de profil)
				local angle = ampleur * (onde(et[2], x) - onde(et[1], x))
				pivot = pivot * CFrame.fromAxisAngle(pivot:VectorToObjectSpace(f.away), angle)
			end
			-- (de sa pose au moment du kill vers la position neutre ; tout de suite pour des bras trop près d'un mur)
			local n = TENDUS[e.nom] and math.max(k, (1 - f.tendus) * pr) or k
			local j = n <= 0 and e.j0 or (n >= 1 and CFrame.identity or e.j0:Lerp(CFrame.identity, n))
			e.w = pivot * CFrame.Angles(rx, ry, rz) * j * e.c1inv
		elseif e.parent then
			e.w = e.parent.w * e.rel
		end
	end
end

-- de son centre au point le plus haut d'un membre, penché comme il est
local function demiHauteur(e)
	local T, w = e.p.Size, e.w
	return (math.abs(w.RightVector.Y) * T.X + math.abs(w.UpVector.Y) * T.Y + math.abs(w.LookVector.Y) * T.Z) / 2
end

-- le point le plus bas et le point le plus haut de tout le corps
local function etendue(S)
	local bas, haut = math.huge, -math.huge
	for _, e in ipairs(S.ordre) do
		local y, h = e.w.Position.Y, demiHauteur(e)
		bas, haut = math.min(bas, y - h), math.max(haut, y + h)
	end
	return bas, haut
end

---------------------------------------------------------------------------
-- LA LIGNE ET SA BOUCLE : des Beam unis, accrochés à des repères d'une seule pièce immobile
---------------------------------------------------------------------------
local function beam(f, a0, a1, couleur, segments)
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.FaceCamera, b.Segments = true, segments
	b.Color = ColorSequence.new(couleur)
	b.LightEmission, b.LightInfluence = 0.15, 0
	b.Transparency = NumberSequence.new(1)
	b.Enabled = false
	b.Parent = f.hote
	return { b = b, op = -1, l0 = -1, l1 = -1 }
end
-- opacité op (0 : éteint) et largeurs aux deux bouts ; rien n'est réécrit si rien ne change. perd : le bout se perd dans le ciel
local function montrer(g, op, l0, l1, perd)
	op = math.clamp(op, 0, 1)
	if math.abs(op - g.op) > 0.01 or (op == 0 and g.op ~= 0) then
		g.op = op
		local actif = op > 0.01
		if g.b.Enabled ~= actif then g.b.Enabled = actif end
		if actif then g.b.Transparency = perd and suite(0, 1 - op, 0.45, 1 - op, 1, 1) or NumberSequence.new(1 - op) end
	end
	if op > 0.01 and (math.abs(l0 - g.l0) > 0.03 * l0 or math.abs(l1 - g.l1) > 0.03 * l1) then
		g.l0, g.l1 = l0, l1
		g.b.Width0, g.b.Width1 = l0, l1
	end
end
local function epaisseur(f, p) return math.max(EPAIS, LOINTAIN * (p - f.cam).Magnitude) end
-- jamais devant les yeux : un objet s'efface à moins de 3 studs de la caméra
local function pres(d) return 0.12 + 0.88 * seg(d, 1.2, 3) end
-- pose un repère de courbe : x = le sens de la courbe
local function repere(f, a, p, x, y)
	a.CFrame = CFrame.fromMatrix(p - f.origine, x, y)
end

-- la boucle : une ellipse (demi-axes a et b, le long de ex et ez), en deux demi-tours qui partent du nœud. 4 / 3 : la longueur
-- des poignées qui fait d'une courbe de Bézier un demi-cercle (à 2 % près)
local function poserBoucle(f, c, ex, ez, a, b)
	local co, si = f.noeudCos, f.noeudSin
	local rayon = ex * (a * co) + ez * (b * si)
	local derive = ez * (b * co) - ex * (a * si)
	local L = derive.Magnitude
	local x, y = derive / L, ez:Cross(ex)
	repere(f, f.aNoeud, c + rayon, x, y)
	repere(f, f.aOppose, c - rayon, -x, y)
	L = L * 4 / 3
	for _, g in ipairs(f.boucle) do
		if math.abs(L - (g.L or 0)) > 0.004 then
			g.L = L
			g.b.CurveSize0, g.b.CurveSize1 = L, L
		end
	end
	return c + rayon
end

local PLI = 6 -- (studs) le bas de la ligne : lui seul ondule et vibre
local function eteindreLigne(f)
	montrer(f.ligneBas, 0, 1, 1)
	montrer(f.ligneHaut, 0, 1, 1)
	if f.halo then montrer(f.halo, 0, 1, 1) end
end
local function poserLigne(f, bas, t, op)
	local haut = Vector3.new(f.axe.X, f.yCiel, f.axe.Z)
	local long = f.yCiel - bas.Y
	if long < 0.15 or op <= 0.01 then
		eteindreLigne(f)
		return
	end
	local dir = (haut - bas).Unit
	local milieu = bas + dir * math.min(PLI, long)
	-- molle pendant la descente (un S), droite dès que la boucle se serre ; au ferrage elle vibre comme une corde
	local mou = 0.55 * (1 - seg(t, C.SERRE[1] - 0.03, C.SERRE[2] - 0.01))
	local d = t - C.FERRAGE
	local vibre = d > 0 and 0.30 * math.exp(-d * 26) * math.cos(d * TOUR * 21) or 0
	local tire = math.min(PLI, long) * 0.36
	local x0, x1 = (dir + f.cote * (mou + vibre)).Unit, (dir + f.cote * (mou - vibre)).Unit
	repere(f, f.aBas, bas, x0, (f.away - x0 * x0:Dot(f.away)).Unit)
	repere(f, f.aMilieu, milieu, x1, (f.away - x1 * x1:Dot(f.away)).Unit)
	if math.abs(tire - (f.tire or 0)) > 0.01 then
		f.tire = tire
		f.ligneBas.b.CurveSize0, f.ligneBas.b.CurveSize1 = tire, tire
		if f.halo then f.halo.b.CurveSize0, f.halo.b.CurveSize1 = tire, tire end
	end
	-- (un peu plus épaisse à l'instant du ferrage)
	local gros = 1 + 0.9 * pic(d, 0.012, 0.09)
	local eB, eM = epaisseur(f, bas) * gros, epaisseur(f, milieu) * gros
	local plat = (Vector3.new(f.cam.X, 0, f.cam.Z) - Vector3.new(bas.X, 0, bas.Z)).Magnitude
	op = op * pres(plat)
	montrer(f.ligneBas, op, eB, eM)
	if f.halo then montrer(f.halo, op * BORD, eB * LARGE, eM * LARGE, true) end
	if long > PLI + 0.2 then
		montrer(f.ligneHaut, op, eM, epaisseur(f, haut), f.ouvert)
	else
		montrer(f.ligneHaut, 0, 1, 1)
	end
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function jouerSon(f, t)
	if f.son or t > 0.28 or not B.pret(SON.normal) then return end -- (le premier bruit du fichier est à 0,30 s)
	f.son = B.jouer(SON.normal, VOLUME * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, f.dossier)
	if t > 0.02 then f.son.TimePosition = t end
end

-- de combien un membre dépasse un mur (négatif : il n'y touche pas)
local function depasse(f, e)
	local p = e.w.Position
	local d = Vector3.new(p.X - f.centre.X, 0, p.Z - f.centre.Z)
	if d.Magnitude < 0.5 then return -1 end
	return d.Magnitude + e.r - O.libreVers(f.autour, d.Unit)
end

-- elle s'efface TOUT ENTIÈRE, la tête à peine en avance sur les pieds (jamais un corps sans tête), et finit pile au « ploc ».
-- En secours : un membre qui dépasserait un mur, ou toucherait le plafond, disparaît tout de suite
local function effacer(f, e, t)
	local k = e.k
	if e.suit then
		k = math.max(k, e.parent.k) -- (cheveux et chapeau partent avec la tête, pas après)
	elseif f.serre < 3.4 and depasse(f, e) > 0 then
		k = 1
	end
	if t > C.MONTE[1] then
		if e.w.Position.Y + demiHauteur(e) >= f.sommetMax then k = 1 end
		local d = C.ECLAT - f.fondu
		k = math.max(k, seg(t, f.fondu + 0.3 * d * e.rang, f.fondu + d * (0.7 + 0.3 * e.rang)))
	end
	if k > e.k then
		e.k = k
		e.p.Transparency = e.t0 + (1 - e.t0) * k
		for _, x in ipairs(e.decals) do x.p.Transparency = x.t0 + (1 - x.t0) * k end
	end
end

local function dessiner(f, t)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	local S = f.squelette

	-- LA VICTIME ------------------------------------------------------------------
	if t < C.ECLAT then
		-- (figée, elle ne bouge plus d'un cheveu : rien n'est recalculé)
		local immobile = t > C.FIGE and t < C.FERRAGE
		if not (immobile and f.repos) then
			poser(f, t)
			f.repos = immobile
			for _, e in ipairs(S.ordre) do
				if e.p.Parent then
					table.insert(f.bulkP, e.p)
					table.insert(f.bulkC, e.w)
					if t >= C.FERRAGE then effacer(f, e, t) end
				end
			end
		end
		if f.voile then
			local fige, eau = seg(t, C.FIGE - 0.08, C.FIGE + 0.08), seg(t, C.MONTE[1], C.MONTE[2])
			local reste = 1 - seg(t, f.fondu, C.ECLAT - 0.02) -- (il s'éteint avec elle)
			f.voile.FillTransparency = 1 - (0.14 * fige + 0.22 * eau) * reste
			f.voile.OutlineTransparency = 1 - 0.45 * fige * reste
		end
	elseif unique(f, "cache", 1) then
		O.cacherCorps(f.modele)
		if f.voile then
			f.voile:Destroy()
			f.voile = nil
		end
	end

	-- LA BOUCLE ET LA LIGNE ----------------------------------------------------------
	if t >= C.LANCER[1] and t < C.RENTRE then
		local bas, op = nil, 1
		if t < C.ECLAT then
			local r = S.racine
			-- elle tombe grande ouverte jusqu'à la taille, puis remonte et se serre sous les bras : jamais au cou
			local chute = seg(t, C.LANCER[1], C.LANCER[2])
			local serre = in2(seg(t, C.SERRE[1], C.SERRE[2]))
			local h = f.yLancer * (1 - chute) ^ 3 - 0.95 * (1 - serre) * seg(chute, 0.5, 1)
			local ex, ez = r.w.RightVector, -r.w.LookVector
			if serre < 1 then -- (ouverte, elle est à plat et se balance ; serrée, elle suit la poitrine)
				local balance = 0.30 * (1 - chute) * math.sin(t * 46)
				local plat = CFrame.fromAxisAngle(f.away, balance) * f.rotPlate
				local cf = plat:Lerp(r.w.Rotation, serre)
				ex, ez = cf.RightVector, -cf.LookVector
			end
			local c = r.w * (f.boucleLocal + f.decalBoucle * serre) + HAUT * h
			bas = poserBoucle(f, c, ex, ez, f.rayon + (f.serreA - f.rayon) * serre, f.rayon + (f.serreB - f.rayon) * serre)
			-- (elle disparaît avec la poitrine ; la ligne, elle, s'arrête à la surface)
			local entree = seg(t, C.LANCER[1], C.LANCER[1] + 0.03)
			local e = epaisseur(f, bas) * 1.25 * (1 + 0.6 * pic(t - C.FERRAGE, 0.012, 0.09))
			local voir = entree * (1 - r.k) * pres((c - f.cam).Magnitude - f.rayon)
			for i, g in ipairs(f.boucle) do
				local k = i > 2 and LARGE or 1 -- (les deux derniers : le bord foncé)
				montrer(g, i > 2 and voir * BORD or voir, e * k, e * k)
			end
			op = entree
			if bas.Y > f.ySurface and t > C.MONTE[1] then bas = Vector3.new(bas.X, f.ySurface, bas.Z) end
		else -- la ligne rentre d'un coup
			local u = seg(t, C.ECLAT, C.RENTRE)
			local y = f.noeud and math.min(f.noeud.Y, f.ySurface) or f.ySurface -- (de là où elle tenait le corps)
			bas = Vector3.new(f.axe.X, y + (f.yCiel - y) * in2(u), f.axe.Z)
			op = 1 - u
			for _, g in ipairs(f.boucle) do montrer(g, 0, 1, 1) end
		end
		poserLigne(f, bas, t, op)
	elseif t >= C.RENTRE and unique(f, "rentree", 1) then
		eteindreLigne(f)
		for _, g in ipairs(f.boucle) do montrer(g, 0, 1, 1) end
	end
	if t >= C.FERRAGE and unique(f, "ferrage", 1) then
		if not f.son then B.jouer(O.PSE.CLAC, 0.35 * f.volume, 1.3, 0.6, f.dossier) end
	end
	if t >= C.MONTE[1] and unique(f, "part", 1) and not f.son then B.jouer(O.PSE.WHOOSH, 0.4 * f.volume, 1.15, 0.8, f.dossier) end

	-- LE PLOC --------------------------------------------------------------------------
	if t >= C.ECLAT and unique(f, "ploc", 1) then
		emettre(f.eRond, 1)
		emettre(f.eEclats, math.max(ECLATS * f.lod, 6))
	end
	if f.lod >= 0.7 then -- (deux ronds de plus, serrés derrière le premier)
		if t >= C.ECLAT + 0.05 and unique(f, "ploc2", 1) then emettre(f.eRond, 1) end
		if t >= C.ECLAT + 0.11 and unique(f, "ploc3", 1) then emettre(f.eRond, 1) end
	end

	-- LES GOUTTES : chacune part à l'instant qui la fait finir au bon moment (son repère est posé une image avant) -------------
	for _, q in ipairs(f.emetteurs) do
		local g = q.liste[q.i]
		if g then
			if q.posee ~= g then
				q.posee = g
				q.a.Position = g.depuis - f.origine
			elseif t >= g.debut or t >= C.FIN then
				if g.fin - t > 0.08 then
					q.e.Lifetime = nombre(g.fin - t, g.fin - t)
					emettre(q.e, 1)
				end
				q.i = q.i + 1
			end
		end
	end
	local r = f.ronds[f.iRond]
	if r then
		if f.rondPose ~= r then
			f.rondPose = r
			f.aRond.Position = r.vers - f.origine
		elseif t >= r.fin then
			local vie = math.clamp(C.FIN - 0.02 - t, 0.06, 0.26) -- (le dernier est éteint avant la fin)
			f.ePetit.Lifetime = nombre(vie, vie)
			emettre(f.ePetit, 1)
			f.iRond = f.iRond + 1
		end
	end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
-- la hauteur libre au-dessus d'elle : au centre et tout autour (un bord de toit, un balcon), sans jamais partir DANS un mur
local function plafonds(f, c, portee)
	local mini = O.plafond(f, c, portee)
	for i = 1, ANNEAU, 2 do
		local a = (i - 1) / ANNEAU * TOUR
		local d = Vector3.new(math.cos(a), 0, math.sin(a))
		local l = math.min(1.4, f.autour[i] - math.max((c - f.centre):Dot(d), 0) - 0.15)
		if l > 0.3 then mini = math.min(mini, O.plafond(f, c + d * l, portee)) end
	end
	return mini
end

-- la hauteur du bas de son corps au temps t, pendant la remontée (les gouttes en tombent)
local function hauteurA(f, t)
	if t >= C.MONTE[2] then return f.ySurface - 0.1 end
	return math.min(f.bas + 1.2 + f.monte * seg(t, C.MONTE[1], C.MONTE[2]) ^ f.elan, f.ySurface - 0.1)
end

local function preparer(f, modele)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	local D = f.dossier
	f.pied = Vector3.new(f.centre.X, f.bas, f.centre.Z)
	f.origine = f.centre

	-- la place autour d'elle : en se figeant, en s'ouvrant, en frétillant, rien ne traverse un mur
	local autour = {}
	f.serre = 4
	for i = 1, ANNEAU do
		local a = (i - 1) / ANNEAU * TOUR
		local d = Vector3.new(math.cos(a), 0, math.sin(a))
		autour[i] = 4
		for _, y in ipairs({ f.haut - 1.4, f.bas + 1.2 }) do
			local r = workspace:Raycast(Vector3.new(f.centre.X, y, f.centre.Z), d * 4, f.params)
			if r then autour[i] = math.min(autour[i], r.Distance) end
		end
		f.serre = math.min(f.serre, autour[i])
	end
	f.autour = autour
	f.bascule = BASCULE * math.clamp((O.libreVers(autour, f.away) - 1.6) / 1.4, 0, 1)
	f.axeBascule = HAUT:Cross(f.away).Unit
	-- (la tête déjà contre un plafond : partir en arrière la ferait entrer dedans)
	if f.centre.Y + O.plafond(f, f.centre, 8) - f.haut < 0.6 then f.bascule = f.bascule * 0.25 end

	f.squelette = squelette(f)
	local S = f.squelette
	local r = S.racine
	f.place, f.tendus, f.ampleur, f.chute = 9, 1, 1, CHUTE -- (le temps de la première pose)
	poser(f, C.FERRAGE)
	-- (tuée en glissade, elle est déjà par terre : elle ne s'affaisse pas dans le sol)
	f.chute = CHUTE - math.max(f.bas - 0.1 - etendue(S), 0)
	poser(f, C.FERRAGE)
	local fige = r.w
	local c1 = fige.Position

	-- la place pour ses bras, de chaque côté d'elle et devant : jusqu'où peuvent-ils s'écarter ?
	local epaules = fige.RightVector * Vector3.new(1, 0, 1)
	epaules = epaules.Magnitude > 0.1 and epaules.Unit or f.cote
	local face, devant, cotes = HAUT:Cross(epaules), 9, 9
	for i = 1, ANNEAU do
		if autour[i] < 4 then
			local a = (i - 1) / ANNEAU * TOUR
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			local libre = autour[i] - math.max((c1 - f.centre):Dot(d), 0)
			local c = math.abs(epaules:Dot(d))
			if c > 0.2 then f.place = math.min(f.place, (libre - 0.55 * math.sqrt(math.max(1 - c * c, 0))) / c) end
			if face:Dot(d) > 0.3 then devant = math.min(devant, (libre - 0.6 * c) / face:Dot(d)) end
			local lateral = math.abs(f.cote:Dot(d))
			if lateral > 0.3 then cotes = math.min(cotes, libre / lateral) end
		end
	end
	f.tendus = math.clamp((devant - 1.5) / 1.2, 0, 1)
	f.ampleur = math.clamp((cotes - 1.8) / 1.5, 0.15, 1) -- (dans un couloir, elle frétille moins large)
	if f.serre < 3.4 then -- (vérifié sur la vraie pose : un bras qui touche encore se replie)
		for _ = 1, 4 do
			poser(f, C.FERRAGE)
			local pire = 0
			for _, e in ipairs(S.ordre) do
				if not e.suit then pire = math.max(pire, depasse(f, e)) end
			end
			if pire < 0.05 then break end
			f.place, f.tendus = math.min(f.place, 4.2) - 0.45, f.tendus * 0.6
		end
	end

	-- LA BOUCLE serrée : une ellipse qui entoure la poitrine de près, sous les bras
	local T = r.p.Size
	f.serreA, f.serreB = math.clamp(T.X * 0.65, 0.5, 1.7), math.clamp(T.Z * 0.78, 0.45, 1.5)
	f.boucleLocal = Vector3.new(0, -0.02 * T.Y, 0)
	-- le nœud : le coin de la poitrine tourné vers le tueur, un peu à droite. La ligne passe donc à côté de la tête, devant
	-- l'épaule : on voit toujours qu'elle tient la poitrine
	local dos = -fige.LookVector
	local mieux = -math.huge
	for _, sx in ipairs({ 1, -1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			local v = fige.RightVector * (sx * f.serreA * 0.62) + dos * (sz * f.serreB * 0.785)
			local note = v:Dot(-f.away) + 0.35 * v:Dot(f.cote)
			if note > mieux then mieux, f.noeudCos, f.noeudSin = note, sx * 0.62, sz * 0.785 end
		end
	end
	f.noeudLocal = f.boucleLocal + Vector3.new(f.serreA * f.noeudCos, 0, f.serreB * f.noeudSin)

	-- debout et pendue : droite, penchée du côté opposé au nœud
	local regard = fige.LookVector * Vector3.new(1, 0, 1)
	regard = regard.Magnitude > 0.1 and regard.Unit or f.away
	f.rotFigee = fige.Rotation
	f.rotPlate = CFrame.lookAt(Vector3.zero, regard)
	local versNoeud = f.rotPlate:VectorToWorldSpace(Vector3.new(f.noeudLocal.X, 0, f.noeudLocal.Z))
	f.rotPendue = CFrame.fromAxisAngle(versNoeud:Cross(HAUT).Unit, PENCHE) * f.rotPlate

	-- ouverte, la boucle ne touche aucun mur ; serrée contre un mur, elle se décale un peu vers le tueur
	f.rayon, f.decalBoucle = BOUCLE, Vector3.zero
	local trop = 0
	for i = 1, ANNEAU do
		if autour[i] < 4 then
			local a = (i - 1) / ANNEAU * TOUR
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			local libre = autour[i] - (c1 - f.centre):Dot(d)
			f.rayon = math.min(f.rayon, libre - 0.15)
			local x, z = f.serreA * fige.RightVector:Dot(d), f.serreB * dos:Dot(d)
			local depasse = math.sqrt(x * x + z * z) + 0.1 - libre
			if depasse > trop then
				trop = depasse
				f.decalBoucle = d * -math.min(depasse, 0.35)
			end
		end
	end
	f.rayon = math.max(f.rayon, math.min(f.serreA, 1))
	f.decalBoucle = fige:VectorToObjectSpace(f.decalBoucle) -- (dans le repère de la poitrine)
	f.noeudLocal = f.noeudLocal + f.decalBoucle

	-- LE CIEL : le plafond, la surface de l'eau (1 stud dessous), la hauteur du saut et de la remontée
	local axe = fige * f.noeudLocal
	f.axe, f.yFige = axe, axe.Y
	-- (équité) un mur entre cet écran et elle : rien ne dépasse au-dessus, sinon la ligne montrerait où est le tueur
	local cachee = not O.libre(f, f.cam, f.centre)
	local ciel, hauteur = cachee and 4 or CIEL, cachee and 3 or HAUTEUR
	local portee = CIEL + 6
	local libre = plafonds(f, c1, portee)
	local yPlafond = c1.Y + libre
	local ligne = O.plafond(f, axe, portee)
	f.ouvert = ligne > ciel
	f.yCiel = axe.Y + math.min(ligne - 0.05, ciel)
	f.ySurface = math.min(yPlafond - SURFACE, axe.Y + hauteur)
	-- le sursaut : pendue toute droite, ses pieds quittent le sol de SAUT studs (mesuré sur la vraie pose : elle a pu mourir
	-- accroupie, en glissade...), sans que sa tête touche le plafond
	f.ySaut, f.monte, f.elan = axe.Y, 0, 1
	poser(f, C.RAIDE)
	local bas, haut = etendue(S)
	local saut = f.bas + SAUT - bas
	if haut + saut > yPlafond - 1.5 then -- (un plafond bas : genoux remontés, il lui faut la place de frétiller)
		f.pliee = true
		poser(f, C.RAIDE)
		bas, haut = etendue(S)
		saut = math.max(f.bas + SAUT - bas, SAUT)
	end
	saut = math.max(math.min(saut, yPlafond - 0.8 - haut), -0.5)
	f.ySaut = axe.Y + saut
	haut, bas = haut + saut, bas + saut
	-- la remontée : le haut de sa tête arrive à la surface au moment du « ploc »
	local cible = f.ySurface - 0.25
	if cible < haut + 1 then -- sous un plafond bas : 1 stud, si son frétillement (mesuré) lui en laisse la place
		for _ = 1, 4 do
			local plus = 0
			for i = 1, 9 do
				poser(f, C.MONTE[1] + (C.MONTE[2] - C.MONTE[1]) * i / 10)
				local _, h = etendue(S)
				plus = math.max(plus, h - haut)
			end
			cible = math.min(haut + 1, yPlafond - 0.2 - plus)
			if cible > haut then break end
			f.ampleur = f.ampleur * 0.6
		end
		poser(f, C.RAIDE)
	end
	f.monte = math.max(cible - haut, 0)
	f.elan = 1.8 + 0.7 * seg(f.monte, 6, 25)
	f.sommetMax = yPlafond - 0.1 -- (en secours : ce qui irait plus haut disparaît)
	-- elle commence à s'effacer à FOND studs de l'arrivée
	local u = f.monte > FOND and (1 - FOND / f.monte) ^ (1 / f.elan) or 0
	f.fondu = math.clamp(C.MONTE[1] + (C.MONTE[2] - C.MONTE[1]) * u, C.ECLAT - FONDU[2], C.ECLAT - FONDU[1])
	for _, e in ipairs(S.ordre) do e.rang = math.clamp((haut - e.w.Position.Y) / math.max(haut - bas, 1), 0, 1) end
	f.yLancer = math.clamp(f.yCiel - axe.Y - 0.3, 0.5, 26)

	-- là où la lame du tueur passe (ArenaJeu cale sa coupe sur cet attribut) : au ras de la boucle. Elle ne coupe rien
	pcall(function() modele:SetAttribute("CoupeCouteau", c1 - f.away * 0.6) end)

	-- LES OBJETS : une seule pièce invisible et immobile, tout est accroché à elle
	f.hote = O.hote(CFrame.new(f.origine), nil, D)
	local function attache()
		local a = Instance.new("Attachment")
		a.Parent = f.hote
		return a
	end
	f.aNoeud, f.aOppose, f.aBas, f.aMilieu, f.aCiel, f.aPloc, f.aRond = attache(), attache(), attache(), attache(), attache(), attache(), attache()
	repere(f, f.aCiel, Vector3.new(axe.X, f.yCiel, axe.Z), HAUT, f.away)
	f.aPloc.Position = Vector3.new(axe.X, f.ySurface, axe.Z) - f.origine
	f.ligneBas = beam(f, f.aBas, f.aMilieu, LIGNE, 12)
	f.ligneHaut = beam(f, f.aMilieu, f.aCiel, LIGNE, 1)
	f.boucle = { beam(f, f.aNoeud, f.aOppose, LIGNE, 14), beam(f, f.aOppose, f.aNoeud, LIGNE, 14) }
	if f.lod >= 0.7 then -- (ni bord foncé ni voile quand plusieurs finishers tournent)
		f.halo = beam(f, f.aBas, f.aMilieu, OMBRE, 12)
		f.boucle[3], f.boucle[4] = beam(f, f.aNoeud, f.aOppose, OMBRE, 14), beam(f, f.aOppose, f.aNoeud, OMBRE, 14)
		for _, g in ipairs({ f.halo, f.boucle[3], f.boucle[4] }) do g.b.ZOffset = -0.05 end -- (derrière la ligne)
		f.voile = O.voile(f, EAU, LIGNE)
	end

	-- vues de loin, les gouttes et le rond sont un peu plus grands
	local gros = math.clamp((f.cam - f.centre).Magnitude / 22, 1, 1.8)

	-- la place à la hauteur du rond : il ne dépasse d'aucun mur
	local rP, large = ROND / 2 * math.min(gros, 1.4), 5
	local centreP = Vector3.new(axe.X, f.ySurface, axe.Z)
	for i = 1, ANNEAU, 2 do
		local a = (i - 1) / ANNEAU * TOUR
		local q = workspace:Raycast(centreP, Vector3.new(math.cos(a), 0, math.sin(a)) * 5, f.params)
		if q then large = math.min(large, q.Distance * 0.92 - 0.05) end
	end
	rP = math.max(math.min(rP, large), 0.4)
	-- (il est vu d'en dessous : sa face est tournée vers le bas. L'anneau dessiné fait 0,88 fois la largeur de l'image)
	f.eRond = O.emetteur(f.aPloc, {
		Texture = IMAGES.onde, Color = ColorSequence.new(LIGNE, EAU), LightEmission = 0.35, Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		EmissionDirection = Enum.NormalId.Bottom, Lifetime = nombre(0.42, 0.42), Speed = nombre(0.02, 0.02), Rotation = nombre(0, 360),
		Size = suite(0, 0.5 * rP, 0.35, 1.7 * rP, 1, 2.27 * rP), Transparency = suite(0, 0.4, 0.6, 0.4, 1, 1),
	})
	-- les gouttelettes du ploc : elles s'éteignent avant les murs et avant le sol
	local vMax = math.clamp((large - 0.25) / 0.5, 0.3, 8)
	local chute = f.ySurface - f.bas - 0.6
	for i = 1, ANNEAU, 4 do -- (le haut d'un mur, juste dessous ?)
		local a = (i - 1) / ANNEAU * TOUR
		local q = workspace:Raycast(centreP + Vector3.new(math.cos(a), 0, math.sin(a)) * math.max(large * 0.8, 0.3), HAUT * -10, f.params)
		if q then chute = math.min(chute, q.Distance - 0.3) end
	end
	chute = math.max(chute, 0.3)
	local vie = math.clamp((math.sqrt(vMax * vMax + 56 * chute) - vMax) / 28, 0.12, 0.55)
	local goutte = {
		Texture = IMAGES.lueur, Color = ColorSequence.new(EAU), LightEmission = 0.4, EmissionDirection = Enum.NormalId.Bottom,
		Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NumberSequence.new(0.9),
	}
	local function gouttes(parent, props)
		local p = table.clone(goutte)
		for cle, v in pairs(props) do p[cle] = v end
		return O.emetteur(parent, p)
	end
	f.eEclats = gouttes(f.aPloc, {
		Lifetime = nombre(vie * 0.55, vie), Speed = nombre(vMax * 0.35, vMax), SpreadAngle = Vector2.new(82, 82), Drag = 1, Acceleration = Vector3.new(0, -28, 0),
		Size = suite(0, 0.75 * gros, 0.7, 0.6 * gros, 1, 0.2 * gros), Transparency = suite(0, 0.4, 0.75, 0.4, 1, 1),
	})
	local kPetit = math.clamp(f.serre - 0.9, 0.5, 1)
	f.ePetit = O.emetteur(f.aRond, { -- (vu de dessus : sa face est tournée vers le haut)
		Texture = IMAGES.onde, Color = ColorSequence.new(EAU), LightEmission = 0.35, Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		EmissionDirection = Enum.NormalId.Top, Lifetime = nombre(0.26, 0.26), Speed = nombre(0.02, 0.02), Rotation = nombre(0, 360),
		Size = suite(0, 0.25, 1, 1.3 * kPetit), Transparency = suite(0, 0.4, 0.5, 0.55, 1, 1),
	})

	-- LES GOUTTES : d'où et quand part chacune, pour finir à sa hauteur et à son instant (elles tombent du corps qui monte, ou de
	-- la surface s'il est trop tard)
	f.emetteurs, f.ronds, f.iRond = {}, {}, 1
	for i = 1, 2 do
		local a = attache()
		f.emetteurs[i] = {
			a = a, i = 1, liste = {},
			e = gouttes(a, {
				Lifetime = nombre(0.4, 0.4), Speed = nombre(0.5, 0.5), SpreadAngle = Vector2.new(0, 0), Acceleration = Vector3.new(0, -PESANTEUR, 0),
				Size = suite(0, 0.4 * gros, 0.25, 0.75 * gros, 0.85, 0.66 * gros, 1, 0.2 * gros), Transparency = suite(0, 0.4, 0.85, 0.4, 1, 1),
			}),
		}
	end
	local prevues = {}
	local cote = math.clamp(f.serre - 0.5, 0.2, 1)
	for i = 1, math.max(math.floor(#GOUTTES * f.lod + 0.5), 4) do
		local g = GOUTTES[i]
		local bas = f.bas + g.y
		if bas > f.ySurface - 0.9 then bas = f.ySurface - 0.9 - 0.12 * i end
		if bas > f.bas + 0.7 then
			local t0, t1 = C.MONTE[1], g.fin
			for _ = 1, 14 do
				local tm = (t0 + t1) / 2
				local vol = g.fin - tm
				if hauteurA(f, tm) - bas > 0.5 * vol + PESANTEUR / 2 * vol * vol then t1 = tm else t0 = tm end
			end
			local plat = f.centre + (f.cote * g.x - f.away * g.z) * cote
			table.insert(prevues, {
				debut = t1, fin = g.fin, rond = g.rond,
				depuis = Vector3.new(plat.X, hauteurA(f, t1), plat.Z), vers = Vector3.new(plat.X, bas, plat.Z),
			})
		end
	end
	for _, g in ipairs(prevues) do
		if g.rond then table.insert(f.ronds, g) end
	end
	table.sort(prevues, function(a, b) return a.debut < b.debut end)
	for i, g in ipairs(prevues) do table.insert(f.emetteurs[(i - 1) % 2 + 1].liste, g) end
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherBigCatch", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, err = pcall(preparer, f, modele)
	if not ok then -- (rien ne reste derrière ; Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		error(err, 0)
	end
	jouerSon(f, 0)
	return f
end

return M
