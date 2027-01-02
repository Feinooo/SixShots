-- SKINS V2 : pose une arme dans ReplicatedStorage (Edit, par execute_luau).
--   _G.poserArme("Knife", "Andromeda", idModele, { couleur, metal, rugosite, normale, emissif? }, { force = 1, teinte = Color3, source = "..." , unis = {...} })
-- genre « Knife » : KnifeMesh_<Id>, à la taille et à la place de KnifeMesh_Switchback ; « Sheriff » : SheriffMesh_<Id>, comme SheriffMesh_Mosquito.
-- Les repères Prise, Bout et Haut tombent au même endroit que ceux de la référence : même arme en main que les autres.
-- Les textures sont posées une pièce à la fois (trop d'un coup : Roblox répond 429).
local RS = game:GetService("ReplicatedStorage")
local function pieces(racine)
	local t = {}
	for _, p in ipairs(racine:GetDescendants()) do
		if p:IsA("BasePart") then
			assert(not t[p.Name], "nom en double : " .. p.Name)
			t[p.Name] = p
		end
	end
	return t
end
local function repere(prise, bout, haut)
	local y = (haut - prise).Unit
	local z = -(bout - prise)
	z = (z - y * z:Dot(y)).Unit
	return CFrame.fromMatrix(prise, y:Cross(z), y, z)
end
function _G.poserArme(genre, id, modeleId, cartes, o)
	o = o or {}
	local ref = pieces(RS[genre == "Knife" and "KnifeMesh_Switchback" or "SheriffMesh_Mosquito"])
	local imp = game:GetObjects("rbxassetid://" .. modeleId)[1]
	local P = pieces(imp)
	local a, b, h = P.Marqueur_Prise.Position, P.Marqueur_Bout.Position, P.Marqueur_Haut.Position
	local A, B, H = ref.Marqueur_Prise.Position, ref.Marqueur_Bout.Position, ref.Marqueur_Haut.Position
	local k = (B - A).Magnitude / (b - a).Magnitude
	local ri, ro = repere(a, b, h), repere(A, B, H)
	local nom = (genre == "Knife" and "KnifeMesh_" or "SheriffMesh_") .. id
	local neuf = Instance.new("Model")
	neuf.Name = nom
	neuf:SetAttribute("CouleursFixes", true)
	neuf:SetAttribute("SourceBlender", o.source or "")
	local r = { echelle = k, texturees = 0, unies = {}, reperes = {}, boites = {} }
	local noms = {}
	for n in pairs(P) do table.insert(noms, n) end
	table.sort(noms)
	local sas = {}
	for _, n in ipairs(noms) do
		local p = P[n]
		local c = p:Clone()
		for _, e in ipairs(c:GetChildren()) do e:Destroy() end
		c.Size = p.Size * k
		local rel = ri:ToObjectSpace(p.CFrame)
		c.CFrame = ro * (CFrame.new(rel.Position * k) * rel.Rotation)
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
		c.Color, c.Material, c.Transparency, c.Reflectance, c.CastShadow = Color3.new(1, 1, 1), Enum.Material.SmoothPlastic, 0, 0, true
		if c:IsA("MeshPart") then c.TextureID = "" end
		if string.find(n, "Marqueur_", 1, true) then
			c.Transparency = 1
			r.reperes[n] = string.format("%.3f, %.3f, %.3f", c.Position.X, c.Position.Y, c.Position.Z)
		else
			r.boites[n] = string.format("%.3f, %.3f, %.3f", c.Size.X, c.Size.Y, c.Size.Z)
			local uni
			for _, u in ipairs(o.unis or {}) do if string.find(n, u[1], 1, true) then uni = u break end end
			if uni then
				c.Color, c.Material, c.Transparency = uni[2], uni[3] or Enum.Material.SmoothPlastic, uni[4] or 0
				if uni[5] ~= nil then c.CastShadow = uni[5] end
				table.insert(r.unies, n)
			else
				local sa = Instance.new("SurfaceAppearance")
				sa.AlphaMode = Enum.AlphaMode.Overlay
				sa.Parent = c
				table.insert(sas, sa)
			end
		end
		c.Parent = neuf
	end
	local vieux = RS:FindFirstChild(nom)
	if vieux then vieux:Destroy() end
	neuf.Parent = RS
	imp:Destroy()
	for _, sa in ipairs(sas) do
		sa.ColorMap = "rbxassetid://" .. cartes.couleur
		sa.MetalnessMap = "rbxassetid://" .. cartes.metal
		sa.RoughnessMap = "rbxassetid://" .. cartes.rugosite
		sa.NormalMap = "rbxassetid://" .. cartes.normale
		if cartes.emissif then
			sa.EmissiveMaskContent = Content.fromUri("rbxassetid://" .. cartes.emissif)
			sa.EmissiveStrength, sa.EmissiveTint = o.force or 1, o.teinte or Color3.new(1, 1, 1)
		end
		r.texturees += 1
		task.wait(0.15)
	end
	return r
end
return "installer v2 prêt"
