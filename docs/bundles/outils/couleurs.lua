-- SIX SHOTS — mission BUNDLES (2027-01-01) : pose les textures des 12 couleurs dans ReplicatedStorage.SkinsSA.<id>.Arme
-- À coller dans Studio en mode Edit (MCP execute_luau), puis : return _G.POSER_COULEURS() (ou _G.POSER_COULEURS({ "Wingbeat" })).
-- Une couleur = la SurfaceAppearance du Sheriff de base, avec SA carte de couleur (et de métal si elle en a une) : la rugosité, le relief
-- et le masque de lueur restent ceux de la base. La teinte des lueurs vient de la palette (CouleursSkins.habiller).
-- Le dossier garde aussi, en attributs, la couleur moyenne de chaque pièce : ce qu'on voit le temps que la texture arrive.
-- IDs : docs/bundles/couleurs/textures.json
local RS = game:GetService("ReplicatedStorage")
local AS = game:GetService("AssetService")
local COULEURS = {
	Wingbeat = {
		{ "Morpho", 112397386142106, 118135420287898 }, { "LunaMoth", 98302135293618 },
		{ "Glasswing", 84750824937241, 121417562484504 }, { "Peacock", 107525828896160 },
	},
	BigCatch = {
		{ "FireTiger", 84343073840247, 113726006972315 }, { "Bobber", 124922475102769, 134001865519310 },
		{ "Bluegill", 80877206977277, 119287957754304 }, { "RainbowTrout", 105723693294024, 116221975874315 },
	},
	LastTrain = {
		{ "GoldenSpike", 118031897267870 }, { "Snowplow", 122032694815762, 122069009538045 },
		{ "Turquoise", 79109281706444, 128763980305689 }, { "NightOwl", 132735204341305 },
	},
}
-- chaque pièce texturée, une seule lecture de sa forme : { nom, { u, v, aire, ... } }
local function pieces(modele)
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
_G.POSER_COULEURS = function(bases)
	local bilan = {}
	for _, base in ipairs(bases or { "Wingbeat", "BigCatch", "LastTrain" }) do
		local modele = RS:FindFirstChild("SheriffMesh_" .. base)
		local src = modele and modele:FindFirstChildWhichIsA("SurfaceAppearance", true)
		if not src or modele:GetAttribute("PROVISOIRE") then
			bilan[base] = "modèle absent ou provisoire"
			continue
		end
		local formes = pieces(modele)
		for _, c in ipairs(COULEURS[base]) do
			local id = base .. "_" .. c[1]
			local dos = Instance.new("Folder")
			dos.Name = id
			local sa = src:Clone()
			sa.Name = "Arme"
			sa.ColorMap = "rbxassetid://" .. c[2]
			if c[3] then sa.MetalnessMap = "rbxassetid://" .. c[3] end
			sa.Parent = dos
			local n = 0
			for nom, teinte in pairs(moyennes(formes, "rbxassetid://" .. c[2])) do
				dos:SetAttribute(nom, teinte)
				n += 1
			end
			local vieux = RS.SkinsSA:FindFirstChild(id)
			if vieux then vieux:Destroy() end
			dos.Parent = RS.SkinsSA
			bilan[id] = n .. "/" .. #formes .. " pièces"
			task.wait()
		end
	end
	return bilan
end
return "prêt : return _G.POSER_COULEURS()"
