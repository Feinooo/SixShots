--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : DÉMARRAGE (Script ServerScriptService.« CinematiqueFinDemarrage »).
	2026-12-18, mission FIN DE PARTIE (docs/fin_de_partie/cinematique/).
	Charge le module CinematiqueFinServeur dès le démarrage du serveur : il crée ses remotes, publie l'attribut
	ReplicatedStorage.CinematiqueFinActive et cherche en tâche de fond le lieu de la scène sur chaque map (cache), pour
	que la fin d'une partie n'attende rien. Sans ce script, la cinématique marche quand même (le lieu est cherché à la
	fin de la partie, ~2 s de plus).
]]

local ServerScriptService = game:GetService("ServerScriptService")

local ok, module = pcall(function()
	return require(ServerScriptService:WaitForChild("CinematiqueFinServeur"))
end)
if ok and type(module) == "table" and module.demarrer then
	module.demarrer()
else
	warn("[CinematiqueFin] module introuvable ou en erreur : " .. tostring(module))
end
