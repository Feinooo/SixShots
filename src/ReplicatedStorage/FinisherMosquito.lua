--[[
	SIX SHOTS — FINISHERS DU « MOSQUITO » (2026-12-23). ModuleScript « FinisherMosquito » dans ReplicatedStorage, lancé par
	Finishers via SkinsPremium. Objets : ReplicatedStorage.MosquitoEffets (blender/moustique/effets) ; moments :
	docs/moustique/DIRECTION_ARTISTIQUE.md §8, les sons sont calés dessus (docs/moustique/CONTRAT_SONS.md).
	  NORMAL « LAST BITE » (2,60 s) : une douzaine de moustiques de lumière se posent un à un sur la victime, elle devient une
	    silhouette laquée noire aux nervures de lumière ; ils boivent, la lumière se ramasse dans sa poitrine, bat deux fois,
	    et elle éclate en une nuée.
	  À 5 KILLS ET PLUS « THE QUEEN » (3,80 s) : l'essaim forme la Reine, un moustique géant ; ses six pattes se posent autour
	    de la victime, elle boit trois gorgées de lumière, un temps de silence, un seul battement d'ailes, tout éclate.
	Du sérum lumineux, jamais de sang. Tout est local, sans collision, borné par les murs et le plafond, et disparaît à la fin.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, cloche, pic = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic
local nombre, suite, hasard, emettre, regler = O.nombre, O.suite, O.hasard, O.emettre, O.regler

local SON = { normal = "rbxassetid://124468432554894", special = "rbxassetid://139843304260597" } -- MQ_Finisher, MQ_Finisher_Special
local B = O.banque("MosquitoFinisher", SON, {}, {})

M.SERIE_SPECIAL = 5
local NORMAL = {
	FIN = 2.60, SON = "normal", ECLAT = 1.65, BOIT = 0.90, COEURS = { 1.15, 1.40 },
	TACS = { 0.180, 0.338, 0.423, 0.493, 0.554, 0.609, 0.661, 0.709, 0.755, 0.798, 0.840, 0.880 },
}
local SPECIAL = {
	special = true,
	FIN = 3.80, SON = "special", ECLAT = 2.55, FORME = 0.55, PATTES = { 0.60, 0.70, 0.80, 0.90, 1.00, 1.10 }, AIGUILLE = 1.25,
	GORGEES = { 1.40, 1.75, 2.10 }, SILENCE = 2.40, ENVOL = 14,
}
M.NORMAL, M.SPECIAL = NORMAL, SPECIAL

-- le sérum et ses teintes (chaque couleur à 10 Robux a les siennes : voir CouleursSkins)
local ETEINT = Color3.fromRGB(70, 8, 20)
local ALLUME = Color3.fromRGB(255, 34, 58)
local PLEIN = Color3.fromRGB(255, 96, 92)
local VIOLET = Color3.fromRGB(92, 44, 255) -- (le néon du jeu pousse le rouge : 150, 70, 255 virait au rose)
local ROUGE = Color3.fromRGB(255, 48, 72)
local CLAIR = Color3.fromRGB(255, 214, 206)
local LAQUE = Color3.fromRGB(9, 8, 12)
local VERRE = Color3.fromRGB(116, 108, 128)
local BLANC = Color3.new(1, 1, 1)
local HAUT = Vector3.yAxis
local TAILLE = 0.92 -- longueur d'un moustique (studs)
local VARIANTE = script:GetAttribute("Variante")

function M.estSpecial(serie) return (tonumber(serie) or 0) >= M.SERIE_SPECIAL end
function M.eclat(serie) return M.estSpecial(serie) and SPECIAL.ECLAT or NORMAL.ECLAT end

-- objets d'effets (lus une seule fois) ; pour une couleur, les pièces rouges viennent de MosquitoEffetsNeutres
local gab, rep
local function charger()
	if not gab then
		gab, rep = O.gabarits(ReplicatedStorage:FindFirstChild("MosquitoEffets"))
		local neutres = gab and VARIANTE and O.gabarits(ReplicatedStorage:FindFirstChild("MosquitoEffetsNeutres"))
		for nom, g in pairs(neutres or {}) do gab[nom] = g end
	end
	return gab
end
local TEINTE_CORPS = VARIANTE and ALLUME or BLANC
local TEINTE_AILES = VARIANTE and CLAIR or BLANC
task.spawn(function()
	if ReplicatedStorage:WaitForChild("MosquitoEffets", 20) then
		task.wait(1)
		pcall(charger)
		pcall(O.precharger, ReplicatedStorage.MosquitoEffets, require(ReplicatedStorage.AnimsMosquito).IMAGES)
	end
end)

---------------------------------------------------------------------------
-- UN MOUSTIQUE DE LUMIÈRE : corps + 2 ailes (en vol), ou une seule pièce (posé)
---------------------------------------------------------------------------
local TR = { vol = 0.0, aile = 0.35, pose = 0.0 }
local function creerMoustique(f, k)
	local N = Enum.Material.Neon
	return {
		k = k,
		vol = O.cloner(gab, "Moustique", f.dossier, { Transparency = 1, Material = N, Color = TEINTE_CORPS }),
		aG = O.cloner(gab, "Moustique_Aile_G", f.dossier, { Transparency = 1, Material = N, Color = TEINTE_AILES }),
		aD = O.cloner(gab, "Moustique_Aile_D", f.dossier, { Transparency = 1, Material = N, Color = TEINTE_AILES }),
		pose = O.cloner(gab, "Moustique_Pose", f.dossier, { Transparency = 1, Material = N, Color = TEINTE_CORPS }),
	}
end
-- etat : nil = caché, "vol" ou "pose" ; tr = effacement (0..1)
local function placer(f, m, etat, cf, t, tr)
	tr = tr or 0
	if cf then tr = math.max(tr, 0.9 * (1 - seg((cf.Position - f.cam).Magnitude, 1.6, 4.5))) end -- (jamais devant les yeux)
	if etat == "vol" then
		local b = 0.35 + 0.60 * math.sin(t * 95 + m.k * 40)
		O.pose(f, m.vol, cf, m.k)
		O.pose(f, m.aG, cf * CFrame.Angles(0, 0, -b), m.k)
		O.pose(f, m.aD, cf * CFrame.Angles(0, 0, b), m.k)
		O.voir(m.vol, tr)
		O.voir(m.aG, 1 - (1 - TR.aile) * (1 - tr))
		O.voir(m.aD, 1 - (1 - TR.aile) * (1 - tr))
		O.voir(m.pose, 1)
	else
		O.voir(m.vol, 1)
		O.voir(m.aG, 1)
		O.voir(m.aD, 1)
		if etat == "pose" then
			O.pose(f, m.pose, cf, m.k)
			O.voir(m.pose, tr)
		else
			O.voir(m.pose, 1)
		end
	end
end
local function regarder(p, v, roulis)
	if v.Magnitude < 1e-4 then return CFrame.new(p) end
	local h = math.abs(v.Unit.Y) > 0.98 and Vector3.xAxis or HAUT
	return CFrame.lookAt(p, p + v, h) * CFrame.Angles(0, 0, roulis or 0)
end

---------------------------------------------------------------------------
-- LAST BITE
---------------------------------------------------------------------------
-- où ils se posent, dans l'ordre : surtout le buste et la tête, un peu les bras, presque pas les jambes
local PLACES = { "UpperTorso", "LeftUpperArm", "Head", "RightUpperArm", "LowerTorso", "UpperTorso", "LeftLowerArm", "RightUpperLeg", "UpperTorso", "RightLowerArm",
	"Head", "LeftUpperLeg" }
local PLACES_R6 = { UpperTorso = "Torso", LowerTorso = "Torso", LeftUpperArm = "Left Arm", RightUpperArm = "Right Arm", LeftLowerArm = "Left Arm", RightLowerArm = "Right Arm",
	LeftUpperLeg = "Left Leg", RightUpperLeg = "Right Leg" }
-- un point de la peau : un membre, une de ses faces tournée vers `d`, le moustique debout dessus
local function pointDePeau(f, i)
	local liste = f.corps.membres
	local voulu = PLACES[(i - 1) % #PLACES + 1]
	local m
	for _, x in ipairs(liste) do
		if x.p.Name == voulu or x.p.Name == PLACES_R6[voulu] then m = x break end
	end
	m = m or liste[(i * 7) % #liste + 1]
	local a = hasard(-1.25, 1.25)
	local vers = CFrame.fromAxisAngle(HAUT, a) * -f.away -- (surtout du côté du tueur : c'est lui qui regarde)
	local loc = m.cf0.Rotation:Inverse() * vers
	local T = m.p.Size / 2
	local n, p
	if math.abs(loc.X) * T.Z > math.abs(loc.Z) * T.X then
		n = Vector3.new(math.sign(loc.X), 0, 0)
		p = Vector3.new(n.X * T.X, hasard(-0.6, 0.6) * T.Y, hasard(-0.4, 0.4) * T.Z)
	else
		n = Vector3.new(0, 0, loc.Z >= 0 and 1 or -1)
		p = Vector3.new(hasard(-0.4, 0.4) * T.X, hasard(-0.6, 0.6) * T.Y, n.Z * T.Z)
	end
	local pos, nor = m.cf0 * p, m.cf0.Rotation * n
	local devant = (HAUT - nor * HAUT:Dot(nor))
	devant = devant.Magnitude > 0.05 and devant.Unit or Vector3.xAxis
	devant = CFrame.fromAxisAngle(nor, hasard(-2.2, 2.2)) * devant
	return pos, nor, devant
end
-- place (monde) du corps à l'instant t : figé, à peine soulevé, serré juste avant l'éclat
local function mouvement(f, t)
	local C = f.C
	local choc = out3(seg(t, 0, 0.12))
	local leve = 0.45 * doux(seg(t, 0.25, C.ECLAT - 0.2)) * (f.place and 1 or 0)
	return CFrame.new(f.away * 0.25 * choc + HAUT * leve) * CFrame.fromAxisAngle(f.cote, -0.10 * choc - 0.10 * doux(seg(t, 0.9, 1.6)))
end
local function dessinerNormal(f, t)
	local C = f.C
	f.cam = workspace.CurrentCamera.CFrame.Position
	local D = CFrame.new(f.centre) * mouvement(f, t) * CFrame.new(-f.centre)
	local eclate = t >= C.ECLAT

	-- le corps devient une silhouette laquée
	if not eclate then
		for _, m in ipairs(f.corps.membres) do
			if m.p.Parent then
				table.insert(f.bulkP, m.p)
				table.insert(f.bulkC, D * m.cf0)
			end
		end
		if f.voile then
			f.voile.FillTransparency = 1 - 0.97 * doux(seg(t, 0.02, 0.62))
			f.voile.OutlineTransparency = 1 - 0.85 * out3(seg(t, 0, 0.12)) * (1 - seg(t, 0.2, 0.6)) -- (parti avant les poses : il cernerait chaque patte)
		end
	elseif O.unique(f, "cache", 1) then
		O.cacherCorps(f.modele)
		if f.voile then f.voile:Destroy() f.voile = nil end
	end

	-- une onde grenat à chaque pose ; puis la lumière remonte vers la poitrine
	local onde = 0
	for _, m in ipairs(f.essaim) do onde = math.max(onde, pic(t - m.tac, 0.02, 0.16)) end
	local bois = doux(seg(t, C.BOIT, C.ECLAT - 0.1))
	local bat = 0
	for _, c in ipairs(C.COEURS) do bat = math.max(bat, pic(t - c, 0.04, 0.22)) end
	if f.nerf then
		local vue = seg(t, 0.14, 0.85)
		if eclate or vue <= 0 then
			O.voir(f.nerf, 1)
		else
			local s = 1 - 0.50 * bois -- (la profondeur ne bouge pas : plus minces que le corps, elles y disparaîtraient)
			local G = f.nerf.g
			f.nerf.p.Size = Vector3.new(G.taille.X * f.gabarit.X * s, G.taille.Y * f.gabarit.Y * (0.25 + 0.75 * out3(vue)) * s, G.taille.Z * f.gabarit.Z)
			table.insert(f.bulkP, f.nerf.p)
			table.insert(f.bulkC, D * f.baseNerf * CFrame.new(0, 0.10 * f.gabarit.Y * bois, 0))
			f.nerf.p.Color = ETEINT:Lerp(ALLUME, math.clamp(0.45 + 0.55 * vue, 0, 1)):Lerp(PLEIN, math.clamp(onde + 0.5 * bois, 0, 1))
			O.voir(f.nerf, math.max(1 - vue * 1.4, 0, 0.9 * seg(t, C.ECLAT - 0.25, C.ECLAT - 0.05)))
		end
	end
	-- la perle de lumière dans la poitrine
	local coeur = (D * f.baseNerf).Position + -f.away * (f.gabarit.Z * 0.5 + 0.1) + HAUT * 0.10 * f.gabarit.Y
	f.hCoeur.CFrame = CFrame.new(coeur)
	if f.perle then
		local tr = eclate and seg(t, C.ECLAT, C.ECLAT + 0.12) or 1 - doux(seg(t, C.BOIT - 0.05, C.BOIT + 0.15))
		local k = (0.35 + 0.65 * bois + 0.55 * bat) * (eclate and 1 + 1.6 * out3(seg(t, C.ECLAT, C.ECLAT + 0.12)) or 1 - 0.35 * seg(t, 1.55, C.ECLAT))
		f.perle.Size = Vector3.one * 0.62 * k
		f.perle.Transparency = tr
		f.perle.Color = ALLUME:Lerp(PLEIN, bat)
		table.insert(f.bulkP, f.perle)
		table.insert(f.bulkC, CFrame.new(coeur))
	end

	-- l'essaim : spirale, pose, boisson, envol
	for i, m in ipairs(f.essaim) do
		if t < m.debut then
			placer(f, m, nil)
		elseif not eclate then
			local but = D * m.but
			if t >= m.tac then
				local tremble = 0.03 * math.sin(t * 34 + i) * seg(t, C.BOIT, C.BOIT + 0.1)
				placer(f, m, "pose", but * CFrame.new(0, tremble, 0), t, 0)
			else
				local function chemin(x)
					local u = seg(x, m.debut, m.tac)
					local r = m.r * (1 - u) ^ 1.25
					local a = m.a + 3.4 * m.sens * u
					return but.Position + Vector3.new(math.cos(a) * r, m.h * (1 - u) ^ 1.5, math.sin(a) * r) + (but.UpVector * 0.5 * math.sin(math.pi * u) * (1 - u))
				end
				local p = chemin(t)
				local cf = regarder(p, chemin(t + 0.02) - p, m.sens * 0.5)
				placer(f, m, "vol", cf:Lerp(but, doux(seg(t, m.tac - 0.10, m.tac))), t, 1 - seg(t, m.debut, m.debut + 0.10))
			end
		else
			local x = t - C.ECLAT
			local p0 = (f.dernier * m.but).Position
			local function vol(y)
				local k = (1 - math.exp(-2.4 * y)) / 2.4
				return p0 + m.dir * (m.v * k) + HAUT * (m.vh * k + 0.8 * y) + Vector3.new(0.25 * math.sin(y * 9 + i), 0.2 * math.sin(y * 11 + i * 2), 0.25 * math.cos(y * 8 + i)) * math.min(y * 3, 1)
			end
			placer(f, m, x < m.vie and "vol" or nil, regarder(vol(x), vol(x + 0.02) - vol(x), m.sens * 0.3), t, seg(x, m.vie - 0.35, m.vie))
		end
	end
	if not eclate then f.dernier = D end

	-- lumière et particules
	f.lum.Brightness = 0.5 * seg(t, 0.1, 0.6) + 0.7 * bat + 0.35 * onde + (eclate and 0.9 * pic(t - C.ECLAT, 0.03, 0.40) - 0.5 * seg(t, C.ECLAT, C.ECLAT + 0.6) or 0)
	if O.unique(f, "piqure", 1) then
		emettre(f.piqure, 1)
		emettre(f.eclats, 5)
	end
	if eclate and O.unique(f, "eclat", 1) then
		emettre(f.nuee, 18 * f.lod)
		emettre(f.eclats2, 12 * f.lod)
		emettre(f.onde, 1)
		emettre(f.halo, 1)
	end
end

---------------------------------------------------------------------------
-- THE QUEEN : la pose vient de blender/moustique/effets/fiche.json (« pose_conseillee »), en studs autour de la victime
---------------------------------------------------------------------------
local K = 8.125
local LACET, TANGAGE, RELEVE, INCIDENCE, TROMPE = math.rad(28), math.rad(18), math.rad(28), math.rad(34), math.rad(33.5)
local function b(x, y, z) return Vector3.new(-x, z, y) end -- (Blender -> Roblox)
local JAMBES = {
	{ b(3.3, -0.8, 10.4), b(3.3, -2.5, 3.5), b(2.75, -2.2, 0) }, { b(4.1, 2.5, 11.0), b(4.0, 1.2, 3.7), b(3.3, 0.5, 0) },
	{ b(3.3, 5.8, 10.8), b(3.4, 4.9, 3.5), b(2.8, 3.7, 0) }, { b(-3.3, -0.8, 10.4), b(-3.3, -2.5, 3.5), b(-2.75, -2.2, 0) },
	{ b(-4.1, 2.5, 11.0), b(-4.0, 1.2, 3.7), b(-3.3, 0.5, 0) }, { b(-3.3, 5.8, 10.8), b(-3.4, 4.9, 3.5), b(-2.8, 3.7, 0) },
}
local FIXES = { "Reine_Corps", "Lueur_Yeux", "Reine_Abdomen_1", "Reine_Abdomen_2", "Reine_Abdomen_3", "Reine_Abdomen_4",
	"Lueur_Abdomen_1", "Lueur_Abdomen_2", "Lueur_Abdomen_3", "Lueur_Abdomen_4" }
-- une pièce qui part de son origine vers le bas, de a vers c (échelle uniforme = longueur)
local function tige(f, e, a, c, tr)
	local d = a - c
	local L = math.max(d.Magnitude, 0.01)
	local h = d / L
	local cote = f.V.RightVector
	cote = (cote - h * cote:Dot(h))
	cote = cote.Magnitude > 0.05 and cote.Unit or Vector3.zAxis
	O.pose(f, e, CFrame.fromMatrix(a, cote, h), L)
	O.voir(e, tr)
end
local function creerReine(f)
	local S = Enum.Material.SmoothPlastic
	local N = Enum.Material.Neon
	local r = { fixes = {}, pattes = {} }
	for _, nom in ipairs(FIXES) do
		local lueur = string.sub(nom, 1, 6) == "Lueur_"
		r.fixes[nom] = O.cloner(gab, nom, f.dossier, { Transparency = 1, Material = lueur and N or S, Color = lueur and (nom == "Lueur_Yeux" and ALLUME or ETEINT) or BLANC,
			Reflectance = lueur and 0 or 0.06 })
	end
	r.trompe = O.cloner(gab, "Reine_Trompe", f.dossier, { Transparency = 1, Material = S })
	for _, c in ipairs({ "G", "D" }) do
		r["m" .. c] = O.cloner(gab, "Reine_Membrane_" .. c, f.dossier, { Transparency = 1, Material = S, Color = VARIANTE and CLAIR or BLANC })
		r["n" .. c] = O.cloner(gab, "Reine_Nervure_" .. c, f.dossier, { Transparency = 1, Material = N, Color = VARIANTE and ALLUME or BLANC })
	end
	for i = 1, 6 do
		r.pattes[i] = {
			O.cloner(gab, "Reine_Cuisse", f.dossier, { Transparency = 1, Material = S }), O.cloner(gab, "Reine_Tibia", f.dossier, { Transparency = 1, Material = S }),
			O.cloner(gab, "Reine_Tarse", f.dossier, { Transparency = 1, Material = S }),
		}
	end
	r.aiguille = O.cloner(gab, "Lueur_Aiguille", f.dossier, { Transparency = 1, Material = N, Color = PLEIN })
	r.perle = O.cloner(gab, "Perle", f.dossier, { Transparency = 1, Material = N, Color = PLEIN })
	return r
end
local function dessinerReine(f, t)
	local C, r, e = f.C, f.reine, f.ech
	f.cam = workspace.CurrentCamera.CFrame.Position
	local k = K * e
	local forme = doux(seg(t, 0.22, C.FORME + 0.05))
	local apres = seg(t, C.ECLAT + 0.03, C.ECLAT + 0.22)
	local fige = seg(t, C.SILENCE, C.SILENCE + 0.05)
	local gorgee, nb = 0, 0
	for _, g in ipairs(C.GORGEES) do
		gorgee = math.max(gorgee, pic(t - g, 0.08, 0.24))
		nb += doux(seg(t, g + 0.02, g + 0.26))
	end
	-- elle descend en se formant, respire, plonge un peu à chaque gorgée, se fige, se cabre au battement
	local souffle = 0.10 * math.sin(t * 3.1) * (1 - fige)
	local corps = f.V * CFrame.new(0, (9.9 + 1.6 * (1 - out3(seg(t, 0.1, C.FORME + 0.05))) + souffle - 0.28 * gorgee) * e, 2.5 * e)
		* CFrame.Angles(TANGAGE + 0.05 * gorgee + 0.10 * seg(t, C.SILENCE, C.ECLAT), 0, 0)
	local function fondu(p, de) -- transparence d'une pièce : formation, éclat, et jamais devant les yeux
		return math.max(1 - (1 - (de or 0)) * forme * (1 - apres), 0.92 * (1 - seg((p - f.cam).Magnitude, 2.5, 7)))
	end
	local trC = fondu(corps.Position, 0.04)
	for nom, x in pairs(r.fixes) do
		O.pose(f, x, corps, k)
		O.voir(x, trC)
	end
	-- l'abdomen se remplit : grenat, puis violet à la dernière gorgée
	for i = 1, 4 do
		local plein = math.clamp(nb * 1.5 - (i - 1) * 0.9, 0, 1)
		r.fixes["Lueur_Abdomen_" .. i].p.Color = ETEINT:Lerp(ALLUME, plein):Lerp(PLEIN, 0.6 * gorgee * plein):Lerp(VIOLET, seg(t, C.GORGEES[3] + 0.05 * i, C.GORGEES[3] + 0.24 + 0.05 * i))
	end
	r.fixes.Lueur_Yeux.p.Color = ETEINT:Lerp(ALLUME, seg(t, 0.4, 0.8)):Lerp(PLEIN, gorgee)
	-- la trompe, puis l'aiguille de lumière jusqu'à la victime
	local pT = rep.Trompe * k
	local cfT = corps * CFrame.new(pT) * CFrame.Angles(-TROMPE * doux(seg(t, 0.95, C.AIGUILLE)), 0, 0) * CFrame.new(-pT)
	O.pose(f, r.trompe, cfT, k)
	O.voir(r.trompe, trC)
	local bout = cfT * (rep.Trompe_Pointe * k)
	local tete = f.V.Position + HAUT * (f.hTete + 0.45 * doux(seg(t, 1.05, 1.40)))
	local pique = out3(seg(t, C.AIGUILLE - 0.06, C.AIGUILLE)) * (1 - seg(t, C.SILENCE, C.SILENCE + 0.06))
	if pique > 0.01 then
		tige(f, r.aiguille, bout, bout:Lerp(tete, pique), math.max(0.05, 0.9 * (1 - seg((tete - f.cam).Magnitude, 2, 5))))
	else
		O.voir(r.aiguille, 1)
	end
	-- la gorgée remonte
	local uP
	for _, g in ipairs(C.GORGEES) do if t >= g - 0.06 and t < g + 0.24 then uP = (t - g + 0.06) / 0.30 end end
	if uP then
		O.pose(f, r.perle, regarder(tete:Lerp(cfT * pT, uP), cfT * pT - tete), 1.5 * e)
		O.voir(r.perle, 0.1 + 0.9 * math.max(1 - seg(uP, 0, 0.12), seg(uP, 0.85, 1)))
	else
		O.voir(r.perle, 1)
	end
	-- les ailes : elles vibrent en se formant, se lèvent dans le silence, UN battement
	local leve = seg(t, C.SILENCE, C.ECLAT)
	local coup = out3(seg(t, C.ECLAT, C.ECLAT + 0.07))
	local vib = 0.13 * math.sin(t * 92) * (1 - seg(t, 0.5, 0.75)) + 0.05 * math.sin(t * 60) * gorgee
	for _, c in ipairs({ { "G", -1 }, { "D", 1 } }) do
		local piv = rep["AileReine_" .. c[1]] * k
		local haut = f.aile[c[1]]
		local a = haut + (math.rad(74) - haut) * out3(leve)
		a += (math.rad(-6) - a) * coup * (f.serre and 0 or 1)
		local cf = corps * CFrame.new(piv) * CFrame.Angles(0, 0, c[2] * (a + vib)) * CFrame.Angles(INCIDENCE * (1 - 0.7 * coup), 0, 0) * CFrame.new(-piv)
		local milieu = cf * (piv + Vector3.new(c[2] * 0.36 * k, 0, 0))
		O.pose(f, r["m" .. c[1]], cf, k)
		O.pose(f, r["n" .. c[1]], cf, k)
		O.voir(r["m" .. c[1]], fondu(milieu, 0.50))
		O.voir(r["n" .. c[1]], fondu(milieu, 0.05))
	end
	-- les six pattes se posent une à une
	for i, j in ipairs(f.jambes) do
		local tac = C.PATTES[j.ordre]
		local u = seg(t, tac - 0.24, tac)
		local pose = in2(u)
		local tr = fondu(j.cheville, u <= 0 and 1 or 0.04)
		local att = corps * (rep["Patte_" .. i] * k)
		local genou = att:Lerp(j.genou, 0.35 + 0.65 * pose) + HAUT * 1.4 * e * (1 - pose)
		local cheville = genou:Lerp(j.cheville, pose) + (j.dehors * 1.6 * e + HAUT * 1.0 * e) * (1 - pose) * u
		local pied = cheville:Lerp(j.pied, 0.25 + 0.75 * pose)
		tige(f, r.pattes[i][1], att, genou, tr)
		tige(f, r.pattes[i][2], genou, cheville, tr)
		tige(f, r.pattes[i][3], cheville, pied, tr)
		if t >= tac and O.unique(f, "tac" .. i, 1) then
			f.hPied.CFrame = CFrame.new(j.pied + HAUT * 0.15)
			emettre(f.pas, 3)
		end
	end

	-- LA VICTIME : happée, soulevée, elle pâlit en verre fumé
	if t < C.ECLAT then
		local choc = out3(seg(t, 0, 0.12))
		local tombe = in2(seg(t, 0, 0.36)) * math.max(0, f.bas - f.ySol)
		local glisse = (f.pied - Vector3.new(f.centre.X, f.pied.Y, f.centre.Z)) * doux(seg(t, 0.05, 0.6))
		O.bougerCorps(f, CFrame.new(glisse + f.away * 0.2 * choc * (1 - seg(t, 0.2, 0.6)) + HAUT * (0.45 * doux(seg(t, 1.05, 1.40)) + 0.05 * gorgee - tombe))
			* CFrame.fromAxisAngle(f.cote, -0.14 * choc * (1 - doux(seg(t, 0.4, 1.0)))))
		if f.voile then
			local pale = doux(seg(t, C.GORGEES[1], C.GORGEES[3] + 0.2))
			f.voile.FillColor = LAQUE:Lerp(VERRE, pale)
			f.voile.FillTransparency = 1 - 0.80 * doux(seg(t, 0.05, 0.8)) + 0.18 * pale
			f.voile.OutlineTransparency = 1 - 0.7 * math.max(out3(seg(t, 0, 0.12)) * (1 - seg(t, 0.3, 0.9)), gorgee)
		end
		for _, m in ipairs(f.corps.membres) do
			local x = m.t0 + (0.45 - m.t0) * doux(seg(t, C.GORGEES[1], C.GORGEES[3] + 0.2))
			if math.abs(m.p.Transparency - x) > 0.02 then m.p.Transparency = x end
		end
	elseif O.unique(f, "cache", 1) then
		O.cacherCorps(f.modele)
		if f.voile then f.voile:Destroy() f.voile = nil end
	end

	-- la nuée de l'éclat
	for i, m in ipairs(f.essaim) do
		local x = t - C.ECLAT - m.retard
		if x <= 0 or x >= m.vie then
			placer(f, m, nil)
		else
			local function vol(y)
				local z = (1 - math.exp(-2.0 * y)) / 2.0
				return m.p0 + m.dir * (m.v * z) + HAUT * (m.vh * z + 0.7 * y) + Vector3.new(0.3 * math.sin(y * 9 + i), 0.25 * math.sin(y * 11 + i * 2), 0.3 * math.cos(y * 8 + i)) * math.min(y * 3, 1)
			end
			placer(f, m, "vol", regarder(vol(x), vol(x + 0.02) - vol(x), m.sens * 0.3), t, math.max(1 - seg(x, 0, 0.06), seg(x, m.vie - 0.4, m.vie)))
		end
	end

	-- lumière et particules
	f.lum.Brightness = 0.6 * forme * (1 - fige) + 0.8 * gorgee + (t >= C.ECLAT and 1.1 * pic(t - C.ECLAT, 0.03, 0.55) or 0)
	regler(f.vers, t < C.FORME - 0.15 and 70 * f.lod or 0)
	if O.unique(f, "piqure", 1) then
		emettre(f.piqure, 1)
		emettre(f.eclats, 5)
	end
	if t >= C.ECLAT and O.unique(f, "eclat", 1) then
		emettre(f.nuee, 20 * f.lod)
		emettre(f.nuee2, 16 * f.lod)
		emettre(f.eclats2, 16 * f.lod)
		emettre(f.onde, 1)
		emettre(f.ondeSol, 1)
		emettre(f.halo, 1)
	end
end

local function maj(f, t, dt) O.image(f, f.dessin, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local C = M.estSpecial(serie) and SPECIAL or NORMAL
	local f = O.finisher(C.special and "FinisherMosquitoSpecial" or "FinisherMosquito", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	local D = f.dossier
	local IMG = require(ReplicatedStorage.AnimsMosquito).IMAGES

	local pied = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
	local plafond = O.plafond(f, f.centre, 20) + (f.centre.Y - f.ySol)
	f.creux = O.creux(f, pied)
	if C.special and plafond < 8 then
		-- la Reine ne tient pas sous un plafond aussi bas : l'essaim suffit
		C = NORMAL
		f.C, f.fin = C, C.FIN
	end
	local coeur = f.centre
	local rayon

	if C.special then
		local c, R, libre = O.placerCercle(f, pied, 6.7, 2.5)
		f.pied = c
		rayon = R
		-- (tueur tout près : plus petite, sinon sa tête monte derrière le tableau des scores)
		local loin = typeof(posTueur) == "Vector3" and ((posTueur - c) * Vector3.new(1, 0, 1)).Magnitude or 20
		f.ech = math.clamp(math.min(plafond / 13.4, (R + 2.2) / 6.7, loin / 17), 0.6, 1) * (1 + 0.012 * f.plus)
		f.hTete = math.min(f.haut - f.bas - 0.15, 7.6 * f.ech)
		-- elle se présente de trois quarts, du côté où ses ailes ont le plus de place
		local meilleur, note = LACET, -1
		for _, a in ipairs({ LACET, -LACET, LACET + 0.6, -LACET - 0.6 }) do
			local V = CFrame.lookAt(c, c - f.away) * CFrame.Angles(0, a, 0)
			local n = math.min(O.libreVers(libre, V.RightVector), O.libreVers(libre, -V.RightVector), 6) - 0.4 * math.abs(a)
			if n > note + 0.3 then meilleur, note = a, n end
		end
		f.V = CFrame.lookAt(c, c - f.away) * CFrame.Angles(0, meilleur, 0)
		-- ailes et pattes : ce qui dépasserait dans un mur se redresse ou se replie
		f.aile = {}
		for nom, d in pairs({ G = -f.V.RightVector, D = f.V.RightVector }) do
			local place = O.libreVers(libre, d) - 0.3
			local besoin = 0.8 * K * f.ech
			f.aile[nom] = math.max(RELEVE, math.acos(math.clamp(place / besoin, 0.2, 1)))
			if place < besoin * 0.9 then f.serre = true end
		end
		f.jambes = {}
		-- (chaque pose alterne les côtés : avant gauche, arrière droite...)
		local ORDRE = { 1, 4, 5, 2, 3, 6 }
		for i, j in ipairs(JAMBES) do
			local function point(p)
				local q = f.V * (p * f.ech)
				local d = (q - c) * Vector3.new(1, 0, 1)
				local L = d.Magnitude
				local maxi = math.max(O.libreVers(libre, d) - 0.25, 0.8)
				if L > maxi then q = Vector3.new(c.X, q.Y, c.Z) + d / L * maxi end
				return q
			end
			local pj = { genou = point(j[1]), cheville = point(j[2]), pied = point(j[3]), ordre = ORDRE[i] }
			local d = (pj.pied - c) * Vector3.new(1, 0, 1)
			pj.dehors = d.Magnitude > 0.1 and d.Unit or Vector3.xAxis
			f.jambes[i] = pj
		end
		f.reine = creerReine(f)
		f.dessin = dessinerReine
		coeur = c + HAUT * 6.2 * f.ech
		f.essaim = {}
		for i = 1, math.floor(C.ENVOL * f.lod + 0.5) do
			local a = hasard(0, 6.28)
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			local m = creerMoustique(f, TAILLE * hasard(0.75, 1.25))
			m.p0 = c + d * hasard(0.3, 1.6) + HAUT * hasard(3, 9.5) * f.ech
			m.dir, m.v = d, math.min(hasard(5, 11), math.max(O.libreVers(libre, d) - 1.6, 0.4) * 2)
			m.vh = math.min(hasard(1, 6), math.max(plafond - (m.p0.Y - c.Y) - 1.2, 0) * 1.6)
			m.retard, m.vie, m.sens = hasard(0, 0.05), hasard(0.7, 1.15), i % 2 == 0 and 1 or -1
			table.insert(f.essaim, m)
		end
	else
		local c, R, libre = O.placerCercle(f, pied, 6, 0)
		rayon = R
		f.place = plafond > (f.haut - f.ySol) + 0.7
		f.gabarit = Vector3.new(2.25, (f.haut - f.bas) * 0.98, 1.45)
		f.baseNerf = CFrame.lookAt(f.centre, f.centre - f.away)
		-- (le corps regarde où il veut : les nervures gardent sa largeur)
		local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso")
		if torse and torse.CFrame.LookVector.Y < 0.7 then
			local av = torse.CFrame.LookVector * Vector3.new(1, 0, 1)
			if av.Magnitude > 0.1 then f.baseNerf = CFrame.lookAt(f.centre, f.centre + (av:Dot(-f.away) >= 0 and av or -av)) end
			f.gabarit = Vector3.new(torse.Size.X * 1.16, f.gabarit.Y, torse.Size.Z * 1.30)
		end
		f.nerf = O.cloner(gab, "Nervures_Corps", D, { Transparency = 1, Material = Enum.Material.Neon, Color = ALLUME })
		f.perle = O.piece(Vector3.one * 0.2, CFrame.new(f.centre), ALLUME, Enum.Material.Neon, D, Enum.PartType.Ball)
		f.perle.Transparency = 1
		f.hCoeur = O.hote(CFrame.new(f.centre), nil, D)
		f.dernier = CFrame.new()
		f.dessin = dessinerNormal
		f.essaim = {}
		local pas = f.lod < 0.6 and 2 or 1
		for i = 1, #C.TACS, pas do
			local pos, nor, devant = pointDePeau(f, i)
			local m = creerMoustique(f, TAILLE * hasard(0.85, 1.15) * (1 + 0.02 * f.plus))
			local droite = devant:Cross(nor)
			m.but = CFrame.fromMatrix(pos + nor * (0.262 * m.k - 0.04), droite, nor, -devant)
			m.tac = C.TACS[i]
			m.debut = math.max(m.tac - 0.62, 0.02)
			m.a, m.sens = hasard(0, 6.28), i % 2 == 0 and 1 or -1
			m.r = math.min(hasard(3.2, 5.4), math.max(R - 0.4, 0.8))
			m.h = math.min(hasard(-0.6, 3.4), math.max(plafond - (pos.Y - f.ySol) - 1, 0))
			local d = nor * Vector3.new(1, 0, 1) + Vector3.new(hasard(-0.6, 0.6), 0, hasard(-0.6, 0.6))
			m.dir = d.Magnitude > 0.1 and d.Unit or Vector3.xAxis
			m.v = math.min(hasard(4, 10), math.max(O.libreVers(libre, m.dir) - 1.2, 0.3) * 2.2)
			m.vh = math.min(hasard(2, 8), math.max(plafond - (pos.Y - f.ySol) - 1.4, 0) * 1.6)
			m.vie = hasard(0.55, 0.90)
			table.insert(f.essaim, m)
		end
	end

	-- lumière et particules
	local h = O.hote(CFrame.new(coeur), nil, D)
	-- (2026-12-23, regard critique) l'éclat teintait un quart de l'écran : lumière, halo et anneau plus petits et plus légers, pour
	-- toujours voir un ennemi derrière
	f.lum = O.lumiereFinisher(f, h, ROUGE, C.special and 13 or 9)
	local serre = math.clamp(rayon / 6, 0.4, 1.2) -- pièce étroite : la nuée reste dedans
	local function silhouettes(hote, props)
		local p = {
			Texture = IMG.silhouette, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			FlipbookFramerate = nombre(0), FlipbookStartRandom = true, Color = ColorSequence.new(ALLUME, ROUGE), LightEmission = 0.12, LightInfluence = 0,
			Lifetime = nombre(0.6, 1.0), Speed = nombre(5 * serre, 15 * serre), SpreadAngle = Vector2.new(75, 75), EmissionDirection = Enum.NormalId.Top,
			Acceleration = Vector3.new(0, 2.5, 0), Drag = 2.6, Rotation = nombre(-35, 35), RotSpeed = nombre(-50, 50),
			Size = suite(0, 0.35, 0.15, 0.95, 0.7, 0.8, 1, 0.35), Transparency = suite(0, 0.1, 0.65, 0.2, 1, 1),
		}
		for k, v in pairs(props or {}) do p[k] = v end
		return O.emetteur(hote, p)
	end
	local hCorps = O.hote(CFrame.new(f.pied and f.pied + HAUT * 3 or f.centre), Vector3.new(1.6, 4, 1.6), D)
	f.nuee = silhouettes(hCorps)
	f.eclats2 = O.emetteur(hCorps, {
		Texture = IMG.lueur, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.6, Lifetime = nombre(0.5, 0.95), Speed = nombre(3 * serre, 11 * serre),
		SpreadAngle = Vector2.new(180, 180), Drag = 2.4, Acceleration = Vector3.new(0, 1.5, 0), Size = suite(0, 0.42, 1, 0), Transparency = suite(0, 0, 0.7, 0.35, 1, 1),
	})
	local hP = O.hote(CFrame.new(f.impact), nil, D)
	f.piqure = O.emetteur(hP, {
		Texture = IMG.onde, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.6, Lifetime = nombre(0.28, 0.28), Speed = nombre(0, 0), ZOffset = 0.8,
		Size = suite(0, 0.2, 1, 2.2), Transparency = suite(0, 0, 0.5, 0.35, 1, 1),
	})
	f.eclats = O.emetteur(hP, {
		Texture = IMG.lueur, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.6, Lifetime = nombre(0.2, 0.4), Speed = nombre(3, 8),
		SpreadAngle = Vector2.new(180, 180), Drag = 4, ZOffset = 0.5, Size = suite(0, 0.4, 1, 0), Transparency = suite(0, 0, 0.7, 0.3, 1, 1),
	})
	local hE = f.hCoeur or h
	f.halo = O.emetteur(hE, {
		Texture = IMG.lueur, Color = ColorSequence.new(PLEIN, ROUGE), LightEmission = 0.6, Lifetime = nombre(0.32, 0.32), Speed = nombre(0, 0),
		Size = suite(0, 1.2, 0.4, C.special and 4.6 or 2.8, 1, C.special and 5.6 or 3.4), Transparency = suite(0, 0.45, 0.4, 0.78, 1, 1),
	})
	local taille = math.min(C.special and 9 or 5.5, rayon * 2)
	f.onde = O.emetteur(hE, {
		Texture = IMG.onde, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.5, Lifetime = nombre(0.45, 0.45), Speed = nombre(0, 0),
		Rotation = nombre(0, 360), Size = suite(0, 0.6, 0.45, taille * 0.75, 1, taille), Transparency = suite(0, 0.15, 0.5, 0.6, 1, 1),
	})
	if C.special then
		f.nuee2 = silhouettes(h, { Speed = nombre(4 * serre, 13 * serre), SpreadAngle = Vector2.new(180, 180), Lifetime = nombre(0.7, 1.15) })
		f.vers = silhouettes(O.hote(CFrame.new(f.pied + HAUT * 9 * f.ech), Vector3.one * math.min(9, rayon * 1.7), D), {
			Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
			Speed = nombre(9, 13), SpreadAngle = Vector2.new(12, 12), Lifetime = nombre(0.28, 0.40), Drag = 0, Acceleration = Vector3.zero,
			Size = suite(0, 0.3, 0.3, 1.0, 1, 0.5), Transparency = suite(0, 1, 0.25, 0.1, 0.8, 0.2, 1, 1),
		})
		f.hPied = O.hote(CFrame.new(f.pied), nil, D)
		f.pas = O.emetteur(f.hPied, {
			Texture = IMG.lueur, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.5, EmissionDirection = Enum.NormalId.Top, Lifetime = nombre(0.2, 0.35),
			Speed = nombre(2, 5), SpreadAngle = Vector2.new(60, 60), Drag = 3, Size = suite(0, 0.3, 1, 0), Transparency = suite(0, 0.1, 1, 1),
		})
		f.ondeSol = O.emetteur(O.hote(CFrame.new(f.pied + HAUT * 0.12), nil, D), {
			Texture = IMG.onde, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.4, Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
			EmissionDirection = Enum.NormalId.Top, Lifetime = nombre(0.6, 0.6), Speed = nombre(0.02, 0.02), Rotation = nombre(0, 360),
			Size = suite(0, 1, 0.4, taille * 0.75, 1, taille), Transparency = suite(0, 0.1, 0.5, 0.45, 1, 1),
		})
	end
	O.retenir(f)
	f.voile = O.voile(f, LAQUE, ALLUME)

	if B.pret(SON[C.SON]) then
		B.jouer(SON[C.SON], 1.05 * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, D)
	else
		B.jouer(O.PSE.WHOOSH, 0.4 * f.volume, 0.6, 1.5, D)
	end
	return f
end

return M
