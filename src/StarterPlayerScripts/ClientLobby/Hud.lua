--[[
	SIX SHOTS — LOBBY : HUD (ModuleScript, enfant de ClientLobby) — 2026-12-11, mission LOBBY
	Ce qu'on voit en marchant dans le lobby :
	  - en haut à gauche : le profil (nom, palier du passe = niveau, barre d'XP, pièces + bouton « + » vers la boutique) ;
	  - en haut au centre : PLAY (partie normale avec les bots) et RANKED ; l'état de la file sous PLAY ;
	  - à droite : les boutons des menus (INVENTORY, CRATES, BATTLE PASS, SHOP, REWARDS, LEADERBOARDS, SETTINGS), avec
	    une pastille quand il y a quelque chose à réclamer. Gros boutons au doigt, loin du joystick et du saut.
	Les mêmes menus s'ouvrent aussi en marchant jusqu'aux zones du lobby (module Zones).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local joueur = Players.LocalPlayer

local M = {}

function M.init(ctx)
	local S, Et, P, C = ctx.S, ctx.Et, ctx.P, ctx.C
	local T = S.THEME
	local tactile = S.tactile()
	-- ZIndex 30 : au-dessus du voile (29) mais sous les panneaux (31) -> un panneau ouvert, un clic sur un autre menu
	-- l'ouvre directement (avant, le voile prenait le clic et fermait seulement le panneau)
	local racine = S.cadre(ctx.gui, { Name = "Hud", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 30 })
	M.racine = racine

	-----------------------------------------------------------------------
	-- PROFIL (haut gauche)
	-----------------------------------------------------------------------
	local profil = S.cadre(racine, { Position = UDim2.fromOffset(18, 16), Size = UDim2.fromOffset(330, 92), BackgroundColor3 = T.fond, BackgroundTransparency = 0.08 })
	S.arrondi(profil, 12)
	S.contour(profil, 2, Color3.new(0, 0, 0), 0.1)
	S.arrondi(S.cadre(profil, { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(1, -24, 0, 3), BackgroundColor3 = T.cyan }), 2)
	local photo = S.image(profil, { Position = UDim2.fromOffset(10, 12), Size = UDim2.fromOffset(52, 52), BackgroundTransparency = 0, BackgroundColor3 = T.carte2, ScaleType = Enum.ScaleType.Crop })
	S.arrondi(photo, 10)
	task.spawn(function()
		local ok, img = pcall(function()
			return Players:GetUserThumbnailAsync(joueur.UserId, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size150x150)
		end)
		if ok then photo.Image = img end
	end)
	S.texte(profil, { Position = UDim2.fromOffset(72, 10), Size = UDim2.new(1, -180, 0, 20), Text = joueur.DisplayName, Font = S.F.titre, TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	-- palier (losange jaune comme le LEVEL UP)
	local palier = S.texte(profil, { Position = UDim2.fromOffset(72, 32), Size = UDim2.fromOffset(120, 18), Text = "TIER 1", Font = S.F.titre, TextSize = 14,
		TextColor3 = T.accent, TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(palier, 1.5, Color3.new(0, 0, 0), 0.2)
	local fondXp = S.cadre(profil, { Position = UDim2.fromOffset(72, 54), Size = UDim2.new(1, -84, 0, 12), BackgroundColor3 = T.carte2 })
	S.arrondi(fondXp, 6)
	S.contour(fondXp, 1.5, Color3.new(0, 0, 0), 0.2)
	local barreXp = S.cadre(fondXp, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = T.accent })
	S.arrondi(barreXp, 6)
	local texteXp = S.texte(profil, { Position = UDim2.fromOffset(72, 68), Size = UDim2.new(1, -84, 0, 16), Text = "", Font = S.F.gras, TextSize = 12,
		TextColor3 = T.gris, TextXAlignment = Enum.TextXAlignment.Left })
	-- pièces (haut droite du profil) + bouton « + »
	local pieces = S.texte(profil, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -46, 0, 10), Size = UDim2.fromOffset(90, 22), Text = "0",
		Font = S.F.titre, TextSize = 19, TextColor3 = T.piece, TextXAlignment = Enum.TextXAlignment.Right })
	S.contourTexte(pieces, 1.6, Color3.new(0, 0, 0), 0.1)
	S.icPiece(profil, 18, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 12) })
	local plus = S.bouton(profil, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -4, 0, 10), Size = UDim2.fromOffset(20, 22), Text = "+",
		TextSize = 16, BackgroundColor3 = T.vert, TextColor3 = T.noir, AutoButtonColor = false })
	S.arrondi(plus, 6)
	plus.Activated:Connect(function() S.son("clic") ctx.ouvrir("boutique", { onglet = "COINS" }) end)

	-----------------------------------------------------------------------
	-- PLAY / RANKED (haut centre)
	-----------------------------------------------------------------------
	local haut = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 14), Size = UDim2.fromOffset(420, 112), BackgroundTransparency = 1 })
	local jouer = S.boutonAction(haut, "PLAY", T.orange, { Position = UDim2.fromOffset(0, 0), Size = UDim2.fromOffset(250, 62), TextSize = 30, TextColor3 = Color3.new(1, 1, 1) })
	S.contourTexte(jouer, 2.5, Color3.new(0, 0, 0), 0)
	local classe = S.boutonAction(haut, "RANKED", T.violet, { Position = UDim2.fromOffset(262, 0), Size = UDim2.fromOffset(158, 62), TextSize = 22, TextColor3 = Color3.new(1, 1, 1) })
	S.contourTexte(classe, 2.5, Color3.new(0, 0, 0), 0)
	local statut = S.texte(haut, { Position = UDim2.fromOffset(0, 68), Size = UDim2.new(1, 0, 0, 40), Text = "", Font = S.F.titre, TextSize = 15,
		TextWrapped = true, TextColor3 = Color3.new(1, 1, 1) })
	S.contourTexte(statut, 1.8, Color3.new(0, 0, 0), 0)
	local remJouer = ReplicatedStorage:WaitForChild("ArenaRemotes"):WaitForChild("Jouer")
	function M.jouer(veut)
		if veut == nil then veut = not joueur:GetAttribute("Pret") end
		if ReplicatedStorage:GetAttribute("ServeurClasse") then return end
		remJouer:FireServer(veut == true)
	end
	jouer.Activated:Connect(function() M.jouer() end)
	classe.Activated:Connect(function() ctx.ouvrir("classe") end)

	-----------------------------------------------------------------------
	-- BOUTONS DES MENUS (droite)
	-----------------------------------------------------------------------
	local colonne
	if tactile then
		-- téléphone / tablette : 2 colonnes en haut à droite, pour laisser libre le bouton SAUTER de Roblox (en bas à droite)
		colonne = S.cadre(racine, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 92), Size = UDim2.fromOffset(2 * 150 + 8, 4 * 50 + 3 * 8), BackgroundTransparency = 1 })
		local grille = Instance.new("UIGridLayout")
		grille.CellSize = UDim2.fromOffset(150, 50)
		grille.CellPadding = UDim2.fromOffset(8, 8)
		grille.SortOrder = Enum.SortOrder.LayoutOrder
		grille.Parent = colonne
	else
		colonne = S.cadre(racine, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 130), Size = UDim2.fromOffset(190, 420), BackgroundTransparency = 1 })
		S.liste(colonne, 7)
	end
	local BOUTONS = {
		{ "inventaire", "INVENTORY", T.cyan },
		{ "caisses", "CRATES", T.accent },
		{ "passe", "BATTLE PASS", T.premium },
		{ "boutique", "SHOP", T.vert },
		{ "connexion", "REWARDS", T.rouge },
		{ "classements", "LEADERBOARDS", Color3.fromRGB(70, 140, 255) },
		{ "reglages", "SETTINGS", T.gris },
	}
	local pastilles = {}
	for i, def in ipairs(BOUTONS) do
		local b = S.bouton(colonne, { LayoutOrder = i, Size = UDim2.new(1, 0, 0, tactile and 46 or 44), Text = "", BackgroundColor3 = T.fond, BackgroundTransparency = 0.06, AutoButtonColor = false })
		S.arrondi(b, 10)
		S.contour(b, 2, Color3.new(0, 0, 0), 0.1)
		S.arrondi(S.cadre(b, { Position = UDim2.fromOffset(0, 0), Size = UDim2.new(0, 7, 1, 0), BackgroundColor3 = def[3] }), 4)
		local t = S.texte(b, { Position = UDim2.fromOffset(tactile and 14 or 18, 0), Size = UDim2.new(1, tactile and -18 or -24, 1, 0), Text = def[2], Font = S.F.titre,
			TextSize = tactile and 15 or 16, TextXAlignment = Enum.TextXAlignment.Left })
		S.contourTexte(t, 1.5, Color3.new(0, 0, 0), 0.25)
		S.survol(b, 1.05)
		local pastille = S.texte(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -4, 0, 4), Size = UDim2.fromOffset(24, 24), Text = "!",
			Font = S.F.titre, TextSize = 14, BackgroundTransparency = 0, BackgroundColor3 = T.rouge, Visible = false, ZIndex = 4 })
		S.arrondi(pastille, 12)
		S.contour(pastille, 1.5, Color3.new(0, 0, 0), 0)
		pastilles[def[1]] = pastille
		b.Activated:Connect(function()
			S.son("clic")
			if def[1] == "reglages" then
				P.fermer(true)
				joueur:SetAttribute("DemandeReglages", os.clock())
			else
				P.basculer(def[1])
			end
		end)
	end
	-- téléphone tenu DROIT (portrait) : PLAY / RANKED sous le profil, menus centrés en dessous (sinon tout se chevauche)
	local function disposer()
		local cam = workspace.CurrentCamera
		local vp = cam and cam.ViewportSize or Vector2.new(16, 9)
		local portrait = vp.Y > vp.X
		haut.Position = UDim2.new(0.5, 0, 0, portrait and 120 or 14)
		if tactile then
			colonne.AnchorPoint = Vector2.new(portrait and 0.5 or 1, 0)
			colonne.Position = portrait and UDim2.new(0.5, 0, 0, 236) or UDim2.new(1, -12, 0, 92)
		end
	end
	local connVp
	local function suivreCamera()
		if connVp then connVp:Disconnect() end
		local cam = workspace.CurrentCamera
		if cam then connVp = cam:GetPropertyChangedSignal("ViewportSize"):Connect(disposer) end
		disposer()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(suivreCamera)
	suivreCamera()

	-- pastille : texte (nombre) ou nil pour la cacher ; les autres modules peuvent s'en servir
	function M.pastille(nom, texte)
		local p = pastilles[nom]
		if not p then return end
		p.Visible = texte ~= nil
		if texte then p.Text = tostring(texte) end
	end

	-----------------------------------------------------------------------
	-- MISES À JOUR
	-----------------------------------------------------------------------
	local function majProfil(etat)
		local niv = tonumber(etat.niv) or (joueur:GetAttribute("Niveau") or 1)
		local xp, xpMax = tonumber(etat.xp) or 0, math.max(1, tonumber(etat.xpMax) or 100)
		palier.Text = (niv >= C.PASSE.PALIERS_MAX) and "TIER 50  -  MAX" or ("TIER " .. niv)
		barreXp.Size = UDim2.fromScale(math.clamp(xp / xpMax, 0, 1), 1)
		texteXp.Text = (niv >= C.PASSE.PALIERS_MAX) and (S.formater(xp) .. " / " .. S.formater(xpMax) .. " XP to +" .. C.ECO.BONUS_PIECES .. " coins")
			or (S.formater(xp) .. " / " .. S.formater(xpMax) .. " XP to tier " .. (niv + 1))
		pieces.Text = S.formater(tonumber(etat.p) or (joueur:GetAttribute("Pieces") or 0))
		local n = Et.aReclamer()
		M.pastille("passe", n > 0 and n or nil)
		local cai = 0
		for _, k in pairs(type(etat.cai) == "table" and etat.cai or {}) do cai += tonumber(k) or 0 end
		M.pastille("caisses", cai > 0 and cai or nil)
		M.pastille("connexion", (type(etat.cx) == "table" and etat.cx.vu == false) and "!" or nil)
		classe.Visible = not ReplicatedStorage:GetAttribute("ServeurClasse")
	end
	Et.surChange(function(etat) majProfil(etat) end)

	-- état de la file (PLAY) : toutes les 0,25 s
	task.spawn(function()
		while true do
			local pret = joueur:GetAttribute("Pret") == true
			local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
			local fin = ReplicatedStorage:GetAttribute("Fin") or 0
			local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
			local mmss = string.format("%d:%02d", reste // 60, reste % 60)
			if ReplicatedStorage:GetAttribute("ServeurClasse") then
				jouer.Text = "RANKED DUEL"
				statut.Text = etat == "Match" and "Duel live!" or "Waiting for your opponent..."
			elseif pret then
				jouer.Text = "CANCEL"
				jouer.BackgroundColor3 = T.carte2
				if etat == "Vote" then
					statut.Text = "Vote for the map below!  " .. mmss
				elseif etat == "Match" then
					statut.Text = "Joining the match..."
				elseif etat == "Fin" then
					statut.Text = "Next match starts soon..."
				else
					statut.Text = "Finding a match..."
				end
			else
				jouer.Text = "PLAY"
				jouer.BackgroundColor3 = T.orange
				if etat == "Match" then
					statut.Text = "Match live on " .. tostring(ReplicatedStorage:GetAttribute("Carte") or "") .. ((fin > 0) and ("  -  " .. mmss) or "")
				elseif etat == "Vote" then
					statut.Text = "Map vote in progress"
				else
					statut.Text = ""
				end
			end
			task.wait(0.25)
		end
	end)

	ctx.surMode(function(enLobby)
		racine.Visible = enLobby
	end)
end

return M
