--[[ MESURE 04 — QUE VOIT-ON TANT QUE LA TEXTURE N'EST PAS LÀ ?
	OÙ : Play, côté CLIENT, avec un skin jamais montré sur ce PC (voir la remarque de la mesure 03). Filmer les 6 premières secondes.
	CE QUE ÇA FAIT : la même texture sur 5 pièces, un cas par colonne. Un changement d'AlphaMode en jeu ne sert QU'À cet essai.
	QUOI EN CONCLURE (regarder les 1 à 3 premières secondes) :
	  A blanche + Opaque : le cas des skins de base aujourd'hui. Blanche = c'est bien la cause des « armes blanches ».
	  B teintée + Opaque : teintée = la teinte du serveur suffit, PAS BESOIN de convertir les textures en Overlay. Blanche = il faut Overlay.
	  C teintée + Overlay : doit être teintée (constaté le 23 décembre sur les 72 couleurs).
	  D blanche + Overlay : pour comparer.
	  E teintée + Opaque + image simple (TextureID) dessous : si on voit déjà le VRAI dessin de l'arme, c'est la meilleure solution
	    possible (l'image simple, elle, se précharge avec PreloadAsync) : me le dire, je l'ajoute.
	  Si B, C ou D restent sans texture après 10 s alors que A l'a : changer AlphaMode en jeu casse le paquet (à ne jamais faire). ]]
local SKIN = "Obsidian_Geode" -- (dossier de SkinsSA ; ou un skin de base, avec BASE = true)
local BASE = false

local RS = game:GetService("ReplicatedStorage")
local CP = game:GetService("ContentProvider")
local source
if BASE then
	source = RS.ArenaModeles["Sheriff_" .. SKIN]:FindFirstChildWhichIsA("SurfaceAppearance", true)
else
	source = RS.SkinsSA[SKIN].Arme
end
local forme = RS.ArenaModeles:FindFirstChildWhichIsA("SurfaceAppearance", true).Parent
local okU, image = pcall(function() return source.ColorMapContent.Uri end)
local g = Instance.new("ScreenGui")
g.Name, g.DisplayOrder = "MESURE_04", 2000000
local fond = Instance.new("Frame")
fond.Size, fond.BackgroundColor3 = UDim2.fromScale(1, 1), Color3.fromRGB(40, 60, 110)
fond.Parent = g
g.Parent = game:GetService("Players").LocalPlayer.PlayerGui
if okU and image then
	local d = Instance.new("Decal")
	d.Texture = image
	CP:PreloadAsync({ d }) -- (cas E : l'image simple est prête avant de commencer)
end
local TEINTE, BLANC = Color3.fromRGB(150, 60, 160), Color3.new(1, 1, 1)
local CAS = { { "A blanche Opaque", BLANC, "Opaque" }, { "B teintée Opaque", TEINTE, "Opaque" }, { "C teintée Overlay", TEINTE, "Overlay" },
	{ "D blanche Overlay", BLANC, "Overlay" }, { "E teintée + image", TEINTE, "Opaque", true } }
for i, c in ipairs(CAS) do
	local v = Instance.new("ViewportFrame")
	v.Size, v.Position, v.BackgroundTransparency = UDim2.fromScale(0.19, 0.5), UDim2.fromScale(0.005 + (i - 1) * 0.2, 0.3), 1
	local cam = Instance.new("Camera")
	cam.CFrame = CFrame.new(0, 0, 3)
	cam.Parent, v.CurrentCamera = v, cam
	local p = forme:Clone()
	p:ClearAllChildren()
	p.Anchored, p.CFrame, p.Color, p.Size = true, CFrame.new(), c[2], p.Size * (2 / p.Size.Magnitude)
	if c[4] and okU then p.TextureID = image end
	local sa = source:Clone()
	if sa.AlphaMode.Name ~= c[3] then sa.AlphaMode = (Enum.AlphaMode :: any)[c[3]] end
	sa.Parent = p
	p.Parent = v
	v.Parent = fond
	local t = Instance.new("TextLabel")
	t.Size, t.Position, t.BackgroundTransparency = UDim2.fromScale(0.19, 0.06), UDim2.fromScale(0.005 + (i - 1) * 0.2, 0.82), 1
	t.Text, t.TextScaled, t.TextColor3 = c[1], true, BLANC
	t.Parent = fond
end
local chrono = Instance.new("TextLabel")
chrono.Size, chrono.Position, chrono.BackgroundTransparency = UDim2.fromScale(0.3, 0.12), UDim2.fromScale(0.35, 0.05), 1
chrono.TextScaled, chrono.TextColor3 = true, BLANC
chrono.Parent = fond
local t0 = os.clock()
while os.clock() - t0 < 15 do
	chrono.Text = string.format("%.1f s", os.clock() - t0)
	task.wait()
end
g:Destroy()
return "MESURE 04 : " .. SKIN .. " montré 15 s (mode d'origine " .. source.AlphaMode.Name .. ", image simple " .. tostring(image) .. "). Lire la vidéo."
