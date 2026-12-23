--[[ MESURE 02 — UNE COPIE GARDE-T-ELLE SON PAQUET ? ET SI ON CHANGE AlphaMode ?
	OÙ : Studio, mode EDIT. Travaille sur des COPIES (détruites à la fin). Demande UN nouveau paquet à Roblox (gratuit, limité par minute).
	Durée : 15 s.
	QUOI EN CONCLURE :
	  - « copie » a le même numéro que l'original : cloner une SurfaceAppearance ne coûte rien, les gabarits marchent comme prévu.
	  - « copie » sans paquet ou autre numéro : ne pas installer les gabarits, me redemander.
	  - « Overlay » a un AUTRE numéro : changer AlphaMode fabrique un nouveau paquet. Donc jamais en jeu, une à la fois en Edit, et on
	    vérifie avec la mesure 06 que le nouveau paquet n'est pas refusé AVANT de convertir les autres.
	  - « Overlay » a le MÊME numéro : la conversion est gratuite et sans risque. ]]
local MODELE = "SheriffMesh_Reckoning"
local RS = game:GetService("ReplicatedStorage")
local Ser = game:GetService("SerializationService")
local function paquetDe(sa)
	local ok, b = pcall(function() return Ser:SerializeInstancesAsync({ sa }) end)
	if not ok then return "erreur " .. tostring(b) end
	local t = buffer.tostring(b)
	local i = string.find(t, "TexturePack", 1, true)
	return i and string.match(t, "rbxassetid://(%d+)", i) or "aucun"
end
local original = RS:FindFirstChild(MODELE) and RS[MODELE]:FindFirstChildWhichIsA("SurfaceAppearance", true)
if not original then return "MESURE 02 : " .. MODELE .. " introuvable" end
local copie, autre = original:Clone(), original:Clone()
local essai = Instance.new("Folder")
essai.Name = "ESSAI_MESURE_02"
copie.Parent = essai
autre.Parent = essai
essai.Parent = RS
local mode0 = original.AlphaMode.Name
local l = { "MESURE 02 (" .. MODELE .. ", " .. mode0 .. ") : original " .. paquetDe(original), "copie : " .. paquetDe(copie) }
autre.AlphaMode = original.AlphaMode == Enum.AlphaMode.Overlay and Enum.AlphaMode.Opaque or Enum.AlphaMode.Overlay
for _, s in ipairs({ 0, 3, 10 }) do
	task.wait(s)
	table.insert(l, string.format("%s après +%d s : %s", autre.AlphaMode.Name, s, paquetDe(autre)))
end
essai:Destroy()
local texte = table.concat(l, "\n")
print(texte)
return texte
