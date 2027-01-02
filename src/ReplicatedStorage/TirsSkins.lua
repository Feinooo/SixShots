--[[
	SIX SHOTS — LE TIR DE CHAQUE SKIN (2027-01-02). ModuleScript « TirsSkins » dans ReplicatedStorage.
	Le user : « lorsque l'on tire, cela fait pratiquement tout le temps le même son ; je veux que le son du tir soit en fonction du skin »
	(valable pour tous les prochains skins). Avant : la même détonation partout, la signature du skin cachée 8 dB dessous.

	Un tir = trois couches qui partent ensemble :
	  son     : Tir_<Id>.wav, fait maison (audio/tirs, audio/skins_v2), LE tir du skin, le plus fort ;
	  coup    : une vraie détonation enregistrée, propre au skin (Pro Sound Effects / Audioscape, sous licence du Creator Store) ;
	  matiere : facultatif, un vrai bruit de sa matière (verre, flamme, enclume, éclair...).
	Une couche = { id, de = seconde où commence le coup dans l'enregistrement, v = volume, t = vitesse, fin = durée gardée (fondu),
	  apres = retard en secondes }.

	NOUVEAU SKIN : une ligne ici (docs/skins_v2/CONTRAT_TIRS.md). Un Sheriff du catalogue sans ligne est signalé dans la Sortie.
	Les modules d'animations appellent M.jouer(skinId, volume) ; s'il répond false (pas de ligne, son pas encore chargé), ils jouent leur ancien tir.
	Les adversaires gardent un tir commun à tous (équité) : rien ici ne s'entend chez les autres.
]]
local M = {}

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins"))

-- RGX et Water Gun : leur tir à eux, aimé du user, reste dans leur module
M.A_PART = { RGX_Green = true, WaterGun = true }

-- volume général : tout le tableau d'un coup (les fichiers sont déjà à la même force entre eux)
local GENERAL = 1

-- [[TABLE]] écrite par audio/tirs/vers_luau.py (ids des envois, volumes de NOTES.md) : ne pas l'écrire à la main
M.TIRS = {
	Service = { son = { 79488266762182, v = 1.1 }, coup = { 9117396996, de = .041, v = .91 } },
	Frontier = { son = { 103425628964157, v = 1.1 }, coup = { 9112912848, de = .004, v = .93, t = .92, fin = .24 } },
	Marshal = { son = { 121181774181087, v = 1.1 }, coup = { 9119295553, de = .002, v = .89, fin = .2 } },
	Ironclad = { son = { 73738555634035, v = 1.1 }, coup = { 9113024509, de = .002, v = .72 }, matiere = { 9116673678, de = .004, v = .31, fin = .6 } },
	Tactical = { son = { 110662673503025, v = 1.1 }, coup = { 9119134538, de = .009, v = .51, fin = .07 } },
	Sovereign = { son = { 115702417958589, v = 1.1 }, coup = { 9119297471, de = .013, v = .71 } },
	Glacier = { son = { 99974231595994, v = 1.1 }, coup = { 9113852810, de = .002, v = .77, fin = .15 }, matiere = { 9114592252, de = .616, v = .35, t = 1.05, fin = .4 } },
	Venom = { son = { 80129367279037, v = 1.1 }, coup = { 9117402631, de = .002, v = .77 }, matiere = { 9117891586, de = .118, v = .28, t = .9, fin = .2 } },
	Solaris = { son = { 122435205407604, v = 1.1 }, coup = { 9118173739, de = .004, v = .93 }, matiere = { 9117983605, de = .397, v = .28, t = 1.1, fin = .2 } },
	Crimsonite = { son = { 91981627225274, v = 1.1 }, coup = { 9117399536, de = .006, v = .77 }, matiere = { 9114592245, de = .43, v = .48, t = .9, fin = .45 } },
	Sakura = { son = { 74647711994802, v = 1.1 }, coup = { 9119296003, de = .002, v = .71 }, matiere = { 9120826936, de = .248, v = .44, t = 1.15, fin = .45 } },
	Cobalt = { son = { 122813629695946, v = 1.1 }, coup = { 9113853005, de = .004, v = .89 }, matiere = { 9113445305, de = .002, v = .47, fin = .15 } },
	Viper = { son = { 137069508406081, v = 1.1 }, coup = { 9113852799, de = .006, v = .67, t = 1.03, fin = .15 }, matiere = { 9120663217, de = .193, v = .97, fin = .15 } },
	Nebula = { son = { 118476804103700, v = 1.1 }, coup = { 9118174272, de = .004, v = .67 }, matiere = { 9116233544, de = .598, v = .56, fin = .55 } },
	Aegis = { son = { 100510510377957, v = 1.1 }, coup = { 9117397684, de = .004, v = .67 }, matiere = { 9114630843, de = .317, v = .72, fin = .24 } },
	Valkyrie = { son = { 79467093407218, v = 1.1 }, coup = { 9119297480, de = .002, v = .71, fin = .25 }, matiere = { 9125620110, de = .449, v = .39, t = 1.1, fin = .45, apres = .07 } },
	Tempest = { son = { 79429314172755, v = 1.1 }, coup = { 9118174539, de = .004, v = 1.1 }, matiere = { 9114277757, de = .016, v = .95, fin = .55 } },
	Phantom = { son = { 89427051806322, v = 1.1 }, coup = { 9119135785, de = .053, v = .51, fin = .1 } },
	Inferno = { son = { 105848969819745, v = 1.1 }, coup = { 9112912106, de = .011, v = .93 }, matiere = { 9117985933, de = .303, v = .45, fin = .6 } },
	Chronos = { son = { 137022351530337, v = 1.1 }, coup = { 9117397321, de = .004, v = .65, fin = .12 }, matiere = { 9113133597, de = .004, v = .57, t = 1.15, fin = .12 } },
	Ronin = { son = { 133437605409062, v = 1.1 }, coup = { 9119296692, de = .004, v = .89 } },
	Pulse = { son = { 130746866086539, v = 1.1 }, coup = { 9117400585, de = .004, v = .64, t = 1.03, fin = .12 }, matiere = { 9119594718, de = .07, v = .42, t = 1.1, fin = .12 } },
	Eclipse = { son = { 80904287250357, v = 1.1 }, coup = { 9114727096, de = .009, v = .67, t = .95 }, matiere = { 9116329927, de = .146, v = .45, fin = .6 } },
	Zenith = { son = { 135463037362328, v = 1.1 }, coup = { 9118173988, de = .004, v = .75, fin = .2 }, matiere = { 9116230964, de = .715, v = .35, t = 1.05, fin = .3 } },
	Vortex = { son = { 71396656567043, v = 1.1 }, coup = { 9112912168, de = .009, v = .77, fin = .16 }, matiere = { 9120705982, de = .055, v = .28, fin = .18 } },
	Astral = { son = { 95906764970197, v = 1.1 }, coup = { 9113024827, de = .002, v = .5 } },
	Obsidian = { son = { 72716691228602, v = 1.1 }, coup = { 9112912168, de = .009, v = .86, t = .84, fin = .3 }, matiere = { 9114592102, de = .736, v = .44, t = .8, fin = .45 } },
	Seraph = { son = { 71141856992217, v = 1.1 }, coup = { 9119297787, de = .002, v = .5, fin = .2 } },
	Specter = { son = { 108887972613189, v = 1.1 }, coup = { 9119135495, de = .009, v = .51, t = .94, fin = .14 } },
	Plasma = { son = { 81560398895228, v = 1.1 }, coup = { 9117400892, de = .011, v = .76 }, matiere = { 9119594928, de = .329, v = .35, fin = .3 } },
	Kitsune = { son = { 76031174650170, v = 1.1 }, coup = { 9119296200, de = .002, v = .59 } },
	Kraken = { son = { 140498048890735, v = 1.1 }, coup = { 9114729298, de = .036, v = .63, t = .95 }, matiere = { 9120314645, de = .038, v = .88, fin = .9 } },
	Titan = { son = { 88938312056475, v = 1.1 }, coup = { 9118174271, de = .004, v = .98, t = .95, fin = .25 } },
	Nova = { son = { 83356060230309, v = 1.1 }, coup = { 9114729252, de = .028, v = .73, apres = .09 }, matiere = { 9117982781, de = .046, v = .56, t = 1.05, fin = .55, apres = .09 } },
	Frostwyrm = { son = { 98206689091985, v = 1.1 }, coup = { 9118173992, de = .004, v = .89, t = .95 }, matiere = { 9114858583, de = .436, v = .35, fin = .6 } },
	Gaia = { son = { 133904066385899, v = 1.1 }, coup = { 9114727561, de = .009, v = .77 }, matiere = { 9114086455, de = .027, v = .35, fin = .5 } },
	Pirate = { son = { 99857672413758, v = 1.1 }, coup = { 9116973607, de = .023, v = .63 }, matiere = { 9117982449, de = .072, v = .49, t = .95, fin = .8 } },
	Mosquito = { son = { 73033895440203, v = 1.1 }, coup = { 9113852499, de = .006, v = .8, t = 1.06 }, matiere = { 9114001369, de = .028, v = .68, fin = .05 } },
	Dawnlotus = { son = { 79461471475071, v = 1.1 }, coup = { 9119298326, de = .002, v = .55 }, matiere = { 9125573849, de = .002, v = .91, fin = .1 } },
	Requiem = { son = { 123826809663822, v = 1.1 }, coup = { 9114727327, de = .009, v = .77, t = .92 } },
	Reckoning = { son = { 72791861457806, v = 1.1 }, coup = { 9118174272, de = .004, v = .76, t = .92 }, matiere = { 9114559389, de = .019, v = .56, t = .9, fin = .12 } },
	Wyrmfire = { son = { 135907974332514, v = 1.1 }, coup = { 9112912106, de = .011, v = .83, t = .88 }, matiere = { 9117987817, de = .197, v = .38, t = .95, fin = .25 } },
	Hollyquill = { son = { 119164711580540, v = 1.1 }, coup = { 86036041526253, de = .009, v = .81, fin = .15 } },
	LastTrain = { son = { 114156077984131, v = 1.1 }, coup = { 9119297238, de = .002, v = .81, t = .97, fin = .3 }, matiere = { 9117891377, de = .078, v = .28, t = .9, fin = .12 } },
	Switchback = { son = { 110636166238948, v = 1.1 }, coup = { 9117399285, de = .004, v = .81, t = 1.03 } },
	Andromeda = { son = { 105300724610723, v = 1.1 }, coup = { 9113024631, de = .002, v = .56, t = .95 }, matiere = { 9116235720, de = .295, v = .32, t = .95, fin = .7 } },
}
-- [[FIN]]

local modeles = {}
local dossier
local function modele(id)
	local m = modeles[id]
	if not (m and m.Parent) then
		dossier = dossier and dossier.Parent and dossier or SoundService:FindFirstChild("TirsSkinsCache")
		if not dossier then
			dossier = Instance.new("Folder")
			dossier.Name = "TirsSkinsCache"
			dossier.Parent = SoundService
		end
		m = Instance.new("Sound")
		m.SoundId = "rbxassetid://" .. id
		m.Volume = 0
		m.Parent = dossier
		modeles[id] = m
	end
	return m
end

local function couches(f)
	local l = {}
	for _, c in ipairs({ f.son or false, f.coup or false, f.matiere or false }) do
		if c and c[1] ~= 0 then table.insert(l, c) end
	end
	return l
end

local function fiche(skinId)
	return skinId ~= nil and M.TIRS[Couleurs.base(tostring(skinId))] or nil
end

-- charge les sons d'un skin (à l'équipement : ArenaJeu et les modules ; n'attend jamais)
local demandes = {}
function M.charger(skinId)
	local f = fiche(skinId)
	if not f or demandes[f] then return end
	demandes[f] = true
	task.spawn(function()
		local l = {}
		for _, c in ipairs(couches(f)) do table.insert(l, modele(c[1])) end
		pcall(function() ContentProvider:PreloadAsync(l) end)
	end)
end

function M.pret(skinId)
	local f = fiche(skinId)
	return f ~= nil and f.son ~= nil and f.son[1] ~= 0 and modele(f.son[1]).IsLoaded
end

-- joue le tir du skin chez son tireur (volume = volume des effets du joueur). false : rien n'a été joué
function M.jouer(skinId, volume, parent)
	local f = fiche(skinId)
	if not f then return false end
	if not M.pret(skinId) then
		M.charger(skinId)
		return false
	end
	local hasard = 0.985 + math.random() * 0.03 -- (jamais deux fois exactement le même coup)
	for _, c in ipairs(couches(f)) do
		local m = modele(c[1])
		if m.IsLoaded then
			local s = m:Clone()
			s.Name = "TirSkin"
			s.Volume = (c.v or 1) * GENERAL * (volume or 0.8)
			s.PlaybackSpeed = (c.t or 1) * hasard
			s.Parent = parent or SoundService
			s.TimePosition = c.de or 0
			if c.apres then
				task.delay(c.apres, function() if s.Parent then s:Play() end end)
			else
				s:Play()
			end
			local duree = (c.fin or math.max(m.TimeLength - (c.de or 0), 0.2)) / s.PlaybackSpeed
			if c.fin then
				-- fondu sur le dernier tiers : la queue d'un long enregistrement ne traîne pas sur les coups suivants
				task.delay((c.apres or 0) + duree * 0.66, function()
					if s.Parent then TweenService:Create(s, TweenInfo.new(duree * 0.34, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Volume = 0 }):Play() end
				end)
			end
			Debris:AddItem(s, (c.apres or 0) + duree + 0.15)
		end
	end
	return true
end

-- un Sheriff du catalogue sans tir à lui : signalé (dans Studio seulement)
if RunService:IsStudio() and RunService:IsClient() and RunService:IsRunning() then
	task.delay(6, function()
		local ok, C = pcall(function() return require(ReplicatedStorage:WaitForChild("LobbyCommun")) end)
		if not ok then return end
		local manque = {}
		for _, o in ipairs(C.OBJETS or {}) do
			if o.type == "sheriff" and string.sub(o.id, 1, 4) ~= "RGX_" and not M.A_PART[Couleurs.base(o.id)] and not M.TIRS[Couleurs.base(o.id)] then table.insert(manque, o.id) end
		end
		if #manque > 0 then warn("[SIX SHOTS] skins sans tir à eux (TirsSkins) : " .. table.concat(manque, ", ")) end
	end)
end

return M
