--[[
	SIX SHOTS — LOBBY v5 : SONS DE L'OUVERTURE DES CAISSES (ModuleScript, enfant du LocalScript ClientLobby, frère
	d'Ouverture ; c'est Ouverture qui le charge). 2026-12-13, agent OUVERTURE.

	- Les 11 sons NEUFS de la v5 (docs/lobby_v5/ouverture/sons/, faits maison, mesures dans SONS.md) se jouent par
	  AudioPlayer -> Wire -> AudioDeviceOutput (voix pré-créées et préchargées, en tourniquet : un même son peut se
	  chevaucher, ex. OV5_Pop dans OPEN ALL). Leurs IDs : table IDS ci-dessous (0 = pas encore envoyé).
	- Tant qu'un ID vaut 0 (ou si l'API audio manque), un son DÉJÀ en ligne le remplace (table SECOURS, joué par
	  Style.son) ou rien : l'ouverture ne casse jamais.
	- Les sons déjà en ligne (Caisse_Secousse, Caisse_Declic, Revele_*, Doublon, Lot_*, Recap_Carte, Texte_Pop,
	  Fermer) passent par Style.son comme avant.
	- Volume : 0,6 x volume des effets (Réglages), comme les LB_ ; « volume » = facteur à la place de 0,6.
	API : Son.init(ctx) ; h = Son.jouer(nom, vitesse, volume) ; Son.couper(h, fondu) ; Son.avancer(h, s) ;
	      Son.toutCouper() ; Son.existe(nom).
	h = { arreter = function(fondu), avancer = function(s) } ou nil.
]]

local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local Son = {}

-- IDs Roblox des sons neufs (0 = pas encore envoyé) ; nom = nom du fichier .wav
Son.IDS = {
	OV5_Arrivee = 76499347620440,
	OV5_Charge = 96544298465841,
	OV5_Eclat_1 = 78117757383983,
	OV5_Eclat_2 = 78428457988745,
	OV5_Eclat_3 = 89008810999726,
	OV5_Envol = 110813421393174,
	OV5_Scintille = 75841773211749,
	OV5_Victoire = 103903403414599,
	OV5_Jingle_Limited = 117570015126937,
	OV5_Pop = 84237663483076,
	OV5_Recap = 137960883041251,
}
-- tant que l'ID manque : un son déjà en ligne (Style.S.SONS), avec son volume, ou rien (false)
local SECOURS = {
	OV5_Arrivee = { "Caisse_Choc", 0.5 },
	OV5_Charge = { "Caisse_Tension", 0.5 },
	OV5_Eclat_1 = { "Caisse_Ouverture", 0.45 },
	OV5_Eclat_2 = { "Caisse_Ouverture", 0.55 },
	OV5_Eclat_3 = { "Caisse_Ouverture", 0.6 },
	OV5_Envol = false,
	OV5_Scintille = false,
	OV5_Victoire = { "Palier", 0.45 },
	OV5_Jingle_Limited = false,
	OV5_Pop = { "Caisse_Pop", 0.55 },
	OV5_Recap = { "Reclamer", 0.5 },
}
local VOIX = { OV5_Pop = 4, OV5_Eclat_1 = 2, OV5_Envol = 3, OV5_Scintille = 2 } -- voix par son (défaut : 1)
local VOLUME = 0.6

local ctx, S
local dossier, sortie
local banques = {}   -- banques[nom] = { voix = { AudioPlayer, ... }, i = 0 }
local enCours = {}   -- poignées qui jouent (pour tout couper d'un coup)

local function volumeEffets()
	if S and type(S.volumeEffets) == "function" then
		local ok, v = pcall(S.volumeEffets)
		if ok and type(v) == "number" then return v end
	end
	return 0.8
end

local function assetDe(id)
	if type(id) == "number" and id > 0 then return string.format("rbxassetid://%d", id) end
	if type(id) == "string" then
		local chiffres = string.match(id, "(%d+)$")
		if chiffres and tonumber(chiffres) and tonumber(chiffres) > 0 then return "rbxassetid://" .. chiffres end
	end
	return nil
end

local function creerVoix(asset)
	local p = Instance.new("AudioPlayer")
	p.Name = "Voix"
	p.Asset = asset
	pcall(function() p.AutoLoad = true end)
	p.Parent = dossier
	local w = Instance.new("Wire")
	w.SourceInstance = p
	w.TargetInstance = sortie
	w.Parent = p
	return p
end

function Son.init(contexte)
	ctx = contexte
	S = ctx.S
	local aCharger = {}
	local ok = pcall(function()
		local reste = SoundService:FindFirstChild("SonsOuverture")
		if reste then reste:Destroy() end
		dossier = Instance.new("Folder")
		dossier.Name = "SonsOuverture"
		dossier.Parent = SoundService
		sortie = Instance.new("AudioDeviceOutput")
		sortie.Name = "Sortie"
		sortie.Parent = dossier
		pcall(function() sortie.Player = joueur end)
		for nom, id in pairs(Son.IDS) do
			local asset = assetDe(id)
			if asset then
				local b = { voix = {}, i = 0 }
				for _ = 1, VOIX[nom] or 1 do
					local okV, v = pcall(creerVoix, asset)
					if okV and v then
						table.insert(b.voix, v)
						table.insert(aCharger, v)
					end
				end
				if #b.voix > 0 then banques[nom] = b end
			end
		end
	end)
	if not ok then
		-- pas d'API audio : tout passera par les sons de secours
		banques = {}
		if dossier then dossier:Destroy() end
		dossier, sortie = nil, nil
	end
	if #aCharger > 0 then
		task.spawn(function() pcall(function() ContentProvider:PreloadAsync(aCharger) end) end)
	end
end

-- le son neuf est-il prêt à être joué ?
function Son.existe(nom)
	local b = banques[nom]
	if not b then return false end
	for _, v in ipairs(b.voix) do
		local ok, oui = pcall(function() return v.IsReady end)
		if ok and oui then return true end
	end
	return false
end

-- poignée d'un AudioPlayer (jeton : la voix a pu être reprise par un autre son entre-temps ; on ne coupe pas celui-là)
local jetons = setmetatable({}, { __mode = "k" })
local fondus = setmetatable({}, { __mode = "k" })
local function poigneeAudio(v)
	local h = { v = v, fin = false, jeton = jetons[v] }
	function h.arreter(fondu)
		if h.fin or jetons[v] ~= h.jeton then return end
		h.fin = true
		if fondu and fondu > 0 then
			pcall(function()
				local tw = TweenService:Create(v, TweenInfo.new(fondu, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 0 })
				fondus[v] = tw
				tw:Play()
			end)
			task.delay(fondu, function()
				if jetons[v] == h.jeton then pcall(function() v:Stop() end) end
			end)
		else
			pcall(function() v:Stop() end)
		end
	end
	function h.avancer(s)
		if jetons[v] ~= h.jeton then return end
		pcall(function()
			if v.TimePosition < s then v.TimePosition = s end
		end)
	end
	return h
end

-- poignée d'un Sound (secours joué par Style.son)
local function poigneeSound(s)
	local h = { s = s, fin = false }
	function h.arreter(fondu)
		if h.fin or not s then return end
		h.fin = true
		pcall(function()
			if fondu and fondu > 0 then
				TweenService:Create(s, TweenInfo.new(fondu), { Volume = 0 }):Play()
				task.delay(fondu, function() pcall(function() s:Stop() end) end)
			else
				s:Stop()
			end
		end)
	end
	function h.avancer(t)
		pcall(function()
			if s.TimePosition < t then s.TimePosition = t end
		end)
	end
	return h
end

local function retenir(h)
	if not h then return nil end
	table.insert(enCours, h)
	if #enCours > 24 then table.remove(enCours, 1) end
	return h
end

-- joue un son (neuf : AudioPlayer ; déjà en ligne : Style.son) ; renvoie une poignée ou nil
function Son.jouer(nom, vitesse, volume)
	local b = banques[nom]
	if b then
		local vol = volumeEffets() * (volume or VOLUME)
		if vol <= 0.005 then return nil end
		local n = #b.voix
		local choix, repli
		for k = 1, n do
			local idx = (b.i + k - 1) % n + 1
			local v = b.voix[idx]
			local okP, pret = pcall(function() return v.IsReady end)
			if okP and pret then
				local okJ, joue = pcall(function() return v.IsPlaying end)
				if okJ and not joue then
					choix = idx
					break
				end
				repli = repli or idx
			end
		end
		choix = choix or repli
		if choix then
			b.i = choix
			local v = b.voix[choix]
			jetons[v] = (jetons[v] or 0) + 1
			local tw = fondus[v]
			if tw then
				fondus[v] = nil
				pcall(function() tw:Cancel() end)
			end
			local ok = pcall(function()
				if v.IsPlaying then v:Stop() end
				v.TimePosition = 0
				v.PlaybackSpeed = vitesse or 1
				v.Volume = math.min(vol, 10)
				v:Play()
			end)
			if ok then return retenir(poigneeAudio(v)) end
		end
		-- (pas encore chargé : le secours, sinon rien)
	end
	local sec = SECOURS[nom]
	local nomS, volS = nom, volume
	if sec == false then return nil end
	if type(sec) == "table" then
		nomS = sec[1]
		volS = (volume and volume / VOLUME or 1) * sec[2]
	elseif string.sub(nom, 1, 4) == "OV5_" then
		return nil
	end
	-- un son déjà en ligne absent de Style : rien (Style.son jouerait un clic à la place)
	local id = S and S.SONS and S.SONS[nomS]
	if type(id) ~= "string" or id == "" then return nil end
	local ok, s = pcall(S.son, nomS, vitesse, volS)
	if ok and s then return retenir(poigneeSound(s)) end
	return nil
end

function Son.couper(h, fondu)
	if h then h.arreter(fondu) end
end

function Son.avancer(h, s)
	if h then h.avancer(s) end
end

-- coupe tout (fermeture d'urgence : un match qui démarre)
function Son.toutCouper()
	for _, h in ipairs(enCours) do pcall(h.arreter, 0.08) end
	table.clear(enCours)
end

return Son
