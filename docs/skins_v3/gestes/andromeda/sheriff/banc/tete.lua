--[[
	SIX SHOTS — « ANDROMEDA », le SHERIFF (revolver MYTHIC, id Andromeda, v3 du 2027-01-02) : tout ce qui bouge et tout ce qui sonne.
	ModuleScript « AnimsSheriffAndromeda » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas). Jumeau du karambit
	(AnimsAndromeda) : mêmes gestes, même vitesse, même série. Direction artistique : docs/skins_v3/DIRECTION_ARTISTIQUE.md §1 ; modèle, pivots :
	blender/skins_v3/andromeda/sheriff/fiche.json ; moments : contacts.json à côté de ce fichier (les sons s'y calent : changer les deux ensemble).

	Son idée : le karambit devenu revolver. Il se manie comme lui, d'un coup de poignet.
	  - LE TOUR : toute l'arme tourne autour de l'ANNEAU de sa crosse, le doigt dedans, et revient claquer dans la paume ;
	  - LA GRIFFE, sous le canon, s'ouvre d'un coup et se referme d'un coup. Jamais ouverte en visée ;
	  - LA SÉRIE, par la seule force des cartes émissives : 1 le noyau de la galaxie, sur la griffe ; 2 et 3 ses bras, sur le canon puis le barillet ;
	    4 les étoiles de l'anneau ; 5 tout le ciel respire. Au kill, un éclat part de l'anneau et court jusqu'à la griffe, qui claque.
	Règles du user : main droite SEULE ; aucun geste joué au ralenti. Purement cosmétique : mêmes délais de tir que les autres Sheriffs (`bloque` = 0,40 s),
	même recharge. En visée : aucune étoile, griffe repliée, rien au-dessus de la mire.
	Les tables marquées « écrit par gestes.py » viennent de docs/skins_v3/gestes/andromeda/sheriff/banc/gestes.py : changer là-bas, pas ici.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- le tir de chaque skin
local seg, in2, doux, outBack, cloche, autour = O.seg, O.in2, O.doux, O.outBack, O.cloche, O.autour
local nombre, suite, unique = O.nombre, O.suite, O.unique

---------------------------------------------------------------------------
-- SONS (faits maison : audio/skins_v3/andromeda ; ids et volumes repris de la v2, à remplacer par ceux des sons recalés) et IMAGES des particules
---------------------------------------------------------------------------
--@SONS@
local VOL = { tir = 3.0, tirMeca = 0.9, vide = 0.55, sortie = 1.0, recharge = 1.0, inspect = 1.1, attenteTour = 0.55, attenteGriffe = 0.65, kill = 1.25 }
local P = O.PSE
local B = O.banque("SheriffAndromeda", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 0.9, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.9, 0.3 }, { 0.40, P.CLUNK, 0.5, 0.8, 0.3 }, { 0.53, P.CLIC, 0.35, 0.9, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 0.95, 0.3 }, { 0.80, P.CLIC, 0.35, 0.85, 0.12 }, { 0.90, P.CLIC, 0.35, 0.9, 0.12 },
		{ 1.00, P.CLIC, 0.35, 0.95, 0.12 }, { 1.10, P.CLIC, 0.35, 1.0, 0.12 }, { 1.20, P.CLIC, 0.35, 1.05, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.1, 0.12 }, { 1.36, P.CLUNK, 0.55, 0.85, 0.3 }, { 1.80, P.CLIC, 0.35, 0.95, 0.15 } },
	inspect = { { 0.26, P.WHOOSH, 0.25, 0.9, 0.3 }, { 0.62, P.CLIC, 0.3, 0.9, 0.2 }, { 0.94, P.CLAC, 0.3, 1.1, 0.2 }, { 2.02, P.CLAC, 0.3, 0.95, 0.2 }, { 2.70, P.CLUNK, 0.35, 0.9, 0.3 } },
})
function M.son(cle, volume, vitesse)
	if cle == "vide" then M.videT = os.clock() end
	return B.son(cle, volume, vitesse)
end
-- la montée des cinq kills est DANS les fichiers : même Volume pour tous (la banque en ajoute 15 % à partir du 5e, on les retire)
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	return B.kill(n, (volume or 0.8) / (n >= 5 and 1.15 or 1))
end

M.IMAGES = {
	etoile = "rbxassetid://101736572569301",  -- AN_Etoile (docs/skins_v2/finishers/event_horizon) : l'étoile à quatre branches
	eclat = "rbxassetid://115614252751258",   -- PI_Poussiere : un éclat net ; remplace l'étoile si son identifiant est remis à 0
	eclair = "rbxassetid://131552552266718", flamme = "rbxassetid://77684785687958", lueur = "rbxassetid://116346130098554",
}
local IMG = M.IMAGES
local ETOILE = IMG.etoile ~= "rbxassetid://0" and IMG.etoile or IMG.eclat

-- les teintes du ciel (celles du karambit et du finisher)
local BRAS = Color3.fromRGB(96, 168, 226)
local ROSE = Color3.fromRGB(232, 118, 150)
local NOYAU = Color3.fromRGB(255, 226, 178)
local LOINTAINE = Color3.fromRGB(176, 206, 235)
M.TRAINEE = BRAS

---------------------------------------------------------------------------
-- LA SÉRIE (0, 1, 2, 3, 4, 5 kills et plus) : force des cartes émissives (EmissiveStrength), pièce par pièce
---------------------------------------------------------------------------
local LUEURS = {
	Griffe = { [0] = 0.10, 0.40, 0.65, 0.95, 1.00, 1.05 },       -- la lame du karambit : son noyau (1)
	Corps_Canon = { [0] = 0.10, 0.15, 0.65, 0.95, 1.00, 1.05 },  -- un bras (2)
	Barillet = { [0] = 0.10, 0.10, 0.30, 0.95, 1.00, 1.05 },     -- l'autre (3)
	Corps_Anneau = { [0] = 0.05, 0.05, 0.10, 0.20, 0.95, 1.05 }, -- ses étoiles (4)
}
local SOUFFLE, SOUFFLE_T = 0.35, 1.5 -- à 5 kills : de combien la lueur respire (part de la force), et le temps (s) d'un souffle ; les mêmes que le karambit
local DECALAGE = { Corps_Anneau = 0.35, Barillet = 0.15 } -- (part d'un souffle)
local ECLAT_T = 0.20 -- (s) un éclat retombe
local RETARD = { Barillet = 0.03, Corps_Canon = 0.06, Griffe = 0.09 } -- (s) il part de l'anneau et court jusqu'à la griffe
local MONTRE = { Griffe = 0.90, Corps_Canon = 0.80, Barillet = 0.80, Corps_Anneau = 0.60 } -- pendant l'inspection, le ciel se montre au moins à cette force
local CHUTE = 4.2 -- crans par seconde quand la série retombe (mort : 1,2 s)
local NOTES = { {}, { 0.075 }, { 0.07, 0.14 }, { 0.064, 0.13, 0.195, 0.30, 0.349, 0.40, 0.45 }, { 0.06, 0.12, 0.179, 0.24, 0.33 } } -- les notes de SA_Kill_1..5 : à chacune, le ciel bat
-- au kill la griffe claque : { ouverte (degrés), refermée à (s) }
local KILL = { { 38, 0.170 }, { 52, 0.185 }, { 66, 0.205 }, { 80, 0.240 }, { 96, 0.330 } }

---------------------------------------------------------------------------
-- GÉOMÉTRIE (fiche.json, en mètres ; axes de Roblox : X droite, Y haut, -Z la bouche = (-x, z, y) de Blender)
---------------------------------------------------------------------------
local REF_GRIFFE, REF_ANNEAU = Vector3.new(0, 0.019, -0.082), Vector3.new(0, -0.092916, 0.048358) -- Marqueur_AxeGriffe, _AxeAnneau : l'échelle et l'origine de l'outil
local POINTE = Vector3.new(0, 0.04214, -0.203625) -- le bout de la griffe, repliée
local CARTOUCHE = 0.0430 -- la longueur d'une cartouche

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : s sur 2,00) = contacts.json
--   tour : { départ, arrivée, sens (+1 : la bouche plonge d'abord), écart de l'anneau vers le doigt (studs de l'outil), penché (degrés) }
--   griffe : des claquements { départ, CLAC, angle d'arrivée (degrés ; 0 = repliée) }
---------------------------------------------------------------------------
local CHIEN = 0.42 -- angle du chien armé (radians)
local PRES = Vector3.new(-0.53, 0.36, -0.20) -- pendant un tour, l'anneau glisse de la paume au doigt tendu : l'arme tourne à côté du poing et de l'avant-bras
local SORTIE = { cale = 0.40, chien = 0.54, tours = { { part = 0.04, fin = 0.36, sens = 1, ecart = PRES, penche = 0 } }, griffe = { { 0.10, 0.22, 78 }, { 0.38, 0.47, 0 } } }
local INSP = { duree = 3.0, tours = { { part = 0.26, fin = 0.58, sens = -1, ecart = PRES, penche = 0 }, { part = 2.24, fin = 2.56, sens = 1, ecart = PRES, penche = 0 } },
	griffe = { { 0.86, 0.94, 100 }, { 1.94, 2.02, 0 } }, etoile = 1.14, crans = { 1.40, 1.45, 1.51, 1.58, 1.67, 1.79 }, montre = { 0.66, 0.84, 2.06, 2.30 } }
local ATT_A = { tours = { { part = 0.24, fin = 0.58, sens = 1, ecart = PRES, penche = 0 } }, griffe = { { 0.28, 0.40, 72 }, { 0.66, 0.74, 0 } } }
local ATT_B = { griffe = { { 0.28, 0.36, 100 }, { 0.76, 0.84, 0 } }, etoile = 0.52 }
local RECH = { ejection = 0.18, cache = 0.30, chargement = 0.40, pas = 0.05, ferme = 0.68, pret = 0.94 } -- (fractions, comme les autres Sheriffs)
local DOUILLES = { 0.360, 0.402, 0.449, 0.497, 0.550, 0.600 }
local RTEMPS = { loquet = 0.10, cartouche = 0.80, pas = 0.10, ferme = 1.36, ciel = 1.499, chien = 1.800, griffe = { { 0.10, 0.20, 46 }, { 1.42, 1.499, 0 } } }
local REPOS = {}

M.SORTIE, M.INSPECT = "sortieSheriffAndromeda", "inspectionSheriffAndromeda"
M.ATTENTES = { "attenteSheriffAndromedaTour", "attenteSheriffAndromedaGriffe" }

---------------------------------------------------------------------------
-- GESTES (format d'ArenaJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	--<GESTES écrit par gestes.py>
	--</GESTES>
}

---------------------------------------------------------------------------
-- LES DEUX MÉCANIQUES : le tour autour de l'anneau, la griffe
---------------------------------------------------------------------------
local ARRET = 0.45 -- la part de sa plus grande vitesse que l'arme a encore quand elle arrive : c'est ce qui fait l'arrêt net
-- la part du chemin faite à l'instant t (0..1) : départ vif, plus vite au milieu, arrêté d'un coup
local function flip(t, part, sommet, fin)
	if t <= part then return 0 elseif t >= fin then return 1 end
	local a, b = sommet - part, fin - sommet
	local v = 1 / (0.5 * a + (1 - (1 - ARRET) / 3) * b)
	if t < sommet then
		local x = (t - part) / a
		return v * a * (x * x * x - 0.5 * x * x * x * x)
	end
	local y = (t - sommet) / b
	return 1 - v * b * ((1 - y) - (1 - ARRET) * (1 - y * y * y) / 3)
end
local function claque(u) return u * u * (1.7 - 0.7 * u) end -- s'élance, arrive vite, s'arrête net
local function rebond(u) return (u <= 0 or u > 0.11) and 0 or math.abs(math.sin(u * 57)) * math.exp(-u / 0.035) end -- (elle rebondit contre sa butée)
-- l'angle de la griffe (degrés) à l'instant t d'une piste
local function lireGriffe(piste, t)
	local a = 0
	for _, c in ipairs(piste.griffe or {}) do
		if t <= c[1] then break end
		local sens = c[3] > a and -1 or 1
		a = a + (c[3] - a) * claque(seg(t, c[1], c[2])) + sens * 7 * rebond(t - c[2])
	end
	return a
end
-- le tour : l'angle (degrés), et la part de l'écart (0 : l'arme dans la paume ; 1 : l'anneau au bout du doigt)
local function lireTour(piste, t)
	for _, T in ipairs(piste.tours or {}) do
		if t > T.part and t < T.fin then
			local u = seg(t, T.part, T.fin)
			return 360 * flip(t, T.part, T.part + 0.42 * (T.fin - T.part), T.fin), doux(seg(u, 0, 0.18)) * (1 - doux(seg(u, 0.84, 1))), T
		end
	end
	return 0, 0, nil
end
-- le barillet, lancé du pouce : six crans, de plus en plus lents, un tour complet
local function lireCrans(piste, t)
	local a = 0
	for i, m in ipairs(piste.crans or {}) do
		local d = i == 1 and 0.05 or m - piste.crans[i - 1]
		a += (in2(seg(t, m - d, m)) - 0.06 * cloche(t, m, m + 0.045)) * 60
	end
	return a
end
M.formules = { flip = flip, griffe = lireGriffe, tour = lireTour, crans = lireCrans, moments = { sortie = SORTIE, inspection = INSP, tour = ATT_A, griffe = ATT_B, recharge = RTEMPS, kill = KILL } } -- (pour le banc)

---------------------------------------------------------------------------
-- LES ÉTOILES : des hôtes fabriqués une fois, chacun une seule étoile à la fois, menés image par image dans le repère de la caméra
---------------------------------------------------------------------------
local N_ETOILES = 22
local RETICULE = 150 -- px à 1080p : rien plus près
local ECART, VIE = 0.34, 0.24 -- pendant un tour, le bout de la griffe sème une étoile tous les ... studs ; elle vit ... s
local LOIN = CFrame.new(0, -500, 0)
local precharge = false
local function fabriquerEtoiles(w)
	local e = w.ech
	w.etoiles, w.tour = {}, 0
	w.tailles = {}
	for i, d in ipairs({ 0.17, 0.26, 0.38 }) do w.tailles[i] = { d = d, s = suite(0, 0.15 * d * e, 0.14, d * e, 0.45, 0.62 * d * e, 0.65, 0.85 * d * e, 1, 0) } end
	w.teintes = {}
	for i, c in ipairs({ NOYAU, BRAS, ROSE, LOINTAINE }) do w.teintes[i] = ColorSequence.new(c:Lerp(Color3.new(1, 1, 1), 0.25), c) end
	for i = 1, N_ETOILES do
		local p = O.hote(LOIN, Vector3.new(0.05, 0.05, 0.05), w.modele)
		p.Name = "SheriffAndromedaEtoile"
		w.etoiles[i] = { p = p, fin = -9, v = O.emetteur(p, { Texture = ETOILE, LightEmission = 0.5, LightInfluence = 0, LockedToPart = true, Lifetime = nombre(0.4, 0.4), Speed = nombre(0, 0),
			SpreadAngle = Vector2.new(0, 0), Rotation = nombre(0, 0), Size = w.tailles[2].s, Color = w.teintes[1], Transparency = suite(0, 0, 0.75, 0.05, 1, 0.6) }) }
	end
	if not precharge then
		precharge = true
		local liste = {}
		for _, id in pairs(IMG) do if id ~= "rbxassetid://0" then table.insert(liste, id) end end
		task.spawn(function() pcall(function() O.precharger(w.etoiles[1].v, liste) end) end)
	end
end
--@ETOILES@
-- la traînée du bout de la griffe : des étoiles lâchées sur son chemin (place : celle de l'image d'avant)
local function semer(w, t, dt, actif)
	if not (actif and w.place) then w.bout = nil return end
	local c = w.place * autour(w.pivotGriffe, CFrame.Angles(-math.rad(w.griffe), 0, 0)) * w.pointe
	local avant = w.bout
	w.bout = c
	if not avant then w.chemin = 0 return end
	local d = c - avant
	local long = d.Magnitude
	if long > 3.2 then return end
	local pas = math.max(ECART, long / math.max(dt, 0.004) * VIE / (N_ETOILES - 3)) -- (plus espacées quand il va vite : aucune n'est reprise avant de s'éteindre)
	local x = pas - w.chemin
	while x <= long do
		w.graine += 1
		etoile(w, t, { point = Vector3.zero, depart = avant + d * (x / long), taille = w.graine % 3 == 0 and 2 or 1, teinte = w.graine % 4 + 1, vie = VIE, libre = Vector3.zero })
		x += pas
	end
	w.chemin = math.max(0, pas - (x - long))
end

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info, vue, etat, t)
	local n = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local w = {
		pistes = {}, faits = {}, noms = {}, barillet = {}, detente = {}, cartes = {}, eclats = {}, angle = 0, feu = n, ciel = 1, chien = 0, griffe = 0, ecartG = 0, crans = 0, tourA = 0, tourE = 0,
		killT = -99, killRang = 0, ads = 0, t = t, graine = 0, chemin = 0, modele = vue.modele,
	}
	local attr = vue.attributs or {}
	local function v3(x) return (typeof(x) == "Vector3") and x or nil end
	local vG, vA = v3(attr.AxeGriffe), v3(attr.AxeAnneau)
	w.S = vG and vA and (vA - vG).Magnitude / (REF_ANNEAU - REF_GRIFFE).Magnitude or 8.389
	w.o = (vG or Vector3.new(0, 0.2768, -0.9228)) - REF_GRIFFE * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	w.long = CARTOUCHE * w.S
	w.pivotGriffe, w.anneau, w.pointe = vG or w.pt(REF_GRIFFE), vA or w.pt(REF_ANNEAU), w.pt(POINTE)
	local centre = etat.centre
	local g = vue.axeGrue and centre and centre - vue.axeGrue or Vector3.yAxis
	w.dehors = Vector3.new(g.X, g.Y, 0).Unit -- barillet ouvert : du côté opposé à l'arme
	for nom, piece in pairs(info.pieces) do
		local p = piece.p
		if p then
			table.insert(w.noms, nom)
			if nom == "Griffe" then
				piece.o0 = piece.o0 or piece.o
				w.pieceGriffe = piece
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			end
			if LUEURS[nom] then
				pcall(function()
					local a = p:FindFirstChildOfClass("SurfaceAppearance")
					a.EmissiveStrength = LUEURS[nom][n] -- (en erreur : pas de carte, ou propriété refusée ; la pièce reste comme elle est)
					table.insert(w.cartes, { a = a, f = LUEURS[nom], lu = LUEURS[nom][n], retard = RETARD[nom] or 0, decalage = DECALAGE[nom] or 0, montre = MONTRE[nom] or 0 })
				end)
			end
		end
	end
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ArenaJeu : pas de douilles « génériques » en plus)
	w.poignee = info.pieces.Handle
	local a, ech = O.repere(info, "SheriffAndromedaAnneau", w.anneau)
	if a and vue.modele then
		w.ech = ech
		fabriquerEtoiles(w)
		M.chauffer(0.25)
	end
	if (etat.tir or 0) < (etat.sortie or 0) then w.faits.tir, w.faits.ecTir = etat.tir, etat.tir end -- (coup parti avant cette sortie : déjà entendu)
	info.premium = w
	return w
end

-- rangée, morte, autre arme : plus un son d'animation, plus une étoile (les pièces partent avec la vue)
function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteTour", "attenteGriffe" }) do B.arreter(w, cle) end
	effacer(w)
end

-- KILL : le ciel prend un cran, un éclat court de l'anneau à la griffe, elle claque
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- LE CIEL : v = nombre de crans (0..5) ; les forces sont posées par pas de 0,05 (on n'y touche presque jamais)
---------------------------------------------------------------------------
local function rejoint(v, cible, tau, pas, dt) -- rejoint la cible en douceur et y arrive pour de bon
	local d = (cible - v) * (1 - math.exp(-dt / tau))
	if math.abs(d) < pas * dt then d = math.sign(cible - v) * math.min(pas * dt, math.abs(cible - v)) end
	return v + d
end
local function eclat(w, t, force) -- une lueur de plus, qui part de l'anneau
	table.insert(w.eclats, 1, { t = t, f = force })
	w.eclats[7] = nil
end
local function eclairer(w, t, v, montre)
	v = math.clamp(v, 0, 5)
	local i = math.min(4, math.floor(v))
	local souffle = math.max(0, v - 4) * SOUFFLE
	for _, c in ipairs(w.cartes) do
		local f = c.f[i] + (c.f[i + 1] - c.f[i]) * (v - i)
		if souffle > 0 then f *= 1 + souffle * math.sin((t / SOUFFLE_T - c.decalage) * 2 * math.pi) end
		f = math.max(f, c.montre * montre)
		local plus = 0
		for _, e in ipairs(w.eclats) do
			local age = t - e.t - c.retard
			if age >= 0 and age < 1 then plus = math.max(plus, e.f * math.exp(-age / ECLAT_T)) end
		end
		f = math.floor(math.min(2, (f + plus) * w.ciel) * 20 + 0.5) / 20
		if f ~= c.lu then
			c.lu = f
			c.a.EmissiveStrength = f
		end
	end
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat, t)
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec, w.t = t, t
	local ads = etat.ads or 0
	M.enVisee = ads > 0.5
	local ex = {}
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)
	if M.videT and math.abs((etat.tir or -99) - M.videT) < 0.1 then dtTir = 99 end -- (clic à vide : pas un tir)
	-- où est l'arme (repère caméra, avant l'échelle de la vue) : sa place à l'image d'avant, tour compris
	w.place = w.poignee and w.poignee.dernier and w.poignee.dernier * w.poignee.o:Inverse() or nil
	if ads > 0.1 and w.ads <= 0.1 then effacer(w) end -- on vise : l'air est net
	w.ads = ads
	local ciel, tauCiel, montre, chien = 1, 0.06, 0, nil -- le ciel voulu (0 éteint, 1 allumé), ce que l'inspection en montre, le chien (nil = celui du jeu)
	local piste, pisteT, pisteRef = REPOS, 0, nil -- ce qui mène le tour et la griffe

	-- SORTIE ------------------------------------------------------------------
	if s >= 0 and s < 0.5 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.6) end
	if s >= 0 and s < 0.75 and not etat.recharge and not etat.inspect and (etat.tir or -99) < etat.sortie then
		piste, pisteT, pisteRef = SORTIE, s, etat.sortie
		chien = CHIEN * outBack(seg(s, SORTIE.chien - 0.038, SORTIE.chien + 0.042), 1.1)
		if s >= SORTIE.cale and unique(w, "cale", etat.sortie) then eclat(w, t, 0.9) end
	end

	-- TIR : une lueur court dans l'arme, la griffe frémit ----------------------
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("Andromeda", vol) then -- son tir à lui ; sinon (pas encore chargé) la détonation commune
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
		eclat(w, t, 0.45)
	end

	-- KILL --------------------------------------------------------------------
	if w.killT > 0 and unique(w, "kill", w.killT) then
		local n = math.min(w.killRang, 5)
		eclat(w, w.killT, 0.7 + 0.1 * n)
		w.notes = { n = NOTES[n], i = 1 }
	end
	local N = w.notes
	while N and N.n[N.i] and t >= w.killT + N.n[N.i] do
		eclat(w, t, 0.45 + 0.1 * math.min(w.killRang, 5) + (N.n[N.i] == 0.33 and 0.5 or 0))
		if N.i > 3 and w.killRang == 4 then -- au 4e : les étoiles de l'anneau s'allument une à une
			local a = (N.i - 4) * 1.7 + 0.5
			etoile(w, t, { point = w.anneau + Vector3.new(-0.05, math.sin(a), math.cos(a)) * 0.17, taille = 2, teinte = N.i % 2 == 0 and 1 or 2, vie = 0.45 })
		end
		N.i += 1
	end
	local dK = t - w.killT

	-- RECHARGE ----------------------------------------------------------------
	local pR, tR
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		pR = math.clamp((t - etat.recharge) / duree, 0, 1)
		tR = pR * 2
		if pR < 1 then
			if unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
			piste, pisteT, pisteRef = RTEMPS, tR, etat.recharge
		end
		-- le ciel s'éteint avec le barillet vide ; chaque cartouche en rallume un peu ; il revient tout entier quand la griffe claque (1,50)
		if tR >= RTEMPS.loquet and tR < RTEMPS.ciel then
			ciel, tauCiel = 0.35 + 0.08 * math.clamp(math.floor((tR - RTEMPS.cartouche) / RTEMPS.pas + 1e-6) + 1, 0, 6), 0.05
		elseif tR >= RTEMPS.ciel and tR < RTEMPS.ciel + 0.3 and unique(w, "ciel", etat.recharge) then
			w.ciel = 1
			eclat(w, t, 0.9)
		end
		chien = CHIEN * (1 - doux(seg(tR, 0.06, 0.22)) + outBack(seg(tR, RTEMPS.chien - 0.038, RTEMPS.chien + 0.042), 1.1))
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- INSPECTION --------------------------------------------------------------
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
		piste, pisteT, pisteRef = INSP, ti, etat.inspect
		montre = doux(seg(ti, INSP.montre[1], INSP.montre[2])) * (1 - doux(seg(ti, INSP.montre[3], INSP.montre[4])))
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end

	-- ATTENTES ----------------------------------------------------------------
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == M.ATTENTES[1] and "attenteTour") or (geste == M.ATTENTES[2] and "attenteGriffe") or nil
	if cle and unique(w, "attente", etat.gesteDebut) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		-- (le geste revient toutes les 8 à 12 s ; son petit son, au plus une fois toutes les 40 s ; dans l'aperçu, à chaque clic)
		if etat.vitrine or os.clock() - (M.sonAttenteA or -100) > 40 then
			if not etat.vitrine then M.sonAttenteA = os.clock() end
			B.anim(w, cle, vol, 1, 2.2)
		end
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end
	if cle and piste == REPOS and (etat.tir or -99) < etat.gesteDebut and ads < 0.1 then
		piste, pisteT, pisteRef = cle == "attenteTour" and ATT_A or ATT_B, t - etat.gesteDebut, etat.gesteDebut
	end
	-- à chaque claquement de la griffe, et à chaque fin de tour, une lueur ; grande ouverte, le bout de son fil brille
	if piste ~= REPOS and piste ~= RTEMPS then
		if piste.etoile and pisteT >= piste.etoile and pisteT < piste.etoile + 0.1 and unique(w, "etoileFil", pisteRef) then
			etoile(w, t, { point = w.pivotGriffe + CFrame.Angles(-math.rad(w.griffe), 0, 0) * (w.pointe - w.pivotGriffe) * 0.86, taille = 3, teinte = 1, vie = 0.45 })
			eclat(w, t, 0.35)
		end
		for i, c in ipairs(piste.griffe or {}) do
			if pisteT >= c[2] and pisteT < c[2] + 0.1 and unique(w, "clac" .. i, pisteRef) then eclat(w, t - RETARD.Griffe, c[3] > 0 and 0.6 or 0.35) end
		end
		for i, T in ipairs(piste.tours or {}) do
			if pisteT >= T.fin and pisteT < T.fin + 0.1 and unique(w, "arrive" .. i, pisteRef) then eclat(w, t, 0.5) end
		end
	end

	-- LA GRIFFE ----------------------------------------------------------------
	local change = piste ~= w.piste or pisteRef ~= w.pisteRef
	w.piste, w.pisteRef = piste, pisteRef
	local but = lireGriffe(piste, pisteT)
	if piste == RTEMPS then
		for j = 0, 5 do -- chaque cartouche la fait tressaillir
			local k = tR - RTEMPS.cartouche - j * RTEMPS.pas
			if k > 0 and k < 0.2 then but += 4 * math.exp(-k / 0.05) * math.sin(k * 62) end
		end
	end
	-- (un geste commence ou est coupé : l'écart est repris en 0,08 s)
	if change then w.ecartG, w.ecartT = w.griffe - but, t end
	if w.ecartG ~= 0 then
		local x = 1 - doux(seg(t, w.ecartT, w.ecartT + 0.08))
		but += w.ecartG * x
		if x == 0 then w.ecartG = 0 end
	end
	if dK >= 0 and dK < 0.45 and piste == REPOS then -- le kill : ouverte en 0,06 s, tenue sur les notes, refermée d'un coup
		local K = KILL[math.clamp(w.killRang, 1, 5)]
		but = math.max(but, K[1] * claque(seg(dK, 0, 0.06)) * (1 - claque(seg(dK, K[2] - 0.055, K[2]))) + 6 * rebond(dK - K[2]))
	elseif dtTir >= 0 and dtTir < 0.16 and piste == REPOS then -- le recul la soulève, elle retombe
		but += 11 * cloche(dtTir, 0, 0.075) + 4 * rebond(dtTir - 0.075)
	end
	but = math.max(0, but) * (1 - doux(seg(ads, 0.02, 0.35))) -- jamais ouverte en visée
	if but < 0.01 then but = 0 end
	w.griffe = but
	-- (posée par sa place de repos, pas par la table des décalages : quand on relance l'inspection, le jeu fond les décalages en ligne droite, et elle sortirait de son axe)
	local x = w.pieceGriffe
	if x and w.poseGriffe ~= but then
		w.poseGriffe = but
		x.o = but == 0 and x.o0 or autour(w.pivotGriffe, CFrame.Angles(-math.rad(but), 0, 0)) * x.o0
	end

	-- LE TOUR AUTOUR DE L'ANNEAU -------------------------------------------------
	local a, e, T = lireTour(piste, pisteT)
	if T then
		w.tourA, w.tourE, w.tourT = a, e, T
	elseif w.tourE ~= 0 or w.tourA ~= 0 then -- fini, ou coupé : il rentre au plus court, en moins de 0,1 s
		local reste = w.tourA > 180 and 360 - w.tourA or w.tourA
		reste = math.max(0, reste * math.exp(-dt / 0.022) - 260 * dt)
		w.tourA = reste == 0 and 0 or (w.tourA > 180 and 360 - reste or reste)
		w.tourE = math.max(0, w.tourE * math.exp(-dt / 0.022) - 1.5 * dt)
	end

	-- LES ÉTOILES : pendant un tour, le bout de la griffe en sème ------------------
	semer(w, t, dt, T ~= nil and ads < 0.1)
	suivreEtoiles(w, t)

	-- LES LUEURS ---------------------------------------------------------------
	if serie < w.feu then
		w.feu = math.max(serie, w.feu - CHUTE * dt) -- (à la mort : de 5 à 0 en 1,2 s)
	else
		w.feu = rejoint(w.feu, serie, 0.05, 1.2, dt)
	end
	w.ciel = rejoint(w.ciel, ciel, tauCiel, 0.6, dt)
	eclairer(w, t, w.feu, montre)

	-- LE CHIEN : le jeu l'abat et le réarme ; ici, ses moments à lui (sortie, recharge)
	if vue.axeChien then
		local d = 0
		if chien then
			d = chien - (vue.chien or 0)
		elseif dtTir > 0.1 then
			d = math.sign(w.chien) * math.max(0, math.abs(w.chien) - 6 * dt) -- (geste coupé : il rejoint sa place en moins de 0,1 s)
		end
		w.chien = d
		if math.abs(d) > 1e-4 then ex.Chien = autour(vue.axeChien, CFrame.Angles(d, 0, 0)) end
	end

	-- LE BARILLET ET SES CARTOUCHES (culots d'argent) -----------------------------
	local C = etat.centre
	if C then
		local crans = ti and lireCrans(INSP, ti) or nil
		if crans then
			w.crans = crans >= 360 and 0 or crans
		elseif w.crans ~= 0 then -- coupé : il finit sur sa lancée, au plus court
			w.crans = w.crans < 180 and math.max(0, w.crans - 1900 * dt) or w.crans + 1900 * dt
			if w.crans >= 360 then w.crans = 0 end
		end
		local cfBar = autour(C, CFrame.Angles(0, 0, O.barillet(w, etat, t) + math.rad(w.crans)))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		if w.cartouches then
			local bas -- la verticale, vue du barillet ouvert : les douilles tombent pour de vrai
			for k = 0, 5 do
				local tiree, r = O.tiree(w, etat, k)
				local ch = w.cartouches[k]
				local tr, decal, tourne = tiree and 1 or 0, nil, nil -- (les balles partent une par une : la chambre tirée est vide)
				if pR and tR >= RTEMPS.loquet then -- (barillet ouvert : les six douilles y sont)
					local cale = RTEMPS.cartouche + RTEMPS.pas * r
					local part = DOUILLES[r + 1]
					if tR < part then
						tr = 0
					elseif tR < part + 0.30 then
						-- une douille glisse TOUTE ENTIÈRE hors de sa chambre (0,12 s), puis bascule vers l'extérieur et tombe
						local u, libreDepuis = math.min((tR - part) / 0.12, 1), math.max(0, tR - part - 0.12)
						if not bas then
							local R = (w.place or CFrame.identity) * (vue.bascule or CFrame.identity) * cfBar
							bas = R:VectorToObjectSpace(Vector3.new(0, -1, 0))
						end
						decal = Vector3.new(0, 0, w.long * (1.04 * (0.55 * u + 0.45 * u * u) + 3.5 * libreDepuis)) + bas * (12 * libreDepuis ^ 2) + ch.radial * (0.5 * libreDepuis)
						tourne = CFrame.fromAxisAngle(Vector3.zAxis:Cross(ch.radial).Unit, 5 * libreDepuis)
						tr = seg(tR - part, 0.24, 0.30)
					elseif tR < cale - 0.11 then
						tr = 1
					elseif tR < cale then
						-- une cartouche arrive de l'arrière, un peu par-dessus, s'aligne, et s'enfonce d'un coup
						local u = (tR - (cale - 0.11)) / 0.11
						local recul = 1.35 * (1 - in2(u)) -- (en longueurs de cartouche : au-dessus de 1, elle est encore dehors)
						local biais = math.max(0, recul - 1.02) / 0.33
						decal = Vector3.new(0, 0, w.long * recul) + w.dehors * (0.10 * biais)
						tourne = CFrame.fromAxisAngle(Vector3.zAxis:Cross(w.dehors).Unit, 0.35 * biais)
						tr = 1 - seg(u, 0, 0.25)
					else
						tr = 0
						if tR < cale + 0.1 and unique(w, "cartouche" .. r, etat.recharge) then
							etoile(w, t, { point = (vue.bascule or CFrame.identity) * cfBar * (ch.c0 + Vector3.new(0, 0, w.long * 0.7)), taille = 2, teinte = r % 3 == 0 and 1 or 2, vie = 0.30 })
						end
					end
				end
				if math.abs(ch.piece.p.Transparency - tr) > 0.01 then ch.piece.p.Transparency = tr end
				if decal then ex[ch.piece.nom] = cfBar * CFrame.new(ch.c0 + decal) * tourne * CFrame.new(-ch.c0) end
			end
		end
	end

	-- détente
	local det = O.detente(t - (etat.tir or -99))
	if det > 0 and vue.axeDetente then
		local cf = autour(vue.axeDetente, CFrame.Angles(-math.rad(det), 0, 0))
		for _, nom in ipairs(w.detente) do ex[nom] = cf end
	end

	-- toute l'arme tourne autour de son anneau : posé avant ce que le jeu fait déjà au chien
	if (w.tourE > 0 or w.tourA > 0) and w.tourT then
		T = w.tourT
		local plan = CFrame.Angles(0, -math.rad(T.penche or 0), 0)
		local corps = CFrame.new(w.anneau + T.ecart * w.tourE) * plan * CFrame.Angles(-math.rad(w.tourA) * T.sens, 0, 0) * plan:Inverse() * CFrame.new(-w.anneau)
		local avant = vue.axeChien and autour(vue.axeChien, CFrame.Angles(vue.chien or 0, 0, 0)) or nil
		for _, nom in ipairs(w.noms) do
			local c = (avant and string.sub(nom, 1, 5) == "Chien") and avant:Inverse() * corps * avant or corps
			ex[nom] = ex[nom] and c * ex[nom] or c
		end
	end
	return ex
end

---------------------------------------------------------------------------
-- RECHARGE (2 s). Le geste de toute l'arme est celui des autres Sheriffs premium (rien à y changer) :
--   0,10 le loquet saute, le barillet bascule, la griffe s'ouvre, le ciel baisse ; 0,36 -> 0,60 les douilles ; 0,80 -> 1,30 six cartouches ;
--   1,36 le barillet se ferme ; 1,50 la griffe claque, le ciel se rallume ; 1,80 le chien s'arme
---------------------------------------------------------------------------
--@RECHARGE@

---------------------------------------------------------------------------
-- TIR : une étoile froide, blanche et bleue, et trois éclats ; tout a disparu en 0,3 s. Rien n'est créé pendant un tir : une réserve de bouches à
-- feu, faite avec la vue, sert à tour de rôle (une autre, pour les armes des autres joueurs, au premier de leurs tirs)
---------------------------------------------------------------------------
--@TIR@
