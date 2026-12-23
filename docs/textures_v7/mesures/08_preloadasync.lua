--[[ MESURE 08 — CE QUE PreloadAsync FAIT VRAIMENT : SurfaceAppearance / arme entière / image simple
	OÙ : Play, côté CLIENT, au lobby, avec 3 skins jamais montrés sur ce PC. Durée : 25 s. Regarder l'écran à la fin.
	QUOI EN CONCLURE :
	  - ligne « SA » : 0 réponse et 0,0 s = la documentation dit vrai, PreloadAsync ne fait rien pour elles (attendu).
	  - ligne « arme » : les réponses sont ses maillages : utile, c'est ce que PretChargement fait en plus des vues.
	  - ligne « image » : 1 réponse Success ; « mémoire » presque pareille : l'image est sur le DISQUE, pas gardée en mémoire.
	  - à l'écran, les 3 skins apparaissent en même temps (rose, puis texture) : le PreloadAsync n'a rien avancé. Si celui « SA » ou
	    « image » arrive avant les autres, Roblox a changé : me le dire, tout peut devenir plus simple. ]]
local SKINS = { "Requiem_Vampire", "Requiem_Boneyard", "Requiem_Candlelit" }

local RS = game:GetService("ReplicatedStorage")
local CP = game:GetService("ContentProvider")
local Stats = game:GetService("Stats")
local l = {}
local function essai(nom, liste)
	local n, etats, m0, t0 = 0, {}, Stats:GetTotalMemoryUsageMb(), os.clock()
	CP:PreloadAsync(liste, function(_, s)
		n += 1
		etats[s.Name] = (etats[s.Name] or 0) + 1
	end)
	local e = {}
	for k, v in pairs(etats) do table.insert(e, k .. " " .. v) end
	table.insert(l, string.format("%s : %.2f s, %d réponses (%s), mémoire %+.1f Mo", nom, os.clock() - t0, n, table.concat(e, ", "), Stats:GetTotalMemoryUsageMb() - m0))
end
local sa1, sa3 = RS.SkinsSA[SKINS[1]].Arme, RS.SkinsSA[SKINS[3]].Arme
essai("SA " .. SKINS[1], { sa1 })
essai("arme Sheriff_Requiem", { RS.ArenaModeles.Sheriff_Requiem })
local image = Instance.new("Decal")
local ok, uri = pcall(function() return sa3.ColorMapContent.Uri end)
image.Texture = ok and uri or ""
essai("image de " .. SKINS[3], { image })
-- et maintenant les trois textures à l'écran : la 2e n'a eu aucun préchargement
local g = Instance.new("ScreenGui")
g.Name, g.DisplayOrder = "MESURE_08", 2000000
g.Parent = game:GetService("Players").LocalPlayer.PlayerGui
local forme = RS.ArenaModeles.Sheriff_Requiem:FindFirstChildWhichIsA("SurfaceAppearance", true).Parent
for i, id in ipairs(SKINS) do
	local v = Instance.new("ViewportFrame")
	v.Position, v.Size, v.BackgroundColor3 = UDim2.fromScale((i - 1) / 3, 0.2), UDim2.fromScale(1 / 3, 0.6), Color3.fromRGB(40, 60, 110)
	local cam = Instance.new("Camera")
	cam.CFrame = CFrame.new(0, 0, 3)
	cam.Parent, v.CurrentCamera = v, cam
	local p = forme:Clone()
	p:ClearAllChildren()
	p.Anchored, p.CFrame, p.Color, p.Size = true, CFrame.new(), Color3.new(1, 0, 1), p.Size * (2 / p.Size.Magnitude)
	RS.SkinsSA[id].Arme:Clone().Parent = p
	p.Parent = v
	v.Parent = g
end
task.wait(15)
g:Destroy()
local r = "MESURE 08\n" .. table.concat(l, "\n")
print(r)
return r
