--[[
	SIX SHOTS — REGISTRE DES SKINS « PREMIUM » (2026-12-22 : Dawnlotus, Reckoning ; 2026-12-23 : Mosquito, Pirate ;
	2027-01-01 : LastTrain, 2027-01-02 : Switchback, Andromeda, les Sheriffs assortis aux couteaux du même nom).
	ModuleScript « SkinsPremium » dans ReplicatedStorage. Un skin premium = UNE ligne ici + ses deux modules :
	  anims    : gestes, sons, pièces qui bougent, effet de tir (interface ci-dessous) ;
	  finisher : M.demarrer(modele, impact, posTueur, serie, dossier, charge), M.eclat(serie), M.SERIE_SPECIAL.
	La clé = le `profil` ET le `finisher` de la fiche SKINS du serveur (attributs « Profil » et « Finisher » de l'outil).
	AnimsSkins, ClientJeu, Finishers et Vitrine passent tous par ici : rien d'autre à brancher pour un nouveau skin.

	Interface d'un module d'animations :
	  SORTIE, INSPECT, ATTENTES (noms de gestes), GESTES (leurs poses, format de ClientJeu), TRAINEE (couleur de la balle)
	  recharge(p) -> geste, bascule du barillet, tours ; offsets(info, vue, etat, t) ; nettoyer(info)
	  tir(position, direction, echelle, parent) ; tirDistant(position, volume) ; son(cle, volume)
	  sonKill(rang, volume) ; kill(info, rang)
]]
local M = {}

local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- cache : moment où le corps disparaît ; secousse : force au kill ; vitrine : part de la lumière gardée dans la vitrine
M.FICHES = {
	Reckoning = { anims = "AnimsReckoning", finisher = "FinisherReckoning", cache = 1.75, secousse = 0.8, vitrine = 0.35 },
	Dawnlotus = { anims = "AnimsDawnlotus", finisher = "FinisherDawnlotus", cache = 0.85, secousse = 0.65, vitrine = 0.35 },
	Mosquito = { anims = "AnimsMosquito", finisher = "FinisherMosquito", cache = 1.65, secousse = 0.6, vitrine = 0.35 }, -- (2026-12-23)
	Pirate = { anims = "AnimsPirate", finisher = "FinisherPirate", cache = 1.60, secousse = 0.55, vitrine = 0.45 }, -- (2026-12-23) « Cursed Treasure »
	-- (2027-01-01, mission BUNDLES) leurs modules portent « Sheriff » : AnimsAndromeda, FinisherLastTrain... sont ceux des COUTEAUX
	Switchback = { anims = "AnimsSheriffSwitchback", finisher = "FinisherSheriffSwitchback", cache = 0.62, secousse = 0.55, vitrine = 0.40 }, -- FANNED OUT
	Andromeda = { anims = "AnimsSheriffAndromeda", finisher = "FinisherSheriffAndromeda", cache = 0.55, secousse = 0.65, vitrine = 0.40 }, -- CONSTELLATION ; NEW PLANET à 5 kills
	LastTrain = { anims = "AnimsSheriffLastTrain", finisher = "FinisherSheriffLastTrain", cache = 0.62, secousse = 0.75, vitrine = 0.40 }, -- ONE WAY TICKET ; NIGHT EXPRESS à 5 kills
}

local modules = {}
local function charger(nom)
	if modules[nom] == nil then
		local m = ReplicatedStorage:FindFirstChild(nom) or ReplicatedStorage:WaitForChild(nom, 5)
		local ok, r = pcall(function() return m and require(m) end)
		if not (ok and type(r) == "table") then
			warn("[SIX SHOTS] " .. nom .. " : " .. tostring(r or "module absent"))
			r = false
		end
		modules[nom] = r
	end
	return modules[nom] or nil
end

-- (2026-12-23) couleurs à 10 Robux (CouleursSkins) : le même module aux teintes de la couleur ; skinId = l'id du skin en main,
-- et un nom de finisher peut porter sa couleur (« Dawnlotus@Dawnlotus_Nile »)
local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins"))
-- module d'animations d'un profil (nil : pas un skin premium, ou module en erreur -> l'arme reste fixe)
function M.anims(profil, skinId)
	local f = profil ~= nil and M.FICHES[profil]
	return f and Couleurs.choisir(charger(f.anims), f.anims, skinId) or nil
end
-- module du finisher (nil : pas un finisher premium)
function M.finisher(nom)
	local base, couleur = Couleurs.decoupe(nom)
	local f = base ~= nil and M.FICHES[base]
	return f and Couleurs.choisir(charger(f.finisher), f.finisher, couleur) or nil
end
function M.est(nom)
	local base = Couleurs.decoupe(nom)
	return base ~= nil and M.FICHES[base] ~= nil
end
-- (2027-01-01) l'image que le finisher de ce skin pose sur ses pièces (le leurre de GULP, le billet de ONE WAY TICKET) et une pièce qui
-- la porte : PretChargement la garde dessinée avec l'arme. nil : ce finisher n'en a pas, ou son module n'est pas encore là (n'attend jamais)
function M.peinture(id)
	local f = id ~= nil and M.FICHES[Couleurs.base(id)]
	if not (f and ReplicatedStorage:FindFirstChild(f.finisher)) then return nil end
	local mod = charger(f.finisher)
	if not (mod and mod.peinture) then return nil end
	local image, dossier, nom = mod.peinture(id)
	local forme = ReplicatedStorage:FindFirstChild(dossier)
	forme = forme and forme:FindFirstChild(nom, true)
	if not (forme and image and image ~= "rbxassetid://0") then return nil end
	return image, forme
end
-- moment où le corps disparaît (effet pas joué : trop loin, trop d'effets, ou module en erreur)
function M.cache(nom, serie)
	local mod = M.finisher(nom)
	local ok, s = pcall(function() return mod and mod.eclat(serie) end)
	return (ok and tonumber(s)) or M.FICHES[(Couleurs.decoupe(nom))].cache
end
-- tous les gestes, pour la table GESTES de ClientJeu
function M.gestes()
	local tous = {}
	for profil in pairs(M.FICHES) do
		local a = M.anims(profil)
		for nom, def in pairs(a and a.GESTES or {}) do tous[nom] = def end
	end
	return tous
end

return M
