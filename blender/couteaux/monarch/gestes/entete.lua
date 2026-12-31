--[[
	SIX SHOTS — LES GESTES DU « WINGBEAT » (couteau papillon, id Monarch, 2026-12-31). ModuleScript « AnimsMonarch » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.Monarch). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : blender/couteaux/monarch/gestes/gestes.py (les figures : choregraphie.py ; cette tête : entete.lua).
	Pour changer un geste : modifier choregraphie.py, relancer gestes.py, regarder avec simuler.py. Ne pas retoucher les nombres ici.

	Pièces : Lame (tourne autour du manche A) et MancheB (tourne autour de la lame) : 0 = ouvert, 180 = fermé. Jamais moins, jamais plus :
	les butées du talon ; les petits rebonds vont vers l'intérieur. + = sens inverse des aiguilles d'une montre à l'écran.
	Trois articulations ne portent aucune pièce : elles déplacent tout le couteau dans la main.
	  Avance : la main recule le long du manche A (la main recule d'autant dans `droite`, le couteau ne bouge pas à l'écran)
	  Paume  : le couteau pivote dans la main (à la place de `flip`, qui saute quand on relance une inspection)
	  Dos    : il passe sur le dos de la main (vers l'œil), pour le tour de l'inspection A
	Tout finit à 0 (ou à un tour complet) et la main finit au repos : une inspection se relance ou se coupe à n'importe quelle image.
]]
local M = {}

M.SORTIE = "sortieMonarch"
M.INSPECTIONS = { "inspectionMonarchA", "inspectionMonarchB" }
M.ATTENTES = { "attenteMonarchA", "attenteMonarchB" }
M.COUPS = { "coupMonarch1", "coupMonarch2", "coupeMonarch" }
M.SWISH = { "monarchSwish1", "monarchSwish2" }

-- SONS (audio/couteaux/monarch/, volumes : SONS.md) : l'id est celui du fichier nommé à droite (gestes.py reprend les ids déjà posés dans src/ReplicatedStorage/AnimsMonarch.lua). Un son par geste, contacts
-- compris, aux instants de contacts.json
M.SONS = {
	monarchSortie = { id = "rbxassetid://0", volume = 0.91, fondu = 0 }, -- MN_Sortie.wav
	monarchInspectA = { id = "rbxassetid://0", volume = 0.80, fondu = 0 }, -- MN_InspectA.wav
	monarchInspectB = { id = "rbxassetid://0", volume = 0.81, fondu = 0 }, -- MN_InspectB.wav
	monarchAttenteA = { id = "rbxassetid://0", volume = 0.26, fondu = 0 }, -- MN_AttenteA.wav
	monarchAttenteB = { id = "rbxassetid://0", volume = 0.23, fondu = 0 }, -- MN_AttenteB.wav
	monarchSwish1 = { id = "rbxassetid://0", volume = 0.72, fondu = 0 }, -- MN_Swish_1.wav (coup 1, à 0,187 s)
	monarchSwish2 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- MN_Swish_2.wav (coup 2, à 0,189 s)
	monarchRetour1 = { id = "rbxassetid://0", volume = 0.47, fondu = 0 }, -- MN_Retour_1.wav (retour du coup 1, à 0,670 s)
	monarchRetour2 = { id = "rbxassetid://0", volume = 0.48, fondu = 0 }, -- MN_Retour_2.wav (retour du coup 2, à 0,660 s)
	monarchKill1 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- MN_Kill_1.wav
	monarchKill2 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- MN_Kill_2.wav
	monarchKill3 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- MN_Kill_3.wav
	monarchKill4 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- MN_Kill_4.wav
	monarchKill5 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- MN_Kill_5.wav
}
-- signature par-dessus le son de kill commun des couteaux : le petit accord monte de 1 à 5 avec la série, puis reste au 5e
function M.sonKill(rang)
	local n = math.clamp(math.floor(tonumber(rang) or 1), 1, 5)
	return "monarchKill" .. n, 1, 1
end

-- parents d'abord. Axes = attributs de l'outil (Marqueur_AxeRoulis, AxeLame, AxeMancheB du modèle) ; Paume tourne autour de la prise (0,0,0)
M.ARTICULATIONS = {
	{ nom = "Dos", type = "glisse", direction = Vector3.xAxis, pieces = {} },
	{ nom = "Paume", parent = "Dos", type = "pivot", direction = Vector3.xAxis, pieces = {} },
	{ nom = "Avance", parent = "Paume", type = "glisse", direction = -Vector3.zAxis, pieces = {} },
	{ nom = "Roulis", parent = "Avance", type = "pivot", direction = Vector3.zAxis, pieces = { "Corps_MancheA", "Corps_JadeA", "Corps_PivotA" } },
	{ nom = "Lame", parent = "Roulis", type = "pivot", direction = Vector3.xAxis, pieces = { "Teinte_Lame", "Corps_Talon" } },
	{ nom = "MancheB", parent = "Lame", type = "pivot", direction = Vector3.xAxis, pieces = { "Corps_MancheB", "Corps_JadeB", "Corps_PivotB" } },
}

-- RELANCE EN RAFALE (V, V, V...) : Couteaux ramène les pièces à leur nouvelle place en 0,08 s. Un papillon fermé doit alors tourner d'un
-- tour entier en 5 images : illisible. Quand une inspection en coupe une autre, les pivots prennent 0,18 s : il se rouvre d'un coup de fouet
-- et la nouvelle figure l'attrape au vol. Les coups gardent 0,08 s. (info, valeurs : voir Couteaux.offsets)
local RELANCE = 0.18
local PIVOTS = { Paume = 20, Roulis = 20, Lame = 20, MancheB = 20, Dos = 0.2 } -- (seulement ce qui part de plus loin que ça : degrés, studs)
local estInspection = {}
for _, nom in ipairs(M.INSPECTIONS) do estInspection[nom] = true end
local COURBE = { lin = function(u) return u end, vif = function(u) return 1 - (1 - u) * (1 - u) end, lent = function(u) return u * u end }
local function valeur(cles, p) -- (= Couteaux.valeur)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then return a[2] + (b[2] - a[2]) * COURBE[a[3]]((p - a[1]) / math.max(1e-4, b[1] - a[1])) end
	end
	return cles[#cles][2]
end
function M.offsets(info, _, etat, t, valeurs)
	local g = etat.gesteRef
	if etat.coupRef or (g and g.annuleA) then g = nil end
	if g ~= info.gesteVu then
		info.gesteVu = g
		info.relance = g and info.depart and estInspection[g.nom] and t or nil
		-- (coupé en plein tour sur le dos de la main : il finit son tour par-dessus la main au lieu de repartir en arrière par le bas de l'écran)
		local d = info.depart
		if info.relance and (d.Paume or 0) > 50 and (d.Paume or 0) + (d.Lame or 0) > 180 then d.Paume = d.Paume - 360 end
	end
	if not info.relance then return nil end
	local u = (t - info.relance) / RELANCE
	if u >= 1 then
		info.relance = nil
		return nil
	end
	u = u * u * (3 - 2 * u)
	local p = math.clamp((t - g.debut) / g.def.duree, 0, 1)
	for nom, seuil in pairs(PIVOTS) do
		local depart, cles = info.depart[nom] or 0, g.def.pieces[nom]
		if math.abs(depart) > seuil then valeurs[nom] = depart + ((cles and valeur(cles, p) or 0) - depart) * u end
	end
	return nil
end

-- GESTES : moments de 0 à 1 (coups : secondes depuis le clic) ; pièces : degrés, `Avance` et `Dos` en studs (prise -> pointe = 2,3)
