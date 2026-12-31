--[[
	SIX SHOTS — LES GESTES DU « QUICKDRAW » (couteau automatique, id Quickdraw, 2026-12-31). ModuleScript « AnimsQuickdraw » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.Quickdraw = { anims = "AnimsQuickdraw" }). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : blender/couteaux/quickdraw/gestes/gestes.py (les figures : choregraphie.py ; cette tête : entete.lua).
	Pour changer un geste : modifier choregraphie.py, relancer gestes.py, regarder avec simuler.py. Ne pas retoucher les nombres ici.

	Pièces : Lame glisse dans le manche (0 = sortie et verrouillée, 1,30 = rentrée) ; Poussoir (0 = en avant, 0,20 = en arrière).
	La lame fait sa course en 0,030 s, tape, rebondit à peine ; la main encaisse (piste `droite`, un ressort amorti).
	Trois articulations ne portent aucune pièce : elles déplacent tout le couteau dans la main.
	  Dos    : il passe devant le poing (vers l'oeil), pour tourner autour du doigt
	  Paume  : il tourne dans la main (à la place de `flip`, qui saute quand on relance une inspection)
	  Recul  : il recule dans la main sous le choc (pour les coups, où la main est celle du Classic)
	Tout finit à 0 (ou à un tour complet) et la main finit au repos : chaque geste se coupe ou se relance à n'importe quelle image.
]]
local M = {}

M.SORTIE = "sortieQuickdraw"
M.INSPECTIONS = { "inspectionQuickdraw" }
M.ATTENTES = { "attenteQuickdrawA", "attenteQuickdrawB" }
M.COUPS = { "coupQuickdraw1", "coupQuickdraw2", "coupeQuickdraw" }
M.SWISH = { "quickdrawSwish1", "quickdrawSwish2" }

-- SONS (audio/couteaux/quickdraw/, volumes et calage : SONS.md). quickdrawSort part 0,055 s avant que la lame se verrouille à l'image,
-- quickdrawRentre 0,060 s avant la butée. Trois prises par son, tirées au hasard. Le son d'un kill est celui de tous les couteaux.
M.SONS = {
	quickdrawSort = { ids = { "rbxassetid://120805021396107", "rbxassetid://83098050309586", "rbxassetid://138226930551734" }, hasard = true, volume = 0.76, fondu = 0 }, -- QD_Sort_1..3.wav
	quickdrawRentre = { ids = { "rbxassetid://101927060719383", "rbxassetid://83353468394675", "rbxassetid://97567236242697" }, hasard = true, volume = 0.67, fondu = 0 }, -- QD_Rentre_1..3.wav
	quickdrawSwish1 = { id = "rbxassetid://91465671947626", volume = 0.70, fondu = 0 }, -- QD_Swish_1.wav (coup 1, à 0,187 s)
	quickdrawSwish2 = { id = "rbxassetid://92732442623584", volume = 0.68, fondu = 0 }, -- QD_Swish_2.wav (coup 2, à 0,189 s)
	quickdrawRoule = { id = "rbxassetid://77875677547400", volume = 0.15, fondu = 0 }, -- QD_Roule.wav (0,12 s avant le milieu du tour)
}

-- parents d'abord. Paume tourne autour de la prise (0,0,0) ; Roulis autour de la longueur du couteau
M.ARTICULATIONS = {
	{ nom = "Dos", type = "glisse", direction = Vector3.xAxis, pieces = {} },
	{ nom = "Paume", parent = "Dos", type = "pivot", direction = Vector3.xAxis, pieces = {} },
	{ nom = "Recul", parent = "Paume", type = "glisse", direction = Vector3.zAxis, pieces = {} },
	{ nom = "Roulis", parent = "Recul", type = "pivot", direction = Vector3.zAxis, pieces = { "Corps_Manche", "Corps_Vis" } },
	{ nom = "Lame", parent = "Roulis", type = "glisse", direction = Vector3.zAxis, pieces = { "Teinte_Lame" } },
	{ nom = "Poussoir", parent = "Roulis", type = "glisse", direction = Vector3.zAxis, pieces = { "Corps_Poussoir" } },
}

-- GESTE COUPÉ. Couteaux ramène chaque pièce à sa nouvelle place en 0,08 s, en douceur : une lame qui sort comme un tiroir. Ici :
--   * un coup part (ou le geste est annulé) : la lame jaillit et le couteau se redresse en 0,034 s, deux images. Il est prêt avant de toucher ;
--   * V, V, V... : la lame reste rentrée (la nouvelle inspection commence justement par la rentrer), seul le poussoir claque ; et si le
--     couteau tournait autour du doigt, il finit son tour dans le même sens, à la même vitesse, puis reprend sa place dans le poing.
local COURSE, COURSE_P, JAILLIT, RANGE, VITESSE_TOUR = 1.30, 0.20, 0.034, 0.030, 1800
local VIFS = { "Lame", "Poussoir", "Paume", "Dos", "Recul" }
local estInspection = {}
for _, nom in ipairs(M.INSPECTIONS) do estInspection[nom] = true end
function M.offsets(info, _, etat, t, valeurs)
	local source, d = info.source, info.depart
	local g = etat.gesteRef
	if etat.coupRef or (g and g.annuleA) then g = nil end
	if source ~= info.dernier then
		info.dernier, info.jaillit, info.tenue, info.tour = source, nil, nil, nil
		if d and not g then
			info.jaillit = t
		elseif d and estInspection[g.nom] then
			if (d.Lame or 0) > 0.02 then info.tenue = t end
			if math.abs(d.Paume or 0) > 25 then
				info.tour = t
				if d.Paume < 0 then d.Paume = d.Paume + 360 end -- (il tourne vers les valeurs négatives : il lui reste ce chemin-là jusqu'à 0)
			end
		end
	end
	if g and g.nom == M.SORTIE and t - g.debut < 0.1 then
		valeurs.Lame, valeurs.Poussoir = COURSE, COURSE_P -- (il monte fermé, même si la vue vient d'être créée ouverte)
	end
	-- (tenus jusqu'à la fin du fondu de Couteaux, 0,08 s : sinon il referait rentrer la lame un peu)
	if info.jaillit then
		if t - info.jaillit < 0.1 then
			local reste = math.max(0, 1 - (t - info.jaillit) / JAILLIT)
			for _, nom in ipairs(VIFS) do valeurs[nom] = (d[nom] or 0) * reste end
		else
			info.jaillit = nil
		end
	end
	if info.tenue then
		if t - info.tenue < 0.14 then
			valeurs.Lame = d.Lame + (COURSE - d.Lame) * math.min((t - info.tenue) / RANGE, 1)
		else
			info.tenue = nil
		end
	end
	if info.tour then
		local duree = d.Paume / VITESSE_TOUR
		local u = (t - info.tour) / duree
		-- (0,1 s : le fondu de Couteaux est fini, valeurs.Paume est alors l'angle du nouveau geste, encore à 0)
		local nouveau = t - info.tour < 0.1 and 0 or valeurs.Paume
		valeurs.Paume = d.Paume * math.max(1 - u, 0) + nouveau * math.min(u, 1)
		local rentre = math.clamp((t - info.tour - duree * 0.9) / 0.05, 0, 1)
		valeurs.Dos = math.max(valeurs.Dos, (d.Dos or 0) * (1 - rentre))
		if u >= 1 and rentre >= 1 and t - info.tour >= 0.1 then info.tour = nil end
	end
	return nil
end

-- GESTES : moments de 0 à 1 (coups : secondes depuis le clic) ; Lame, Poussoir, Dos, Recul en studs, Paume et Roulis en degrés
