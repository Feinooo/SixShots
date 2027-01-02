--[[
	SIX SHOTS — LOBBY (LocalScript « ClientLobby » dans StarterPlayerScripts) — 2026-12-11, mission LOBBY
	Les menus du lobby où l'on marche : barre du haut (pièces, niveau/passe), boutons des zones, et les panneaux
	INVENTORY, BATTLE PASS, CRATES (+ ouverture), SHOP, DAILY REWARDS, LEADERBOARDS, RANKED.
	Chaque menu est un ModuleScript enfant de ce script (repo : src/StarterPlayerScripts/ClientLobby/<Nom>.lua) avec
	une fonction init(ctx). Contrat : docs/lobby/CONTRAT_UI.md. Le combat (ClientJeu) et les réglages / le vote
	(ClientMenu) restent dans leurs scripts.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local joueur = Players.LocalPlayer
local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local S = require(script:WaitForChild("Style"))
local Et = require(script:WaitForChild("Etat"))
local P = require(script:WaitForChild("Panneaux"))

local gui = Instance.new("ScreenGui")
gui.Name = "ArenaLobby"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.DisplayOrder = 6
gui.Parent = joueur:WaitForChild("PlayerGui")

-- même échelle que les autres menus (petit écran = un peu plus petit, jamais illisible)
local echelle = Instance.new("UIScale")
echelle.Parent = gui
local function majEchelle()
	local cam = workspace.CurrentCamera
	if not cam then return end
	local vs = cam.ViewportSize
	echelle.Scale = S.Ecran.menus(vs)
end
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle)
majEchelle()

P.init(gui, S)
S.precharger()

-- mode : dans le lobby (on marche) ou dans l'arène (combat) ; les menus du lobby disparaissent en match
local abonnesMode = {}
local function dansLobby()
	return not joueur:GetAttribute("EnArene")
end
local ctx = {
	C = C, S = S, Et = Et, P = P, gui = gui,
	dansLobby = dansLobby,
	-- inscrit à la prochaine partie (vote en cours) : pas de menu qui s'ouvre tout seul
	enAttente = function() return joueur:GetAttribute("Pret") == true end,
	-- f(enLobby) à chaque changement (et tout de suite une fois)
	surMode = function(f)
		table.insert(abonnesMode, f)
		task.spawn(f, dansLobby())
	end,
	ouvrir = function(nom, args) P.ouvrir(nom, args) end,
	toast = function(t, ok) P.toast(t, ok) end,
	modules = {},
}
local dernierMode = dansLobby()
joueur:GetAttributeChangedSignal("EnArene"):Connect(function()
	local m = dansLobby()
	if m == dernierMode then return end
	dernierMode = m
	if not m then P.fermer(true) end
	for _, f in ipairs(abonnesMode) do task.spawn(f, m) end
end)

-- il rejoint la partie (portail ou PLAY) : les menus du lobby se ferment (le vote des maps passe devant)
joueur:GetAttributeChangedSignal("Pret"):Connect(function()
	if joueur:GetAttribute("Pret") == true then P.fermer(true) end
end)

-- charge les menus (ordre : ceux dont les autres ont besoin d'abord) ; un module absent ou en erreur n'empêche
-- pas les autres de marcher
-- (2026-12-12, LOBBY v3) + SonsBoutons (survol / clic de tous les boutons du lobby)
local ORDRE = { "Hud", "Inventaire", "Vitrine", "Passe", "Caisses", "Ouverture", "Boutique", "ChoixDepart", "Connexion", "Classements", "Classe", "Zones", "Monde", "Lumiere",
	"SonsBoutons", "Admin", "Glisse", "TitreVIP", "BadgeSaison", "PremiereCaisse", "Amis", "CameraLobby", "PartieAuto", "ResultatsMatch", "Echanges", "Quetes", "Titres", "JoueursServeur", "Bundles", "Stats" } -- (2027-01-02) Bundles (le stand des bundles, son écran) -- (2026-12-24) Stats (statistiques : chargement fini, boutique, achats annulés) -- (2026-12-23) Titres (onglet TITLES de l'inventaire), JoueursServeur (tableau SERVER / LEVEL en haut à droite) -- (2026-12-23) Quetes (quêtes du jour, de la semaine et des Sheriffs COMMON) -- (2026-12-19) Echanges (profils et échanges entre joueurs) -- (2026-12-13, LOBBY v5) TitreVIP ; (2026-12-16) ChoixDepart (5 Sheriffs basiques) ; (2026-12-18) CameraLobby (la caméra du lobby reste à l'intérieur) ; (2026-12-19) ResultatsMatch (résultats du match au lobby)
for _, nom in ipairs(ORDRE) do
	local m = script:FindFirstChild(nom)
	if m and m:IsA("ModuleScript") then
		local ok, mod = pcall(require, m)
		if ok and type(mod) == "table" then
			ctx.modules[nom] = mod
		else
			warn("[LOBBY] module " .. nom .. " : " .. tostring(mod))
		end
	end
end
for _, nom in ipairs(ORDRE) do
	local mod = ctx.modules[nom]
	if mod and mod.init then
		local ok, err = pcall(mod.init, ctx)
		if not ok then warn("[LOBBY] init " .. nom .. " : " .. tostring(err)) end
	end
end

-- messages du serveur
Et.surEvt("message", function(t) P.toast(t.texte, true) end)
