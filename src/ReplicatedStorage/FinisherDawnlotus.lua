--[[
	SIX SHOTS — FINISHERS DU « DAWNLOTUS » (2026-12-22). ModuleScript « FinisherDawnlotus » dans ReplicatedStorage, lancé par
	Finishers via SkinsPremium. Objets : ReplicatedStorage.DawnlotusEffets (blender/dawnlotus/effets) ; moments :
	docs/dawnlotus/DIRECTION_ARTISTIQUE.md §8, les sons sont calés dessus (docs/dawnlotus/CONTRAT_SONS.md).
	  NORMAL « MIRROR POND » (2,80 s) : le sol devient un étang, un bouton de lotus géant se referme sur la victime, un
	    temps de silence, il éclot : elle n'est plus que pétales et lucioles.
	  À 5 KILLS ET PLUS « KOI ASCENSION » (3,90 s) : étang plus grand, deux carpes koï tournent autour d'elle, bondissent en se
	    croisant au-dessus du bouton, replongent, et le lotus éclot en or.
	Tout est local, sans collision, borné par les murs autour (rien ne dépasse derrière) et disparaît à la fin.
]]
local M = {}
local COULEURS = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")) -- (2026-12-23) couleurs à 10 Robux
local Color3 = COULEURS.pour(script)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, cloche, pic = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic
local nombre, suite, hasard, emettre, regler = O.nombre, O.suite, O.hasard, O.emettre, O.regler

local SON = { normal = "rbxassetid://130568848287113", special = "rbxassetid://136894338080953" } -- DL_Finisher, DL_Finisher_Special
local B = O.banque("DawnlotusFinisher", SON, {}, {})

M.SERIE_SPECIAL = 5
local NORMAL = {
	FIN = 2.80, SON = "normal", RAYON = 7.6, CLOS = 0.85, BATTEMENT = 1.05, ECLOSION = 1.30, RETRAIT = 2.30,
	ONDES = { { 0.10, 0.7 }, { 0.25, 0.85 }, { 0.40, 1 }, { 1.05, 0.5 }, { 1.32, 1 } },
	PETITS = { 1.40, 1.50, 1.60, 1.70 }, NENUPHARS = 5, LIBRES = 8,
}
local SPECIAL = {
	special = true,
	FIN = 3.90, SON = "special", RAYON = 9.2, CLOS = 0.95, BATTEMENT = 1.60, ECLOSION = 2.00, RETRAIT = 3.30,
	ONDES = { { 0.05, 0.7 }, { 0.22, 0.85 }, { 0.40, 1 }, { 1.08, 0.8 }, { 1.90, 0.9 }, { 2.02, 1 } },
	PETITS = { 2.10, 2.20, 2.30, 2.40, 2.50, 2.60 }, NENUPHARS = 7, LIBRES = 14,
	NAGE = { 0.10, 0.95 }, BOND = 1.05, PLONGE = { 1.85, 1.92 },
}
M.NORMAL, M.SPECIAL = NORMAL, SPECIAL

-- le lotus géant : pour chaque rang, nombre de pétales, rayon des charnières (fraction de la hauteur), inclinaisons depuis la
-- verticale (degrés) clos et grand ouvert, départ de la montée, retard à l'éclosion
local RANGS = {
	{ nom = "Petale_Ext", n = 8, r = 0.270, h = 1.00, clos = -15.7, ouvert = 72, decale = 0, monte = 0.35, retard = 0.00 },
	{ nom = "Petale_Mil", n = 8, r = 0.203, h = 0.88, clos = -10.9, ouvert = 53, decale = 0.5, monte = 0.40, retard = 0.05 },
	{ nom = "Petale_Int", n = 6, r = 0.149, h = 0.53, clos = 3.2, ouvert = 38, decale = 0, monte = 9, retard = 0.09 },
}
local ROSE = Color3.fromRGB(255, 120, 172)
local OR = Color3.fromRGB(255, 200, 84)
local EAU = Color3.fromRGB(170, 226, 236)
local BLANC = Color3.new(1, 1, 1)
local PETALE_DORE = Color3.fromRGB(255, 243, 228) -- (à peine doré : plus de jaune et le rose vire au rouge)
local KOI_OR = Color3.fromRGB(255, 186, 70)
local HAUT = Vector3.yAxis

function M.estSpecial(serie) return (tonumber(serie) or 0) >= M.SERIE_SPECIAL end
function M.eclat(serie) return M.estSpecial(serie) and SPECIAL.CLOS or NORMAL.CLOS end

-- objets d'effets (lus une seule fois)
local gab, rep
local function charger()
	if not gab then gab, rep = O.gabarits(COULEURS.objets(script, "DawnlotusEffets")) end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("DawnlotusEffets", 20) then
		task.wait(1)
		pcall(charger)
		pcall(O.precharger, COULEURS.objets(script, "DawnlotusEffets"), require(ReplicatedStorage.AnimsDawnlotus).IMAGES)
	end
end)

---------------------------------------------------------------------------
-- LES KOÏ (à 5 kills et plus) : 4 tronçons qui ondulent + 2 voiles
---------------------------------------------------------------------------
local LONG_KOI = 5.4
local function creerKoi(f, couleur)
	local k = {}
	for _, nom in ipairs({ "Koi_Tete", "Koi_Corps", "Koi_Hanche", "Koi_Queue", "Koi_Voile_G", "Koi_Voile_D" }) do
		k[nom] = O.cloner(gab, nom, f.dossier, { Color = couleur, Transparency = 1 })
	end
	return k
end
-- cf = milieu de la carpe (avant = -Z) ; lacet / tangage = courbure (radians) répartie sur les articulations
local function poserKoi(f, k, cf, L, onde, courbe, tr)
	local function plier(nom, lacet, tangage) return O.autour(rep[nom] * L, CFrame.Angles(tangage, lacet, 0)) end
	local hanche = plier("Koi_2", onde * 0.8, -courbe)
	local queue = hanche * plier("Koi_3", onde * 1.5, -courbe)
	local function poser(nom, c, transparence)
		O.pose(f, k[nom], c, L)
		-- au-dessus d'un étage vide, ce qui passe sous le plancher ne se voit pas
		local sous = f.creux and f.bulkC[#f.bulkC].Position.Y < f.ySol - 0.2
		O.voir(k[nom], sous and 1 or transparence)
	end
	poser("Koi_Corps", cf, tr)
	poser("Koi_Tete", cf * plier("Koi_1", onde * 0.5, courbe), tr)
	poser("Koi_Hanche", cf * hanche, tr)
	poser("Koi_Queue", cf * queue, tr)
	poser("Koi_Voile_G", cf, math.max(tr, 0.25))
	poser("Koi_Voile_D", cf, math.max(tr, 0.25))
end
local function majKois(f, t)
	local C = f.C
	for i, koi in ipairs(f.kois) do
		local sens = i == 1 and 1 or -1
		local depart, fin = C.BOND, C.PLONGE[i]
		local L = f.longKoi
		if t < depart then
			-- elles tournent autour du bouton, le dos hors de l'eau, et finissent face à face
			local u = seg(t, C.NAGE[1], depart)
			local r = f.rKoi * (1 - 0.12 * math.sin(u * math.pi))
			local a = koi.a0 - (1 - (1 - (1 - u) ^ 1.6)) * math.pi * 1.5
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			local avance = Vector3.new(-math.sin(a), 0, math.cos(a))
			local vers = (avance:Lerp(-d, in2(seg(u, 0.78, 1)))).Unit
			local prof = 0.01 * L + 0.03 * L * math.sin(u * 7 + i) - 0.30 * L * (1 - out3(seg(u, 0, 0.25)))
			local p = Vector3.new(f.fleur.X, f.ySol + prof, f.fleur.Z) + d * r
			poserKoi(f, koi.pieces, CFrame.lookAt(p, p + vers), L, 0.42 * math.sin(t * 17 + i * 2), 0, 0)
		elseif t < fin + 0.12 then
			-- BOND : une parabole par-dessus le bouton, l'une croise l'autre
			local u = seg(t, depart, fin)
			local d = Vector3.new(math.cos(koi.a0), 0, math.sin(koi.a0))
			local cote = Vector3.new(-d.Z, 0, d.X)
			local function place(x)
				local h = 4 * x * (1 - x)
				return Vector3.new(f.fleur.X, f.ySol - 0.12 * L + f.hBond * h, f.fleur.Z) + d * (f.rKoi * (1 - 2 * x)) + cote * (0.62 * math.sin(math.pi * x) + 0.05 * L)
			end
			local x = u + math.max(0, t - fin) / (fin - depart)
			local p = place(x)
			local v = place(x + 0.02) - place(x - 0.02)
			local cf = CFrame.lookAt(p, p + v) * CFrame.Angles(0, 0, sens * 0.7 * math.sin(math.pi * u))
			poserKoi(f, koi.pieces, cf, L, 0.30 * math.sin(t * 22 + i), 0.30 * cloche(u, 0.05, 0.95), seg(t, fin, fin + 0.12))
		else
			for _, e in pairs(koi.pieces) do O.voir(e, 1) end
		end
	end
	-- gerbes d'eau : départ et plongée de chacune
	for i, koi in ipairs(f.kois) do
		local d = Vector3.new(math.cos(koi.a0), 0, math.sin(koi.a0))
		local base = Vector3.new(f.fleur.X, f.ySol + 0.2, f.fleur.Z)
		if t >= C.BOND and O.unique(f, "bond" .. i, 1) then
			f.hGerbe.CFrame = CFrame.new(base + d * f.rKoi)
			emettre(f.gerbe, 16 * f.lod)
		elseif t >= C.PLONGE[i] and O.unique(f, "plonge" .. i, 1) then
			f.hGerbe.CFrame = CFrame.new(base - d * f.rKoi)
			emettre(f.gerbe, 20 * f.lod)
		end
	end
end

---------------------------------------------------------------------------
-- LE CORPS : frappé, il pâlit et se relâche AUSSITÔT (on lit la mort à la première image), est attiré dans l'étang et
-- disparaît quand le bouton est clos
---------------------------------------------------------------------------
local function majCorps(f, t)
	local C = f.C
	if f.cache then return end
	if t >= C.CLOS then
		f.cache = true
		O.cacherCorps(f.modele)
		if f.voile then f.voile:Destroy() f.voile = nil end
		return
	end
	local serre = 1 - 0.42 * doux(seg(t, 0.35, C.CLOS - 0.10)) -- bras ramenés : tout tient dans le bouton
	local tombe = in2(seg(t, 0, 0.32)) * math.max(0, f.bas - f.ySol)
	local leve = 0.35 * doux(seg(t, 0.32, C.CLOS)) - tombe
	local choc = out3(seg(t, 0, 0.14)) -- il part en arrière sous le coup, la tête tombe, puis il flotte
	local rot = CFrame.fromAxisAngle(f.cote, -0.30 * choc * (1 - 0.6 * doux(seg(t, 0.35, C.CLOS)))) * CFrame.Angles(0, 0.7 * doux(seg(t, 0.15, C.CLOS)), 0)
	local glisse = (f.fleur - Vector3.new(f.centre.X, f.fleur.Y, f.centre.Z)) * doux(seg(t, 0.1, 0.6)) + f.away * 0.35 * choc * (1 - doux(seg(t, 0.2, 0.6)))
	for _, m in ipairs(f.corps.membres) do
		if m.p.Parent then
			local d = m.cf0.Position - f.centre
			local place = rot * Vector3.new(d.X * serre, d.Y, d.Z * serre)
			local r = rot * m.cf0.Rotation
			if m.p.Name == "Head" then r = r * CFrame.Angles(-0.55 * choc, 0, 0.2 * choc) end
			table.insert(f.bulkP, m.p)
			table.insert(f.bulkC, CFrame.new(f.centre + glisse + place + HAUT * leve) * r)
		end
	end
	if f.voile then f.voile.FillTransparency = 1 - 0.62 * out3(seg(t, 0, 0.16)) - 0.12 * seg(t, 0.4, C.CLOS) end
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE
---------------------------------------------------------------------------
local function dessiner(f, t)
	local C = f.C
	local fin = seg(t, C.RETRAIT, C.FIN)
	-- trop près de l'œil : tout s'efface (l'effet ne bouche jamais la vue)
	local cam = workspace.CurrentCamera.CFrame.Position
	local dCam = ((cam - f.fleur) * Vector3.new(1, 0, 1)).Magnitude
	local oeil = 0.88 * (1 - seg(dCam, f.H * 0.42 + 0.5, f.H * 0.42 + 8))
	majCorps(f, t)

	-- l'étang et ses ondes
	local r = f.R * out3(seg(t, 0, 0.45)) * (1 - in2(fin))
	O.pose(f, f.eau, CFrame.new(f.etang + HAUT * 0.03) * CFrame.Angles(0, t * 0.10, 0), math.max(r, 0.05))
	O.voir(f.eau, math.max(0.08 + 0.92 * seg(fin, 0.45, 1), oeil))
	for i, o in ipairs(f.ondes) do
		local d = C.ONDES[i]
		local u = seg(t, d[1], d[1] + 0.95)
		if u > 0 and u < 1 then
			O.pose(f, o, CFrame.new(f.etang + HAUT * (0.07 + 0.012 * i)), f.R * d[2] * (0.10 + 0.88 * out3(u)))
			O.voir(o, math.max(0.15 + 0.85 * u * u, oeil))
		else
			O.voir(o, 1)
		end
	end

	-- le lotus géant : monte, se clot, bat, éclot, s'efface
	local bat = pic(t - C.BATTEMENT, 0.07, 0.3)
	local respire = 1.5 * math.sin(t * 9) * seg(t, C.CLOS, C.CLOS + 0.2)
	for _, pe in ipairs(f.petales) do
		local R = pe.rang
		local eclot = outBack(seg(t, C.ECLOSION + R.retard, C.ECLOSION + R.retard + 0.55), 1.1)
		local k, inc, tr
		if R.monte > 5 then
			-- le cœur : visible seulement à l'éclosion
			tr = t < C.ECLOSION - 0.02 and 1 or 0
			k, inc = R.h, R.clos
		else
			local u = seg(t, R.monte + pe.retard, C.CLOS)
			tr = u <= 0 and 1 or 0
			k = R.h * (0.10 + 0.90 * out3(u))
			inc = 82 + (R.clos - 82) * doux(seg(u, 0.12, 1))
		end
		if tr < 1 then
			inc = inc + 5 * bat + respire * (1 - math.min(eclot, 1))
			inc = inc + (pe.ouvert - inc) * eclot
			k = k * (1 + 0.06 * bat) * (1 - (1 - pe.long) * math.clamp(eclot, 0, 1)) * (1 - 0.25 * fin)
			inc = inc + 8 * fin
			local cf = pe.base * CFrame.new(0, -0.05 + 0.095 * f.H * math.clamp(eclot, 0, 1) - 0.4 * fin, R.r * f.H) * CFrame.Angles(math.rad(inc), 0, 0)
			O.pose(f, pe.e, cf, k * f.H)
			-- un pétale ouvert qui vient vers l'œil devient presque invisible, avant de boucher la vue
			local d = math.min((cf * Vector3.new(0, k * f.H, 0) - cam).Magnitude, (cf * Vector3.new(0, k * f.H * 0.5, 0) - cam).Magnitude)
			tr = math.max(doux(fin), oeil, 0.92 * (1 - seg(d, 3.5, 9)))
		end
		O.voir(pe.e, tr)
	end
	local vc = outBack(seg(t, C.ECLOSION, C.ECLOSION + 0.35), 1.6)
	if vc > 0 then
		O.pose(f, f.coeur, CFrame.new(f.fleur + HAUT * 0.085 * f.H * math.min(vc, 1)) * CFrame.Angles(0, t * 0.6, 0), 0.50 * f.H * vc * (1 - 0.3 * fin))
		O.voir(f.coeur, math.max(doux(fin), oeil))
	end

	-- nénuphars puis petits lotus sur le pourtour
	for i, n in ipairs(f.feuilles) do
		local u = outBack(seg(t, 0.28 + 0.06 * i, 0.62 + 0.06 * i), 1.4)
		local flotte = 0.02 * math.sin(t * 3 + i)
		local ferme = 1 - in2(seg(fin, 0.1, 0.9))
		O.pose(f, n.e, CFrame.new(n.p + HAUT * (0.08 + flotte)) * CFrame.Angles(0, n.a, 0), math.max(n.k * u * ferme, 0.02))
		O.voir(n.e, u <= 0 and 1 or math.max(seg(fin, 0.6, 1), oeil))
		if n.lotus then
			local v = outBack(seg(t, n.t, n.t + 0.35), 1.9)
			O.pose(f, n.lotus, CFrame.new(n.p + HAUT * (0.13 + flotte)) * CFrame.Angles(0, n.a * 2 + 1.2 * (1 - math.min(v, 1)), 0), math.max(n.k * 0.86 * v * ferme, 0.02))
			O.voir(n.lotus, v <= 0 and 1 or math.max(seg(fin, 0.6, 1), oeil))
		end
	end

	-- pétales qui retombent en tournoyant et flottent
	for i, l in ipairs(f.libres) do
		local u = seg(t, C.ECLOSION + 0.03 + l.retard, C.ECLOSION + 0.03 + l.retard + l.duree)
		if u > 0 then
			local p = l.de:Lerp(l.vers, out3(u)) + HAUT * (l.haut * 4 * u * (1 - u) * (1 - 0.35 * u))
			local agite = (1 - u) ^ 0.7
			local cf = CFrame.new(p + Vector3.new(0.35 * math.sin(u * 9 + i) * agite, 0, 0.35 * math.cos(u * 8 + i) * agite))
				* CFrame.Angles(l.r1 * agite * 3 + 0.12, l.r2 + 2 * u, l.r1 * agite * 2)
			O.pose(f, l.e, cf, l.k)
			O.voir(l.e, math.max(doux(fin), oeil))
		end
	end

	-- lumière et particules
	local suspens = seg(t, C.CLOS - 0.1, C.ECLOSION)
	f.lum.Brightness = (0.55 * suspens + 0.5 * bat) * (t < C.ECLOSION and 1 or 0) + (C.special and 1.7 or 1.3) * pic(t - C.ECLOSION, 0.04, 0.9)
		+ f.ombre * (1 - fin) * (1.6 * seg(t, 0.12, 0.4) + 2.6 * out3(seg(t, C.ECLOSION, C.ECLOSION + 0.25)))
	if t >= 0.02 and O.unique(f, "ploc", 1) then emettre(f.gerbe, 12 * f.lod) end
	if t >= C.ECLOSION and O.unique(f, "eclosion", 1) then
		emettre(f.eclats, (C.special and 40 or 26) * f.lod)
		emettre(f.lucioles, (C.special and 30 or 16) * f.lod)
		emettre(f.halo, 1)
	end
	local pluie = t >= C.ECLOSION and t < C.RETRAIT
	regler(f.lucioles, pluie and (C.special and 26 or 14) * f.lod or 0)
	regler(f.montent, t >= C.ECLOSION and t < C.ECLOSION + (C.special and 0.8 or 0.45) and (C.special and 46 or 24) * f.lod or 0)
	if C.special then majKois(f, t) end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local C = M.estSpecial(serie) and SPECIAL or NORMAL
	local f = O.finisher(C.special and "FinisherDawnlotusSpecial" or "FinisherDawnlotus", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	f.maj = maj
	local D = f.dossier
	local IMG, TEINTE = COULEURS.images(script, require(ReplicatedStorage.AnimsDawnlotus).IMAGES)

	-- place : hauteur du bouton (plafond), rayon libre autour de la fleur, étang écarté des murs
	local plafond = O.plafond(f, f.centre, 20) + (f.centre.Y - f.ySol)
	local H = math.clamp((f.haut - f.bas) * 1.30, 5.5, 9) * (1 + 0.03 * f.plus)
	f.H = math.min(H, math.max(plafond - 0.3, 3.5))
	local pied = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
	local cF, _, libre = O.placerCercle(f, pied, f.H * 1.15, 0.8)
	f.creux = O.creux(f, pied)
	f.fleur = cF
	local rayon = C.RAYON * (1 + 0.04 * f.plus)
	f.etang, f.R = O.placerCercle(f, cF, rayon, 0)
	if f.R < 2.4 then f.R = math.min(2.4, rayon) end
	local tueur = typeof(posTueur) == "Vector3" and (posTueur - cF) * Vector3.new(1, 0, 1) or nil

	f.eau = O.cloner(gab, "Eau", D, { Reflectance = 0.12, Transparency = 0.08 })
	f.ondes = {}
	for _ = 1, #C.ONDES do table.insert(f.ondes, O.cloner(gab, "Onde", D, { Transparency = 1, Material = Enum.Material.Neon, Color = Color3.fromRGB(255, 214, 178) })) end
	f.coeur = O.cloner(gab, "Coeur_Lotus", D, { Transparency = 1 })

	-- pétales : chacun s'ouvre autant que la place le permet de son côté (murs, tueur tout près)
	f.petales = {}
	for _, R in ipairs(RANGS) do
		for i = 1, R.n do
			local a = (i - 1 + R.decale) / R.n * math.pi * 2
			local d = Vector3.new(math.sin(a), 0, math.cos(a))
			local place = O.libreVers(libre, d) - R.r * f.H - 0.2
			if tueur and tueur.Magnitude > 0.5 and d:Dot(tueur.Unit) > 0.55 then place = math.min(place, tueur.Magnitude - 2 - R.r * f.H) end
			local long = 0.86 * R.h
			local maxi = math.deg(math.asin(math.clamp(place / (long * f.H), 0.02, 1)))
			table.insert(f.petales, {
				e = O.cloner(gab, R.nom, D, { Transparency = 1, Color = C.special and PETALE_DORE or BLANC }), rang = R,
				base = CFrame.new(cF) * CFrame.Angles(0, a, 0), retard = hasard(0, 0.05), long = 0.86,
				ouvert = math.min(R.ouvert + hasard(-6, 0), maxi), -- (jamais plus : son ventre passerait sous l'eau)
			})
		end
	end

	-- nénuphars en couronne, un petit lotus sur les premiers
	f.feuilles = {}
	local nb = f.R < 3.4 and 2 or math.max(3, math.floor(C.NENUPHARS * f.lod + 0.5))
	local a0 = hasard(0, 6)
	for i = 1, nb do
		-- dans les creux entre deux grands pétales ouverts (8 pétales : creux à 22,5° + 45°), jamais dessous
		local a = (math.floor((a0 + i / nb * math.pi * 2) / (math.pi / 4)) + 0.5) * math.pi / 4 + hasard(-0.08, 0.08)
		local k = hasard(1.7, 2.3) * math.min(1, f.R / 6)
		local n = {
			e = O.cloner(gab, "Nenuphar", D, { Transparency = 1 }), a = hasard(0, 6), k = k,
			p = f.etang + Vector3.new(math.cos(a), 0, math.sin(a)) * (f.R - k * 0.62), t = C.PETITS[i] or 99,
		}
		if C.PETITS[i] then n.lotus = O.cloner(gab, "Petit_Lotus", D, { Transparency = 1 }) end
		table.insert(f.feuilles, n)
	end
	f.libres = {}
	for i = 1, math.floor(C.LIBRES * f.lod + 0.5) do
		local a, r = hasard(0, 6.28), hasard(0.35, 0.95) * f.R
		table.insert(f.libres, {
			e = O.cloner(gab, "Petale_Libre", D, { Transparency = 1 }), k = hasard(0.7, 1.15), retard = hasard(0, 0.25),
			duree = hasard(0.75, 1.15), de = cF + HAUT * f.H * 0.45, vers = f.etang + Vector3.new(math.cos(a) * r, 0.12, math.sin(a) * r),
			haut = math.min(hasard(1.2, 3.2), math.max(plafond - f.H * 0.45 - 0.5, 0.2)), r1 = hasard(-1, 1), r2 = hasard(0, 6),
		})
	end

	-- lumière et particules
	local h = O.hote(CFrame.new(cF + HAUT * f.H * 0.42), nil, D)
	-- à l'ombre (hangar), les pétales viraient au violet : la fleur devient une lanterne, lumière plus forte et plus blanche
	f.ombre = O.ombre(f, h.Position)
	local teinte = f.ombre > 0 and Color3.fromRGB(255, 225, 205) or (C.special and OR or Color3.fromRGB(255, 170, 170))
	f.lum = O.lumiereFinisher(f, h, teinte, C.special and 20 or 14)
	local function petales(props)
		local p = {
			Texture = IMG.petale, Color = TEINTE.petale, LightEmission = 0.05, Lifetime = nombre(0.9, 1.6), Speed = nombre(7, 17), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -4, 0), Drag = 3.2, Rotation = nombre(0, 360), RotSpeed = nombre(-220, 220),
			Size = suite(0, 0.3, 0.12, 0.85, 0.8, 0.75, 1, 0.3), Transparency = suite(0, 0, 0.75, 0.1, 1, 1),
		}
		for k, v in pairs(props) do p[k] = v end
		return O.emetteur(h, p)
	end
	local serre = math.clamp(f.R / 6, 0.45, 1.3) -- pièce étroite : les pétales volent moins loin
	f.eclats = petales({ Speed = nombre(9 * serre, 22 * serre), Drag = 2.4 })
	f.montent = petales({ Speed = nombre(6, 14), SpreadAngle = Vector2.new(24, 24), Acceleration = Vector3.new(0, 1.5, 0), Drag = 1.4,
		EmissionDirection = Enum.NormalId.Top })
	f.lucioles = O.emetteur(h, {
		Texture = IMG.lueur, Color = O.couleurs(0, Color3.fromRGB(255, 226, 140), 1, Color3.fromRGB(255, 160, 60)), LightEmission = 0.6,
		Lifetime = nombre(1.0, 1.9), Speed = nombre(1.5 * serre, 6 * serre), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 2.2, 0),
		Drag = 1.6, Size = suite(0, 0, 0.2, 0.42, 0.55, 0.22, 0.75, 0.38, 1, 0), Transparency = suite(0, 0.1, 0.8, 0.3, 1, 1),
	})
	f.halo = O.emetteur(h, {
		Texture = IMG.lueur, Color = ColorSequence.new(C.special and OR or ROSE), LightEmission = 0.5, Lifetime = nombre(0.4, 0.4), Speed = nombre(0, 0),
		Size = suite(0, 2, 0.4, f.H * 1.1, 1, f.H * 1.3), Transparency = suite(0, 0.35, 0.4, 0.6, 1, 1),
	})
	f.hGerbe = O.hote(CFrame.new(cF + HAUT * 0.2), Vector3.new(1.2, 0.2, 1.2), D)
	f.gerbe = O.emetteur(f.hGerbe, {
		Texture = IMG.lueur, Color = ColorSequence.new(EAU), LightEmission = 0.25, EmissionDirection = Enum.NormalId.Top,
		Lifetime = nombre(0.45, 0.85), Speed = nombre(7, 17), SpreadAngle = Vector2.new(32, 32), Acceleration = Vector3.new(0, -34, 0),
		Size = suite(0, 0.34, 1, 0.12), Transparency = suite(0, 0.15, 0.8, 0.35, 1, 1),
	})
	O.retenir(f)
	f.voile = O.voile(f, Color3.fromRGB(255, 196, 214))

	if C.special then
		-- elles bondissent de côté (vu du tueur), dans l'axe le plus dégagé
		local a = math.atan2(f.cote.Z, f.cote.X)
		local meilleur, rMax = a, 0
		for _, e in ipairs({ 0, 0.35, -0.35, 0.8, -0.8, 1.57 }) do
			local d = Vector3.new(math.cos(a + e), 0, math.sin(a + e))
			local r = math.min(O.libreVers(libre, d), O.libreVers(libre, -d))
			if r > rMax + 0.6 then meilleur, rMax = a + e, r end
		end
		f.longKoi = math.min(LONG_KOI * (1 + 0.03 * f.plus), rMax * 0.75)
		f.rKoi = math.clamp(math.min(rMax - 0.6, f.R - 0.4), 1.6, f.H * 0.8)
		f.hBond = math.max(math.min(f.H + 1.6 + 0.12 * f.longKoi, plafond - 0.8 + 0.12 * f.longKoi), 2)
		f.kois = { { pieces = creerKoi(f, BLANC), a0 = meilleur }, { pieces = creerKoi(f, KOI_OR), a0 = meilleur + math.pi } }
	end

	if B.pret(SON[C.SON]) then
		B.jouer(SON[C.SON], 1.05 * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, D)
	else
		B.jouer(O.PSE.WHOOSH, 0.4 * f.volume, 0.6, 1.5, D)
	end
	return f
end

return M
