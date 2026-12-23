--[[ MESURE 07 — UN PAQUET REFAIT EST-IL ENCORE REFUSÉ ? (seulement si la mesure 06 dit que les refus se voient)
	OÙ : Studio, mode EDIT, puis un Play. Travaille sur une COPIE rangée dans ReplicatedStorage.ESSAI_PAQUET (à supprimer après, avant
	d'enregistrer la place). Demande UN nouveau paquet à Roblox. Durée : jusqu'à 40 s.
	CE QUE ÇA FAIT : reprend une texture refusée et repose sa carte couleur (seul moyen connu de faire refaire le paquet).
	ENSUITE : en Play côté client, attendre 10 minutes que Roblox ait fini, puis
	    print(game.ContentProvider:GetAssetFetchStatus("rbxassetid://<nouveau paquet>"))  après l'avoir montrée (mesure 03 ou 06).
	QUOI EN CONCLURE :
	  - nouveau numéro, et Success en Play : refaire de la même façon les autres paquets refusés, un toutes les 3 s.
	  - nouveau numéro, et encore Failure : TOUS les paquets fabriqués en ce moment ont le problème. NE PAS convertir les skins de base en
	    Overlay (ils ont de bons paquets, anciens) ; attendre, et signaler le bogue à Roblox (forum) avec 2 identifiants.
	  - même numéro : Roblox reconnaît les mêmes cartes ; il faut des cartes un peu différentes (réexporter le PNG) pour un paquet neuf. ]]
local SKIN = "Kraken_Coral" -- un skin dont le paquet est refusé

local RS = game:GetService("ReplicatedStorage")
local Ser = game:GetService("SerializationService")
local function paquetDe(sa)
	local ok, b = pcall(function() return Ser:SerializeInstancesAsync({ sa }) end)
	if not ok then return nil end
	local t = buffer.tostring(b)
	local i = string.find(t, "TexturePack", 1, true)
	return i and string.match(t, "rbxassetid://(%d+)", i) or nil
end
local source = RS.SkinsSA[SKIN].Arme
local d = RS:FindFirstChild("ESSAI_PAQUET") or Instance.new("Folder")
d.Name = "ESSAI_PAQUET"
d.Parent = RS
d:ClearAllChildren()
local c = source:Clone()
c.Name = SKIN
c.Parent = d
local avant = paquetDe(source)
local carte = c.ColorMap
c.ColorMap = ""
task.wait(1)
c.ColorMap = carte
local t0, neuf = os.clock(), nil
while os.clock() - t0 < 35 and not neuf do
	task.wait(3)
	neuf = paquetDe(c)
end
local r = string.format("MESURE 07 : %s, paquet d'avant %s, paquet refait %s (%.0f s)", SKIN, tostring(avant), tostring(neuf), os.clock() - t0)
print(r)
return r
