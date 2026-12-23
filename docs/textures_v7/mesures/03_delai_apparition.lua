--[[ MESURE 03 — EN COMBIEN DE TEMPS UN SKIN JAMAIS VU APPARAÎT-IL, ET UNE PETITE VUE SUFFIT-ELLE ?
	OÙ : Play, côté CLIENT, juste après l'arrivée au lobby et LOIN de la boutique 3D (ses étagères montrent des couleurs). Filmer l'écran
	(ou une capture par seconde) : le chrono est écrit en gros. Durée : 25 s.
	ATTENTION : Studio garde les textures sur le disque d'un Play à l'autre. Un vrai « jamais vu » = des skins pas encore montrés sur ce
	PC, ou un téléphone où le jeu n'a jamais été lancé. Changer la liste SKINS à chaque essai.
	CE QUE ÇA FAIT : 3 skins différents dans une vue de 4, 64 et 256 px ; 10 s plus tard, chacun est montré en grand à côté.
	QUOI EN CONCLURE :
	  - à 10 s, les 3 grandes images ont leur texture TOUT DE SUITE : la vue de 4 px suffit pour préparer (COTE_ECRAN peut descendre à 4).
	  - celle de 4 px arrive floue ou en retard, pas celle de 64 : garder COTE_ECRAN = 64 et monter COTE_FOND.
	  - « état » passe à Success au moment où la texture se voit : le signal est fiable, PretChargement s'en sert (attribut Paquet).
	  - « file » (RequestQueueSize) monte puis retombe à 0 quand la texture arrive : CALME marche même sans l'attribut. Si elle ne bouge
	    pas, régler VUE_MIN sur le délai vu à l'écran.
	  - même essai avec DOUBLE = 8 : si 8 à la fois arrivent aussi vite que 1, LOT_ECRAN = 8 est bon ; sinon baisser. ]]
local SKINS = { "Kraken_Abyss", "Titan_Mecha", "Seraph_Eden" } -- (des dossiers de ReplicatedStorage.SkinsSA)
local DOUBLE = 1 -- nombre de copies de la première ligne, avec d'autres couleurs (essai de débit)
local PAQUETS = {} -- (facultatif) la ligne PAQUETS de la mesure 01

local RS = game:GetService("ReplicatedStorage")
local CP = game:GetService("ContentProvider")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local g = Instance.new("ScreenGui")
g.Name, g.DisplayOrder = "MESURE_03", 2000000
g.Parent = pg
local fond = Instance.new("Frame")
fond.Size, fond.BackgroundColor3 = UDim2.fromScale(1, 1), Color3.fromRGB(70, 90, 130)
fond.Parent = g
local function texte(pos, t, taille)
	local x = Instance.new("TextLabel")
	x.Position, x.Size, x.BackgroundTransparency = pos, UDim2.fromOffset(420, 30), 1
	x.Text, x.TextSize, x.Font, x.TextColor3 = t, taille or 18, Enum.Font.GothamBold, Color3.new(1, 1, 1)
	x.TextXAlignment = Enum.TextXAlignment.Left
	x.Parent = fond
	return x
end
local forme = RS.ArenaModeles:FindFirstChildWhichIsA("SurfaceAppearance", true).Parent
local function vue(id, cote, pos)
	local sa = RS.SkinsSA:FindFirstChild(id) and RS.SkinsSA[id]:FindFirstChild("Arme")
	if not sa then return nil end
	local v = Instance.new("ViewportFrame")
	v.Size, v.Position, v.BackgroundTransparency = UDim2.fromOffset(cote, cote), pos, 1
	local cam = Instance.new("Camera")
	cam.CFrame = CFrame.new(0, 0, 3)
	cam.Parent, v.CurrentCamera = v, cam
	local p = forme:Clone()
	p:ClearAllChildren()
	p.Anchored, p.CFrame, p.Color, p.Size = true, CFrame.new(), Color3.new(1, 0, 1), p.Size * (2 / p.Size.Magnitude) -- (rose vif = pas de texture)
	sa:Clone().Parent = p
	p.Parent = v
	v.Parent = fond
	return v
end
local chrono = texte(UDim2.fromOffset(30, 20), "", 40)
local COTES, t0, l, suivis = { 4, 64, 256 }, os.clock(), {}, {}
for i, id in ipairs(SKINS) do
	local y = 90 + (i - 1) * 200
	texte(UDim2.fromOffset(30, y), id .. " préparé en " .. COTES[(i - 1) % 3 + 1] .. " px")
	vue(id, COTES[(i - 1) % 3 + 1], UDim2.fromOffset(30, y + 34))
	table.insert(suivis, { id = id, paquet = PAQUETS[id] and "rbxassetid://" .. PAQUETS[id] or nil })
end
if DOUBLE > 1 then
	local n = 0
	for _, d in ipairs(RS.SkinsSA:GetChildren()) do
		if n < DOUBLE and not table.find(SKINS, d.Name) then n += 1 vue(d.Name, 64, UDim2.fromOffset(700 + (n % 6) * 70, 20 + math.floor(n / 6) * 70)) end
	end
end
local file, grands = "", false
while os.clock() - t0 < 16 do
	local t = os.clock() - t0
	chrono.Text = string.format("%.1f s   file %d", t, CP.RequestQueueSize)
	local f = tostring(CP.RequestQueueSize)
	if f ~= file then
		file = f
		if #l < 60 then table.insert(l, string.format("%.2f file %s", t, f)) end
	end
	for _, s in ipairs(suivis) do
		if s.paquet then
			local e = CP:GetAssetFetchStatus(s.paquet).Name
			if e ~= s.etat then
				s.etat = e
				table.insert(l, string.format("%.2f %s état %s", t, s.id, e))
			end
		end
	end
	if t >= 10 and not grands then
		grands = true
		for i, id in ipairs(SKINS) do vue(id, 190, UDim2.fromOffset(420, 90 + (i - 1) * 200)) end
	end
	task.wait()
end
g:Destroy()
local r = "MESURE 03 : " .. table.concat(SKINS, ", ") .. "\n" .. table.concat(l, " | ")
print(r)
return r
