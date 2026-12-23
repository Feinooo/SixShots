--[[
	SIX SHOTS — INVITATIONS D'AMIS (ModuleScript, ServerScriptService) — 2026-12-23, demande du user
	Une OUTLAW CRATE par ami invité (C.INVITATIONS : 5 au plus), avec le système OFFICIEL de Roblox : l'ami arrive par une
	invitation ou un lien d'invitation, et Player:GetJoinData().ReferredByPlayerId donne le compte de celui qui l'a invité
	(https://create.roblox.com/docs/production/promotion/referral-system). Rien à taper, rien à déclarer.

	RÈGLES
	  - l'ami doit être NOUVEAU : aucune partie finie (d.parties == 0) quand il arrive par l'invitation (d.parrain, gardé dans
	    SES données ; le premier qui l'a invité compte) ;
	  - il compte quand il a FINI sa première partie (Economie E.finMatch : présent 90 s au moins et récompensé), UNE fois par
	    compte (d.parrainRecu = son numéro de reçu, d.parrainFait = écrit) ;
	  - celui qui invite reçoit ses caisses où qu'il soit : tout de suite sur ce serveur, dans la seconde sur un autre
	    (MessagingService), sinon à sa prochaine visite (registre SS_Invitations_v1, clé = son UserId).
	JAMAIS DEUX FOIS, JAMAIS PERDU : le registre garde les reçus (des numéros au hasard, aucun compte d'ami) ; d.invites = nombre
	déjà donné dans SES données. On donne la différence, d'un seul bloc (aucune attente entre le calcul et le don).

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

-- donne à celui qui invite ce que son registre lui doit encore
local function relever(joueur)
	if not registre or not ctx.chargeOk[joueur] then return end
	local ok, v = pcall(function() return registre:GetAsync(tostring(joueur.UserId)) end)
	local d = ctx.donnees[joueur]
	if not ok or type(v) ~= "table" or type(v.r) ~= "table" or not d or not ctx.chargeOk[joueur] then return end
	local I = C.INVITATIONS
	local du = math.min(#v.r, I.MAX) - entier(d.invites)
	if du <= 0 then return end
	d.invites = entier(d.invites) + du
	d.caisses[I.CAISSE] = (d.caisses[I.CAISSE] or 0) + du
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	if joueur.Parent then ctx.evt:FireClient(joueur, { t = "ami", n = du, total = d.invites }) end
end

-- écrit le reçu de l'ami dans le registre de celui qui l'a invité (le même reçu deux fois = une seule)
local function ecrireRecu(parrain, recu)
	if not registre then return false end
	for essai = 1, 3 do
		local ok, err = pcall(function()
			registre:UpdateAsync(tostring(parrain), function(v)
				v = type(v) == "table" and v or {}
				v.r = type(v.r) == "table" and v.r or {}
				if table.find(v.r, recu) or #v.r >= C.INVITATIONS.MAX then return nil end -- déjà là, ou les 5 sont faits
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

-- (Studio) « amis|2 » : deux amis de plus ont fini leur première partie ; « parrain|UserId » : ce joueur a été invité par ce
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
