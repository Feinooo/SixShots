--[[
	SIX SHOTS — LOBBY : LA CAISSE GRATUITE (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23, demande du user
	Un joli endroit du lobby (stand Stand_Amis, entre le podium et les classements) et son menu, ouvert en marchant sur le rond
	du stand (Zones : Rond_Amis). TROIS ÉTAPES (C.etapesSoutien), puis UNE OUTLAW CRATE par compte :
	  - LIKE : aucun jeu ne peut l'ouvrir ni le vérifier. Le bouton explique où cliquer ; on ne prétend jamais l'avoir vérifié.
	    Il ne compte pas pour la caisse tant que C.SOUTIEN.LIKE_COMPTE = false (règles de Roblox, voir LobbyCommun) ;
	  - FAVORITE : la fenêtre officielle de Roblox (AvatarEditorService:PromptSetFavorite) et sa réponse ; si elle ne marche pas
	    ici, la même explication que pour le like ;
	  - INVITE A FRIEND : la fenêtre officielle (SocialService:PromptGameInvite) ; le serveur compte l'ami quand il a fini son
	    premier match, même si l'invitant n'est pas là (ServerScriptService.Invitations).
	Les étapes faites sont gardées dans la sauvegarde (d.soutien, publié : Et.etat.sout) ; c'est le serveur qui donne la caisse.
	Le stand (3 symboles qui flottent, 3 cartouches lumineuses, vraie OUTLAW CRATE en réduction, texte) est animé ici.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SocialService = game:GetService("SocialService")
local AvatarEditorService = game:GetService("AvatarEditorService")

local M = {}
local joueur = Players.LocalPlayer
local ctx, C, S, Et, P, D
local U = {}
local construit = false
local enAttente = nil    -- nouvelle arrivée pendant un match (« ami » ou « soutien ») : fêtée au retour

local OR = Color3.fromRGB(255, 202, 90)
local VERT = Color3.fromRGB(110, 210, 40)
local BLANC = Color3.new(1, 1, 1)

local function faites() return type(Et.etat.sout) == "table" and Et.etat.sout or {} end
local function nombre()
	local n, f = 0, faites()
	for _, e in ipairs(C.etapesSoutien()) do if f[e] == true or f.recu == true then n += 1 end end
	return n, #C.etapesSoutien()
end

---------------------------------------------------------------------------
-- INVITER (la fenêtre officielle de Roblox)
---------------------------------------------------------------------------
local demande = false
local function inviter()
	if demande then return end
	demande = true
	task.spawn(function()
		local ok, peut = pcall(function() return SocialService:CanSendGameInviteAsync(joueur) end)
		demande = false
		if not (ok and peut) then
			P.toast("You can't send invites right now", false)
			return
		end
		local okP = pcall(function() SocialService:PromptGameInvite(joueur) end)
		if not okP then P.toast("You can't send invites right now", false) end
	end)
end

-- LIKE et FAVORI dits par le joueur (on ne peut pas vérifier : on le lui dit)
local function etapeFaite(quoi)
	task.spawn(function()
		local ok, msg = Et.action("Soutien", quoi)
		if not ok then P.toast(tostring(msg or "Error"), false) end
	end)
end
local function direQueCestFait(quoi, titre, texte)
	P.confirmer(titre, texte, "IT'S DONE", function() etapeFaite(quoi) end)
end
local function aimer()
	direQueCestFait("like", "LIKE", C.SOUTIEN.LIKE_COMPTE and "On the game's Roblox page, press the thumbs up. We can't check it from here: tell us when it's done."
		or "On the game's Roblox page, press the thumbs up. Thank you for your support!")
end
-- FAVORI : la fenêtre officielle de Roblox. Pas de réponse utile (refusée par Roblox, déjà en favori) : l'explication
local favoriDemande = nil
local function favoriALaMain()
	direQueCestFait("favori", "FAVORITE", "On the game's Roblox page, press the star to add it to your favorites, then tell us when it's done.")
end
local function mettreEnFavori()
	if favoriDemande then return end
	local jeton = {}
	favoriDemande = jeton
	local ok = pcall(function() AvatarEditorService:PromptSetFavorite(game.PlaceId, Enum.AvatarItemType.Asset, true) end)
	if not ok then
		favoriDemande = nil
		favoriALaMain()
		return
	end
	task.delay(30, function() if favoriDemande == jeton then favoriDemande = nil end end)
end
AvatarEditorService.PromptSetFavoriteCompleted:Connect(function(resultat)
	if not favoriDemande then return end
	favoriDemande = nil
	if resultat == Enum.AvatarPromptResult.Success then
		etapeFaite("favori")
	elseif resultat == Enum.AvatarPromptResult.Failed then
		favoriALaMain()
	end
end)

---------------------------------------------------------------------------
-- LE MENU
---------------------------------------------------------------------------
local ETAPES = {
	like = { titre = "LIKE", bouton = "LIKE", image = "amis_pouce", texte = "Give the game a thumbs up on its Roblox page.", surClic = aimer },
	favori = { titre = "FAVORITE", bouton = "FAVORITE", image = "amis_etoile", texte = "Add the game to your favorites.", surClic = mettreEnFavori },
	ami = { titre = "INVITE A FRIEND", bouton = "INVITE", image = "menu_amis", surClic = inviter,
		texte = "Your friend must be new to Six Shots, join from your invite and finish a first match." },
}

local function texteAjuste(parent, props, max)
	local t = S.texte(parent, props)
	t.TextScaled = true
	t.TextWrapped = true
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = 9
	c.Parent = t
	S.contourTexte(t, 1.6, S.ENCRE, 0)
	return t
end

local function construire(contenu)
	construit = true
	local gauche = Enum.TextXAlignment.Left
	-- en haut : ce qu'on gagne (la caisse, la règle, le compte)
	local haut = S.encart(contenu, { Name = "Caisse", Size = UDim2.new(1, 0, 0.29, -6) })
	local im = S.cadre(haut, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 18, 0.5, 0), Size = UDim2.fromScale(0.86, 0.86), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1 })
	S.image(im, { Size = UDim2.fromScale(1, 1), Image = S.img("caisse_" .. C.SOUTIEN.CAISSE) or "", ScaleType = Enum.ScaleType.Fit })
	local x = S.tactile() and 152 or 176
	texteAjuste(haut, { Position = UDim2.new(0, x, 0.1, 0), Size = UDim2.new(1, -x - 130, 0.38, 0), TextColor3 = OR, TextXAlignment = gauche,
		Text = C.SOUTIEN.LIKE_COMPTE and "DO ALL 3, GET 1 OUTLAW CRATE!" or "DO BOTH, GET 1 OUTLAW CRATE!" }, 32)
	U.phrase = texteAjuste(haut, { Position = UDim2.new(0, x, 0.52, 0), Size = UDim2.new(1, -x - 130, 0.38, 0), TextColor3 = S.THEME.gris, TextXAlignment = gauche, Text = "" }, 18)
	U.compte = texteAjuste(haut, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -20, 0.5, 0), Size = UDim2.new(0, 100, 0.6, 0), Text = "0 / 3" }, 44)
	-- en bas : les étapes, une carte chacune (le LIKE reste montré même s'il ne compte pas)
	local rang = S.cadre(contenu, { Name = "Etapes", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0.71, -6), BackgroundTransparency = 1 })
	U.cartes = {}
	for i, id in ipairs(C.SOUTIEN.LIKE_COMPTE and { "like", "favori", "ami" } or { "favori", "ami", "like" }) do
		local e = ETAPES[id]
		local k = S.encart(rang, { Name = "Etape_" .. id, Position = UDim2.new((i - 1) / 3, i == 1 and 0 or 5, 0, 0), Size = UDim2.new(1 / 3, (i == 1 or i == 3) and -5 or -10, 1, 0) })
		local trait = S.contour(k, 2, S.ENCRE, 0)
		local zi = S.cadre(k, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.04, 0), Size = UDim2.fromScale(0.34, 0.34), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1 })
		local image = S.image(zi, { Size = UDim2.fromScale(1, 1), Image = S.img(e.image) or "", ScaleType = Enum.ScaleType.Fit })
		texteAjuste(k, { Position = UDim2.new(0, 12, 0.39, 0), Size = UDim2.new(1, -24, 0.12, 0), Text = e.titre }, 26)
		texteAjuste(k, { Position = UDim2.new(0, 14, 0.52, 0), Size = UDim2.new(1, -28, 0.24, 0), TextColor3 = S.THEME.gris,
			Text = (id == "like" and not C.SOUTIEN.LIKE_COMPTE) and "Enjoying the game? A thumbs up helps us. It doesn't count for the crate." or e.texte }, 17)
		local pos = { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0.19, 0), TextSize = S.tactile() and 20 or 24 }
		local b = S.boutonVert(k, e.bouton, pos)
		b.Activated:Connect(function() e.surClic() end)
		pos.TextSize = nil
		pos.Text, pos.TextColor3, pos.Visible = "DONE", VERT, false
		U.cartes[id] = { carte = k, trait = trait, image = image, bouton = b, fait = texteAjuste(k, pos, 28) }
	end
end

local function maj()
	if not construit then return end
	local f = faites()
	for id, c in pairs(U.cartes) do
		local ok = f[id] == true or (f.recu == true and (id ~= "like" or C.SOUTIEN.LIKE_COMPTE))
		c.bouton.Visible = not ok
		c.fait.Visible = ok
		c.trait.Color = ok and VERT or S.ENCRE
		c.trait.Thickness = ok and 3 or 2
	end
	local n, max = nombre()
	U.compte.Text = n .. " / " .. max
	U.compte.TextColor3 = n >= max and VERT or BLANC
	U.phrase.Text = f.recu == true and "Crate received. Thank you for your support!"
		or "Once per account. Your steps are saved, and your friend counts even if you are offline."
end

---------------------------------------------------------------------------
-- LE STAND DU LOBBY (modèle posé par le serveur ; absent : le menu marche quand même)
---------------------------------------------------------------------------
local function police(famille, poids)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/" .. famille .. ".json", poids)
	return ok and f or Font.fromEnum(Enum.Font.GothamBold)
end

local Stand = {}

local function installerStand(lobby)
	local stand = lobby:WaitForChild("Stand_Amis", 60)
	if not stand then return end
	Stand.modele = stand
	-- le texte du panneau (traduit comme les autres : textes anglais connus du dictionnaire)
	local pan = stand:WaitForChild("Panneau_Texte", 20)
	if pan then
		local g = Instance.new("SurfaceGui")
		g.Name = "TexteAmis"
		g.Face = Enum.NormalId[pan:GetAttribute("Face") or "Front"]
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		g.PixelsPerStud = 60
		g.LightInfluence = 0
		g.Brightness = 1.05
		g.MaxDistance = 140
		g.Parent = pan
		local function txt(texte, y, h, couleur, f)
			local t = Instance.new("TextLabel")
			t.BackgroundTransparency = 1
			t.AnchorPoint = Vector2.new(0.5, 0)
			t.Position = UDim2.fromScale(0.5, y)
			t.Size = UDim2.fromScale(0.92, h)
			t.FontFace = f
			t.TextScaled = true
			t.TextColor3 = couleur
			t.Text = texte
			t.Parent = g
			return t
		end
		local titre, fine = police("Montserrat", Enum.FontWeight.Bold), police("BuilderSans", Enum.FontWeight.Bold)
		txt("FREE CRATE", 0.08, 0.32, Color3.fromRGB(255, 243, 226), titre)
		txt(C.SOUTIEN.LIKE_COMPTE and "3 QUICK STEPS" or "2 QUICK STEPS", 0.42, 0.22, Color3.fromRGB(236, 206, 146), titre)
		Stand.compte = txt("0 / 3", 0.67, 0.25, BLANC, fine)
	end
	-- les symboles qui flottent, la vraie OUTLAW CRATE en réduction
	Stand.symboles = {}
	for i, nom in ipairs({ "Symbole_Pouce", "Symbole_Amis", "Symbole_Etoile" }) do
		local p = stand:FindFirstChild(nom)
		if p and p:IsA("BasePart") then table.insert(Stand.symboles, { p = p, cf = p.CFrame, phase = i * 2.1 }) end
	end
	Stand.neons = {}
	-- le stand a été modélisé avec 5 cartouches : celles du milieu servent (une par étape), les autres restent éteintes
	for i = 1, 5 do Stand.neons[i] = stand:FindFirstChild("Neon_Cartouche_" .. i) end
	local socle = stand:FindFirstChild("Marqueur_Socle_Caisse", true)
	local src = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	src = src and src:FindFirstChild(C.SOUTIEN.CAISSE)
	if socle and src then
		local m = src:Clone()
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") then
				d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.CastShadow = true, false, false, false, false
				if string.sub(d.Name, 1, 9) == "Marqueur_" then d.Transparency = 1 end
			end
		end
		local _, taille = m:GetBoundingBox()
		m:ScaleTo(m:GetScale() * 1.9 / math.max(taille.X, taille.Z))
		local cf2, t2 = m:GetBoundingBox()
		Stand.caisse, Stand.decal = m, cf2:ToObjectSpace(m:GetPivot())
		Stand.pied = socle.Position + Vector3.new(0, t2.Y / 2, 0)
		m:PivotTo(CFrame.new(Stand.pied) * Stand.decal)
		m.Name = "Caisse"
		m.Parent = stand
	end
	local function majJauge()
		local n, max = nombre()
		if Stand.compte then Stand.compte.Text = n .. " / " .. max end
		for i, p in pairs(Stand.neons) do
			local allume = i >= 2 and i <= 1 + n
			p.Material = allume and Enum.Material.Neon or Enum.Material.SmoothPlastic
			p.Color = allume and Color3.fromRGB(72, 184, 255) or Color3.fromRGB(62, 64, 74)
		end
	end
	Stand.maj = majJauge
	majJauge()
	local cumul = 0
	RunService.Heartbeat:Connect(function(dt)
		cumul += dt
		if cumul < 1 / 30 then return end
		cumul = 0
		if not ctx.dansLobby() or not stand.Parent then return end
		local cam = workspace.CurrentCamera
		if not cam or (cam.CFrame.Position - stand:GetPivot().Position).Magnitude > 130 then return end
		local t = os.clock()
		for _, s in ipairs(Stand.symboles) do
			s.p.CFrame = (s.cf + Vector3.new(0, 0.16 * math.sin(t * 1.5 + s.phase), 0)) * CFrame.Angles(0, 0.32 * math.sin(t * 0.8 + s.phase), 0)
		end
		if Stand.caisse then Stand.caisse:PivotTo(CFrame.new(Stand.pied) * CFrame.Angles(0, t * 0.6, 0) * Stand.decal) end
	end)
end

---------------------------------------------------------------------------
-- UN AMI EST VENU, OU LA CAISSE EST GAGNÉE (« soutien » passe avant « ami » : la caisse arrive avec la dernière étape)
---------------------------------------------------------------------------
local function feter(quoi)
	S.son("Reclamer")
	P.toast(quoi == "soutien" and "Thank you for your support: +1 OUTLAW CRATE!" or "Your friend finished a first match!", true)
end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	if not C.SOUTIEN then return end
	P.enregistrer("amis", { titre = "FREE CRATE", icone = "menu_amis", largeur = 980, hauteur = 640, couleur = VERT, construire = construire, ouvrir = maj })
	Et.surChange(function()
		if construit and P.ouvert() == "amis" then maj() end
		if Stand.maj then pcall(Stand.maj) end
	end)
	for _, quoi in ipairs({ "ami", "soutien" }) do
		Et.surEvt(quoi, function()
			if ctx.dansLobby() then feter(quoi) elseif enAttente ~= "soutien" then enAttente = quoi end
		end)
	end
	ctx.surMode(function(enLobby)
		if enLobby and enAttente then
			local quoi = enAttente
			enAttente = nil
			task.delay(4, feter, quoi)
		end
	end)
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if lobby then
			local ok, err = pcall(installerStand, lobby)
			if not ok then warn("[LOBBY] stand des amis : " .. tostring(err)) end
		end
	end)
end

return M
