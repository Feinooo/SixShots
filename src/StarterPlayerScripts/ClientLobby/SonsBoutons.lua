--[[
	SonsBoutons (LOBBY v3) : le son des BOUTONS du lobby, au survol de la souris et au clic.
	Contrat : docs/lobby_v3/CONTRAT_SONS_V3.md ; sons : audio/lobby_v3/boutons/ (BTN_*.wav, faits maison,
	mesures dans SONS.md, fabriqués par audio/lobby_v3/boutons_sons.py).

	- Branche TOUT SEUL tous les GuiButton (TextButton / ImageButton) de ctx.gui (« ArenaLobby »), y compris ceux
	  créés plus tard, et ceux du ScreenGui « ArenaMenu » (réglages, vote) ; aucun son hors du lobby (ctx.dansLobby()).
	- Survol = MouseEnter (souris qui BOUGE, jamais au doigt) ou SelectionGained (manette) ; clic = Activated.
	- Survol : la note monte à chaque bouton survolé à la suite (ré mi fa# la si la fa# mi...), comme un xylophone,
	  et repart du début après 0,6 s sans survol. Clic : 3 variantes très proches, jamais deux fois la même de suite.
	- Pas de son si le bouton est caché, désactivé (attribut Desactive, Active = false, Interactable = false), sous
	  un CanvasGroup effacé, s'il couvre tout l'écran (voile), ou s'il est caché sous un panneau (survol).
	- Attributs qu'un bouton peut porter :
	    PasDeSon = true     : aucun son ;
	    SansSon = true      : pas de son de clic (le menu joue déjà le sien, ex. la croix qui joue « Fermer ») ;
	    SansSurvol = true   : pas de son de survol (ex. un bouton qui a déjà son propre son de survol) ;
	    SonBouton = "Clic" | "Onglet" | "Retour" : force le son du clic.
	  Sinon : nom Fermer / Close / Retour / Back / Annuler / Cancel = « Retour » ; nom Onglet_* ou rangé dans un cadre
	  « Onglets » = « Onglet » ; le reste = « Clic ».
	- Anti-rafale : un même son au plus une fois toutes les 45 ms. Volume x volume des effets (Réglages), relu à
	  chaque son. Une catégorie dont les IDs valent 0 reste muette (Onglet / Retour à 0 = son du Clic).
	- Quand les sons de clic sont prêts, met l'attribut LOCAL SonsBoutonsLobby = true sur le joueur : Style.son("clic")
	  et le sonClic d'ArenaMenu se taisent alors dans le lobby (sinon on entendrait deux clics).
	Lecture : AudioPlayer -> Wire -> AudioDeviceOutput (voix pré-créées en tourniquet) ; repli sur des Sound si
	l'AudioPlayer n'existe pas. MOTEUR = "Sound" force la même chaîne que les sons LB_ (Style.son) si le niveau
	diffère en jeu.
]]

local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer

local M = {}

-- IDs Roblox des sons (0 = pas encore envoyé) ; dans l'ordre des fichiers audio/lobby_v3/boutons/
local IDS = {
	Survol = { 100132435524572, 83686817770581 }, -- BTN_Survol_1, BTN_Survol_2
	Clic = { 134303979403078, 77008412585461, 118134718486777 }, -- BTN_Clic_1, BTN_Clic_2, BTN_Clic_3
	Onglet = { 80258640334494 }, -- BTN_Onglet_1
	Retour = { 95000143866088 }, -- BTN_Retour_1
}

local MOTEUR = "AudioPlayer" -- "AudioPlayer" (recommandé) ou "Sound" (même chaîne que les LB_ de Style.son)
local VOLUME = 0.6 -- comme les LB_ : survol < onglet < retour < clic est déjà dans les fichiers (SONS.md)
local ANTI_RAFALE = 0.045 -- s entre deux mêmes sons
local REPOS = 0.6 -- s sans survol : la note du survol repart du début
local APRES_CLIC = 0.1 -- s sans survol juste après un clic (un panneau qui s'ouvre sous la souris)
local SOURIS_RECENTE = 0.12 -- s : le survol ne sonne que si la souris vient de bouger (pas en faisant défiler)
local RAPPROCHE, RAPPROCHE_GAIN = 0.09, 0.75 -- balayage très rapide (< 90 ms entre deux survols) : un peu plus doux
-- glissando du survol : demi-tons (ré mi fa# la si, aller-retour) et volume qui garde la même sonie à chaque pas
local PAS = { 0, 2, 4, 7, 9, 7, 4, 2 }
local CORRECTION = { [0] = 1, [2] = 1.035, [4] = 1.069, [7] = 1.122, [9] = 1.16 }
local VOIX = { Survol = 3, Clic = 2, Onglet = 3, Retour = 2 } -- voix par fichier (sons qui se chevauchent)
local NOMS_RETOUR = { Fermer = true, Close = true, Retour = true, Back = true, Annuler = true, Cancel = true }

local ctx
local banques = {} -- banques[cat] = { { voix = { AudioPlayer|Sound, ... }, i = 0 }, ... } (une par fichier)
local actif = {} -- actif[cat] = true si au moins un fichier de la catégorie est branché
local moteurActif = MOTEUR
local dernier = { Survol = -1, Clic = -1, Onglet = -1, Retour = -1 }
local dernierClic = -1
local derniereSouris = -1
local pasIndex, dernierSurvol = 0, -1
local derniereVariante = 0
local hasard = Random.new()
local branches = setmetatable({}, { __mode = "k" }) -- boutons déjà branchés
local connexions = {}
local playerGui

-- ============================================================ VOLUME (Réglages > volume des effets)
local function volumeEffets()
	local S = ctx and ctx.S
	if S and type(S.volumeEffets) == "function" then
		local ok, v = pcall(S.volumeEffets)
		if ok and type(v) == "number" then return v end
	end
	local ok, reg = pcall(function()
		return HttpService:JSONDecode(joueur:GetAttribute("ReglagesActifs") or "{}")
	end)
	return (ok and type(reg) == "table" and tonumber(reg.volEffets)) or 0.8
end

-- ============================================================ LECTURE
local function creerVoixAudio(dossier, sortie, asset)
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

local function creerVoixSound(dossier, asset)
	local s = Instance.new("Sound")
	s.Name = "Voix"
	s.SoundId = asset
	s.Parent = dossier
	return s
end

local function pret(v)
	if moteurActif == "AudioPlayer" then return v.IsReady == true end
	return v.IsLoaded == true
end

-- 123456 ou "123456" ou "rbxassetid://123456" -> "rbxassetid://123456" ; 0 / vide -> nil
local function assetDe(id)
	if type(id) == "number" and id > 0 then return string.format("rbxassetid://%d", id) end
	if type(id) == "string" then
		local chiffres = string.match(id, "(%d+)$")
		if chiffres and tonumber(chiffres) and tonumber(chiffres) > 0 then return "rbxassetid://" .. chiffres end
	end
	return nil
end

local function aucunId()
	for _, ids in pairs(IDS) do
		for _, id in ipairs(ids) do
			if assetDe(id) then return false end
		end
	end
	return true
end

-- quand au moins un son de clic est chargé : Style.son("clic") et le sonClic d'ArenaMenu se taisent dans le lobby
-- (jamais avant : si l'envoi d'un son a échoué, les anciens clics restent)
local function signalerQuandPret(aCharger)
	pcall(function() ContentProvider:PreloadAsync(aCharger) end)
	for _ = 1, 40 do
		for _, b in ipairs(banques.Clic or {}) do
			for _, v in ipairs(b.voix) do
				local ok, oui = pcall(pret, v)
				if ok and oui then
					joueur:SetAttribute("SonsBoutonsLobby", true)
					return
				end
			end
		end
		task.wait(0.5)
	end
	warn("[LOBBY] SonsBoutons : sons de clic pas chargés (IDs ?), les anciens clics restent")
end

local function preparer()
	local dossier = Instance.new("Folder")
	dossier.Name = "SonsBoutons"
	dossier.Parent = SoundService
	local sortie
	if moteurActif == "AudioPlayer" then
		local ok = pcall(function()
			-- l'API audio existe-t-elle ? (sinon : repli sur des Sound)
			Instance.new("AudioPlayer"):Destroy()
			Instance.new("Wire"):Destroy()
			sortie = Instance.new("AudioDeviceOutput")
			sortie.Name = "Sortie"
			sortie.Parent = dossier
			-- tout ce qui est créé ici est local au joueur ; Player = lui (au cas où)
			pcall(function() sortie.Player = joueur end)
		end)
		if not ok then
			if sortie then sortie:Destroy() end
			moteurActif = "Sound"
		end
	end
	local aCharger = {}
	for cat, ids in pairs(IDS) do
		banques[cat] = {}
		for _, id in ipairs(ids) do
			local asset = assetDe(id)
			if asset then
				local b = { voix = {}, i = 0 }
				for _ = 1, VOIX[cat] or 2 do
					local ok, v = pcall(function()
						if moteurActif == "AudioPlayer" then return creerVoixAudio(dossier, sortie, asset) end
						return creerVoixSound(dossier, asset)
					end)
					if ok and v then
						table.insert(b.voix, v)
						table.insert(aCharger, v)
					end
				end
				if #b.voix > 0 then table.insert(banques[cat], b) end
			end
		end
		actif[cat] = #banques[cat] > 0
	end
	if #aCharger > 0 then task.spawn(signalerQuandPret, aCharger) end
end

-- prend une voix prête qui ne joue pas (sinon la plus ancienne du tourniquet) et la joue
local function jouer(cat, variante, vitesse, gain)
	local liste = banques[cat]
	local b = liste and liste[math.clamp(variante, 1, math.max(#liste, 1))]
	if not b then return end
	local vol = VOLUME * volumeEffets() * (gain or 1)
	if vol <= 0.005 then return end
	local n = #b.voix
	local choix, repli
	for k = 1, n do
		local idx = (b.i + k - 1) % n + 1
		local v = b.voix[idx]
		local okPret, estPret = pcall(pret, v)
		if okPret and estPret then
			if not v.IsPlaying then
				choix = idx
				break
			end
			repli = repli or idx
		end
	end
	choix = choix or repli
	if not choix then return end -- pas encore chargé : on ne joue pas en retard
	b.i = choix
	local v = b.voix[choix]
	pcall(function()
		if v.IsPlaying then v:Stop() end
		v.TimePosition = 0
		v.PlaybackSpeed = vitesse or 1
		v.Volume = math.min(vol, 10)
		v:Play()
	end)
end

-- ============================================================ QUAND SONNER
local function doigt()
	local ok, oui = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Touch end)
	return ok and oui == true
end

local function manette()
	local ok, oui = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Gamepad end)
	return ok and oui == true
end

local function lire(o, prop)
	local ok, v = pcall(function() return o[prop] end)
	if ok then return v end
	return nil
end

-- visible à l'écran, cliquable, et pas un fond plein écran
local function sonnable(b)
	if not b.Parent then return false end
	if b.Name == "Voile" then return false end
	if lire(b, "Active") == false or lire(b, "Interactable") == false then return false end
	if b:GetAttribute("PasDeSon") == true or b:GetAttribute("Desactive") then return false end
	local o = b
	for _ = 1, 80 do -- remonte jusqu'au ScreenGui (arbre fini)
		if not o then return false end
		if o:IsA("LayerCollector") then
			if not o.Enabled then return false end
			break
		end
		if o:IsA("GuiObject") then
			if not o.Visible then return false end
			if o:IsA("CanvasGroup") and o.GroupTransparency >= 0.98 then return false end
		end
		o = o.Parent
	end
	local cam = workspace.CurrentCamera
	if cam then
		local vs, t = cam.ViewportSize, b.AbsoluteSize
		if t.X >= vs.X * 0.9 and t.Y >= vs.Y * 0.9 then return false end
	end
	return true
end

-- le bouton est-il vraiment sous la souris (pas caché sous un panneau ou un autre bouton) ?
local function dessus(b)
	if not playerGui then return true end
	local ok, liste = pcall(function()
		local inset = GuiService:GetGuiInset()
		local pos = UserInputService:GetMouseLocation() - inset
		return playerGui:GetGuiObjectsAtPosition(pos.X, pos.Y)
	end)
	if not ok or type(liste) ~= "table" then return true end
	for _, o in ipairs(liste) do -- du plus haut au plus bas
		if o == b or o:IsDescendantOf(b) then return true end
		if not b:IsDescendantOf(o) then
			if o:IsA("GuiButton") then return false end
			if o.Active then
				local opaque = o.BackgroundTransparency < 0.5
				if not opaque and (o:IsA("ImageLabel") or o:IsA("ImageButton")) then
					opaque = o.Image ~= "" and o.ImageTransparency < 0.5
				end
				if opaque then return false end
			end
		end
	end
	return true -- absent de la liste (ex. tourné) : on fait confiance à MouseEnter
end

local function typeDe(b)
	local force = b:GetAttribute("SonBouton")
	if force == "Clic" or force == "Onglet" or force == "Retour" then return force end
	if NOMS_RETOUR[b.Name] then return "Retour" end
	if string.sub(b.Name, 1, 6) == "Onglet" then return "Onglet" end
	local p = b.Parent
	for _ = 1, 2 do
		if not p then break end
		if p.Name == "Onglets" then return "Onglet" end
		p = p.Parent
	end
	return "Clic"
end

-- ============================================================ SURVOL ET CLIC
local function survol(b, parManette)
	if not actif.Survol or not ctx.dansLobby() then return end
	local t = os.clock()
	if t - dernier.Survol < ANTI_RAFALE or t - dernierClic < APRES_CLIC then return end
	if b:GetAttribute("SansSurvol") == true then return end
	if parManette then
		if not manette() then return end
	else
		if doigt() or t - derniereSouris > SOURIS_RECENTE then return end
	end
	if not sonnable(b) then return end
	if not parManette and not dessus(b) then return end
	dernier.Survol = t
	local gain = (t - dernierSurvol < RAPPROCHE) and RAPPROCHE_GAIN or 1
	if t - dernierSurvol > REPOS then pasIndex = 0 end
	dernierSurvol = t
	pasIndex = pasIndex % #PAS + 1
	local pas = PAS[pasIndex]
	jouer("Survol", pasIndex % 2 == 1 and 1 or #banques.Survol, 2 ^ (pas / 12), (CORRECTION[pas] or 1) * gain)
end

local function clic(b)
	if not ctx.dansLobby() then return end
	if b:GetAttribute("SansSon") == true then return end
	if not sonnable(b) then return end
	local cat = typeDe(b)
	if not actif[cat] then cat = "Clic" end
	if not actif[cat] then return end
	local t = os.clock()
	if t - dernier[cat] < ANTI_RAFALE then return end
	dernier[cat] = t
	dernierClic = t
	local variante = 1
	local n = #banques[cat]
	if n > 1 then
		if derniereVariante < 1 or derniereVariante > n then
			variante = hasard:NextInteger(1, n)
		else
			variante = hasard:NextInteger(1, n - 1)
			if variante >= derniereVariante then variante += 1 end
		end
		derniereVariante = variante
	end
	jouer(cat, variante, 1 + (hasard:NextNumber() - 0.5) * 0.01, 1)
end

-- ============================================================ BRANCHEMENT
local function brancher(o)
	if not o:IsA("GuiButton") or branches[o] then return end
	branches[o] = true
	-- (connexions coupées par Roblox quand le bouton est détruit)
	o.MouseEnter:Connect(function() survol(o, false) end)
	o.SelectionGained:Connect(function() survol(o, true) end)
	o.Activated:Connect(function() clic(o) end)
end

-- branche tous les boutons sous « racine » (et ceux qui y seront ajoutés) ; utilisable par un autre module
function M.brancher(racine)
	if typeof(racine) ~= "Instance" then return end
	for _, d in ipairs(racine:GetDescendants()) do brancher(d) end
	table.insert(connexions, racine.DescendantAdded:Connect(brancher))
end

function M.init(c)
	ctx = c
	playerGui = (ctx.gui and ctx.gui.Parent) or joueur:FindFirstChildOfClass("PlayerGui")
	if aucunId() then return end -- IDs encore à 0 : rien n'est créé, rien ne change
	local ok, err = pcall(preparer)
	if not ok then
		warn("[LOBBY] SonsBoutons : " .. tostring(err))
		return
	end
	if not (actif.Survol or actif.Clic) then return end

	table.insert(connexions, UserInputService.InputChanged:Connect(function(entree)
		if entree.UserInputType == Enum.UserInputType.MouseMovement then derniereSouris = os.clock() end
	end))
	M.brancher(ctx.gui)
	if playerGui then
		-- menu des réglages + panneau admin (LOBBY v3)
		for _, nomGui in ipairs({ "ArenaMenu", "ArenaAdminPanneau" }) do
			local g = playerGui:FindFirstChild(nomGui)
			if g then M.brancher(g) end
		end
		table.insert(connexions, playerGui.ChildAdded:Connect(function(g)
			if (g.Name == "ArenaMenu" or g.Name == "ArenaAdminPanneau") and g:IsA("ScreenGui") then M.brancher(g) end
		end))
	end
end

function M.arreter()
	for _, cn in ipairs(connexions) do cn:Disconnect() end
	table.clear(connexions)
	joueur:SetAttribute("SonsBoutonsLobby", nil)
end

return M
