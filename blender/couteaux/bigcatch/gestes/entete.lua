--[[
	SIX SHOTS — LES GESTES DU « BIG CATCH » (karambit en forme de leurre, id BigCatch, 2026-12-31). ModuleScript « AnimsBigCatch » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.BigCatch). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : blender/couteaux/bigcatch/gestes/gestes.py (les figures : choregraphie.py ; cette tête : entete.lua).
	Pour changer un geste : modifier choregraphie.py, relancer gestes.py, regarder avec simuler.py. Ne pas retoucher les nombres ici.

	Une seule pièce, lourde, qui tourne autour de son anneau. Trois articulations qui s'emboîtent :
	  Doigt   : l'anneau glisse du bout du poing à son arête (0 : dans la paume ; il ne change presque pas de place à l'écran)
	  Bascule : le plat se couche vers le dessus de la main : le tour passe entre le réticule et la barre d'XP, devant le bras
	  Tour    : le tour lui-même, autour de Marqueur_AxeTour (degrés ; + = sens inverse des aiguilles d'une montre à l'écran)
	Le Tour est un pendule calculé : il ralentit quand la lame monte, il tombe quand elle redescend. Tout finit à 0 (ou à un tour
	complet) et la main finit au repos : une inspection se relance ou se coupe à n'importe quelle image.
]]
local M = {}

M.SORTIE = "sortieBigCatch"
M.INSPECTIONS = { "inspectionBigCatch" }
M.ATTENTES = { "attenteBigCatchA", "attenteBigCatchB" }
M.COUPS = { "coupBigCatch1", "coupBigCatch2", "coupeBigCatch" }
M.SWISH = { "bigCatchSwish1", "bigCatchSwish2" }

-- SONS (audio/couteaux/bigcatch/, volumes : SONS.md). L'id est celui du fichier nommé à droite. Un son par geste, moulinet et contacts compris,
-- calé sur contacts.json : toujours joué à la hauteur 1. Son de kill : le commun (pas de sonKill)
M.SONS = {
	bigCatchSortie = { volume = 1, fondu = 0, hasard = true, ids = { -- la goutte d'eau : une fois sur trois
		{ id = "rbxassetid://0", volume = 0.90 }, -- BC_Sortie.wav
		{ id = "rbxassetid://0", volume = 0.89 }, -- BC_Sortie_b.wav
		{ id = "rbxassetid://0", volume = 0.89 }, -- BC_Sortie_b.wav
	} },
	bigCatchSwish1 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- BC_Swish_1.wav
	bigCatchSwish2 = { id = "rbxassetid://0", volume = 0.69, fondu = 0 }, -- BC_Swish_2.wav
	bigCatchInspect = { id = "rbxassetid://0", volume = 0.71, fondu = 0 }, -- BC_Inspect.wav
	bigCatchAttenteA = { id = "rbxassetid://0", volume = 0.41, fondu = 0 }, -- BC_AttenteA.wav
	bigCatchAttenteB = { id = "rbxassetid://0", volume = 0.19, fondu = 0 }, -- BC_AttenteB.wav
}

-- parents d'abord. Doigt et Bascule ne portent aucune pièce : elles déplacent tout le couteau dans la main
M.ARTICULATIONS = {
	{ nom = "Doigt", type = "glisse", direction = @DOIGT@, pieces = {} },
	{ nom = "Bascule", parent = "Doigt", type = "pivot", axe = "Tour", direction = @BASCULE@, pieces = {} },
	{ nom = "Tour", parent = "Bascule", type = "pivot", direction = Vector3.xAxis, pieces = { @PIECES@ } },
}

-- RELANCE EN RAFALE (V, V, V...) : Couteaux ramène les pièces à leur nouvelle place en 0,08 s, par le plus court chemin. Une lame lourde
-- lancée ne repart pas en arrière : quand une inspection coupe un tour, il se finit dans SON sens, avec la vitesse qu'il avait (0,08 à 0,28 s),
-- et la nouvelle inspection l'attrape au vol. Les coups gardent les 0,08 s du moteur. (info, valeurs : voir Couteaux.offsets)
local PETIT = 60 -- (degrés) s'il s'éloignait de moins que ça, il revient au lieu de faire tout le tour
local estInspection = {}
for _, nom in ipairs(M.INSPECTIONS) do estInspection[nom] = true end
local COURBE = { lin = function(u) return u end, vif = function(u) return 1 - (1 - u) * (1 - u) end, lent = function(u) return u * u end, doux = function(u) return u * u * (3 - 2 * u) end }
local function valeur(cles, p) -- (= Couteaux.valeur)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then return a[2] + (b[2] - a[2]) * COURBE[a[3] or "doux"]((p - a[1]) / math.max(1e-4, b[1] - a[1])) end
	end
	return cles[#cles][2]
end
function M.offsets(info, _, etat, t, valeurs)
	local g = etat.gesteRef
	if etat.coupRef or (g and g.annuleA) then g = nil end
	local pieces = g and g.def.pieces
	local p = g and math.clamp((t - g.debut) / g.def.duree, 0, 1)
	local avant = info.valeurs.Tour or 0 -- (la place affichée à l'image d'avant)
	if g ~= info.gesteVu then
		info.gesteVu, info.elan = g, nil
		if g and info.depart and estInspection[g.nom] then
			local e, w = (info.depart.Tour or 0) - valeur(pieces.Tour, p), info.vitesse or 0
			if e * w > 0 and math.abs(e) < PETIT then
				w = 0
			elseif e * w > 0 then
				e -= 360 * math.sign(w)
			end
			local n = math.abs(e)
			if n > 12 then
				local duree = math.clamp(n / math.max(math.abs(w) / 2, 700), 0.08, 0.28)
				info.elan = { t = t, e = e, w = math.clamp(w * duree, -3 * n, 3 * n), duree = duree, doigt = info.depart.Doigt or 0, bascule = info.depart.Bascule or 0 }
			end
		end
	end
	local elan = info.elan
	if elan then
		local u = (t - elan.t) / elan.duree
		if u >= 1 then
			info.elan = nil
		else
			local h = 1 - u * u * (3 - 2 * u)
			valeurs.Tour = valeur(pieces.Tour, p) + elan.e * h + elan.w * u * (1 - u) * (1 - u)
			valeurs.Doigt = elan.doigt * h + valeur(pieces.Doigt, p) * (1 - h) -- (l'anneau reste au doigt pendant ce temps)
			valeurs.Bascule = elan.bascule * h + valeur(pieces.Bascule, p) * (1 - h)
		end
	end
	local dt = t - (info.tVu or t)
	if dt > 0 then info.vitesse = math.clamp(((valeurs.Tour - avant + 180) % 360 - 180) / dt, -1950, 1950) end
	info.tVu = t
	return nil
end

-- GESTES : moments de 0 à 1 (coups : secondes depuis le clic) ; Tour et Bascule en degrés, Doigt en studs (prise -> pointe = 2,3)
