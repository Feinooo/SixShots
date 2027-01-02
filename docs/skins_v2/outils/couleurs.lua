-- SKINS V2 (2027-01-02) : pose les textures des couleurs à 10 Robux dans ReplicatedStorage.SkinsSA.<id>.
-- En Edit (MCP execute_luau) : coller ce fichier, puis return _G.POSER_V2({ { id, { couleur, metal?, rugosite?, emissif? } }, ... })
-- La liste vient de docs/skins_v2/couleurs/textures.json (docs/skins_v2/outils/liste_couleurs.py l'écrit).
-- Un couteau (« K_ ») : « Lame » et des attributs « K_<pièce> » ; un Sheriff : « Arme » et des attributs « <pièce> ». L'attribut = la couleur
-- moyenne de la pièce, ce qu'on voit le temps que la texture arrive. Ce qui n'est pas dans la liste reste celui du skin de base.
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local formesDe = {}
local function pieces(modele)
	if formesDe[modele] then return formesDe[modele] end
	local r = {}
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("MeshPart") and p:FindFirstChildOfClass("SurfaceAppearance") then
			local m = AS:CreateEditableMeshAsync(p.MeshContent)
			local l = {}
			for i, f in ipairs(m:GetFaces()) do
				local v, u = m:GetFaceVertices(f), m:GetFaceUVs(f)
				local a = m:GetPosition(v[1])
				local c = (m:GetUV(u[1]) + m:GetUV(u[2]) + m:GetUV(u[3])) / 3
				table.insert(l, c.X % 1)
				table.insert(l, c.Y % 1)
				table.insert(l, (m:GetPosition(v[2]) - a):Cross(m:GetPosition(v[3]) - a).Magnitude)
				if i % 1500 == 0 then task.wait() end
			end
			m:Destroy()
			table.insert(r, { p.Name, l })
		end
	end
	formesDe[modele] = r
	return r
end
local function moyennes(formes, uri)
	local img = AS:CreateEditableImageAsync(Content.fromUri(uri))
	local w, h = img.Size.X, img.Size.Y
	local buf = img:ReadPixelsBuffer(Vector2.zero, img.Size)
	img:Destroy()
	local r = {}
	for _, x in ipairs(formes) do
		local l, R, G, B, A = x[2], 0, 0, 0, 0
		for i = 1, #l, 3 do
			local o = (math.min(math.floor(l[i + 1] * h), h - 1) * w + math.min(math.floor(l[i] * w), w - 1)) * 4
			local a = l[i + 2]
			R, G, B, A = R + buffer.readu8(buf, o) * a, G + buffer.readu8(buf, o + 1) * a, B + buffer.readu8(buf, o + 2) * a, A + a
		end
		if A > 0 then r[x[1]] = Color3.fromRGB(math.floor(R / A), math.floor(G / A), math.floor(B / A)) end
	end
	return r
end
_G.POSER_V2 = function(liste)
	local bilan = {}
	for _, e in ipairs(liste) do
		local id, t = e[1], e[2]
		local k = string.sub(id, 1, 2) == "K_"
		local base = string.match(k and string.sub(id, 3) or id, "^(.-)_")
		local modele = RS:FindFirstChild((k and "KnifeMesh_" or "SheriffMesh_") .. base)
		local src = modele and modele:FindFirstChildWhichIsA("SurfaceAppearance", true)
		if not src then bilan[id] = "modèle absent" continue end
		local formes = pieces(modele)
		local dos = Instance.new("Folder")
		dos.Name = id
		local sa = src:Clone()
		sa.Name = k and "Lame" or "Arme"
		sa.ColorMap = "rbxassetid://" .. t.couleur
		if t.metal then sa.MetalnessMap = "rbxassetid://" .. t.metal end
		if t.rugosite then sa.RoughnessMap = "rbxassetid://" .. t.rugosite end
		if t.emissif then sa.EmissiveMaskContent = Content.fromUri("rbxassetid://" .. t.emissif) end
		sa.Parent = dos
		local n = 0
		for nom, teinte in pairs(moyennes(formes, "rbxassetid://" .. t.couleur)) do
			dos:SetAttribute((k and "K_" or "") .. nom, teinte)
			n += 1
		end
		local vieux = RS.SkinsSA:FindFirstChild(id)
		if vieux then vieux:Destroy() end
		dos.Parent = RS.SkinsSA
		bilan[id] = n .. "/" .. #formes .. " pièces"
		task.wait(1.5) -- (trop de textures d'un coup : Roblox répond 429)
	end
	return bilan
end
return "prêt"
