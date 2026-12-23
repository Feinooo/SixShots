--[[
	SIX SHOTS — FINISHERS DU « RECKONING » (2026-12-22). ModuleScript « FinisherReckoning » dans ReplicatedStorage, lancé par
	Finishers via SkinsPremium. Objets : ReplicatedStorage.ReckoningEffets (blender/reckoning/effets) ; moments :
	docs/reckoning/DIRECTION_ARTISTIQUE.md §8, les sons sont calés dessus (docs/reckoning/CONTRAT_SONS.md).
	  NORMAL « THE WEIGHING » (3,00 s) : une balance géante sort du sol et soulève la victime sur un plateau ; elle hésite,
	    tombe du côté de la faute, l'œil s'ouvre, un maillet s'abat : feuilles d'or et éclats noirs.
	  À 5 KILLS ET PLUS « DAY OF RECKONING » (4,20 s) : un soleil noir s'ouvre, le Juge se dresse derrière la victime, six
	    sceaux se brisent de plus en plus vite, un silence, et la sentence tombe.
	Tout est local, sans collision, à la taille de la place libre (rien ne dépasse derrière un mur) et disparaît à la fin.
]]
local M = {}
local COULEURS = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")) -- (2026-12-23) couleurs à 10 Robux
local Color3 = COULEURS.pour(script)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, cloche, pic, autour = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, hasard, emettre, regler, unique = O.nombre, O.suite, O.hasard, O.emettre, O.regler, O.unique

local SON = { normal = "rbxassetid://111703548735539", special = "rbxassetid://105288408972744" } -- RK_Finisher, RK_Finisher_Special
local B = O.banque("ReckoningFinisher", SON, {}, {})

M.SERIE_SPECIAL = 5
local NORMAL = {
	FIN = 3.00, SON = "normal", MONTE = { 0.15, 0.60 }, CHUTE = 1.25, OEIL = { 1.30, 1.55 }, MAILLET = 1.55, SENTENCE = 1.75, EFFACE = 2.45,
}
local SPECIAL = {
	special = true,
	FIN = 4.20, SON = "special", JUGE = { 0.30, 1.10 }, SCEAUX = { 0.60, 0.80, 1.00, 1.18, 1.34, 1.48 }, LEVE = { 1.60, 2.05 },
	FRAPPE = 2.16, SENTENCE = 2.25, CLOS = { 3.50, 3.80 }, EFFACE = 3.45,
}
M.NORMAL, M.SPECIAL = NORMAL, SPECIAL
-- balance : inclinaison du fléau (degrés, + = la victime descend) au fil du temps
local PESEE = { { 0.55, 0 }, { 0.78, -9 }, { 1.02, 8 }, { 1.12, -3 }, { 1.25, 23 }, { 1.36, 19 }, { 1.48, 22.5 }, { 1.62, 22 }, { 1.75, 22 }, { 2.05, -7 }, { 2.35, 3 }, { 2.65, 0 } }
-- paupières : angle d'ouverture (degrés autour de X, pose du modèle = fermées)
local PAUPIERE_BALANCE = { H = 52, B = -52 }
local PAUPIERE_JUGE = { H = 52, B = -52 }

local LUMIERE = Color3.fromRGB(255, 232, 184)
local BLANC_OR = Color3.fromRGB(255, 246, 222)
local OR = Color3.fromRGB(255, 204, 112)
local OEIL = Color3.fromRGB(176, 138, 78) -- (néon plus sombre : la pupille reste visible, le halo ne la mange pas)
local BLANC = Color3.new(1, 1, 1)
local HAUT = Vector3.yAxis
local PLAT = Vector3.new(1, 0, 1)

function M.estSpecial(serie) return (tonumber(serie) or 0) >= M.SERIE_SPECIAL end
function M.eclat(serie) return M.estSpecial(serie) and SPECIAL.SENTENCE or NORMAL.SENTENCE end

local gab, rep
local function charger()
	if not gab then gab, rep = O.gabarits(COULEURS.objets(script, "ReckoningEffets")) end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("ReckoningEffets", 20) then
		task.wait(1)
		pcall(charger)
		pcall(O.precharger, COULEURS.objets(script, "ReckoningEffets"), require(ReplicatedStorage.AnimsReckoning).IMAGES)
	end
end)

local function courbe(cles, t)
	if t <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if t <= b[1] then return a[2] + (b[2] - a[2]) * doux(seg(t, a[1], b[1])) end
	end
	return cles[#cles][2]
end
-- repère debout dont l'avant (-Z) regarde dans la direction d (à plat)
local function debout(p, d) return CFrame.lookAt(p, p + d) end
local function centreDe(nom) return gab[nom] and gab[nom].rel.Position or Vector3.zero end

---------------------------------------------------------------------------
-- DÉBRIS : feuilles d'or qui montent, éclats de marbre qui retombent (quelques vraies pièces + des particules)
---------------------------------------------------------------------------
local function creerDebris(f, nOr, nMarbre)
	f.debris = {}
	for i = 1, math.floor((nOr + nMarbre) * f.lod + 0.5) do
		local estOr = i <= nOr * f.lod
		local a = hasard(0, 6.28)
		table.insert(f.debris, {
			e = O.cloner(gab, estOr and "Feuille_Or" or "Eclat_Marbre", f.dossier, { Transparency = 1 }), estOr = estOr,
			k = estOr and hasard(0.45, 0.85) or hasard(0.35, 0.75), d = Vector3.new(math.cos(a), 0, math.sin(a)), r = hasard(0.8, 2.8) * f.serre,
			v = estOr and hasard(2.6, 6.5) or hasard(5, 11), r1 = hasard(-5, 5), r2 = hasard(-5, 5), retard = estOr and hasard(0, 0.4) or 0, h = hasard(-1.5, 1.5),
		})
	end
end
local function majDebris(f, t, t0, fin, oeil)
	for _, d in ipairs(f.debris) do
		local u = t - t0 - d.retard
		if u > 0 then
			local p
			if d.estOr then
				p = d.d * (d.r * out3(math.min(u / 0.7, 1)) + 0.25 * math.sin(u * 4 + d.r1)) + HAUT * (d.h + math.min(d.v * u * 0.75, f.libreHaut))
			else
				p = d.d * (d.r * 1.6 * out3(math.min(u / 0.9, 1))) + HAUT * (d.h + d.v * u - 13 * u * u)
			end
			p += f.cible
			if p.Y < f.ySol + 0.12 then p = Vector3.new(p.X, f.ySol + 0.12, p.Z) end
			local tourne = d.estOr and u or math.min(u, 0.9)
			O.pose(f, d.e, CFrame.new(p) * CFrame.Angles(d.r1 * tourne, d.r2 * tourne, d.r1), d.k)
			O.voir(d.e, math.max(d.estOr and seg(u, 0.7, 1.25) or fin, oeil))
		end
	end
end

local function sentence(f, force)
	emettre(f.eclair, 2)
	emettre(f.choc, 1)
	emettre(f.feuilles, 34 * force * f.lod)
	emettre(f.etincelles, 26 * force * f.lod)
	emettre(f.poussiere, 12 * force * f.lod)
end

---------------------------------------------------------------------------
-- LE CORPS : figé dans la lumière, porté par `cf`, caché à la sentence
---------------------------------------------------------------------------
local function majCorps(f, t, cf)
	if f.cache then return end
	if t >= f.C.SENTENCE then
		f.cache = true
		O.cacherCorps(f.modele)
		if f.voile then f.voile:Destroy() f.voile = nil end
		return
	end
	O.bougerCorps(f, cf)
	if f.voile then
		local v = 0.35 * pic(t, 0.05, 0.5) + 0.28 * seg(t, 0.2, 0.6) + 0.35 * in2(seg(t, f.C.SENTENCE - 0.3, f.C.SENTENCE))
		f.voile.FillTransparency = 1 - v
	end
end

---------------------------------------------------------------------------
-- NORMAL : LA PESÉE
---------------------------------------------------------------------------
local function preparerPesee(f, libre, plafond)
	local D = f.dossier
	local pivot, cG, cD = rep.Fleau, rep.Crochet_G, rep.Crochet_D
	local bras = math.abs(cD.X - cG.X) / 2
	local gp = gab.Balance_Plateau
	local chute = -(gp.rel.Position.Y - gp.taille.Y / 2) -- du crochet au fond du plateau
	f.cG, f.cD, f.pivot = cG, cD, pivot
	-- de quel côté mettre la balance ? celui qui a le plus de place
	local lG, lD = O.libreVers(libre, f.cote), O.libreVers(libre, -f.cote)
	local cote = lG >= lD and f.cote or -f.cote
	local place = math.max(lG, lD)
	f.K = math.clamp(math.min(13 * (1 + 0.02 * f.plus), place / (2 * bras + 0.20), (plafond - 0.5) / 0.92), 6, 14) -- 0,92 : hauteur du bout du fléau penché
	local K = f.K
	local rmax = math.rad(23)
	-- le pied s'enfonce dans le sol juste assez pour que le plateau de la victime TOUCHE le sol quand il tombe
	local hPlat = (cG.Y - chute) * K
	f.enfonce = f.creux and 0 or math.max(hPlat - bras * K * math.sin(rmax) - 0.08, 0)
	f.base = Vector3.new(f.centre.X, f.ySol, f.centre.Z) + cote * bras * K * math.cos(rmax)
	-- avant de la balance vers le tueur ; la victime est sur le crochet G ou D selon le côté
	f.cadreB = debout(Vector3.zero, -f.away)
	local local_ = f.cadreB:VectorToObjectSpace(-cote)
	f.surD = (local_.X > 0) == (cD.X > cG.X)
	f.versBas = (local_.X > 0) and -1 or 1 -- sens de rotation qui fait descendre la victime
	f.chute = chute * K
	f.balance = {}
	for _, nom in ipairs({ "Balance_Pied", "Balance_Fleau", "Balance_Paupiere_H", "Balance_Paupiere_B", "Lueur_Balance_Oeil" }) do
		f.balance[nom] = O.cloner(gab, nom, D, { Transparency = 1 })
	end
	f.balance.Lueur_Balance_Oeil.p.Material = Enum.Material.Neon
	f.balance.Lueur_Balance_Oeil.p.Color = OEIL
	f.plateaux = { O.cloner(gab, "Balance_Plateau", D, { Transparency = 1 }), O.cloner(gab, "Balance_Plateau", D, { Transparency = 1 }) }
	-- le maillet tombe dans l'axe le plus dégagé derrière la victime
	local meilleur, dist = f.away, -1
	for _, a in ipairs({ 0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2 }) do
		local d = CFrame.Angles(0, a, 0) * f.away
		local l = O.libreVers(libre, d) - math.abs(a)
		if l > dist + 0.5 then meilleur, dist = d, l end
	end
	f.dMaillet = meilleur
	f.kM = math.clamp(math.min(8.5, dist), 4, 8.5)
	f.leveM = math.min(math.rad(78), math.asin(math.clamp((plafond - 3) / f.kM, 0.2, 1)))
end
local function majPesee(f, t, oeil)
	local C, K = f.C, f.K
	local fin = seg(t, C.EFFACE, C.FIN)
	local monte = outBack(seg(t, C.MONTE[1], C.MONTE[2]), 0.9)
	local tr = math.max(f.apparait(t, C.MONTE[1]), f.disparait(fin), oeil)
	local inc = math.rad(courbe(PESEE, t)) * f.versBas
	local cf = CFrame.new(f.base + HAUT * (-f.enfonce - K * 0.95 * f.sous * ((1 - monte) + in2(fin)))) * f.cadreB
	local B_ = f.balance
	O.pose(f, B_.Balance_Pied, cf, K)
	local cfF = cf * autour(f.pivot * K, CFrame.Angles(0, 0, inc))
	O.pose(f, B_.Balance_Fleau, cfF, K)
	local ouvre = outBack(seg(t, C.OEIL[1], C.OEIL[2]), 1.3) * (1 - doux(seg(t, C.EFFACE - 0.2, C.EFFACE + 0.1)))
	local axe = centreDe("Lueur_Balance_Oeil") * K
	O.pose(f, B_.Balance_Paupiere_H, cfF * autour(axe, CFrame.Angles(math.rad(PAUPIERE_BALANCE.H) * ouvre, 0, 0)), K)
	O.pose(f, B_.Balance_Paupiere_B, cfF * autour(axe, CFrame.Angles(math.rad(PAUPIERE_BALANCE.B) * ouvre, 0, 0)), K)
	O.pose(f, B_.Lueur_Balance_Oeil, cfF, K)
	for nom, e in pairs(B_) do O.voir(e, (nom == "Lueur_Balance_Oeil" and ouvre < 0.03) and 1 or tr) end
	-- plateaux : ils restent d'aplomb et se balancent un peu
	local choc = pic(t - C.CHUTE, 0.03, 0.4)
	local victime
	for i, c in ipairs({ f.cG, f.cD }) do
		local crochet = cfF * (c * K)
		local ball = 0.07 * math.sin(t * 7 + i * 2) * (1 - seg(t, 1.3, 1.6)) + (i == 1 and 0.12 or -0.12) * choc * math.sin(t * 20)
		local cfP = CFrame.new(crochet) * f.cadreB * CFrame.Angles(0, 0, ball)
		O.pose(f, f.plateaux[i], cfP, K)
		O.voir(f.plateaux[i], tr)
		if (i == 2) == f.surD then victime = cfP * Vector3.new(0, -f.chute, 0) end
	end
	-- la victime : figée, puis posée sur son plateau
	local pieds = Vector3.new(f.centre.X, f.bas, f.centre.Z)
	local pose = pieds:Lerp(victime + HAUT * 0.12, doux(seg(t, C.MONTE[1] + 0.12, C.MONTE[2])))
	f.cible = pose + HAUT * (f.haut - f.bas) * 0.5
	majCorps(f, t, CFrame.new(pose - pieds) * CFrame.Angles(0, 0, 0.05 * math.sin(t * 6)))

	-- le maillet : grand arc depuis le ciel, il s'arrête sur la victime, rebondit, s'efface
	if t > C.MAILLET - 0.12 and t < C.SENTENCE + 0.55 then
		local sol = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
		local u = in2(seg(t, C.MAILLET, C.SENTENCE))
		local a = f.leveM * (1 - u) + 0.16 * cloche(t, C.SENTENCE, C.SENTENCE + 0.22)
		local k = f.kM
		local hT = gab.Maillet_Tete.taille.Y * k * 0.5
		local cfM = debout(sol + HAUT * (hT + 0.1) + f.dMaillet * k, -f.dMaillet) * CFrame.Angles(a, 0, 0) * CFrame.new(0, 0, -k)
		local trM = math.max(1 - seg(t, C.MAILLET - 0.12, C.MAILLET + 0.03), seg(t, C.SENTENCE + 0.2, C.SENTENCE + 0.5), oeil)
		for _, e in ipairs(f.maillet) do
			O.pose(f, e, cfM, k)
			O.voir(e, trM)
		end
	else
		for _, e in ipairs(f.maillet) do O.voir(e, 1) end
	end
	if t >= C.MONTE[1] and unique(f, "sol", 1) then emettre(f.poussiere, 9 * f.lod) end
	if t >= C.CHUTE and unique(f, "plateau", 1) then
		emettre(f.poussiere, 12 * f.lod)
		emettre(f.choc, 1)
	end
	if t >= C.SENTENCE and unique(f, "sentence", 1) then sentence(f, 1) end
	majDebris(f, t, C.SENTENCE, fin, oeil)
	-- à l'ombre, le marbre blanc devient bleu : sa propre lumière le garde blanc (f.ombre = 0 au soleil)
	local jour = f.ombre * seg(t, C.MONTE[1], C.MONTE[2]) * (1 - fin)
	f.lum.Brightness = f.force * (1.2 * pic(t, 0.05, 0.4) + 0.9 * ouvre + 2.0 * pic(t - C.SENTENCE, 0.03, 0.45)) + 0.8 * jour -- (plus fort, la sentence blanchissait l'écran de près)
	regler(f.montent, t >= C.SENTENCE and t < C.EFFACE and 22 * f.lod or 0)
end

---------------------------------------------------------------------------
-- À 5 KILLS ET PLUS : LE JOUR DU JUGEMENT
---------------------------------------------------------------------------
local JUGE = { "Juge_Robe", "Juge_Capuchon", "Juge_Etole", "Juge_Bras_G", "Juge_Epaule_D", "Juge_Bras_D", "Juge_Paupiere_H", "Juge_Paupiere_B", "Lueur_Juge_Oeil" }
local function preparerJuge(f, libre, plafond)
	local D = f.dossier
	-- sa taille : tout ce qui tient entre les murs (0,57 : sa profondeur derrière la victime ; 0,56 : ses bras et sa robe de
	-- chaque côté ; 1,16 : le haut du soleil noir). Vu de près, il est plus petit : il ne bouche jamais tout l'écran
	local pied = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
	local dCam = ((workspace.CurrentCamera.CFrame.Position - f.centre) * PLAT).Magnitude
	local function tient(d, H)
		local l = Vector3.new(-d.Z, 0, d.X) * (0.56 * H)
		local c = pied + d * (0.27 * H)
		if not O.libre(f, c + HAUT * 1.2, c + HAUT * (1.12 * H)) then return false end
		for _, x in ipairs({ 0.75, 0.4, 0.1, 0.95 }) do
			local h = HAUT * math.clamp(x * H, 1.2, math.max(plafond - 0.5, 1.2))
			if not (O.libre(f, pied + h, pied + h + d * (0.57 * H + 0.2)) and O.libre(f, c + h, c + h + l) and O.libre(f, c + h, c + h - l)
				and O.libre(f, pied + h, pied + h + l) and O.libre(f, pied + h, pied + h - l)) then return false end
		end
		return true
	end
	local H_MIN = 5.5
	local function taille(a)
		local d = CFrame.Angles(0, a, 0) * f.away
		local l = O.libreVers(libre, d)
		local haut = math.min(22 * (1 + 0.02 * f.plus), 6 + 0.9 * dCam * (1 - 0.4 * math.abs(math.sin(a))), (l - 0.3) / 0.57, (plafond - 0.6) / 1.16)
		if haut <= H_MIN then return H_MIN, d, l end
		if tient(d, haut) then return haut, d, l end
		local bas = H_MIN
		for _ = 1, 5 do
			local m = (bas + haut) / 2
			if tient(d, m) then bas = m else haut = m end
		end
		return bas, d, l
	end
	-- sa direction : derrière la victime (vu du tueur), ou là où il peut être bien plus grand si un mur le serre
	local dist
	f.H, f.dJuge, dist = taille(0)
	if f.H < 13 then
		for _, a in ipairs({ 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.6, -1.6 }) do
			local H, d, l = taille(a)
			if H * (1 - 0.12 * math.abs(a)) > f.H + 0.5 then f.H, f.dJuge, dist = H, d, l end
		end
	end
	local H = f.H
	f.recul = 0.27 * H
	f.juge = {}
	for _, nom in ipairs(JUGE) do f.juge[nom] = O.cloner(gab, nom, D, { Transparency = 1 }) end
	f.juge.Lueur_Juge_Oeil.p.Material = Enum.Material.Neon
	f.juge.Lueur_Juge_Oeil.p.Color = OEIL
	-- le bras qui frappe : de l'épaule vers la victime
	local ep, main = rep.Epaule_D * H, rep.Main_D * H
	local cible = Vector3.new(0, (f.haut - f.bas) * 0.25 + math.max(f.bas - f.ySol, 0), -f.recul) - ep -- (en l'air : il frappe là où elle est)
	local plat = math.sqrt(cible.X * cible.X + cible.Z * cible.Z)
	f.aFrappe = math.atan2(cible.Y, plat)
	f.lacet = math.atan2(-cible.X, -cible.Z)
	f.kM = math.max((cible.Magnitude - (main - ep).Magnitude) / 0.80, 0.30 * H)
	-- sous un plafond, il lève le maillet moins haut (la tête ne doit pas ressortir à l'étage)
	local coude = rep.Coude_D * H
	local function hauteur(a)
		local c = autour(ep, CFrame.Angles(a, 0, 0)) * autour(coude, CFrame.Angles(0.67, 0, 0)) * CFrame.new(main) * CFrame.new(0, 0, -0.80 * f.kM)
		return c.Y + 0.40 * f.kM
	end
	f.aHaut = math.rad(76)
	while f.aHaut > 0 and hauteur(f.aHaut) > plafond - 0.3 do f.aHaut -= math.rad(3) end
	-- le soleil noir s'ouvre derrière la victime ; le Juge se dresse devant : sa tête l'éclipse
	f.rAstre = math.min(0.36 * H, (plafond - 0.3 - 0.92 * H) / 1.3)
	if f.rAstre > 0.12 * H then
		local p = Vector3.new(f.centre.X, f.ySol, f.centre.Z) + HAUT * (0.92 * H) + f.dJuge * math.min(0.50 * H, dist - 0.4)
		f.cfAstre = CFrame.lookAt(p, p - f.dJuge - HAUT * 0.10) * CFrame.Angles(math.rad(90), 0, 0)
		f.astre = O.cloner(gab, "Astre", D, { Transparency = 1 })
		f.couronne = O.cloner(gab, "Lueur_Couronne", D, { Transparency = 1, Material = Enum.Material.Neon, Color = BLANC_OR })
		f.disque = O.piece(Vector3.new(0.1, 1, 1), CFrame.new(0, -5000, 0), BLANC_OR, Enum.Material.Neon, D, Enum.PartType.Cylinder)
		f.disque.Transparency = 1
	end
	f.hColonne = math.min(plafond, H * 1.35)
	local hC = O.hote(CFrame.new(f.centre.X, f.ySol, f.centre.Z), Vector3.one * 0.2, D)
	local aB, aH = Instance.new("Attachment"), Instance.new("Attachment")
	aB.Position, aH.Position = Vector3.new(0, 0.05, 0), Vector3.new(0, f.hColonne, 0)
	aB.Parent, aH.Parent = hC, hC
	f.hoteColonne = hC
	f.colonne = Instance.new("Beam")
	f.colonne.Attachment0, f.colonne.Attachment1 = aB, aH
	f.colonne.FaceCamera, f.colonne.Segments = true, 1
	f.colonne.Texture, f.colonne.TextureMode, f.colonne.TextureLength, f.colonne.TextureSpeed = f.IMG.rayon, Enum.TextureMode.Stretch, 1, 0
	f.colonne.Color, f.colonne.LightEmission, f.colonne.LightInfluence = ColorSequence.new(BLANC_OR, LUMIERE), 0.8, 0
	f.colonne.Transparency = NumberSequence.new(1)
	f.colonne.Parent = hC
	-- six sceaux en couronne autour de la victime
	f.sceaux = {}
	local r = math.clamp(math.min(f.rLibre - 0.8, 3.7), 1.8, 3.7)
	for i = 1, 6 do
		local a = (i - 1) / 6 * math.pi * 2 + 0.5
		local d = (f.cote * math.cos(a) + f.away * math.sin(a))
		local s = { e = O.cloner(gab, "Sceau", D, { Transparency = 1 }), d = d, eclats = {}, h = 0.35 * math.sin(a * 2) }
		s.r = r
		for j = 1, 4 do s.eclats[j] = O.cloner(gab, "Sceau_Eclat_" .. j, D, { Transparency = 1 }) end
		table.insert(f.sceaux, s)
	end
	f.hCire = O.hote(CFrame.new(f.centre), Vector3.one * 0.6, D)
	f.cire = O.emetteur(f.hCire, {
		Texture = f.IMG.cire, Color = f.TEINTE.cire, LightEmission = 0, Lifetime = nombre(0.4, 0.8), Speed = nombre(4, 11), SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, -26, 0), Rotation = nombre(0, 360), RotSpeed = nombre(-400, 400),
		Size = suite(0, 0.30, 1, 0.12), Transparency = suite(0, 0, 0.8, 0, 1, 1),
	})
end
local function majJuge(f, t, oeil)
	local C, H = f.C, f.H
	local fin = seg(t, C.EFFACE, C.FIN)
	-- il se dresse derrière la victime, en sortant du sol
	local monte = doux(seg(t, C.JUGE[1], C.JUGE[2]))
	local leve = doux(seg(t, C.LEVE[1], C.LEVE[2]))
	local frappe = in2(seg(t, C.FRAPPE, C.SENTENCE))
	local sol = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
	local penche = -0.05 * leve * (1 - frappe) + 0.09 * frappe * (1 - 0.6 * seg(t, 2.5, 3.2))
	local cf = debout(sol + f.dJuge * f.recul + HAUT * (-H * 1.02 * f.sous * ((1 - monte) + in2(fin))), -f.dJuge) * CFrame.Angles(-penche, 0, 0)
	local tr = math.max(f.apparait(t, C.JUGE[1]), f.disparait(fin), oeil)
	local ouvre = outBack(seg(t, 0.95, 1.25), 1.2) * (1 - doux(seg(t, C.CLOS[1], C.CLOS[2])))
	local axeO = centreDe("Lueur_Juge_Oeil") * H
	local repos = math.rad(-32)
	local haut = f.aHaut
	local a = repos + (haut - repos) * leve
	a = a + (f.aFrappe - a) * frappe + 0.20 * cloche(t, C.SENTENCE, C.SENTENCE + 0.30)
	local ep, coude, main = rep.Epaule_D * H, rep.Coude_D * H, rep.Main_D * H
	local cfEp = cf * autour(ep, CFrame.Angles(0, f.lacet * math.max(leve, frappe), 0) * CFrame.Angles(a, 0, 0))
	local cfBr = cfEp * autour(coude, CFrame.Angles(0.55 * leve * (1 - frappe) + 0.12, 0, 0))
	for nom, e in pairs(f.juge) do
		local c = cf
		if nom == "Juge_Epaule_D" then c = cfEp
		elseif nom == "Juge_Bras_D" then c = cfBr
		elseif nom == "Juge_Paupiere_H" then c = cf * autour(axeO, CFrame.Angles(math.rad(PAUPIERE_JUGE.H) * ouvre, 0, 0))
		elseif nom == "Juge_Paupiere_B" then c = cf * autour(axeO, CFrame.Angles(math.rad(PAUPIERE_JUGE.B) * ouvre, 0, 0)) end
		O.pose(f, e, c, H)
		O.voir(e, (nom == "Lueur_Juge_Oeil" and ouvre < 0.03) and 1 or tr)
	end
	local cfM = cfBr * CFrame.new(main) * CFrame.new(0, 0, -0.80 * f.kM)
	for _, e in ipairs(f.maillet) do
		O.pose(f, e, cfM, f.kM)
		-- (il se forme dans la main déjà levée : au repos, il passerait devant l'œil d'un tueur proche)
		O.voir(e, math.max(tr, 1 - seg(leve, 0.35, 0.75), seg(t, C.SENTENCE + 0.5, C.SENTENCE + 0.9)))
	end
	-- le soleil noir : s'ouvre, puis devient blanc à la sentence
	if f.astre then
		local o = outBack(seg(t, 0, 0.45), 1.1)
		local blanc = seg(t, C.SENTENCE, C.SENTENCE + 0.10)
		local ferme = 1 - in2(fin)
		local r = math.max(f.rAstre * o * ferme * (1 + 0.10 * pic(t - C.SENTENCE, 0.05, 0.6)), 0.05)
		O.pose(f, f.astre, f.cfAstre, r)
		O.voir(f.astre, math.max(blanc, seg(fin, 0.8, 1)))
		O.pose(f, f.couronne, f.cfAstre * CFrame.Angles(0, t * 0.35, 0), r * (1 + 0.03 * math.sin(t * 11)))
		O.voir(f.couronne, math.max(0.05, seg(fin, 0.8, 1)))
		f.disque.Size = Vector3.new(0.1, r * 2, r * 2)
		f.disque.CFrame = f.cfAstre * CFrame.Angles(0, 0, math.rad(90))
		f.disque.Transparency = math.max(1 - blanc, seg(fin, 0.8, 1))
	end
	-- cône de lumière sur la victime
	local lum = 0.42 * seg(t, 0.05, 0.4) * (1 - seg(t, 2.05, 2.12)) + 0.8 * pic(t - C.SENTENCE, 0.03, 0.55)
	lum = math.min(lum, 1 - oeil)
	local dC = 7.5 * (1 + 0.6 * pic(t - C.SENTENCE, 0.05, 0.6)) * f.serre
	f.colonne.Enabled = lum > 0.005
	f.colonne.Width0, f.colonne.Width1 = dC, dC * 0.55
	f.colonne.Transparency = suite(0, 1 - lum * 0.8, 0.12, 1 - lum, 0.6, 1 - lum * 0.6, 1, 1)
	-- la victime, soulevée dans la lumière
	local levee = 1.5 * doux(seg(t, 0.15, 1.1))
	local tremble = 0.03 * seg(t, 0.6, 2) * math.sin(t * 47)
	local reste = f.tire * (doux(seg(t, 0.10, 0.75)) - 1) -- (contre un mur : encore en chemin vers la place libre)
	f.cible = f.centre + reste + HAUT * levee
	if t < 0.9 then f.hoteColonne.CFrame = CFrame.new(sol + reste) end
	majCorps(f, t, CFrame.new(reste + Vector3.new(tremble, levee, 0)) * CFrame.Angles(0.10 * seg(t, 0.3, 1.2), 0, 0) * CFrame.new(f.tire))
	-- les six sceaux (ceux qui passent tout près de l'œil du tueur s'effacent : ils ne bouchent jamais la vue)
	local cam = workspace.CurrentCamera.CFrame.Position
	for i, s in ipairs(f.sceaux) do
		local casse = C.SCEAUX[i]
		local vient = outBack(seg(t, 0.12 + 0.05 * i, 0.38 + 0.05 * i), 1.5)
		local rayon = s.r * (1.25 - 0.25 * vient)
		local p = f.cible + s.d * rayon + HAUT * (s.h + 0.12 * math.sin(t * 3 + i))
		local c = CFrame.lookAt(p, p + s.d * 1)
		local oeil = math.max(oeil, 1 - seg((cam - p).Magnitude, 4, 8.5))
		if t < casse then
			O.pose(f, s.e, c * CFrame.Angles(0, 0, 0.05 * math.sin(t * 40) * seg(t, casse - 0.15, casse)), math.max(1.5 * vient, 0.02))
			O.voir(s.e, vient <= 0 and 1 or oeil)
		else
			O.voir(s.e, 1)
			if unique(f, "sceau" .. i, 1) then
				f.hCire.CFrame = CFrame.new(p)
				emettre(f.cire, 12 * f.lod)
			end
			local u = t - casse
			for j, e in ipairs(s.eclats) do
				if u < 0.7 then
					local dir = c:VectorToWorldSpace(gab["Sceau_Eclat_" .. j].rel.Position)
					dir = dir.Magnitude > 1e-3 and dir.Unit or HAUT
					O.pose(f, e, CFrame.new(dir * (3.2 * u) + s.d * (1.6 * u) - HAUT * (9 * u * u)) * c * CFrame.Angles(u * (j - 2.5) * 3, u * 4, u * (j % 2 == 0 and 5 or -5)), 1.5)
					O.voir(e, math.max(seg(u, 0.35, 0.7), oeil))
				else
					O.voir(e, 1)
				end
			end
		end
	end
	if t >= C.JUGE[1] and unique(f, "dresse", 1) then
		f.hSol.CFrame = CFrame.new(sol + f.dJuge * f.recul + HAUT * 0.4)
		emettre(f.poussiere, 16 * f.lod)
	end
	if t >= C.SENTENCE and unique(f, "sentence", 1) then
		f.hSol.CFrame = CFrame.new(sol + HAUT * 0.4)
		sentence(f, 1.6)
	end
	if t >= C.SENTENCE + 0.12 and unique(f, "onde2", 1) then emettre(f.choc, 1) end
	majDebris(f, t, C.SENTENCE, fin, oeil)
	regler(f.montent, t >= C.SENTENCE and t < C.EFFACE and 40 * f.lod or 0)
	local jour = f.ombre * seg(t, C.JUGE[1], C.JUGE[2]) * (1 - fin)
	f.lum.Brightness = f.force * (0.8 * seg(t, 0.05, 0.4) * (1 - seg(t, 2.05, 2.12)) + 2.2 * pic(t - C.SENTENCE, 0.03, 0.5)) + 0.8 * jour
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE / DÉMARRAGE
---------------------------------------------------------------------------
local function dessiner(f, t)
	-- trop près de l'œil : tout s'efface (l'effet ne bouche jamais la vue)
	local cam = workspace.CurrentCamera.CFrame.Position
	local oeil = 0.85 * (1 - seg(((cam - f.centre) * PLAT).Magnitude, 2.2, 4.8))
	if f.C.special then majJuge(f, t, oeil) else majPesee(f, t, oeil) end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local C = M.estSpecial(serie) and SPECIAL or NORMAL
	local f = O.finisher(C.special and "FinisherReckoningSpecial" or "FinisherReckoning", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	f.maj = maj
	local D = f.dossier
	local IMG, TEINTE = COULEURS.images(script, require(ReplicatedStorage.AnimsReckoning).IMAGES)
	f.IMG, f.TEINTE = IMG, TEINTE
	local pied = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
	local _, r, libre = O.placerCercle(f, pied, 14, 0)
	f.tire = Vector3.zero
	if C.special then
		-- contre un mur ou dans un angle, la lumière tire la victime vers la place libre (5 studs au plus) : le Juge a besoin
		-- de se dresser entre elle et le mur
		local dCam = ((workspace.CurrentCamera.CFrame.Position - f.centre) * PLAT).Magnitude
		local recule = math.clamp(8 - O.libreVers(libre, f.away), 0, math.clamp(math.min(O.libreVers(libre, -f.away) - 1.5, dCam - 7), 0, 5))
		local g, d = O.libreVers(libre, -f.cote), O.libreVers(libre, f.cote)
		local ecart = g + d >= 14 and math.max(0, 7 - g) - math.max(0, 7 - d) or (d - g) / 2
		local tire = f.cote * math.clamp(ecart, -5, 5) - f.away * recule
		if tire.Magnitude > 0.5 and O.libre(f, f.centre, f.centre + tire * 1.15) then
			f.tire, f.centre, pied = tire, f.centre + tire, pied + tire
			_, r, libre = O.placerCercle(f, pied, 14, 0)
		end
	end
	f.cible = f.centre
	local plafond = O.plafond(f, f.centre, 40) + (f.centre.Y - f.ySol)
	f.rLibre = r
	f.serre = math.clamp(r / 5, 0.45, 1)
	f.libreHaut = math.max(plafond - (f.haut - f.ySol), 0.5)

	f.maillet = {}
	for _, nom in ipairs({ "Maillet_Tete", "Maillet_Manche", "Lueur_Maillet" }) do
		local e = O.cloner(gab, nom, D, { Transparency = 1 })
		if nom == "Lueur_Maillet" then e.p.Material, e.p.Color = Enum.Material.Neon, LUMIERE end
		table.insert(f.maillet, e)
	end
	local h = O.hote(CFrame.new(f.centre), Vector3.new(1.6, 2.4, 1.6), D)
	f.creux = O.creux(f, pied)
	f.lum = O.lumiereFinisher(f, h, LUMIERE, C.special and 26 or 17)
	f.ombre = O.ombre(f, f.centre)
	f.force = f.ombre > 0 and 1 or 0.16 -- en plein soleil, le marbre et le sol clairs brûleraient
	-- la balance et le Juge sortent du sol et y retournent ; au-dessus d'un étage vide, ils apparaissent en fondu, sur place
	-- (rien ne doit se voir sous le plancher)
	f.sous = f.creux and 0 or 1
	function f.apparait(t, debut) return f.creux and 1 - doux(seg(t, debut, debut + 0.4)) or (t < debut and 1 or 0) end
	function f.disparait(fin) return f.creux and doux(fin) or seg(fin, 0.8, 1) end
	f.hSol = O.hote(CFrame.new(pied + HAUT * 0.4), Vector3.new(3, 0.3, 3) * f.serre, D)
	f.eclair = O.emetteur(h, {
		Texture = IMG.eclair, Color = TEINTE.eclair, LightEmission = 0.6, Lifetime = nombre(0.18, 0.24), Speed = nombre(0, 0), Rotation = nombre(-10, 10), ZOffset = 1,
		Size = suite(0, 4, 0.25, C.special and 17 or 11, 1, C.special and 19 or 12.5), Transparency = suite(0, 0, 0.5, 0.2, 1, 1),
	})
	-- onde de choc à plat sur le sol, jamais plus large que la place libre
	f.choc = O.emetteur(f.hSol, {
		Texture = IMG.choc, Color = ColorSequence.new(BLANC_OR, OR), LightEmission = 0.5, Lifetime = nombre(0.55, 0.55), Speed = nombre(0.02, 0.02),
		EmissionDirection = Enum.NormalId.Top, Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		Size = suite(0, 1, 0.4, r * 1.3, 1, r * 1.9), Transparency = suite(0, 0.1, 0.5, 0.35, 1, 1),
	})
	local function feuilles(props)
		local p = {
			Texture = IMG.feuille, Color = TEINTE.feuille, LightEmission = 0.12, Lifetime = nombre(0.9, 1.7), Speed = nombre(6 * f.serre, 16 * f.serre), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, 3, 0), Drag = 3, Rotation = nombre(0, 360), RotSpeed = nombre(-260, 260),
			Size = suite(0, 0.15, 0.12, 0.62, 0.8, 0.5, 1, 0), Transparency = suite(0, 0, 0.8, 0.1, 1, 1),
		}
		for k, v in pairs(props) do p[k] = v end
		return O.emetteur(h, p)
	end
	f.feuilles = feuilles({})
	f.montent = feuilles({ Speed = nombre(3, 8), SpreadAngle = Vector2.new(22, 22), EmissionDirection = Enum.NormalId.Top, Drag = 1.2 })
	f.etincelles = O.emetteur(h, {
		Texture = IMG.lueur, Color = ColorSequence.new(BLANC_OR, OR), LightEmission = 0.7, Lifetime = nombre(0.35, 0.8), Speed = nombre(12 * f.serre, 30 * f.serre),
		SpreadAngle = Vector2.new(180, 180), Drag = 4, Size = suite(0, 0.6, 1, 0.05), Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
	})
	f.poussiere = O.emetteur(f.hSol, {
		Texture = "rbxasset://textures/particles/smoke_main.dds", Color = ColorSequence.new(Color3.fromRGB(200, 198, 206)), LightEmission = 0,
		Lifetime = nombre(0.6, 1.2), Speed = nombre(2 * f.serre, 7 * f.serre), SpreadAngle = Vector2.new(75, 75), EmissionDirection = Enum.NormalId.Top, Drag = 3,
		Rotation = nombre(0, 360), RotSpeed = nombre(-40, 40), Size = suite(0, 0.8, 1, 3 * f.serre), Transparency = suite(0, 0.55, 0.4, 0.72, 1, 1),
	})
	f.voile = O.voile(f, BLANC_OR, OR)
	creerDebris(f, C.special and 12 or 8, C.special and 10 or 7)
	if C.special then preparerJuge(f, libre, plafond) else preparerPesee(f, libre, plafond) end
	O.retenir(f)

	if B.pret(SON[C.SON]) then
		B.jouer(SON[C.SON], 1.05 * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, D)
	else
		B.jouer(O.PSE.CLUNK, 0.5 * f.volume, 0.5, 1.5, D)
	end
	return f
end

return M
