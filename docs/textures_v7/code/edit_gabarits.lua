--[[ GABARITS — UNE SEULE SurfaceAppearance PAR ARME (à lancer dans Studio, mode EDIT ; enregistrer la place ensuite)

	POURQUOI : aujourd'hui chaque pièce d'une arme (10 à 40) a sa propre SurfaceAppearance. Ici on en range UNE par texture dans
	ReplicatedStorage.GabaritsSA.<modèle>.<n> ; le serveur la clone sur toutes les pièces (code/REMPLACEMENTS.md, ArenaServer). Résultat :
	un seul paquet par arme, et un seul endroit où régler AlphaMode.
	L'attribut « Paquet » (l'identifiant du paquet, illisible en jeu) est posé aussi sur SkinsSA : PretChargement sait alors, pour chaque
	arme, si sa texture est arrivée ou refusée. RELANCER ce script après chaque SurfaceAppearance ajoutée ou modifiée.

	SANS RISQUE PAR DÉFAUT : CONVERTIR = false ne touche à aucune texture (les gabarits gardent leur paquet d'aujourd'hui, si la mesure 02
	le confirme) et ne demande rien à Roblox. On peut le relancer autant qu'on veut. Rien n'est enlevé des modèles SheriffMesh_*.

	CONVERTIR = true passe les gabarits de Opaque à Overlay (la teinte de la pièce se voit pendant l'attente). ATTENTION : chaque
	conversion demande un NOUVEAU paquet, et les paquets neufs du 23 décembre sont justement ceux que Roblox refuse en jeu. Donc
	seulement si la mesure 04 montre que la teinte ne se voit pas en Opaque (cas B), et d'abord sur UN skin (SEULEMENT), vérifié en Play
	avec la mesure 06, avant les autres. Arrêter : _G.GabaritsStop = true ]]
local CONVERTIR = false
local SEULEMENT = nil -- ex. { "SheriffMesh_Reckoning" } ; nil = tous

local RS = game:GetService("ReplicatedStorage")
local Ser = game:GetService("SerializationService")
_G.GabaritsStop = false
local function paquetDe(sa)
	local ok, b = pcall(function() return Ser:SerializeInstancesAsync({ sa }) end)
	if not ok then return nil end
	local t = buffer.tostring(b)
	local i = string.find(t, "TexturePack", 1, true)
	return i and string.match(t, "rbxassetid://(%d+)", i) or nil
end
local function noter(sa)
	local p = paquetDe(sa)
	sa:SetAttribute("Paquet", p and "rbxassetid://" .. p or nil)
	return p
end
local racine = RS:FindFirstChild("GabaritsSA")
if not racine then
	racine = Instance.new("Folder")
	racine.Name = "GabaritsSA"
	racine.Parent = RS
end

-- 1) un gabarit par texture de chaque modèle
local faits, neufs, sans, avis = 0, 0, {}, {}
for _, m in ipairs(RS:GetChildren()) do
	local bon = string.sub(m.Name, 1, 11) == "SheriffMesh" or string.sub(m.Name, 1, 9) == "KnifeMesh"
	if bon and (not SEULEMENT or table.find(SEULEMENT, m.Name)) and not _G.GabaritsStop then
		local d = racine:FindFirstChild(m.Name)
		if not d then
			d = Instance.new("Folder")
			d.Name = m.Name
			d.Parent = racine
		end
		local vus = {}
		for _, g in ipairs(d:GetChildren()) do vus[g:GetAttribute("Carte") or ""] = g end
		local metal = {}
		for _, sa in ipairs(m:GetDescendants()) do
			if sa:IsA("SurfaceAppearance") then
				local carte = sa.ColorMapContent.Uri or ""
				if metal[carte] and metal[carte] ~= sa.MetalnessMap then table.insert(avis, m.Name .. " : même couleur, métal différent") end
				metal[carte] = sa.MetalnessMap
				if carte ~= "" and not vus[carte] then
					local g = sa:Clone()
					g.Name = "Arme_" .. (#d:GetChildren() + 1)
					g:SetAttribute("Carte", carte)
					g.Parent = d
					vus[carte] = g
					neufs += 1
				end
			end
		end
		-- 2) Opaque -> Overlay, une à la fois (facultatif)
		for _, g in ipairs(d:GetChildren()) do
			faits += 1
			if CONVERTIR and g.AlphaMode == Enum.AlphaMode.Opaque and not _G.GabaritsStop then
				local avant = paquetDe(g)
				g.AlphaMode = Enum.AlphaMode.Overlay
				for essai = 1, 6 do
					task.wait(3)
					local p = paquetDe(g)
					if p and (p ~= avant or essai >= 3) then break end
					if not p then -- (refus 429 : la limite se libère 1 s après ; reposer la carte relance la demande)
						local c = g.ColorMap
						g.ColorMap = ""
						task.wait(0.2)
						g.ColorMap = c
					end
				end
			end
			if not noter(g) then table.insert(sans, m.Name .. "." .. g.Name) end
		end
	end
end
-- 3) l'attribut Paquet des couleurs (SkinsSA)
local couleurs = 0
for _, sa in ipairs(RS.SkinsSA:GetDescendants()) do
	if sa:IsA("SurfaceAppearance") and not _G.GabaritsStop then
		couleurs += 1
		if not noter(sa) then table.insert(sans, sa:GetFullName()) end
		if couleurs % 20 == 0 then task.wait() end
	end
end
local r = string.format("GABARITS : %d gabarits (%d neufs), %d textures de couleurs notées. SANS PAQUET (à refaire avant d'enregistrer) : %s%s", faits, neufs, couleurs,
	#sans > 0 and table.concat(sans, ", ") or "aucune", #avis > 0 and "\nAVIS : " .. table.concat(avis, " ; ") or "")
print(r)
return r
