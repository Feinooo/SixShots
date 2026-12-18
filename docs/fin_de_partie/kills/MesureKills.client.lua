-- MesureKills (TEMPORAIRE, mission FIN DE PARTIE / kills, 2026-12-18)
-- À installer : StarterPlayer.StarterPlayerScripts, LocalScript « MesureKills ». À RETIRER après les mesures.
-- Il n'agit sur rien : il écoute et écrit dans la Sortie (préfixe [MesureKills]).
--  * temps depuis le dernier clic (tir ou coup de couteau) : chaque son lancé dans SoundService (son du touché, son du
--    kill...), RE.Touche, RE.Finisher, RE.Kill, RE.KillFeed, attribut Scores ;
--  * images longues (> 25 ms) jusqu'à 2 s après un clic, avec les temps de rendu CPU / GPU si Roblox les donne
--    (GPU élevé = rendu : CanvasGroup, Highlight, particules ; CPU élevé = scripts / création d'objets) ;
--  * côté victime : mes PV à 0 vus ici -> mon Died local -> RE.Mort.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local Stats = game:GetService("Stats")

local joueur = Players.LocalPlayer
local clic = nil -- os.clock() du dernier clic
local pvZero = nil -- os.clock() où MES PV sont passés à 0 (victime)

local function ecrire(quoi)
	local t = os.clock()
	local depuis = clic and string.format("%+5d ms apres le clic", math.floor((t - clic) * 1000 + 0.5)) or "(pas de clic)"
	print(string.format("[MesureKills] %-40s %s   ping %d ms", quoi, depuis, math.floor(joueur:GetNetworkPing() * 1000 + 0.5)))
end
local function recent()
	return clic ~= nil and os.clock() - clic < 2
end

UserInputService.InputBegan:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
		or input.KeyCode == Enum.KeyCode.ButtonR2 then
		clic = os.clock()
	end
end)

-- sons lancés (jouerSon de ClientJeu copie ses sons dans SoundService)
SoundService.ChildAdded:Connect(function(o)
	if o:IsA("Sound") and o.Name ~= "ArenaModeleSon" and recent() then
		local id = string.match(tostring(o.SoundId), "%d+$")
		ecrire("son " .. (id or "?"))
	end
end)

-- messages du serveur
task.spawn(function()
	local dossier = ReplicatedStorage:WaitForChild("ArenaRemotes", 30)
	if not dossier then return end
	for _, nom in ipairs({ "Touche", "Finisher", "Kill", "KillFeed", "Mort" }) do
		local r = dossier:WaitForChild(nom, 10)
		if r then
			r.OnClientEvent:Connect(function(a, b)
				if nom == "Mort" then
					local depuis = pvZero and string.format("%+d ms apres mes PV a 0", math.floor((os.clock() - pvZero) * 1000 + 0.5)) or "?"
					print("[MesureKills] VICTIME : RE.Mort " .. depuis)
					return
				end
				if not recent() then return end -- kills des autres : pas pour nous
				ecrire("RE." .. nom .. " " .. tostring(a) .. " " .. tostring(b))
			end)
		end
	end
end)
ReplicatedStorage:GetAttributeChangedSignal("Scores"):Connect(function()
	if recent() then ecrire("attribut Scores") end
end)

-- côté victime
local function suivrePerso(perso)
	local hum = perso:WaitForChild("Humanoid", 10)
	if not hum then return end
	pvZero = nil
	hum.HealthChanged:Connect(function(pv)
		if pv <= 0 and not pvZero then
			pvZero = os.clock()
			print("[MesureKills] VICTIME : mes PV a 0")
		end
	end)
	hum.Died:Connect(function()
		local depuis = pvZero and string.format("%+d ms apres mes PV a 0", math.floor((os.clock() - pvZero) * 1000 + 0.5)) or "?"
		print("[MesureKills] VICTIME : Died local " .. depuis)
	end)
end
if joueur.Character then task.spawn(suivrePerso, joueur.Character) end
joueur.CharacterAdded:Connect(suivrePerso)

-- images longues autour des kills
local function lireStat(nom)
	local ok, v = pcall(function() return Stats[nom] end)
	return ok and type(v) == "number" and v or nil
end
RunService.Heartbeat:Connect(function(dt)
	if dt > 0.025 and recent() then
		local cpu, gpu = lireStat("RenderCPUFrameTime"), lireStat("RenderGPUFrameTime")
		local extra = (cpu and gpu) and string.format(" (rendu CPU %.3f / GPU %.3f)", cpu, gpu) or ""
		ecrire(string.format("IMAGE LONGUE %.1f ms%s", dt * 1000, extra))
	end
end)

print("[MesureKills] pret (temporaire : a retirer apres les mesures)")
