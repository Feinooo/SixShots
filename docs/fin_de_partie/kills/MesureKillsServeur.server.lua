-- MesureKillsServeur (TEMPORAIRE, mission FIN DE PARTIE / kills, 2026-12-18)
-- À installer : ServerScriptService, Script « MesureKillsServeur ». À RETIRER après les mesures.
-- Il n'agit sur rien : il écoute et écrit dans la Sortie (préfixe [MesureKillsServeur]).
--  * pour chaque Humanoid (joueurs ET bots) : temps entre « PV à 0 » et Humanoid.Died SUR LE SERVEUR. Avant le patch,
--    c'est Died qui lançait surMort (finisher, Eliminated, pièces, fil des kills) : ce temps s'ajoutait au retour du
--    kill. Attendu : bot ~0-17 ms ; joueur ~ son ping (+ ses images), davantage s'il rame.
--  * images serveur longues (> 25 ms) ; toutes les 10 s : nombre d'images, moyenne et pire image.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local suivis = setmetatable({}, { __mode = "k" })
local function suivre(hum)
	if suivis[hum] then return end
	suivis[hum] = true
	local t0 = nil
	hum.HealthChanged:Connect(function(pv)
		if pv <= 0 then
			if not t0 then t0 = os.clock() end
		else
			t0 = nil
		end
	end)
	hum.Died:Connect(function()
		local perso = hum.Parent
		local pj = perso and Players:GetPlayerFromCharacter(perso)
		local qui = pj and string.format("joueur, ping %d ms", math.floor(pj:GetNetworkPing() * 1000 + 0.5)) or "bot"
		local ecart = t0 and string.format("%d ms", math.floor((os.clock() - t0) * 1000 + 0.5)) or "?"
		print(string.format("[MesureKillsServeur] %s (%s) : PV a 0 -> Died = %s", perso and perso.Name or "?", qui, ecart))
	end)
end
for _, d in ipairs(workspace:GetDescendants()) do
	if d:IsA("Humanoid") then suivre(d) end
end
workspace.DescendantAdded:Connect(function(d)
	if d:IsA("Humanoid") then suivre(d) end
end)

local somme, n, pire = 0, 0, 0
RunService.Heartbeat:Connect(function(dt)
	somme += dt
	n += 1
	if dt > pire then pire = dt end
	if dt > 0.025 then print(string.format("[MesureKillsServeur] image serveur longue %.1f ms", dt * 1000)) end
	if somme >= 10 then
		print(string.format("[MesureKillsServeur] 10 s : %d images, moyenne %.1f ms, pire %.1f ms", n, somme / n * 1000, pire * 1000))
		somme, n, pire = 0, 0, 0
	end
end)

print("[MesureKillsServeur] pret (temporaire : a retirer apres les mesures)")
