--[[
	SIX SHOTS — LES COULEURS DE SKINS (2026-12-23, demande du user : 4 couleurs à 10 Robux par skin au-dessus de RARE).
	ModuleScript « CouleursSkins » dans ReplicatedStorage, lu par le serveur et par les clients. Les teintes, une par une :
	PalettesCouleurs (fabriqué depuis docs/couleurs/palettes.json). Les couleurs du RGX, plus anciennes, ne passent pas ici.

	Une couleur = le MÊME modèle, les mêmes gestes et les mêmes sons que son skin de base, avec :
	  - sa carte de couleur (ReplicatedStorage.SkinsSA.<id>.Arme, et .Lame pour un couteau de bundle) et ses pièces unies ;
	  - les teintes de ses effets : éclat du tir, traînée, lueurs, finisher.

	LÉGÈRETÉ : rien n'est fabriqué d'avance. L'arme d'une couleur est montée la première fois qu'on la montre ou qu'on la
	donne (modele), et son module d'effets la première fois qu'elle sert (module) ; un téléphone ne garde donc que les
	couleurs qu'il voit, jamais les 72.

	EFFETS : les modules Anims<Skin> et Finisher<Skin> commencent par « local Color3 = CouleursSkins.pour(script) ». Le module
	d'origine reçoit le vrai Color3 (rien ne change) ; sa copie pour une couleur reçoit un Color3 dont fromRGB traduit chaque
	teinte du skin de base dans la palette de la couleur (teinte) : aucune couleur à recopier à la main dans ces modules.

	Nom de finisher d'une couleur : « <finisher de base>@<id> » (attribut « Finisher » de l'outil) ; decoupe(nom) -> base, id.
]]
local X = {}

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local PALETTES = require(ReplicatedStorage:WaitForChild("PalettesCouleurs"))

X.LISTE = PALETTES.LISTE
X.PAR_ID = {}
for _, p in ipairs(PALETTES.LISTE) do X.PAR_ID[p.id] = p end
-- le néon de Roblox pousse les teintes (le vert jade y vire au cyan, le rose au magenta) : une teinte plus sombre et plus franche
-- pour les pièces en néon du finisher (rôle « neon »)
for id, c in pairs({ Wyrmfire_Jade = Color3.fromRGB(12, 176, 46), Wyrmfire_Thunder = Color3.fromRGB(18, 50, 196),
	Wyrmfire_Albino = Color3.fromRGB(205, 36, 76), Wyrmfire_Hoard = Color3.fromRGB(200, 12, 14) }) do
	if X.PAR_ID[id] then X.PAR_ID[id].neon = c end
end

function X.est(id)
	return id ~= nil and X.PAR_ID[id] ~= nil
end
-- id du skin de base (l'id lui-même si ce n'est pas une de ces couleurs)
function X.base(id)
	local p = id ~= nil and X.PAR_ID[id]
	return p and p.base or id
end
function X.decoupe(nom)
	if type(nom) ~= "string" then return nom, nil end
	local base, id = string.match(nom, "^(.-)@(.+)$")
	if base then return base, X.PAR_ID[id] and id or nil end
	return nom, nil
end

---------------------------------------------------------------------------
-- 1. TEINTES : d'une couleur du skin de base à celle de la palette
-- ANCRES[base] = { { r, g, b, rôle } } : les teintes repères des modules d'effets du skin, et la teinte de la palette qui les
-- remplace. Une teinte repère donne exactement celle de la palette ; une autre suit la repère la plus proche en gardant son
-- écart (plus sombre, plus vive, un peu plus chaude). Les gris (fumée, acier, cendre) ne bougent pas. Rôle « a|b » : a pour
-- l'arme en main (Anims...), b pour le finisher. « garde » : cette teinte ne change pas (l'eau reste de l'eau).
---------------------------------------------------------------------------
local ANCRES = {
	Astral = { { 110, 232, 255, "accent|principal" }, { 228, 190, 102, "second" }, { 232, 194, 102, "second" }, { 54, 76, 146, "corps" } },
	Obsidian = { { 255, 96, 26, "accent|principal" }, { 186, 110, 68, "detail" }, { 48, 44, 52, "corps" }, { 255, 94, 24, "principal" },
		{ 184, 108, 66, "detail" }, { 255, 180, 60, "clair" } },
	Seraph = { { 255, 224, 118, "accent|principal" }, { 236, 230, 218, "corps" }, { 244, 238, 224, "corps" }, { 244, 208, 110, "detail" },
		{ 255, 234, 152, "principal" } },
	Specter = { { 48, 255, 202, "accent|principal" }, { 174, 184, 192, "second" }, { 28, 36, 42, "sombre" } },
	Plasma = { { 196, 74, 255, "accent|principal" }, { 214, 136, 74, "detail" }, { 226, 230, 240, "corps" } },
	Kitsune = { { 255, 76, 148, "accent|principal" }, { 226, 184, 92, "second" }, { 218, 48, 62, "detail|accent" }, { 246, 238, 228, "corps" } },
	Kraken = { { 28, 238, 224, "accent|principal" }, { 202, 152, 84, "detail" }, { 32, 74, 82, "corps" }, { 198, 148, 82, "detail" },
		{ 16, 42, 50, "sombre" }, { 160, 248, 240, "clair" }, { 48, 190, 185, "principal" } },
	Titan = { { 255, 174, 34, "accent|principal" }, { 234, 170, 44, "corps" } },
	Nova = { { 255, 76, 224, "accent|principal" }, { 216, 222, 234, "detail" }, { 224, 230, 244, "detail" }, { 132, 82, 226, "corps" } },
	Frostwyrm = { { 92, 208, 255, "accent|principal" }, { 202, 234, 255, "clair" }, { 168, 224, 255, "corps" }, { 84, 198, 255, "principal" },
		{ 200, 240, 255, "clair" }, { 110, 200, 255, "principal" } },
	Gaia = { { 255, 26, 52, "principal" }, { 255, 120, 140, "clair" }, { 244, 244, 250, "corps" } },
	WaterGun = { { 24, 196, 255, "accent|principal" }, { 40, 200, 255, "principal" }, { 190, 244, 255, "clair" }, { 205, 245, 255, "clair" },
		{ 255, 104, 64, "second" }, { 14, 40, 66, "sombre" }, { 38, 132, 232, "principal" }, { 22, 118, 222, "principal" }, { 10, 72, 190, "sombre" } },
	Requiem = { { 122, 36, 255, "accent" }, { 130, 42, 255, "principal" }, { 196, 128, 255, "principal" }, { 238, 212, 255, "clair" },
		{ 242, 224, 255, "clair" }, { 78, 18, 198, "sombre" }, { 82, 20, 198, "sombre" }, { 26, 16, 42, "sombre" }, { 22, 14, 36, "sombre" },
		{ 168, 172, 194, "second" }, { 28, 25, 38, "garde" }, { 46, 42, 60, "garde" } },
	Dawnlotus = { { 255, 104, 164, "principal" }, { 255, 120, 172, "principal" }, { 255, 176, 204, "clair" }, { 255, 170, 170, "principal" },
		{ 255, 200, 84, "second" }, { 255, 186, 70, "second" }, { 255, 243, 228, "clair" }, { 255, 214, 190, "clair" }, { 255, 196, 214, "clair" },
		{ 150, 220, 236, "garde" }, { 170, 226, 236, "garde" } },
	Reckoning = { { 255, 206, 120, "principal" }, { 255, 204, 112, "principal" }, { 255, 168, 56, "accent" }, { 255, 226, 168, "clair" },
		{ 255, 232, 178, "clair" }, { 255, 246, 224, "clair" }, { 190, 98, 14, "accent" }, { 104, 78, 40, "sombre" }, { 176, 138, 78, "second" } },
	Wyrmfire = { { 255, 92, 14, "accent|neon" }, { 255, 120, 24, "principal" }, { 255, 110, 30, "principal" }, { 255, 206, 96, "clair" },
		{ 255, 214, 120, "clair" }, { 255, 240, 200, "clair" }, { 112, 22, 6, "sombre" }, { 120, 24, 8, "sombre" }, { 205, 52, 10, "accent|neon" } },
	Hollyquill = { { 255, 200, 80, "second" }, { 255, 196, 70, "second" }, { 226, 172, 62, "detail" }, { 232, 244, 255, "clair" },
		{ 236, 246, 255, "clair" }, { 176, 224, 255, "principal" }, { 196, 32, 46, "corps" }, { 34, 120, 72, "crosse" }, { 122, 80, 52, "garde" },
		{ 92, 60, 40, "garde" }, { 96, 62, 40, "garde" }, { 238, 214, 182, "garde" }, { 26, 24, 30, "garde" }, { 60, 230, 110, "garde" },
		{ 255, 54, 54, "accent" }, { 214, 26, 40, "garde" }, { 30, 112, 62, "garde" } },
	-- (rôles « eteint », « allume », « plein_feu », « second_lumiere » : le sérum, dans p.lumieres)
	Mosquito = { { 70, 8, 20, "eteint" }, { 255, 34, 58, "allume" }, { 255, 96, 92, "plein_feu" }, { 92, 44, 255, "second_lumiere" },
		{ 255, 48, 72, "principal" }, { 255, 214, 206, "clair" }, { 58, 12, 30, "sombre" }, { 34, 32, 42, "garde" }, { 9, 8, 12, "garde" },
		{ 116, 108, 128, "garde" }, { 206, 212, 224, "garde" } },
	-- (deux lumières : le trésor « eteint », « allume », « plein_feu » ; la malédiction « maudit_... » ; toutes dans p.lumieres)
	Pirate = { { 70, 44, 16, "eteint" }, { 255, 146, 34, "allume" }, { 255, 172, 74, "plein_feu" }, { 12, 60, 58, "maudit_eteint" },
		{ 38, 214, 190, "maudit_allume" }, { 120, 250, 226, "maudit_plein_feu" }, { 255, 186, 78, "principal" }, { 255, 236, 190, "clair" },
		{ 196, 146, 62, "detail" }, { 74, 40, 26, "crosse" }, { 62, 50, 44, "garde" } },
	-- (2026-12-31, mission COUTEAUX) les couteaux à eux : leurs repères viennent de docs/couteaux/couleurs/ANCRES.lua
	-- (en main : le foyer et la vapeur ; finisher : arêtes et rails, roues, fanal et fenêtres, volumes, fumée ; teintes dans p.lumieres)
	-- (2027-01-02, SKINS V3) BLACKTHORN : le couteau (PLANTED) et le Sheriff (ROPED IN) ont les mêmes rôles, dans p.lumieres
	-- (docs/skins_v3/outils/rassembler_couleurs.py) ; les étincelles et la braise restent orange
	K_Blackthorn = { { 104, 108, 112, "plat" }, { 212, 216, 220, "acier" }, { 58, 60, 62, "monture" }, { 158, 166, 146, "manche" },
		{ 150, 154, 158, "boulon" }, { 170, 178, 156, "corde" }, { 206, 212, 192, "fibre" }, { 208, 208, 194, "bouffee" },
		{ 236, 240, 244, "garde" }, { 152, 150, 148, "garde" }, { 206, 200, 188, "garde" }, { 255, 236, 190, "garde" }, { 255, 158, 62, "garde" },
		{ 226, 84, 30, "garde" } },
	Blackthorn = { { 104, 108, 112, "plat" }, { 212, 216, 220, "acier" }, { 58, 60, 62, "monture" }, { 158, 166, 146, "manche" },
		{ 150, 154, 158, "boulon" }, { 170, 178, 156, "corde" }, { 206, 212, 192, "fibre" }, { 208, 208, 194, "bouffee" },
		{ 236, 240, 244, "garde" }, { 152, 150, 148, "garde" }, { 206, 200, 188, "garde" }, { 255, 236, 190, "garde" }, { 255, 158, 62, "garde" },
		{ 226, 84, 30, "garde" } },
	-- (2027-01-02, SKINS V2) SWITCHBACK et ANDROMEDA : le couteau et le Sheriff ont les mêmes rôles (teintes dans p.lumieres, réunies par
	-- docs/skins_v2/outils/rassembler_couleurs.py). QUICKDRAW n'a aucune teinte dans son module : pas de repère.
	K_Switchback = { { 160, 176, 180, "manche" }, { 52, 61, 67, "rainure" }, { 190, 196, 202, "vis" }, { 198, 164, 104, "laiton" },
		{ 222, 226, 232, "lame" }, { 166, 174, 184, "garde" }, { 214, 226, 232, "arc" }, { 150, 166, 178, "garde" }, { 240, 246, 248, "garde" },
		{ 190, 200, 206, "garde" } },
	Switchback = { { 160, 176, 180, "manche" }, { 52, 61, 67, "rainure" }, { 190, 196, 202, "vis" }, { 198, 164, 104, "laiton" },
		{ 222, 226, 232, "lame" }, { 166, 174, 184, "garde" }, { 214, 226, 232, "arc" }, { 150, 166, 178, "garde" }, { 240, 246, 248, "garde" },
		{ 190, 200, 206, "garde" } },
	-- (« voile_nuit » : la nuit posée sur la victime ; jamais rouge, même pour Red Giant)
	K_Andromeda = { { 212, 162, 74, "oro" }, { 255, 226, 178, "noyau" }, { 190, 92, 26, "braise" }, { 22, 26, 70, "ciel|voile_nuit" },
		{ 96, 168, 226, "bras" }, { 58, 92, 190, "bras_fonce" }, { 196, 62, 140, "neb_foncee" }, { 190, 134, 62, "noyau_dore" },
		{ 232, 118, 150, "nebuleuse" } },
	Andromeda = { { 212, 162, 74, "oro" }, { 255, 226, 178, "noyau" }, { 22, 26, 70, "ciel|voile_nuit" }, { 96, 168, 226, "bras" },
		{ 232, 118, 150, "nebuleuse" }, { 244, 206, 128, "or_clair" }, { 196, 62, 12, "lave" }, { 112, 190, 84, "terre" } },
}

-- OKLab : la distance et les mélanges y suivent l'œil (en RVB, un jaune assombri vire au vert)
local function lin(x) return x <= 0.04045 and x / 12.92 or ((x + 0.055) / 1.055) ^ 2.4 end
local function gam(x) return x <= 0.0031308 and 12.92 * x or 1.055 * x ^ (1 / 2.4) - 0.055 end
local function versLab(c)
	local r, g, b = lin(c.R), lin(c.G), lin(c.B)
	local l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ^ (1 / 3)
	local m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ^ (1 / 3)
	local s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ^ (1 / 3)
	return { L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
		b = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s }
end
local function brut(L, a, b)
	local l = (L + 0.3963377774 * a + 0.2158037573 * b) ^ 3
	local m = (L - 0.1055613458 * a - 0.0638541728 * b) ^ 3
	local s = (L - 0.0894841775 * a - 1.2914855480 * b) ^ 3
	return 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
		-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
end
local function versCouleur(L, a, b)
	-- trop vif pour l'écran : on baisse la saturation, jamais la teinte
	local k = 1
	for _ = 1, 12 do
		local r, g, v = brut(L, a * k, b * k)
		if math.min(r, g, v) >= -0.002 and math.max(r, g, v) <= 1.002 then break end
		k *= 0.92
	end
	local r, g, v = brut(L, a * k, b * k)
	return Color3.new(gam(math.clamp(r, 0, 1)), gam(math.clamp(g, 0, 1)), gam(math.clamp(v, 0, 1)))
end

local ancresLab = {}
local function ancres(base)
	local t = ancresLab[base]
	if not t then
		t = {}
		for _, a in ipairs(ANCRES[base] or {}) do
			local c = Color3.fromRGB(a[1], a[2], a[3])
			local r1, r2 = string.match(a[4], "^(.-)|(.+)$")
			table.insert(t, { c = c, lab = versLab(c), arme = r1 or a[4], fin = r2 or a[4] })
		end
		ancresLab[base] = t
	end
	return t
end

-- la couleur c du skin de base, dans la palette id ; finisher = true : rôles du finisher (sinon ceux de l'arme en main)
function X.teinte(id, c, finisher)
	local p = X.PAR_ID[id]
	if not p then return c end
	local lab = versLab(c)
	local proche, dMin = nil, math.huge
	for _, a in ipairs(ancres(p.base)) do
		local d = (0.5 * (a.lab.L - lab.L)) ^ 2 + (a.lab.a - lab.a) ^ 2 + (a.lab.b - lab.b) ^ 2
		if d < dMin then proche, dMin = a, d end
	end
	local C = math.sqrt(lab.a ^ 2 + lab.b ^ 2)
	if not proche or (C < 0.022 and dMin > 1e-5) then return c end
	local role = finisher and proche.fin or proche.arme
	if role == "garde" then return c end
	local but = p[role] or p.lumieres and (role == "second_lumiere" and p.lumieres.second or p.lumieres[role])
	if not but then return c end
	if dMin <= 1e-5 then return but end
	local v = versLab(but)
	local L = math.clamp(v.L * math.clamp(lab.L / math.max(proche.lab.L, 0.05), 0.35, 1.7), 0, 0.985)
	local Ca = math.sqrt(proche.lab.a ^ 2 + proche.lab.b ^ 2)
	local Cv = math.sqrt(v.a ^ 2 + v.b ^ 2) * math.clamp(C / math.max(Ca, 0.02), 0.15, 1.5)
	local ecart = math.atan2(lab.b, lab.a) - math.atan2(proche.lab.b, proche.lab.a)
	ecart = (ecart + math.pi) % (2 * math.pi) - math.pi
	local h = math.atan2(v.b, v.a) + 0.6 * math.clamp(ecart, -1, 1)
	return versCouleur(L, Cv * math.cos(h), Cv * math.sin(h))
end

-- pour les modules d'effets : le Color3 du module (voir l'en-tête)
function X.pour(module)
	local id = module:GetAttribute("Variante")
	if not X.PAR_ID[id] then return Color3 end
	local finisher = string.sub(module.Name, 1, 8) == "Finisher"
	local vues = {}
	return setmetatable({
		fromRGB = function(r, g, b)
			local cle = (r or 0) * 65536 + (g or 0) * 256 + (b or 0)
			local v = vues[cle]
			if not v then
				v = X.teinte(id, Color3.fromRGB(r, g, b), finisher)
				vues[cle] = v
			end
			return v
		end,
	}, { __index = Color3 })
end

-- les objets 3D d'un module d'effets. Leurs couleurs sont peintes dans les sommets : une couleur à 10 Robux a sa version repeinte
-- (ReplicatedStorage.EffetsCouleurs.<id>, blender/couleurs/effets_finisher.py) ; sinon, le dossier du skin de base
function X.objets(module, nom)
	local d = ReplicatedStorage:FindFirstChild("EffetsCouleurs")
	local id = module:GetAttribute("Variante")
	return d and id and d:FindFirstChild(id) or ReplicatedStorage:FindFirstChild(nom)
end

-- les images de particules peintes en dur (pétale rose, feuille d'or, cire rouge, éclairs) : pour une couleur, leur version grise,
-- que le module teinte (blender/couleurs/particules_neutres.py). Renvoie les images, et leurs teintes (blanc pour le skin de base)
local function r(a, b, c) return Color3.fromRGB(a, b, c) end
local IMAGES = {
	Dawnlotus = {
		petale = { "rbxassetid://87985918414740", Moonrise = r(226, 226, 255), Marigold = r(255, 190, 60), Nile = r(120, 142, 255), Hibiscus = r(255, 112, 98) },
		eclair = { "rbxassetid://111208288104848", Moonrise = r(196, 210, 255), Marigold = r(255, 210, 110), Nile = r(130, 214, 255), Hibiscus = r(255, 160, 130) },
	},
	Reckoning = {
		feuille = { "rbxassetid://80236532521846", Grace = r(214, 228, 255), Liberty = r(240, 150, 100), Wrath = r(255, 124, 46), Imperial = r(255, 208, 110) },
		cire = { "rbxassetid://75907736140882", Grace = r(40, 112, 235), Liberty = r(240, 132, 32), Wrath = r(244, 92, 20), Imperial = r(146, 60, 226) },
		eclair = { "rbxassetid://109653838994621", Grace = r(206, 226, 255), Liberty = r(255, 220, 160), Wrath = r(255, 176, 116), Imperial = r(228, 200, 255) },
	},
}
function X.images(module, images)
	local p = X.PAR_ID[module:GetAttribute("Variante")]
	local neutres = p and IMAGES[p.base]
	local vues, teintes = table.clone(images), {}
	for cle in pairs(images) do teintes[cle] = ColorSequence.new(Color3.new(1, 1, 1)) end
	for cle, n in pairs(neutres or {}) do
		local c = n[string.match(p.id, "_(.+)$")]
		if c then vues[cle], teintes[cle] = n[1], ColorSequence.new(c) end
	end
	return vues, teintes
end

-- part de la lumière gardée dans la vitrine (sinon les teintes claires y brûlent : First Snow était tout blanc). Calculée : 0,24 /
-- clarté de la texture (85e centile), 1 au plus, 0,5 au plus pour Reckoning, Dawnlotus, Mosquito et Pirate. « _Couteau » = son couteau
-- (deux fois moins : une grande lame plate renvoie toute la lampe).
X.VITRINE = {
	Astral_Aurora = .39, Astral_Jupiter = .85, Astral_Lunar = .88, Astral_Zodiac = .71, Dawnlotus_Hibiscus = .34, Dawnlotus_Marigold = .40,
	Dawnlotus_Moonrise = .36, Dawnlotus_Nile = .35, Frostwyrm_Mammoth = .59, Frostwyrm_Orca = .41, Frostwyrm_Sunrise = .42, Gaia_Amber = .75,
	Gaia_Lagoon = .47, Gaia_Orchid = .68, Hollyquill_FirstSnow = .30, Hollyquill_FirstSnow_Couteau = .14, Hollyquill_Gingerbread = .77,
	Hollyquill_Gingerbread_Couteau = .16, Hollyquill_SilentNight = .39, Hollyquill_SilentNight_Couteau = .20, Hollyquill_Sugarplum = .48,
	Hollyquill_Sugarplum_Couteau = .15, Kitsune_Lantern = .64, Kitsune_Maple = .43, Kitsune_Matcha = .47, Kitsune_Willow = .38, Kraken_Abyss = .59,
	Kraken_Coral = .40, Kraken_Pearl = .39, Mosquito_Dragonfly = .46, Mosquito_RosyMoth = .34, Mosquito_Scarab = .50, Mosquito_Wasp = .45,
	Nova_BlackHole = .55, Nova_Prism = .32, Nova_Retro = .36, Nova_Rocket = .41, Obsidian_Ashfall = .88, Obsidian_Geode = .65, Obsidian_Malachite = .81,
	Obsidian_Sulfur = .80, Pirate_Buccaneer = .50, Pirate_Ghost_Ship = .50, Pirate_Old_Map = .50, Pirate_Parrot = .47, Plasma_Bubblegum = .42, Plasma_Reactor = .60, Plasma_Voltage = .60, Reckoning_Grace = .29, Reckoning_Imperial = .32,
	Reckoning_Liberty = .50, Reckoning_Wrath = .50, Requiem_Banshee = .64, Requiem_Boneyard = .60, Requiem_Candlelit = .88, Requiem_Vampire = .61,
	Seraph_Cameo = .30, Seraph_Eden = .55, Seraph_Fallen = .61, Seraph_Mosaic = .74, Specter_Sandstorm = .83, Specter_Thermal = .92,
	Specter_Whiteout = .48, Titan_BigRig = .49, Titan_Locomotive = .60, Titan_Mecha = .52, Titan_Rescue = .55, WaterGun_Lemonade = .33,
	WaterGun_Watermelon = .77, Wyrmfire_Albino = .32, Wyrmfire_Hoard = .55, Wyrmfire_Jade = .46, Wyrmfire_Thunder = .51,
	-- (2027-01-02, SKINS V3) BLACKTHORN
	Blackthorn_Sandstorm = .66, Blackthorn_Redwood = .53, Blackthorn_Snowblind = .43, Blackthorn_NightPatrol = .96,
	-- (2027-01-02, SKINS V2)
	Switchback_Rosewood = .53, Switchback_Ivory = .37, Switchback_Blackout = 1, Switchback_Emerald = .50, Andromeda_RedGiant = .58,
	Andromeda_Pulsar = .49, Andromeda_Stardust = .44, Andromeda_Wormhole = .62,
}
function X.vitrine(id, couteau)
	local p = X.PAR_ID[id]
	-- (2026-12-31) la couleur d'un couteau à lui : la lumière de son couteau de base (la grande lame est la même)
	if p and string.sub(p.base, 1, 2) == "K_" then return X.VITRINE[id] end
	return X.VITRINE[couteau and id .. "_Couteau" or id] or (p and 1) or nil
end

---------------------------------------------------------------------------
-- 2. MODULES D'EFFETS : la copie d'un module pour une couleur (nil : pas une couleur, ou module en erreur)
---------------------------------------------------------------------------
local modules = {}
local dossierModules
function X.module(nom, id)
	if not X.PAR_ID[id] then return nil end
	local cle = nom .. "@" .. id
	if modules[cle] == nil then
		local source = ReplicatedStorage:FindFirstChild(nom)
		local r = false
		if source then
			if not dossierModules then
				dossierModules = Instance.new("Folder")
				dossierModules.Name = "CouleursModules"
				dossierModules.Parent = script
			end
			local copie = source:Clone()
			copie:SetAttribute("Variante", id)
			copie.Parent = dossierModules
			local ok, m = pcall(require, copie)
			if ok and type(m) == "table" then
				r = m
			else
				warn("[SIX SHOTS] " .. cle .. " : " .. tostring(m))
			end
		end
		modules[cle] = r
	end
	return modules[cle] or nil
end
-- le module d'origine, ou sa copie si id est une couleur
function X.choisir(mod, nom, id)
	if not mod or id == nil or not X.PAR_ID[id] then return mod end
	return X.module(nom, id) or mod
end

---------------------------------------------------------------------------
-- 3. L'ARME : une copie de l'outil du skin de base, habillée
---------------------------------------------------------------------------
local function pieceUnie(liste, nom)
	local prefixe
	for _, u in ipairs(liste or {}) do
		if u[1] == nom then return u end
		if string.sub(u[1], 1, 1) == "*" then
			if string.find(nom, string.sub(u[1], 2), 1, true) then prefixe = prefixe or u end
		elseif string.sub(nom, 1, #u[1]) == u[1] then
			prefixe = prefixe or u
		end
	end
	return prefixe
end
local function matiere(nom)
	local ok, m = pcall(function() return (Enum.Material :: any)[nom] end)
	return ok and m or nil
end
local NEUTRES = { Mosquito = "MosquitoAilesNeutres", WaterGun = "WaterGunEauNeutre" }
-- (2026-12-31) les lueurs d'un couteau (carte émissive) : la palette donne la teinte de chaque pièce, et sa force si elle change ;
-- sans palette, celles du couteau de base (la braise du BLACKTHORN reste pilotée par AnimsBlackthorn)
-- (2027-01-01, bundles) pareil pour un Sheriff à carte émissive (ANDROMEDA) : sa palette a un champ `emissif`
local function lueurs(neuf, avant, emissif, piece)
	local l = emissif and (emissif[piece] or emissif.defaut)
	pcall(function()
		neuf.EmissiveTint = l and l[1] or avant.EmissiveTint
		neuf.EmissiveStrength = l and l[2] or avant.EmissiveStrength
	end)
end
-- genre = "Sheriff" ou "Knife" (le couteau d'un bundle)
function X.habiller(outil, id, genre)
	local p = X.PAR_ID[id]
	if not p then return outil end
	local dossier = ReplicatedStorage:FindFirstChild("SkinsSA")
	dossier = dossier and dossier:FindFirstChild(id)
	local sa = dossier and dossier:FindFirstChild(genre == "Knife" and "Lame" or "Arme")
	local unis = genre == "Knife" and p.couteau or p.unis
	-- maillages dont la couleur est peinte dans les sommets : la même forme en gris (ailes du Mosquito, eau du Water Gun)
	local neutres = NEUTRES[p.base] and ReplicatedStorage:FindFirstChild(NEUTRES[p.base])
	local eau = p.eau and p.eau[2][2]:Lerp(p.eau[3][2], 0.30)
	for _, d in ipairs(outil:GetDescendants()) do
		if d:IsA("BasePart") then
			local avant = d:FindFirstChildOfClass("SurfaceAppearance")
			if avant then
				if sa then
					local neuf = sa:Clone()
					if p.emissif or genre == "Knife" and string.sub(p.base, 1, 2) == "K_" then lueurs(neuf, avant, p.emissif, d.Name) end
					avant:Destroy()
					neuf.Parent = d
					-- (le temps que sa texture arrive : la couleur moyenne de CETTE pièce dans sa texture, calculée en mode Edit)
					d.Color = dossier:GetAttribute((genre == "Knife" and "K_" or "") .. d.Name) or p.corps
				end
			else
				local n = neutres and d:IsA("MeshPart") and neutres:FindFirstChild(d.Name, true)
				if n and n:IsA("MeshPart") and string.sub(d.Name, 1, 9) ~= "Marqueur_" then d:ApplyMesh(n) end
				if eau and string.sub(d.Name, 1, 4) == "Eau_" then d.Color = eau end
				local u = pieceUnie(unis, d.Name)
				if u then
					d.Color = u[2]
					if u[3] then d.Transparency = u[3] end
					local m = u[4] and matiere(u[4])
					if m then d.Material = m end
				end
			end
		end
	end
	outil:SetAttribute("Skin", id)
	outil:SetAttribute("Variante", id)
	if genre == "Knife" then return outil end
	outil:SetAttribute("AccentRGX", p.accent) -- (éclat du tir des EPIC, couleur envoyée avec le finisher)
	local fin = outil:GetAttribute("Finisher")
	if type(fin) ~= "string" or fin == "" then -- (Gaia et Water Gun : reconnus à leurs pièces, comme ArenaServer.lancerFinisher)
		fin = outil:FindFirstChild("Reservoir_Verre_G", true) and "Eau" or "Gaia"
	end
	outil:SetAttribute("Finisher", fin .. "@" .. id)
	return outil
end

-- le modèle d'une arme : celui d'ArenaModeles, ou celui d'une couleur, monté à la demande. Chez le client, les MAX_MODELES
-- dernières couleurs montrées sont gardées dans ArenaModeles (copie locale) ; au serveur, hors de vue des clients.
local MAX_MODELES = 10
local montes = {} -- { { cle, modele } }, le plus récent à la fin
local function modele(genre, id)
	local dossier = ReplicatedStorage:FindFirstChild("ArenaModeles")
	if not dossier or id == nil then return nil end
	local cle = tostring(genre) .. "_" .. tostring(id)
	local p = X.PAR_ID[id]
	if not p then return dossier:FindFirstChild(cle) end
	for i, e in ipairs(montes) do
		if e.cle == cle then
			table.remove(montes, i)
			table.insert(montes, e)
			return e.modele
		end
	end
	local base = dossier:FindFirstChild(genre .. "_" .. p.base)
	if not base then return nil end
	local m = base:Clone()
	m.Name = cle
	if genre ~= "Knife" or p.lame then X.habiller(m, id, genre) end
	if RunService:IsClient() then m.Parent = dossier end
	table.insert(montes, { cle = cle, modele = m })
	if #montes > MAX_MODELES then table.remove(montes, 1).modele:Destroy() end
	return m
end
-- X.apres(modele, genre, id) : posé par PretChargement chez le client (secours d'une texture refusée par Roblox)
function X.modele(genre, id)
	local m = modele(genre, id)
	if m and X.apres then X.apres(m, genre, id) end
	return m
end

-- d'avance, au calme : le modèle, la texture et les modules d'effets d'une couleur (celle d'un joueur de la partie), pour que
-- son premier tir et son premier kill ne fassent pas de saccade
local prets = {}
function X.preparer(id, noms)
	if not X.PAR_ID[id] or prets[id] then return false end
	prets[id] = true
	task.defer(function()
		for _, nom in ipairs(noms) do
			X.module(nom, id)
			task.wait(0.1)
		end
	end)
	return true
end
local EFFETS = { WaterGun = { "AnimsWaterGun", "FinisherEau" }, Gaia = {} } -- (Gaia : ses effets lisent la palette directement)
for _, b in ipairs({ "Hollyquill", "Wyrmfire", "Requiem", "Dawnlotus", "Reckoning", "Mosquito", "Pirate" }) do EFFETS[b] = { "Anims" .. b, "Finisher" .. b } end
-- (2027-01-01, mission BUNDLES) les Sheriffs assortis aux couteaux : « AnimsAndromeda » est le module du couteau, le leur dit « Sheriff »
for _, b in ipairs({ "Switchback", "Andromeda", "Blackthorn" }) do EFFETS[b] = { "AnimsSheriff" .. b, "FinisherSheriff" .. b } end
-- (2026-12-31) couleur d'un couteau à lui : les modules de sa fiche (Couteaux, lu à la demande : il charge déjà ce module)
local function effets(base)
	local profil = string.match(base, "^K_(.+)$")
	if not profil then return EFFETS[base] or { "AnimsEpic", "FinisherEpic" } end
	local noms = {}
	local ok, r = pcall(function() return require(ReplicatedStorage:WaitForChild("Couteaux")).FICHES[profil] end)
	for _, cle in ipairs({ "anims", "finisher" }) do
		if ok and r and r[cle] then table.insert(noms, r[cle]) end
	end
	return noms
end
-- chez le client (Finishers) : dès qu'un joueur a en main une arme de couleur, ses effets se préparent ; la couleur que CE joueur
-- équipe se prépare tout de suite (au lobby, avant le match)
function X.veiller()
	local moi = game:GetService("Players").LocalPlayer
	-- (2026-12-23, textures_v7) toutes les textures d'armes : ce module les fait arriver d'avance, dans le bon ordre
	task.spawn(function()
		local m = ReplicatedStorage:WaitForChild("PretChargement", 20)
		local ok, r = pcall(function() return m and require(m) end)
		if ok and type(r) == "table" then r.demarrer() else warn("[SIX SHOTS] PretChargement : " .. tostring(r or "module absent")) end
	end)
	-- (2027-01-02) le tir à lui du Sheriff équipé (TirsSkins) : chargé dès le lobby, prêt au premier coup de feu. (lu à la demande : il
	-- charge déjà ce module)
	local function chargerTir(id)
		local ok, T = pcall(function() return require(ReplicatedStorage:WaitForChild("TirsSkins")) end)
		if ok then T.charger(id) end
	end
	local function equipee()
		for _, cle in ipairs({ "eqS", "eqK" }) do
			local id = string.match(tostring(moi:GetAttribute("Lobby")), '"' .. cle .. '":"([^"]+)"')
			if id and cle == "eqS" then chargerTir(id) end
			local p = id and X.PAR_ID[id]
			if p then X.preparer(id, effets(p.base)) end
		end
	end
	moi:GetAttributeChangedSignal("Lobby"):Connect(equipee)
	task.defer(equipee)
	local function outil(o)
		local id = o:IsA("Tool") and o:GetAttribute("Variante")
		local p = id and X.PAR_ID[id]
		if p then X.preparer(id, effets(p.base)) end
		if o:IsA("Tool") and o.Name ~= "Knife" and o.Parent == moi.Character then chargerTir(o:GetAttribute("Skin")) end
		if o:IsA("Tool") and o.Name == "Knife" and o:GetAttribute("Profil") ~= nil then -- (2026-12-31) couteau à lui
			local ok, C = pcall(function() return require(ReplicatedStorage:WaitForChild("Couteaux")) end)
			if ok then C.prechauffer(o) end
		end
	end
	local function perso(c)
		c.ChildAdded:Connect(outil)
		for _, o in ipairs(c:GetChildren()) do outil(o) end
	end
	local function joueur(j)
		j.CharacterAdded:Connect(perso)
		if j.Character then perso(j.Character) end
	end
	game:GetService("Players").PlayerAdded:Connect(joueur)
	for _, j in ipairs(game:GetService("Players"):GetPlayers()) do joueur(j) end
end

return X
