--[[
	SIX SHOTS — LOBBY : MONDE (ModuleScript, enfant du LocalScript ClientLobby)
	v1 2026-12-11 (mission LOBBY) ; v2 2026-12-12 (mission LOBBY v2 « façon Arène », lot UI-C).
	Contrats : docs/lobby_v2/CONTRAT_UI_V2.md (§4 UI-C) + docs/lobby_v2/CONTRAT_LOBBY_V2.md (marqueurs). Notes :
	docs/lobby_v2/UI_C.md.

	Ce qui vit dans le lobby, vu par chaque joueur (marqueurs = Parts invisibles de workspace.Lobby.Marqueurs ; les
	SurfaceGui sont dans PlayerGui avec Adornee = le marqueur, face Front, LightInfluence 0) :
	  - les CAISSES 3D (ReplicatedStorage.LobbyCaisses.<id>) sur leurs socles Socle_Caisse_<id>, qui tournent doucement
	    (avec leurs pièces Anim_* « attente », attribut JSON « Animations » du modèle), et les piles de décor
	    Deco_Caisse_N ; la caisse de Noël seulement pendant l'événement ;
	  - le PRÉSENTOIR de l'armurerie (Presentoir_Arme) : TON Sheriff équipé, qui tourne ;
	  - la VITRINE du WYRMFIRE (Socle_Wyrmfire) : le vrai revolver du palier 50 premium, qui tourne, avec une lueur ;
	  - les 5 TABLEAUX DES CLASSEMENTS (Tableau_Classe / Kills / Serie / Victoires / SuiteVictoires) : TOP 100 qui
	    défile tout seul (lentement, en pause quand le joueur le fait défiler lui-même), 1-2-3 en or / argent / bronze,
	    TA ligne toujours en bas ; données ArenaRemotes.Classements (au plus toutes les 60 s, seulement dans le lobby) ;
	    le tableau RANKED montre « OPENS IN » + le compte à rebours tant que le classé est fermé ;
	  - le panneau du PASSE (Tableau_Passe) : TON palier, ta barre d'XP, la prochaine récompense ;
	  - l'ENSEIGNE du portail RANKED (Enseigne_Classe, gabarit des enseignes du serveur) : « RANKED », dessous
	    « OPENS IN 9D 14H » tant que c'est fermé, « 1 VS 1 DUELS » une fois ouvert ;
	  - les 3 GRANDS ÉCRANS : Ecran_Noel (CHRISTMAS CRATE, HOLLYQUILL restants en direct, fin de l'événement),
	    Ecran_Passe (le Wyrmfire du passe premium), Ecran_Classe (le compte à rebours du classé, puis « RANKED IS OPEN! »).
	Un marqueur qui arrive plus tard (streaming) est installé à son arrivée (et réinstallé s'il revient).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et

---------------------------------------------------------------------------
-- DA « Arène » (affichages du monde : tout est dessiné ici, en proportions, Fredoka One)
---------------------------------------------------------------------------
local POLICE = Enum.Font.FredokaOne
local ENCRE = Color3.fromRGB(22, 24, 38)
local FOND = Color3.fromRGB(18, 22, 34)
local LIGNE_A = Color3.fromRGB(30, 36, 54)
local LIGNE_B = Color3.fromRGB(38, 45, 68)
local FOND_MOI = Color3.fromRGB(78, 62, 26)
local OR = Color3.fromRGB(255, 196, 40)
local GRIS = Color3.fromRGB(164, 176, 202)
local BLANC = Color3.new(1, 1, 1)
local VERT = Color3.fromRGB(110, 210, 40)
local VIOLET = Color3.fromRGB(150, 80, 255)
local VIOLET_CLAIR = Color3.fromRGB(196, 160, 255)
local PODIUM = { Color3.fromRGB(255, 206, 40), Color3.fromRGB(214, 222, 236), Color3.fromRGB(224, 142, 76) }

local TABLEAUX = {
	Classe = { titre = "RANKED", type = "classe", couleur = VIOLET },
	Kills = { titre = "KILLS", type = "kills", couleur = Color3.fromRGB(255, 56, 72) },
	Serie = { titre = "BEST STREAK", type = "serie", couleur = Color3.fromRGB(255, 132, 0) },
	Victoires = { titre = "WINS", type = "victoiresTotal", couleur = Color3.fromRGB(255, 202, 24) },
	SuiteVictoires = { titre = "WIN STREAK", type = "victoires", couleur = Color3.fromRGB(40, 225, 105) },
}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local PPS_TABLEAU = 40       -- pixels par stud des tableaux (10 x 16 studs -> 400 x 640)
local PPS_ECRAN = 40         -- grands écrans (20 x 11,25 studs -> 800 x 450)
local PPS_ENSEIGNE = 32      -- comme les enseignes du serveur
local DISTANCE_MAX = 400     -- au-delà, les SurfaceGui ne sont plus dessinés
local HAUTEUR_LIGNE = 34     -- (px) une ligne du top 100
local RAFRAICHIR = 60        -- (s) un tableau est redemandé au plus toutes les 60 s
local VITESSE_DEFILE = 22    -- (px/s) défilement automatique
local PAUSE_MAIN = 6         -- (s) sans défilement automatique après un geste du joueur
local PAUSE_BOUT = 3         -- (s) arrêt en haut et en bas de la liste
local ECHELLE_ARME = 2.2     -- le Sheriff fait ~2,3 studs : bien visible sur les socles
local LUEUR_WYRMFIRE = Color3.fromRGB(255, 110, 40)

local dossier = nil          -- workspace.LobbyDecorClient (copies 3D, à ce joueur seulement)
local installes = {}         -- [nom du marqueur] = { Instance... } (détruits si le marqueur est réinstallé)
local tournants = {}         -- { nom, modele, base (CFrame), vitesse, phase, flotte, anims, noel }
local tableaux = {}          -- [nom du marqueur] = état d'un tableau des classements
local ecrans = {}            -- [nom du marqueur] = { maj (chaque seconde), etat (Et.surChange), animer(t) }
local presentoir = { part = nil, modele = nil, id = nil }
local dernierOuvert = nil    -- le classé était-il ouvert au dernier tour ?

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function essayer(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, r = pcall(f, ...)
	if ok then return r end
	return nil
end

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props or {}) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function contour(o, ep, couleur)
	return nouveau("UIStroke", { Thickness = ep or 3, Color = couleur or ENCRE, LineJoinMode = Enum.LineJoinMode.Round }, o)
end

local function bord(o, ep, couleur)
	return nouveau("UIStroke", { Thickness = ep, Color = couleur, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o)
end

local function arrondi(o, r)
	return nouveau("UICorner", { CornerRadius = r }, o)
end

-- texte du monde : Fredoka One, TextScaled (taille max facultative), contour sombre (ep = 0 : sans contour)
local function texte(parent, props, ep, tailleMax)
	local t = nouveau("TextLabel", { BackgroundTransparency = 1, Font = POLICE, TextScaled = true, TextColor3 = BLANC, Text = "" })
	for k, v in pairs(props) do t[k] = v end
	if ep ~= 0 then contour(t, ep or 3) end
	if tailleMax then nouveau("UITextSizeConstraint", { MaxTextSize = tailleMax }, t) end
	t.Parent = parent
	return t
end

-- cadre sombre arrondi (le fond d'un écran / tableau / enseigne)
local function fondSombre(g, couleurBord, epBord, coin)
	local f = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = FOND, BackgroundTransparency = 0.04, BorderSizePixel = 0 }, g)
	arrondi(f, UDim.new(coin or 0.05, 0))
	local s = bord(f, epBord, couleurBord)
	return f, s
end

-- lueur ovale douce (derrière un gros texte)
local function lueur(parent, couleur, pos, taille, transp)
	local l = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = pos, Size = taille, BackgroundColor3 = couleur,
		BackgroundTransparency = transp or 0.75, BorderSizePixel = 0 }, parent)
	arrondi(l, UDim.new(0.5, 0))
	nouveau("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(1, 1) }) }, l)
	return l
end

-- SurfaceGui sur la face avant d'un marqueur, rangé dans PlayerGui (on peut toucher / faire défiler)
local function surface(part, pps)
	local g = Instance.new("SurfaceGui")
	g.Name = "Monde_" .. part.Name
	g.Face = Enum.NormalId.Front
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = pps
	g.LightInfluence = 0
	g.Brightness = 1.6
	g.AlwaysOnTop = false
	g.MaxDistance = DISTANCE_MAX
	g.ResetOnSpawn = false
	g.ClipsDescendants = true
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.Adornee = part
	g.Enabled = ctx.dansLobby()
	g.Parent = joueur:WaitForChild("PlayerGui")
	return g
end

local function compte(s)
	local r = essayer(S.compteARebours, s)
	if type(r) == "string" then return r end
	s = math.max(0, math.floor(s))
	local j, h, m = math.floor(s / 86400), math.floor((s % 86400) / 3600), math.floor((s % 3600) / 60)
	if j >= 1 then return string.format("%dD %dH", j, h) end
	if h >= 1 then return string.format("%dH %02dM", h, m) end
	if s > 0 then return string.format("%02d:%02d", m, s % 60) end
	return "0:00"
end

-- heure unix d'ouverture du classé (Style, sinon l'état commun, sinon le catalogue)
local function heureOuvertureClasse()
	local v = tonumber(essayer(S.dateOuvertureClasse))
	if v then return v end
	v = tonumber(Et.global.classeOuverture)
	if v then return v end
	local ok, r = pcall(C.classeOuverture)
	return (ok and tonumber(r)) or 0
end

local function classeOuvert()
	return workspace:GetServerTimeNow() >= heureOuvertureClasse()
end

local function resteClasse()
	return heureOuvertureClasse() - workspace:GetServerTimeNow()
end

-- HOLLYQUILL restants, limite, fin de l'événement (unix)
local function infoNoel()
	local n = type(Et.global.noel) == "table" and Et.global.noel or {}
	local limite = tonumber(n.limite) or C.NOEL.LIMITE
	local fin = tonumber(n.fin) or tonumber(essayer(C.finNoel)) or 0
	return tonumber(n.restants), limite, fin
end

-- emblème d'un rang : l'image, sinon un losange de sa couleur
local function embleme(parent, rg, props)
	local id = S.img("rang_" .. tostring(rg.id))
	local o
	if id then
		o = nouveau("ImageLabel", { BackgroundTransparency = 1, Image = id, ScaleType = Enum.ScaleType.Fit })
	else
		o = nouveau("Frame", { BackgroundTransparency = 1 })
		local l = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.62),
			Rotation = 45, BackgroundColor3 = rg.couleur, BorderSizePixel = 0 }, o)
		arrondi(l, UDim.new(0.15, 0))
		bord(l, 2, ENCRE)
	end
	for k, v in pairs(props or {}) do o[k] = v end
	nouveau("UIAspectRatioConstraint", {}, o)
	o.Parent = parent
	return o
end

-- rangée des 7 emblèmes (du plus bas au plus haut)
local function rangeeEmblemes(parent, props)
	local f = nouveau("Frame", { BackgroundTransparency = 1 })
	for k, v in pairs(props) do f[k] = v end
	nouveau("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0.015, 0), SortOrder = Enum.SortOrder.LayoutOrder }, f)
	for i, r in ipairs(C.RANGS) do
		embleme(f, r, { Size = UDim2.fromScale(0.11, 1), LayoutOrder = i })
	end
	f.Parent = parent
	return f
end

-- oublie tout ce qui a été installé pour un marqueur
local function nettoyer(nom)
	local e = installes[nom]
	installes[nom] = nil
	if e then
		for _, o in ipairs(e) do
			if typeof(o) == "Instance" then o:Destroy() end
		end
	end
	for i = #tournants, 1, -1 do
		if tournants[i].nom == nom then table.remove(tournants, i) end
	end
	tableaux[nom] = nil
	ecrans[nom] = nil
	if presentoir.part and presentoir.part.Name == nom then
		presentoir.part, presentoir.modele, presentoir.id = nil, nil, nil
	end
end

---------------------------------------------------------------------------
-- COPIES 3D : caisses (et leurs pièces Anim_*) et armes
---------------------------------------------------------------------------
local function sousNomme(d, racine, nom)
	local a = d.Parent
	while a and a ~= racine do
		if a.Name == nom then return true end
		a = a.Parent
	end
	return false
end

-- copie « décor » d'un modèle : ancré, sans collision ni requête, sans script ni soudure
local function copieDecor(source)
	local m = source:Clone()
	m.PrimaryPart = nil -- le pivot se règle à la main (WorldPivot)
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			if string.sub(p.Name, 1, 8) == "Marqueur" then p.Transparency = 1 end
		elseif p:IsA("LuaSourceContainer") or p:IsA("JointInstance") or p:IsA("WeldConstraint") or p:IsA("ProximityPrompt") or p:IsA("Sound") then
			p:Destroy()
		end
	end
	return m
end

-- attribut JSON « Animations » : [{ piece, pivot, axe (ou axe_roblox), type = "rotation", angle, moment }]
local function lireAnimations(src)
	local brut = src:GetAttribute("Animations")
	if type(brut) ~= "string" or brut == "" then return {} end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" then return {} end
	if t.piece ~= nil then t = { t } end
	local res = {}
	for _, a in ipairs(t) do
		if type(a) == "table" and type(a.piece) == "string" and (a.type == nil or a.type == "rotation") then
			local axe = a.axe or a.axe_roblox
			local v = Vector3.yAxis
			if type(axe) == "table" and tonumber(axe[1]) and tonumber(axe[2]) and tonumber(axe[3]) then
				local w = Vector3.new(tonumber(axe[1]), tonumber(axe[2]), tonumber(axe[3]))
				if w.Magnitude > 0.001 then v = w.Unit end
			end
			table.insert(res, { piece = a.piece, pivot = a.pivot, axe = v, angle = tonumber(a.angle) or 360,
				moment = tostring(a.moment or "attente"), vitesse = tonumber(a.vitesse) })
		end
	end
	return res
end

-- pièces « attente » d'une copie m (posée) : tout est rangé dans le repère du pivot de m (il tourne avec la caisse)
local function animsAttente(src, m)
	local res = {}
	local defs = lireAnimations(src)
	if #defs == 0 then return res end
	local p0 = m:GetPivot()
	for _, a in ipairs(defs) do
		if a.moment == "attente" then
			local parts, somme = {}, Vector3.zero
			for _, d in ipairs(m:GetDescendants()) do
				if d:IsA("BasePart") and (d.Name == a.piece or sousNomme(d, m, a.piece)) then
					table.insert(parts, { part = d, rel = p0:ToObjectSpace(d.CFrame) })
					somme += d.Position
				end
			end
			if #parts > 0 then
				local pivot = somme / #parts
				if type(a.pivot) == "string" then
					local mk = m:FindFirstChild(a.pivot, true)
					if mk and mk:IsA("BasePart") then
						pivot = mk.Position
					elseif mk and mk:IsA("Attachment") then
						pivot = mk.WorldPosition
					end
				end
				local v = a.vitesse or (math.clamp(math.abs(a.angle) / 4, 15, 120) * (a.angle < 0 and -1 or 1))
				table.insert(res, { parts = parts, pivot = p0:PointToObjectSpace(pivot), axe = a.axe, vitesse = v })
			end
		end
	end
	return res
end

local function animer(e, P, t)
	for _, a in ipairs(e.anims) do
		local r = CFrame.new(a.pivot) * CFrame.fromAxisAngle(a.axe, math.rad((t * a.vitesse) % 360)) * CFrame.new(-a.pivot)
		for _, p in ipairs(a.parts) do p.part.CFrame = P * r * p.rel end
	end
end

local function sourceCaisse(id)
	local d = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	return d and d:FindFirstChild(id) or nil
end

-- modèle 3D d'un Sheriff (Style, sinon ArenaModeles.Sheriff_<id>)
local function modeleArme(id)
	if type(id) ~= "string" or id == "" then return nil end
	local src = essayer(S.modeleArme, "Sheriff", id) or essayer(S.modeleArme, "sheriff", id)
	if typeof(src) ~= "Instance" then
		local d = ReplicatedStorage:FindFirstChild("ArenaModeles")
		src = d and d:FindFirstChild("Sheriff_" .. id) or nil
	end
	return src
end

-- copie d'une arme : ses pièces visibles (avec leurs maillages, textures et effets), ancrées, pivot au centre
local function copieArme(src)
	local m = Instance.new("Model")
	m.Name = "Arme"
	for _, p in ipairs(src:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.95 then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal") or ch:IsA("Attachment")
					or ch:IsA("ParticleEmitter") or ch:IsA("Light") or ch:IsA("Fire") or ch:IsA("Sparkles") or ch:IsA("Beam")) then
					ch:Destroy()
				end
			end
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
			c.Parent = m
		end
	end
	if #m:GetChildren() == 0 then
		m:Destroy()
		return nil
	end
	m.WorldPivot = (m:GetBoundingBox())
	return m
end

---------------------------------------------------------------------------
-- CAISSES SUR LES SOCLES ET PILES DE DÉCOR
---------------------------------------------------------------------------
local function installerSocle(part)
	local id = string.sub(part.Name, 14)
	local c = C.CAISSE[id]
	if not c or c.gagnable then return end
	local src = sourceCaisse(c.base or c.id)
	if not src then return end
	local m = copieDecor(src)
	m.Name = "Vitrine_" .. c.id
	-- pivot = centre du dessous : la caisse tourne sur elle-même, posée sur le socle
	local dessous = m:FindFirstChild("Marqueur_Dessous", true)
	local cf, taille = m:GetBoundingBox()
	local bas = (dessous and dessous:IsA("BasePart")) and dessous.Position or (cf.Position - Vector3.new(0, taille.Y / 2, 0))
	m.WorldPivot = CFrame.new(bas) * m:GetPivot().Rotation
	m:PivotTo(part.CFrame)
	local noel = c.evenement == "noel"
	local anims = animsAttente(src, m)
	m.Parent = (not noel or Et.noelActif()) and dossier or nil
	installes[part.Name] = { m }
	table.insert(tournants, { nom = part.Name, modele = m, base = m:GetPivot(), vitesse = 0.35, phase = tonumber(c.ordre) or 0,
		anims = anims, noel = noel })
end

local function installerDeco(part)
	local src = sourceCaisse(tostring(part:GetAttribute("Type") or "Starter"))
	if not src then return end
	local m = copieDecor(src)
	-- mise à l'échelle sur la boîte du marqueur
	local _, taille = m:GetBoundingBox()
	local k = part.Size.X / math.max(0.1, taille.X)
	if math.abs(k - 1) > 0.02 then m:ScaleTo(k) end
	m.WorldPivot = (m:GetBoundingBox()) -- pivot = centre de la caisse (comme le marqueur)
	m:PivotTo(part.CFrame)
	m.Parent = dossier
	installes[part.Name] = { m }
end

---------------------------------------------------------------------------
-- PRÉSENTOIR (TON Sheriff équipé) ET VITRINE DU WYRMFIRE
---------------------------------------------------------------------------
local function majArme()
	local part = presentoir.part
	if not part or not part.Parent then return end
	local id = Et.etat.eqS or joueur:GetAttribute("Skin")
	if id == presentoir.id and presentoir.modele and presentoir.modele.Parent then return end
	presentoir.id = id
	for i = #tournants, 1, -1 do
		if tournants[i].nom == part.Name then table.remove(tournants, i) end
	end
	if presentoir.modele then
		presentoir.modele:Destroy()
		presentoir.modele = nil
	end
	local src = modeleArme(id)
	local m = src and copieArme(src)
	if not m then return end
	m:ScaleTo(ECHELLE_ARME)
	m:PivotTo(part.CFrame)
	m.Parent = dossier
	presentoir.modele = m
	installes[part.Name] = { m }
	table.insert(tournants, { nom = part.Name, modele = m, base = part.CFrame, vitesse = 0.6, phase = 0, flotte = true, anims = {} })
end

local function installerWyrmfire(part, essai)
	local o = C.PASSE and C.PASSE.OBJECTIF
	local id = (type(o) == "table" and type(o.id) == "string") and o.id or "Wyrmfire"
	local src = modeleArme(id)
	local m = src and copieArme(src)
	if not m then
		-- modèles pas encore chargés : on réessaie un peu plus tard
		if (essai or 0) < 6 then
			task.delay(5, function()
				if part.Parent and not installes[part.Name] then installerWyrmfire(part, (essai or 0) + 1) end
			end)
		end
		return
	end
	m:ScaleTo(ECHELLE_ARME)
	m:PivotTo(part.CFrame)
	m.Parent = dossier
	-- petite lueur chaude (comme le souffle du dragon)
	local point = nouveau("Part", { Name = "LueurWyrmfire", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false,
		Transparency = 1, Size = Vector3.new(0.2, 0.2, 0.2), CFrame = part.CFrame })
	nouveau("PointLight", { Color = LUEUR_WYRMFIRE, Brightness = 1.4, Range = 9, Shadows = false }, point)
	point.Parent = dossier
	installes[part.Name] = { m, point }
	table.insert(tournants, { nom = part.Name, modele = m, base = part.CFrame, vitesse = 0.45, phase = 0, flotte = true, anims = {} })
end

---------------------------------------------------------------------------
-- TABLEAUX DES CLASSEMENTS (TOP 100)
---------------------------------------------------------------------------
local function maValeur(typ)
	local cl = type(Et.etat.cl) == "table" and Et.etat.cl or {}
	local v
	if typ == "classe" then
		v = cl.rp
	elseif typ == "kills" then
		v = joueur:GetAttribute("KillsTotal")
	elseif typ == "serie" then
		v = joueur:GetAttribute("MeilleureSerie")
	elseif typ == "victoiresTotal" then
		v = joueur:GetAttribute("Victoires")
	elseif typ == "victoires" then
		v = joueur:GetAttribute("MeilleureSuite")
	end
	return tonumber(v)
end

local function texteValeur(typ, v)
	if v == nil then return "-" end
	if typ == "classe" then return C.formater(v) .. " RP" end
	return C.formater(v)
end

local function ligneTableau(b, i)
	local l = b.lignes[i]
	if l then return l end
	local f = nouveau("Frame", { Size = UDim2.new(1, -14, 0, HAUTEUR_LIGNE), BackgroundColor3 = (i % 2 == 0) and LIGNE_A or LIGNE_B,
		BorderSizePixel = 0, LayoutOrder = i }, b.liste)
	arrondi(f, UDim.new(0.3, 0))
	local s = bord(f, 2, OR)
	s.Transparency = 1
	local r = texte(f, { Position = UDim2.fromScale(0.02, 0.12), Size = UDim2.fromScale(0.15, 0.76), Text = tostring(i),
		TextColor3 = PODIUM[i] or GRIS }, i <= 3 and 2 or 0, 24)
	local n = texte(f, { Position = UDim2.fromScale(0.19, 0.14), Size = UDim2.fromScale(0.48, 0.72), TextXAlignment = Enum.TextXAlignment.Left,
		TextTruncate = Enum.TextTruncate.AtEnd }, 0, 21)
	local v = texte(f, { Position = UDim2.fromScale(0.68, 0.14), Size = UDim2.fromScale(0.3, 0.72), TextXAlignment = Enum.TextXAlignment.Right,
		TextColor3 = b.def.couleur }, 0, 21)
	l = { cadre = f, bord = s, rang = r, nom = n, valeur = v }
	b.lignes[i] = l
	return l
end

local function majMoiTableau(b)
	local typ = b.def.type
	local v = maValeur(typ)
	local r = nil
	if type(b.donnees) == "table" then
		for _, x in ipairs(b.donnees) do
			if type(x) == "table" and tonumber(x.u) == joueur.UserId then
				r = tonumber(x.r)
				if tonumber(x.v) then v = tonumber(x.v) end
				break
			end
		end
	end
	local place = "-"
	if typ == "classe" and not classeOuvert() then
		v = nil
	elseif r then
		place = "#" .. r
	elseif b.donnees then
		place = (v and v > 0) and "100+" or "-"
	end
	if b.moiRang.Text ~= place then b.moiRang.Text = place end
	local tv = texteValeur(typ, v)
	if b.moiValeur.Text ~= tv then b.moiValeur.Text = tv end
end

local function majTableau(b)
	local typ = b.def.type
	local ferme = typ == "classe" and not classeOuvert()
	if b.ferme then
		b.ferme.Visible = ferme
		if ferme then b.compte.Text = compte(resteClasse()) end
	end
	b.liste.Visible = not ferme
	local liste = b.donnees
	if ferme then
		b.etat.Visible = false
	elseif b.indispo then
		b.etat.Text = "Leaderboards are taking a break. Try again later!"
		b.etat.Visible = true
	elseif liste == nil then
		b.etat.Text = b.echec and "Couldn't load the leaderboard." or "Loading..."
		b.etat.Visible = true
	elseif #liste == 0 then
		b.etat.Text = "No one yet. Be the first!"
		b.etat.Visible = true
	else
		b.etat.Visible = false
	end
	local n = (not ferme and type(liste) == "table") and #liste or 0
	for i = 1, math.max(n, #b.lignes) do
		local x = (i <= n) and liste[i] or nil
		if type(x) == "table" then
			local l = ligneTableau(b, i)
			local moi = tonumber(x.u) == joueur.UserId
			l.cadre.Visible = true
			l.cadre.BackgroundColor3 = moi and FOND_MOI or ((i % 2 == 0) and LIGNE_A or LIGNE_B)
			l.bord.Transparency = moi and 0 or 1
			l.rang.Text = tostring(tonumber(x.r) or i)
			l.nom.Text = tostring(x.n or "?")
			l.valeur.Text = texteValeur(typ, tonumber(x.v))
			if typ == "classe" then l.valeur.TextColor3 = C.rangDe(tonumber(x.v) or 0).couleur end
		elseif b.lignes[i] then
			b.lignes[i].cadre.Visible = false
		end
	end
	majMoiTableau(b)
end

local function creerTableau(part, def)
	local g = surface(part, PPS_TABLEAU)
	local fond = fondSombre(g, def.couleur, 8, 0.04)
	texte(fond, { Position = UDim2.fromScale(0.05, 0.02), Size = UDim2.fromScale(0.9, 0.095), Text = def.titre, TextColor3 = def.couleur }, 4)
	texte(fond, { Position = UDim2.fromScale(0.05, 0.118), Size = UDim2.fromScale(0.9, 0.038), Text = "TOP 100  -  ALL SERVERS", TextColor3 = GRIS }, 0)
	local liste = nouveau("ScrollingFrame", { Position = UDim2.fromScale(0.04, 0.17), Size = UDim2.fromScale(0.92, 0.665), BackgroundTransparency = 1,
		BorderSizePixel = 0, ScrollBarThickness = 8, ScrollBarImageColor3 = def.couleur, CanvasSize = UDim2.new(),
		AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollingDirection = Enum.ScrollingDirection.Y, ElasticBehavior = Enum.ElasticBehavior.Never,
		Active = true }, fond)
	nouveau("UIListLayout", { Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }, liste)
	local etat = texte(fond, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromScale(0.86, 0.12),
		Text = "Loading...", TextColor3 = GRIS, TextWrapped = true }, 2, 26)
	local b = { part = part, def = def, gui = g, liste = liste, etat = etat, lignes = {}, t = -math.huge, dernierY = 0, pauseJusque = 0,
		phase = "haut", tPhase = os.clock() }
	-- RANKED fermé : « OPENS IN » + le compte à rebours, à la place d'une liste vide
	if def.type == "classe" then
		local ferme = nouveau("Frame", { Position = UDim2.fromScale(0.04, 0.17), Size = UDim2.fromScale(0.92, 0.665), BackgroundTransparency = 1,
			Visible = false }, fond)
		lueur(ferme, VIOLET, UDim2.fromScale(0.5, 0.34), UDim2.fromScale(1.1, 0.34), 0.7)
		texte(ferme, { Position = UDim2.fromScale(0, 0.12), Size = UDim2.fromScale(1, 0.09), Text = "OPENS IN", TextColor3 = GRIS }, 2)
		b.compte = texte(ferme, { Position = UDim2.fromScale(0.04, 0.22), Size = UDim2.fromScale(0.92, 0.22), Text = "", TextColor3 = OR }, 4)
		texte(ferme, { Position = UDim2.fromScale(0.06, 0.5), Size = UDim2.fromScale(0.88, 0.14), Text = "The leaderboard starts when Ranked opens.",
			TextColor3 = GRIS, TextWrapped = true }, 0, 22)
		rangeeEmblemes(ferme, { Position = UDim2.fromScale(0, 0.72), Size = UDim2.fromScale(1, 0.12) })
		b.ferme = ferme
	end
	-- TA ligne, toujours visible en bas
	local moi = nouveau("Frame", { Position = UDim2.fromScale(0.04, 0.855), Size = UDim2.fromScale(0.92, 0.115), BackgroundColor3 = FOND_MOI,
		BorderSizePixel = 0 }, fond)
	arrondi(moi, UDim.new(0.25, 0))
	bord(moi, 3, OR)
	b.moiRang = texte(moi, { Position = UDim2.fromScale(0.03, 0.16), Size = UDim2.fromScale(0.2, 0.68), Text = "-", TextColor3 = OR }, 2)
	texte(moi, { Position = UDim2.fromScale(0.25, 0.16), Size = UDim2.fromScale(0.36, 0.68), Text = "YOU", TextXAlignment = Enum.TextXAlignment.Left }, 2)
	b.moiValeur = texte(moi, { Position = UDim2.fromScale(0.6, 0.16), Size = UDim2.fromScale(0.37, 0.68), Text = "-", TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Right }, 2)
	-- le joueur fait défiler lui-même : le défilement automatique se met en pause
	liste:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		local y = liste.CanvasPosition.Y
		if math.abs(y - b.dernierY) > 1 then
			b.dernierY = y
			b.pauseJusque = os.clock() + PAUSE_MAIN
		end
	end)
	-- (le marqueur doit pouvoir être visé pour qu'on puisse faire défiler la liste à la souris / au doigt)
	part.CanQuery = true
	installes[part.Name] = { g }
	tableaux[part.Name] = b
	majTableau(b)
end

local function chargerTableau(b)
	local d = ReplicatedStorage:FindFirstChild("ArenaRemotes")
	local rf = d and d:FindFirstChild("Classements")
	b.t = os.clock()
	if not (rf and rf:IsA("RemoteFunction")) then return end
	local ok, res = pcall(function() return rf:InvokeServer(b.def.type) end)
	if ok and type(res) == "table" then
		b.echec = false
		b.indispo = res.dispo == false
		b.donnees = type(res.liste) == "table" and res.liste or {}
	else
		b.echec = true
	end
	if tableaux[b.part.Name] == b then majTableau(b) end
end

-- défilement automatique lent : pause en haut, descend, pause en bas, revient en haut
local function defiler(b, dt, maintenant)
	local liste = b.liste
	if not liste.Visible or maintenant < b.pauseJusque then return end
	local max = liste.AbsoluteCanvasSize.Y - liste.AbsoluteWindowSize.Y
	if max <= 2 then return end
	if b.phase == "haut" then
		if maintenant - b.tPhase >= PAUSE_BOUT then b.phase = "defile" end
	elseif b.phase == "defile" then
		local y = math.min(max, liste.CanvasPosition.Y + VITESSE_DEFILE * dt)
		if y >= max - 0.5 then
			b.phase = "bas"
			b.tPhase = maintenant
		end
		b.dernierY = y
		liste.CanvasPosition = Vector2.new(0, y)
	elseif maintenant - b.tPhase >= PAUSE_BOUT then
		b.phase = "haut"
		b.tPhase = maintenant
		b.dernierY = 0
		liste.CanvasPosition = Vector2.zero
	end
end

---------------------------------------------------------------------------
-- PANNEAU DU PASSE (à toi)
---------------------------------------------------------------------------
local function creerTableauPasse(part)
	local g = surface(part, 30)
	local fond = fondSombre(g, OR, 10, 0.06)
	texte(fond, { Position = UDim2.fromScale(0.04, 0.05), Size = UDim2.fromScale(0.92, 0.2), Text = "BATTLE PASS  -  " .. tostring(C.PASSE.NOM),
		TextColor3 = OR }, 3)
	local niv = texte(fond, { Position = UDim2.fromScale(0.04, 0.28), Size = UDim2.fromScale(0.92, 0.26), Text = "TIER 1 / " .. tostring(C.PASSE.PALIERS_MAX) }, 3)
	local barreFond = nouveau("Frame", { Position = UDim2.fromScale(0.06, 0.6), Size = UDim2.fromScale(0.88, 0.1), BackgroundColor3 = LIGNE_B,
		BorderSizePixel = 0 }, fond)
	arrondi(barreFond, UDim.new(0.5, 0))
	local barre = nouveau("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = OR, BorderSizePixel = 0 }, barreFond)
	arrondi(barre, UDim.new(0.5, 0))
	local suivant = texte(fond, { Position = UDim2.fromScale(0.04, 0.76), Size = UDim2.fromScale(0.92, 0.16), Text = "", TextColor3 = GRIS }, 2)
	installes[part.Name] = { g }
	local function maj()
		local etat = Et.etat
		local n = tonumber(etat.niv) or 1
		local xp, xpMax = tonumber(etat.xp) or 0, math.max(1, tonumber(etat.xpMax) or 100)
		local t = "TIER " .. n .. " / " .. tostring(C.PASSE.PALIERS_MAX)
		if niv.Text ~= t then niv.Text = t end
		barre.Size = UDim2.fromScale(math.clamp(xp / xpMax, 0, 1), 1)
		local r = C.PASSE.GRATUIT[n + 1]
		local s = r and ("NEXT: " .. C.texteRecompense(r)) or "MAX TIER REACHED!"
		if suivant.Text ~= s then suivant.Text = s end
	end
	ecrans[part.Name] = { etat = maj }
	maj()
end

---------------------------------------------------------------------------
-- ENSEIGNE DU PORTAIL RANKED (gabarit des enseignes du serveur)
---------------------------------------------------------------------------
local function creerEnseigneClasse(part)
	local g = surface(part, PPS_ENSEIGNE)
	local fond = fondSombre(g, VIOLET, 10, 0.08)
	texte(fond, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.08), Size = UDim2.fromScale(0.9, 0.62), Text = "RANKED" }, 4)
	local sous = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.94), Size = UDim2.fromScale(0.86, 0.22),
		BackgroundTransparency = 1 }, fond)
	local ouvre = texte(sous, { Size = UDim2.fromScale(0.5, 1), Text = "OPENS IN", TextColor3 = VIOLET_CLAIR, TextXAlignment = Enum.TextXAlignment.Right }, 2)
	local cpt = texte(sous, { Position = UDim2.fromScale(0.54, 0), Size = UDim2.fromScale(0.46, 1), Text = "", TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Left }, 2)
	local duels = texte(sous, { Size = UDim2.fromScale(1, 1), Text = "1 VS 1 DUELS", TextColor3 = VIOLET_CLAIR, Visible = false }, 2)
	installes[part.Name] = { g }
	local function maj()
		local ouvert = classeOuvert()
		ouvre.Visible = not ouvert
		cpt.Visible = not ouvert
		duels.Visible = ouvert
		if not ouvert then
			local t = compte(resteClasse())
			if cpt.Text ~= t then cpt.Text = t end
		end
	end
	ecrans[part.Name] = { maj = maj }
	maj()
end

---------------------------------------------------------------------------
-- GRANDS ÉCRANS
---------------------------------------------------------------------------
-- RANKED : « OPENS IN » + gros compte à rebours ; puis « RANKED IS OPEN! »
local function creerEcranClasse(part)
	local g = surface(part, PPS_ECRAN)
	local fond = fondSombre(g, VIOLET, 14, 0.05)
	lueur(fond, VIOLET, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.9, 0.5), 0.72)
	texte(fond, { Position = UDim2.fromScale(0.05, 0.05), Size = UDim2.fromScale(0.9, 0.2), Text = "RANKED" }, 5)
	local ferme = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, fond)
	texte(ferme, { Position = UDim2.fromScale(0.05, 0.28), Size = UDim2.fromScale(0.9, 0.1), Text = "OPENS IN", TextColor3 = GRIS }, 3)
	local cpt = texte(ferme, { Position = UDim2.fromScale(0.05, 0.38), Size = UDim2.fromScale(0.9, 0.3), Text = "", TextColor3 = OR }, 6)
	local ouvert = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false }, fond)
	texte(ouvert, { Position = UDim2.fromScale(0.05, 0.32), Size = UDim2.fromScale(0.9, 0.26), Text = "RANKED IS OPEN!", TextColor3 = OR }, 6)
	texte(ouvert, { Position = UDim2.fromScale(0.05, 0.58), Size = UDim2.fromScale(0.9, 0.11), Text = "1 VS 1 DUELS", TextColor3 = VIOLET_CLAIR }, 3)
	texte(fond, { Position = UDim2.fromScale(0.05, 0.71), Size = UDim2.fromScale(0.9, 0.08), Text = "1 vs 1 duels against real players.", TextColor3 = BLANC }, 2)
	rangeeEmblemes(fond, { Position = UDim2.fromScale(0.1, 0.81), Size = UDim2.fromScale(0.8, 0.14) })
	installes[part.Name] = { g }
	local function maj()
		local o = classeOuvert()
		ferme.Visible = not o
		ouvert.Visible = o
		if not o then
			local t = compte(resteClasse())
			if cpt.Text ~= t then cpt.Text = t end
		end
	end
	ecrans[part.Name] = { maj = maj }
	maj()
end

-- petite vitrine 3D d'un modèle dans un ViewportFrame (secours quand l'image manque) ; renvoie animer(t)
local function vitrine3D(vp, src)
	local m = copieDecor(src)
	local cf, taille = m:GetBoundingBox()
	m.Parent = vp
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vp
	vp.CurrentCamera = cam
	vp.Ambient = Color3.fromRGB(180, 180, 192)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
	local d = (taille.Magnitude / 2) / math.tan(math.rad(15))
	local centre = cf.Position
	return function(t)
		local a = t * 0.5
		local dir = Vector3.new(math.sin(a), 0.42, math.cos(a)).Unit
		cam.CFrame = CFrame.lookAt(centre + dir * d, centre)
	end
end

-- CHRISTMAS CRATE : l'image de la caisse, « ONLY 100 HOLLYQUILL », restants en direct, fin de l'événement
local function creerEcranNoel(part)
	local g = surface(part, PPS_ECRAN)
	local fond, s = fondSombre(g, BLANC, 14, 0.05)
	local d = C.RARETE.LIMITED and C.RARETE.LIMITED.degrade or { OR, OR, OR }
	local grad = nouveau("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.5, d[2]),
		ColorSequenceKeypoint.new(1, d[3]) }) }, s)
	lueur(fond, d[1], UDim2.fromScale(0.25, 0.55), UDim2.fromScale(0.5, 0.7), 0.75)
	-- la caisse
	local zone = nouveau("Frame", { Position = UDim2.fromScale(0.03, 0.08), Size = UDim2.fromScale(0.44, 0.84), BackgroundTransparency = 1 }, fond)
	local animerCaisse = nil
	local img = S.img("caisse_Noel")
	if img then
		nouveau("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = img, ScaleType = Enum.ScaleType.Fit }, zone)
	else
		local src = sourceCaisse("Noel")
		if src then
			local vp = nouveau("ViewportFrame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, zone)
			animerCaisse = vitrine3D(vp, src)
		end
	end
	-- les textes
	texte(fond, { Position = UDim2.fromScale(0.49, 0.07), Size = UDim2.fromScale(0.48, 0.15), Text = "CHRISTMAS CRATE", TextColor3 = OR }, 5)
	texte(fond, { Position = UDim2.fromScale(0.49, 0.23), Size = UDim2.fromScale(0.48, 0.09), Text = "ONLY " .. tostring(C.NOEL.LIMITE) .. " HOLLYQUILL" }, 3)
	local gauche = texte(fond, { Position = UDim2.fromScale(0.49, 0.38), Size = UDim2.fromScale(0.48, 0.08), Text = "HOLLYQUILL LEFT", TextColor3 = GRIS }, 2)
	local nombre = texte(fond, { Position = UDim2.fromScale(0.49, 0.46), Size = UDim2.fromScale(0.48, 0.2), Text = "", TextColor3 = OR }, 5)
	local finTitre = texte(fond, { Position = UDim2.fromScale(0.49, 0.71), Size = UDim2.fromScale(0.48, 0.08), Text = "ENDS IN", TextColor3 = GRIS }, 2)
	local fin = texte(fond, { Position = UDim2.fromScale(0.49, 0.79), Size = UDim2.fromScale(0.48, 0.13), Text = "" }, 4)
	installes[part.Name] = { g }
	local function maj()
		local restants, limite, finT = infoNoel()
		local actif = Et.noelActif()
		local epuise = restants ~= nil and restants <= 0
		local tg = epuise and "HOLLYQUILL: SOLD OUT" or "HOLLYQUILL LEFT"
		if gauche.Text ~= tg then gauche.Text = tg end
		gauche.TextColor3 = epuise and Color3.fromRGB(255, 90, 100) or GRIS
		nombre.Visible = not epuise
		local tn = restants and (tostring(math.max(0, math.floor(restants))) .. " / " .. tostring(limite)) or ("- / " .. tostring(limite))
		if nombre.Text ~= tn then nombre.Text = tn end
		finTitre.Visible = actif
		local tf = actif and compte(finT - workspace:GetServerTimeNow()) or "EVENT OVER"
		if fin.Text ~= tf then fin.Text = tf end
	end
	ecrans[part.Name] = {
		maj = maj,
		etat = maj,
		animer = function(t)
			grad.Rotation = (t * 40) % 360
			if animerCaisse then animerCaisse(t) end
		end,
	}
	maj()
end

-- BATTLE PASS : le Wyrmfire (3D) qui tourne, « TIER 50 PREMIUM: WYRMFIRE », « ONLY IN THE BATTLE PASS »
local function creerEcranPasse(part)
	local g = surface(part, PPS_ECRAN)
	local fond = fondSombre(g, OR, 14, 0.05)
	local o = (C.PASSE and type(C.PASSE.OBJECTIF) == "table") and C.PASSE.OBJECTIF or { palier = 50, id = "Wyrmfire" }
	local obj = C.OBJET[o.id or ""]
	local r = obj and C.RARETE[obj.rarete or ""] or C.RARETE.MYTHIC
	local coul = (r and r.couleur) or LUEUR_WYRMFIRE
	lueur(fond, coul, UDim2.fromScale(0.27, 0.55), UDim2.fromScale(0.55, 0.75), 0.68)
	-- le revolver
	local zone = nouveau("Frame", { Position = UDim2.fromScale(0.02, 0.06), Size = UDim2.fromScale(0.5, 0.88), BackgroundTransparency = 1 }, fond)
	local vp = nouveau("ViewportFrame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, zone)
	local ap = essayer(S.apercuArme, vp, "Sheriff", o.id, { recul = 1.0 })
	if not ap then
		vp:Destroy()
		texte(zone, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.3),
			Text = obj and string.upper(obj.nom) or tostring(o.id), TextColor3 = coul }, 5)
	end
	-- les textes
	texte(fond, { Position = UDim2.fromScale(0.52, 0.08), Size = UDim2.fromScale(0.45, 0.15), Text = "BATTLE PASS", TextColor3 = OR }, 5)
	if r and r.nom then
		local pilule = nouveau("Frame", { Position = UDim2.fromScale(0.62, 0.27), Size = UDim2.fromScale(0.25, 0.1), BackgroundColor3 = coul,
			BorderSizePixel = 0 }, fond)
		arrondi(pilule, UDim.new(0.5, 0))
		texte(pilule, { Position = UDim2.fromScale(0.08, 0.1), Size = UDim2.fromScale(0.84, 0.8), Text = r.nom }, 2)
	end
	local nom = obj and string.upper(obj.nom) or string.upper(tostring(o.id))
	texte(fond, { Position = UDim2.fromScale(0.52, 0.43), Size = UDim2.fromScale(0.45, 0.13),
		Text = "TIER " .. tostring(o.palier or 50) .. " PREMIUM: " .. nom }, 4)
	texte(fond, { Position = UDim2.fromScale(0.52, 0.62), Size = UDim2.fromScale(0.45, 0.11), Text = "ONLY IN THE BATTLE PASS", TextColor3 = OR }, 3)
	installes[part.Name] = { g }
	ecrans[part.Name] = {
		animer = function(t)
			if ap then ap.placer((t * 36) % 360) end
		end,
	}
end

---------------------------------------------------------------------------
-- INSTALLATION D'UN MARQUEUR
---------------------------------------------------------------------------
local function installer(part)
	if not part:IsA("BasePart") then return end
	local nom = part.Name
	nettoyer(nom)
	local ok, err = pcall(function()
		if string.sub(nom, 1, 13) == "Socle_Caisse_" then
			installerSocle(part)
		elseif string.match(nom, "^Deco_Caisse_%d+$") then
			installerDeco(part)
		elseif nom == "Presentoir_Arme" then
			presentoir.part, presentoir.modele, presentoir.id = part, nil, nil
			majArme()
		elseif nom == "Socle_Wyrmfire" then
			installerWyrmfire(part, 0)
		elseif nom == "Tableau_Passe" then
			creerTableauPasse(part)
		elseif string.sub(nom, 1, 8) == "Tableau_" then
			local def = TABLEAUX[string.sub(nom, 9)]
			if def then creerTableau(part, def) end
		elseif nom == "Enseigne_Classe" then
			creerEnseigneClasse(part)
		elseif nom == "Ecran_Classe" then
			creerEcranClasse(part)
		elseif nom == "Ecran_Noel" then
			creerEcranNoel(part)
		elseif nom == "Ecran_Passe" then
			creerEcranPasse(part)
		end
	end)
	if not ok then warn("[LOBBY] monde (" .. nom .. ") : " .. tostring(err)) end
end

---------------------------------------------------------------------------
-- BOUCLES
---------------------------------------------------------------------------
local function chaqueImage(dt)
	local t = os.clock()
	for _, e in ipairs(tournants) do
		local m = e.modele
		if m.Parent then
			local h = e.flotte and math.sin(t * 1.3) * 0.25 or 0
			m:PivotTo(e.base * CFrame.new(0, h, 0) * CFrame.Angles(0, t * e.vitesse + e.phase, 0))
			if #e.anims > 0 then animer(e, m:GetPivot(), t) end
		end
	end
	for _, b in pairs(tableaux) do defiler(b, dt, t) end
	for _, e in pairs(ecrans) do
		if e.animer then e.animer(t) end
	end
end

local function chaqueSeconde()
	for _, e in pairs(ecrans) do
		if e.maj then e.maj() end
	end
	local ouvert = classeOuvert()
	for _, b in pairs(tableaux) do
		if b.ferme then
			if ouvert ~= dernierOuvert then
				majTableau(b)
			elseif b.ferme.Visible then
				b.compte.Text = compte(resteClasse())
			end
		end
	end
	dernierOuvert = ouvert
end

local function demarrerBoucles()
	local erreurVue = false
	RunService.RenderStepped:Connect(function(dt)
		if not ctx.dansLobby() then return end
		local ok, err = pcall(chaqueImage, dt)
		if not ok and not erreurVue then
			erreurVue = true
			warn("[LOBBY] monde (image) : " .. tostring(err))
		end
	end)
	task.spawn(function()
		while true do
			if ctx.dansLobby() then
				local ok, err = pcall(chaqueSeconde)
				if not ok then warn("[LOBBY] monde (seconde) : " .. tostring(err)) end
			end
			task.wait(1)
		end
	end)
	-- les classements : un tableau à la fois, chacun au plus toutes les 60 s, seulement dans le lobby
	task.spawn(function()
		while true do
			task.wait(2)
			if ctx.dansLobby() then
				local liste = {}
				for _, b in pairs(tableaux) do table.insert(liste, b) end
				for _, b in ipairs(liste) do
					local ferme = b.def.type == "classe" and not classeOuvert()
					if not ferme and tableaux[b.part.Name] == b and os.clock() - b.t >= RAFRAICHIR then
						chargerTableau(b)
						task.wait(1)
					end
				end
			end
		end
	end)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et = ctx.C, ctx.S, ctx.Et
	POLICE = S.POLICE or POLICE
	ENCRE = S.ENCRE or ENCRE
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if not marqueurs then return end
		dossier = Instance.new("Folder")
		dossier.Name = "LobbyDecorClient"
		dossier.Parent = workspace
		dernierOuvert = classeOuvert()
		for _, p in ipairs(marqueurs:GetChildren()) do installer(p) end
		-- marqueur arrivé plus tard (streaming) : installé à son arrivée
		marqueurs.ChildAdded:Connect(function(p)
			task.defer(installer, p)
		end)
		-- l'état change : la caisse de Noël apparaît / disparaît, le présentoir suit ton skin, les écrans suivent
		Et.surChange(function()
			local actif = Et.noelActif()
			for _, e in ipairs(tournants) do
				if e.noel then e.modele.Parent = actif and dossier or nil end
			end
			pcall(majArme)
			for _, e in pairs(ecrans) do
				if e.etat then pcall(e.etat) end
			end
			for _, b in pairs(tableaux) do pcall(majMoiTableau, b) end
		end)
		-- en match : les affichages du lobby s'éteignent
		ctx.surMode(function(enLobby)
			for _, g in ipairs(joueur:WaitForChild("PlayerGui"):GetChildren()) do
				if g:IsA("SurfaceGui") and string.sub(g.Name, 1, 6) == "Monde_" then g.Enabled = enLobby == true end
			end
		end)
		demarrerBoucles()
	end)
end

return M
