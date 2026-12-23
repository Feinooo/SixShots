--[[
	SIX SHOTS — INVITATIONS D'AMIS (ModuleScript, ServerScriptService) — 2026-12-23, demande du user
	L'étape « INVITE A FRIEND » du stand FREE CRATE (C.SOUTIEN ; Economie E.etapeSoutien donne la caisse quand toutes les étapes
	sont faites, une fois par compte), avec le système OFFICIEL de Roblox : l'ami arrive par une invitation ou un lien
	d'invitation, et Player:GetJoinData().ReferredByPlayerId donne le compte de celui qui l'a invité
	(https://create.roblox.com/docs/production/promotion/referral-system). Rien à taper, rien à déclarer.

	RÈGLES
	  - l'ami doit être NOUVEAU : aucune partie finie (d.parties == 0) quand il arrive par l'invitation (d.parrain, gardé dans
	    SES données ; le premier qui l'a invité compte) ;
	  - il compte quand il a FINI sa première partie (Economie E.finMatch : présent 90 s au moins et récompensé), UNE fois par
	    compte (d.parrainRecu = son numéro de reçu, d.parrainFait = écrit) ;
	  - celui qui invite a son étape cochée où qu'il soit : tout de suite sur ce serveur, dans la seconde sur un autre
	    (MessagingService), sinon à sa prochaine visite (registre SS_Invitations_v1, clé = son UserId).
	JAMAIS DEUX FOIS, JAMAIS PERDU : le registre garde les reçus (des numéros au hasard, aucun compte d'ami) ; d.invites = nombre
	déjà compté dans SES données. Un seul ami suffit (C.INVITATIONS.MAX = 1).

	ctx.invitations.partieFinie(joueur, d) : appelé par Economie à chaque partie finie. Tests (Studio) : action Test
	« invitation » avec « amis|2 », « parrain|UserId » ou « zero ».
]]

local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local MessagingService = game:GetService("MessagingService")
local RunService = game:GetService("RunService")

local STUDIO = RunService:IsStudio()
local SUJET = "SS_Invitations"

local M = {}
local ctx, E, C
local registre = nil

local function entier(v) return math.max(0, math.floor(tonumber(v) or 0)) end

-- coche l'étape « ami » de celui qui invite quand son registre a un reçu
local function relever(joueur)
	if not registre or not ctx.chargeOk[joueur] then return end
	local ok, v = pcall(function() return registre:GetAsync(tostring(joueur.UserId)) end)
	local d = ctx.donnees[joueur]
	if not ok or type(v) ~= "table" or type(v.r) ~= "table" or not d or not ctx.chargeOk[joueur] then return end
	if #v.r <= entier(d.invites) or entier(d.invites) >= C.INVITATIONS.MAX then return end
	d.invites = math.min(#v.r, C.INVITATIONS.MAX)
	E.etapeSoutien(joueur, d, "ami")
end

-- écrit le reçu de l'ami dans le registre de celui qui l'a invité (le même reçu deux fois = une seule)
local function ecrireRecu(parrain, recu)
	if not registre then return false end
	for essai = 1, 3 do
		local ok, err = pcall(function()
			registre:UpdateAsync(tostring(parrain), function(v)
				v = type(v) == "table" and v or {}
				v.r = type(v.r) == "table" and v.r or {}
				if table.find(v.r, recu) or #v.r >= C.INVITATIONS.MAX then return nil end -- déjà là, ou son compte est fait
				table.insert(v.r, recu)
				return v, { parrain }
			end)
		end)
		if ok then return true end
		if essai == 3 then warn("[INVITATIONS] reçu pas écrit : " .. tostring(err)) end
		task.wait(2 * essai)
	end
	return false
end

local function prevenir(parrain)
	local ici = Players:GetPlayerByUserId(parrain)
	if ici then
		relever(ici)
	elseif not STUDIO then
		pcall(function() MessagingService:PublishAsync(SUJET, tostring(parrain)) end) -- raté : il l'aura à sa prochaine visite
	end
end

-- l'ami a fini une partie : si quelqu'un l'a invité et que ce n'est pas encore écrit, on l'écrit
function M.partieFinie(joueur, d)
	if not d.parrain or d.parrainFait then return end
	d.parrainRecu = d.parrainRecu or HttpService:GenerateGUID(false)
	local parrain, recu = d.parrain, d.parrainRecu
	if not ecrireRecu(parrain, recu) then return end -- (panne : réessayé à sa prochaine partie finie ou à sa prochaine visite)
	d.parrainFait = true
	ctx.sauvegarderAsync(joueur)
	prevenir(parrain)
end

-- à l'arrivée : qui l'a invité (s'il est nouveau), un reçu resté en route, et ce qu'on lui doit à lui
function M.surArrivee(joueur)
	local d = ctx.donnees[joueur]
	if not d or not ctx.chargeOk[joueur] then return end
	if not d.parrain and entier(d.parties) == 0 then
		for essai = 1, 3 do
			local ok, j = pcall(function() return joueur:GetJoinData() end)
			local id = ok and type(j) == "table" and tonumber(j.ReferredByPlayerId) or 0
			if id > 0 and id ~= joueur.UserId then
				d.parrain = id
				ctx.sauvegarderAsync(joueur)
				break
			end
			if essai < 3 then task.wait(3) end
			if not joueur.Parent then return end
		end
	elseif entier(d.parties) > 0 then
		M.partieFinie(joueur, d)
	end
	relever(joueur)
end

-- (Studio) « amis|1 » : un ami de plus a fini sa première partie ; « parrain|UserId » : ce joueur a été invité par ce
-- compte ; « zero » : tout à zéro
function M.test(joueur, d, valeur)
	if not STUDIO then return end
	local quoi, n = string.match(tostring(valeur), "^(%a+)|?(%-?%d*)$")
	if quoi == "amis" then
		for _ = 1, tonumber(n) or 1 do ecrireRecu(joueur.UserId, HttpService:GenerateGUID(false)) end
		relever(joueur)
	elseif quoi == "parrain" then
		d.parrain, d.parrainRecu, d.parrainFait = tonumber(n), nil, nil
	elseif quoi == "zero" then
		d.invites, d.parrain, d.parrainRecu, d.parrainFait = 0, nil, nil, nil
		d.soutien = {}
		pcall(function() registre:RemoveAsync(tostring(joueur.UserId)) end)
	end
end

function M.init(contexte, economie)
	ctx, E = contexte, economie
	C = require(game:GetService("ReplicatedStorage"):WaitForChild("LobbyCommun"))
	if E.enMemoire then
		registre = E.memoire()
	else
		local ok, s = pcall(function() return DataStoreService:GetDataStore(STUDIO and "SS_Invitations_STUDIO" or "SS_Invitations_v1") end)
		registre = ok and s or nil
		if not ok then warn("[INVITATIONS] registre indisponible : " .. tostring(s)) end
	end
	if STUDIO then return end
	task.spawn(function()
		for essai = 1, 5 do
			local ok = pcall(function()
				MessagingService:SubscribeAsync(SUJET, function(m)
					local j = Players:GetPlayerByUserId(tonumber(m.Data) or 0)
					if j then relever(j) end
				end)
			end)
			if ok then return end
			task.wait(5 * essai)
		end
	end)
end

return M
