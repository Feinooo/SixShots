-- Outils du pilote pour installer les bundles dans Studio (Edit, par execute_luau). À recharger après chaque relance de Studio.
--   _G.poserSheriff("BigCatch", idModele, { couleur, metal, rugosite, normale, emissif? }, options) : pose ReplicatedStorage.SheriffMesh_<Id>
--   _G.poserEffets("SheriffBigCatchEffets", idModele, { [motif] = { couleur = id, ... } }) : pose un dossier d'effets
-- Les pièces sont remises à l'échelle et à la place de SheriffMesh_Mosquito (repères Prise, Bout, Haut) : même arme que les autres.
local RS = game:GetService("ReplicatedStorage")

local function pieces(racine)
	local t = {}
	if racine:IsA("BasePart") then t[racine.Name] = racine end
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
	return CFrame.fromMatrix(prise, y:Cross((prise - bout).Unit).Unit, y)
end

local function image(id)
	return "rbxassetid://" .. id
end

-- options : emissif = { force = 0.5, teinte = Color3, motif = "...", parties = { { "motif", force, Color3 } } } (parties : une autre lueur
-- pour ces pièces-là, ex. le jade du barillet) ; unis = { { "motif", Color3, Enum.Material, transparence, ombre } }
function _G.poserSheriff(id, modeleId, cartes, options)
	options = options or {}
	local ref = pieces(RS.SheriffMesh_Mosquito)
	local imp = game:GetObjects("rbxassetid://" .. modeleId)[1]
	local P = pieces(imp)
	for _, n in ipairs({ "Prise", "Bout", "Haut", "Centre", "Visee", "AxeChien", "AxeDetente", "AxeGrue" }) do
		assert(P["Marqueur_" .. n], "repère absent : " .. n)
	end
	local a, b, h = P.Marqueur_Prise.Position, P.Marqueur_Bout.Position, P.Marqueur_Haut.Position
	local A, B, Hh = ref.Marqueur_Prise.Position, ref.Marqueur_Bout.Position, ref.Marqueur_Haut.Position
	local k = (B - A).Magnitude / (b - a).Magnitude
	local ri, ro = repere(a, b, h), repere(A, B, Hh)
	local neuf = Instance.new("Model")
	neuf.Name = "SheriffMesh_" .. id
	neuf:SetAttribute("CouleursFixes", true)
	neuf:SetAttribute("SourceBlender", "blender/bundles/" .. string.lower(id) .. "/sheriff/Sheriff_" .. id .. ".fbx")
	local rapport = { echelle = k, texturees = 0, unies = {}, reperes = {} }
	local noms = {}
	for nom in pairs(P) do table.insert(noms, nom) end
	table.sort(noms)
	for _, nom in ipairs(noms) do
		local p = P[nom]
		local c = p:Clone()
		for _, e in ipairs(c:GetChildren()) do e:Destroy() end
		c.Size = p.Size * k
		local rel = ri:ToObjectSpace(p.CFrame)
		c.CFrame = ro * (CFrame.new(rel.Position * k) * rel.Rotation)
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
		c.Color, c.Material, c.Transparency, c.Reflectance, c.CastShadow = Color3.new(1, 1, 1), Enum.Material.SmoothPlastic, 0, 0, true
		if c:IsA("MeshPart") then c.TextureID = "" end
		if string.find(nom, "Marqueur_", 1, true) then
			c.Transparency = 1
			c.Material = Enum.Material.Plastic
			rapport.reperes[nom] = tostring(c.Position)
		else
			local uni
			for _, u in ipairs(options.unis or {}) do
				if string.find(nom, u[1], 1, true) then uni = u break end
			end
			if uni then
				c.Color, c.Material, c.Transparency = uni[2], uni[3] or Enum.Material.SmoothPlastic, uni[4] or 0
				if uni[5] ~= nil then c.CastShadow = uni[5] end
				table.insert(rapport.unies, nom)
			elseif cartes then
				local sa = Instance.new("SurfaceAppearance")
				sa.AlphaMode = Enum.AlphaMode.Overlay
				sa.ColorMap, sa.MetalnessMap = image(cartes.couleur), image(cartes.metal)
				sa.RoughnessMap, sa.NormalMap = image(cartes.rugosite), image(cartes.normale)
				local e = options.emissif
				if cartes.emissif and e and (not e.motif or string.find(nom, e.motif)) then
					sa.EmissiveMaskContent = Content.fromUri(image(cartes.emissif))
					sa.EmissiveStrength, sa.EmissiveTint = e.force or 0.5, e.teinte or Color3.new(1, 1, 1)
					for _, x in ipairs(e.parties or {}) do
						if string.find(nom, x[1], 1, true) then sa.EmissiveStrength, sa.EmissiveTint = x[2], x[3] break end
					end
				end
				sa.Parent = c
				rapport.texturees += 1
			end
		end
		c.Parent = neuf
	end
	local vieux = RS:FindFirstChild(neuf.Name)
	if vieux then vieux:Destroy() end
	neuf.Parent = RS
	imp:Destroy()
	return rapport
end

-- dossier d'effets : les pièces gardent leur taille d'origine (l'agent a choisi l'échelle) ; rien ne porte d'ombre, rien ne touche rien
-- textures = { { "motif", { couleur, metal?, rugosite?, normale? } | nil, Color3?, Enum.Material?, transparence? } }
function _G.poserEffets(nom, modeleId, textures)
	local imp = game:GetObjects("rbxassetid://" .. modeleId)[1]
	local P = pieces(imp)
	local neuf = Instance.new("Folder")
	neuf.Name = nom
	local r = {}
	for n, p in pairs(P) do
		local c = p:Clone()
		for _, e in ipairs(c:GetChildren()) do e:Destroy() end
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
		c.Color, c.Material, c.Transparency, c.Reflectance = Color3.new(1, 1, 1), Enum.Material.SmoothPlastic, 0, 0
		if c:IsA("MeshPart") then c.TextureID = "" end
		for _, t in ipairs(textures or {}) do
			if string.find(n, t[1], 1, true) then
				if t[2] then
					local sa = Instance.new("SurfaceAppearance")
					sa.AlphaMode = Enum.AlphaMode.Overlay
					sa.ColorMap = image(t[2].couleur)
					if t[2].metal then sa.MetalnessMap = image(t[2].metal) end
					if t[2].rugosite then sa.RoughnessMap = image(t[2].rugosite) end
					if t[2].normale then sa.NormalMap = image(t[2].normale) end
					sa.Parent = c
				end
				if t[3] then c.Color = t[3] end
				if t[4] then c.Material = t[4] end
				if t[5] then c.Transparency = t[5] end
				break
			end
		end
		c.Parent = neuf
		table.insert(r, n .. " " .. string.format("%.3f %.3f %.3f", c.Size.X, c.Size.Y, c.Size.Z))
	end
	local vieux = RS:FindFirstChild(nom)
	if vieux then vieux:Destroy() end
	neuf.Parent = RS
	imp:Destroy()
	table.sort(r)
	return r
end
return "installer.lua chargé"
