--[[
	SIX SHOTS — LE FINISHER DU « CURSED TREASURE » (Pirate, 2026-12-23). ModuleScript « FinisherPirate » dans ReplicatedStorage,
	lancé par Finishers via SkinsPremium. Objets : ReplicatedStorage.PirateEffets (blender/pirate/effets, poses conseillées :
	pose_conseillee.json) ; moments : docs/pirate/DIRECTION_ARTISTIQUE.md §8, le son est calé dessus (docs/pirate/CONTRAT_SONS.md).
	  « THE CAPTAIN'S DUE » (3,00 s) : un doublon maudit claque sur la victime (0,00), l'or gagne son corps (0,08 -> 0,75) ; une rose
	    des vents se trace au sol (0,40), un vieux coffre s'ouvre derrière elle et le Capitaine en sort (0,70 -> 1,10) ; il ferme le
	    poing, la statue se fissure (1,30 -> 1,58) et éclate en pièces (1,60) qui plongent dans le coffre ; il claque le couvercle
	    (2,20), la serrure l'aspire, le coffre se défait en poussière d'or.
	Un seul finisher : skin LEGENDARY, la version « 5 kills et plus » est réservée aux MYTHIC, aux skins d'événement et de saison.
	Tout est local, sans collision, borné par les murs et le plafond, translucide près des joueurs, et disparaît à la fin.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, pic = O.seg, O.out3, O.in2, O.doux, O.outBack, O.pic
local nombre, suite, hasard, emettre, unique = O.nombre, O.suite, O.hasard, O.emettre, O.unique

local SON = { normal = "rbxassetid://88122933430139" } -- PI_Finisher
local B = O.banque("PirateFinisher", SON, {}, {})

M.SERIE_SPECIAL = nil -- (skin LEGENDARY : une seule version)
local C = {
	FIN = 3.00, OR = { 0.08, 0.75 }, ROSE = { 0.40, 0.85 }, COFFRE = { 0.70, 1.10 }, POING = { 1.30, 1.58 }, ECLAT = 1.60, PLUIE = 2.10,
	CLAC = 2.20, SERRURE = 2.28, ASPIRE = 2.45,
}
M.NORMAL = C
function M.eclat() return C.ECLAT end

local TRESOR = { Color3.fromRGB(70, 44, 16), Color3.fromRGB(255, 146, 34), Color3.fromRGB(255, 172, 74) } -- (plus orangé que sur le papier : le néon du jeu pousse l'or vers le jaune citron)
local MAUDIT = { Color3.fromRGB(12, 60, 58), Color3.fromRGB(38, 214, 190), Color3.fromRGB(120, 250, 226) }
local OR = Color3.fromRGB(255, 186, 78)
local CLAIR = Color3.fromRGB(255, 236, 190)
local VARIANTE = script:GetAttribute("Variante")
local METAL = Color3.fromRGB(196, 146, 62) -- l'or ancien (le métal de la couleur, pour une couleur à 10 Robux)
local STATUE = VARIANTE and Color3.new(METAL.R * 0.9, METAL.G * 0.9, METAL.B * 0.9) or Color3.new(METAL.R * 0.95, METAL.G * 0.89, METAL.B * 0.72) -- la statue : plus sombre, le soleil des maps éclaircit
local BOIS = Color3.fromRGB(74, 40, 26)
local BLANC = Color3.new(1, 1, 1)
local HAUT = Vector3.yAxis

-- objets d'effets (lus une seule fois) ; pour une couleur : les mêmes en gris, teintés
local gab, rep
local function charger()
	if not gab then
		gab, rep = O.gabarits(ReplicatedStorage:FindFirstChild(VARIANTE and "PirateEffetsNeutres" or "PirateEffets"))
		if not gab then gab, rep = O.gabarits(ReplicatedStorage:FindFirstChild("PirateEffets")) end
		-- ce qui change de lumière en cours de route vient toujours des pièces grises : leur teinte est celle du code
		local neutres = gab and not VARIANTE and O.gabarits(ReplicatedStorage:FindFirstChild("PirateEffetsNeutres"))
		for nom, g in pairs(neutres or {}) do
			if string.sub(nom, 1, 6) == "Lueur_" or nom == "Fissures_Corps" or nom == "Rose_Fleche" then gab[nom] = g end
		end
	end
	return gab
end
local function clair(c, part) return c:Lerp(BLANC, part) end
local TEINTES = VARIANTE and {
	Coffre_Corps = clair(BOIS, 0.45), Coffre_Couvercle = clair(BOIS, 0.45), Coffre_Or = clair(TRESOR[2], 0.15), Capitaine_Tete = clair(CLAIR, 0.2),
	Capitaine_Manteau = clair(BOIS, 0.35), Capitaine_Main_G = clair(CLAIR, 0.2), Capitaine_Main_D = clair(CLAIR, 0.2),
	Capitaine_Poing_D = clair(CLAIR, 0.2), Doublon = clair(TRESOR[2], 0.1), Doublon_Simple = clair(TRESOR[2], 0.1),
} or {}
task.spawn(function()
	if ReplicatedStorage:WaitForChild("PirateEffets", 20) then
		task.wait(1)
		pcall(charger)
		pcall(O.precharger, VARIANTE and ReplicatedStorage:FindFirstChild("PirateEffetsNeutres") or ReplicatedStorage.PirateEffets,
			require(ReplicatedStorage.AnimsPirate).IMAGES)
	end
end)

---------------------------------------------------------------------------
-- LA MISE EN SCÈNE (studs, repère Blender du dossier d'effets : b(x, y, z) -> Roblox)
---------------------------------------------------------------------------
local function b(x, y, z) return Vector3.new(-x, z, y) end
local K_COFFRE, K_CAPITAINE, K_ROSE = 4, 5, 9.5
local P_COFFRE, P_CAPITAINE = b(0, 3.5, 0), b(0, 3.7, 3.45)
-- les mains du Capitaine : { moment, décalage, rx, ry } (rx, ry : degrés, repère Blender)
local MAINS = {
	G = {
		{ 0.80, b(0.55, 0.30, -1.10), 20, 4 }, { 1.10, b(0.95, -1.15, -0.25), 58, 6 }, { 1.30, b(0.95, -1.25, -0.15), 56, 6 },
		{ 1.58, b(-0.1, -1.3, -0.35), 66, 12 }, { 1.80, b(0.1, -1.0, -0.10), 60, 10 }, { 2.04, b(-0.7, 0.60, 0.55), 78, 0 }, { 2.20, b(-1.184, 1.341, -2.4), 104, 7 },
	},
	D = {
		{ 0.80, b(-0.55, 0.30, -1.10), 20, -4 }, { 1.10, b(0.3, -1.75, 0.6), 60, -14 }, { 1.30, b(0.25, -1.95, 0.85), 54, -14 },
		{ 1.58, b(0.55, -2.3, 0.95), 34, -8 }, { 1.80, b(0.4, -1.6, 0.9), 44, -8 }, { 2.04, b(0.7, 0.60, 0.55), 78, 0 }, { 2.20, b(1.184, 1.341, -2.4), 104, -7 },
	},
}
local function main(cote, t)
	local l = MAINS[cote]
	if t <= l[1][1] then return l[1][2], l[1][3], l[1][4] end
	for i = 2, #l do
		if t < l[i][1] then
			local a, c = l[i - 1], l[i]
			local u = seg(t, a[1], c[1])
			u = i == #l and in2(u) or doux(u) -- (le couvercle : la main accélère jusqu'au choc)
			return a[2]:Lerp(c[2], u), a[3] + (c[3] - a[3]) * u, a[4] + (c[4] - a[4]) * u
		end
	end
	return l[#l][2], l[#l][3], l[#l][4]
end

-- transparence d'une pièce : la sienne, son fondu, et jamais devant les yeux d'un joueur
local function voile(f, e, p, tr)
	O.voir(e, math.max(tr, 0.92 * (1 - seg((p - f.cam).Magnitude, 2.5, 7))))
end

-- L'OR GAGNE LE CORPS : chaque membre se change en or quand la vague l'atteint
local function dorer(f, m)
	m.dore = true
	local p = m.p
	pcall(function()
		for _, x in ipairs(p:GetChildren()) do
			if x:IsA("SurfaceAppearance") then x:Destroy() end
		end
		if p:IsA("MeshPart") then p.TextureID = "" end
		local sm = p:FindFirstChildWhichIsA("SpecialMesh")
		if sm then sm.TextureId = "" end
		p.Material = Enum.Material.Metal
		p.Reflectance = 0.10
	end)
	local nom = p.Name
	if string.find(nom, "Torso", 1, true) or string.find(nom, "Arm", 1, true) then
		for _, x in ipairs(f.modele:GetChildren()) do if x:IsA("Shirt") or x:IsA("ShirtGraphic") then x:Destroy() end end
	elseif string.find(nom, "Leg", 1, true) then
		for _, x in ipairs(f.modele:GetChildren()) do if x:IsA("Pants") then x:Destroy() end end
	end
	f.hOr.CFrame = m.cf0
	emettre(f.eOr, 3 * f.lod + 0.5)
end

local function dessiner(f, t)
	f.cam = workspace.CurrentCamera.CFrame.Position
	local e = f.ech
	local eclate = t >= C.ECLAT

	-- LA VICTIME ------------------------------------------------------------
	local choc = out3(seg(t, 0, 0.10))
	local tremble = seg(t, C.POING[1], C.POING[2]) * 0.05
	local D = CFrame.new(f.centre) * CFrame.new(f.away * 0.18 * choc + Vector3.new(hasard(-tremble, tremble), 0, hasard(-tremble, tremble)))
		* CFrame.fromAxisAngle(f.cote, -0.07 * choc) * CFrame.new(-f.centre)
	if not eclate then
		for _, m in ipairs(f.corps.membres) do
			if m.p.Parent then
				table.insert(f.bulkP, m.p)
				table.insert(f.bulkC, D * m.cf0)
				if t >= m.or0 and not m.dore then dorer(f, m) end
				if m.dore then
					local x = t - m.or0
					if x < 0.30 then m.p.Color = CLAIR:Lerp(STATUE, seg(x, 0.02, 0.26)) elseif not m.fini then m.fini = true m.p.Color = STATUE end
				end
			end
		end
		for _, d in ipairs(f.corps.decals) do -- le visage reste gravé dans l'or
			if d.p.Parent and t > f.orTete then d.p.Color3 = BLANC:Lerp(STATUE, 0.75 * seg(t, f.orTete, f.orTete + 0.2)) end
		end
	elseif unique(f, "cache", 1) then
		O.cacherCorps(f.modele)
	end
	-- le doublon maudit, claqué sur la poitrine, face au tireur
	if f.doublon then
		local k = 1.30 * (1 + 0.9 * (1 - out3(seg(t, 0, 0.07))))
		local p = (D * f.cfDoublon)
		O.pose(f, f.doublon, p, k)
		O.voir(f.doublon, eclate and 1 or 1 - seg(t, 0, 0.03))
	end
	-- les fentes : la malédiction force le passage
	if f.fissures then
		local u = seg(t, C.POING[1] - 0.05, C.POING[2])
		if eclate or u <= 0 then
			O.voir(f.fissures, 1)
		else
			local G, s = f.fissures.g, f.gabFissures
			f.fissures.p.Size = G.taille * s
			table.insert(f.bulkP, f.fissures.p)
			table.insert(f.bulkC, D * f.baseFissures * CFrame.new(G.rel.Position * s) * G.rel.Rotation)
			f.fissures.p.Color = MAUDIT[1]:Lerp(MAUDIT[2], seg(u, 0, 0.5)):Lerp(MAUDIT[3], seg(u, 0.6, 1))
			O.voir(f.fissures, 1 - doux(seg(u, 0, 0.55)))
		end
	end

	-- LA ROSE DES VENTS -------------------------------------------------------
	do
		local u = seg(t, C.ROSE[1], C.ROSE[2])
		local part = seg(t, C.CLAC, C.CLAC + 0.45)
		local tr = u <= 0 and 1 or math.max(1 - out3(u), part) * 0.75 + 0.25
		local cf = CFrame.new(f.pied + HAUT * 0.07) * f.G.Rotation
		O.pose(f, f.rose, cf * CFrame.Angles(0, 0.9 * (1 - out3(u)), 0), f.kRose * (0.72 + 0.28 * outBack(u, 1.2)))
		O.voir(f.rose, tr)
		-- l'aiguille s'affole, puis désigne le coffre
		local a = (1 - out3(seg(t, C.ROSE[1], 0.95))) * 11 + 0.10 * math.sin(t * 21) * (1 - seg(t, 0.8, 1.2))
		O.pose(f, f.fleche, cf * CFrame.new(0, 0.05, 0) * CFrame.Angles(0, a, 0), f.kRose * 0.8)
		O.voir(f.fleche, tr)
	end

	-- LE COFFRE ----------------------------------------------------------------
	local ouvre = outBack(seg(t, 0.80, C.COFFRE[2] + 0.02), 1.1)
	local claque = in2(seg(t, C.CLAC - 0.15, C.CLAC))
	local rebond = t > C.CLAC and 5 * pic(t - C.CLAC, 0.04, 0.10) or 0
	local angle = math.rad(105 * ouvre * (1 - claque) + rebond)
	local vient = seg(t, C.COFFRE[1], C.COFFRE[1] + 0.26)
	local part = seg(t, C.ASPIRE + 0.05, C.FIN - 0.08)
	do
		local kC = K_COFFRE * e * (0.80 + 0.20 * outBack(vient, 1.3)) * (1 - 0.10 * part)
		local secoue = t > C.CLAC and 0.10 * pic(t - C.CLAC, 0.02, 0.14) or 0
		local cf = f.G * CFrame.new(P_COFFRE * e + Vector3.new(0, 0.02 - secoue, 0))
		local tr = vient <= 0 and 1 or math.max(1 - out3(vient), doux(part))
		O.pose(f, f.corpsC, cf, kC)
		voile(f, f.corpsC, cf.Position, tr)
		local ch = rep.Charniere * kC
		O.pose(f, f.couvercle, cf * CFrame.new(ch) * CFrame.Angles(angle, 0, 0) * CFrame.new(-ch), kC)
		voile(f, f.couvercle, cf.Position, tr)
		local ferme = t >= C.CLAC - 0.02
		O.pose(f, f.tas, cf, kC)
		voile(f, f.tas, cf.Position, (ferme or ouvre < 0.05) and 1 or tr)
		O.pose(f, f.lueurC, cf, kC)
		O.voir(f.lueurC, (ferme or ouvre < 0.02) and 1 or math.max(tr, 0.15))
		f.lueurC.p.Color = TRESOR[2]:Lerp(TRESOR[3], pic(t - C.ECLAT - 0.15, 0.1, 0.45))
		O.pose(f, f.serrure, cf, kC)
		O.voir(f.serrure, math.max(tr, seg(t, C.ASPIRE - 0.02, C.ASPIRE + 0.08))) -- (éteinte avant que le coffre devienne transparent)
		local s = seg(t, C.SERRURE - 0.06, C.SERRURE)
		f.serrure.p.Color = MAUDIT[1]:Lerp(MAUDIT[3], s * (1 - 0.6 * seg(t, C.ASPIRE, C.ASPIRE + 0.2)))
		f.posSerrure = cf * (Vector3.new(0, 0.229, -0.27) * kC)
		f.gueule = cf * Vector3.new(0, 0.42 * kC, 0)
	end

	-- LE CAPITAINE -------------------------------------------------------------
	do
		local forme = doux(seg(t, C.COFFRE[1] + 0.06, C.COFFRE[2] + 0.02))
		local aspire = in2(seg(t, C.CLAC + 0.02, C.ASPIRE))
		local vu = forme > 0 and aspire < 1
		local clac = seg(t, C.CLAC - 0.14, C.CLAC)
		local kP = K_CAPITAINE * e
		local flotte = 0.10 * math.sin(t * 2.6) * (1 - clac)
		local base = P_CAPITAINE * e + b(0, 0, flotte - 1.9 * (1 - forme) - 0.45 * clac) * e
		local rx = 3 * seg(t, C.POING[1], C.POING[2]) * (1 - clac) + 7 * clac
		local buste = f.G * CFrame.new(base) * CFrame.Angles(math.rad(-rx), 0, 0)
		local kB = kP * (0.55 + 0.45 * forme)
		-- la serrure l'aspire : tout le buste se ramasse vers elle
		local function tirer(cf, k)
			if aspire <= 0 then return cf, k end
			local p = cf.Position:Lerp(f.posSerrure, aspire)
			return CFrame.new(p) * cf.Rotation * CFrame.Angles(0, 0, 1.6 * aspire), k * (1 - 0.96 * aspire)
		end
		local function tr(x) return vu and math.max(1 - (1 - x) * forme, 0.8 * seg(aspire, 0.7, 1)) or 1 end
		local cfB, k = tirer(buste, kB)
		O.pose(f, f.manteau, cfB, k)
		voile(f, f.manteau, cfB.Position, tr(0.30))
		local cou = rep.Cou * k
		local hoche = -2 * clac - 5 * seg(t, C.POING[1], C.POING[2]) * (1 - clac)
		local cfT = cfB * CFrame.new(cou) * CFrame.Angles(math.rad(-hoche), 0.10 * math.sin(t * 1.7) * (1 - seg(t, 1.2, 1.4)), 0) * CFrame.new(-cou)
		O.pose(f, f.tete, cfT, k)
		voile(f, f.tete, cfT.Position, tr(0.12))
		O.pose(f, f.yeux, cfT, k)
		O.voir(f.yeux, tr(0))
		f.yeux.p.Color = MAUDIT[2]:Lerp(MAUDIT[3], seg(t, C.POING[1], C.POING[2]))
		local poing = t >= 1.44 and t < 1.92
		for _, cote in ipairs({ "G", "D" }) do
			local d, ax, ay = main(cote, t)
			if cote == "D" and f.lacet < 0 then -- (vu de ce côté, sa main droite passait devant son visage)
				d += Vector3.new(1.05, -0.75, 0) * doux(seg(t, 0.80, 1.10)) * (1 - doux(seg(t, 1.80, 2.04)))
			end
			local W = f.G * CFrame.new(P_CAPITAINE * e + rep["Poignet_" .. cote] * kP + d * e + b(0, 0, flotte - 1.9 * (1 - forme)) * e)
				* CFrame.Angles(0, 0, math.rad(ay)) * CFrame.Angles(math.rad(-ax), 0, 0)
			local kM
			W, kM = tirer(W, kP * (0.55 + 0.45 * forme))
			local piece = f["main" .. cote]
			if cote == "D" then
				O.pose(f, f.poing, W * CFrame.new(-rep.Poignet_D * kM), kM)
				voile(f, f.poing, W.Position, poing and tr(0.14) or 1)
			end
			O.pose(f, piece, W * CFrame.new(-rep["Poignet_" .. cote] * kM), kM)
			voile(f, piece, W.Position, (cote == "D" and poing) and 1 or tr(0.14))
		end
	end

	-- LES PIÈCES : elles montent et flottent ; puis la statue éclate et toutes plongent dans le coffre ------
	for _, p in ipairs(f.pieces) do
		local cf, tr
		if p.flotte and t < C.ECLAT then
			local u = seg(t, p.t0, C.ECLAT)
			if u > 0 then
				local a = p.a + 0.9 * (t - p.t0) * p.sens
				p.p0 = f.pied + Vector3.new(math.cos(a) * p.r, 0.15 + p.h * out3(u) + 0.10 * math.sin(t * 3 + p.a), math.sin(a) * p.r)
				cf, tr = CFrame.new(p.p0), 1 - seg(t, p.t0, p.t0 + 0.12)
			end
		elseif t >= C.ECLAT then
			local u = seg(t, C.ECLAT, p.t1)
			if u < 1 then
				p.c1 = p.c1 or p.p0 + p.dir * p.portee + HAUT * p.saut
				local v = u ^ 1.25
				cf, tr = CFrame.new(p.p0:Lerp(p.c1, v):Lerp(p.c1:Lerp(f.gueule, v), v)), seg(u, 0.94, 1)
			end
		end
		if cf then
			O.pose(f, p.e, cf * CFrame.Angles(t * p.vit, p.a, t * p.vit * 0.4), p.k)
			voile(f, p.e, cf.Position, tr)
		else
			O.voir(p.e, 1)
		end
	end

	-- LUMIÈRE ET PARTICULES -----------------------------------------------------
	f.lum.Brightness = 0.55 * seg(t, 0.75, 1.1) * (1 - seg(t, C.CLAC - 0.05, C.CLAC)) + 0.7 * pic(t - C.ECLAT, 0.04, 0.45) + 0.8 * pic(t - C.CLAC, 0.02, 0.30)
	if unique(f, "tinte", 1) then
		emettre(f.eChoc, 1)
		emettre(f.eClats, 7)
	end
	if t >= C.COFFRE[1] and unique(f, "ombre", 1) then emettre(f.eFumee, 9 * f.lod) end
	if t >= C.POING[1] and t < C.ECLAT and unique(f, "fend", math.floor((t - C.POING[1]) / 0.07)) then emettre(f.eFentes, 2) end
	if eclate and unique(f, "eclat", 1) then
		emettre(f.ePieces, 16 * f.lod)
		emettre(f.ePoudre, 26 * f.lod)
		emettre(f.eHalo, 1)
	end
	if t >= C.CLAC and unique(f, "clac", 1) then
		emettre(f.eAnneau, 1)
		emettre(f.eRas, 20 * f.lod)
		emettre(f.eSerrure, 1)
	end
	if t >= C.ASPIRE and t < C.FIN - 0.2 and unique(f, "defait", math.floor((t - C.ASPIRE) / 0.06)) then emettre(f.eDefait, 5 * f.lod + 0.5) end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local LACETS = { -32, 32, -62, 62, -95, 95, -135, 135, 178 } -- (d'abord à gauche de l'écran du tueur : à droite, son arme cachait le coffre)
function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherPirate", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	local D = f.dossier
	local IMG = require(ReplicatedStorage.AnimsPirate).IMAGES
	local pied = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
	f.pied = pied
	f.creux = O.creux(f, pied)
	local plafond = O.plafond(f, f.centre, 20) + (f.centre.Y - f.ySol)
	local _, R, libre = O.placerCercle(f, pied, 6.3, 0)

	-- le coffre se pose derrière la victime, un peu de côté ; près d'un mur, il tourne autour d'elle vers la place libre
	local V = CFrame.lookAt(pied, pied - f.away)
	local note, place = -math.huge, 6
	for _, a in ipairs(LACETS) do
		local G = V * CFrame.Angles(0, math.rad(-a), 0)
		local derriere = -G.LookVector
		local d = math.min(O.libreVers(libre, derriere), O.libreVers(libre, (derriere + G.RightVector * 0.45).Unit) + 0.4,
			O.libreVers(libre, (derriere - G.RightVector * 0.45).Unit) + 0.4)
		local n = math.min(d, 5.2) - math.abs(a) * 0.009
		if n > note + 0.05 then note, f.G, f.lacet, place = n, G, a, d end
	end
	f.ech = math.clamp(math.min((plafond - 0.2) / 8.9, (place - 0.1) / 4.9), 0.42, 1) * (1 + 0.012 * f.plus)

	-- l'or part de l'impact : un membre plus loin est gagné plus tard
	local loin = 0.5
	for _, m in ipairs(f.corps.membres) do loin = math.max(loin, (m.cf0.Position - f.impact).Magnitude) end
	f.orTete = 0.4
	for _, m in ipairs(f.corps.membres) do
		m.or0 = C.OR[1] + (C.OR[2] - C.OR[1] - 0.12) * ((m.cf0.Position - f.impact).Magnitude / loin) ^ 0.85
		if m.p.Name == "Head" then f.orTete = m.or0 end
	end

	local N, S = Enum.Material.Neon, Enum.Material.SmoothPlastic
	local function objet(nom, neon, couleur)
		return O.cloner(gab, nom, D, { Transparency = 1, Material = neon and N or S, Color = couleur or TEINTES[nom] or BLANC })
	end
	f.corpsC, f.couvercle, f.tas = objet("Coffre_Corps"), objet("Coffre_Couvercle"), objet("Coffre_Or")
	f.lueurC, f.serrure = objet("Lueur_Coffre", true, TRESOR[2]), objet("Lueur_Serrure", true, MAUDIT[1])
	f.manteau, f.tete, f.yeux = objet("Capitaine_Manteau"), objet("Capitaine_Tete"), objet("Lueur_Orbites", true, MAUDIT[2])
	f.mainG, f.mainD, f.poing = objet("Capitaine_Main_G"), objet("Capitaine_Main_D"), objet("Capitaine_Poing_D")
	f.rose, f.fleche = objet("Rose_Vents", true, VARIANTE and TRESOR[2] or BLANC), objet("Rose_Fleche", true, MAUDIT[2])
	f.kRose = math.min(K_ROSE, R * 2)
	f.doublon = objet("Doublon")
	f.fissures = objet("Fissures_Corps", true, MAUDIT[1])

	-- la poitrine : le doublon s'y plante côté tireur ; les fentes suivent la largeur du torse
	local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso")
	local av = torse and torse.CFrame.LookVector * Vector3.new(1, 0, 1) or -f.away
	if av.Magnitude < 0.1 then av = -f.away end
	av = av:Dot(-f.away) >= 0 and av.Unit or -av.Unit
	local cT = torse and torse.Position or f.centre
	f.baseFissures = CFrame.lookAt(cT, cT + av)
	local T = torse and torse.Size or Vector3.new(2, 2, 1)
	f.gabFissures = Vector3.new(T.X * 1.15, math.max(T.Y, 1.7) * 1.05, T.Z * 1.24)
	local loc = f.baseFissures:VectorToObjectSpace(-f.away)
	local ep = math.min(T.X / 2 / math.max(math.abs(loc.X), 0.01), T.Z / 2 / math.max(math.abs(loc.Z), 0.01))
	local pD = Vector3.new(cT.X, math.clamp(f.impact.Y, cT.Y - T.Y * 0.25, cT.Y + T.Y * 0.30), cT.Z) - f.away * (ep + 0.06)
	f.cfDoublon = CFrame.lookAt(pD, pD - f.away) * CFrame.Angles(0, 0, hasard(-0.25, 0.25))

	-- les pièces 3D : une poignée flotte autour de la statue, les autres naissent à l'éclat
	f.pieces = {}
	for i = 1, math.floor(26 * f.lod + 0.5) do
		local a = hasard(0, 6.28)
		local flotte = i <= 8
		local dir = Vector3.new(math.cos(a), 0, math.sin(a))
		local marge = math.max(O.libreVers(libre, dir) - 0.5, 0.4)
		table.insert(f.pieces, {
			e = O.cloner(gab, "Doublon_Simple", D, { Transparency = 1, Material = S, Color = TEINTES.Doublon_Simple or BLANC }),
			flotte = flotte, a = a, sens = i % 2 == 0 and 1 or -1, t0 = 0.45 + 0.06 * i, r = math.min(hasard(1.7, 2.9), marge),
			h = math.min(hasard(1.2, 5.2), plafond - 0.6), k = hasard(0.42, 0.62), vit = hasard(5, 11) * (i % 2 == 0 and 1 or -1),
			p0 = f.centre + Vector3.new(hasard(-0.7, 0.7), hasard(-2.2, 2.3), hasard(-0.5, 0.5)), t1 = hasard(1.86, C.PLUIE + 0.02),
			dir = dir, portee = math.min(hasard(1.2, 4.2), marge), saut = math.min(hasard(1.5, 5.5), math.max(plafond - 4.5, 0.4)),
		})
	end

	-- lumière et particules
	local serre = math.clamp(R / 6, 0.4, 1)
	local hC = O.hote(f.G * CFrame.new(P_COFFRE * f.ech + HAUT * 2.2 * f.ech), Vector3.new(2.6, 0.6, 1.4) * f.ech, D)
	local hCorps = O.hote(CFrame.new(f.centre), Vector3.new(1.6, 4, 1.2), D)
	local hP = O.hote(CFrame.new(pD), nil, D)
	local hSol = O.hote(CFrame.new(f.G * (P_COFFRE * f.ech) + HAUT * 0.12), nil, D)
	f.hOr = O.hote(CFrame.new(f.centre), Vector3.new(1.1, 1.1, 1.1), D)
	f.lum = O.lumiereFinisher(f, hC, OR, 9)
	local function poudre(hote, props)
		local p = {
			Texture = IMG.poussiere, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.6, Lifetime = nombre(0.35, 0.8), Speed = nombre(1, 4),
			SpreadAngle = Vector2.new(180, 180), Drag = 3, Rotation = nombre(0, 360), RotSpeed = nombre(-120, 120), Acceleration = Vector3.new(0, 0.8, 0),
			Size = suite(0, 0.34, 0.6, 0.24, 1, 0), Transparency = suite(0, 0, 0.7, 0.3, 1, 1),
		}
		for k, v in pairs(props or {}) do p[k] = v end
		return O.emetteur(hote, p)
	end
	f.eOr = poudre(f.hOr)
	f.eClats = poudre(hP, { Lifetime = nombre(0.2, 0.45), Speed = nombre(4, 11), Drag = 5, ZOffset = 0.5 })
	f.eChoc = O.emetteur(hP, {
		Texture = IMG.onde, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.6, Lifetime = nombre(0.26, 0.26), Speed = nombre(0, 0), ZOffset = 0.8,
		Size = suite(0, 0.4, 1, 2.8), Transparency = suite(0, 0, 0.5, 0.35, 1, 1),
	})
	f.eFentes = O.emetteur(hCorps, {
		Texture = IMG.flamme, Color = ColorSequence.new(MAUDIT[3], MAUDIT[2]), LightEmission = 0.7, Lifetime = nombre(0.2, 0.4), Speed = nombre(1, 3),
		EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(60, 60), ZOffset = 0.6, Size = suite(0, 0.55, 1, 0.1), Transparency = suite(0, 0.1, 0.6, 0.4, 1, 1),
	})
	f.ePieces = O.emetteur(hCorps, {
		Texture = IMG.piece, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = nombre(26, 40),
		FlipbookStartRandom = true, Color = ColorSequence.new(OR), LightEmission = 0.2, LightInfluence = 0.4, Lifetime = nombre(0.45, 0.8),
		Speed = nombre(5 * serre, 14 * serre), EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(70, 70), Acceleration = Vector3.new(0, -22, 0), Drag = 1.2,
		Rotation = nombre(-40, 40), Size = suite(0, 0.5, 0.8, 0.45, 1, 0.1), Transparency = suite(0, 0, 0.8, 0.1, 1, 1),
	})
	f.ePoudre = poudre(hCorps, { Speed = nombre(3 * serre, 12 * serre), Lifetime = nombre(0.4, 0.95), Drag = 2.6 })
	f.eHalo = O.emetteur(hCorps, {
		Texture = IMG.lueur, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.6, Lifetime = nombre(0.28, 0.28), Speed = nombre(0, 0),
		Size = suite(0, 1.5, 0.4, 3.2, 1, 3.8), Transparency = suite(0, 0.45, 0.4, 0.8, 1, 1),
	})
	f.eFumee = O.emetteur(hC, {
		Texture = IMG.fumee, Color = ColorSequence.new(BOIS, STATUE), LightEmission = 0.1, Lifetime = nombre(0.6, 1.1), Speed = nombre(0.6, 2),
		EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(50, 50), Drag = 1.5, Rotation = nombre(0, 360), RotSpeed = nombre(-40, 40),
		Size = suite(0, 0.8, 1, 2.8 * f.ech), Transparency = suite(0, 0.7, 0.4, 0.75, 1, 1),
	})
	f.eAnneau = O.emetteur(hSol, {
		Texture = IMG.onde, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.45, Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		EmissionDirection = Enum.NormalId.Top, Lifetime = nombre(0.5, 0.5), Speed = nombre(0.02, 0.02), Rotation = nombre(0, 360),
		Size = suite(0, 2, 0.5, math.min(8.5, R * 1.7), 1, math.min(10, R * 2)), Transparency = suite(0, 0.15, 0.5, 0.5, 1, 1),
	})
	f.eRas = poudre(hSol, { EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(86, 86), Speed = nombre(5 * serre, 11 * serre), Drag = 4 })
	f.eSerrure = O.emetteur(O.hote(f.G * CFrame.new(P_COFFRE * f.ech + Vector3.new(0, 0.95, -1.2) * f.ech), nil, D), {
		Texture = IMG.lueur, Color = ColorSequence.new(MAUDIT[3], MAUDIT[2]), LightEmission = 0.7, Lifetime = nombre(0.4, 0.4), Speed = nombre(0, 0), ZOffset = 0.5,
		Size = suite(0, 0.5, 0.3, 1.3 * f.ech, 1, 0.2), Transparency = suite(0, 0.35, 0.5, 0.6, 1, 1),
	})
	f.eDefait = poudre(O.hote(f.G * CFrame.new(P_COFFRE * f.ech + HAUT * 1.1 * f.ech), Vector3.new(3.8, 2.0, 2.2) * f.ech, D), {
		Speed = nombre(0.4, 1.8), Acceleration = Vector3.new(0, 2.2, 0), Lifetime = nombre(0.35, 0.7), EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(50, 50),
	})
	O.retenir(f)

	if B.pret(SON.normal) then
		B.jouer(SON.normal, 1.05 * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, D)
	else
		B.jouer(O.PSE.CLUNK, 0.5 * f.volume, 0.8, 1.5, D)
	end
	return f
end

return M
