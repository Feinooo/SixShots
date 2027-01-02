--[[
	SIX SHOTS — LOBBY : LES BUNDLES (ModuleScript, enfant du LocalScript ClientLobby) — 2027-01-02, demande du user
	Un Sheriff ET son couteau, d'un seul achat en Robux, rien d'aléatoire (liste et prix : LobbyCommun, C.BUNDLES). Ici :
	  - LE STAND du lobby, chez ce joueur seulement (collisions comprises) : le modèle ReplicatedStorage.StandBundles posé sur
	    workspace.Lobby.Marqueurs.Stand_Bundles, tant que Et.bundles() n'est pas vide ; retiré en match. Sur chaque socle, les deux
	    vraies armes flottent et tournent, l'anneau prend la couleur de la rareté, la plaque dit nom, rareté, prix (ou OWNED).
	    Modèle ou marqueur absent : pas de stand, tout le reste marche.
	  - POUR Y ENTRER : une invite par socle (touche E, bouton X de la manette, ou toucher l'invite), ou un clic / toucher sur le socle.
	  - L'ÉCRAN BUNDLE (panneau « bundles ») : ctx.ouvrir("bundles", { id = "Andromeda" }). Les deux armes, VIEW (vitrine), les autres
	    bundles, les caisses où les armes sortent aussi, le prix. S'il a déjà une moitié, c'est écrit AVANT l'achat.
	  - M.acheter(id) : le seul chemin d'achat d'un bundle (ce panneau ET la boutique).
	Contrat : docs/skins_v3/CONTRAT_BUNDLES.md ; compte rendu et textes : docs/skins_v3/bundles/.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local M = {}
local joueur = Players.LocalPlayer
local ctx, C, S, Et, P, D, Pret

local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 196, 40)
local VERT = Color3.fromRGB(110, 215, 45)
-- le monde 3D a SA DA (docs/lobby_v5/DA.md) : Montserrat / Builder Sans, graphite, champagne
local BLANC_CHAUD = Color3.fromRGB(255, 243, 226)
local CHAMPAGNE = Color3.fromRGB(205, 175, 125)
local GRAPHITE = Color3.fromRGB(33, 36, 45)
local LED = Color3.fromRGB(255, 214, 170)        -- filets fixes du stand (Neon_Led)
local SOCLE_ETEINT = Color3.fromRGB(70, 68, 66)  -- anneau d'un socle sans bundle

local GROUPE = "bundles"       -- groupe d'animation du panneau (BoutiqueDeco, D.garder)
local TOUCHE_CLAVIER, TOUCHE_MANETTE = Enum.KeyCode.E, Enum.KeyCode.ButtonX
local PORTEE_INVITE = 9        -- studs, depuis l'avant du socle
local PORTEE_CLIC = 40         -- comme les présentoirs (Monde.lua)
local VUE_MAX = 120            -- au-delà, les armes ne bougent plus
local CADENCE = 1 / 30
-- les armes exposées (studs) : longueur et hauteur au plus ; cote = socles de gauche et de droite (moins de place pour tourner)
local EXPO = { Sheriff = { long = 3.25, haut = 1.75 }, Knife = { long = 2.75, haut = 1.4 }, cote = 0.93, ecart = 0.24, total = 2.8, descente = 0.26 }
-- ANDROMEDA est une galaxie : la carte émissive de ses pièces ne descend pas sous cette force sur le stand, et ses étincelles sont ses étoiles
local LUEUR_MIN = { Andromeda = 0.9 }
local ETOILES = { Andromeda = { texture = "rbxassetid://101736572569301", rythme = 4 } }
local TEXTURE_ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds"

-- Le modèle (blender/lobby/stand_bundles, repère du stand : origine au sol, avant vers -Z, droite = +X).
-- Les plaques sont penchées : la boîte d'un MeshPart reste droite, donc plus grosse que la plaque. Attribut « Inclinaison » (degrés) sur
-- la pièce pour changer.
local INCLINAISON, EPAISSEUR_PLAQUE = 32, 0.042
-- Collisions si le modèle n'apporte pas ses propres boîtes (pièces nommées « Collision... ») : { centre, taille, lacet en degrés }
local COLLISIONS = {
	{ Vector3.new(0, 0.17, 0.657), Vector3.new(12.2, 0.34, 3.686), 0 },
	{ Vector3.new(0, 0.17, -1.501), Vector3.new(9.4, 0.34, 0.63), 0 },
	{ Vector3.new(0, 0.17, -2.011), Vector3.new(5.8, 0.34, 0.389), 0 },
	{ Vector3.new(0, 3.9, 1.86), Vector3.new(12.1, 7.12, 1.12), 0 },
	{ Vector3.new(0, 3.32, -0.42), Vector3.new(2.42, 5.96, 2.42), 0 },
	{ Vector3.new(0, 3.32, -0.42), Vector3.new(2.42, 5.96, 2.42), 45 },
	{ Vector3.new(3.92, 3.32, 0.15), Vector3.new(2.16, 5.96, 2.16), 0 },
	{ Vector3.new(3.92, 3.32, 0.15), Vector3.new(2.16, 5.96, 2.16), 45 },
	{ Vector3.new(-3.92, 3.32, 0.15), Vector3.new(2.16, 5.96, 2.16), 0 },
	{ Vector3.new(-3.92, 3.32, 0.15), Vector3.new(2.16, 5.96, 2.16), 45 },
	{ Vector3.new(0, 0.85, -1.979), Vector3.new(2.44, 1.019, 0.878), 0 },
	{ Vector3.new(3.92, 0.756, -1.253), Vector3.new(2.24, 0.831, 0.806), 0 },
	{ Vector3.new(-3.92, 0.756, -1.253), Vector3.new(2.24, 0.831, 0.806), 0 },
}

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props or {}) do o[k] = v end
	o.Parent = parent
	return o
end

local function police(famille, poids)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/" .. famille .. ".json", poids)
	return ok and f or Font.fromEnum(Enum.Font.GothamBold)
end

-- pièce de service, invisible, sans collision
local function support(nom, cf, taille, parent)
	return nouveau("Part", { Name = nom, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1,
		Size = taille or Vector3.new(0.2, 0.2, 0.2), CFrame = cf }, parent)
end

-- son produit Roblox est-il en vente ? (pas d'ID : COMING SOON)
local function enVente(b)
	local id = C.ID_PRODUITS[b.cle]
	return id ~= nil and id ~= 0
end

-- rien ne s'ouvre pendant une caisse, un vote, un échange, une fête, la vitrine ou un autre menu (gardes d'ouvrirVitrine, Monde.lua)
local ECRANS = { "UIOuverte", "VitrineOuverte", "FeteOuverte", "OuvertureCaisse", "EchangeOuvert", "ChoixDepartOuvert", "ReglagesLobby" }
local function libre()
	if not ctx.dansLobby() or P.ouvert() ~= nil or ctx.gui:FindFirstChild("Confirmation") then return false end
	if ctx.enAttente() and ReplicatedStorage:GetAttribute("Etat") == "Vote" then return false end
	for _, a in ipairs(ECRANS) do
		if joueur:GetAttribute(a) == true then return false end
	end
	local ouv = ctx.modules.Ouverture
	if ouv and type(ouv.enCours) == "function" then
		local ok, oc = pcall(ouv.enCours)
		if ok and oc then return false end
	end
	return true
end

-- depuis le stand : l'écran de ce bundle (un clic et l'invite au même moment ne l'ouvrent qu'une fois)
local dernierClic = 0
local function aller(id)
	if os.clock() - dernierClic < 0.6 or not libre() then return end
	dernierClic = os.clock()
	ctx.ouvrir("bundles", { id = id })
end

---------------------------------------------------------------------------
-- L'ACHAT
---------------------------------------------------------------------------
-- HONNÊTE : il a déjà UNE moitié, il doit savoir qu'elle arrivera en double. nil s'il n'en a aucune (ou les deux : plus rien à vendre)
function M.note(b)
	local aSheriff, aCouteau = Et.moities(b)
	if aSheriff == aCouteau then return nil end
	return aSheriff and "You already have this SHERIFF. You will get a second one, to trade or sell."
		or "You already have this KNIFE. You will get a second one, to trade or sell."
end

-- (le bouton choisi de la manette va dans cette fenêtre ; il revient au panneau à sa fermeture)
local function choisirManette(bouton)
	if bouton and UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		pcall(function() GuiService.SelectedObject = bouton end)
	end
end

local achatEnCours = false
local confirmation = nil
function M.acheter(id)
	local b = C.BUNDLE[id]
	if not b or achatEnCours then return end
	local aSheriff, aCouteau = Et.moities(b)
	if aSheriff and aCouteau then
		P.toast("You already own it!", false)
		return
	end
	local function payer()
		if achatEnCours then return end
		achatEnCours = true
		task.spawn(function() -- (le serveur vérifie, puis ouvre la fenêtre d'achat de Roblox)
			local ok, res, msg = pcall(Et.acheter, b.cle)
			achatEnCours = false
			if not ok then warn("[LOBBY] bundle " .. b.id .. " : " .. tostring(res)) end
			if not (ok and res) then P.toast(ok and tostring(msg or "Error") or "Error", false) end
		end)
	end
	local note = M.note(b)
	if not note then
		payer()
		return
	end
	local avant, menu = GuiService.SelectedObject, P.ouvert()
	confirmation = P.confirmer("YOU ALREADY HAVE HALF", note, "BUY", payer)
	local boutons = {}
	for _, d in ipairs(confirmation:GetDescendants()) do
		if d:IsA("TextButton") then table.insert(boutons, d) end
	end
	choisirManette(boutons[#boutons]) -- (le dernier créé : BUY)
	confirmation.Destroying:Once(function()
		if avant and avant.Parent and menu and P.ouvert() == menu then choisirManette(avant) end
	end)
end

---------------------------------------------------------------------------
-- L'INVITE (une seule à l'écran, au-dessus du socle le plus proche) : la bonne touche selon ce qu'il a en main
-- Dans PlayerGui (Adornee = le socle) : traduite comme les autres textes, et son bouton répond au doigt.
---------------------------------------------------------------------------
local I = { place = nil }

local function construireInvite()
	local g = nouveau("BillboardGui", { Name = "InviteBundle", AlwaysOnTop = true, Active = true, ResetOnSpawn = false, LightInfluence = 0, Enabled = false,
		ClipsDescendants = false, MaxDistance = 60, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Size = UDim2.fromOffset(250, 58) }, joueur:WaitForChild("PlayerGui"))
	local b = nouveau("TextButton", { Name = "Invite", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -8, 1, -8),
		BackgroundColor3 = GRAPHITE, BackgroundTransparency = 0.08, BorderSizePixel = 0, Text = "", AutoButtonColor = false, Selectable = false }, g)
	nouveau("UICorner", { CornerRadius = UDim.new(0, 14) }, b)
	I.bord = nouveau("UIStroke", { Thickness = 2, Color = CHAMPAGNE, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
	I.echelle = nouveau("UIScale", {}, b)
	-- la touche : une lettre dans sa case, le bouton de la manette, ou un doigt
	local z = nouveau("Frame", { Name = "Touche", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 8, 0.5, 0), Size = UDim2.fromScale(0.72, 0.72),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = BLANC_CHAUD, BorderSizePixel = 0 }, b)
	nouveau("UICorner", { CornerRadius = UDim.new(0.22, 0) }, z)
	I.case = z
	I.lettre = nouveau("TextLabel", { Name = "Lettre", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, FontFace = police("Montserrat", Enum.FontWeight.Bold),
		TextColor3 = GRAPHITE, TextSize = 24, Text = "" }, z)
	I.image = nouveau("ImageLabel", { Name = "Image", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit }, z)
	local function ligne(nom, y, h, taille, couleur, f)
		local t = nouveau("TextLabel", { Name = nom, Position = UDim2.new(0, 60, y, 0), Size = UDim2.new(1, -72, h, 0), BackgroundTransparency = 1, FontFace = f,
			TextColor3 = couleur, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, Text = "" }, b)
		nouveau("UITextSizeConstraint", { MaxTextSize = taille, MinTextSize = 9 }, t)
		return t
	end
	I.action = ligne("Action", 0.1, 0.44, 21, BLANC_CHAUD, police("Montserrat", Enum.FontWeight.Bold))
	I.nom = ligne("Nom", 0.55, 0.33, 15, BLANC_CHAUD, police("BuilderSans", Enum.FontWeight.Bold))
	b.Activated:Connect(function()
		if I.place then aller(I.place.b.id) end
	end)
	I.gui = g
end

-- la touche à montrer (rejouée si on passe du clavier à la manette ou au doigt devant le stand)
local function majTouche()
	if not (I.gui and I.gui.Parent) then return end
	local entree = UserInputService.PreferredInput
	local img = nil
	if entree == Enum.PreferredInput.Gamepad then
		local ok, r = pcall(function() return UserInputService:GetImageForKeyCode(TOUCHE_MANETTE) end)
		img = ok and r ~= "" and r or nil
	elseif entree == Enum.PreferredInput.Touch then
		img = "rbxasset://textures/ui/Controls/TouchTapIcon.png"
	end
	I.image.Visible = img ~= nil
	I.image.Image = img or ""
	I.case.BackgroundTransparency = img and 1 or 0
	I.lettre.Visible = img == nil
	local lettre = entree == Enum.PreferredInput.Gamepad and "X" or nil
	if not lettre then
		local ok, r = pcall(function() return UserInputService:GetStringForKeyCode(TOUCHE_CLAVIER) end)
		lettre = ok and r ~= "" and r or "E"
	end
	I.lettre.Text = lettre
	-- taille en vrais pixels : au doigt, jamais moins de 44 de haut
	local cam = workspace.CurrentCamera
	local k = math.clamp(S.Ecran.menus(cam and cam.ViewportSize or Vector2.new(1280, 720)) * 1.15, 0.9, 1.2)
	I.gui.Size = UDim2.fromOffset(math.floor(250 * k), math.floor(58 * k))
end

local function montrerInvite(pl)
	if not (I.gui and I.gui.Parent) then construireInvite() end
	I.place = pl
	I.gui.Adornee = pl.invite.Parent
	local coul = S.couleurRarete(pl.b.rarete)
	I.bord.Color = coul
	I.action.Text = "VIEW"
	I.nom.Text = pl.b.nom .. " BUNDLE"
	I.nom.TextColor3 = coul:Lerp(BLANC, 0.35)
	majTouche()
	I.gui.Enabled = true
	I.echelle.Scale = 0.8
	S.tween(I.echelle, 0.16, { Scale = 1 }, Enum.EasingStyle.Back)
end
local function cacherInvite(pl)
	if pl ~= nil and I.place ~= pl then return end -- (celle du socle d'à côté vient de la remplacer)
	I.place = nil
	if I.gui then
		I.gui.Enabled = false
		I.gui.Adornee = nil
	end
end

---------------------------------------------------------------------------
-- LE STAND
---------------------------------------------------------------------------
local panne = nil -- la liste pour laquelle le stand n'a pas pu être posé (modèle mal fait : on n'insiste pas)
local E = nil -- le stand posé : { sig, dossier, modele, sol (repère du stand), conns, places = { { b, cf, invite, paire... } } }

-- taille d'une pièce le long des axes du repère rel
local function etendue(rel, s)
	local x, y, z = rel.RightVector, rel.UpVector, rel.LookVector
	return Vector3.new(math.abs(x.X) * s.X + math.abs(y.X) * s.Y + math.abs(z.X) * s.Z, math.abs(x.Y) * s.X + math.abs(y.Y) * s.Y + math.abs(z.Y) * s.Z,
		math.abs(x.Z) * s.X + math.abs(y.Z) * s.Y + math.abs(z.Z) * s.Z)
end

-- un écran (SurfaceGui) posé juste devant la face avant d'une pièce plate, droite ou penchée vers l'arrière de « incl » degrés
local function ecran(e, piece, incl, parStud)
	local a = math.rad(tonumber(piece:GetAttribute("Inclinaison")) or incl)
	local rel = e.sol:ToObjectSpace(piece.CFrame)
	local t = etendue(rel, piece.Size)
	local ep = a == 0 and t.Z or EPAISSEUR_PLAQUE
	local h = a == 0 and t.Y or (t.Y - ep * math.sin(a)) / math.cos(a)
	local f = support("Ecran_" .. piece.Name, e.sol * CFrame.new(rel.Position) * CFrame.Angles(a, 0, 0) * CFrame.new(0, 0, -(ep / 2 + 0.02)),
		Vector3.new(t.X, math.max(h, 0.1), 0.02), e.dossier)
	return nouveau("SurfaceGui", { Name = "EcranBundle", Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = parStud,
		LightInfluence = 0, Brightness = 1.05, MaxDistance = 130, Active = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, f)
end

local function texteMonde(parent, txt, pos, taille, couleur, f, max)
	local t = nouveau("TextLabel", { BackgroundTransparency = 1, Position = pos, Size = taille, FontFace = f, TextScaled = true, TextColor3 = couleur, Text = txt }, parent)
	if max then nouveau("UITextSizeConstraint", { MaxTextSize = max, MinTextSize = 6 }, t) end
	return t
end

-- la plaque d'un socle : nom ; rareté à gauche, prix (ou OWNED) à droite
local function construirePlaque(e, pl, piece)
	local g = ecran(e, piece, INCLINAISON, 110)
	local gras = police("Montserrat", Enum.FontWeight.Bold)
	texteMonde(g, pl.b.nom, UDim2.fromScale(0.04, 0.05), UDim2.fromScale(0.92, 0.5), BLANC_CHAUD, gras)
	local r = C.RARETE[pl.b.rarete]
	local t = texteMonde(g, r and r.nom or pl.b.rarete, UDim2.fromScale(0.05, 0.58), UDim2.fromScale(0.5, 0.33), S.couleurRarete(pl.b.rarete):Lerp(BLANC, 0.3), gras, 24)
	t.TextXAlignment = Enum.TextXAlignment.Left
	pl.prix = nouveau("Frame", { Name = "Prix", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(0.95, 0.56), Size = UDim2.fromScale(0.45, 0.37), BackgroundTransparency = 1 }, g)
	local l = S.liste(pl.prix, 4, true, Enum.HorizontalAlignment.Right)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local ic = D.iconeRobux(pl.prix, 23, { LayoutOrder = 1, ImageColor3 = BLANC_CHAUD })
	nouveau("TextLabel", { LayoutOrder = 2, BackgroundTransparency = 1, Size = UDim2.fromScale(0, 1), AutomaticSize = Enum.AutomaticSize.X, FontFace = gras, TextSize = 27,
		TextColor3 = BLANC_CHAUD, Text = (ic and "" or "R$ ") .. C.formater(Et.prixRobux(pl.b.cle)) }, pl.prix)
	pl.etat = texteMonde(g, "", UDim2.fromScale(0.5, 0.58), UDim2.fromScale(0.45, 0.33), VERT, gras, 24)
	pl.etat.TextXAlignment = Enum.TextXAlignment.Right
end

local function peindrePlaques()
	for _, pl in ipairs(E and E.places or {}) do
		if pl.etat then
			local aSheriff, aCouteau = Et.moities(pl.b)
			local txt = (aSheriff and aCouteau and "OWNED") or (not enVente(pl.b) and "COMING SOON") or nil
			if pl.vu ~= (txt or "prix") then
				pl.vu = txt or "prix"
				pl.prix.Visible = txt == nil
				pl.etat.Visible = txt ~= nil
				pl.etat.Text = txt or ""
				pl.etat.TextColor3 = txt == "OWNED" and VERT or CHAMPAGNE
			end
		end
	end
end

-- les cartes émissives d'une arme (la galaxie d'ANDROMEDA) : au moins « mini », seulement les pièces qui ont vraiment une carte et
-- qui brillent déjà au repos (force 0 = éteinte exprès : le fil de BLACKTHORN ne rougit qu'à 5 kills)
local function allumer(m, mini)
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("SurfaceAppearance") then
			pcall(function()
				if (d :: any).EmissiveMaskContent.SourceType ~= Enum.ContentSourceType.None and (d :: any).EmissiveStrength > 0 and (d :: any).EmissiveStrength < mini then
					(d :: any).EmissiveStrength = mini
				end
			end)
		end
	end
end

-- une arme prête à exposer (mêmes outils que les présentoirs du lobby) : canon / lame vers +X, dessus vers +Y, pivot au centre.
-- Renvoie le modèle et sa hauteur, ou nil (modèle pas encore là)
local function arme(genre, id, k)
	local o = ctx.modules.Monde and ctx.modules.Monde.outils
	if not o then return nil end
	local src = o.modeleArme(id, genre)
	local m = src and o.copieArme(src)
	if not m then return nil end
	o.orienterArme(m, src)
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then p.CastShadow = false end
	end
	local _, t = m:GetBoundingBox()
	local e = math.min(EXPO[genre].long * k / math.max(t.X, 0.05), EXPO[genre].haut * k / math.max(t.Y, 0.05))
	m:ScaleTo(m:GetScale() * e)
	return m, t.Y * e
end

-- le Sheriff au-dessus, son couteau dessous, dans un seul modèle qui tourne d'un bloc. Il manque une des deux armes : faux, on réessaiera ;
-- dernier = true : celle qui est là est montrée quand même
local function exposer(e, pl, dernier)
	local k = pl.i == 1 and 1 or EXPO.cote
	local s, hs = arme("Sheriff", pl.b.sheriff, k)
	local c, hc = arme("Knife", pl.b.couteau, k)
	if not (s and c) and not (dernier and (s or c)) then
		if s then s:Destroy() end
		if c then c:Destroy() end
		return false
	end
	hs, hc = hs or 0, hc or 0
	local total = hs + hc + ((s and c) and EXPO.ecart or 0)
	if total > EXPO.total then
		local r = EXPO.total / total
		if s then s:ScaleTo(s:GetScale() * r) end
		if c then c:ScaleTo(c:GetScale() * r) end
		hs, hc, total = hs * r, hc * r, EXPO.total
	end
	local paire = Instance.new("Model")
	paire.Name = "Paire"
	local penche = CFrame.Angles(0, 0, math.rad(5)) -- un peu levés : plus vivant qu'à plat
	if s then
		s:PivotTo(CFrame.new(0, total / 2 - hs / 2, 0) * penche)
		s.Parent = paire
	end
	if c then
		c:PivotTo(CFrame.new(0, hc / 2 - total / 2, 0) * penche)
		c.Parent = paire
	end
	if LUEUR_MIN[pl.b.id] then allumer(paire, LUEUR_MIN[pl.b.id]) end
	paire.WorldPivot = CFrame.identity
	paire:PivotTo(pl.cf)
	paire.Parent = e.dossier
	pl.paire = paire
	return true
end

-- les armes arrivent une par une (pas de saccade au retour d'un match), dès que leurs textures sont là
local function armer(e)
	for essai = 1, 5 do
		local manque = false
		for _, pl in ipairs(e.places) do
			if not pl.paire then
				pcall(Pret.attendre, "Sheriff", pl.b.sheriff, 6)
				if E ~= e then return end
				pcall(Pret.attendre, "Knife", pl.b.couteau, 6)
				if E ~= e then return end
				local ok, r = pcall(exposer, e, pl, essai == 5)
				if not ok then warn("[LOBBY] stand des bundles (" .. pl.b.id .. ") : " .. tostring(r)) end
				if not (ok and r) then manque = true end
				task.wait(0.1)
				if E ~= e then return end
			end
		end
		if not manque then return end
		task.wait(3 * essai)
		if E ~= e then return end
	end
end

local function installerPlace(e, i, b)
	local m = e.modele
	local mk = m:FindFirstChild("Marqueur_Arme_" .. i, true)
	if not mk then return end
	local pos = e.sol:PointToObjectSpace(mk:IsA("Attachment") and mk.WorldPosition or mk.Position)
	local coul = S.couleurRarete(b.rarete)
	local pl = { i = i, b = b, phase = i * 2.1, cf = e.sol * CFrame.new(pos - Vector3.new(0, EXPO.descente, 0)) }
	local neon = m:FindFirstChild("Neon_Socle_" .. i, true)
	if neon then neon.Color = coul end
	local plaque = m:FindFirstChild("Plaque_" .. i, true)
	if plaque then construirePlaque(e, pl, plaque) end
	-- halo : une lumière douce de la rareté, quelques étincelles autour des armes
	local h = support("Halo_" .. i, pl.cf, Vector3.new(3, 2.6, 3), e.dossier)
	pl.lumiere = nouveau("PointLight", { Brightness = 0.8, Range = 9, Shadows = false, Color = coul:Lerp(BLANC, 0.45) }, h)
	local et = ETOILES[b.id]
	nouveau("ParticleEmitter", { Texture = et and et.texture or TEXTURE_ETINCELLE, Rate = et and et.rythme or 1.6, Lifetime = NumberRange.new(0.7, 1.3),
		Speed = NumberRange.new(0.1, 0.4), SpreadAngle = Vector2.new(180, 180), Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.4, 0.3), NumberSequenceKeypoint.new(1, 0) }),
		Transparency = NumberSequence.new(0.1), Color = ColorSequence.new(BLANC, coul:Lerp(BLANC, 0.3)), LightEmission = 1, LightInfluence = 0,
		Rotation = NumberRange.new(0, 90), RotSpeed = NumberRange.new(60, 140), ZOffset = 0.3 }, h)
	-- le clic (souris, doigt) : une boîte autour du socle, de la plaque et des armes ; contour des armes au survol
	local boite = support("Clic_" .. i, e.sol * CFrame.new(pos.X, 3.2, pos.Z - 0.45), Vector3.new(3.5, 5.8, 4), e.dossier)
	boite.CanQuery = true
	local cd = nouveau("ClickDetector", { MaxActivationDistance = PORTEE_CLIC }, boite)
	cd.MouseClick:Connect(function() aller(b.id) end)
	cd.MouseHoverEnter:Connect(function()
		if not pl.paire or not libre() then return end
		e.survol.Adornee = pl.paire
		e.survol.Enabled = true
	end)
	cd.MouseHoverLeave:Connect(function()
		if e.survol.Adornee == pl.paire then e.survol.Enabled = false end
	end)
	-- l'invite, devant le socle, entre la plaque et les armes (Enabled : boucle de peupler)
	local devant = support("Invite_" .. i, e.sol * CFrame.new(pos.X, 1.85, pos.Z - 1.5), nil, e.dossier)
	local pp = nouveau("ProximityPrompt", { Enabled = false, Style = Enum.ProximityPromptStyle.Custom, ActionText = "VIEW", ObjectText = b.nom,
		KeyboardKeyCode = TOUCHE_CLAVIER, GamepadKeyCode = TOUCHE_MANETTE, HoldDuration = 0, MaxActivationDistance = PORTEE_INVITE, RequiresLineOfSight = false,
		ClickablePrompt = true, Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton }, devant)
	pp.PromptShown:Connect(function() montrerInvite(pl) end)
	pp.PromptHidden:Connect(function() cacherInvite(pl) end)
	pp.Triggered:Connect(function() aller(b.id) end)
	pl.invite = pp
	table.insert(e.places, pl)
end

local function demonter()
	local e = E
	if not e then return end
	E = nil
	for _, c in ipairs(e.conns) do c:Disconnect() end
	cacherInvite(nil)
	if I.gui then
		I.gui:Destroy()
		I.gui = nil
	end
	e.dossier:Destroy()
end

local function majInvites(e)
	local oui = libre()
	for _, pl in ipairs(e.places) do
		if pl.invite.Enabled ~= oui then pl.invite.Enabled = oui end
	end
	if not oui then
		cacherInvite(nil)
		e.survol.Enabled = false
	end
end

local function peupler(e, liste)
	local m = e.modele
	local aCollisions = false
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			if string.sub(p.Name, 1, 9) == "Collision" then
				aCollisions = true
				p.CanCollide, p.CanQuery, p.CastShadow, p.Transparency = true, false, false, 1
			else
				p.CanCollide = false
				if string.sub(p.Name, 1, 9) == "Marqueur_" then
					p.Transparency, p.CanQuery = 1, false
				elseif string.sub(p.Name, 1, 5) == "Neon_" then
					local socle = string.sub(p.Name, 1, 11) == "Neon_Socle_"
					p.Material = Enum.Material.Neon
					p.Color = socle and SOCLE_ETEINT or LED
					p.CastShadow = false
				end
			end
		end
	end
	if not aCollisions then
		for _, k in ipairs(COLLISIONS) do
			support("Collision", e.sol * CFrame.new(k[1]) * CFrame.Angles(0, math.rad(k[3]), 0), k[2], e.dossier).CanCollide = true
		end
	end
	m.Parent = e.dossier
	local titre = m:FindFirstChild("Panneau_Titre", true)
	if titre then
		texteMonde(ecran(e, titre, 0, 80), "BUNDLES", UDim2.fromScale(0.05, 0.06), UDim2.fromScale(0.9, 0.88), BLANC_CHAUD, police("Montserrat", Enum.FontWeight.Bold))
	end
	e.survol = nouveau("Highlight", { FillColor = BLANC, FillTransparency = 0.88, OutlineColor = BLANC, OutlineTransparency = 0.1,
		DepthMode = Enum.HighlightDepthMode.Occluded, Enabled = false }, e.dossier)
	for i = 1, math.min(3, #liste) do installerPlace(e, i, liste[i]) end
	-- la vie du stand : 30 images par seconde au plus, rien si la caméra est loin ou regarde ailleurs
	local centre = (e.sol * CFrame.new(0, 3.5, 0)).Position
	local cumul, lent = 0, 0
	table.insert(e.conns, RunService.Heartbeat:Connect(function(dt)
		lent += dt
		if lent >= 0.2 then
			lent = 0
			majInvites(e)
		end
		cumul += dt
		if cumul < CADENCE then return end
		cumul = 0
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vers = centre - cam.CFrame.Position
		if vers.Magnitude > VUE_MAX or (vers.Magnitude > 14 and vers:Dot(cam.CFrame.LookVector) < 0) then return end
		local t = os.clock()
		for _, pl in ipairs(e.places) do
			if pl.paire then
				-- le tour s'attarde sur les deux profils (là où les armes se reconnaissent) et passe vite de face
				local u = t * 0.55 + pl.phase
				pl.paire:PivotTo(pl.cf * CFrame.new(0, 0.1 * math.sin(t * 1.3 + pl.phase), 0) * CFrame.Angles(0, u - 0.36 * math.sin(2 * u), 0))
			end
			pl.lumiere.Brightness = 0.8 + 0.2 * math.sin(t * 1.6 + pl.phase)
		end
	end))
	table.insert(e.conns, UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(majTouche))
end

local function monter(liste, sig)
	local src = ReplicatedStorage:FindFirstChild("StandBundles")
	local mks = workspace:FindFirstChild("Lobby")
	mks = mks and mks:FindFirstChild("Marqueurs")
	local mk = mks and mks:FindFirstChild("Stand_Bundles")
	if not (src and src:IsA("Model") and mk and mk:IsA("BasePart")) then return end -- (pas (encore) là : on réessaie toutes les 2 s)
	local vers = Vector3.new(mk.CFrame.LookVector.X, 0, mk.CFrame.LookVector.Z)
	if vers.Magnitude < 0.01 then vers = -Vector3.zAxis end
	local sol = CFrame.lookAt(mk.Position, mk.Position + vers)
	local m = src:Clone()
	-- le repère du stand dans le modèle : Marqueur_Origine ; sinon le milieu du dessous de sa boîte
	local o = m:FindFirstChild("Marqueur_Origine", true)
	local repere
	if o and (o:IsA("BasePart") or o:IsA("Attachment")) then
		repere = o:IsA("Attachment") and o.WorldCFrame or o.CFrame
	else
		local cf, t = m:GetBoundingBox()
		repere = cf * CFrame.new(0, -t.Y / 2, 0)
	end
	m:PivotTo(sol * repere:ToObjectSpace(m:GetPivot()))
	local dossier = nouveau("Folder", { Name = "LobbyBundlesClient" }, workspace)
	local e = { sig = sig, dossier = dossier, modele = m, sol = sol, conns = {}, places = {} }
	E = e
	local ok, err = pcall(peupler, e, liste)
	if not ok then
		warn("[LOBBY] stand des bundles : " .. tostring(err))
		demonter()
		panne = sig
		return
	end
	task.spawn(armer, e)
end

-- posé, refait ou retiré selon ce que ce joueur peut voir
local function majStand()
	local liste = ctx.dansLobby() and Et.bundles() or {}
	local ids = {}
	for _, b in ipairs(liste) do table.insert(ids, b.id) end
	local sig = table.concat(ids, ",")
	if E and (E.sig ~= sig or not E.dossier.Parent) then demonter() end
	if sig ~= "" and not E and panne ~= sig then monter(liste, sig) end
	peindrePlaques()
end

---------------------------------------------------------------------------
-- L'ÉCRAN BUNDLE
---------------------------------------------------------------------------
local U = {}
local construit = false
local visible = false
local choisi = nil -- id du bundle montré

-- hauteur d'un bouton : au doigt, au moins 44 vrais pixels (l'interface du téléphone est à ~0,6)
local function hauteur(mini)
	if not S.tactile() then return mini end
	local cam = workspace.CurrentCamera
	return math.max(mini, math.ceil(44 / S.Ecran.menus(cam and cam.ViewportSize or Vector2.new(844, 390))))
end

-- texte sur plusieurs lignes qui rétrécit s'il le faut (traductions longues)
local function paragraphe(parent, txt, props, max, couleur)
	local t = S.texte(parent, { Text = txt, TextColor3 = couleur or S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, TextWrapped = true, TextScaled = true })
	S.appliquer(t, props)
	nouveau("UITextSizeConstraint", { MaxTextSize = max, MinTextSize = 8 }, t)
	S.contourTexte(t, 1.2, S.ENCRE, 0)
	return t
end

-- les caisses où ses armes sortent aussi (celles qu'on peut ouvrir en ce moment ; aucune dans un pays où c'est interdit)
local function caissesDe(b)
	local l = {}
	if Et.restreint() then return l end
	for _, c in ipairs(C.CAISSES) do
		if c.prix and not (c.gagnable or c.premiere or c.x2) and (c.evenement ~= "noel" or Et.noelActif()) and type(c.objets) == "table"
			and (table.find(c.objets, b.sheriff) or table.find(c.objets, b.couteau)) then
			table.insert(l, c)
		end
	end
	return l
end

local function voir(id, quelle)
	local V = ctx.modules.Vitrine
	if not (V and type(V.ouvrir) == "function") then return end
	local ok, r = pcall(V.ouvrir, id, { arme = quelle, retour = "bundles", retourArgs = { id = choisi } })
	if not ok then warn("[LOBBY] bundle (vitrine " .. tostring(id) .. ") : " .. tostring(r)) end
	if not ok or r == false then P.toast("Not available", false) end -- (inscrit à la prochaine partie : pas de vitrine)
end

local function construire(contenu)
	construit = true
	local hV = hauteur(76)
	U.hV = hV
	U.scene = S.cadre(contenu, { Name = "Scene", Size = UDim2.new(0.61, -6, 1, -(hV + 12)), BackgroundTransparency = 1 })
	U.vignettes = S.cadre(contenu, { Name = "Vignettes", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(0.61, -6, 0, hV), BackgroundTransparency = 1 })
	local f = S.encart(contenu, { Name = "Infos", Position = UDim2.new(0.61, 6, 0, 0), Size = UDim2.new(0.39, -6, 1, 0) })
	local hA = hauteur(60)
	local haut = S.cadre(f, { Name = "Haut", Position = UDim2.fromOffset(18, 14), Size = UDim2.new(1, -36, 1, -(14 + 12 + hA + 16)), BackgroundTransparency = 1 })
	S.liste(haut, 8)
	U.nom = D.ligne(haut, "", { Name = "Nom", LayoutOrder = 1, Size = UDim2.new(1, 0, 0, 40), TextXAlignment = Enum.TextXAlignment.Left }, 34, 12)
	U.rang = S.cadre(haut, { Name = "Rarete", LayoutOrder = 2, Size = UDim2.new(1, 0, 0, 26), BackgroundTransparency = 1 })
	paragraphe(haut, "You get both, right away. Nothing random.", { Name = "Promesse", LayoutOrder = 3, Size = UDim2.new(1, 0, 0, 40) }, 17)
	-- déjà une moitié : dit ici, avant le prix (et redit avant de payer)
	U.note = S.cadre(haut, { Name = "Moitie", LayoutOrder = 4, Size = UDim2.new(1, 0, 0, 64), BackgroundColor3 = Color3.fromRGB(74, 54, 18), BackgroundTransparency = 0.1, Visible = false })
	S.arrondi(U.note, 10)
	S.contour(U.note, 1.5, OR, 0.2)
	U.noteTexte = paragraphe(U.note, "", { Position = UDim2.fromOffset(12, 6), Size = UDim2.new(1, -24, 1, -12) }, 16, Color3.fromRGB(255, 226, 160))
	local hC = hauteur(84)
	U.caisses = S.cadre(haut, { Name = "Caisses", LayoutOrder = 5, Size = UDim2.new(1, 0, 0, 48 + hC), BackgroundTransparency = 1 })
	D.ligne(U.caisses, "ALSO IN THESE CRATES", { Size = UDim2.new(1, 0, 0, 24), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = S.THEME.dore }, 18, 9)
	D.ligne(U.caisses, "One weapon at a time, by luck.", { Position = UDim2.fromOffset(0, 24), Size = UDim2.new(1, 0, 0, 18), TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = S.THEME.gris }, 14, 8, 1.2)
	U.listeCaisses = S.cadre(U.caisses, { Position = UDim2.fromOffset(0, 48), Size = UDim2.new(1, 0, 0, hC), BackgroundTransparency = 1 })
	U.achat = S.cadre(f, { Name = "Achat", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 18, 1, -16), Size = UDim2.new(1, -36, 0, hA), BackgroundTransparency = 1 })
end

-- ce qui change avec ses armes et les ventes (la 3D n'est pas refaite)
local function majEtat()
	local b = choisi and C.BUNDLE[choisi]
	if not (construit and b and U.bouton) then return end
	local aSheriff, aCouteau = Et.moities(b)
	U.aSheriff.Visible, U.aCouteau.Visible = aSheriff, aCouteau
	local note = M.note(b)
	U.note.Visible = note ~= nil
	if note then U.noteTexte.Text = note end
	local etat = (aSheriff and aCouteau and "OWNED") or (not enVente(b) and "COMING SOON") or nil
	if U.etatVu ~= (etat or "prix") then
		U.etatVu = etat or "prix"
		D.etatPrix(U.bouton, etat)
	end
	-- les caisses (le pays du joueur peut arriver après l'ouverture ; Noël peut finir)
	local l = caissesDe(b)
	local sig = b.id
	for _, c in ipairs(l) do sig ..= "," .. c.id end
	if U.caissesVues ~= sig then
		U.caissesVues = sig
		U.listeCaisses:ClearAllChildren()
		U.caisses.Visible = #l > 0
		for i, c in ipairs(l) do
			local k = S.bouton(U.listeCaisses, { Name = "Caisse_" .. c.id, Position = UDim2.new((i - 1) / #l, i == 1 and 0 or 3, 0, 0), Size = UDim2.new(1 / #l, i == 1 and -3 or -6, 1, 0),
				BackgroundColor3 = S.THEME.carte2, BackgroundTransparency = 0.35, Text = "" })
			S.arrondi(k, 10)
			S.contour(k, 1.5, c.couleur, 0.35)
			S.image(k, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 4), Size = UDim2.new(1, -8, 0.62, -4), Image = S.img("caisse_" .. c.id) or "" })
			local t = paragraphe(k, c.nom, { Position = UDim2.new(0, 4, 0.64, 0), Size = UDim2.new(1, -8, 0.33, 0), TextXAlignment = Enum.TextXAlignment.Center }, 12, BLANC)
			t.Name = "Nom"
			k.Activated:Connect(function() ctx.ouvrir("caisses", { caisse = c.id, cotes = true }) end)
		end
	end
	for id, v in pairs(U.boutonsVignettes or {}) do
		local s, c = Et.moities(C.BUNDLE[id])
		v.ok.Visible = s and c
		v.rarete.Visible = not (s and c)
	end
end

-- une des deux armes, en grand
local function carteArme(b, i, genre, id, mot, quelle, anime)
	local coul = S.couleurRarete(b.rarete)
	local k = D.carte(U.scene, { Name = mot, Position = UDim2.new(i == 1 and 0 or 0.5, i == 1 and 0 or 5, 0, 0), Size = UDim2.new(0.5, -5, 1, 0), couleur = coul, teinte = 0.2,
		reflet = 7 + i, etincelles = b.id == "Andromeda" and 4 or 2, survol = false, groupe = GROUPE })
	local hB = hauteur(46)
	D.ligne(k.corps, mot, { Position = UDim2.fromOffset(14, 10), Size = UDim2.new(1, -28, 0, 26), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 22, 10)
	local ok = S.etiquette(k.corps, "OWNED", VERT, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 10), Visible = false })
	local z = S.cadre(k.corps, { Name = "Arme", Position = UDim2.fromOffset(8, 40), Size = UDim2.new(1, -16, 1, -(40 + hB + 20)), BackgroundTransparency = 1, ZIndex = 2 })
	D.halo(z, coul, { Size = UDim2.fromScale(0.95, 0.95), ZIndex = 1 }, GROUPE, 0.5)
	D.arme3D(z, id, GROUPE, { genre = genre, angle = 16, amplitude = 26, recul = 1.0 })
	local v = S.boutonBleu(k.corps, "VIEW", { Name = "Voir", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = UDim2.new(1, -28, 0, hB), TextSize = 20, ZIndex = 4 })
	S.marge(v, 0, 8, 0, 8)
	S.uneLigne(v, 20, 9)
	v.Activated:Connect(function() voir(id, quelle) end)
	if anime then D.apparaitre(k.cadre, 0.05 * (i - 1)) end
	return ok, v
end

local function choisir(id, anime)
	local b = C.BUNDLE[id]
	if not (construit and b) then return end
	choisi = id
	D.oublier(GROUPE)
	U.scene:ClearAllChildren()
	U.aSheriff, U.voirSheriff = carteArme(b, 1, "Sheriff", b.sheriff, "SHERIFF", "sheriff", anime)
	U.aCouteau = carteArme(b, 2, "Knife", b.couteau, "KNIFE", "couteau", anime)
	U.nom.Text = b.nom
	U.rang:ClearAllChildren()
	local l = S.liste(U.rang, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	S.pastilleRarete(U.rang, b.rarete, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 24) })
	D.ligne(U.rang, "SHERIFF + KNIFE", { LayoutOrder = 2, Size = UDim2.new(1, -120, 1, 0), TextXAlignment = Enum.TextXAlignment.Left }, 18, 8)
	-- le prix : un bouton neuf par bundle
	U.achat:ClearAllChildren()
	U.bouton = D.boutonPrix(U.achat, Et.prixRobux(b.cle), { Name = "Acheter", Size = UDim2.fromScale(1, 1) }, "Vert", "BUY", 26)
	U.etatVu = nil
	U.bouton.Activated:Connect(function()
		if not S.estDesactive(U.bouton) then M.acheter(b.id) end
	end)
	for autre, v in pairs(U.boutonsVignettes or {}) do
		local on = autre == id
		v.bord.Thickness = on and 3 or 1.5
		v.bord.Transparency = on and 0 or 0.6
		v.b.BackgroundTransparency = on and 0.05 or 0.35
	end
	majEtat()
end

-- les autres bundles, en bas : une vignette chacun (aucune s'il n'y en a qu'un : les armes prennent la place)
local function majVignettes(liste)
	local ids = {}
	for _, b in ipairs(liste) do table.insert(ids, b.id) end
	local sig = table.concat(ids, ",")
	if U.sigVignettes == sig then return end
	U.sigVignettes = sig
	U.vignettes:ClearAllChildren()
	U.boutonsVignettes = {}
	local n = #liste
	U.vignettes.Visible = n > 1
	U.scene.Size = UDim2.new(0.61, -6, 1, n > 1 and -(U.hV + 12) or 0)
	if n < 2 then return end
	for i, b in ipairs(liste) do
		local coul = S.couleurRarete(b.rarete)
		local v = S.bouton(U.vignettes, { Name = "Bundle_" .. b.id, Position = UDim2.new((i - 1) / n, i == 1 and 0 or 5, 0, 2), Size = UDim2.new(1 / n, i == 1 and -5 or -10, 1, -4),
			BackgroundColor3 = S.THEME.carte:Lerp(coul, 0.18), BackgroundTransparency = 0.35, Text = "", AutoButtonColor = false })
		S.arrondi(v, 12)
		local bord = S.contour(v, 1.5, coul, 0.6)
		local z = S.cadre(v, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 4, 0.5, 0), Size = UDim2.new(0.36, 0, 0.9, 0), BackgroundTransparency = 1 })
		D.arme3D(z, b.sheriff, nil, { angle = 16, fixe = true })
		D.ligne(v, b.nom, { Position = UDim2.new(0.38, 4, 0.5, -26), Size = UDim2.new(0.62, -12, 0, 26), TextXAlignment = Enum.TextXAlignment.Left }, 18, 8)
		local r = C.RARETE[b.rarete]
		local pos = { Position = UDim2.new(0.38, 4, 0.5, 2), Size = UDim2.new(0.62, -12, 0, 20), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = coul:Lerp(BLANC, 0.3) }
		local rarete = D.ligne(v, r and r.nom or b.rarete, pos, 14, 8, 1.2)
		pos.TextColor3, pos.Visible = VERT, false
		local ok = D.ligne(v, "OWNED", pos, 14, 8, 1.2)
		v.Activated:Connect(function()
			if choisi ~= b.id then choisir(b.id, true) end
		end)
		U.boutonsVignettes[b.id] = { b = v, bord = bord, rarete = rarete, ok = ok }
	end
end

-- manette : on arrive sur le bouton d'achat (sur VIEW s'il n'y a rien à acheter)
local function viserManette()
	if visible and U.bouton then choisirManette(S.estDesactive(U.bouton) and U.voirSheriff or U.bouton) end
end

local function surOuvrir(args)
	visible = true
	local liste = Et.bundles()
	if not construit or #liste == 0 then
		-- rien à montrer (pas encore sortis) : l'écran se referme aussitôt
		task.defer(function()
			if P.ouvert() == "bundles" then P.fermer(true) end
			P.toast("Coming soon", false)
		end)
		return
	end
	local voulu = type(args) == "table" and args.id or choisi
	local id, premier = nil, nil
	for _, b in ipairs(liste) do
		if b.id == voulu then id = b.id end
		if not premier and Et.produitVisible(b.cle) then premier = b.id end
	end
	D.garder(GROUPE, true)
	majVignettes(liste)
	choisir(id or premier or liste[1].id, true)
	task.defer(viserManette)
end

local function surFermer()
	visible = false
	D.garder(GROUPE, false)
	if confirmation and confirmation.Parent then confirmation:Destroy() end
	confirmation = nil
	local o = GuiService.SelectedObject
	if o and U.scene and o:IsDescendantOf(U.scene.Parent) then GuiService.SelectedObject = nil end
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	D = require(script.Parent:WaitForChild("BoutiqueDeco"))
	D.init(S, C)
	Pret = require(ReplicatedStorage:WaitForChild("PretChargement"))
	P.enregistrer("bundles", { titre = "BUNDLES", icone = "menu_boutique", largeur = 1100, hauteur = 640, couleur = OR, construire = construire, ouvrir = surOuvrir, fermer = surFermer })
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(viserManette)
	P.surChange(function() if E then majInvites(E) end end)
	Et.surChange(function()
		majStand()
		if not visible then return end
		local liste = Et.bundles()
		if #liste == 0 then return end
		local avant = U.sigVignettes
		majVignettes(liste)
		if avant ~= U.sigVignettes then choisir(choisi or liste[1].id, false) else majEtat() end
	end)
	ctx.surMode(function() majStand() end)
	-- (Studio seulement, comme Echanges) essayer sans souris ni stand : joueur:SetAttribute("TestBundle", "Andromeda") = son écran,
	-- "BOUTIQUE" = l'onglet, "MERCI Andromeda" = l'écran THANK YOU (rien n'est donné ni acheté)
	if RunService:IsStudio() then
		joueur:GetAttributeChangedSignal("TestBundle"):Connect(function()
			local quoi = joueur:GetAttribute("TestBundle")
			if type(quoi) ~= "string" then return end
			joueur:SetAttribute("TestBundle", nil)
			local b = C.BUNDLE[string.match(quoi, "^MERCI (.+)$") or ""]
			if b then
				ctx.modules.Boutique.ecranGains("THANK YOU!", b.nom .. " BUNDLE", { { t = "objet", id = b.sheriff }, { t = "objet", id = b.couteau } })
			elseif quoi == "BOUTIQUE" then
				ctx.ouvrir("boutique", { onglet = "bundles" })
			else
				ctx.ouvrir("bundles", { id = quoi })
			end
		end)
	end
	-- l'heure de sortie passe, le modèle ou le marqueur arrive en retard : rien ne prévient, on regarde de temps en temps
	task.spawn(function()
		while true do
			task.wait(2)
			local ok, err = pcall(majStand)
			if not ok then warn("[LOBBY] bundles : " .. tostring(err)) end
		end
	end)
end

return M
