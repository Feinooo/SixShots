--[[
	SIX SHOTS — animations, sons & compteur digital propres aux skins 3D (ModuleScript dans ReplicatedStorage, « AnimsSkins »).
	Appelé chaque image par ClientJeu (vue FPS) et par ClientMenu (aperçu lobby).

	Skins supportés :
	  1. Sheriff GAIA (Wing_Left / Wing_Right, Barillet_Neon_CrystalCore / Shards, Trigger)
	  2. Sheriff RGX HYPERCORE PRIME (Aile_Gauche / Aile_Droite gullwing vitrées, Shroud_Haut / Shroud_Bas
	     cinétiques, Barillet_Cylinder / Barillet_Cartouches / Barillet_Neon_Core, Crane, Trigger, Compteur_Ecran) :
	     - compteur  : vrai compteur LED 7-segments des KILLS À VIE de l'arme (2026-12-09 ; avant : kill streak) :
	                   0-999 en entier, puis 1k, 1k1, 2k5, 10k, 1M, 2.5M, 1B... (lettres tracées en traits néon), flash au kill
	     - repos     : respiration mécanique subtile + onde lumineuse LED vivante (atténuée en ADS)
	     - sortie    : déploiement nerveux (ailes 32° + lames railgun + turbine 180° + allumage progressif des LEDs)
	     - tir       : indexation CUMULATIVE réelle du barillet de 60° (1/6 tour) à chaque tir, détente, chien, recul
	                   cinétique Shroud_Haut/Bas, vibration gullwing et flash interne des LEDs
	     - recharge  : inclinaison tactique, ouverture gullwing 72°, bascule du Crane, éjection/insertion des cellules
	                   énergétiques, claquement sec magnétique (68-73 %) et vague de remise sous tension des LEDs
	     - inspection: mode Overclock Mythique (ailes 52°, lames ouvertes, turbine 1080° haute précision, vague LED)
	     - sons      : suite sonore dédiée RGX style Valorant, synchro milliseconde + annulation propre si interrompu
	     - chromas   : respecte automatiquement la couleur néon du chroma équipé (Vert Cyber #2BFF6E par défaut).
]]
local M = {}

local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")

local COMPTEURS = setmetatable({}, { __mode = "k" })

-- Sheriff « Water Gun » : ses animations sont dans un module à part (AnimsWaterGun). Absent ou en erreur : le skin
-- reste simplement fixe, les autres skins ne sont pas touchés.
local Eau
do
	local m = script.Parent:WaitForChild("AnimsWaterGun", 5)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		Eau = r
	elseif m then
		warn("[SIX SHOTS] AnimsWaterGun : " .. tostring(r))
	end
end
-- (2026-12-10) bundle « HOLLYQUILL » (Sheriff + couteau, profil « Hollyquill » de la fiche SKINS) : module à part
-- (AnimsHollyquill). Absent ou en erreur : l'arme reste fixe, les autres skins ne sont pas touchés.
local Holly
do
	local m = script.Parent:WaitForChild("AnimsHollyquill", 5)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		Holly = r
	elseif m then
		warn("[SIX SHOTS] AnimsHollyquill : " .. tostring(r))
	end
end
-- (2026-12-11) « WYRMFIRE » (le revolver dragon, profil « Wyrmfire » de la fiche SKINS) : module à part
-- (AnimsWyrmfire). Absent ou en erreur : l'arme reste fixe, les autres skins ne sont pas touchés.
local Wyrm
do
	local m = script.Parent:WaitForChild("AnimsWyrmfire", 5)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		Wyrm = r
	elseif m then
		warn("[SIX SHOTS] AnimsWyrmfire : " .. tostring(r))
	end
end
-- (2026-12-15) Tier 3 RARE (profil « Rare » : Valkyrie..Vortex) :
-- ailes/volets latéraux cinétiques, glissière de recul, néons réactifs, flash de bouche teinté et suite sonore dédiée.
local Rare
do
	local m = script.Parent:WaitForChild("AnimsRare", 5)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		Rare = r
	elseif m then
		warn("[SIX SHOTS] AnimsRare : " .. tostring(r))
	end
end
-- (2026-12-15) Tier 4 EPIC (profil « Epic » : Astral..Frostwyrm) :
-- double-cinétique + noyau gyroscopique rotatif continu (Corps_Noyau + contre-rotation), flash/anneau de tir et audio Épique.
local Epic
do
	local m = script.Parent:WaitForChild("AnimsEpic", 5)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		Epic = r
	elseif m then
		warn("[SIX SHOTS] AnimsEpic : " .. tostring(r))
	end
end
-- (2026-12-16) LÉGENDAIRE « REQUIEM » (profil « Requiem » : reliquaire gothique maudit) :
-- linceuls flottants, couronne avant, barillet télékinétique, sceau 3D réactif et 15 sons dédiés.
local Requiem
do
	local m = script.Parent:WaitForChild("AnimsRequiem", 5)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		Requiem = r
	elseif m then
		warn("[SIX SHOTS] AnimsRequiem : " .. tostring(r))
	end
end

-- (2026-12-22) SKINS « PREMIUM » (Dawnlotus, Reckoning) : SkinsPremium range un module d'animations par profil, avec la
-- même interface pour tous ; leurs branchements ici, dans ClientJeu, Finishers et la vitrine sont communs.
local Premium
do
	local m = script.Parent:WaitForChild("SkinsPremium", 5)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		Premium = r
	elseif m then
		warn("[SIX SHOTS] SkinsPremium : " .. tostring(r))
	end
end
-- (2026-12-31) couteaux à eux (SWITCHBACK, QUICKDRAW...) : pièces mobiles et module d'animations (registre Couteaux)
local Couteaux = require(script.Parent:WaitForChild("Couteaux"))
local function animsPremium(vue)
	return Premium and vue and vue.type == "Sheriff" and Premium.anims(vue.profil, vue.skinId) or nil
end
-- (2026-12-23) COULEURS À 10 ROBUX (CouleursSkins) : le module d'un skin, ou sa copie aux teintes de la couleur (v = la vue,
-- ou l'id du skin ; nil ou skin d'origine : le module lui-même)
local Couleurs = require(script.Parent:WaitForChild("CouleursSkins"))
local Tirs = require(script.Parent:WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin
local function de(mod, nom, v)
	if type(v) == "table" then v = v.skinId end
	return Couleurs.choisir(mod, nom, v)
end

local GAIA = {
	prise = Vector3.new(0, 0.028, -0.014),
	centre = Vector3.new(0, -0.019, 0.052),
	charniere = Vector3.new(0.0165, 0, 0.0775),
	detente = Vector3.new(0, -0.0075, 0.0115),
}

local RGX = {
	prise = Vector3.new(0, 0.028, -0.014),
	centre = Vector3.new(0, -0.0185, 0.0465),
	charniere = Vector3.new(0.0178, -0.0185, 0.0775),
	shroudH = Vector3.new(0, -0.065, 0.076),
	shroudB = Vector3.new(0, -0.065, 0.032),
	detente = Vector3.new(0, -0.0075, 0.0115),
	cranePivot = Vector3.new(0.012, -0.048, 0.022),
}

local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function doux(x) return x * x * (3 - 2 * x) end

local function versOutil(v, k, prise)
	local d = v - (prise or GAIA.prise)
	return Vector3.new(-d.X, d.Z, d.Y) * k
end
local function autour(p, rot)
	return CFrame.new(p) * rot * CFrame.new(-p)
end

local ROUGE_GAIA = Color3.fromRGB(255, 8, 24)
local VERT_RGX = Color3.fromRGB(43, 255, 110)
local NOIR_LED = Color3.fromRGB(10, 15, 19)
local BLANC = Color3.new(1, 1, 1)

---------------------------------------------------------------------------
-- COMPTEUR DIGITAL LED 7-SEGMENTS (SHERIFF RGX — KILLS À VIE DE L'ARME depuis le 2026-12-09)
---------------------------------------------------------------------------
local SEGMENTS_7 = {
	["0"] = { 1, 1, 1, 1, 1, 1, 0 },
	["1"] = { 0, 1, 1, 0, 0, 0, 0 },
	["2"] = { 1, 1, 0, 1, 1, 0, 1 },
	["3"] = { 1, 1, 1, 1, 0, 0, 1 },
	["4"] = { 0, 1, 1, 0, 0, 1, 1 },
	["5"] = { 1, 0, 1, 1, 0, 1, 1 },
	["6"] = { 1, 0, 1, 1, 1, 1, 1 },
	["7"] = { 1, 1, 1, 0, 0, 0, 0 },
	["8"] = { 1, 1, 1, 1, 1, 1, 1 },
	["9"] = { 1, 1, 1, 1, 0, 1, 1 },
}

local ROUGE_RESET = Color3.fromRGB(255, 52, 64)

-- rot (facultatif) = angle du trait dans le plan de l'écran (traits penchés des lettres k, M, B)
local function creerBarreNeon(dossier, ecranPart, cx, cy, zOff, w, h, prof, couleur, ancre, rot)
	local p = Instance.new("Part")
	p.Name = "Seg"
	p.Material = Enum.Material.Neon
	p.Color = couleur
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Massless = true
	p.Anchored = ancre
	p.Size = Vector3.new(w, h, prof)
	local rel = CFrame.new(cx, cy, zOff) * CFrame.Angles(0, 0, rot or 0)
	p.CFrame = ecranPart.CFrame * rel
	p.Parent = dossier
	if not ancre then
		local weld = Instance.new("Weld")
		weld.Part0 = ecranPart
		weld.Part1 = p
		weld.C0 = rel
		weld.Parent = p
	end
	return { p = p, cx = cx, cy = cy, z = zOff, w = w, h = h, prof = prof, rot = rot }
end

-- (2026-12-09) AFFICHAGE COMPACT des kills à vie (demande du user) : 0-999 en entier ; puis 1k, 1k1, 1k6, 2k5, 10k,
-- 25k, 100k, 1M, 2.5M, 1B, 1T... Arrondi VERS LE BAS (on n'affiche jamais plus que le vrai nombre, qui reste intact
-- dans les stats : seul l'affichage est abrégé). 4 caractères au plus jusqu'à 999T.
local UNITES_COMPTEUR = { { 1e12, "T" }, { 1e9, "B" }, { 1e6, "M" }, { 1e3, "k" } }
local function formaterCompteur(n)
	n = math.max(0, math.floor(tonumber(n) or 0))
	if n < 1000 then return tostring(n) end
	for _, u in ipairs(UNITES_COMPTEUR) do
		local base, lettre = u[1], u[2]
		if n >= base then
			local entier = n // base
			if entier >= 10 then return string.format("%d%s", entier, lettre) end
			local dixieme = (n % base) * 10 // base
			if dixieme == 0 then return string.format("%d%s", entier, lettre) end
			if lettre == "k" then return string.format("%dk%d", entier, dixieme) end
			return string.format("%d.%d%s", entier, dixieme, lettre)
		end
	end
	return tostring(n)
end

-- largeur de chaque caractère, en largeurs de chiffre
local LARGEUR_GLYPHE = { k = 0.92, M = 1.18, B = 1.0, T = 0.95, ["."] = 0.32 }
-- lettres en TRAITS NÉON (même épaisseur que les segments) : { x1, y1, x2, y2 } dans la case du caractère,
-- x de 0 (gauche) à 1 (droite), y de 0 (haut) à 1 (bas)
local TRAITS_LETTRES = {
	k = { { 0, 0, 0, 1 }, { 0.06, 0.72, 1, 0.36 }, { 0.44, 0.55, 1, 1 } },
	M = { { 0, 0, 0, 1 }, { 1, 0, 1, 1 }, { 0, 0, 0.5, 0.56 }, { 1, 0, 0.5, 0.56 } },
	B = {
		{ 0, 0, 0, 1 }, { 0, 0, 0.72, 0 }, { 0.72, 0, 1, 0.14 }, { 1, 0.14, 1, 0.38 }, { 1, 0.38, 0.78, 0.5 },
		{ 0, 0.5, 0.82, 0.5 }, { 0.78, 0.5, 1, 0.62 }, { 1, 0.62, 1, 0.86 }, { 1, 0.86, 0.72, 1 }, { 0, 1, 0.72, 1 },
	},
	T = { { 0, 0, 1, 0 }, { 0.5, 0, 0.5, 1 } },
	["."] = { { 0.5, 1, 0.5, 1 } },
}
-- proportions selon la largeur du texte (en chiffres) : les mêmes qu'avant pour 1, 2, 3 et 4 chiffres, et entre deux
-- (texte avec lettres) une transition douce, sans saut de taille
local PROPORTIONS_COMPTEUR = { -- largeur, dw, dh, gap, strokeY, topY
	{ 1, 0.33, 0.58, 0, 0.094, 0.12 },
	{ 2, 0.295, 0.58, 0.09, 0.086, 0.12 },
	{ 3, 0.235, 0.54, 0.052, 0.074, 0.14 },
	{ 4, 0.18, 0.48, 0.034, 0.060, 0.17 },
}
local function proportionsCompteur(u)
	u = math.clamp(u, 1, 4)
	local i = math.min(3, math.floor(u))
	local a, b = PROPORTIONS_COMPTEUR[i], PROPORTIONS_COMPTEUR[i + 1]
	local k = u - a[1]
	return a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k, a[4] + (b[4] - a[4]) * k, a[5] + (b[5] - a[5]) * k, a[6] + (b[6] - a[6]) * k
end

local function reconstruireChiffres3D(st, valeur, couleur)
	for _, item in ipairs(st.chiffres) do
		if item.p and item.p.Parent then item.p:Destroy() end
	end
	st.chiffres = {}
	local ecranPart = st.ecran
	if not (ecranPart and ecranPart.Parent and st.dossier and st.dossier.Parent) then return end

	local sz = ecranPart.Size
	local W, H, D = sz.X, sz.Y, sz.Z
	local aspect = W / math.max(0.0001, H)
	local barDepth = math.max(0.0008, D * 0.18)
	local zOff = D * 0.5 + barDepth * 0.35

	local txt = formaterCompteur(valeur)
	local len = #txt
	local unites = 0 -- largeur du texte en chiffres
	for idx = 1, len do unites += LARGEUR_GLYPHE[string.sub(txt, idx, idx)] or 1 end
	-- le « 1 » n'a que 2 traits (à droite de sa case) : il prend une case ÉTROITE, traits au milieu, pour que le texte
	-- soit vraiment centré et les écarts réguliers (« 1k1 » n'a plus de trou). La TAILLE des chiffres reste calculée
	-- sur « unites » comme avant : aucun saut de taille.
	local LARGEUR_UN = 0.45
	local unitesPose = 0
	for idx = 1, len do
		local ch = string.sub(txt, idx, idx)
		unitesPose += (ch == "1") and LARGEUR_UN or (LARGEUR_GLYPHE[ch] or 1)
	end

	-- Proportions 7-segments adaptatives (1, 2, 3 ou 4+ chiffres : zéro débordement, épaisseur uniforme en 3D)
	local dwBase, dh, gap, strokeY, topY = proportionsCompteur(unites)
	-- espaces entre caractères (plus serrés autour du point)
	local nEspaces = 0
	for idx = 2, len do
		local a, b = string.sub(txt, idx - 1, idx - 1), string.sub(txt, idx, idx)
		nEspaces += (a == "." or b == ".") and 0.4 or 1
	end
	local totalW = unitesPose * dwBase + nEspaces * gap
	-- JAMAIS hors du cadre : si ça déborde encore, tout rétrécit ensemble (toujours centré)
	if totalW > 0.88 then
		local k = 0.88 / totalW
		local centreY = topY + dh * 0.5
		dwBase, gap, dh, strokeY = dwBase * k, gap * k, dh * k, strokeY * k
		topY = centreY - dh * 0.5
		totalW = 0.88
	end
	local thY = strokeY
	local thX = strokeY / aspect
	local gY = thY * 0.24
	local gX = thX * 0.24

	local startX = (1 - totalW) * 0.5
	local curseurX = startX
	local ep = thY * H -- épaisseur d'un trait de lettre, en studs
	local coreCol = couleur:Lerp(BLANC, 0.22)

	for idx = 1, len do
		local ch = string.sub(txt, idx, idx)
		local mask = SEGMENTS_7[ch] -- nil pour une lettre ou le point (tracés en traits plus bas)
		if idx > 1 then
			local prec = string.sub(txt, idx - 1, idx - 1)
			curseurX += ((prec == "." or ch == ".") and 0.4 or 1) * gap
		end
		local dw = ((ch == "1") and LARGEUR_UN or (LARGEUR_GLYPHE[ch] or 1)) * dwBase
		local x0 = curseurX
		curseurX += dw
		local y0 = topY
		local hW = math.max(0.01, dw - thX - gX * 2)
		local vH = math.max(0.01, dh * 0.5 - thY * 0.5 - gY * 1.5)
		local xDroite = (ch == "1") and (x0 + dw * 0.5) or (x0 + dw - thX * 0.5) -- traits b et c
		local defs = {
			{ x0 + dw * 0.5,       y0 + thY * 0.5,             hW,  thY }, -- a (haut)
			{ xDroite,             y0 + dh * 0.25 + thY * 0.1, thX, vH  }, -- b (haut-droite)
			{ xDroite,             y0 + dh * 0.75 - thY * 0.1, thX, vH  }, -- c (bas-droite)
			{ x0 + dw * 0.5,       y0 + dh - thY * 0.5,        hW,  thY }, -- d (bas)
			{ x0 + thX * 0.5,      y0 + dh * 0.75 - thY * 0.1, thX, vH  }, -- e (bas-gauche)
			{ x0 + thX * 0.5,      y0 + dh * 0.25 + thY * 0.1, thX, vH  }, -- f (haut-gauche)
			{ x0 + dw * 0.5,       y0 + dh * 0.5,              hW,  thY }, -- g (milieu)
		}
		for i, d in ipairs(defs) do
			if mask and mask[i] == 1 then
				local cx = (d[1] - 0.5) * W
				local cy = (0.5 - d[2]) * H
				local segItem = creerBarreNeon(st.dossier, ecranPart, cx, cy, zOff, d[3] * W, d[4] * H, barDepth, coreCol, st.ancre)
				table.insert(st.chiffres, segItem)
			end
		end
		local traits = (not mask) and TRAITS_LETTRES[ch]
		if traits then
			local largeurUtile, hauteurUtile = math.max(0, dw - thX), math.max(0, dh - thY)
			for _, s in ipairs(traits) do
				local ax = (x0 + thX * 0.5 + s[1] * largeurUtile - 0.5) * W
				local ay = (0.5 - (y0 + thY * 0.5 + s[2] * hauteurUtile)) * H
				local bx = (x0 + thX * 0.5 + s[3] * largeurUtile - 0.5) * W
				local by = (0.5 - (y0 + thY * 0.5 + s[4] * hauteurUtile)) * H
				local dx, dy = bx - ax, by - ay
				local l = math.sqrt(dx * dx + dy * dy)
				table.insert(st.chiffres, creerBarreNeon(st.dossier, ecranPart, (ax + bx) * 0.5, (ay + by) * 0.5, zOff, l + ep, ep, barDepth, coreCol, st.ancre, math.atan2(dy, dx)))
			end
		end
	end
end

function M.construireCompteur(ecranPart, couleur, valeurInitiale)
	if not (ecranPart and ecranPart:IsA("BasePart")) then return nil end
	local col = (typeof(couleur) == "Color3") and couleur or VERT_RGX
	ecranPart.Color = Color3.fromRGB(4, 7, 10)
	local existant = ecranPart:FindFirstChild("RGXSegments")
	if existant then existant:Destroy() end
	local oldSg = ecranPart:FindFirstChild("RGXCompteur")
	if oldSg then oldSg:Destroy() end

	local dossier = Instance.new("Folder")
	dossier.Name = "RGXSegments"
	dossier.Parent = ecranPart

	local sz = ecranPart.Size
	local W, H, D = sz.X, sz.Y, sz.Z
	local barDepth = math.max(0.0008, D * 0.16)
	local zOff = D * 0.5 + barDepth * 0.30
	local ancre = ecranPart.Anchored
	local vInit = math.max(0, math.floor(tonumber(valeurInitiale) or 0))

	local st = {
		ecran = ecranPart,
		dossier = dossier,
		ancre = ancre,
		couleur = col,
		valeur = vInit,
		chiffres = {},
		pips = {},
		cadres = {},
		mode = nil,
		animT = 0,
	}

	-- 2 fins filets OLED haut/bas qui encadrent l'afficheur dans la DA RGX
	local colCadre = col:Lerp(NOIR_LED, 0.35)
	for _, yNorm in ipairs({ 0.045, 0.955 }) do
		local cy = (0.5 - yNorm) * H
		table.insert(st.cadres, creerBarreNeon(dossier, ecranPart, 0, cy, zOff * 0.98, W * 0.86, H * 0.022, barDepth * 0.85, colCadre, ancre))
	end

	-- 6 micro-barres LED signature RGX sous les chiffres
	local pipW = 0.108
	local pipGap = 0.036
	local totalPipW = 6 * pipW + 5 * pipGap
	local startPipX = (1 - totalPipW) * 0.5
	local cyPip = (0.5 - 0.845) * H
	for i = 1, 6 do
		local xNorm = startPipX + (i - 1) * (pipW + pipGap) + pipW * 0.5
		local cx = (xNorm - 0.5) * W
		local item = creerBarreNeon(dossier, ecranPart, cx, cyPip, zOff, pipW * W, 0.072 * H, barDepth, col, ancre)
		item.idx = i
		table.insert(st.pips, item)
	end

	ecranPart:SetAttribute("RGXCouleur", col)
	ecranPart:SetAttribute("RGXValeur", vInit)
	reconstruireChiffres3D(st, vInit, col)
	-- En vue FPS (ancrée), le compteur démarre ÉTEINT pour s'allumer au moment de la prise bien en main
	if ancre then
		st.mode = "boot"
		st.animT = os.clock()
		local eteintCol = Color3.fromRGB(10, 14, 18)
		for _, grp in ipairs({ st.chiffres, st.cadres, st.pips }) do
			for _, item in ipairs(grp) do
				if item.p and item.p.Parent then
					item.p.Material = Enum.Material.SmoothPlastic
					item.p.Color = eteintCol
				end
			end
		end
	end
	COMPTEURS[ecranPart] = st
	return dossier
end

function M.syncCompteur(ecranPart, t)
	if not ecranPart then return end
	local st = COMPTEURS[ecranPart]
	if not (st and st.ancre and st.dossier and st.dossier.Parent) then return end
	local now = t or os.clock()
	local baseCF = ecranPart.CFrame
	local col = st.couleur or VERT_RGX
	local coreCol = col:Lerp(BLANC, 0.22)
	local cadreCol = col:Lerp(NOIR_LED, 0.35)
	local eteintCol = Color3.fromRGB(10, 14, 18)

	local scale = 1
	local zPop = 0
	local colChiffres = coreCol
	local colCadres = cadreCol
	local matChiffres = Enum.Material.Neon
	local matCadres = Enum.Material.Neon
	local mode = st.mode
	local dt = now - (st.animT or 0)

	if mode == "kill" or mode == "overdrive" then
		local estOverdrive = (mode == "overdrive")
		local dureeK = estOverdrive and 0.85 or 0.38
		if dt < dureeK then
			local uPop = outBack(seg(dt, 0, 0.22), estOverdrive and 1.75 or 1.45)
			local popAmp = (#formaterCompteur(st.valeur) >= 3) and (estOverdrive and 0.14 or 0.11) or (estOverdrive and 0.24 or 0.18)
			scale = (1 + popAmp) - popAmp * uPop
			local flashK = 1 - out3(seg(dt, 0, estOverdrive and 0.48 or 0.34))
			-- Double pulsation explosive au drop du 5e+ kill (0.275 s)
			if estOverdrive and dt >= 0.24 and dt < 0.78 then
				local dropPulse = math.sin(math.pi * seg(dt, 0.24, 0.72))
				flashK = math.max(flashK, dropPulse * 0.95)
				scale = math.max(scale, 1 + 0.14 * dropPulse)
			end
			zPop = ecranPart.Size.Z * (estOverdrive and 0.20 or 0.14) * flashK
			colChiffres = coreCol:Lerp(BLANC, (estOverdrive and 0.95 or 0.85) * flashK)
			colCadres = cadreCol:Lerp(BLANC, (estOverdrive and 0.88 or 0.72) * flashK)
		else
			st.mode = nil
		end
	elseif mode == "reset" then
		if dt < 0.46 then
			local u = seg(dt, 0, 0.46)
			scale = 0.82 + 0.18 * out3(seg(dt, 0, 0.26))
			local rougeK = 1 - out3(seg(dt, 0.22, 0.46))
			colChiffres = coreCol:Lerp(ROUGE_RESET, rougeK)
			colCadres = cadreCol:Lerp(ROUGE_RESET, rougeK)
			if u < 0.12 then
				colChiffres = ROUGE_RESET:Lerp(BLANC, 0.35)
			end
		else
			st.mode = nil
		end
	elseif mode == "boot" then
		-- ÉTEINT tant que l'arme balaie vers la main (0..0.37 s), puis ALLUMAGE NET à la prise bien en main (0.37..0.72 s) !
		if dt < 0.37 then
			matChiffres = Enum.Material.SmoothPlastic
			matCadres = Enum.Material.SmoothPlastic
			colChiffres = eteintCol
			colCadres = eteintCol
			scale = 0.88
		elseif dt < 0.72 then
			local allume = out3(seg(dt, 0.38, 0.56))
			local pic = math.sin(math.pi * seg(dt, 0.40, 0.62)) * 0.68
			colChiffres = NOIR_LED:Lerp(coreCol, allume):Lerp(BLANC, pic)
			colCadres = NOIR_LED:Lerp(cadreCol, allume):Lerp(BLANC, pic * 0.5)
			scale = 0.88 + 0.12 * outBack(seg(dt, 0.38, 0.58), 1.35)
		else
			st.mode = nil
		end
	else
		-- Subtile vie lumineuse sur l'afficheur OLED
		local vie = 0.5 + 0.5 * math.sin(now * 2.8)
		colChiffres = coreCol:Lerp(BLANC, 0.08 * vie)
	end

	-- Position + matériau + couleur des chiffres 7-segments (collés au millimètre, zéro latence)
	for _, item in ipairs(st.chiffres) do
		local p = item.p
		if p and p.Parent then
			if p.Material ~= matChiffres then p.Material = matChiffres end
			p.Color = colChiffres
			p.Size = Vector3.new(item.w * scale, item.h * scale, item.prof)
			p.CFrame = baseCF * CFrame.new(item.cx * scale, item.cy * scale, item.z + zPop) * CFrame.Angles(0, 0, item.rot or 0)
		end
	end
	for _, item in ipairs(st.cadres) do
		local p = item.p
		if p and p.Parent then
			if p.Material ~= matCadres then p.Material = matCadres end
			p.Color = colCadres
			p.CFrame = baseCF * CFrame.new(item.cx, item.cy, item.z)
		end
	end
	-- 6 micro-barres LED en bas (éteintes pendant la montée, balayage boot à la prise en main, vague blanche au kill/overdrive)
	for _, item in ipairs(st.pips) do
		local p = item.p
		if p and p.Parent then
			local colPip = col
			local matPip = Enum.Material.Neon
			local py = 0
			if mode == "kill" or mode == "overdrive" then
				local step = (mode == "overdrive") and 0.024 or 0.028
				local dPip = dt - (item.idx - 1) * step
				if dPip >= 0 and dPip < 0.24 then
					local pk = math.sin(math.pi * seg(dPip, 0, 0.24))
					colPip = col:Lerp(BLANC, 0.92 * pk)
					py = ecranPart.Size.Y * 0.018 * pk
				end
				if mode == "overdrive" then
					local dPip2 = dt - (0.27 + (item.idx - 1) * 0.022)
					if dPip2 >= 0 and dPip2 < 0.28 then
						local pk2 = math.sin(math.pi * seg(dPip2, 0, 0.28))
						colPip = col:Lerp(BLANC, 0.98 * pk2)
						py = math.max(py, ecranPart.Size.Y * 0.024 * pk2)
					end
				end
			elseif mode == "reset" then
				local rougeK = 1 - out3(seg(dt, 0.22, 0.46))
				colPip = col:Lerp(ROUGE_RESET, rougeK)
			elseif mode == "boot" then
				local tPip = 0.365 + (item.idx - 1) * 0.028
				if dt < tPip then
					matPip = Enum.Material.SmoothPlastic
					colPip = eteintCol
				else
					local allume = out3(seg(dt - tPip, 0, 0.11))
					local spark = math.sin(math.pi * seg(dt - tPip, 0, 0.16)) * 0.72
					colPip = NOIR_LED:Lerp(col, allume):Lerp(BLANC, spark)
				end
			end
			if p.Material ~= matPip then p.Material = matPip end
			p.Color = colPip
			p.CFrame = baseCF * CFrame.new(item.cx, item.cy + py, item.z)
		end
	end
end

function M.majCompteur(ecranPart, valeur, mode, couleur)
	if not (ecranPart and ecranPart:IsA("BasePart")) then return end
	local col = (typeof(couleur) == "Color3") and couleur or ecranPart:GetAttribute("RGXCouleur") or VERT_RGX
	local st = COMPTEURS[ecranPart]
	if not (st and st.dossier and st.dossier.Parent) then
		M.construireCompteur(ecranPart, col, valeur)
		st = COMPTEURS[ecranPart]
		if not st then return end
	end
	local v = math.max(0, math.floor(tonumber(valeur) or 0))
	local aChange = (st.valeur ~= v) or (st.couleur ~= col)
	st.valeur = v
	st.couleur = col
	ecranPart:SetAttribute("RGXCouleur", col)
	ecranPart:SetAttribute("RGXValeur", v)
	if aChange then
		reconstruireChiffres3D(st, v, col)
		local colCadre = col:Lerp(NOIR_LED, 0.35)
		for _, item in ipairs(st.cadres) do
			if item.p and item.p.Parent then item.p.Color = colCadre end
		end
		for _, item in ipairs(st.pips) do
			if item.p and item.p.Parent then item.p.Color = col end
		end
	end
	if mode == "kill" or mode == "overdrive" or mode == "reset" or mode == "boot" then
		st.mode = mode
		st.animT = (mode == "boot" and type(couleur) == "number") and couleur or os.clock()
		if st.ancre then
			M.syncCompteur(ecranPart, os.clock())
		else
			-- Flash léger sur les modèles 3e personne (non-ancrés / soudés)
			local colFlash = (mode == "reset") and ROUGE_RESET or BLANC
			for _, item in ipairs(st.chiffres) do
				if item.p and item.p.Parent then item.p.Color = colFlash end
			end
			task.delay(0.28, function()
				if not (st.dossier and st.dossier.Parent) then return end
				local cFin = (st.couleur or col):Lerp(BLANC, 0.22)
				for _, item in ipairs(st.chiffres) do
					if item.p and item.p.Parent then item.p.Color = cFin end
				end
			end)
		end
	elseif st.ancre then
		M.syncCompteur(ecranPart, os.clock())
	end
end

---------------------------------------------------------------------------
-- ANALYSE DES PIÈCES DU SKIN
---------------------------------------------------------------------------
local ZONES_LED_RGX = {
	Chien_Neon = 0,
	Neon_Lueurs = 0,
	Barillet_Neon_Core = 1,
	Aile_Gauche_Neon = 1,
	Aile_Droite_Neon = 1,
	Shroud_Bas_Neon = 2,
	Shroud_Haut_Neon = 2,
}

local function analyser(vue)
	local info = { pieces = {}, ledsRGX = {}, angleBarillet = 0, angleBarilletPrec = 0, dernierTirIndex = -99 }
	for _, piece in ipairs(vue.parts) do
		info.pieces[piece.nom] = piece
	end
	info.gaia = info.pieces.Wing_Left ~= nil and info.pieces.Barillet_Neon_CrystalCore ~= nil
	info.rgx = info.pieces.Aile_Gauche ~= nil and info.pieces.Shroud_Haut ~= nil
	info.eau = Eau ~= nil and info.pieces.Reservoir_Verre_G ~= nil and info.pieces.Eau_G_0 ~= nil
	if info.gaia then
		local rouge = Couleurs.PAR_ID[vue.skinId] and Couleurs.PAR_ID[vue.skinId].accent or ROUGE_GAIA
		for nom, piece in pairs(info.pieces) do
			if nom:find("Neon") and piece.p then
				piece.p.Material = Enum.Material.Neon
				piece.p.Color = rouge
			end
		end
	elseif info.rgx then
		local baseCol = vue.accentRGX
		if typeof(baseCol) ~= "Color3" then
			local core = info.pieces.Barillet_Neon_Core
			if core and core.p and core.p.Color ~= Color3.fromRGB(196, 198, 204) then
				baseCol = core.p.Color
			else
				baseCol = VERT_RGX
			end
		end
		info.accentRGX = baseCol
		for nom, piece in pairs(info.pieces) do
			if piece.p then
				-- (2026-12-10) skins simples : néons éteints (« NeonMat ») et verre teinté (« VerreSkin ») posés par le
				-- serveur dans la copie du modèle -> on garde leur matière et leur couleur, pas d'animation de LED
				if piece.p:GetAttribute("NeonMat") == true or piece.p:GetAttribute("VerreSkin") == true then
					continue
				end
				if nom:find("Neon") then
					piece.p.Material = Enum.Material.Neon
					piece.p.Color = baseCol
					table.insert(info.ledsRGX, { p = piece.p, zone = ZONES_LED_RGX[nom] or 1 })
				elseif nom:find("Verre") then
					piece.p.Material = Enum.Material.Glass
					piece.p.Color = Color3.fromRGB(16, 26, 32)
					piece.p.Transparency = 0.62
					piece.p.Reflectance = 0.25
				end
			end
		end
	end
	return info
end

---------------------------------------------------------------------------
-- SONS — GAIA (INCHANGÉ) + SUITE SONORE DÉDIÉE SHERIFF RGX (STYLE VALORANT)
---------------------------------------------------------------------------
local WHOOSH, ESPRIT, CARILLON, CLIC, CLAC, CLUNK =
	"rbxassetid://9125517884", "rbxassetid://9119467553", "rbxassetid://97831431233822",
	"rbxassetid://9116785204", "rbxassetid://16480551554", "rbxassetid://9125626478"
local TIR_BALISTIQUE = "rbxassetid://124764074117990" -- coup sec de gros calibre (couche de secours)

-- Sons RGX sur mesure (WAV synthétisés style Valorant RGX — uploadés sur le compte du créateur)
local RGX_CUSTOM = {
	tir = "rbxassetid://130651228916674",      -- RGX_Sheriff_Fire.wav (0.64 s)
	sortie = "rbxassetid://103902013545534",   -- RGX_Sheriff_Equip_V2.wav (0.72 s : sweep éteint -> verrouillage -> allumage!)
	recharge = "rbxassetid://71376850879246",  -- RGX_Sheriff_Reload.wav (2.00 s)
	inspect = "rbxassetid://74043977768115",   -- RGX_Sheriff_Inspect.wav (4.35 s)
	killTick = "rbxassetid://99779642647996",  -- RGX_Sheriff_KillTick.wav (0.34 s — reset/secours)
	-- Crescendo de kills style Valorant RGX (1 -> 2 -> 3 -> 4 toujours plus fort -> 5+ ÇA PÈTE !)
	-- 2026-12-09 : retour à cette V1 à la demande du user (la V2 « carillon propre » 102338666939344 / 96796220644409 /
	-- 93629113371660 / 127424034048635 / 100374687109257 lui plaisait moins)
	kills = {
		"rbxassetid://75121665736200",         -- Kill 1 (0.56 s)
		"rbxassetid://81107738498736",         -- Kill 2 (0.66 s)
		"rbxassetid://137680652279046",        -- Kill 3 (0.78 s)
		"rbxassetid://79924764388922",         -- Kill 4 (0.96 s — tension maximale)
		"rbxassetid://101526594199791",        -- Kill 5+ (1.85 s — Overdrive / Explosion!)
	},
}

-- ---- SONS GAIA ----
local SONS_RECHARGE_GAIA = {
	{ moment = 0.03, id = WHOOSH, volume = 0.45, vitesse = 1.15 },
	{ moment = 0.16, id = ESPRIT, volume = 0.30, vitesse = 1.45 },
	{ moment = 0.40, id = CARILLON, volume = 0.55, vitesse = 0.9 },
	{ moment = 0.63, id = CLIC, volume = 0.55, vitesse = 1.1 },
	{ moment = 0.635, id = CARILLON, volume = 0.30, vitesse = 1.6 },
	{ moment = 0.68, id = CLAC, volume = 0.8, vitesse = 0.85 },
	{ moment = 0.685, id = CLUNK, volume = 0.35, vitesse = 1.5 },
}
local SONS_SORTIE_GAIA = {
	{ moment = 0.04, id = WHOOSH, volume = 0.30, vitesse = 1.5 },
	{ moment = 0.20, id = CLAC, volume = 0.60, vitesse = 1.0 },
	{ moment = 0.22, id = CARILLON, volume = 0.35, vitesse = 1.35 },
}
local SONS_TIR_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.9, vitesse = 2.4 },
	{ moment = 0, id = CLAC, volume = 0.9, vitesse = 0.7 },
	{ moment = 0, id = WHOOSH, volume = 0.55, vitesse = 2.6 },
	{ moment = 0.03, id = CARILLON, volume = 0.22, vitesse = 1.9 },
}
local SONS_INSPECT_GAIA = {
	{ moment = 0.14, id = WHOOSH, volume = 0.40, vitesse = 1.0 },
	{ moment = 0.19, id = CARILLON, volume = 0.45, vitesse = 0.8 },
	{ moment = 0.36, id = ESPRIT, volume = 0.22, vitesse = 1.0 },
	{ moment = 0.55, id = ESPRIT, volume = 0.26, vitesse = 1.25 },
	{ moment = 0.75, id = CLIC, volume = 0.50, vitesse = 1.0 },
	{ moment = 0.78, id = CLAC, volume = 0.65, vitesse = 0.95 },
	{ moment = 0.80, id = CARILLON, volume = 0.35, vitesse = 1.5 },
}
local SONS_KILL_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.45, vitesse = 0.8 },
	{ moment = 0.03, id = CARILLON, volume = 0.48, vitesse = 1.5 },
	{ moment = 0.09, id = CARILLON, volume = 0.30, vitesse = 2.0 },
}
local SONS_ACE_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.75, vitesse = 0.6 },
	{ moment = 0, id = CLAC, volume = 0.70, vitesse = 0.8 },
	{ moment = 0, id = WHOOSH, volume = 0.45, vitesse = 0.75 },
	{ moment = 0.08, id = CARILLON, volume = 0.40, vitesse = 1.00, duree = 0.12 },
	{ moment = 0.16, id = CARILLON, volume = 0.42, vitesse = 1.26, duree = 0.12 },
	{ moment = 0.24, id = CARILLON, volume = 0.45, vitesse = 1.50, duree = 0.12 },
	{ moment = 0.32, id = CARILLON, volume = 0.48, vitesse = 2.00, duree = 0.12 },
	{ moment = 0.44, id = CLUNK, volume = 0.60, vitesse = 1.1 },
	{ moment = 0.44, id = CLAC, volume = 0.65, vitesse = 1.05 },
	{ moment = 0.45, id = CARILLON, volume = 0.55, vitesse = 1.00, duree = 1.1 },
	{ moment = 0.45, id = CARILLON, volume = 0.45, vitesse = 1.50, duree = 1.1 },
	{ moment = 0.45, id = CARILLON, volume = 0.50, vitesse = 2.00, duree = 1.1 },
	{ moment = 0.47, id = ESPRIT, volume = 0.35, vitesse = 1.3 },
	{ moment = 0.60, id = CARILLON, volume = 0.25, vitesse = 3.00, duree = 0.8 },
}

-- ---- SONS RGX FALLBACK SCULPTÉS DSP (utilisés si RGX_CUSTOM[cle] == nil) ----
local SONS_TIR_RGX_FB = {
	{ moment = 0, id = TIR_BALISTIQUE, volume = 0.82, vitesse = 1.04, duree = 0.28, eq = { low = 4, mid = -2, high = 5 } },
	{ moment = 0, id = CLUNK, volume = 0.78, vitesse = 1.85, duree = 0.14, eq = { low = 5, mid = 0, high = -4 } },
	{ moment = 0.004, id = CARILLON, volume = 0.28, vitesse = 2.65, duree = 0.075, eq = { low = -20, mid = -4, high = 6 }, fixe = true },
	{ moment = 0.004, id = CARILLON, volume = 0.22, vitesse = 3.95, duree = 0.055, eq = { low = -20, mid = -6, high = 8 }, fixe = true },
	{ moment = 0.075, id = CLIC, volume = 0.28, vitesse = 2.35, duree = 0.06, eq = { low = -14, mid = 2, high = 5 } },
}
local SONS_SORTIE_RGX_FB = {
	{ moment = 0.02, id = CLIC, volume = 0.42, vitesse = 2.1, duree = 0.08 },
	{ moment = 0.07, id = WHOOSH, volume = 0.28, vitesse = 2.15, duree = 0.16, eq = { low = -12, mid = 2, high = 4 } },
	{ moment = 0.25, id = CLIC, volume = 0.48, vitesse = 1.75, duree = 0.08 },
	{ moment = 0.29, id = CLAC, volume = 0.65, vitesse = 1.32, duree = 0.16 },
	{ moment = 0.31, id = CARILLON, volume = 0.22, vitesse = 2.25, duree = 0.14, fixe = true },
}
local SONS_RECHARGE_RGX_FB = {
	{ moment = 0.035, id = CLIC, volume = 0.48, vitesse = 2.05, duree = 0.09 },
	{ moment = 0.055, id = WHOOSH, volume = 0.34, vitesse = 1.75, duree = 0.18, eq = { low = -10, mid = 2, high = 4 } },
	{ moment = 0.16, id = CLIC, volume = 0.44, vitesse = 1.45, duree = 0.10 },
	{ moment = 0.18, id = ESPRIT, volume = 0.22, vitesse = 1.85, duree = 0.22, eq = { low = -12, mid = 0, high = 4 } },
	{ moment = 0.46, id = WHOOSH, volume = 0.32, vitesse = 1.95, duree = 0.20 },
	{ moment = 0.56, id = CLIC, volume = 0.56, vitesse = 1.65, duree = 0.10 },
	{ moment = 0.68, id = CLAC, volume = 0.82, vitesse = 1.18, duree = 0.18 },
	{ moment = 0.69, id = CLUNK, volume = 0.52, vitesse = 1.55, duree = 0.16 },
	{ moment = 0.72, id = CARILLON, volume = 0.24, vitesse = 1.78, duree = 0.14, fixe = true },
	{ moment = 0.76, id = CARILLON, volume = 0.26, vitesse = 2.67, duree = 0.22, fixe = true },
}
local SONS_INSPECT_RGX_FB = {
	{ moment = 0.12, id = CLIC, volume = 0.46, vitesse = 1.95, duree = 0.09 },
	{ moment = 0.14, id = WHOOSH, volume = 0.30, vitesse = 1.55, duree = 0.22 },
	{ moment = 0.24, id = CLIC, volume = 0.26, vitesse = 2.40, duree = 0.07 },
	{ moment = 0.34, id = CLIC, volume = 0.26, vitesse = 2.55, duree = 0.07 },
	{ moment = 0.49, id = CARILLON, volume = 0.24, vitesse = 1.50, duree = 0.36, fixe = true },
	{ moment = 0.51, id = CARILLON, volume = 0.26, vitesse = 2.25, duree = 0.40, fixe = true },
	{ moment = 0.76, id = CLIC, volume = 0.48, vitesse = 1.65, duree = 0.10 },
	{ moment = 0.79, id = CLAC, volume = 0.68, vitesse = 1.22, duree = 0.18 },
	{ moment = 0.81, id = CARILLON, volume = 0.20, vitesse = 2.50, duree = 0.16, fixe = true },
}
local SONS_KILL_RGX = {
	{ moment = 0, id = CLIC, volume = 0.36, vitesse = 2.45, duree = 0.06, fixe = true },
	{ moment = 0.025, id = CARILLON, volume = 0.28, vitesse = 2.24, duree = 0.16, fixe = true },
	{ moment = 0.065, id = CARILLON, volume = 0.26, vitesse = 3.36, duree = 0.22, fixe = true },
}
local SONS_ACE_RGX = {
	{ moment = 0, id = CLUNK, volume = 0.72, vitesse = 0.90 },
	{ moment = 0, id = CLAC, volume = 0.68, vitesse = 1.15 },
	{ moment = 0.06, id = CLIC, volume = 0.44, vitesse = 1.75 },
	{ moment = 0.12, id = CARILLON, volume = 0.36, vitesse = 1.50, duree = 0.12 },
	{ moment = 0.20, id = CARILLON, volume = 0.38, vitesse = 1.78, duree = 0.12 },
	{ moment = 0.28, id = CARILLON, volume = 0.42, vitesse = 2.25, duree = 0.12 },
	{ moment = 0.40, id = CLUNK, volume = 0.62, vitesse = 1.30 },
	{ moment = 0.40, id = CLAC, volume = 0.66, vitesse = 1.22 },
	{ moment = 0.42, id = CARILLON, volume = 0.44, vitesse = 1.50, duree = 0.90 },
	{ moment = 0.42, id = CARILLON, volume = 0.42, vitesse = 2.25, duree = 0.90 },
	{ moment = 0.44, id = ESPRIT, volume = 0.30, vitesse = 1.75 },
}

local CACHE_SONS = {}
local dossierCacheSons = SoundService:FindFirstChild("AnimsSkinsCache")
if not dossierCacheSons then
	dossierCacheSons = Instance.new("Folder")
	dossierCacheSons.Name = "AnimsSkinsCache"
	dossierCacheSons.Parent = SoundService
end

local function modeleSonCache(id)
	local m = CACHE_SONS[id]
	if not (m and m.Parent) then
		m = Instance.new("Sound")
		m.SoundId = id
		m.Volume = 0
		m.Parent = dossierCacheSons
		CACHE_SONS[id] = m
	end
	return m
end

local function couperSonActif(son, fondu)
	if not (son and son.Parent) then return end
	if fondu and fondu > 0 then
		local tw = TweenService:Create(son, TweenInfo.new(fondu, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 0 })
		tw:Play()
		Debris:AddItem(son, fondu + 0.05)
	else
		son:Stop()
		son:Destroy()
	end
end

local function jouer(s, volume, fixe, pisteStock, clePiste)
	local son = modeleSonCache(s.id):Clone()
	son.Volume = s.volume * (volume or 0.8)
	son.PlaybackSpeed = (s.vitesse or 1) * ((fixe or s.fixe or s.duree) and 1 or (0.975 + math.random() * 0.05))
	if s.eq then
		local eq = Instance.new("EqualizerSoundEffect")
		eq.LowGain = s.eq.low or 0
		eq.MidGain = s.eq.mid or 0
		eq.HighGain = s.eq.high or 0
		eq.Parent = son
	end
	son.Parent = SoundService
	son:Play()
	local vie = (s.duree and (s.duree + 0.35)) or s.vie or 4.6
	Debris:AddItem(son, vie)
	if s.duree then
		task.delay(s.duree, function()
			if son.Parent then
				TweenService:Create(son, TweenInfo.new(0.18), { Volume = 0 }):Play()
			end
		end)
	end
	if pisteStock and clePiste then
		pisteStock[clePiste] = pisteStock[clePiste] or {}
		table.insert(pisteStock[clePiste], son)
	end
	return son
end

local function jouerPisteRGX(info, cle, idCustom, volume, vitesse, dureeMax, variation)
	info.pistes = info.pistes or {}
	-- Coupe proprement l'ancienne instance sur la même piste (ex. spam Equip ou ré-inspection)
	if info.pistes[cle] then
		for _, old in ipairs(info.pistes[cle]) do couperSonActif(old, 0.04) end
		info.pistes[cle] = nil
	end
	local son = modeleSonCache(idCustom):Clone()
	son.Name = "RGX_" .. cle
	son.Volume = volume
	son.PlaybackSpeed = (vitesse or 1) * (variation and (0.978 + math.random() * 0.044) or 1)
	son.Parent = SoundService
	son:Play()
	Debris:AddItem(son, dureeMax or 5)
	info.pistes[cle] = { son }
	return son
end

local function arreterPiste(info, cle)
	if not (info and info.pistes and info.pistes[cle]) then return end
	for _, s in ipairs(info.pistes[cle]) do
		couperSonActif(s, 0.045)
	end
	info.pistes[cle] = nil
end

-- Préchargement immédiat des modèles Sound persistants (lecture à latence 0 ms dès le 1er tir/equip)
task.spawn(function()
	local liste, vus = {}, {}
	local function ajouterId(id)
		if type(id) == "string" and id ~= "" and not vus[id] then
			vus[id] = true
			table.insert(liste, modeleSonCache(id))
		end
	end
	for _, id in pairs(RGX_CUSTOM) do
		if type(id) == "table" then
			for _, subId in ipairs(id) do ajouterId(subId) end
		else
			ajouterId(id)
		end
	end
	for _, l in ipairs({
		SONS_RECHARGE_GAIA, SONS_SORTIE_GAIA, SONS_TIR_GAIA, SONS_INSPECT_GAIA, SONS_KILL_GAIA, SONS_ACE_GAIA,
		SONS_TIR_RGX_FB, SONS_SORTIE_RGX_FB, SONS_RECHARGE_RGX_FB, SONS_INSPECT_RGX_FB, SONS_KILL_RGX, SONS_ACE_RGX,
	}) do
		for _, s in ipairs(l) do ajouterId(s.id) end
	end
	if #liste > 0 then
		pcall(function() ContentProvider:PreloadAsync(liste) end)
	end
end)

local function sequence(info, cle, debut, avance, liste, marge, volume, suivrePiste)
	info.sons = info.sons or {}
	if not debut then
		info.sons[cle] = nil
		if suivrePiste then arreterPiste(info, cle) end
		return
	end
	local st = info.sons[cle]
	if not st or st.debut ~= debut then
		if suivrePiste then arreterPiste(info, cle) end
		st = { debut = debut, n = 0 }
		info.sons[cle] = st
	end
	while st.n < #liste and avance >= liste[st.n + 1].moment do
		st.n += 1
		if avance < liste[st.n].moment + marge then
			jouer(liste[st.n], volume, nil, suivrePiste and (info.pistes or (function() info.pistes = {}; return info.pistes end)()) or nil, suivrePiste and cle or nil)
		end
	end
end

local function declencherCustom(info, cle, debut, idCustom, volume, vitesse, dureeMax, variation)
	info.sons = info.sons or {}
	if not debut then
		info.sons[cle] = nil
		arreterPiste(info, cle)
		return
	end
	local st = info.sons[cle]
	if not st or st.debut ~= debut then
		info.sons[cle] = { debut = debut }
		jouerPisteRGX(info, cle, idCustom, volume, vitesse, dureeMax, variation)
	end
end

---------------------------------------------------------------------------
-- API PUBLIQUE (COMPATIBLE GAIA + NOUVELLES FONCTIONS RGX)
---------------------------------------------------------------------------
function M.nettoyer(vue)
	if vue and vue.couteau then Couteaux.nettoyer(vue) end
	if vue and vue.profil == "Rare" and Rare then pcall(Rare.nettoyer, vue) end
	if vue and vue.profil == "Epic" and Epic then pcall(de(Epic, "AnimsEpic", vue).nettoyer, vue) end
	if not (vue and vue._skin) then return end
	if vue._skin.eau then pcall(de(Eau, "AnimsWaterGun", vue).nettoyer, vue._skin) end
	if vue._skin.holly and Holly then pcall(de(Holly, "AnimsHollyquill", vue).nettoyer, vue._skin) end
	if vue._skin.wyrm and Wyrm then pcall(de(Wyrm, "AnimsWyrmfire", vue).nettoyer, vue._skin) end
	if vue._skin.premium and animsPremium(vue) then pcall(animsPremium(vue).nettoyer, vue._skin) end
	if vue._skin.requiem and Requiem then pcall(de(Requiem, "AnimsRequiem", vue).nettoyer, vue._skin) end
	arreterPiste(vue._skin, "recharge")
	arreterPiste(vue._skin, "inspect")
	arreterPiste(vue._skin, "sortie")
end

function M.kill(vue, volume)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	if vue._skin.eau then
		pcall(de(Eau, "AnimsWaterGun", vue).kill, vue._skin) -- la boule bouillonne + le canal lumineux flashe (le son : M.killEau, joué par le jeu)
		return false
	end
	if vue._skin.rgx then
		-- Pour RGX, le son digital de kill streak est déjà joué par notifierKillStreak afin de ne jamais doubler ni saturer
		return true
	end
	local liste = vue._skin.gaia and SONS_KILL_GAIA or nil
	if not liste then return false end
	for _, s in ipairs(liste) do
		if s.moment <= 0 then jouer(s, volume, true) else task.delay(s.moment, jouer, s, volume, true) end
	end
	return true
end

local VOLUMES_KILL_RGX = { 0.78, 0.84, 0.90, 0.96, 1.00 }
-- 2026-12-09 : AU-DELÀ DE 5 KILLS, le son du 5e (Overdrive) n'est plus rejoué à l'identique : 6, 7, 8, 9 montent un
-- peu à chaque fois (+3 % de hauteur), puis chaque palier de 5 (10, 15, 20...) retombe à la hauteur d'origine, en
-- plein volume (un « nouveau palier »). Une seule piste commune à toutes les armes : un nouveau kill coupe proprement
-- la fin du précédent (jamais deux crescendos l'un sur l'autre, même en changeant d'arme entre deux kills).
local INFO_KILLS = {}
local function vitesseKillRGX(n)
	if n <= 5 or n % 5 == 0 then return 1 end
	return 1 + 0.03 * (n % 5)
end
local function jouerKillRGX(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	local palier = math.min(n, 5)
	local id = RGX_CUSTOM.kills and RGX_CUSTOM.kills[palier]
	local vol = (volume or 0.8) * (VOLUMES_KILL_RGX[palier] or 0.9)
	if id then
		jouerPisteRGX(INFO_KILLS, "killBanner", id, vol, vitesseKillRGX(n), 2.5, false)
	elseif RGX_CUSTOM.killTick then
		jouer({ id = RGX_CUSTOM.killTick, volume = 0.56, vitesse = 1 + (palier - 1) * 0.12, vie = 1.0 }, volume or 0.8, true)
	end
end

function M.killRGX(vue, rang, volume)
	if not (vue and vue.type == "Sheriff") then return false end
	vue._skin = vue._skin or analyser(vue)
	local info = vue._skin
	if not info.rgx then return false end
	info.killFlashT = os.clock()
	info.killTier = math.clamp(math.floor(tonumber(rang) or 1), 1, 5)
	jouerKillRGX(rang, volume)
	return true
end

-- son de kill RGX SANS l'arme en main (kill au couteau d'un joueur dont le Sheriff est un RGX) : même crescendo,
-- même série, même piste que M.killRGX
function M.killRGXSon(rang, volume)
	jouerKillRGX(rang, volume)
	return true
end

-- valeur = ce que l'écran affiche (kills à vie depuis le 2026-12-09) ; rang = place du kill dans la série en cours
-- (pilote l'effet « overdrive » à partir du 5e, comme le son) ; sans rang : valeur
function M.notifierKillStreak(vue, valeur, mode, volume, rang)
	if not (vue and vue.type == "Sheriff") then return end
	vue._skin = vue._skin or analyser(vue)
	local info = vue._skin
	if not info.rgx then return end
	local v = math.max(0, math.floor(tonumber(valeur) or 0))
	local r = math.max(0, math.floor(tonumber(rang) or v))
	local ec = vue.compteurEcran or (info.pieces.Compteur_Ecran and info.pieces.Compteur_Ecran.p)
	if ec then
		local modeAff = (mode == "kill" and r >= 5) and "overdrive" or mode
		M.majCompteur(ec, v, modeAff, info.accentRGX)
	end
	local vol = (volume or 0.8)
	if mode == "kill" then
		info.killFlashT = os.clock()
		info.killTier = math.clamp(r, 1, 5)
	elseif mode == "reset" then
		info.resetFlashT = os.clock()
		info.killTier = 0
		if RGX_CUSTOM.killTick then
			jouer({ id = RGX_CUSTOM.killTick, volume = 0.24, vitesse = 0.56, vie = 1.0 }, vol, true)
		end
	end
end

-- (2026-12-09) KILLS À VIE de l'arme : formatage de l'écran (pour l'interface et les tests), famille d'un skin
-- (comme le serveur : tous les chromas RGX partagent le compteur « RGX ») et lecture de l'attribut « KillsArmes »
M.formaterCompteur = formaterCompteur
function M.familleSkin(id)
	id = tostring(id or game:GetService("ReplicatedStorage"):GetAttribute("SkinDepart") or "Service")
	-- (2026-12-13, LOBBY v5) même règle que le serveur : LobbyCommun.familleKills (une couleur de skin compte avec son
	-- skin de base ; le RGX garde « RGX »). Chargé à la 1re demande (champ du module : aucune variable locale de plus).
	if M._lobbyCommun == nil then
		local m = game:GetService("ReplicatedStorage"):FindFirstChild("LobbyCommun")
		local ok, C = pcall(function() return m and require(m) end)
		M._lobbyCommun = (ok and type(C) == "table" and type(C.familleKills) == "function") and C or false
	end
	if M._lobbyCommun then return M._lobbyCommun.familleKills(id) end
	return (string.sub(id, 1, 4) == "RGX_") and "RGX" or id
end
local cacheKillsArmes = setmetatable({}, { __mode = "k" }) -- [joueur] = { brut = JSON, t = table décodée }
function M.killsArme(pl, skinId)
	if not pl then return 0 end
	local brut = pl:GetAttribute("KillsArmes")
	if type(brut) ~= "string" then return 0 end
	local c = cacheKillsArmes[pl]
	if not c or c.brut ~= brut then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		c = { brut = brut, t = (ok and type(t) == "table") and t or {} }
		cacheKillsArmes[pl] = c
	end
	return math.max(0, math.floor(tonumber(c.t[M.familleSkin(skinId or pl:GetAttribute("Skin"))]) or 0))
end

function M.accentRGX(vue)
	if not vue then return VERT_RGX end
	if typeof(vue.accentRGX) == "Color3" then return vue.accentRGX end
	vue._skin = vue._skin or analyser(vue)
	return (vue._skin and vue._skin.accentRGX) or VERT_RGX
end

function M.gaia(vue)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	return vue._skin.gaia == true or vue._skin.rgx == true
end

function M.rgx(vue)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	return vue._skin.rgx == true
end

-- Sheriff « Water Gun » : giclée d'eau au bout du canon à chaque tir (ClientJeu, à la place de la flamme)
-- Water Gun : son de kill de la série (1 -> 5, puis la série spéciale 6+), voir AnimsWaterGun.sonKill
function M.killEau(rang, volume)
	if Eau and Eau.sonKill then return Eau.sonKill(rang, volume) end
	return false
end
-- Water Gun d'un AUTRE joueur : son 3D du tir (pression d'eau, pas une détonation)
function M.tirEauDistant(position, volume, parent)
	if Eau and Eau.tirDistant then Eau.tirDistant(position, volume, parent) return true end
	return false
end

function M.tirEau(position, direction, echelle, parent, skinId)
	if Eau then de(Eau, "AnimsWaterGun", skinId).tir(position, direction, echelle, parent) end
end

function M.ace(vue, volume)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	local liste = vue._skin.gaia and SONS_ACE_GAIA or (vue._skin.rgx and SONS_ACE_RGX) or nil
	if not liste then return false end
	for _, s in ipairs(liste) do
		if s.moment <= 0 then jouer(s, volume, true) else task.delay(s.moment, jouer, s, volume, true) end
	end
	return true
end

-- GESTE de toute l'arme pendant la recharge (Gaia inchangé + RGX tactique sec & précis)
function M.recharge(vue, p)
	if not vue or vue.type ~= "Sheriff" then return nil end
	-- (2026-12-10) Hollyquill : son geste, + la bascule et les tours du barillet (2e et 3e valeurs, lues par ClientJeu)
	if vue.profil == "Hollyquill" and Holly then return Holly.recharge(p) end
	-- (2026-12-11) Wyrmfire : son geste (le dragon expire la chaleur), sa bascule et ses tours de barillet
	if vue.profil == "Wyrmfire" and Wyrm then return Wyrm.recharge(p) end
	-- (2026-12-22) skins premium (Dawnlotus, Reckoning)
	if animsPremium(vue) then return animsPremium(vue).recharge(p) end
	-- (2026-12-16) Requiem : recharge télékinétique 2,00 s (le barillet lévite à gauche de l'arme)
	if vue.profil == "Requiem" and Requiem then return Requiem.recharge(p) end
	-- (2026-12-15) Tier 4 EPIC v2 : recharge compétitive 2.00 s personnalisée par skin
	if vue.profil == "Epic" and Epic and Epic.recharge then return de(Epic, "AnimsEpic", vue).recharge(vue, p) end
	vue._skin = vue._skin or analyser(vue)
	local info = vue._skin
	if info and info.eau then return Eau.recharge(p) end
	if not (info and (info.gaia or info.rgx)) then return nil end
	if info.rgx then
		-- Chorégraphie RGX fluide, mécanique, zéro clipping bras/caméra :
		--   0.00..0.14 : inclinaison tactique propre vers le centre (montre gullwing + compteur LED + barillet)
		--   0.15..0.32 : coup sec d'éjection latérale des cellules énergétiques
		--   0.38..0.64 : descente légère et insertion magnétique des nouvelles cellules
		--   0.67..0.76 : CLAQUEMENT SEC DU POIGNET pour refermer le barillet & les ailes !
		--   0.78..1.00 : retour tendu et net en joue
		local a = outBack(seg(p, 0, 0.13), 1.35) * (1 - doux(seg(p, 0.80, 1)))
		local elan = math.sin(math.pi * seg(p, 0.08, 0.15))
		local eject = outBack(seg(p, 0.14, 0.23), 1.1) * (1 - io3(seg(p, 0.27, 0.42)))
		local charge = io3(seg(p, 0.36, 0.50)) * (1 - io3(seg(p, 0.54, 0.65)))
		local snap = math.sin(math.pi * seg(p, 0.67, 0.745))
		local rebond = math.sin(math.pi * seg(p, 0.745, 0.83)) * 0.28

		local x = -0.16 * a + 0.08 * elan - 0.36 * eject + 0.26 * snap - 0.05 * rebond
		local y = 0.10 * a + 0.10 * eject - 0.16 * charge + 0.09 * snap - 0.02 * rebond
		local z = 0.06 * a + 0.08 * eject - 0.04 * charge + 0.05 * snap
		local rx = 0.14 * a + 0.12 * eject - 0.14 * charge + 0.14 * snap - 0.04 * rebond
		local ry = 0.38 * a + 0.20 * eject - 0.18 * snap
		local rz = -0.44 * a + 0.10 * elan - 0.34 * eject + 0.46 * snap - 0.10 * rebond
		return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
	end
	local a = outBack(seg(p, 0, 0.12), 1.6) * (1 - doux(seg(p, 0.80, 1)))
	local pouf = math.sin(math.pi * seg(p, 0.16, 0.25))
	local aimant = math.sin(math.pi * seg(p, 0.63, 0.67))
	local clac = math.sin(math.pi * seg(p, 0.68, 0.75))
	local elan = math.sin(math.pi * seg(p, 0.10, 0.16))
	local arrache = outBack(seg(p, 0.14, 0.22), 1.2) * (1 - io3(seg(p, 0.27, 0.44)))
	local cherche = io3(seg(p, 0.38, 0.50)) * (1 - io3(seg(p, 0.52, 0.60)))
	local remet = outBack(seg(p, 0.55, 0.64), 1.4) * (1 - io3(seg(p, 0.70, 0.86)))
	local x = -0.15 * a + 0.15 * elan - 1.20 * arrache + 0.70 * remet
	local y = 0.10 * a + 0.03 * pouf - 0.035 * aimant + 0.26 * arrache - 0.34 * cherche + 0.08 * remet
	local z = 0.05 * a + 0.20 * arrache - 0.08 * cherche
	local rx = 0.20 * a + 0.10 * pouf - 0.05 * aimant + 0.08 * clac + 0.15 * arrache - 0.16 * cherche
	local ry = 0.25 * a + 0.35 * arrache - 0.28 * remet
	local rz = -0.55 * a + 0.14 * clac + 0.15 * elan - 0.60 * arrache + 0.50 * remet
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
end

---------------------------------------------------------------------------
-- ANIMATION LEDS VIVANTES & OFFSETS RGX HYPERCORE PRIME (NIVEAU MYTHIQUE)
---------------------------------------------------------------------------
local COULEUR_LED_ETEINTE = Color3.fromRGB(12, 16, 20)

local function appliquerLedsRGX(info, b0, b1, b2, teinteAlerte)
	local base = info.accentRGX or VERT_RGX
	local vals = { [0] = b0, [1] = b1, [2] = b2 }
	for _, led in ipairs(info.ledsRGX) do
		local b = vals[led.zone] or b1
		if teinteAlerte and teinteAlerte > 0.01 then
			if led.p.Material ~= Enum.Material.Neon then led.p.Material = Enum.Material.Neon end
			led.p.Color = base:Lerp(Color3.fromRGB(255, 58, 68), math.clamp(teinteAlerte, 0, 1))
		elseif b <= 0.02 then
			-- Véritable état ÉTEINT (SmoothPlastic sombre, zéro bloom néon pendant le geste de dégainé !)
			if led.p.Material ~= Enum.Material.SmoothPlastic then led.p.Material = Enum.Material.SmoothPlastic end
			led.p.Color = COULEUR_LED_ETEINTE
		elseif b < 1 then
			if led.p.Material ~= Enum.Material.Neon then led.p.Material = Enum.Material.Neon end
			led.p.Color = NOIR_LED:Lerp(base, math.clamp(b, 0.06, 1))
		else
			if led.p.Material ~= Enum.Material.Neon then led.p.Material = Enum.Material.Neon end
			led.p.Color = base:Lerp(BLANC, math.clamp((b - 1) * 0.68, 0, 0.78))
		end
	end
end

local function offsetsRGX(info, vue, etat, t)
	local k = etat.centre.Y / (RGX.centre.Z - RGX.prise.Z)
	local C = etat.centre
	local hG = versOutil(RGX.charniere, k, RGX.prise)
	local hD = versOutil(Vector3.new(-RGX.charniere.X, RGX.charniere.Y, RGX.charniere.Z), k, RGX.prise)
	local pSH = versOutil(RGX.shroudH, k, RGX.prise)
	local pSB = versOutil(RGX.shroudB, k, RGX.prise)
	local pD = versOutil(RGX.detente, k, RGX.prise)
	local pCr = versOutil(RGX.cranePivot, k, RGX.prise)

	local ads = etat.ads or 0
	local dampAds = 1 - ads * 0.92
	local glisse = etat.glisse or 0
	local vitesseH = etat.vitesseH or 0
	local atterri = etat.atterrissage or 0
	local vol = etat.volume or 0.8

	local aile, detente = 0, 0
	local dx, dy = 0, 0
	local shH_y, shH_z, shH_p = 0, 0, 0
	local shB_y, shB_z, shB_p = 0, 0, 0
	local craneAng = 0
	local cache, ignorerBarillet = false, false

	-- 1) REPOS (Idle) : micro-vie interne discrète (LEDs vivantes + respiration micro-évents + cœur plasma)
	local pulse = 0.5 + 0.5 * math.sin(t * math.pi * 1.05)
	local mvBoost = math.clamp(vitesseH / 26, 0, 1) * 0.10 + glisse * 0.16
	shH_y += 0.00042 * k * pulse * dampAds
	aile += (1.15 * pulse + 2.4 * atterri) * dampAds

	-- Luminosité vivante des 3 zones LED (0 = crosse/arrière, 1 = cœur/barillet/ailes, 2 = railgun avant)
	local l0 = 0.86 + 0.16 * (0.5 + 0.5 * math.sin(t * 2.6)) + mvBoost
	local l1 = 0.88 + 0.18 * (0.5 + 0.5 * math.sin(t * 2.6 - 0.8)) + mvBoost
	local l2 = 0.86 + 0.16 * (0.5 + 0.5 * math.sin(t * 2.6 - 1.6)) + mvBoost

	-- Indexation cumulative RÉELLE du barillet (1/6 de tour = 60° conservé à chaque tir !)
	if etat.tir and etat.tir > 0 and etat.tir ~= info.dernierTirIndex then
		info.dernierTirIndex = etat.tir
		info.angleBarilletPrec = info.angleBarillet
		info.angleBarillet += math.rad(60)
		info.tirIndexDebut = etat.tir
	end
	local tourBarillet = info.angleBarillet
	if info.tirIndexDebut then
		local dtIdx = t - info.tirIndexDebut
		if dtIdx >= 0 and dtIdx < 0.16 then
			local u = outBack(seg(dtIdx, 0.015, 0.135), 1.15)
			tourBarillet = info.angleBarilletPrec + (info.angleBarillet - info.angleBarilletPrec) * u
		end
	end
	local tourExtra = 0
	-- Le cœur plasma interne garde une micro-rotation subtile et continue (donne la sensation d'énergie vivante)
	local tourCoreExtra = t * math.rad(22 + vitesseH * 0.8 + glisse * 36)

	-- 2) SORTIE DE L'ARME (Equip V2 — 0.72 s) :
	--    s < 0..0.355 s : GRAND geste de la main -> ARME COMPLÈTEMENT ÉTEINTE (LEDs + compteur off, déploiement mécanique)
	--    0.355..0.72 s  : PRISE BIEN EN MAIN -> verrouillage net + ALLUMAGE EN VAGUE (crosse -> cœur/compteur -> canon) !
	local s = etat.sortie and (t - etat.sortie) or 99
	if s < 0 then
		-- Déjà totalement éteint pendant le court délai de transition (RETARD_SORTIE) avant la montée
		l0, l1, l2 = 0, 0, 0
		tourCoreExtra = 0
	elseif s < 0.74 then
		if RGX_CUSTOM.sortie then
			declencherCustom(info, "sortie", etat.sortie, RGX_CUSTOM.sortie, 0.88 * vol, 1, 1.3, false)
		else
			sequence(info, "sortie", etat.sortie, s, SONS_SORTIE_RGX_FB, 0.15, vol, true)
		end
		-- Démarre la séquence éteint -> allumage de l'écran compteur exactement calée sur etat.sortie
		if info.bootSortie ~= etat.sortie then
			info.bootSortie = etat.sortie
			local ec = vue.compteurEcran or (info.pieces.Compteur_Ecran and info.pieces.Compteur_Ecran.p)
			if ec then
				M.majCompteur(ec, ec:GetAttribute("RGXValeur") or 0, "boot", info.accentRGX)
				local stEc = COMPTEURS[ec]
				if stEc then stEc.animT = etat.sortie end
			end
		end
		-- Déploiement mécanique ample pendant la montée (0.04..0.34 s) puis claquement net au verrouillage (0.35..0.41 s)
		local w = 36 * out3(seg(s, 0.04, 0.24)) * (1 - in2(seg(s, 0.34, 0.40)))
		w += 3.6 * math.sin(math.pi * seg(s, 0.40, 0.49))
		aile += w
		local sh = out3(seg(s, 0.05, 0.25)) * (1 - in2(seg(s, 0.34, 0.41)))
		shH_y += 0.0052 * k * sh
		shH_z += 0.0020 * k * sh
		shH_p += 3.0 * sh
		shB_y += 0.0036 * k * sh
		shB_p += 2.4 * sh
		tourExtra += math.rad(240) * out3(seg(s, 0.05, 0.38))

		if s < 0.355 then
			-- COMPLÈTEMENT ÉTEINT pendant la montée / prise en main initiale
			l0, l1, l2 = 0, 0, 0
			tourCoreExtra = 0
		else
			-- PRISE BIEN EN MAIN -> ALLUMAGE PROGRESSIF EN VAGUE (crosse -> cœur/ailes -> railgun avant) !
			local u0 = out3(seg(s, 0.355, 0.465))
			local u1 = out3(seg(s, 0.405, 0.535))
			local u2 = out3(seg(s, 0.455, 0.605))
			local p0 = 0.68 * math.sin(math.pi * seg(s, 0.355, 0.52))
			local p1 = 0.84 * math.sin(math.pi * seg(s, 0.405, 0.58))
			local p2 = 0.96 * math.sin(math.pi * seg(s, 0.455, 0.66))
			l0 = (u0 > 0.01) and (u0 * 0.94 + p0) or 0
			l1 = (u1 > 0.01) and (u1 * 0.96 + p1) or 0
			l2 = (u2 > 0.01) and (u2 * 0.96 + p2) or 0
			tourCoreExtra *= u1
		end
	end

	-- 3) TIR (Fire) : gros kick mécanique Shroud_Haut/Bas, vibration gullwing, gâchette, flash LEDs interne
	local dtTir = t - (etat.tir or -99)
	local ft = dtTir * 60
	if dtTir >= 0 and ft < 20 then
		if RGX_CUSTOM.tir then
			declencherCustom(info, "tir", etat.tir, RGX_CUSTOM.tir, 0.94 * vol, 1, 1.2, true)
		else
			sequence(info, "tir", etat.tir, dtTir, SONS_TIR_RGX_FB, 0.10, vol, false)
		end
		local kick = out3(seg(ft, 0, 1.8)) * (1 - out3(seg(ft, 1.8, 16)))
		shH_y += 0.0056 * k * kick
		shH_z += 0.0042 * k * kick
		shH_p += 3.6 * kick
		shB_y += 0.0034 * k * kick
		shB_z += 0.0022 * k * kick
		shB_p += 2.5 * kick
		local vib = { 0, 7, 19, 9, 13, 5, 7, 2.5, 3.5, 1, 1.4, 0.3, 0, 0, 0, 0, 0, 0, 0, 0, 0 }
		local i = math.clamp(math.floor(ft), 0, #vib - 2)
		aile += (vib[i + 1] + (vib[i + 2] - vib[i + 1]) * (ft - i)) * (1 - ads * 0.45)
		detente = 26 * seg(ft, 0, 1.2) * (1 - out3(seg(ft, 2.8, 10)))

		-- Impulsion lumineuse blanche/néon au tir qui file du cœur vers la bouche du canon
		local fCore = (1 - out3(seg(dtTir, 0, 0.14))) * 0.72
		local fCanon = (1 - out3(seg(dtTir, 0.015, 0.19))) * 0.85
		l0 += fCore * 0.45
		l1 += fCore
		l2 += fCanon
	end

	-- 4) RECHARGE (Reload — 2.00 s) : ouverture gullwing 72°, bascule Crane, échange cellules, claquement + power-up LEDs
	if etat.recharge then
		ignorerBarillet = true
		local dureeR = etat.rechargeDuree or 2.0
		local p = math.clamp((t - etat.recharge) / dureeR, 0, 1)
		if RGX_CUSTOM.recharge then
			declencherCustom(info, "recharge", etat.recharge, RGX_CUSTOM.recharge, 0.86 * vol, 2.0 / dureeR, dureeR + 0.5, false)
		else
			sequence(info, "recharge", etat.recharge, p, SONS_RECHARGE_RGX_FB, 0.08, vol, true)
		end
		aile += 74 * outBack(seg(p, 0.04, 0.15), 1.3) * (1 - in2(seg(p, 0.675, 0.715)))
		aile += 4.5 * math.sin(math.pi * seg(p, 0.715, 0.785))
		local sh = out3(seg(p, 0.04, 0.15)) * (1 - in2(seg(p, 0.68, 0.725)))
		shH_y += 0.0058 * k * sh
		shH_z += 0.0020 * k * sh
		shH_p += 3.5 * sh
		shB_y += 0.0042 * k * sh
		shB_p += 2.6 * sh
		-- Le Crane bascule proprement vers la gauche avec la cellule énergétique
		craneAng = 56 * out3(seg(p, 0.05, 0.16)) * (1 - in2(seg(p, 0.65, 0.71)))

		if p < 0.31 then
			local so = in2(seg(p, 0.155, 0.295))
			dx = -0.058 * k * so
			tourExtra += math.rad(260) * so
			cache = p > 0.28
		elseif p < 0.39 then
			cache = true
		else
			local monte = out3(seg(p, 0.39, 0.53))
			local rentre = io3(seg(p, 0.50, 0.64))
			local saut = math.sin(math.pi * seg(p, 0.635, 0.685))
			dx = -0.050 * k * (1 - rentre) + 0.0018 * k * saut
			dy = (-0.038 + 0.038 * monte) * k + 0.0022 * k * saut
			tourExtra += math.rad(-360) * (1 - out3(seg(p, 0.39, 0.68)))
		end

		-- Séquence lumineuse LEDs de recharge : décharge -> recharge -> explosion power-up au claquement (70-96 %)
		if p < 0.42 then
			local dim = 1 - 0.76 * out3(seg(p, 0.14, 0.30))
			l0, l1, l2 = dim, dim * 0.9, dim * 0.85
		elseif p < 0.70 then
			local remonte = 0.24 + 0.58 * io3(seg(p, 0.42, 0.67))
			l0, l1, l2 = remonte, remonte * 1.08, remonte * 0.92
		else
			local w0 = math.sin(math.pi * seg(p, 0.70, 0.88)) * 0.65
			local w1 = math.sin(math.pi * seg(p, 0.72, 0.92)) * 0.78
			local w2 = math.sin(math.pi * seg(p, 0.76, 0.96)) * 0.88
			l0 = 0.92 + w0
			l1 = 0.95 + w1
			l2 = 0.95 + w2
		end
	else
		-- Annulation propre immédiate si la recharge est interrompue (ex. passage au couteau)
		if info.sons and info.sons.recharge then
			info.sons.recharge = nil
			arreterPiste(info, "recharge")
		end
	end

	-- 5) INSPECTION (Inspect — 4.40 s) : mode Overclock complet + vague d'illumination RGX
	if etat.inspect and etat.inspectDuree then
		ignorerBarillet = true
		local dureeI = etat.inspectDuree
		local p = math.clamp((t - etat.inspect) / dureeI, 0, 1)
		if RGX_CUSTOM.inspect then
			declencherCustom(info, "inspect", etat.inspect, RGX_CUSTOM.inspect, 0.80 * vol, 4.35 / dureeI, dureeI + 0.6, false)
		else
			sequence(info, "inspect", etat.inspect, p, SONS_INSPECT_RGX_FB, 0.08, vol, true)
		end
		local ov = outBack(seg(p, 0.12, 0.23), 1.4) * (1 - in2(seg(p, 0.76, 0.81)))
		local snap = math.sin(math.pi * seg(p, 0.80, 0.85))
		aile += 52 * ov + 3.5 * snap
		shH_y += 0.0064 * k * ov
		shH_z += 0.0022 * k * ov
		shH_p += 3.8 * ov
		shB_y += 0.0048 * k * ov
		shB_p += 3.0 * ov
		-- Rotation mécanique fluide à haute vitesse des rouages / barillet (3 tours complets = 1080°)
		tourExtra += math.rad(1080) * io3(seg(p, 0.16, 0.79))

		-- Grande vague lumineuse RGX au moment où l'arme bascule pour montrer les deux flancs (48-68 %)
		local glowWave0 = math.sin(math.pi * seg(p, 0.46, 0.64)) * 0.68
		local glowWave1 = math.sin(math.pi * seg(p, 0.49, 0.67)) * 0.82
		local glowWave2 = math.sin(math.pi * seg(p, 0.52, 0.71)) * 0.88
		local lockPop = math.sin(math.pi * seg(p, 0.79, 0.88)) * 0.42
		l0 += 0.14 * ov + glowWave0 + lockPop * 0.7
		l1 += 0.22 * ov + glowWave1 + lockPop
		l2 += 0.22 * ov + glowWave2 + lockPop
	else
		if info.sons and info.sons.inspect then
			info.sons.inspect = nil
			arreterPiste(info, "inspect")
		end
	end

	-- Impulsion lumineuse sur tout le gun lors d'un kill (crescendo 1..4 -> Overdrive explosif à partir du 5e !)
	if info.killFlashT then
		local dtk = t - info.killFlashT
		local tier = info.killTier or 1
		if tier >= 5 then
			if dtk >= 0 and dtk < 1.15 then
				-- Impact initial + EXPLOSION OVERDRIVE au drop de 0.275 s (ailes & shrouds vibrent de puissance !)
				local pk1 = (1 - out3(seg(dtk, 0, 0.26))) * 0.85
				local dropWave = math.sin(math.pi * seg(dtk, 0.25, 0.98)) * 1.15
				local pk = math.max(pk1, dropWave)
				l0 += pk * 0.90
				l1 += pk * 1.05
				l2 += pk * 1.15
				-- Micro-flex mécanique Overdrive au drop (atténué en ADS pour garder une visée impeccable)
				local flex = math.sin(math.pi * seg(dtk, 0.26, 0.62)) * (1 - ads * 0.88)
				aile += 14 * flex
				shH_y += 0.0032 * k * flex
				shB_y += 0.0022 * k * flex
			else
				info.killFlashT = nil
			end
		else
			if dtk >= 0 and dtk < 0.38 then
				local ampK = 0.44 + (tier - 1) * 0.13
				local pk = (1 - out3(seg(dtk, 0, 0.38))) * ampK
				l0 += pk * 0.85
				l1 += pk
				l2 += pk * 1.1
			else
				info.killFlashT = nil
			end
		end
	end
	local alerteReset = 0
	if info.resetFlashT then
		local dtr = t - info.resetFlashT
		if dtr >= 0 and dtr < 0.38 then
			alerteReset = 1 - out3(seg(dtr, 0, 0.38))
		else
			info.resetFlashT = nil
		end
	end

	appliquerLedsRGX(info, l0, l1, l2, alerteReset)

	-- Visibilité du cœur turbine pendant l'échange de cellules en recharge
	for _, nomB in ipairs({ "Barillet_Cylinder", "Barillet_Cartouches", "Barillet_Neon_Core" }) do
		local pc = info.pieces[nomB]
		if pc and pc.p then pc.p.Transparency = cache and 1 or 0 end
	end

	local r = math.rad(aile)
	local cfAG = autour(hG, CFrame.Angles(0, 0, -r))
	local cfAD = autour(hD, CFrame.Angles(0, 0, r))
	local cfSH = CFrame.new(0, shH_y, shH_z) * autour(pSH, CFrame.Angles(math.rad(shH_p), 0, 0))
	local cfSB = CFrame.new(0, -shB_y, shB_z) * autour(pSB, CFrame.Angles(-math.rad(shB_p), 0, 0))
	local cfBar = CFrame.new(dx, dy, 0) * autour(C, CFrame.Angles(0, 0, tourBarillet + tourExtra))
	local cfBarCore = CFrame.new(dx, dy, 0) * autour(C, CFrame.Angles(0, 0, tourBarillet + tourExtra + tourCoreExtra))
	local cfCrane = (craneAng > 0.01) and autour(pCr, CFrame.Angles(0, 0, math.rad(craneAng))) or CFrame.new()

	return {
		Aile_Gauche = cfAG, Aile_Gauche_Verre = cfAG, Aile_Gauche_Neon = cfAG,
		Aile_Droite = cfAD, Aile_Droite_Verre = cfAD, Aile_Droite_Neon = cfAD,
		Shroud_Haut = cfSH, Shroud_Haut_Verre = cfSH, Shroud_Haut_Neon = cfSH,
		Shroud_Bas = cfSB, Shroud_Bas_Verre = cfSB, Shroud_Bas_Neon = cfSB,
		Barillet_Cylinder = cfBar, Barillet_Cartouches = cfBar, Barillet_Neon_Core = cfBarCore,
		Crane = cfCrane,
		Trigger = autour(pD, CFrame.Angles(-math.rad(detente), 0, 0)),
		ignorerBarillet = ignorerBarillet,
	}
end

---------------------------------------------------------------------------
-- PROFIL « BASIQUE » (2026-12-10) : les skins de base (docs/skins_basiques : Service, Frontier, Marshal, Ironclad,
-- Tactical). Le profil vient de la FICHE du skin (SKINS du serveur, profil = "Basique" -> attribut « Profil » de
-- l'outil -> vue.profil dans ClientJeu), jamais des noms de pièces : un 6e skin de base = une ligne SKINS + un modèle.
-- Les gestes (sortie, tir, recharge, inspection) sont ceux de ClientJeu, inchangés. Ici, les pièces mécaniques :
--   « Barillet* »  : indexé de 60° à chaque tir (même courbe que le RGX) ; la bascule et les tours de la recharge et
--                    de l'inspection viennent de ClientJeu (pivot autour de Marqueur_AxeGrue / CentreBarillet)
--   « Barillet_Cartouche_1..6 » (2026-12-10 soir) : une balle par chambre ; celle qui part disparaît à chaque tir, et
--                    à la recharge les douilles tombent puis les balles rentrent une par une (voir cartouchesBasique).
--                    Ancien modèle d'un seul bloc « Barillet_Cartouches » : caché entre l'éjection et le chargement
--   « Detente* »   : tirée de 26° au tir, autour de Marqueur_AxeDetente (attribut AxeDetente)
--   « Chien* » et « Grue* » : ClientJeu (chien abattu au tir puis réarmé ; la grue suit la bascule sans tourner)
-- Pas de LED, pas d'écran, pas de compteur. SONS « revolver classique », les mêmes pour tous les skins de base :
-- couches mécaniques faites maison (audio/basique_sons.py) + une détonation sous licence du Creator Store.
---------------------------------------------------------------------------
local SONS_BASIQUE = {
	-- [clé] = { id, volume (x volume des effets du joueur), duree de référence du geste (s) si le son est calé dessus }
	-- détonation : « AS_gun_shot-02 » (banque Audioscape du Creator Store, sous licence ; le tir des adversaires est le
	-- -04 de la même banque). Mesuré à l'AudioAnalyzer : ~4x moins fort que le tir du RGX (crête 0,41 contre 0,95) -> x3,2
	tir = { id = "rbxassetid://128598607431847", volume = 3.2 },
	-- couches mécaniques et pistes calées sur les gestes : faites maison (audio/basique_sons.py -> audio/basique/*.wav),
	-- volumes réglés à l'AudioAnalyzer (RMS) sur les pistes du RGX : sortie et recharge ~2 dB sous le RGX (un revolver
	-- classique est plus discret qu'une arme sci-fi), inspection au même niveau, kill entre le kill normal et le couteau
	tirMeca = { id = "rbxassetid://81686495303344", volume = 1.0 },  -- Basique_Tir_Meca : chien qui s'abat + index (0,075 s), ~10 dB sous la détonation
	vide = { id = "rbxassetid://99566714306299", volume = 0.6 },     -- Basique_Vide : tir à vide
	sortie = { id = "rbxassetid://115637968934869", volume = 0.85 }, -- Basique_Sortie : calé sur sortieSheriff (cale 0,33 s, chien 0,385 s)
	recharge = { id = "rbxassetid://100163426508771", volume = 1.0, duree = 2.0 }, -- Basique_Recharge : calé sur la recharge de 2,0 s (2026-12-10 soir : 6 cartouches à 0,80 ... 1,30 s, une par balle qui rentre ; avant 88947597001654, 4 cartouches) ; v3 (12-10 nuit, le user : « + de satisfaction ») : les 6 clics +3 à +5 dB, avant 98269161113408
	inspect = { id = "rbxassetid://90802374665041", volume = 0.7, duree = 4.4 },  -- Basique_Inspect : calé sur inspectionSheriff (4,4 s)
	kill = { id = "rbxassetid://107671614376939", volume = 1.2,      -- Basique_Kill : l'ancien son unique (secours si la série manque)
		-- (2026-12-10 soir, le user : « une série de 1 à 5 » et « un peu plus fort ») : Basique_Kill_1..5, selon la
		-- place du kill dans la série de la partie ; au-delà de 5, le 5e un peu plus aigu (comme le RGX)
		-- (fichiers déjà ~3 dB plus forts que l'ancien kill ; la montée 1 -> 5 est dans les fichiers : même Volume pour tous)
		serie = {
			{ id = "rbxassetid://138356951982818", volume = 1.3 }, -- Basique_Kill_1 : THOCK + douille (0,65 s)
			{ id = "rbxassetid://115427401611639", volume = 1.3 }, -- Basique_Kill_2 : + 2e douille plus claire (0,80 s)
			{ id = "rbxassetid://114121044742102", volume = 1.3 }, -- Basique_Kill_3 : + chien réarmé (1,0 s)
			{ id = "rbxassetid://113301510869130", volume = 1.3 }, -- Basique_Kill_4 : + barillet qui roule, douilles en cascade (1,2 s)
			{ id = "rbxassetid://117606746407196", volume = 1.3 }, -- Basique_Kill_5 : le final (1,6 s)
		},
	},
}
M.SONS_BASIQUE = SONS_BASIQUE -- (lecture seule : relevé des SoundId pendant les tests)
task.spawn(function()
	local liste = {}
	for _, s in pairs(SONS_BASIQUE) do
		if s.id ~= "" then table.insert(liste, modeleSonCache(s.id)) end
		for _, e in ipairs(s.serie or {}) do
			if e.id ~= "" then table.insert(liste, modeleSonCache(e.id)) end
		end
	end
	if #liste > 0 then pcall(function() ContentProvider:PreloadAsync(liste) end) end
end)

-- joue un son du profil Basique sur sa piste (une nouvelle occurrence coupe proprement la précédente)
local function jouerBasique(info, cle, debut, vol, dureeGeste)
	local s = SONS_BASIQUE[cle]
	if not s or s.id == "" then return end
	local vitesse = (s.duree and dureeGeste and dureeGeste > 0) and (s.duree / dureeGeste) or 1
	declencherCustom(info, cle, debut, s.id, s.volume * vol, vitesse, (s.duree or 1.5) + 0.6, false)
end

-- (2026-12-10 soir, le user : « qu'on voie les balles diminuer une par une dans le barillet à chaque tir, et à la
-- recharge les balles tomber, sortir du barillet, puis les autres qui viennent ») : les 6 pièces
-- « Barillet_Cartouche_1..6 » du modèle (découpées par blender/skins_basiques/separer_cartouches.py). Chaque chambre
-- est reconnue par son ANGLE autour de l'axe du barillet (jamais par le chiffre du nom) : la chambre k est celle qui
-- arrive en haut, face au canon, après k crans de 60°.
--   - au tir : la balle de la chambre qui vient de partir disparaît (le compte baisse une par une) ;
--   - recharge (p = avancement de 0 à 1) : à p 0,18 les 6 douilles sont poussées hors du barillet puis tombent
--     (canon vers le ciel : elles partent vers l'arrière, donc vers le bas), cachées à p 0,38 ; les 6 nouvelles balles
--     rentrent ensuite UNE PAR UNE, calées à p 0,40 ; 0,45 ... 0,65 (les clics de Basique_Recharge à 0,80 ... 1,30 s
--     sur 2,0 s), avant que le barillet se referme (p 0,68).
local CARTOUCHES_BASIQUE = { ejection = 0.18, cache = 0.38, chargement = 0.40, pas = 0.05, glisse = 0.03 }

local function preparerCartouches(info, vue, C)
	local liste = {}
	for nom, piece in pairs(info.pieces) do
		if string.match(nom, "^Barillet_Cartouche_%d$") and piece.p and piece.o then table.insert(liste, piece) end
	end
	if #liste ~= 6 then return false end
	-- arrière = à l'opposé du canon (repli : +Z, le canon de l'outil part vers -Z)
	local canon = info.pieces.Corps_Canon
	local arriere = Vector3.new(0, 0, 1)
	if canon and canon.o and canon.o.Position.Z > C.Z then arriere = Vector3.new(0, 0, -1) end
	local chambres = {}
	for _, piece in ipairs(liste) do
		local d = piece.o.Position - C
		local plan = Vector3.new(d.X, d.Y, 0)
		if plan.Magnitude < 1e-4 then return false end
		local k = math.floor((90 - math.deg(math.atan2(d.Y, d.X))) / 60 + 0.5) % 6
		if chambres[k] then return false end
		chambres[k] = { piece = piece, c0 = piece.o.Position, radial = plan.Unit, r = plan.Magnitude }
	end
	vue.cartouchesModele = true -- (ClientJeu : plus de douilles « génériques » en plus des vraies balles qui tombent)
	return { chambres = chambres, arriere = arriere }
end

local function cartouchesBasique(info, etat, t, cfBar, ex)
	local K, R = info.cartouches, CARTOUCHES_BASIQUE
	local n = math.floor(info.angleBarillet / math.rad(60) + 0.5)
	local tirees = math.clamp(6 - math.floor(tonumber(etat.balles) or 6), 0, 6)
	local duree = etat.rechargeDuree or 2
	local p = etat.recharge and math.clamp((t - etat.recharge) / duree, 0, 1) or nil
	for k = 0, 5 do
		local ch = K.chambres[k]
		local visible, decal, tourne = true, nil, nil
		if p and p >= R.ejection then
			if p < R.cache then
				-- éjection : la tige pousse les 6 douilles (0,05 s), puis elles tombent en s'écartant et en tournoyant
				local tau = (p - R.ejection) * duree - ((k * 5) % 6) * 0.007
				if tau > 0 then
					-- (2026-12-10 soir) chute un peu plus lente pour bien voir les balles tomber (avant 24 / 60, cachées à
					-- 0,35) ; elles ne s'écartent et ne tournoient qu'une fois SORTIES de leur chambre (~0,09 s de glisse :
					-- la balle entière fait ~3 fois le rayon du barillet, sinon le corps de douille traversait le barillet)
					local libre = math.max(tau - 0.05, 0)
					local s = ch.r * (1.2 * math.min(tau / 0.05, 1) + 18 * libre + 45 * libre * libre)
					local sortie = math.max(libre - 0.09, 0)
					decal = K.arriere * s + ch.radial * (ch.r * 2.2 * sortie / 0.3)
					tourne = CFrame.fromAxisAngle(ch.radial:Cross(K.arriere), sortie * (8 + (k % 3) * 3))
				end
			else
				-- chargement : la balle j rentre par l'arrière et se cale à p = chargement + j * pas
				local j = (k - n) % 6
				local cale = R.chargement + j * R.pas
				if p < cale - R.glisse then
					visible = false
				elseif p < cale then
					local u = (p - (cale - R.glisse)) / R.glisse
					decal = K.arriere * (ch.r * 2.4 * (1 - out3(u)))
				end
			end
		elseif ((n - 1 - k) % 6) < tirees then
			-- tir : cette chambre a déjà tiré depuis la dernière recharge (les plus récentes : n-1, n-2...)
			visible = false
		end
		local p0 = ch.piece.p
		local cible = visible and 0 or 1
		if p0.Transparency ~= cible then p0.Transparency = cible end
		if decal or tourne then
			local c0 = ch.c0
			ex[ch.piece.nom] = cfBar * CFrame.new(c0 + (decal or Vector3.zero)) * (tourne or CFrame.identity) * CFrame.new(-c0)
		end
	end
end

local function offsetsBasique(info, vue, etat, t)
	local C = etat.centre
	local vol = etat.volume or 0.8

	-- 1) indexation cumulative du barillet : 1/6 de tour à chaque tir, petit dépassement puis calage (comme le RGX)
	if etat.tir and etat.tir > 0 and etat.tir ~= info.dernierTirIndex then
		info.dernierTirIndex = etat.tir
		info.angleBarilletPrec = info.angleBarillet
		info.angleBarillet += math.rad(60)
		info.tirIndexDebut = etat.tir
	end
	local tour = info.angleBarillet
	if info.tirIndexDebut then
		local d = t - info.tirIndexDebut
		if d >= 0 and d < 0.16 then
			tour = info.angleBarilletPrec + (info.angleBarillet - info.angleBarilletPrec) * outBack(seg(d, 0.015, 0.135), 1.15)
		end
	end

	-- 2) sortie : une piste calée sur vue.debut (le geste sortieSheriff de ClientJeu)
	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.7 then jouerBasique(info, "sortie", etat.sortie, vol) end

	-- 3) tir : détonation + couche mécanique ; détente tirée puis relâchée (courbe du RGX)
	local detente = 0
	local dtTir = t - (etat.tir or -99)
	if dtTir >= 0 and dtTir < 0.34 then
		-- (2027-01-02) le tir à lui de ce skin (TirsSkins) ; sinon (pas encore chargé) l'ancienne détonation commune
		if info.tirSkin ~= etat.tir then
			info.tirSkin = etat.tir
			info.tirPropre = Tirs.jouer(vue.skinId, vol)
		end
		-- (le clic de chien commun part avec elle : chaque tir à lui a déjà sa mécanique)
		if not info.tirPropre then
			jouerBasique(info, "tir", etat.tir, vol)
			jouerBasique(info, "tirMeca", etat.tir, vol)
		end
		local ft = dtTir * 60
		detente = 26 * seg(ft, 0, 1.2) * (1 - out3(seg(ft, 2.8, 10)))
	end

	-- 4) recharge : piste calée sur la durée de la recharge ; cartouches cachées de l'éjection (p 0,18, douilles de
	-- ClientJeu) au début du chargement (p 0,40 : 1re cartouche du son à 0,80 s)
	local cache = false
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		local p = math.clamp((t - etat.recharge) / duree, 0, 1)
		jouerBasique(info, "recharge", etat.recharge, vol, duree)
		cache = p >= 0.18 and p < 0.40
	end

	-- 5) inspection : piste calée sur sa durée, coupée si l'inspection s'arrête (tir, recharge, rangement)
	if etat.inspect and etat.inspectDuree then
		jouerBasique(info, "inspect", etat.inspect, vol, etat.inspectDuree)
	elseif info.sons and info.sons.inspect then
		info.sons.inspect = nil
		arreterPiste(info, "inspect")
	end

	local ex = {}
	local cfBar = autour(C, CFrame.Angles(0, 0, tour))
	local cfDet = vue.axeDetente and autour(vue.axeDetente, CFrame.Angles(-math.rad(detente), 0, 0)) or nil
	for nom, piece in pairs(info.pieces) do
		if string.sub(nom, 1, 8) == "Barillet" then
			ex[nom] = cfBar
			if nom == "Barillet_Cartouches" and piece.p then piece.p.Transparency = cache and 1 or 0 end
		elseif cfDet and string.sub(nom, 1, 7) == "Detente" then
			ex[nom] = cfDet
		end
	end
	-- balles une par une (modèle à 6 pièces) : leur place et leur visibilité, par-dessus le tour du barillet
	if info.cartouches == nil then info.cartouches = preparerCartouches(info, vue, C) end
	if info.cartouches then cartouchesBasique(info, etat, t, cfBar, ex) end
	return ex
end

-- son de kill des skins de base (appelé par jouerSonKill de ClientJeu), rang = place du kill dans la série de la
-- partie : Basique_Kill_1..5 sur la piste commune des kills (un nouveau kill coupe proprement le précédent) ; au-delà
-- de 5, le 5e un peu plus aigu à chaque kill et chaque palier de 5 repart à la hauteur d'origine (comme le RGX)
-- (2026-12-11, le user : « les kills du sheriff de 1 à 4, que ça monte en intensité ») : la montée des fichiers
-- (~1 dB de 1 à 5) ne s'entendait pas -> chaque palier joue plus FORT et un peu plus AIGU (ClientJeu ajoute en plus
-- une note qui monte et une petite secousse à partir du 2e)
local MONTEE_KILL_BASIQUE = {
	{ vol = 0.85, vit = 1.00 },
	{ vol = 1.10, vit = 1.04 },
	{ vol = 1.40, vit = 1.08 },
	{ vol = 1.75, vit = 1.13 },
	{ vol = 1.85, vit = 1.00 }, -- le 5e (le final) : son propre fichier, plus grave, au moins aussi fort que le 4e
}
function M.killBasique(volume, rang)
	local s = SONS_BASIQUE.kill
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	local e = s.serie and s.serie[math.min(n, #s.serie)]
	if e and e.id ~= "" then
		local m = MONTEE_KILL_BASIQUE[math.min(n, #MONTEE_KILL_BASIQUE)]
		local vit = (n <= 5) and m.vit or vitesseKillRGX(n)
		jouerPisteRGX(INFO_KILLS, "killBanner", e.id, e.volume * m.vol * (volume or 0.8), vit, 2.5, false)
		return true
	end
	if s.id == "" then return false end
	jouer({ id = s.id, volume = s.volume, fixe = true, vie = 2 }, volume, true)
	return true
end
-- son ponctuel du profil (ex. "vide" : tir à vide, joué par tirer de ClientJeu)
function M.sonBasique(cle, volume)
	local s = SONS_BASIQUE[cle]
	if not s or s.id == "" then return false end
	jouer({ id = s.id, volume = s.volume, fixe = true, vie = 2 }, volume, true)
	return true
end

-- (2026-12-10) BUNDLE HOLLYQUILL (AnimsHollyquill) : son de kill de la série, effet de tir, sons ponctuels
function M.killHolly(vue, rang, volume)
	if not Holly then return false end
	Holly.sonKill(rang, volume)
	if vue and vue.type == "Sheriff" and vue.profil == "Hollyquill" then
		vue._skin = vue._skin or analyser(vue)
		pcall(de(Holly, "AnimsHollyquill", vue).kill, vue._skin, rang)
	end
	return true
end
function M.tirHolly(position, direction, echelle, parent, skinId)
	if Holly then de(Holly, "AnimsHollyquill", skinId).tir(position, direction, echelle, parent) end
end
function M.tirHollyDistant(position, volume, parent)
	return Holly ~= nil and Holly.tirDistant(position, volume, parent) == true
end
function M.sonHolly(cle, volume)
	return Holly ~= nil and Holly.son(cle, volume) == true
end

-- (2026-12-11) WYRMFIRE (AnimsWyrmfire) : son de kill de la série, jet de feu du tir, sons ponctuels
function M.killWyrm(vue, rang, volume)
	if not Wyrm then return false end
	Wyrm.sonKill(rang, volume)
	if vue and vue.type == "Sheriff" and vue.profil == "Wyrmfire" then
		vue._skin = vue._skin or analyser(vue)
		pcall(de(Wyrm, "AnimsWyrmfire", vue).kill, vue._skin, rang)
	end
	return true
end
function M.tirWyrm(position, direction, echelle, parent, skinId)
	if Wyrm then de(Wyrm, "AnimsWyrmfire", skinId).tir(position, direction, echelle, parent) end
end
function M.tirWyrmDistant(position, volume, parent)
	return Wyrm ~= nil and Wyrm.tirDistant(position, volume, parent) == true
end
function M.sonWyrm(cle, volume)
	return Wyrm ~= nil and Wyrm.son(cle, volume) == true
end

-- (2026-12-15) TIER 3 RARE (AnimsRare) : kill crescendo + flash cinétique, flash/son de tir teinté, sons ponctuels
function M.killRare(vue, rang, volume)
	if not Rare then return false end
	pcall(Rare.kill, (vue and vue.type == "Sheriff" and vue.profil == "Rare") and vue or nil, rang, volume)
	return true
end
function M.tirRare(position, direction, echelle, parent, couleur, volume, skinId)
	if Rare then Rare.tir(position, direction, echelle, parent, couleur, volume, skinId) end
end
function M.tirRareDistant(position, couleur, parent)
	if Rare then Rare.tirDistant(position, couleur, parent) end
end
function M.sonRare(cle, volume)
	if not Rare then return false end
	Rare.son(cle, volume)
	return true
end

-- (2026-12-15) TIER 4 EPIC v2 (AnimsEpic : 10 skins sur mesure — gestes, recharge, cinématiques, tirs & audio dédiés)
M.epic = Epic
function M.killEpic(vue, rang, volume, skinId)
	if not Epic then return false end
	local v = (vue and vue.type == "Sheriff" and vue.profil == "Epic") and vue or nil
	pcall(de(Epic, "AnimsEpic", skinId or v).kill, v, rang, volume, skinId or (v and v.skinId))
	return true
end
function M.tirEpic(position, direction, echelle, parent, couleur, volume, skinId)
	if Epic then de(Epic, "AnimsEpic", skinId).tir(position, direction, echelle, parent, couleur, volume, skinId) end
end
function M.tirEpicDistant(position, direction, couleur, parent, skinId)
	if Epic then de(Epic, "AnimsEpic", skinId).tirDistant(position, direction, couleur, parent, skinId) end
end
function M.sonEpic(cle, volume, skinId)
	if not Epic then return false end
	Epic.son(cle, volume, skinId)
	return true
end
function M.nomSortieEpic(skinId)
	return (Epic and Epic.nomSortie and Epic.nomSortie(skinId)) or "sortieSheriffEpic"
end
function M.nomInspectEpic(skinId)
	return (Epic and Epic.nomInspect and Epic.nomInspect(skinId)) or "inspectionSheriffEpic"
end
function M.nomAttenteEpic(skinId)
	return (Epic and Epic.nomAttente and Epic.nomAttente(skinId)) or "attenteEpic"
end

-- (2026-12-16) LÉGENDAIRE REQUIEM (AnimsRequiem) : gestes exclusifs, crescendo Do mineur, tir spectral, sons ponctuels
M.requiem = Requiem
function M.killRequiem(vue, rang, volume)
	if not Requiem then return false end
	Requiem.sonKill(rang, volume)
	if vue and vue.type == "Sheriff" and vue.profil == "Requiem" then
		vue._skin = vue._skin or analyser(vue)
		pcall(de(Requiem, "AnimsRequiem", vue).kill, vue._skin, rang)
	end
	return true
end
function M.tirRequiem(position, direction, echelle, parent, skinId)
	if Requiem then de(Requiem, "AnimsRequiem", skinId).tir(position, direction, echelle, parent) end
end
function M.tirRequiemDistant(position, volume, parent)
	return Requiem ~= nil and Requiem.tirDistant(position, volume, parent) == true
end
function M.sonRequiem(cle, volume)
	return Requiem ~= nil and Requiem.son(cle, volume) == true
end

-- (2026-12-22) skins premium : son de la série de kills (Sheriff en main ou rangé) ; en main, l'arme réagit aussi
M.premium = Premium
function M.killPremium(profil, vue, rang, volume)
	local enMain = animsPremium(vue)
	local a = enMain or (Premium and Premium.anims(profil))
	if not a then return false end
	a.sonKill(rang, volume)
	if enMain then
		vue._skin = vue._skin or analyser(vue)
		pcall(a.kill, vue._skin, rang)
	end
	return true
end

function M.offsets(vue, etat, t)
	if vue and vue.couteau then return Couteaux.offsets(vue, etat, t) end
	if animsPremium(vue) then
		vue._skin = vue._skin or analyser(vue)
		return animsPremium(vue).offsets(vue._skin, vue, etat, t)
	end
	-- (2026-12-10) bundle Hollyquill : Sheriff ET couteau (piquants, ampoules, barillet, grelot...)
	if vue and vue.profil == "Hollyquill" and Holly then
		vue._skin = vue._skin or analyser(vue)
		if vue.type == "Sheriff" then return de(Holly, "AnimsHollyquill", vue).offsets(vue._skin, vue, etat, t) end
		return de(Holly, "AnimsHollyquill", vue).offsetsCouteau(vue._skin, vue, etat, t)
	end
	-- (2026-12-11) Wyrmfire : mâchoire, chaleur de la lave, yeux, barillet, balles (Sheriff seulement : couteau de base)
	if vue and vue.profil == "Wyrmfire" and Wyrm and vue.type == "Sheriff" then
		vue._skin = vue._skin or analyser(vue)
		-- (_skin.wyrm = l'état d'AnimsWyrmfire, posé par son preparer : ne PAS l'écraser, il sert aussi au nettoyage)
		return de(Wyrm, "AnimsWyrmfire", vue).offsets(vue._skin, vue, etat, t)
	end
	-- (2026-12-16) Légendaire Requiem : linceuls flottants, couronne, barillet télékinétique, sceau 3D, 6 balles
	if vue and vue.profil == "Requiem" and Requiem and vue.type == "Sheriff" then
		vue._skin = vue._skin or analyser(vue)
		return de(Requiem, "AnimsRequiem", vue).offsets(vue._skin, vue, etat, t)
	end
	-- (2026-12-15) Tier 3 RARE (profil « Rare » : ailes/volets latéraux + glissière + néons réactifs)
	if vue and vue.profil == "Rare" and Rare and vue.type == "Sheriff" then
		return Rare.offsets(vue, etat, t)
	end
	-- (2026-12-15) Tier 4 EPIC (profil « Epic » : ailes + glissière fendue + noyau gyroscopique rotatif)
	if vue and vue.profil == "Epic" and Epic and vue.type == "Sheriff" then
		return de(Epic, "AnimsEpic", vue).offsets(vue, etat, t)
	end
	if not vue or vue.type ~= "Sheriff" or not etat.centre then return nil end
	vue._skin = vue._skin or analyser(vue)
	local info = vue._skin
	if vue.profil == "Basique" then
		return offsetsBasique(info, vue, etat, t)
	end
	if info.rgx then
		return offsetsRGX(info, vue, etat, t)
	end
	if info.eau then
		return de(Eau, "AnimsWaterGun", vue).offsets(info, vue, etat, t)
	end
	if not info.gaia then return nil end

	local k = etat.centre.Y / (GAIA.centre.Z - GAIA.prise.Z)
	local C = etat.centre
	local hG = versOutil(Vector3.new(GAIA.charniere.X, GAIA.prise.Y, GAIA.charniere.Z), k, GAIA.prise)
	local hD = versOutil(Vector3.new(-GAIA.charniere.X, GAIA.prise.Y, GAIA.charniere.Z), k, GAIA.prise)
	local pD = versOutil(GAIA.detente, k, GAIA.prise)

	local aile, tour, dx, dy, orbite, detente, cache = 0, 0, 0, 0, 0, 0, false
	local ignorerBarillet = false

	tour = t * math.rad(60)
	dy = 0.002 * k * math.sin(t * math.pi)
	orbite = -t * math.rad(60)

	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.4 then
		local f = s * 60
		sequence(info, "sortie", etat.sortie, s, SONS_SORTIE_GAIA, 0.15, etat.volume)
		aile += 18 * out3(seg(f, 5, 11)) * (1 - in2(seg(f, 12, 15)))
		tour += math.rad(60) * out3(seg(f, 9, 16))
	end

	local ft = (t - (etat.tir or -99)) * 60
	if ft >= 0 and ft < 16 then
		-- (2027-01-02) son tir à lui (TirsSkins) ; sinon (pas encore chargé) ses anciennes couches
		if info.tirSkin ~= etat.tir then
			info.tirSkin = etat.tir
			info.tirPropre = Tirs.jouer(vue.skinId, etat.volume)
		end
		if not info.tirPropre then sequence(info, "tir", etat.tir, ft / 60, SONS_TIR_GAIA, 0.1, etat.volume) end
		local vib = { 0, 3, 10, 4, 7, 2, 4, 0.5, 1.5, 0, 0, 0, 0, 0, 0, 0, 0 }
		local i = math.floor(ft)
		aile += vib[i + 1] + (vib[i + 2] - vib[i + 1]) * (ft - i)
		tour += math.rad(60) * out3(seg(ft, 1, 8))
		detente = 20 * seg(ft, 0, 1) * (1 - out3(seg(ft, 3, 10)))
		orbite -= math.rad(40) * out3(seg(ft, 1, 12))
	end

	if etat.recharge then
		ignorerBarillet = true
		local p = math.clamp((t - etat.recharge) / (etat.rechargeDuree or 2), 0, 1)
		sequence(info, "recharge", etat.recharge, p, SONS_RECHARGE_GAIA, 0.08, etat.volume)
		aile += 80 * outBack(seg(p, 0.05, 0.15), 1.3) * (1 - in2(seg(p, 0.68, 0.72)))
		aile += 4 * math.sin(math.pi * seg(p, 0.72, 0.78))
		if p < 0.30 then
			local so = in2(seg(p, 0.15, 0.28))
			dx = -0.062 * k * so
			tour += math.rad(180) * so
			cache = p > 0.27
		elseif p < 0.40 then
			cache = true
		else
			local monte = out3(seg(p, 0.40, 0.55))
			local rentre = io3(seg(p, 0.52, 0.64))
			local saut = math.sin(math.pi * seg(p, 0.64, 0.69))
			dx = -0.045 * k * (1 - rentre) + 0.0018 * k * saut
			dy = (-0.04 + 0.04 * monte) * k + 0.0025 * k * saut
			tour += math.rad(-120) * (1 - out3(seg(p, 0.40, 0.66)))
		end
		orbite -= math.rad(240) * io3(seg(p, 0.1, 0.8))
	end

	if etat.inspect and etat.inspectDuree then
		local p = math.clamp((t - etat.inspect) / etat.inspectDuree, 0, 1)
		sequence(info, "inspect", etat.inspect, p, SONS_INSPECT_GAIA, 0.08, etat.volume)
		aile += 25 * outBack(seg(p, 0.15, 0.25), 1.6) * (1 - in2(seg(p, 0.76, 0.80)))
		local h = 0.004 * k * io3(seg(p, 0.19, 0.31)) * (1 - io3(seg(p, 0.74, 0.80)))
		local saut = math.sin(math.pi * seg(p, 0.80, 0.84))
		dy += h + 0.0015 * k * saut
		tour += math.rad(720) * io3(seg(p, 0.17, 0.82))
		orbite -= math.rad(1080) * io3(seg(p, 0.15, 0.83))
		info.hInspect = h
	else
		info.hInspect = 0
	end

	local coeur = info.pieces.Barillet_Neon_CrystalCore
	if coeur then coeur.p.Transparency = cache and 1 or 0 end

	local r = math.rad(aile)
	local ex = {}
	ex.Wing_Left = autour(hG, CFrame.Angles(0, 0, -r))
	ex.Wing_Right = autour(hD, CFrame.Angles(0, 0, r))
	ex.Neon_Wing_Left, ex.Neon_Wing_Right = ex.Wing_Left, ex.Wing_Right
	ex.Barillet_Neon_CrystalCore = CFrame.new(dx, dy, 0) * autour(C, CFrame.Angles(0, 0, tour))
	ex.Barillet_Neon_CrystalShards = CFrame.new(0, info.hInspect or 0, 0) * autour(C, CFrame.Angles(0, 0, orbite))
	ex.Trigger = autour(pD, CFrame.Angles(-math.rad(detente), 0, 0))
	ex.ignorerBarillet = ignorerBarillet
	return ex
end

return M

