--[[ MESURE 01 — COMBIEN DE PAQUETS DE TEXTURES ? (à lancer en PREMIER)
	OÙ : Studio, mode EDIT (barre de commande ou execute_luau « Edit »). Lecture seule. Durée : 1 à 3 minutes (environ 1 600 lectures).
	CE QUE ÇA FAIT : lit l'identifiant du paquet (TexturePackContent) de chaque SurfaceAppearance de ReplicatedStorage. En jeu, il
	n'est pas lisible ; en Edit, on le trouve dans la copie « rbxm » de SerializationService.

	QUOI EN CONCLURE :
	  - « jeux de cartes » = nombre de textures vraiment différentes (attendu : environ 122).
	  - « paquets » proche de « jeux de cartes » : les pièces d'une arme partagent un paquet. Laisser UNE_PAR_PIECE = false.
	  - « paquets » proche du nombre d'objets (1 600) : CHAQUE PIÈCE télécharge le sien, environ 30 fois trop. Alors les gabarits
	    (code/edit_gabarits.lua) sont la première chose à faire ; sans eux, mettre UNE_PAR_PIECE = true dans PretChargement.
	  - « blanches » = armes dont les pièces texturées sont blanches ET opaques : celles que le joueur voit blanches en attendant.
	  - colle dans REFUSES les identifiants de la Sortie (« ContentId ... failed ») : le script dit à quels skins ils sont. Si ce
	    sont les couleurs passées en Overlay dans la nuit du 23 décembre, la cause est dans ces paquets-là, pas dans le code.
	La ligne PAQUETS = {...} se colle dans les mesures 03 et 06. ]]
local REFUSES = { "96376289638710", "126153150102422" }

local RS = game:GetService("ReplicatedStorage")
local Ser = game:GetService("SerializationService")
local function paquetDe(sa)
	local ok, b = pcall(function() return Ser:SerializeInstancesAsync({ sa }) end)
	if not ok then return nil, tostring(b) end
	local t = buffer.tostring(b)
	local i = string.find(t, "TexturePackContent", 1, true) or string.find(t, "TexturePack", 1, true)
	return i and string.match(t, "rbxassetid://(%d+)", i) or nil
end
local function uri(sa, champ)
	local ok, u = pcall(function() return sa[champ].Uri end)
	return ok and tostring(u) or "?"
end
-- le « skin » d'une SurfaceAppearance : SkinsSA.<id>.<Arme|Lame>, GabaritsSA.<modèle>, ou le premier dossier sous ReplicatedStorage
local function proprietaire(sa)
	local o, avant = sa, nil
	while o.Parent and o.Parent ~= RS do avant, o = o, o.Parent end
	if (o.Name == "SkinsSA" or o.Name == "GabaritsSA") and avant then return o.Name .. "." .. avant.Name .. (sa.Name == "Lame" and ".Lame" or "") end
	return o.Name
end
local nb, sans, cartes, paquets, par, ordre, erreur = 0, 0, {}, {}, {}, {}, nil
local function compte(t) local n = 0 for _ in pairs(t) do n += 1 end return n end
for _, sa in ipairs(RS:GetDescendants()) do
	if sa:IsA("SurfaceAppearance") then
		nb += 1
		local nom = proprietaire(sa)
		local f = par[nom]
		if not f then
			f = { n = 0, cartes = {}, paquets = {}, sans = 0, opaques = 0, blanches = 0 }
			par[nom] = f
			table.insert(ordre, nom)
		end
		f.n += 1
		local c = uri(sa, "ColorMapContent") .. uri(sa, "MetalnessMapContent") .. uri(sa, "RoughnessMapContent") .. uri(sa, "NormalMapContent")
		cartes[c], f.cartes[c] = true, true
		local p, err = paquetDe(sa)
		erreur = erreur or err
		if p then
			paquets[p] = paquets[p] or nom
			f.paquets[p] = true
		else
			sans += 1
			f.sans += 1
		end
		if sa.AlphaMode == Enum.AlphaMode.Opaque then
			f.opaques += 1
			local piece = sa.Parent
			if piece and piece:IsA("BasePart") and math.min(piece.Color.R, piece.Color.G, piece.Color.B) > 0.9 then f.blanches += 1 end
		end
		if nb % 20 == 0 then task.wait() end
	end
end
table.sort(ordre)
local l, blanches, colle = {}, {}, {}
for _, nom in ipairs(ordre) do
	local f = par[nom]
	if f.blanches > 0 then table.insert(blanches, nom .. " (" .. f.blanches .. ")") end
	if not string.find(nom, "SkinsSA", 1, true) then
		table.insert(l, string.format("%s : %d SA, %d jeux, %d paquets%s", nom, f.n, compte(f.cartes), compte(f.paquets), f.sans > 0 and ", " .. f.sans .. " SANS" or ""))
	end
	local un = next(f.paquets)
	if un then table.insert(colle, string.format("[%q]=%s", (string.gsub(string.gsub(nom, "^SkinsSA%.", ""), "^SheriffMesh_", "")), un)) end
end
local refus = {}
for _, id in ipairs(REFUSES) do table.insert(refus, id .. " = " .. tostring(paquets[id] or "inconnu dans ReplicatedStorage")) end
local texte = string.format("MESURE 01 : %d SurfaceAppearance, %d jeux de cartes, %d paquets, %d sans paquet%s\nBLANCHES en attendant : %s\nREFUSÉS : %s\n%s\nPAQUETS = {%s}",
	nb, compte(cartes), compte(paquets), sans, erreur and " (erreur : " .. erreur .. ")" or "", table.concat(blanches, ", "), table.concat(refus, " ; "),
	table.concat(l, "\n"), table.concat(colle, ","))
print(texte)
return texte
