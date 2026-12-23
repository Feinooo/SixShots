--[[ MESURE 05 — LA MÉMOIRE QUAND ON PRÉPARE TOUTES LES ARMES
	OÙ : Play, côté CLIENT, au lobby, sans bouger. Le refaire avec un téléphone simulé, et si possible sur un vrai petit téléphone (console
	du développeur, F9). SANS PretChargement installé (sinon il a déjà tout préparé). Durée : environ 3 minutes.
	CE QUE ÇA FAIT : montre toutes les armes (48 Sheriffs + 72 couleurs) par lots de LOT, SECONDES chacun, puis tout est retiré.
	QUOI EN CONCLURE :
	  - « fin » presque égal à « début » (c'était le cas le 23 décembre : 150 Mo avant, 147 après) : le moteur range tout seul, le fond
	    complet est sans danger, MARGE_MEMOIRE ne servira presque jamais.
	  - ça monte et ça ne redescend pas après 60 s : noter Mo / arme ; MARGE_MEMOIRE = ce qu'un petit téléphone peut perdre (150 au plus),
	    et TOUT = false sur téléphone.
	  - GARDEES : refaire avec GARDER = 6 puis 20 : la différence de « fin » = le prix des armes gardées en mémoire.
	  - « reçu » = Mo téléchargés (estimation, débit x temps) : si c'est plus de 100 Mo, mettre TOUT = false sur téléphone (forfait).
	Les étiquettes « 0 » : MemoryTrackingEnabled est à false ici ; seul le total compte. ]]
local LOT, SECONDES, GARDER = 6, 4, 0

local RS = game:GetService("ReplicatedStorage")
local Stats = game:GetService("Stats")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local suivi = false
pcall(function() suivi = Stats.MemoryTrackingEnabled end)
local function etiquette(nom)
	if not suivi then return 0 end
	local ok, m = pcall(function() return Stats:GetMemoryUsageMbForTag((Enum.DeveloperMemoryTag :: any)[nom]) end)
	return ok and m or -1
end
local function releve(nom)
	return string.format("%s : total %.0f, textures %.0f, maillages %.0f, cache %.0f, interface %.0f", nom, Stats:GetTotalMemoryUsageMb(),
		etiquette("GraphicsTexture"), etiquette("GraphicsMeshParts"), etiquette("HttpCache"), etiquette("Gui"))
end
local listes, vues = {}, {}
for _, m in ipairs(RS.ArenaModeles:GetChildren()) do
	local sa = string.sub(m.Name, 1, 8) == "Sheriff_" and m:FindFirstChildWhichIsA("SurfaceAppearance", true)
	if sa then table.insert(listes, { sa, sa.Parent }) end
end
for _, d in ipairs(RS.SkinsSA:GetChildren()) do
	local sa = d:FindFirstChild("Arme")
	if sa then table.insert(listes, { sa, listes[1][2] }) end
end
local g = Instance.new("ScreenGui")
g.Name, g.DisplayOrder = "MESURE_05", 2000000
g.Parent = pg
local l, recu, t0 = { releve("début") }, 0, os.clock()
task.spawn(function()
	while g.Parent do
		local ok, k = pcall(function() return Stats.DataReceiveKbps end)
		if ok then recu += k * 0.5 / 1024 end
		task.wait(0.5)
	end
end)
for i, x in ipairs(listes) do
	local v = Instance.new("ViewportFrame")
	v.Size, v.Position = UDim2.fromOffset(64, 64), UDim2.fromOffset(10 + ((i - 1) % LOT) * 70, 10)
	local cam = Instance.new("Camera")
	cam.CFrame = CFrame.new(0, 0, 3)
	cam.Parent, v.CurrentCamera = v, cam
	local p = x[2]:Clone()
	p:ClearAllChildren()
	p.Anchored, p.CFrame, p.Size = true, CFrame.new(), p.Size * (2 / p.Size.Magnitude)
	x[1]:Clone().Parent = p
	p.Parent = v
	v.Parent = g
	table.insert(vues, v)
	if i % LOT == 0 or i == #listes then
		task.wait(SECONDES)
		while #vues > GARDER do table.remove(vues, 1):Destroy() end
		if i % (LOT * 5) == 0 then table.insert(l, releve(i .. " armes")) end
	end
end
table.insert(l, string.format("durée %.0f s, reçu environ %.0f Mo", os.clock() - t0, recu))
table.insert(l, releve("fin"))
for _, s in ipairs({ 30, 60 }) do
	task.wait(30)
	table.insert(l, releve("fin +" .. s .. " s"))
end
g:Destroy()
local r = "MESURE 05 : " .. #listes .. " armes, lots de " .. LOT .. ", " .. GARDER .. " gardées, suivi des étiquettes " .. tostring(suivi) .. "\n" .. table.concat(l, "\n")
print(r)
return r
