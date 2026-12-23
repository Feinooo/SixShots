--[[ MESURE 09 — L'ÉCRAN DE CHARGEMENT ET LA FILE (une fois PretChargement installé)
	OÙ : Play, côté CLIENT, lancé dès que possible (il attend la fin de l'écran, puis 60 s). PC, puis téléphone simulé, puis réseau lent
	(simulateur de réseau de Studio).
	QUOI EN CONCLURE :
	  - « écran fini à » : viser 6 à 12 s sur PC ; au plus 24 s (ARMES.MAX), même avec un réseau très lent.
	  - « passées » plus petit que le total à la fin de l'écran : temps dépassé ou SKIP ; normal en réseau lent.
	  - « la plus lente » : si c'est toujours VUE_MAX (4 ou 6 s), l'état des paquets n'est pas connu (attribut Paquet absent) et la file de
	    Roblox ne se calme jamais : lancer code/edit_gabarits.lua, ou baisser VUE_MAX.
	  - « refusées » : les noms à refaire (mesures 06 et 07).
	  - rapport à +60 s : au lobby, presque tout doit être prêt sur PC. ]]
local moi = game:GetService("Players").LocalPlayer
local m = game:GetService("ReplicatedStorage"):WaitForChild("PretChargement", 30)
if not m then return "MESURE 09 : PretChargement n'est pas installé" end
local P = require(m)
local fin = os.clock() + 60
while moi:GetAttribute("ChargementFini") ~= true and os.clock() < fin do task.wait(0.05) end
local n, total = P.progression()
local l = { string.format("écran fini à %.1f s du lancement, %d armes passées sur %d", workspace.DistributedGameTime, n, total), P.rapport() }
for _ = 1, 3 do
	task.wait(20)
	table.insert(l, P.rapport())
end
table.insert(l, string.format("mémoire totale %.0f Mo", game:GetService("Stats"):GetTotalMemoryUsageMb()))
local r = "MESURE 09 (doigt : " .. tostring(P.DOIGT) .. ")\n" .. table.concat(l, "\n")
print(r)
return r
