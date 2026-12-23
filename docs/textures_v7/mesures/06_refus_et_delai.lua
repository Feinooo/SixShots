--[[ MESURE 06 — UN PAQUET REFUSÉ EST-IL UNE ARME BLANCHE, EN RETARD, OU SANS EFFET ?
	OÙ : Play, côté CLIENT, dès l'arrivée au lobby. Filmer (ou captures à 1, 2, 4, 8, 15 et 30 s). Durée : 32 s.
	AVANT : lancer la mesure 01 et coller sa ligne PAQUETS ici ; mettre dans SKINS 6 skins dont le paquet est REFUSÉ dans la Sortie et 6
	dont il ne l'est pas (la mesure 01 donne les noms). Pas ceux qu'on vient de voir sur les étagères de la boutique 3D.
	CE QUE ÇA FAIT : les 12 skins en même temps, pièce ROSE VIF dessous (rose = pas de texture) ; sous chacun, l'état de son paquet et le
	nombre de refus lus dans la Sortie, avec leur heure.
	QUOI EN CONCLURE (vidéo + texte renvoyé) :
	  - « refusé » mais la texture se voit aussi vite que les autres : le refus est du bruit (Roblox prend une autre version de la texture).
	    Dans PretChargement : CROIRE_REFUS = false, SECOURS_IMAGE = false.
	  - « refusé » et la texture arrive, mais plus tard : noter l'écart ; c'est lui, le « retard ». La file réessaie déjà (3, 8, 20 s...).
	  - « refusé » et toujours rose à 30 s : ces paquets sont cassés. Les refaire en Edit (mesure 07) ; en attendant, SECOURS_IMAGE = true.
	  - Refaire l'essai dans le VRAI client Roblox (jeu publié, console F9) : si les refus n'y sont pas, ils ne concernent que Studio. ]]
local PAQUETS = {} -- la ligne PAQUETS de la mesure 01
local SKINS = { "Astral_Jupiter", "Astral_Lunar", "Kraken_Coral", "Kraken_Pearl", "Nova_Retro", "Nova_Rocket",
	"Titan_BigRig", "Titan_Rescue", "Plasma_Voltage", "Plasma_Reactor", "Seraph_Fallen", "Seraph_Cameo" }

local RS = game:GetService("ReplicatedStorage")
local CP = game:GetService("ContentProvider")
local g = Instance.new("ScreenGui")
g.Name, g.DisplayOrder = "MESURE_06", 2000000
local fond = Instance.new("Frame")
fond.Size, fond.BackgroundColor3 = UDim2.fromScale(1, 1), Color3.fromRGB(40, 60, 110)
fond.Parent = g
local function etiquette(x, y, w, h)
	local t = Instance.new("TextLabel")
	t.Position, t.Size, t.BackgroundTransparency = UDim2.fromScale(x, y), UDim2.fromScale(w, h), 1
	t.TextScaled, t.TextColor3, t.Font = true, Color3.new(1, 1, 1), Enum.Font.GothamBold
	t.Parent = fond
	return t
end
local parPaquet, cases, autres, t0 = {}, {}, {}, os.clock()
-- les refus, lus dans la Sortie
local conn = game:GetService("LogService").MessageOut:Connect(function(msg)
	local id = string.match(msg, "rbxassetid://(%d+)") or string.match(msg, "[Ii]d=(%d+)")
	if not id or not (string.find(msg, "failed", 1, true) or string.find(msg, "representation", 1, true)) then return end
	local c = parPaquet[id]
	if c then table.insert(c.refus, os.clock() - t0) else autres[id] = (autres[id] or 0) + 1 end
end)
local forme = RS.ArenaModeles:FindFirstChildWhichIsA("SurfaceAppearance", true).Parent
g.Parent = game:GetService("Players").LocalPlayer.PlayerGui
for i, id in ipairs(SKINS) do
	local d = RS.SkinsSA:FindFirstChild(id)
	local sa = d and d:FindFirstChild("Arme")
	if not sa then -- (un skin de base)
		local m = RS.ArenaModeles:FindFirstChild("Sheriff_" .. id)
		sa = m and m:FindFirstChildWhichIsA("SurfaceAppearance", true)
	end
	if sa then
		local x, y = ((i - 1) % 6) / 6, 0.12 + math.floor((i - 1) / 6) * 0.44
		local v = Instance.new("ViewportFrame")
		v.Position, v.Size, v.BackgroundTransparency = UDim2.fromScale(x, y), UDim2.fromScale(1 / 6, 0.32), 1
		local cam = Instance.new("Camera")
		cam.CFrame = CFrame.new(0, 0, 3)
		cam.Parent, v.CurrentCamera = v, cam
		local p = forme:Clone()
		p:ClearAllChildren()
		p.Anchored, p.CFrame, p.Color, p.Size = true, CFrame.new(), Color3.new(1, 0, 1), p.Size * (2 / p.Size.Magnitude)
		sa:Clone().Parent = p
		p.Parent = v
		v.Parent = fond
		local paquet = sa:GetAttribute("Paquet") or PAQUETS[id]
		local c = { id = id, paquet = paquet and string.match(tostring(paquet), "%d+"), refus = {}, etats = {}, t = etiquette(x, y + 0.33, 1 / 6, 0.09) }
		if c.paquet then parPaquet[c.paquet] = c end
		table.insert(cases, c)
	end
end
local chrono = etiquette(0.35, 0.01, 0.3, 0.1)
while os.clock() - t0 < 32 do
	local t = os.clock() - t0
	chrono.Text = string.format("%.1f s", t)
	for _, c in ipairs(cases) do
		if c.paquet then
			local e = CP:GetAssetFetchStatus("rbxassetid://" .. c.paquet).Name
			if e ~= c.etat then
				c.etat = e
				table.insert(c.etats, string.format("%.1f %s", t, e))
			end
		end
		c.t.Text = c.id .. "\n" .. (c.etat or "paquet inconnu") .. (#c.refus > 0 and "  REFUS x" .. #c.refus or "")
	end
	task.wait()
end
conn:Disconnect()
g:Destroy()
local l = {}
for _, c in ipairs(cases) do
	local r = {}
	for _, t in ipairs(c.refus) do table.insert(r, string.format("%.1f", t)) end
	table.insert(l, string.format("%s (%s) : états %s ; refus à %s", c.id, tostring(c.paquet), table.concat(c.etats, ", "), #r > 0 and table.concat(r, ", ") or "aucun"))
end
local n = 0
for id, x in pairs(autres) do n += 1 if n <= 10 then table.insert(l, "autre refus : " .. id .. " x" .. x) end end
local r = "MESURE 06\n" .. table.concat(l, "\n")
print(r)
return r
