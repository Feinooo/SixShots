--[[
	SIX SHOTS — LOBBY : PANNEAU ADMIN (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-12, mission LOBBY v3
	Demande du user : « un panneau admin, genre give de gold, buy n'importe quelle boîte, donner n'importe quoi à
	n'importe qui, etc. ». Pour les ADMINS seulement (attribut « Admin » posé par le serveur : Studio, ou
	CONFIG.ADMIN.IDS ; le MODE_TESTEUR ne rend pas admin). Ce module n'est qu'un écran : le serveur
	(ServerScriptService.AdminLobby, RemoteFunction ArenaRemotes.AdminPanneau) vérifie et fait TOUT.

	(2026-12-13, LOBBY v5, docs/lobby_v5/admin) demandes du user :
	  « Je veux que tu mettes en français le panneau admin. » -> TOUT le panneau est en français, pour tous les admins,
	    quelle que soit la langue du jeu. Ses deux ScreenGui ont l'attribut « SansTraduction » (ClientTraduction ne les
	    touche pas) et AutoLocalize = false partout (la traduction automatique de Roblox non plus). Les termes du jeu
	    (noms des caisses, raretés, rangs) viennent du dictionnaire français du jeu (Traduction.traduire(x, "fr")) ;
	    les noms des skins et des maps restent tels quels. Le bandeau d'annonce, vu par TOUS les joueurs, est dans son
	    propre ScreenGui : « ANNOUNCEMENT » traduit par le jeu chez les joueurs, « ANNONCE » chez un admin ; le message
	    reste tel que l'admin l'a écrit.
	  « Je veux aussi pouvoir réinitialiser ma progression dans le jeu : tu mets cette option dans mon panneau admin. »
	    -> onglet JOUEUR, tout en bas : REMETTRE À ZÉRO LA PROGRESSION (fenêtre qui liste ce qui est perdu / gardé,
	    avec tes chiffres, + bouton à MAINTENIR 3 secondes) ; VOIR COMME UN JOUEUR NORMAL (ni MODE_TESTEUR ni « tout
	    débloqué » pour tes skins, le temps de la session : sinon le test après une remise à zéro trompe).
	  Outils de test des nouveautés : LUCK (donner x1,5 / x2, 30 s à 3 jours ou permanente, retirer), VIP DE TEST
	  (oui / non / vrai game pass), raretés v5 dans OBJETS (C.RARETE, noms en français).

	  - CIBLE (colonne de gauche) : MOI, TOUT LE MONDE, un joueur du serveur (avatar, nom, pièces, palier), ou un joueur
	    HORS LIGNE par son UserId (ses cadeaux attendent dans sa boîte aux lettres jusqu'à sa prochaine connexion).
	  - JOUEUR : pièces (+ / -), XP, palier, passe premium, remise à zéro des récompenses du passe, cadeau du jour
	    (jour suivant / jour choisi), RP du classé, luck, VIP de test, vue « joueur normal », remise à zéro.
	  - CAISSES : donner n'importe quelle caisse (1 ou 5) ; OUVRIR GRATUIT = ouvrir soi-même n'importe quelle caisse
	    gratuitement (vrai tirage : l'ouverture complète se joue avec Ouverture.jouer).
	  - OBJETS : donner / retirer n'importe quel objet du catalogue (skins du Sheriff, couleurs, couteaux, bundle).
	    HOLLYQUILL = un VRAI numéro (un des 100) pour un joueur, #000 pour un admin (confirmation) ; WYRMFIRE = « Le donner quand même ? ».
	  - MATCH : INVINCIBLE (toi seulement, RemoteEvent ArenaRemotes.Admin), lancer maintenant, finir, map suivante,
	    pause des bots, message à tout le serveur, OUTILS DE TEST (mannequins, debug et ralenti des balles :
	    RemoteEvent ArenaRemotes.AdminTest, vérifié par le serveur).
	  - INFOS : HOLLYQUILL restants, Noël, MODE_TESTEUR, ouverture du classé, serveur, historique (tous les admins).
	Ouverture : touche F2 (elle libère aussi la souris en match) ou le bouton rouge ADMIN en haut à gauche (à droite
	des boutons Roblox), au lobby et en match. Le panneau est dans son propre ScreenGui (au-dessus des menus et du vote).
	À ne pas confondre : la rangée « ADMIN - PICK THE MAP » sous le vote (ArenaMenu) est un texte du JEU (traduit).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local joueur = Players.LocalPlayer

local M = {}
local ctx, C, S, Et, P
local rf             -- RemoteFunction ArenaRemotes.AdminPanneau
local guiPanneau     -- ScreenGui à l'échelle des menus : panneau et fenêtres de confirmation (SansTraduction)
local guiBouton      -- ScreenGui SANS échelle : le bouton ADMIN (taille réelle, assez gros au doigt)
local guiAnnonce     -- ScreenGui du bandeau d'annonce (pour TOUS les joueurs : traduit par le jeu)
local U = {}         -- objets de l'interface
local etat = {
	ouvert = false, construit = false, occupe = false, jeton = 0,
	ticket = 0, servi = 0, -- (2026-12-23) file des demandes : chaque clic compte, dans l'ordre
	cible = "moi",     -- "moi" | "tous" | UserId d'un joueur du serveur (nombre) | "hl" (hors ligne : etat.hl)
	hl = nil,          -- UserId du joueur hors ligne choisi
	boite = nil,       -- réponse « boite » : { u, nom, n, liste, ici }
	donnees = nil,     -- dernière réponse « infos »
	objet = nil, filtre = 1, onglet = 1, angle = 0,
	luckMult = nil,    -- multiplicateur de luck choisi (pastilles de la rubrique LUCK)
	luckFin = nil,     -- heure (serveur) de fin de la luck temporaire de la cible, pour le compte à rebours
}
local H = 42         -- hauteur des boutons (64 au doigt : au moins 44 px à l'écran, même sur un petit téléphone)
local echelleUI = 1  -- échelle actuelle du ScreenGui du panneau (UIScale)
local BLANC = Color3.new(1, 1, 1)
local ROUGE_ADMIN = Color3.fromRGB(255, 90, 100)
local ROUGE_ERREUR = Color3.fromRGB(255, 150, 155)
local DUREE_MAINTIEN = 3  -- s à maintenir le bouton de la remise à zéro
local forceSouris = false -- en match : c'est nous qui avons libéré la souris (attribut UIOuverte)
local boutonsMode = {}    -- { { b, modes = { un, tous, hl } } } : boutons permis seulement pour certaines cibles
local warnVus = {}

local rafraichir, majTout, fermer, ouvrir, choisirCible, majBoite, choisirObjet, majObjet -- (définies plus bas)

---------------------------------------------------------------------------
-- FRANÇAIS
---------------------------------------------------------------------------
-- termes du JEU en français (dictionnaire du jeu, chargé à la 1re demande) : noms des caisses, raretés, rangs
local Tr = nil
local function frJeu(texte)
	if type(texte) ~= "string" then return tostring(texte) end
	if Tr == nil then
		local ok, mod = pcall(function() return require(ReplicatedStorage:WaitForChild("Traduction", 5)) end)
		Tr = (ok and type(mod) == "table") and mod or false
	end
	if not Tr then return texte end
	local ok, res = pcall(Tr.traduire, texte, "fr")
	return (ok and type(res) == "string") and res or texte
end
-- nombre à la française : « 2 500 », « -1 000 », « 1,5 »
local function nb(n)
	n = tonumber(n) or 0
	if n ~= math.floor(n) then
		local s = string.format("%.2f", n)
		s = string.gsub(s, "0+$", "")
		s = string.gsub(s, "%.$", "")
		return (string.gsub(s, "%.", ","))
	end
	return (string.gsub(C.formater(n), ",", " "))
end
local function pluriel(n, mot)
	return nb(n) .. " " .. mot .. ((math.abs(tonumber(n) or 0) >= 2) and "s" or "")
end
-- temps restant : « 4:59 » (< 1 h), « 2 h 05 », « 3 j 04 h »
local function frReste(s)
	s = math.max(0, math.floor(tonumber(s) or 0))
	if s >= 86400 then return string.format("%d j %02d h", s // 86400, (s % 86400) // 3600) end
	if s >= 3600 then return string.format("%d h %02d", s // 3600, (s % 3600) // 60) end
	return string.format("%d:%02d", s // 60, s % 60)
end
-- secours si le dictionnaire du jeu n'a pas (encore) le mot (ex. « COMMON », ajouté en v5)
local RARETE_FR = { COMMON = "COMMUN", UNCOMMON = "PEU COMMUN", RARE = "RARE", EPIC = "ÉPIQUE", LEGENDARY = "LÉGENDAIRE",
	MYTHIC = "MYTHIQUE", LIMITED = "LIMITÉ", SEASON1 = "SAISON 1" }
local function nomRarete(id)
	local r = C.RARETE[id or ""]
	if not r then return tostring(id) end
	local t = frJeu(r.nom)
	if t == r.nom and RARETE_FR[r.id] then t = RARETE_FR[r.id] end
	return t
end
local function nomCaisse(c)
	return c and frJeu(c.nom) or "?"
end

---------------------------------------------------------------------------
-- OUTILS D'INTERFACE (DA d'Arène : Style)
---------------------------------------------------------------------------
local function sur(f, nom)
	local ok, err = pcall(f)
	if not ok and not warnVus[nom] then
		warnVus[nom] = true
		warn("[ADMIN] " .. nom .. " : " .. tostring(err))
	end
end

-- texte blanc à contour sombre
local function lbl(parent, props)
	local t = S.texte(parent, props)
	S.contourTexte(t, 1.5, S.ENCRE, 0)
	return t
end

-- petite explication grise (passe à la ligne)
local function note(parent, texte, ordre)
	return S.texte(parent, { Name = "Note", LayoutOrder = ordre or 9, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y,
		Text = texte or "", TextSize = 15, TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = S.THEME.gris })
end

-- hauteur d'une commande au doigt (au moins 44 px à l'écran : échelle du panneau jamais sous 0,7 au doigt)
local function tailleDoigt(pc)
	return S.tactile() and 64 or pc
end

-- taille d'une fenêtre (largeur, hauteur voulues) qui tient dans l'écran (en unités du panneau, avant l'échelle)
local function tailleFenetre(l, h)
	local abs = guiPanneau and guiPanneau.AbsoluteSize or Vector2.new(1280, 720)
	local s = math.max(echelleUI, 0.1)
	return UDim2.fromOffset(math.min(l, math.floor(abs.X / s * 0.96)), math.min(h, math.floor(abs.Y / s * 0.94)))
end

-- bouton 3D ; f(bouton) au clic (pas si grisé ; pendant une demande au serveur, le clic attend son tour : agir) ;
-- modes = cibles permises
local function bouton(parent, texte, couleur, f, props, modes)
	local p = { Size = UDim2.fromOffset(0, H), AutomaticSize = Enum.AutomaticSize.X, TextSize = H >= 50 and 20 or 17 }
	for k, v in pairs(props or {}) do p[k] = v end
	local b = S.boutonAction(parent, texte, couleur, p)
	if p.AutomaticSize == Enum.AutomaticSize.X then S.marge(b, 0, 14, 0, 14) end
	if f then
		b.Activated:Connect(function()
			if S.estDesactive(b) then return end
			f(b)
		end)
	end
	if modes then table.insert(boutonsMode, { b = b, modes = modes }) end
	return b
end

-- champ de saisie
local function champ(parent, indice, largeur, props)
	local tb = Instance.new("TextBox")
	tb.Name = "Champ"
	tb.Size = UDim2.fromOffset(largeur or 140, H)
	tb.BackgroundColor3 = S.THEME.pilule
	tb.BackgroundTransparency = 0.05
	tb.BorderSizePixel = 0
	tb.Font = S.POLICE
	tb.TextSize = 18
	tb.TextColor3 = BLANC
	tb.PlaceholderText = indice or ""
	tb.PlaceholderColor3 = S.THEME.gris
	tb.Text = ""
	tb.ClearTextOnFocus = false
	tb.TextXAlignment = Enum.TextXAlignment.Left
	tb.AutoLocalize = false
	S.arrondi(tb, 10)
	S.contour(tb, 1.5, BLANC, 0.75)
	S.marge(tb, 0, 10, 0, 10)
	for k, v in pairs(props or {}) do tb[k] = v end
	tb.Parent = parent
	return tb
end

-- nombre entier tapé (« 2,500 », « 2 500 », « -500 ») ou nil
local function lireEntier(tb)
	local s = (string.gsub(tb.Text or "", "[%s,%.]", ""))
	if #s > 12 or not string.match(s, "^%-?%d+$") then return nil end
	return tonumber(s)
end

-- pastille de rareté (S.pastilleRarete) avec le nom de la rareté EN FRANÇAIS
local function pastilleRarete(parent, id, props)
	local f = S.pastilleRarete(parent, id, props)
	local t = f and f:FindFirstChildOfClass("TextLabel")
	if t then t.Text = nomRarete(id) end
	return f
end

-- carte d'une rubrique : titre (à gauche) et valeur actuelle (à droite), puis une rangée de commandes qui passe à la
-- ligne. Renvoie la carte, la rangée, le texte de la valeur.
local function rubrique(parent, titre, ordre, couleurTitre)
	local c = S.panneauSombre(parent, { Name = "Rubrique", LayoutOrder = ordre, Size = UDim2.new(1, -10, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundColor3 = S.THEME.carte, BackgroundTransparency = 0.2 })
	S.marge(c, 10, 14, 12, 14)
	S.liste(c, 8)
	local tete = S.cadre(c, { Name = "Tete", LayoutOrder = 1, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 26) })
	lbl(tete, { Name = "Titre", Size = UDim2.new(0.55, 0, 1, 0), Text = titre, TextSize = 21, TextColor3 = couleurTitre or BLANC,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local valeur = lbl(tete, { Name = "Valeur", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.45, 0, 1, 0),
		Text = "", TextSize = 18, TextColor3 = S.THEME.accent, TextXAlignment = Enum.TextXAlignment.Right, TextTruncate = Enum.TextTruncate.AtEnd })
	local rangee = S.cadre(c, { Name = "Rangee", LayoutOrder = 2, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y })
	local l = S.liste(rangee, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	pcall(function() l.Wraps = true end) -- les boutons passent à la ligne sur un petit écran
	return c, rangee, valeur
end

-- page qui défile, avec des rubriques les unes sous les autres
local function defil(page)
	local sc = S.defilante(page, { Size = UDim2.fromScale(1, 1) })
	S.liste(sc, 10)
	S.marge(sc, 2, 10, 10, 2)
	return sc
end

local function couleurHex(h)
	local ok, c = pcall(Color3.fromHex, tostring(h or ""))
	return ok and c or S.THEME.bleu
end
local function cartesAdmin()
	local ok, l = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("CartesAdmin") or "[]") end)
	return (ok and type(l) == "table") and l or {}
end
local function dateUTC(t)
	return tonumber(t) and os.date("!%d/%m/%Y à %H:%M UTC", tonumber(t)) or "?"
end
-- le grand objectif du passe (WYRMFIRE) : seulement au palier 50 premium
local function passeSeulement(id)
	local obj = C.PASSE and C.PASSE.OBJECTIF
	return (obj ~= nil and obj.id == id) or id == "Wyrmfire"
end
local function contient(r, id)
	if type(r) ~= "table" then return false end
	if r.t == "objet" then return r.id == id end
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do
			if contient(x, id) then return true end
		end
	end
	return false
end
-- skin de base d'une couleur (agent ÉCONOMIE : C.baseDe ; sinon le champ « base »)
local function baseDe(o)
	if type(C.baseDe) == "function" then
		local ok, b = pcall(C.baseDe, o.id)
		if ok then return b end
	end
	return o.base
end
-- d'où vient un objet (affiché dans OBJETS)
local function sourceTexte(o)
	-- (2026-12-31) pas encore sorti (C.SORTIES) : sa date, en heure de Paris l'hiver
	if Et.aVenir(o.id) then
		local q = C.dateSortie(o.id)
		return q == math.huge and "Aucune date de sortie : personne ne peut l'avoir."
			or "Sort le " .. os.date("!%d/%m/%Y à %H:%M", q + 3600) .. " (heure de Paris). Avant, seul le OWNER le voit."
	end
	if o.type == "couteau" and o.base == C.COUTEAU_CLASSIC then
		return "Camouflage du couteau Classic : seulement en Robux (10 R$), pour tout le monde."
	end
	if o.source == "depart" then return "Skin de départ (tout le monde l'a)." end
	if o.source == "quete" then return "Quêtes, onglet REVOLVERS (gratuit)." end
	if o.source == "passe" then
		for n, r in ipairs(C.PASSE.GRATUIT) do
			if contient(r, o.id) then return "Passe de combat, palier " .. n .. " (gratuit)." end
		end
		for n, r in ipairs(C.PASSE.PREMIUM) do
			if contient(r, o.id) then return "Passe de combat, palier " .. n .. " (premium)." end
		end
		return "Passe de combat."
	end
	if o.source == "couleur" or baseDe(o) then
		local b = C.OBJET[baseDe(o) or ""]
		return "Couleur du skin " .. (b and string.upper(b.nom) or "?") .. " : seulement en Robux (10 R$), il faut avoir le skin de base."
	end
	if o.source == "caisse" or o.source == "noel" then
		local noms = {}
		for _, c in ipairs(C.CAISSES) do
			if not c.x2 then
				for _, x in ipairs(c.objets) do
					if x == o.id then table.insert(noms, nomCaisse(c)) end
				end
			end
		end
		return "Dans : " .. (#noms > 0 and table.concat(noms, ", ") or "?") .. "."
	end
	if o.source == "offre" then return "Starter Pack (offre en Robux)." end
	if o.source == "bientot" then return "Pas encore obtenable en jeu (tu peux le donner ici)." end
	return ""
end

---------------------------------------------------------------------------
-- SERVEUR
---------------------------------------------------------------------------
-- ligne d'état en bas du panneau (ok = true : vert ; false : rouge + son de refus ; nil : gris)
local function statut(texte, ok)
	if not U.statut then return end
	U.statut.Text = texte or ""
	U.statut.TextColor3 = (ok == true and S.THEME.vertHaut) or (ok == false and ROUGE_ERREUR) or S.THEME.gris
	if ok == false then S.son("Refus") elseif ok == true then S.son("Reclamer", 1.3, 0.25) end
end

local function appeler(action, ...)
	if not rf then return false, "Le panneau admin n'est pas encore connecté au serveur, réessaie dans un instant" end
	local args = table.pack(...)
	local ok, a, b = pcall(function() return rf:InvokeServer(action, table.unpack(args, 1, args.n)) end)
	if not ok then return false, "Problème de connexion avec le serveur" end
	return a, b
end

-- une demande au serveur à la fois ; le résultat s'écrit dans la ligne d'état, puis tout se rafraîchit.
-- (2026-12-23, demande du user) cliquer vite : les demandes font la queue dans l'ordre des clics, aucune n'est perdue
local function agir(action, ...)
	etat.ticket += 1
	local mon = etat.ticket
	while etat.servi < mon - 1 do task.wait() end
	etat.occupe = true
	statut("Un instant...", nil)
	local ok, res = appeler(action, ...)
	etat.servi = mon
	etat.occupe = etat.ticket > mon
	if type(res) == "string" then statut(res, ok == true) else statut(ok and "Fait" or "Erreur", ok == true) end
	if not etat.occupe then task.spawn(rafraichir) end -- (une seule fois, après le dernier clic)
	return ok == true, res
end
-- celles qu'un double clic ne doit JAMAIS faire deux fois (ouvrir des caisses, remise à zéro, finir le match...)
local function agirSeul(action, ...)
	if etat.occupe then return false end
	return agir(action, ...)
end

---------------------------------------------------------------------------
-- CIBLE
---------------------------------------------------------------------------
local function modeCible()
	if etat.cible == "tous" then return "tous" end
	if etat.cible == "hl" then return "hl" end
	return "un"
end
-- ce que le serveur attend : "moi" | "tous" | UserId | "hl<UserId>"
local function cibleServeur()
	if etat.cible == "hl" then return "hl" .. tostring(etat.hl) end
	return etat.cible
end
local function infoJoueur(uid)
	local d = etat.donnees
	for _, j in ipairs(d and d.joueurs or {}) do
		if j.u == uid then return j end
	end
	return nil
end
local function nbJoueurs()
	local d = etat.donnees
	return (d and d.joueurs) and #d.joueurs or #Players:GetPlayers()
end
local function infosServeur()
	local d = etat.donnees
	return (d and type(d.infos) == "table") and d.infos or {}
end
local function texteCible()
	local m = modeCible()
	if etat.cible == "moi" then return "TOI (" .. joueur.DisplayName .. ")" end
	if m == "tous" then return "TOUT LE MONDE (" .. pluriel(nbJoueurs(), "joueur") .. ")" end
	if m == "hl" then return "HORS LIGNE  " .. tostring(etat.boite and etat.boite.nom or "?") .. "  #" .. tostring(etat.hl) end
	local j = infoJoueur(etat.cible)
	return j and (j.dn .. "  @" .. j.n) or ("#" .. tostring(etat.cible))
end
-- détail de la cible (un joueur de ce serveur) dans la dernière réponse, s'il correspond à la cible actuelle
local function cibleDetail()
	local d = etat.donnees
	local cd = d and d.cible
	if not cd then return nil end
	if etat.cible == "moi" then return (cd.u == joueur.UserId) and cd or nil end
	if type(etat.cible) == "number" then return (cd.u == etat.cible) and cd or nil end
	return nil
end

---------------------------------------------------------------------------
-- FENÊTRES (dans le ScreenGui du panneau : celles de Panneaux seraient cachées dessous)
---------------------------------------------------------------------------
-- fond sombre + boîte centrée ; renvoie fond, boite, fermerF
local function fenetre(largeur, hauteur, couleurBord)
	if U.confirmation and U.confirmation.Parent then U.confirmation:Destroy() end
	local fond = Instance.new("TextButton")
	fond.Name = "ConfirmationAdmin"
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(8, 10, 20)
	fond.BackgroundTransparency = 0.35
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = 50
	fond.Parent = guiPanneau
	local boite = S.panneauSombre(fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = tailleFenetre(largeur, hauteur), BackgroundTransparency = 0.02, ZIndex = 51, Active = true })
	S.contour(boite, 3, couleurBord or S.THEME.dore, 0)
	local ech = Instance.new("UIScale")
	ech.Scale = 0.92
	ech.Parent = boite
	S.tween(ech, 0.18, { Scale = 1 }, Enum.EasingStyle.Back)
	local fini = false
	local function fermerF()
		if fini then return end
		fini = true
		fond:Destroy()
	end
	U.confirmation = fond
	return fond, boite, fermerF
end

local function confirmer(titre, texte, libelleOui, surOui)
	local tactile = S.tactile()
	local hB = tailleDoigt(50)
	local fond, boite, fermerF = fenetre(tactile and 640 or 580, tactile and 330 or 280)
	S.titre(boite, titre or "", { Position = UDim2.fromOffset(22, 16), Size = UDim2.new(1, -44, 0, 38), TextSize = 28, ZIndex = 52 })
	S.texte(boite, { Position = UDim2.fromOffset(22, 62), Size = UDim2.new(1, -44, 1, -(hB + 102)), Text = texte or "", TextSize = 19,
		TextWrapped = true, TextColor3 = S.THEME.gris, ZIndex = 52 })
	local non = S.boutonGris(boite, "ANNULER", { Position = UDim2.new(0, 22, 1, -(hB + 18)), Size = UDim2.new(0.5, -28, 0, hB), TextSize = 20, ZIndex = 52 })
	local oui = S.boutonVert(boite, libelleOui or "OUI", { Position = UDim2.new(0.5, 6, 1, -(hB + 18)), Size = UDim2.new(0.5, -28, 0, hB), TextSize = 20, ZIndex = 52 })
	local fait = false
	S.clicDehors(fond, boite, fermerF)
	non.Activated:Connect(fermerF)
	oui.Activated:Connect(function()
		if fait then return end
		fait = true
		fermerF()
		if surOui then surOui() end
	end)
end

-- bouton à MAINTENIR (remise à zéro) : se remplit pendant `duree` s ; lâché avant la fin = rien. surFini() une seule fois.
local function boutonMaintenir(parent, texte, duree, surFini, props)
	local b = S.boutonAction(parent, "", S.THEME.rouge, props)
	b:SetAttribute("SansSon", true)
	b.AutoButtonColor = false
	local rempli = S.cadre(b, { Name = "Remplissage", Size = UDim2.fromScale(0, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 0.6,
		ZIndex = (b.ZIndex or 1) + 1 })
	S.arrondi(rempli, S.RAYON.bouton)
	local t = lbl(b, { Name = "Texte", Size = UDim2.fromScale(1, 1), Text = texte, TextSize = props and props.TextSize or 19, TextWrapped = true,
		ZIndex = (b.ZIndex or 1) + 2 })
	local tient, fini, t0 = false, false, 0
	local connCadre, connFin = nil, nil
	local function arreter()
		tient = false
		if connCadre then connCadre:Disconnect() connCadre = nil end
		if connFin then connFin:Disconnect() connFin = nil end
		if not fini and rempli.Parent then
			S.tween(rempli, 0.15, { Size = UDim2.fromScale(0, 1) })
			t.Text = texte
		end
	end
	b.InputBegan:Connect(function(input)
		if fini or tient or S.estDesactive(b) or etat.occupe then return end
		if input.UserInputType ~= Enum.UserInputType.MouseButton1 and input.UserInputType ~= Enum.UserInputType.Touch then return end
		tient, t0 = true, os.clock()
		S.son("clic")
		-- lâché N'IMPORTE OÙ (doigt qui glisse hors du bouton compris) = on arrête
		connFin = UserInputService.InputEnded:Connect(function(i2)
			if i2.UserInputType == Enum.UserInputType.MouseButton1 or i2.UserInputType == Enum.UserInputType.Touch then arreter() end
		end)
		connCadre = RunService.RenderStepped:Connect(function()
			if not b.Parent then arreter() return end
			local k = math.clamp((os.clock() - t0) / duree, 0, 1)
			rempli.Size = UDim2.fromScale(k, 1)
			t.Text = "MAINTIENS ENCORE " .. math.max(1, math.ceil(duree - (os.clock() - t0))) .. " S..."
			if k >= 1 and not fini then
				fini = true
				arreter()
				t.Text = "C'EST PARTI..."
				surFini()
			end
		end)
	end)
	b.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then arreter() end
	end)
	return b
end

-- donne quelque chose à la cible actuelle (TOUT LE MONDE : on demande d'abord)
local function envoyer(quoi, a, b)
	local cible = cibleServeur()
	local function go()
		local ok = agir("donner", quoi, cible, a, b)
		if ok and cible ~= "tous" and type(cible) == "string" and string.sub(cible, 1, 2) == "hl" then
			task.delay(1.2, majBoite) -- le nombre de cadeaux qui attendent
		end
	end
	if cible == "tous" then
		confirmer("TOUT LE MONDE ?", "Faire ça pour les " .. pluriel(nbJoueurs(), "joueur") .. " de ce serveur ?", "OUI, TOUT LE MONDE", go)
	else
		go()
	end
end

---------------------------------------------------------------------------
-- REMISE À ZÉRO DE LA PROGRESSION (2026-12-13, LOBBY v5)
-- 1) le serveur prépare (A.resetPreparer : vérifie, renvoie un code et les listes « perdu » / « gardé ») ;
-- 2) cette fenêtre les montre ; 3) bouton maintenu 3 s -> A.reset(code). Annuler, cliquer à côté ou lâcher = rien.
---------------------------------------------------------------------------
local function listeLignes(parent, titre, couleur, lignes, ordre)
	local col = S.cadre(parent, { Name = "Colonne", LayoutOrder = ordre, BackgroundTransparency = 1, Size = UDim2.new(0.5, -8, 1, 0), ZIndex = 52 })
	lbl(col, { Size = UDim2.new(1, 0, 0, 26), Text = titre, TextSize = 20, TextColor3 = couleur, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 53 })
	local sc = S.defilante(col, { Position = UDim2.fromOffset(0, 32), Size = UDim2.new(1, 0, 1, -32), BackgroundTransparency = 0.4,
		BackgroundColor3 = S.THEME.pilule, ZIndex = 52 })
	S.arrondi(sc, 10)
	S.marge(sc, 8, 10, 8, 10)
	S.liste(sc, 6)
	for i, l in ipairs(lignes) do
		S.texte(sc, { LayoutOrder = i, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, TextWrapped = true,
			TextXAlignment = Enum.TextXAlignment.Left, TextSize = 16, TextColor3 = BLANC, Text = "-  " .. tostring(l), ZIndex = 53 })
	end
	return col
end

local function fenetreReset(info)
	local tactile = S.tactile()
	local _, boite, fermerF = fenetre(900, 600, S.THEME.rouge)
	local nom = tostring(info.dn or info.nom or "?")
	S.titre(boite, info.moi and "REMETTRE TA PROGRESSION À ZÉRO ?" or ("REMETTRE À ZÉRO : " .. string.upper(nom) .. " ?"),
		{ Position = UDim2.fromOffset(22, 14), Size = UDim2.new(1, -44, 0, 38), TextSize = 28, TextColor3 = ROUGE_ERREUR, ZIndex = 52,
			TextTruncate = Enum.TextTruncate.AtEnd })
	S.texte(boite, { Position = UDim2.fromOffset(22, 56), Size = UDim2.new(1, -44, 0, 44), TextWrapped = true, TextSize = 17, ZIndex = 52,
		TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left,
		Text = "Le profil de " .. nom .. " (@" .. tostring(info.nom) .. ") repartira comme celui d'un NOUVEAU joueur. On ne peut pas revenir en arrière."
			.. (info.studio and "  (Studio : seul le profil de TEST change.)" or "") })
	local hB = tailleDoigt(50)
	local bas = info.moi and 44 or 0
	local cols = S.cadre(boite, { Name = "Listes", BackgroundTransparency = 1, Position = UDim2.fromOffset(22, 106),
		Size = UDim2.new(1, -44, 1, -(106 + hB + 30 + bas)), ZIndex = 52 })
	local lc = S.liste(cols, 16, true)
	lc.VerticalAlignment = Enum.VerticalAlignment.Top
	listeLignes(cols, "CE QUI REPART À ZÉRO", ROUGE_ERREUR, type(info.perdu) == "table" and info.perdu or {}, 1)
	listeLignes(cols, "CE QUI EST GARDÉ", S.THEME.vertHaut, type(info.garde) == "table" and info.garde or {}, 2)
	if info.moi then
		S.texte(boite, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 22, 1, -(hB + 24)), Size = UDim2.new(1, -44, 0, 40), TextWrapped = true,
			TextSize = 15, ZIndex = 52, TextColor3 = S.THEME.accent, TextXAlignment = Enum.TextXAlignment.Left,
			Text = "Ensuite, « VOIR COMME UN JOUEUR NORMAL » s'active pour toi (sinon le mode testeur te montre tous les skins débloqués). Tu peux le couper dans l'onglet JOUEUR." })
	end
	local non = S.boutonGris(boite, "ANNULER", { Position = UDim2.new(0, 22, 1, -(hB + 18)), Size = UDim2.new(0.34, -22, 0, hB), TextSize = 20, ZIndex = 52 })
	non.Activated:Connect(fermerF)
	boutonMaintenir(boite, "MAINTIENS " .. DUREE_MAINTIEN .. " S POUR TOUT REMETTRE À ZÉRO", DUREE_MAINTIEN, function()
		task.spawn(function()
			local ok, res = agirSeul("reset", info.code)
			fermerF()
			if ok and type(res) == "table" then
				statut("Progression de " .. tostring(res.nom) .. " remise à zéro" .. (res.ecrit and "" or " (sauvegardée à la prochaine écriture)")
					.. (res.normal and ". « Voir comme un joueur normal » est activé." or "."), true)
				-- les menus du lobby ouverts dessous montraient l'ancien profil : on les ferme
				if P and P.ouvert and P.ouvert() ~= nil then pcall(P.fermer, true) end
			end
		end)
	end, { Position = UDim2.new(0.34, 8, 1, -(hB + 18)), Size = UDim2.new(0.66, -30, 0, hB), TextSize = tactile and 18 or 19, ZIndex = 52 })
end

local function demanderReset()
	local ok, info = agirSeul("resetPreparer", cibleServeur())
	if not ok or type(info) ~= "table" then return end
	statut("Lis bien la fenêtre avant de confirmer.", nil)
	fenetreReset(info)
end

---------------------------------------------------------------------------
-- SOURIS EN MATCH : ArenaJeu bloque la souris au centre sauf si l'attribut UIOuverte est vrai
---------------------------------------------------------------------------
local function voileArenaMenu()
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	local g = pg and pg:FindFirstChild("ArenaMenu")
	local v = g and g:FindFirstChild("VoileModal")
	return v ~= nil and v.Visible == true
end
local function majSouris()
	if etat.ouvert and not ctx.dansLobby() then
		forceSouris = true
		if joueur:GetAttribute("UIOuverte") ~= true then joueur:SetAttribute("UIOuverte", true) end
	elseif forceSouris then
		forceSouris = false
		if not ctx.dansLobby() then joueur:SetAttribute("UIOuverte", voileArenaMenu()) end
	end
end

---------------------------------------------------------------------------
-- MISES À JOUR DE L'ÉCRAN
---------------------------------------------------------------------------
local function ligneJoueur(u)
	local tactile = S.tactile()
	local b = Instance.new("TextButton")
	b.Name = "Joueur_" .. tostring(u)
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.carte
	b.Size = UDim2.new(1, -4, 0, tactile and 68 or 56)
	S.arrondi(b, 12)
	local bord = S.contour(b, 2, BLANC, 0.88)
	local av = S.image(b, { Name = "Avatar", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 6, 0.5, 0), Size = UDim2.fromOffset(44, 44),
		BackgroundTransparency = 0, BackgroundColor3 = S.THEME.carte2, Image = "rbxthumb://type=AvatarHeadShot&id=" .. tostring(u) .. "&w=48&h=48" })
	S.arrondi(av, 22)
	local nom = lbl(b, { Name = "Nom", Position = UDim2.new(0, 58, 0.5, -21), Size = UDim2.new(1, -64, 0, 22), Text = "", TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local sous = S.texte(b, { Name = "Sous", Position = UDim2.new(0, 58, 0.5, 2), Size = UDim2.new(1, -64, 0, 18), Text = "", TextSize = 13,
		TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.survol(b, 1.02)
	b.Activated:Connect(function()
		S.son("clic")
		choisirCible(u)
	end)
	b.Parent = U.listeJoueurs
	return { cadre = b, bord = bord, nom = nom, sous = sous }
end

local function majCibles()
	local d = etat.donnees
	local vus = {}
	for i, j in ipairs(d and d.joueurs or {}) do
		vus[j.u] = true
		local l = U.lignes[j.u] or ligneJoueur(j.u)
		U.lignes[j.u] = l
		local moi = j.u == joueur.UserId
		l.cadre.LayoutOrder = moi and 0 or i
		l.nom.Text = tostring(j.dn) .. (moi and "  (TOI)" or "") .. (j.admin and "  [ADMIN]" or "")
		l.sous.Text = "@" .. tostring(j.n) .. "  -  " .. (j.p and (pluriel(j.p, "pièce") .. "  -  P" .. tostring(j.niv)) or "chargement...")
			.. (j.arene and "  -  EN MATCH" or "") .. ((j.p and not j.ok) and "  -  PAS SAUVEGARDÉ" or "")
		local choisi = (etat.cible == j.u) or (etat.cible == "moi" and moi)
		l.bord.Color = choisi and S.THEME.bleu or BLANC
		l.bord.Thickness = choisi and 3 or 2
		l.bord.Transparency = choisi and 0 or 0.88
	end
	for u, l in pairs(U.lignes) do
		if not vus[u] then
			l.cadre:Destroy()
			U.lignes[u] = nil
		end
	end
	-- le joueur choisi a quitté le serveur
	if type(etat.cible) == "number" and d and not vus[etat.cible] then
		etat.cible = "moi"
		statut("Le joueur a quitté le serveur : la cible redevient toi", false)
	end
	U.bMoi.BackgroundColor3 = (etat.cible == "moi") and S.THEME.bleu or S.THEME.grisBouton
	U.bTous.BackgroundColor3 = (etat.cible == "tous") and S.THEME.violet or S.THEME.grisBouton
	U.cibleTitre.Text = texteCible()
	-- rappel en haut : la vue « joueur normal » est active
	if U.pilNormal then U.pilNormal.Visible = infosServeur().normal == true end
end

-- luck de la cible (multiplicateur, permanente, temporaire + temps restant)
local function majLuck()
	if not U.vLuck then return end
	local cd = cibleDetail()
	local l = cd and type(cd.luck) == "table" and cd.luck or nil
	if not l then
		U.vLuck.Text = ""
		return
	end
	local m = tonumber(l.m) or 1
	if m <= 1 and not tonumber(l.perm) then
		U.vLuck.Text = "AUCUNE"
		U.vLuck.TextColor3 = S.THEME.gris
		return
	end
	local morceaux = {}
	if tonumber(l.temp) and etat.luckFin then
		local reste = etat.luckFin - workspace:GetServerTimeNow()
		if reste > 0 then table.insert(morceaux, "x" .. nb(l.temp) .. " encore " .. frReste(reste)) end
	end
	if tonumber(l.perm) then table.insert(morceaux, "x" .. nb(l.perm) .. " PERMANENTE") end
	U.vLuck.Text = "ACTIVE x" .. nb(m) .. (#morceaux > 0 and ("  (" .. table.concat(morceaux, " ; ") .. ")") or "")
		.. (l.bloque and "  -  BLOQUÉE (PAYS)" or "")
	U.vLuck.TextColor3 = l.bloque and ROUGE_ERREUR or S.THEME.vertHaut
end

local function majJoueur()
	if not U.vPieces then return end
	local cd = cibleDetail()
	local m = modeCible()
	local inf = infosServeur()
	U.vPieces.Text = (cd and cd.p) and (nb(cd.p) .. " PIÈCES") or ""
	U.vXp.Text = (cd and cd.niv) and ("PALIER " .. cd.niv .. "  -  " .. nb(cd.xp or 0) .. " / " .. nb(cd.xpMax or 0) .. " XP") or ""
	U.vPalier.Text = (cd and cd.niv) and ("PALIER " .. cd.niv .. " / " .. C.PASSE.PALIERS_MAX) or ""
	U.vPremium.Text = cd and (cd.prem and "OUI" or "NON") or ""
	U.vJour.Text = (cd and cd.jour) and ("DERNIER JOUR DONNÉ : " .. cd.jour .. " / " .. #C.CONNEXION) or ""
	local rang = (cd and cd.rp) and C.rangDe(cd.rp) or nil
	U.vRp.Text = rang and (nb(cd.rp) .. " RP  -  " .. frJeu(rang.nom) .. (rang.division ~= "" and (" " .. rang.division) or "")) or ""
	local aide
	if m == "tous" then
		aide = "TOUT LE MONDE : pièces, XP, premium, caisses, objets et luck. Chaque joueur reçoit un message."
	elseif m == "hl" then
		aide = "JOUEUR HORS LIGNE : pièces, XP, palier, premium, caisses, objets, RP et luck attendent dans sa boîte aux lettres ; il les reçoit à sa prochaine connexion."
	elseif etat.cible == "moi" then
		aide = "C'est TOI la cible. Tout est sauvegardé comme une vraie progression. Tout en bas : luck, VIP de test, « voir comme un joueur normal » et la remise à zéro de ta progression."
	else
		aide = "Le joueur reçoit un message pour chaque cadeau (pièces, XP, caisses, objets, premium)."
	end
	-- (2026-12-23) admin nommé : ce que le serveur lui refuse (AdminLobby : reserve / refuse)
	if etat.cible ~= "moi" and inf.studio ~= nil and not inf.proprio then
		aide ..= "  Réservé au OWNER : retirer quelque chose, donner un HOLLYQUILL."
	end
	if cd and not cd.ok then aide ..= "  ATTENTION : ses données n'ont pas chargé, rien ne peut être changé pour lui." end
	U.aide.Text = aide
	U.rBoite.Visible = m == "hl"
	if m == "hl" then
		local b = etat.boite
		U.vBoite.Text = b and (tostring(b.n) .. " EN ATTENTE") or ""
		local liste = (b and type(b.liste) == "table") and b.liste or {}
		U.nBoite.Text = b and ((#liste > 0 and table.concat(liste, "\n") or "Aucun cadeau en attente.")
			.. (b.ici and ("\n(" .. tostring(b.nom) .. " est sur ce serveur en ce moment : les cadeaux sont donnés tout de suite.)") or "")) or ""
		S.desactiver(U.bVider, not (b and tonumber(b.n) and b.n > 0))
	end
	-- LUCK
	if U.vLuck then
		local l = cd and type(cd.luck) == "table" and cd.luck or nil
		etat.luckFin = (l and tonumber(l.reste)) and (workspace:GetServerTimeNow() + l.reste) or nil
		majLuck()
		U.nLuckBranche.Visible = inf.luck ~= true
	end
	-- VIP DE TEST
	if U.vVip then
		if not cd then
			U.vVip.Text = ""
		elseif cd.vipT == true then
			U.vVip.Text = "VIP (TEST)"
		elseif cd.vipT == false then
			U.vVip.Text = "PAS VIP (TEST)"
		else
			U.vVip.Text = cd.vip and "VIP (GAME PASS)" or "PAS VIP"
		end
		U.vVip.TextColor3 = (cd and cd.vip) and S.THEME.dore or S.THEME.gris
		U.nVipBranche.Visible = inf.vip ~= true
	end
	-- VUE « JOUEUR NORMAL » (toujours pour TOI)
	if U.vNormal then
		local on = inf.normal == true
		U.vNormal.Text = on and "ACTIVÉE" or "COUPÉE"
		U.vNormal.TextColor3 = on and S.THEME.orange or S.THEME.gris
		U.bNormalOn.Visible = not on
		U.bNormalOff.Visible = on
	end
end

local function majCaisses()
	if not U.vCaisses then return end
	local cd = cibleDetail()
	for id, v in pairs(U.vCaisses) do
		local n = (cd and type(cd.cai) == "table" and tonumber(cd.cai[id])) or 0
		v.Text = cd and ("LA CIBLE EN A " .. n) or ""
	end
end

majObjet = function()
	if not U.nomObjet then return end
	local id = etat.objet
	local o = id and C.OBJET[id]
	local cd = cibleDetail()
	local inv = {}
	for _, x in ipairs(cd and cd.inv or {}) do inv[x] = true end
	-- ligne choisie + marques « POSSÉDÉ » de la cible
	for oid, l in pairs(U.lignesObjets) do
		local choisi = oid == id
		l.bord.Transparency = choisi and 0 or 0.9
		l.bord.Thickness = choisi and 3 or 2
		l.possede.Visible = inv[oid] == true
	end
	if U.legende then U.legende.Visible = o == nil end
	if not o then
		U.nomObjet.Text = "CHOISIS UN OBJET"
		U.infoObjet.Text = "Choisis un skin du Sheriff, une couleur, un couteau ou le bundle dans la liste. Les raretés, de la plus commune à la plus rare :"
		S.desactiver(U.bDonnerObjet, true)
		S.desactiver(U.bRetirerObjet, true)
		return
	end
	U.nomObjet.Text = string.upper(o.nom)
	if U.pastillesDe ~= id then
		-- pastilles refaites seulement quand l'objet change (celle de LIMITED anime un dégradé)
		U.pastillesDe = id
		for _, ch in ipairs(U.rareteObjet:GetChildren()) do
			if ch:IsA("GuiObject") then ch:Destroy() end
		end
		pastilleRarete(U.rareteObjet, o.rarete, { LayoutOrder = 1 })
		local genre = S.pastilleRarete(U.rareteObjet, "COMMON", { LayoutOrder = 2 })
		local tg = genre:FindFirstChildOfClass("TextLabel")
		if tg then
			tg.Text = (o.type == "couteau") and "COUTEAU" or (o.bundle and "SHERIFF + COUTEAU" or (baseDe(o) and "COULEUR" or "SHERIFF"))
		end
	end
	local lignes = { sourceTexte(o) }
	local installe = Et.installe(id)
	if not installe then table.insert(lignes, "PAS INSTALLÉ dans ce jeu : impossible de le donner.") end
	local inf = infosServeur()
	if o.limite then
		table.insert(lignes, "Rareté " .. nomRarete(o.rarete) .. " (" .. tostring(C.NOEL and C.NOEL.MARQUE or "") .. ").")
		-- (2026-12-22, décision du user) un joueur reçoit un vrai numéro ; un admin, un #000
		table.insert(lignes, "Donné à un joueur : un VRAI numéro, il compte dans les " .. tostring(inf.hlMax or C.NOEL.LIMITE)
			.. " (il en reste " .. tostring(inf.hl or "?") .. "). Donné à toi ou à un admin : #000, hors compte. Une confirmation est demandée.")
	elseif passeSeulement(id) then
		table.insert(lignes, "Seulement au palier 50 du passe (premium). Le donner demande une confirmation.")
	end
	local b = baseDe(o)
	if b and cd and not inv[b] then
		local ob = C.OBJET[b]
		table.insert(lignes, "La cible n'a pas le skin de base (" .. (ob and string.upper(ob.nom) or b) .. ") : elle ne pourra pas équiper cette couleur (sauf en mode testeur).")
	end
	local m = modeCible()
	if cd then table.insert(lignes, inv[id] and "La cible L'A." or "La cible ne l'a pas.") end
	U.infoObjet.Text = table.concat(lignes, "\n")
	-- (2026-12-22) déjà à lui : on peut en donner un de plus (doublon), sauf un objet qui ne s'échange pas
	local donnable = installe and not (cd and inv[id] and not C.echangeable(C.partiePrincipale(id), id))
	S.desactiver(U.bDonnerObjet, not donnable)
	local retirable = m == "un" and cd ~= nil and inv[id] == true and o.source ~= "depart" and id ~= C.COUTEAU_CLASSIC
	S.desactiver(U.bRetirerObjet, not retirable)
end

local function majHistorique(liste)
	liste = type(liste) == "table" and liste or {}
	local cle = liste[1] and (#liste .. "|" .. tostring(liste[1].t) .. "|" .. tostring(liste[1].quoi)) or "vide"
	if cle == U.cleHisto then return end
	U.cleHisto = cle
	for _, ch in ipairs(U.histo:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	U.vHisto.Text = (#liste == 0) and "RIEN POUR L'INSTANT" or (#liste .. " DERNIÈRES ACTIONS")
	for i, e in ipairs(liste) do
		S.texte(U.histo, { LayoutOrder = i, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, TextWrapped = true,
			TextXAlignment = Enum.TextXAlignment.Left, TextSize = 15, TextColor3 = (i == 1) and BLANC or S.THEME.gris,
			Text = os.date("%H:%M", tonumber(e.t) or 0) .. "   " .. tostring(e.qui) .. "   " .. tostring(e.quoi) .. "   ->   " .. tostring(e.cible) })
	end
end

local function majInfos()
	local d = etat.donnees
	if not U.vHolly or not d or type(d.infos) ~= "table" then return end
	local inf = d.infos
	U.vHolly.Text = (inf.hl == 0) and "ÉPUISÉ" or (nb(inf.hl) .. " / " .. nb(inf.hlMax))
	U.vNoel.Text = inf.noel and "EN COURS" or "FINI"
	U.vNoel.TextColor3 = inf.noel and S.THEME.vertHaut or S.THEME.gris
	U.nNoel.Text = inf.noel and ("La caisse de Noël est en vente jusqu'au " .. dateUTC(inf.finNoel) .. ". Jour 10 des cadeaux du jour = le cadeau de Noël.")
		or "L'événement est fini : la caisse de Noël n'est plus vendue."
	local s = C.saisonActuelle(workspace:GetServerTimeNow())
	U.vSaison.Text = s and ("SAISON " .. s.n .. " EN COURS") or "PAS DE SAISON"
	U.vSaison.TextColor3 = s and S.THEME.vertHaut or S.THEME.orange
	local ecrite = C.SAISONS[1] and tostring(C.SAISONS[1].DEBUT or "") ~= ""
	U.nSaison.Text = (s and ("Fin le " .. dateUTC(s.fin) .. ". Ensuite le VIP s'arrête pour tous et le badge " .. C.nomBadge(s.n) .. " est donné.")
		or "Le VIP n'est pas en vente tant qu'une saison n'est pas en cours.")
		.. (not ecrite and "  LA DATE DE SORTIE N'EST PAS ENCORE ÉCRITE : mets-la dans ReplicatedStorage > Saison (DEBUT), sinon le VIP n'est pas vendu dans le vrai jeu."
			.. (inf.studio and " (Ici, dans Studio, la saison 1 est ouverte pour que tu voies la page.)" or "") or "")
	U.vTesteur.Text = inf.testeur and "ACTIVÉ" or "COUPÉ"
	U.vTesteur.TextColor3 = inf.testeur and S.THEME.orange or S.THEME.vertHaut
	U.nTesteur.Text = (inf.testeur and "Tous les joueurs peuvent équiper tous les skins et choisir la map (rien n'est enregistré comme possédé). À remettre à false pour la vraie sortie du jeu."
		or "Jeu normal : les joueurs n'équipent que ce qu'ils possèdent.")
		.. (inf.toutDebloque and "  Les admins ont aussi « tout débloqué » (ADMIN.TOUT_DEBLOQUE)." or "")
		.. (inf.normal and "  Pour TOI, « voir comme un joueur normal » est activé : rien de tout ça ne s'applique à tes skins." or "")
	local t = tonumber(inf.classe)
	U.vClasse.Text = (not t) and "?" or ((workspace:GetServerTimeNow() >= t) and "OUVERT" or ("OUVRE LE " .. dateUTC(t)))
	U.vServeur.Text = pluriel(#(d.joueurs or {}), "JOUEUR")
	U.nServeur.Text = (inf.studio and "STUDIO : profils de sauvegarde de TEST (ta vraie sauvegarde n'est pas touchée). " or "")
		.. (inf.boite and "Cadeaux hors ligne : prêts." or "Cadeaux hors ligne : DataStore indisponible.")
	majHistorique(d.historique)
end

local NOMS_ETATS = { Attente = "EN ATTENTE DE JOUEURS", Vote = "VOTE DE LA MAP", Match = "MATCH", Fin = "FIN DU MATCH" }
local function majDieu()
	if not U.vDieu then return end
	local on = joueur:GetAttribute("Invincible") == true
	U.vDieu.Text = on and "ACTIVÉ" or "COUPÉ"
	U.vDieu.TextColor3 = on and S.THEME.dore or S.THEME.gris
	U.bDieuOn.Visible = not on
	U.bDieuOff.Visible = on
end

local function dansArene()
	return joueur:GetAttribute("EnArene") == true
end

local function majManche()
	majDieu()
	majLuck()
	if not U.vManche then return end
	local e = ReplicatedStorage:GetAttribute("Etat") or "Attente"
	local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
	local carte = tostring(ReplicatedStorage:GetAttribute("Carte") or "")
	local t = NOMS_ETATS[e] or tostring(e)
	if e == "Match" and carte ~= "" then t ..= "  -  " .. carte end
	if fin > 0 and (e == "Match" or e == "Vote" or e == "Fin") then
		t ..= "  -  " .. frReste(math.max(0, fin - workspace:GetServerTimeNow()))
	end
	U.vManche.Text = t
	local prets = tonumber(ReplicatedStorage:GetAttribute("NbPrets")) or 0
	local aide = ""
	if e == "Attente" then
		aide = "LANCER MAINTENANT : si personne n'est prêt, tu rejoins et le match commence sans vote."
	elseif e == "Vote" then
		aide = "LANCER MAINTENANT : finit le vote tout de suite."
	end
	U.nManche.Text = "Joueurs prêts : " .. prets .. ".  " .. aide
	S.desactiver(U.bLancer, not (e == "Attente" or e == "Vote"))
	S.desactiver(U.bFinir, e ~= "Match")
	-- bots : l'état se voit d'un coup d'œil
	local pause = ReplicatedStorage:GetAttribute("BotsEnPause") == true
	U.vBots.Text = pause and "EN PAUSE" or "ACTIFS"
	U.vBots.TextColor3 = pause and S.THEME.rouge or S.THEME.vertHaut
	U.bPause.Visible = not pause
	U.bReprendre.Visible = pause
	S.desactiver(U.bPause, e ~= "Match")
	-- map suivante
	local m = etat.donnees and etat.donnees.manche
	local function nomCarte(id)
		if not id then return nil end
		for _, c in ipairs(cartesAdmin()) do
			if type(c) == "table" and c.id == id then return string.upper(tostring(c.nom or id)) end
		end
		return tostring(id)
	end
	local nomC, nomP = nomCarte(m and m.choix), nomCarte(m and m.prochaine)
	U.vCarte.Text = (nomC and ("COMMENCE : " .. nomC)) or (nomP and ("SUIVANTE : " .. nomP)) or "AU VOTE"
	U.nonBranche.Text = (m and not m.branche) and "Les outils de la manche ne sont pas encore branchés (crochets « serveur » dans ArenaServer). La pause des bots marche." or ""
	U.nonBranche.Visible = U.nonBranche.Text ~= ""
	-- outils de test (ex-touches F3 à F8)
	if U.vTest then
		local debugOn = joueur:GetAttribute("DebugBalles") == true
		local ralentiOn = (tonumber(ReplicatedStorage:GetAttribute("TempsBalles")) or 1) < 1
		U.vTest.Text = (debugOn and "DEBUG OUI" or "DEBUG NON") .. "  -  " .. (ralentiOn and "RALENTI OUI" or "RALENTI NON")
		U.bDebug.Text = debugOn and "DEBUG DES BALLES : OUI" or "DEBUG DES BALLES : NON"
		U.bRalenti.Text = ralentiOn and "BALLES AU RALENTI : OUI" or "BALLES AU RALENTI : NON"
		S.desactiver(U.bMannequin, e ~= "Match" or not dansArene())
		S.desactiver(U.bMannequinP, e ~= "Match" or not dansArene())
	end
end

local function majDispo()
	local m = modeCible()
	for _, e in ipairs(boutonsMode) do S.desactiver(e.b, not e.modes[m]) end
	local lobby = ctx.dansLobby()
	for _, b in ipairs(U.boutonsOuvrir or {}) do S.desactiver(b, not lobby) end
	local inf = infosServeur()
	-- luck / VIP : grisés tant que l'agent ÉCONOMIE ne les a pas branchés côté serveur
	for _, b in ipairs(U.boutonsLuck or {}) do
		if inf.luck ~= true then S.desactiver(b, true) end
	end
	if U.bRetirerLuck and inf.luckR ~= true then S.desactiver(U.bRetirerLuck, true) end
	for _, b in ipairs(U.boutonsVip or {}) do
		if inf.vip ~= true then S.desactiver(b, true) end
	end
	-- remise à zéro : TOI (un autre joueur de ce serveur : seulement dans Studio), au lobby
	if U.bReset then
		local permis = etat.cible == "moi" or (inf.studio == true and type(etat.cible) == "number")
		S.desactiver(U.bReset, not permis or not lobby)
	end
	-- pastilles du multiplicateur de luck
	for mult, b in pairs(U.pastillesLuck or {}) do
		b.BackgroundColor3 = (etat.luckMult == mult) and S.THEME.bleu or S.THEME.grisBouton
	end
end

majTout = function()
	if not etat.construit then return end
	sur(majCibles, "cibles")
	sur(majJoueur, "joueur")
	sur(majCaisses, "caisses")
	sur(majObjet, "objet")
	sur(majInfos, "infos")
	sur(majManche, "manche")
	sur(majDispo, "dispo")
end

---------------------------------------------------------------------------
-- ACTIONS DE L'ÉCRAN
---------------------------------------------------------------------------
choisirCible = function(c)
	if c == joueur.UserId then c = "moi" end
	etat.cible = c
	if c ~= "hl" then etat.hl, etat.boite = nil, nil end
	majTout()
	task.spawn(rafraichir)
end

-- joueur hors ligne : son UserId tapé à gauche
local function choisirHorsLigne()
	local s = (string.gsub(U.tbHl.Text or "", "%s", ""))
	if #s > 16 or not string.match(s, "^%d+$") then
		statut("Tape un User ID Roblox (des chiffres seulement)", false)
		return
	end
	local uid = tonumber(s)
	if uid == joueur.UserId and not infosServeur().studio then
		choisirCible("moi")
		return
	end
	local ok, r = agirSeul("boite", uid)
	if not ok or type(r) ~= "table" then return end
	etat.hl, etat.boite = uid, r
	etat.cible = "hl"
	statut(r.ici and (tostring(r.nom) .. " est sur ce serveur : les cadeaux sont donnés tout de suite")
		or (tostring(r.nom) .. " (hors ligne) : " .. pluriel(tonumber(r.n) or 0, "cadeau") .. " en attente"), true)
	majTout()
end

majBoite = function()
	if etat.cible ~= "hl" or not etat.hl then return end
	local uid = etat.hl
	local ok, r = appeler("boite", uid)
	if ok and type(r) == "table" and etat.hl == uid then
		etat.boite = r
		majTout()
	end
end

-- OUVRIR GRATUIT : le serveur tire pour de vrai, puis l'ouverture complète se joue (même animation qu'une vraie)
local function ouvrirGratuit(id, n)
	if not ctx.dansLobby() then
		statut("Reviens au lobby pour ouvrir des caisses", false)
		return
	end
	local Ou = ctx.modules and ctx.modules.Ouverture
	if not (Ou and Ou.jouer) then
		statut("L'ouverture des caisses n'est pas chargée", false)
		return
	end
	local ok, res = agirSeul("ouvrir", id, n)
	if not ok or type(res) ~= "table" or #res == 0 then return end
	statut(pluriel(#res, "caisse") .. " ouverte" .. (#res >= 2 and "s" or "") .. " gratuitement", true)
	fermer() -- l'ouverture se joue dans les menus du lobby, sous ce panneau
	local okLot = false
	if #res > 1 and type(Ou.jouerLot) == "function" then
		okLot = pcall(Ou.jouerLot, res, { mode = "gratuite" })
	end
	if not okLot then
		for _, r in ipairs(res) do
			local okJ, err = pcall(Ou.jouer, r, { mode = "gratuite" }) -- elles passent l'une après l'autre
			if not okJ then warn("[ADMIN] ouverture : " .. tostring(err)) end
		end
	end
end

local function filtrerObjets()
	if not U.lignesObjets then return end
	local q = string.lower((string.gsub(U.recherche and U.recherche.Text or "", "^%s+", "")))
	q = (string.gsub(q, "%s+$", ""))
	for _, l in pairs(U.lignesObjets) do
		local o = l.objet
		local okType = etat.filtre == 1 or (etat.filtre == 2 and o.type == "sheriff") or (etat.filtre == 3 and (o.type == "couteau" or o.bundle == true))
		local okTexte = q == "" or string.find(string.lower(o.nom), q, 1, true) ~= nil or string.find(string.lower(o.id), q, 1, true) ~= nil
			or string.find(string.lower(nomRarete(o.rarete)), q, 1, true) ~= nil
		l.cadre.Visible = okType and okTexte and (Et.etat.av == true or not Et.aVenir(o.id)) -- (2026-12-31) pas encore sorti : OWNER seul
	end
end

choisirObjet = function(id)
	local o = C.OBJET[id]
	if not o then return end
	etat.objet = id
	etat.angle = 0
	U.apercu = S.apercuArme(U.vpObjet, o.type == "couteau" and "Knife" or "Sheriff", id, { angle = 18 })
	sur(majObjet, "objet")
end

local function donnerObjet()
	local id = etat.objet
	local o = id and C.OBJET[id]
	if not o then return end
	local nom = string.upper(o.nom)
	if o.limite then
		local inf = infosServeur()
		confirmer(nom, "Un joueur reçoit un VRAI numéro : il reste " .. tostring(inf.hl or "?") .. " exemplaires de " .. nom .. " sur "
			.. tostring(inf.hlMax or C.NOEL.LIMITE) .. " (un admin reçoit un #000, hors compte). Le donner à " .. texteCible() .. " ?", "DONNER", function()
			envoyer("objet", id, true)
		end)
	elseif passeSeulement(id) then
		confirmer(nom, "Seulement au palier 50 du passe (premium). Le donner quand même ?", "DONNER QUAND MÊME", function() envoyer("objet", id, true) end)
	else
		envoyer("objet", id, false)
	end
end

local function retirerObjet()
	local id = etat.objet
	local o = id and C.OBJET[id]
	if not o then return end
	confirmer("RETIRER ?", "Retirer " .. string.upper(o.nom) .. " à " .. texteCible() .. " ?", "RETIRER", function() envoyer("retirer", id) end)
end

---------------------------------------------------------------------------
-- CONSTRUCTION DU PANNEAU (une seule fois, à la 1re ouverture)
---------------------------------------------------------------------------
local TOUTES = { un = true, tous = true, hl = true }
local UN_TOUS = { un = true, tous = true }
local UN_HL = { un = true, hl = true }
local UN = { un = true }

-- (2026-12-13, LOBBY v5) rubriques de test tout en bas de l'onglet JOUEUR : luck, VIP de test, vue « joueur normal »,
-- remise à zéro de la progression
local function rubriquesTests(sc)
	-- LUCK
	local cL, rL, vL = rubrique(sc, "LUCK (CHANCE DES CAISSES)", 20, S.THEME.vertHaut)
	U.vLuck = vL
	U.boutonsLuck, U.pastillesLuck = {}, {}
	local max = (C.LUCK and tonumber(C.LUCK.MAX)) or 2
	local mults = {}
	for _, x in ipairs({ 2, 3 }) do -- (2026-12-23) la x1,5 n'existe plus
		if x <= max then table.insert(mults, x) end
	end
	if #mults == 0 then mults = { max } end
	etat.luckMult = etat.luckMult or mults[#mults]
	for i, x in ipairs(mults) do
		local b = bouton(rL, "x" .. nb(x), S.THEME.grisBouton, function()
			etat.luckMult = x
			sur(majDispo, "dispo")
		end, { LayoutOrder = i })
		U.pastillesLuck[x] = b
	end
	S.cadre(rL, { Name = "Espace", LayoutOrder = 9, Size = UDim2.fromOffset(10, H), BackgroundTransparency = 1 })
	local durees = { { "30 S", 30 }, { "3 H", 3 * 3600 }, { "1 JOUR", 86400 }, { "3 JOURS", 3 * 86400 }, { "PERMANENTE", "perm" } }
	for i, du in ipairs(durees) do
		table.insert(U.boutonsLuck, bouton(rL, du[1], du[2] == "perm" and S.THEME.dore or S.THEME.vertHaut, function()
			envoyer("luck", etat.luckMult or mults[#mults], du[2])
		end, { LayoutOrder = 10 + i }, TOUTES))
	end
	U.bRetirerLuck = bouton(rL, "RETIRER LA LUCK", S.THEME.rouge, function() envoyer("retirerLuck") end, { LayoutOrder = 30 }, UN_TOUS)
	note(cL, "Choisis le multiplicateur (x" .. nb(mults[1]) .. (#mults > 1 and (" à x" .. nb(mults[#mults])) or "") .. "), puis la durée. La plus forte s'applique (permanente ou temporaire), jamais d'empilement. Une luck temporaire donnée ici REMPLACE celle en cours et commence maintenant (30 S = pour tester la fin). Le joueur voit les nouvelles chances partout ; dans un pays où les caisses payantes sont interdites, elle ne s'applique pas.", 3)
	U.nLuckBranche = note(cL, "Pas encore branchée côté serveur (E.donnerLuck de l'agent ÉCONOMIE) : boutons grisés.", 4)
	U.nLuckBranche.TextColor3 = S.THEME.orange
	-- VIP DE TEST
	local cV, rV, vV = rubrique(sc, "VIP DE TEST", 21, S.THEME.dore)
	U.vVip = vV
	U.boutonsVip = {
		bouton(rV, "VIP : OUI", S.THEME.dore, function() agir("vip", cibleServeur(), true) end, { LayoutOrder = 1 }, UN),
		bouton(rV, "VIP : NON", S.THEME.grisBouton, function() agir("vip", cibleServeur(), false) end, { LayoutOrder = 2 }, UN),
		bouton(rV, "VRAI VIP", S.THEME.bleu, function() agir("vip", cibleServeur(), nil) end, { LayoutOrder = 3 }, UN),
	}
	note(cV, "Pour un joueur de ce serveur. Rien n'est sauvegardé et son vrai VIP de la saison n'est jamais touché (VRAI VIP = retour à la normale). Il donne aussi luck, pièces et XP x2. Le titre VIP se voit au lobby, au-dessus du pseudo, par tout le monde (pas en match). Le créateur du jeu a d'office ses game pass : VIP : NON permet de voir le jeu sans VIP.", 3)
	U.nVipBranche = note(cV, "Pas encore branché côté serveur (E.basculerVIPTest de l'agent ÉCONOMIE) : boutons grisés.", 4)
	U.nVipBranche.TextColor3 = S.THEME.orange
	-- VOIR COMME UN JOUEUR NORMAL (TOI)
	local cN, rN, vN = rubrique(sc, "VOIR COMME UN JOUEUR NORMAL (TOI)", 22, S.THEME.orange)
	U.vNormal = vN
	U.bNormalOn = bouton(rN, "ACTIVER", S.THEME.orange, function() agir("vueNormale", true) end, { LayoutOrder = 1 })
	U.bNormalOff = bouton(rN, "COUPER", S.THEME.grisBouton, function() agir("vueNormale", false) end, { LayoutOrder = 2, Visible = false })
	note(cN, "Pour TOI seulement, jusqu'à ta déconnexion : le mode testeur (MODE_TESTEUR) et le « tout débloqué » des admins ne s'appliquent plus à tes skins. Tu ne vois et n'équipes que ce que tu possèdes, comme un vrai joueur (utile pour vérifier une remise à zéro, ou une couleur sans son skin de base). Une arme que tu ne possèdes pas est remplacée par Service / le couteau Classic.", 3)
	-- REMISE À ZÉRO
	local cR, rR = rubrique(sc, "REMETTRE À ZÉRO LA PROGRESSION", 23, ROUGE_ERREUR)
	S.contour(cR, 2, S.THEME.rouge, 0.35)
	U.bReset = bouton(rR, "REMETTRE À ZÉRO...", S.THEME.rouge, function() demanderReset() end, { LayoutOrder = 1 })
	note(cR, "Ta progression repart comme celle d'un NOUVEAU joueur (pièces, passe, skins, caisses, stats, classé, luck...). Une fenêtre te montre d'abord, avec tes chiffres, tout ce qui est perdu et ce qui est gardé (reçus d'achats, réglages, game pass, un HOLLYQUILL numéroté) ; il faut ensuite MAINTENIR le bouton 3 secondes. Seulement au lobby, et seulement pour TOI (un autre joueur : seulement dans Studio).", 3)
end

local function pageJoueur(page)
	local sc = defil(page)
	U.aide = note(sc, "", 0)
	-- boîte aux lettres (joueur hors ligne)
	local cB, rB, vB = rubrique(sc, "BOÎTE AUX LETTRES (HORS LIGNE)", 1, S.THEME.cyan)
	U.rBoite, U.vBoite = cB, vB
	cB.Visible = false
	U.bVider = bouton(rB, "ANNULER LES CADEAUX EN ATTENTE", S.THEME.rouge, function()
		confirmer("ANNULER LES CADEAUX ?", "Annuler tous les cadeaux qui attendent ce joueur hors ligne ?", "LES ANNULER", function()
			if agirSeul("boiteVider", etat.hl) then task.delay(1.2, majBoite) end
		end)
	end, { LayoutOrder = 1 })
	U.nBoite = note(cB, "", 3)
	-- PIÈCES
	local c1, r1, v1 = rubrique(sc, "PIÈCES", 2, S.THEME.piece)
	U.vPieces = v1
	for i, n in ipairs({ -1000, 100, 1000, 10000 }) do
		bouton(r1, (n > 0 and "+" or "") .. nb(n), n > 0 and S.THEME.vertHaut or S.THEME.rouge, function() envoyer("pieces", n) end, { LayoutOrder = i })
	end
	local tb1 = champ(r1, "montant : 2500 ou -500", 230, { LayoutOrder = 10 })
	bouton(r1, "DONNER", S.THEME.bleu, function()
		local n = lireEntier(tb1)
		if not n or n == 0 then statut("Tape un montant, comme 2500 (ou -500 pour en retirer)", false) return end
		envoyer("pieces", n)
	end, { LayoutOrder = 11 })
	note(c1, "Jusqu'à 1 000 000 d'un coup. Un montant négatif retire des pièces (jamais sous 0).", 3)
	-- XP
	local _, r2, v2 = rubrique(sc, "XP (PASSE DE COMBAT)", 3, S.THEME.cyan)
	U.vXp = v2
	for i, n in ipairs({ 500, 2500, 10000 }) do
		bouton(r2, "+" .. nb(n) .. " XP", S.THEME.vertHaut, function() envoyer("xp", n) end, { LayoutOrder = i })
	end
	local tb2 = champ(r2, "XP", 130, { LayoutOrder = 10 })
	bouton(r2, "DONNER", S.THEME.bleu, function()
		local n = lireEntier(tb2)
		if not n or n <= 0 then statut("Tape une quantité d'XP, comme 1500", false) return end
		envoyer("xp", n)
	end, { LayoutOrder = 11 })
	-- PALIER
	local c3, r3, v3 = rubrique(sc, "PALIER DU PASSE", 4, S.THEME.violet)
	U.vPalier = v3
	local tb3 = champ(r3, "1 à " .. C.PASSE.PALIERS_MAX, 110, { LayoutOrder = 1 })
	bouton(r3, "METTRE CE PALIER", S.THEME.bleu, function()
		local n = lireEntier(tb3)
		if not n or n < 1 or n > C.PASSE.PALIERS_MAX then statut("Palier : de 1 à " .. C.PASSE.PALIERS_MAX, false) return end
		envoyer("palier", n)
	end, { LayoutOrder = 2 }, UN_HL)
	bouton(r3, "PALIER 1", S.THEME.grisBouton, function() envoyer("palier", 1) end, { LayoutOrder = 3 }, UN_HL)
	bouton(r3, "PALIER " .. C.PASSE.PALIERS_MAX, S.THEME.dore, function() envoyer("palier", C.PASSE.PALIERS_MAX) end, { LayoutOrder = 4 }, UN_HL)
	note(c3, "Met le palier et remet la barre d'XP à 0. Les récompenses des paliers atteints se réclament ensuite dans le passe.", 3)
	-- PREMIUM
	local _, r4, v4 = rubrique(sc, "PASSE PREMIUM", 5, S.THEME.dore)
	U.vPremium = v4
	bouton(r4, "ACTIVER LE PREMIUM", S.THEME.dore, function() envoyer("premium", true) end, { LayoutOrder = 1 })
	bouton(r4, "RETIRER LE PREMIUM", S.THEME.grisBouton, function() envoyer("premium", false) end, { LayoutOrder = 2 })
	-- RÉCOMPENSES DU PASSE
	local c5, r5 = rubrique(sc, "RÉCOMPENSES DU PASSE", 6)
	bouton(r5, "REMETTRE LES RÉCOMPENSES À RÉCLAMER", S.THEME.rouge, function()
		confirmer("REMETTRE LES RÉCOMPENSES ?", "Toutes les récompenses du passe déjà réclamées par " .. texteCible() .. " pourront être réclamées de nouveau.", "REMETTRE", function()
			envoyer("resetPasse")
		end)
	end, { LayoutOrder = 1 }, UN)
	note(c5, "Utile pour retester le passe. Le palier et les objets déjà possédés restent.", 3)
	-- CADEAUX DU JOUR
	local c6, r6, v6 = rubrique(sc, "CADEAUX DU JOUR", 7, S.THEME.rouge)
	U.vJour = v6
	bouton(r6, "JOUR SUIVANT", S.THEME.vertHaut, function() envoyer("jourSuivant") end, { LayoutOrder = 1 }, UN)
	local tb6 = champ(r6, "jour 1 à " .. #C.CONNEXION, 130, { LayoutOrder = 2 })
	bouton(r6, "DONNER CE JOUR", S.THEME.bleu, function()
		local n = lireEntier(tb6)
		if not n or n < 1 or n > #C.CONNEXION then statut("Jour : de 1 à " .. #C.CONNEXION, false) return end
		envoyer("jour", n)
	end, { LayoutOrder = 3 }, UN)
	note(c6, "Donne tout de suite le cadeau de ce jour, comme si on revenait le lendemain (l'écran DAILY REWARDS le montre). Jour 10 pendant Noël = le cadeau de Noël.", 3)
	-- CLASSÉ
	local c7, r7, v7 = rubrique(sc, "RP DU CLASSÉ", 8, S.THEME.violet)
	U.vRp = v7
	local tb7 = champ(r7, "0 à 10 000", 130, { LayoutOrder = 1 })
	bouton(r7, "METTRE CES RP", S.THEME.bleu, function()
		local n = lireEntier(tb7)
		if not n or n < 0 or n > 10000 then statut("RP : de 0 à 10 000", false) return end
		envoyer("rp", n)
	end, { LayoutOrder = 2 }, UN_HL)
	for i, r in ipairs(C.RANGS) do
		bouton(r7, frJeu(r.nom), r.couleur, function() envoyer("rp", r.min) end, { LayoutOrder = 10 + i, TextSize = 15 }, UN_HL)
	end
	note(c7, "Un bouton de rang met les RP au début de ce rang. Le classement RANKED suit (pas depuis Studio).", 3)
	-- (2026-12-13, LOBBY v5) tests : luck, VIP, joueur normal, remise à zéro
	local ok, err = pcall(rubriquesTests, sc)
	if not ok then warn("[ADMIN] rubriques de test : " .. tostring(err)) end
end

local function pageCaisses(page)
	local sc = defil(page)
	note(sc, "DONNER = à la cible.  OUVRIR GRATUIT = tu l'ouvres toi-même tout de suite, avec les vraies chances (et ta luck), et l'ouverture se joue. Un HOLLYQUILL qui sort ici est un #000 (hors des 100).", 0)
	U.vCaisses = {}
	U.boutonsOuvrir = {}
	for i, c in ipairs(C.CAISSES) do
		local carte, rangee, valeur = rubrique(sc, nomCaisse(c), i, c.couleur)
		U.vCaisses[c.id] = valeur
		local img = S.img("caisse_" .. tostring(c.base or c.id))
		if img then S.image(rangee, { Name = "Image", LayoutOrder = 0, Image = img, Size = UDim2.fromOffset(H + 10, H + 10) }) end
		bouton(rangee, "DONNER 1", S.THEME.vertHaut, function() envoyer("caisse", c.id, 1) end, { LayoutOrder = 1 })
		bouton(rangee, "DONNER 5", S.THEME.vertHaut, function() envoyer("caisse", c.id, 5) end, { LayoutOrder = 2 })
		S.cadre(rangee, { Name = "Espace", LayoutOrder = 3, Size = UDim2.fromOffset(12, H), BackgroundTransparency = 1 })
		table.insert(U.boutonsOuvrir, bouton(rangee, "OUVRIR GRATUIT", S.THEME.dore, function() ouvrirGratuit(c.id, 1) end, { LayoutOrder = 4 }))
		table.insert(U.boutonsOuvrir, bouton(rangee, "OUVRIR 5 GRATUITES", S.THEME.dore, function() ouvrirGratuit(c.id, 5) end, { LayoutOrder = 5 }))
		local info = (c.x2 and "2X CHANCE DE HOLLYQUILL.  " or "")
			.. ((c.gagnable or not c.prix) and "Seulement gagnée, jamais vendue." or (pluriel(c.prix, "pièce") .. " dans la boutique."))
			.. (c.evenement == "noel" and "  Événement de Noël." or "")
		note(carte, info, 3)
	end
end

local function ligneObjet(parent, o, i)
	local tactile = S.tactile()
	local b = Instance.new("TextButton")
	b.Name = "Objet_" .. o.id
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.carte
	b.LayoutOrder = i
	b.Size = UDim2.new(1, -6, 0, tactile and 64 or 44)
	S.arrondi(b, 10)
	local bord = S.contour(b, 2, BLANC, 0.9)
	local barre = S.cadre(b, { Name = "Rarete", Position = UDim2.fromOffset(6, 6), Size = UDim2.new(0, 7, 1, -12) })
	S.arrondi(barre, 3)
	S.peindreRarete(barre, o.rarete)
	lbl(b, { Name = "Nom", Position = UDim2.fromOffset(22, 0), Size = UDim2.new(1, -200, 1, 0), Text = string.upper(o.nom), TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local genre = (o.type == "couteau") and "COUTEAU" or (o.bundle and "BUNDLE" or (baseDe(o) and "COULEUR" or "SHERIFF"))
	S.texte(b, { Name = "Genre", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -10, 1, -4), Size = UDim2.fromOffset(180, 16),
		Text = genre .. "  -  " .. nomRarete(o.rarete), TextSize = 13, TextColor3 = S.couleurRarete(o.rarete),
		TextXAlignment = Enum.TextXAlignment.Right })
	local possede = S.texte(b, { Name = "Possede", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 4), Size = UDim2.fromOffset(180, 14),
		Text = "POSSÉDÉ", TextSize = 12, TextColor3 = S.THEME.vertHaut, TextXAlignment = Enum.TextXAlignment.Right, Visible = false })
	S.survol(b, 1.02)
	b.Activated:Connect(function()
		S.son("clic")
		choisirObjet(o.id)
	end)
	b.Parent = parent
	return { cadre = b, bord = bord, possede = possede, objet = o }
end

local function pageObjets(page)
	local tactile = S.tactile()
	local hO = tailleDoigt(40)
	local gauche = S.cadre(page, { Name = "Liste", BackgroundTransparency = 1, Size = UDim2.new(0.56, -6, 1, 0) })
	local droite = S.panneauSombre(page, { Name = "Detail", Position = UDim2.new(0.56, 6, 0, 0), Size = UDim2.new(0.44, -6, 1, 0),
		BackgroundColor3 = S.THEME.carte, BackgroundTransparency = 0.2 })
	U.filtre = S.onglets(gauche, { "TOUT", "SHERIFF", "COUTEAU" }, function(i)
		etat.filtre = i
		filtrerObjets()
	end, { Size = UDim2.new(1, 0, 0, hO) })
	U.recherche = champ(gauche, "chercher (nom ou rareté)", 0, { Position = UDim2.fromOffset(0, hO + 8), Size = UDim2.new(1, -10, 0, H) })
	U.recherche:GetPropertyChangedSignal("Text"):Connect(filtrerObjets)
	local liste = S.defilante(gauche, { Name = "Objets", Position = UDim2.fromOffset(0, hO + H + 16), Size = UDim2.new(1, 0, 1, -(hO + H + 16)) })
	S.liste(liste, 5)
	S.marge(liste, 2, 8, 2, 2)
	U.lignesObjets = {}
	for i, o in ipairs(C.OBJETS) do U.lignesObjets[o.id] = ligneObjet(liste, o, i) end
	filtrerObjets()
	Et.surChange(filtrerObjets) -- (2026-12-31) un couteau sort pendant que le panneau est là
	-- détail de l'objet choisi (aperçu 3D qui tourne)
	S.marge(droite, 12, 12, 12, 12)
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Apercu"
	vp.BackgroundTransparency = 1
	vp.Size = UDim2.new(1, 0, 0.38, 0)
	vp.Parent = droite
	U.vpObjet = vp
	U.nomObjet = S.titre(droite, "CHOISIS UN OBJET", { Position = UDim2.new(0, 0, 0.38, 4), Size = UDim2.new(1, 0, 0, 32), TextSize = 26,
		TextTruncate = Enum.TextTruncate.AtEnd })
	U.rareteObjet = S.cadre(droite, { Name = "Pastilles", Position = UDim2.new(0, 0, 0.38, 42), Size = UDim2.new(1, 0, 0, 24), BackgroundTransparency = 1 })
	S.liste(U.rareteObjet, 6, true, Enum.HorizontalAlignment.Center)
	-- texte + échelle des raretés : dans une zone qui défile (petit écran)
	local zone = S.defilante(droite, { Name = "Zone", Position = UDim2.new(0, 0, 0.38, 74), Size = UDim2.new(1, 0, 0.62, -(74 + H + 10)) })
	S.liste(zone, 10)
	U.infoObjet = S.texte(zone, { Name = "Info", LayoutOrder = 1, Size = UDim2.new(1, -8, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, Text = "",
		TextSize = 15, TextWrapped = true, TextColor3 = S.THEME.gris, TextYAlignment = Enum.TextYAlignment.Top, TextXAlignment = Enum.TextXAlignment.Left })
	-- (2026-12-13, LOBBY v5) l'échelle des raretés (C.RARETES, de la plus commune à la plus rare), quand rien n'est choisi
	U.legende = S.cadre(zone, { Name = "Legende", LayoutOrder = 2, Size = UDim2.new(1, -8, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
	local ll = S.liste(U.legende, 6, true, Enum.HorizontalAlignment.Center)
	pcall(function() ll.Wraps = true end)
	for i, r in ipairs(C.RARETES) do pastilleRarete(U.legende, r.id, { LayoutOrder = i }) end
	U.bDonnerObjet = bouton(droite, "DONNER", S.THEME.vertHaut, donnerObjet, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(0.5, -5, 0, H), AutomaticSize = Enum.AutomaticSize.None })
	U.bRetirerObjet = bouton(droite, "RETIRER", S.THEME.rouge, retirerObjet, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1),
		Size = UDim2.new(0.5, -5, 0, H), AutomaticSize = Enum.AutomaticSize.None })
	U.filtre.choisir(1)
end

local function pageManche(page)
	local sc = defil(page)
	U.nonBranche = note(sc, "", 0)
	-- invincibilité de l'admin (le « GOD MODE » ; avant : touche F2, devenue la touche du panneau)
	local c0, r0, v0 = rubrique(sc, "INVINCIBLE (TOI)", 0, S.THEME.dore)
	U.vDieu = v0
	local function dieu(on)
		local re = ReplicatedStorage:FindFirstChild("ArenaRemotes") and ReplicatedStorage.ArenaRemotes:FindFirstChild("Admin")
		if not re then statut("Pas connecté au serveur", false) return end
		re:FireServer(on)
		statut(on and "Invincible : tu ne prends aucun dégât" or "Invincible coupé", true)
	end
	U.bDieuOn = bouton(r0, "INVINCIBLE : OUI", S.THEME.dore, function() dieu(true) end, { LayoutOrder = 1 })
	U.bDieuOff = bouton(r0, "INVINCIBLE : NON", S.THEME.grisBouton, function() dieu(false) end, { LayoutOrder = 2 })
	note(c0, "Le « GOD MODE » : tu ne prends aucun dégât (balles, couteau, barils). Seulement toi. Dans Studio, il est activé au départ.", 3)
	local c1, r1, v1 = rubrique(sc, "MATCH", 1, S.THEME.vertHaut)
	U.vManche = v1
	U.bLancer = bouton(r1, "LANCER MAINTENANT", S.THEME.vertHaut, function() agirSeul("manche", "lancer") end, { LayoutOrder = 1 })
	U.bFinir = bouton(r1, "FINIR LE MATCH", S.THEME.rouge, function()
		confirmer("FINIR LE MATCH ?", "Le match se termine maintenant pour tout le monde. Les scores et les récompenses sont donnés comme une fin normale.", "FINIR LE MATCH", function()
			agirSeul("manche", "finir")
		end)
	end, { LayoutOrder = 2 })
	U.nManche = note(c1, "", 3)
	-- bots
	local c2, r2, v2 = rubrique(sc, "BOTS", 2, S.THEME.orange)
	U.vBots = v2
	U.bPause = bouton(r2, "METTRE LES BOTS EN PAUSE", S.THEME.orange, function() agir("manche", "pause", true) end, { LayoutOrder = 1 })
	U.bReprendre = bouton(r2, "RELANCER LES BOTS", S.THEME.vertHaut, function() agir("manche", "pause", false) end, { LayoutOrder = 2, Visible = false })
	note(c2, "Les bots en pause restent immobiles et ne tirent pas. La pause dure seulement pour le match en cours : au match suivant, ils rebougent.", 3)
	-- outils de test : ce que faisaient les touches F3 à F8 de l'ancien texte admin jaune
	local cT, rT, vT = rubrique(sc, "OUTILS DE TEST", 3, S.THEME.violet)
	U.vTest = vT
	local function test(action, regard)
		local re = ReplicatedStorage:FindFirstChild("ArenaRemotes") and ReplicatedStorage.ArenaRemotes:FindFirstChild("AdminTest")
		if not re then statut("Pas connecté au serveur", false) return false end
		re:FireServer(action, regard)
		return true
	end
	local function mannequin(protege)
		local cam = workspace.CurrentCamera
		if not cam then return end
		if test(protege and "mannequinProtege" or "mannequin", cam.CFrame.LookVector) then
			statut(protege and "Mannequin protégé posé là où tu vises" or "Mannequin posé là où tu vises", true)
		end
	end
	U.bMannequin = bouton(rT, "MANNEQUIN", S.THEME.vertHaut, function() mannequin(false) end, { LayoutOrder = 1 })
	U.bMannequinP = bouton(rT, "MANNEQUIN PROTÉGÉ", S.THEME.bleu, function() mannequin(true) end, { LayoutOrder = 2 })
	bouton(rT, "RETIRER LES MANNEQUINS", S.THEME.rouge, function()
		if test("retirer") then statut("Mannequins retirés", true) end
	end, { LayoutOrder = 3 })
	U.bDebug = bouton(rT, "DEBUG DES BALLES : NON", S.THEME.grisBouton, function()
		if test("debug") then statut("Debug des balles basculé", true) end
		task.delay(0.3, function() sur(majManche, "manche") end)
	end, { LayoutOrder = 4 })
	U.bRalenti = bouton(rT, "BALLES AU RALENTI : NON", S.THEME.grisBouton, function()
		if test("ralenti") then statut("Balles au ralenti basculées", true) end
		task.delay(0.3, function() sur(majManche, "manche") end)
	end, { LayoutOrder = 5 })
	note(cT, "MANNEQUIN : un mannequin debout là où tu vises (en match seulement ; PROTÉGÉ = on ne peut pas le blesser, pour le regarder). DEBUG DES BALLES : dessine le trajet des balles (client et serveur). BALLES AU RALENTI : les balles vont 10 fois moins vite, pour tout le monde.", 3)
	-- map suivante
	local c3, r3, v3 = rubrique(sc, "MAP SUIVANTE", 4, S.THEME.cyan)
	U.vCarte = v3
	for i, m in ipairs(cartesAdmin()) do
		if type(m) == "table" and type(m.id) == "string" then
			bouton(r3, tostring(m.nom or m.id), couleurHex(m.couleur), function() agir("manche", "carte", m.id) end, { LayoutOrder = i })
		end
	end
	bouton(r3, "RETOUR AU VOTE", S.THEME.grisBouton, function() agir("manche", "carte", "") end, { LayoutOrder = 99 })
	note(c3, "Pendant le vote : le match commence tout de suite sur cette map. Sinon : le prochain match saute le vote et prend cette map.", 3)
	-- message à tout le serveur
	local c4, r4 = rubrique(sc, "MESSAGE À TOUT LE MONDE", 5, S.THEME.dore)
	U.tbMessage = champ(r4, "Écris un message (150 lettres au plus)", 470, { LayoutOrder = 1 })
	bouton(r4, "ENVOYER", S.THEME.bleu, function()
		local t = U.tbMessage.Text or ""
		if string.match(t, "^%s*$") then statut("Écris d'abord un message", false) return end
		if agirSeul("message", t) then U.tbMessage.Text = "" end
	end, { LayoutOrder = 2 })
	note(c4, "Affiché en grand chez tous les joueurs de ce serveur, au lobby et en match (vérifié par le filtre de texte de Roblox). Il s'affiche tel que tu l'écris : il n'est pas traduit.", 3)
end

local function pageInfos(page)
	local sc = defil(page)
	local c1, _, v1 = rubrique(sc, "HOLLYQUILL RESTANTS", 1, C.RARETE.LIMITED and C.RARETE.LIMITED.couleur or S.THEME.rouge)
	U.vHolly = v1
	note(c1, "Exemplaires numérotés qui restent dans tout le jeu (tous les serveurs). Un HOLLYQUILL donné à un joueur en prend un ; ceux des admins (#000) et les OUVRIR GRATUIT, non.", 3)
	local c2, _, v2 = rubrique(sc, "ÉVÉNEMENT DE NOËL", 2, S.THEME.rouge)
	U.vNoel = v2
	U.nNoel = note(c2, "", 3)
	-- (2026-12-23) VIP DE SAISON : où on en est, et quoi faire
	local cs, _, vs = rubrique(sc, "SAISON DU VIP", 2, S.THEME.dore)
	U.vSaison, U.nSaison = vs, note(cs, "", 3)
	local c3, _, v3 = rubrique(sc, "MODE TESTEUR (MODE_TESTEUR)", 3, S.THEME.orange)
	U.vTesteur = v3
	U.nTesteur = note(c3, "", 3)
	local c4, _, v4 = rubrique(sc, "CLASSÉ", 4, S.THEME.violet)
	U.vClasse = v4
	note(c4, "Les admins peuvent entrer dans le classé avant son ouverture (tests).", 3)
	local c5, _, v5 = rubrique(sc, "SERVEUR", 5)
	U.vServeur = v5
	U.nServeur = note(c5, "", 3)
	local c6, _, v6 = rubrique(sc, "HISTORIQUE (TOUS LES ADMINS, CE SERVEUR)", 6, S.THEME.cyan)
	U.vHisto = v6
	U.histo = S.cadre(c6, { Name = "Lignes", LayoutOrder = 3, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y })
	S.liste(U.histo, 4)
end

local function construireTete(cadre)
	S.titre(cadre, "PANNEAU ADMIN", { Position = UDim2.fromOffset(22, 12), Size = UDim2.fromOffset(250, 40), TextSize = 30,
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(255, 130, 135) })
	local pil = S.pill(cadre, { Name = "Cible", Position = UDim2.fromOffset(282, 14), Size = UDim2.fromOffset(0, 38) })
	S.texte(pil, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X, Text = "CIBLE :", TextSize = 16, TextColor3 = S.THEME.gris })
	U.cibleTitre = lbl(pil, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 19,
		TextColor3 = S.THEME.accent, TextTruncate = Enum.TextTruncate.AtEnd })
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(420, 30)
	lim.Parent = U.cibleTitre
	local taille = tailleDoigt(44)
	local x = S.boutonRond(cadre, "X", S.THEME.rouge, { Name = "Fermer", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 10),
		Size = UDim2.fromOffset(taille, taille), TextSize = 24 })
	x:SetAttribute("SansSon", true) -- fermer() joue « Fermer »
	x.Activated:Connect(function() fermer() end)
	-- (2026-12-13, LOBBY v5) rappel : « voir comme un joueur normal » est actif
	U.pilNormal = S.pill(cadre, { Name = "VueNormale", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -(taille + 26), 0, 14),
		Size = UDim2.fromOffset(0, 38), BackgroundColor3 = S.THEME.orange, BackgroundTransparency = 0.15, Visible = false })
	lbl(U.pilNormal, { Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X, Text = "VUE JOUEUR NORMAL", TextSize = 16 })
end

local function construireGauche(cadre)
	local g = S.cadre(cadre, { Name = "Cibles", Position = UDim2.fromOffset(16, 66), Size = UDim2.new(0, 272, 1, -(66 + 54)), BackgroundTransparency = 1 })
	lbl(g, { Size = UDim2.new(1, 0, 0, 22), Text = "CIBLE", TextSize = 18, TextXAlignment = Enum.TextXAlignment.Left })
	U.bMoi = bouton(g, "MOI", S.THEME.bleu, function() choisirCible("moi") end,
		{ Position = UDim2.fromOffset(0, 28), Size = UDim2.new(0.4, -4, 0, H), AutomaticSize = Enum.AutomaticSize.None })
	U.bTous = bouton(g, "TOUT LE MONDE", S.THEME.grisBouton, function() choisirCible("tous") end,
		{ Position = UDim2.new(0.4, 4, 0, 28), Size = UDim2.new(0.6, -4, 0, H), AutomaticSize = Enum.AutomaticSize.None, TextSize = H >= 50 and 17 or 16 })
	local hBas = 22 + 6 + H
	U.listeJoueurs = S.defilante(g, { Name = "Joueurs", Position = UDim2.fromOffset(0, 36 + H), Size = UDim2.new(1, 0, 1, -(36 + H + hBas + 10)) })
	S.liste(U.listeJoueurs, 6)
	S.marge(U.listeJoueurs, 2, 6, 2, 2)
	U.lignes = {}
	local bas = S.cadre(g, { Name = "HorsLigne", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, hBas), BackgroundTransparency = 1 })
	S.texte(bas, { Size = UDim2.new(1, 0, 0, 22), Text = "JOUEUR HORS LIGNE (USER ID)", TextSize = 15, TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	U.tbHl = champ(bas, "User ID", 0, { Position = UDim2.fromOffset(0, 28), Size = UDim2.new(1, -108, 0, H) })
	bouton(bas, "CHOISIR", S.THEME.bleu, choisirHorsLigne, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 28), Size = UDim2.fromOffset(100, H),
		AutomaticSize = Enum.AutomaticSize.None })
end

-- (2026-12-23, demande du user) ADMINS : le OWNER nomme et retire des admins (joueur présent = la cible à gauche, ou pseudo
-- d'un absent) ; tous les admins voient la liste et le journal de tout ce qui a été fait, sur tous les serveurs. Tout est
-- revérifié par le serveur (AdminLobby : A.nommer, A.destituer refusent un simple admin).
local function majAdmins(forcer)
	if not U.listeAdmins then return end
	if not forcer and os.clock() - (etat.lusAdmins or -99) < 5 then return end
	etat.lusAdmins = os.clock()
	local ok, r = appeler("admins")
	if not ok or type(r) ~= "table" then return end
	U.rNommer.Visible = r.proprio == true
	U.vAdmins.Text = #r.admins .. " / " .. tostring(r.max)
	local cle = tostring(r.proprio)
	for _, a in ipairs(r.admins) do cle = cle .. "|" .. tostring(a.u) .. tostring(a.ici) end
	if cle ~= U.cleAdmins then
		U.cleAdmins = cle
		for _, ch in ipairs(U.listeAdmins:GetChildren()) do
			if ch:IsA("GuiObject") then ch:Destroy() end
		end
		if #r.admins == 0 then
			note(U.listeAdmins, "Aucun admin nommé. Toi, tu es le OWNER : personne ne peut te retirer.", 1)
		end
		for i, a in ipairs(r.admins) do
			local row = S.cadre(U.listeAdmins, { Name = "Admin", LayoutOrder = i, Size = UDim2.new(1, 0, 0, H), BackgroundColor3 = S.THEME.pilule, BackgroundTransparency = 0.3 })
			S.arrondi(row, 10)
			lbl(row, { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(0.4, -12, 1, 0), Text = tostring(a.n), TextSize = 18, TextXAlignment = Enum.TextXAlignment.Left,
				TextTruncate = Enum.TextTruncate.AtEnd })
			S.texte(row, { Position = UDim2.fromScale(0.4, 0), Size = UDim2.new(0.6, -130, 1, 0), TextSize = 15, TextColor3 = a.ici and S.THEME.vertHaut or S.THEME.gris,
				TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd,
				Text = (a.ici and "SUR CE SERVEUR   " or "") .. "admin depuis le " .. os.date("%d/%m/%Y", tonumber(a.t) or 0) })
			if r.proprio then
				bouton(row, "RETIRER", S.THEME.rouge, function()
					confirmer("RETIRER CET ADMIN ?", tostring(a.n) .. " perd le panneau et le titre ADMIN tout de suite, sur tous les serveurs.", "RETIRER", function()
						agirSeul("destituer", a.u)
						majAdmins(true)
					end)
				end, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -4, 0.5, 0), Size = UDim2.fromOffset(116, H - 8), AutomaticSize = Enum.AutomaticSize.None })
			end
		end
	end
	local l = type(r.journal) == "table" and r.journal or {}
	local cleJ = l[1] and (#l .. "|" .. tostring(l[1].t) .. tostring(l[1].quoi)) or "vide"
	if cleJ == U.cleJournal then return end
	U.cleJournal = cleJ
	U.vJournal.Text = #l == 0 and "RIEN POUR L'INSTANT" or (#l == 1 and "1 ACTION" or (#l .. " DERNIÈRES ACTIONS"))
	for _, ch in ipairs(U.journal:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	for i, e in ipairs(l) do
		S.texte(U.journal, { LayoutOrder = i, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, TextWrapped = true,
			TextXAlignment = Enum.TextXAlignment.Left, TextSize = 15, TextColor3 = (i == 1) and BLANC or S.THEME.gris,
			Text = os.date("%d/%m %H:%M", tonumber(e.t) or 0) .. "   " .. tostring(e.qui) .. "   " .. tostring(e.quoi) .. "   ->   " .. tostring(e.cible) })
	end
end

local function pageAdmins(page)
	local sc = defil(page)
	local c1, r1 = rubrique(sc, "NOMMER UN ADMIN", 1, S.THEME.dore)
	U.rNommer = c1
	local tb = champ(r1, "pseudo Roblox", 230, { LayoutOrder = 1 })
	local function nommer(qui, nom)
		confirmer("NOMMER ADMIN ?", nom .. " aura ton panneau (donner, ouvrir des caisses, gérer le match...). Toi seul peux : retirer quelque chose à un joueur, donner un HOLLYQUILL, changer ton compte, nommer des admins.", "NOMMER", function()
			if agirSeul("nommer", qui) then tb.Text = "" end
			majAdmins(true)
		end)
	end
	bouton(r1, "NOMMER", S.THEME.vertHaut, function()
		local s = (string.gsub(tb.Text or "", "[%s@]", ""))
		if s == "" then statut("Tape le pseudo Roblox de la personne (pas son nom d'affichage)", false) return end
		nommer(s, s)
	end, { LayoutOrder = 2 })
	bouton(r1, "NOMMER LA CIBLE", S.THEME.bleu, function()
		if type(etat.cible) ~= "number" and not (etat.cible == "hl" and etat.hl) then
			statut("Choisis d'abord un joueur à gauche", false)
			return
		end
		nommer(etat.cible == "hl" and etat.hl or etat.cible, texteCible())
	end, { LayoutOrder = 3 })
	note(c1, "Le titre ADMIN apparaît au-dessus de sa tête au lobby. Ses exemplaires numérotés deviennent #000, comme les tiens. Toi seul peux nommer des admins, retirer quelque chose à un joueur ou donner un HOLLYQUILL.", 3)
	local c2, r2, v2 = rubrique(sc, "LES ADMINS", 2, S.THEME.cyan)
	U.vAdmins = v2
	r2:FindFirstChildOfClass("UIListLayout").Padding = UDim.new(0, 6)
	U.listeAdmins = r2
	local c3, _, v3 = rubrique(sc, "JOURNAL DE TOUS LES SERVEURS", 3, S.THEME.cyan)
	U.vJournal = v3
	U.journal = S.cadre(c3, { Name = "Lignes", LayoutOrder = 3, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y })
	S.liste(U.journal, 4)
	U.rNommer.Visible = false
end

local ONGLETS = { "JOUEUR", "CAISSES", "OBJETS", "MATCH", "ADMINS", "INFOS" }
local function construireDroite(cadre)
	local d = S.cadre(cadre, { Name = "Droite", Position = UDim2.fromOffset(304, 66), Size = UDim2.new(1, -320, 1, -(66 + 54)), BackgroundTransparency = 1 })
	local hO = tailleDoigt(40)
	U.pages = {}
	for i = 1, #ONGLETS do
		U.pages[i] = S.cadre(d, { Name = "Page_" .. ONGLETS[i], Position = UDim2.fromOffset(0, hO + 10), Size = UDim2.new(1, 0, 1, -(hO + 10)),
			BackgroundTransparency = 1, Visible = i == 1 })
	end
	U.onglets = S.onglets(d, ONGLETS, function(i)
		etat.onglet = i
		for k, p in ipairs(U.pages) do p.Visible = (k == i) end
		majTout()
		if ONGLETS[i] == "ADMINS" then task.spawn(majAdmins, true) end
	end, { Size = UDim2.new(1, 0, 0, hO) })
	local pages = { pageJoueur, pageCaisses, pageObjets, pageManche, pageAdmins, pageInfos }
	for i, f in ipairs(pages) do
		local ok, err = pcall(f, U.pages[i])
		if not ok then warn("[ADMIN] page " .. ONGLETS[i] .. " : " .. tostring(err)) end
	end
	U.onglets.choisir(1)
end

local function construirePanneau()
	local tactile = S.tactile()
	H = tailleDoigt(42)
	local cadre = S.cadre(guiPanneau, { Name = "PanneauAdmin", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		-- au doigt : presque tout l'écran malgré l'échelle (même calcul que majTailleCadre, plus bas)
		Size = tactile and UDim2.fromScale(0.96 / math.max(echelleUI, 0.1), 0.94 / math.max(echelleUI, 0.1)) or UDim2.fromScale(0.82, 0.88),
		BackgroundColor3 = S.THEME.panneau,
		BackgroundTransparency = 0.03, Visible = false, Active = true, ZIndex = 5 })
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(1120, 720)
	lim.Parent = cadre
	S.arrondi(cadre, S.RAYON.panneau)
	S.contour(cadre, 3, ROUGE_ADMIN, 0.15) -- liseré rouge : c'est l'outil admin, pas un menu du jeu
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(BLANC, Color3.fromRGB(196, 198, 210))
	g.Parent = cadre
	U.ech = Instance.new("UIScale")
	U.ech.Parent = cadre
	U.cadre = cadre
	construireTete(cadre)
	construireGauche(cadre)
	construireDroite(cadre)
	U.statut = S.texte(cadre, { Name = "Statut", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 22, 1, -10), Size = UDim2.new(1, -44, 0, 34),
		Text = "Choisis une cible à gauche, puis ce que tu veux lui donner.", TextSize = 18, TextColor3 = S.THEME.gris,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.contourTexte(U.statut, 1.5, S.ENCRE, 0)
end

---------------------------------------------------------------------------
-- OUVRIR / FERMER / RAFRAÎCHIR
---------------------------------------------------------------------------
rafraichir = function()
	if not rf or not etat.construit or not etat.ouvert then return end
	local cible = cibleServeur()
	local ok, res = appeler("infos", cible)
	if not ok or type(res) ~= "table" then return end
	if cibleServeur() ~= cible then return end -- la cible a changé pendant la demande : la suivante suivra
	etat.donnees = res
	majTout()
	if ONGLETS[etat.onglet or 1] == "ADMINS" then majAdmins() end
end

local connRotation = nil
fermer = function()
	if not etat.ouvert then return end
	etat.ouvert = false
	P.cacherChat("admin", false)
	etat.jeton += 1
	if U.cadre then U.cadre.Visible = false end
	if U.confirmation and U.confirmation.Parent then U.confirmation:Destroy() end
	if connRotation then
		connRotation:Disconnect()
		connRotation = nil
	end
	S.son("Fermer")
	majSouris()
end

ouvrir = function()
	if etat.ouvert or joueur:GetAttribute("Admin") ~= true then return end
	if not etat.construit then
		local ok, err = pcall(construirePanneau)
		if not ok then
			warn("[ADMIN] panneau : " .. tostring(err))
			if U.cadre then U.cadre:Destroy() end
			U.cadre = nil
			return
		end
		etat.construit = true
	end
	etat.ouvert = true
	P.cacherChat("admin", true) -- (2026-12-23) la fenêtre de discussion recouvrait les cibles
	U.cadre.Visible = true
	U.ech.Scale = 0.95
	S.tween(U.ech, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	S.son("Ouvrir")
	majSouris()
	majTout()
	if not rf then statut("Connexion au serveur...", nil) end
	etat.jeton += 1
	local mon = etat.jeton
	-- infos toutes les 2 s, chrono de la manche (et de la luck) toutes les 0,5 s (tant que le panneau est ouvert)
	task.spawn(function()
		while etat.ouvert and etat.jeton == mon do
			rafraichir()
			for _ = 1, 4 do
				if not (etat.ouvert and etat.jeton == mon) then return end
				sur(majManche, "manche")
				task.wait(0.5)
			end
		end
	end)
	-- l'aperçu 3D de l'objet choisi tourne doucement
	connRotation = RunService.RenderStepped:Connect(function(dt)
		if etat.onglet ~= 3 or not U.apercu then return end
		etat.angle = (etat.angle + dt * 30) % 360
		U.apercu.placer(18 + etat.angle)
	end)
end

---------------------------------------------------------------------------
-- BANDEAU D'ANNONCE (pour TOUS les joueurs : message d'un admin, déjà filtré par le serveur)
-- Dans son propre ScreenGui (PAS « SansTraduction ») : le titre « ANNOUNCEMENT » est traduit par le jeu chez les
-- joueurs ; chez un admin il est écrit « ANNONCE » (et coupé de la traduction). Le message n'est JAMAIS traduit.
---------------------------------------------------------------------------
local function montrerAnnonce(t)
	if type(t) ~= "table" or type(t.texte) ~= "string" or not guiAnnonce then return end
	if U.annonce and U.annonce.Parent then U.annonce:Destroy() end
	local admin = joueur:GetAttribute("Admin") == true
	local y = ctx.dansLobby() and 200 or 256 -- sous les pilules du haut (lobby) / sous le classement du haut (match)
	local b = S.panneauSombre(guiAnnonce, { Name = "AnnonceAdmin", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -180),
		Size = UDim2.fromOffset(760, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 0.04, ZIndex = 60 })
	S.contour(b, 3, S.THEME.dore, 0)
	S.marge(b, 12, 22, 14, 22)
	S.liste(b, 6, false, Enum.HorizontalAlignment.Center)
	local titre = Instance.new("TextLabel")
	if admin then
		titre:SetAttribute("SansTraduction", true) -- avant d'entrer dans l'écran : ClientTraduction ne le suit jamais
		titre.AutoLocalize = false
	end
	S.appliquer(titre, { Name = "Titre", LayoutOrder = 1, Size = UDim2.new(1, 0, 0, 24), Text = admin and "ANNONCE" or "ANNOUNCEMENT", TextSize = 20,
		TextColor3 = S.THEME.dore, ZIndex = 61, BackgroundTransparency = 1, Font = S.POLICE })
	S.contourTexte(titre, 1.5, S.ENCRE, 0)
	titre.Parent = b
	local message = Instance.new("TextLabel")
	message:SetAttribute("SansTraduction", true) -- le message reste tel que l'admin l'a écrit
	message.AutoLocalize = false
	S.appliquer(message, { Name = "Message", LayoutOrder = 2, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, Text = t.texte,
		TextSize = 24, TextWrapped = true, ZIndex = 61, BackgroundTransparency = 1, Font = S.POLICE, TextColor3 = BLANC })
	S.contourTexte(message, 1.5, S.ENCRE, 0)
	message.Parent = b
	U.annonce = b
	S.tween(b, 0.4, { Position = UDim2.new(0.5, 0, 0, y) }, Enum.EasingStyle.Back)
	S.son("Reclamer", 1.1, 0.4)
	task.delay(7, function()
		if not b.Parent then return end
		S.tween(b, 0.3, { Position = UDim2.new(0.5, 0, 0, -180) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.32, function()
			if b.Parent then b:Destroy() end
		end)
	end)
end

---------------------------------------------------------------------------
-- SCREENGUIS ET BOUTON ADMIN
---------------------------------------------------------------------------
-- taille du panneau : au doigt, presque tout l'écran QUELLE QUE SOIT l'échelle (l'UIScale du ScreenGui rapetisse aussi
-- les tailles en %, d'où la division) ; à la souris, 82 % x 88 % (plafonné à 1120 x 720)
local function majTailleCadre()
	if not U.cadre then return end
	if S.tactile() then
		local s = math.max(echelleUI, 0.1)
		U.cadre.Size = UDim2.fromScale(0.96 / s, 0.94 / s)
	else
		U.cadre.Size = UDim2.fromScale(0.82, 0.88)
	end
end

-- même échelle que les menus du lobby (petit écran = un peu plus petit, jamais illisible) ; au doigt, jamais sous 0,7
-- (une commande de 64 fait alors au moins 44 px à l'écran). principal = le ScreenGui du panneau (echelleUI suit).
local function echelle(gui, principal)
	local ech = Instance.new("UIScale")
	ech.Parent = gui
	local function majEchelle()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		ech.Scale = S.Ecran.telephone(vs) and 0.62 or math.clamp(math.min(vs.Y / 900, vs.X / 1450), S.tactile() and 0.7 or 0.62, 1.1)
		if principal then
			echelleUI = ech.Scale
			majTailleCadre()
		end
	end
	local connCam = nil
	local function suivreCamera()
		if connCam then connCam:Disconnect() end
		local cam = workspace.CurrentCamera
		connCam = cam and cam:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle) or nil
		majEchelle()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(suivreCamera)
	suivreCamera()
end

-- (2026-12-13, LOBBY v5) écran EN FRANÇAIS pour tous les admins : ni la traduction du jeu (attribut SansTraduction,
-- respecté par ClientTraduction) ni la traduction automatique de Roblox (AutoLocalize = false sur tout ce qu'il contient)
local function sansTraduction(gui)
	gui:SetAttribute("SansTraduction", true)
	gui.AutoLocalize = false
	gui.DescendantAdded:Connect(function(o)
		if o:IsA("GuiBase2d") then o.AutoLocalize = false end
	end)
end

local function creerGuiPanneau()
	guiPanneau = Instance.new("ScreenGui")
	guiPanneau.Name = "ArenaAdminPanneau"
	guiPanneau.ResetOnSpawn = false
	guiPanneau.IgnoreGuiInset = true
	guiPanneau.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	guiPanneau.DisplayOrder = 56 -- au-dessus des menus du lobby (6), du vote (10) et du texte admin d'ArenaJeu (50)
	sansTraduction(guiPanneau) -- AVANT d'entrer dans PlayerGui
	echelle(guiPanneau, true)
	guiPanneau.Parent = joueur:WaitForChild("PlayerGui")
	-- bandeau d'annonce : à part (vu par tous, traduit par le jeu sauf le message)
	guiAnnonce = Instance.new("ScreenGui")
	guiAnnonce.Name = "ArenaAdminAnnonce"
	guiAnnonce.ResetOnSpawn = false
	guiAnnonce.IgnoreGuiInset = true
	guiAnnonce.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	guiAnnonce.DisplayOrder = 57
	echelle(guiAnnonce)
	guiAnnonce.Parent = joueur:WaitForChild("PlayerGui")
end

local function creerBouton()
	if guiBouton then return end
	guiBouton = Instance.new("ScreenGui")
	guiBouton.Name = "ArenaAdminBouton"
	guiBouton.ResetOnSpawn = false
	guiBouton.IgnoreGuiInset = true
	-- sous les menus du lobby (6) : un menu ouvert le recouvre au lieu d'avoir le bouton par-dessus son titre ; reste
	-- au-dessus du HUD du match (1). Le panneau admin, lui, reste tout en haut (56).
	guiBouton.DisplayOrder = 4
	sansTraduction(guiBouton)
	guiBouton.Parent = joueur:WaitForChild("PlayerGui")
	local clavier = UserInputService.KeyboardEnabled
	-- (2026-12-21) téléphone : un petit bouton (il cachait les pièces du lobby et le haut du classement en match)
	local tel = S.Ecran.telephone()
	local largeur = tel and 58 or clavier and 128 or 100
	local b = S.boutonAction(guiBouton, clavier and "ADMIN  F2" or "ADMIN", S.THEME.rouge, { Name = "BoutonAdmin", Size = UDim2.fromOffset(largeur, tel and 28 or 44), TextSize = tel and 12 or 19 })
	b:SetAttribute("SansSon", true) -- ouvrir / fermer jouent leur son
	b.Activated:Connect(function()
		if etat.ouvert then fermer() else ouvrir() end
	end)
	U.bouton = b
	-- dans la barre du haut, juste à droite des boutons Roblox (GuiService.TopbarInset = la place libre de la barre) ;
	-- secours : en haut à gauche, sous les boutons Roblox
	local function placer()
		local r = GuiService.TopbarInset
		if r.Width >= 140 and r.Height >= 30 and not tel then
			local h = math.clamp(r.Height - 8, S.tactile() and 44 or 36, 48) -- tablette : 44 px au moins
			b.Size = UDim2.fromOffset(largeur, h)
			b.Position = UDim2.fromOffset(r.Min.X + 8, math.max(0, r.Min.Y + math.floor((r.Height - h) / 2)))
		else
			b.Size = UDim2.fromOffset(largeur, tel and 28 or 44)
			b.Position = UDim2.fromOffset(tel and 9 or 14, 58)
		end
	end
	GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(placer)
	placer()
	-- la vitrine d'armes (attribut local « VitrineOuverte ») montre une scène 3D plein écran : le bouton passait
	-- par-dessus son titre -> caché tant qu'elle est ouverte (F2 marche toujours)
	-- (2026-12-18, OUVERTURE v2) pareil pendant l'ouverture des caisses (attribut local « OuvertureCaisse ») : le
	-- bouton rouge restait par-dessus la révélation
	local function majVitrine()
		guiBouton.Enabled = joueur:GetAttribute("VitrineOuverte") ~= true and joueur:GetAttribute("OuvertureCaisse") ~= true
	end
	joueur:GetAttributeChangedSignal("VitrineOuverte"):Connect(majVitrine)
	joueur:GetAttributeChangedSignal("OuvertureCaisse"):Connect(majVitrine)
	majVitrine()
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	creerGuiPanneau()
	-- dictionnaire français du jeu chargé d'avance (noms des caisses, raretés, rangs du panneau), sans rien bloquer
	if joueur:GetAttribute("Admin") == true or RunService:IsStudio() then
		task.spawn(function()
			frJeu("COMMON")
			if Tr and type(Tr.attendre) == "function" then pcall(Tr.attendre, "fr", 30) end
		end)
	end
	-- bandeau des messages d'admin : pour tout le monde (sans bloquer le chargement des autres menus)
	task.spawn(function()
		local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
		local re = remotes:WaitForChild("AdminAnnonce", 60)
		if re then
			re.OnClientEvent:Connect(function(t)
				local function montrer()
					local ok, err = pcall(montrerAnnonce, t)
					if not ok then warn("[ADMIN] annonce : " .. tostring(err)) end
				end
				-- (2026-12-18, OUVERTURE v2) jamais par-dessus l'ouverture des caisses : elle attend la fin
				local Ou = ctx and ctx.modules and ctx.modules.Ouverture
				if Ou and type(Ou.enCours) == "function" and Ou.enCours() and type(Ou.differer) == "function" then
					Ou.differer(montrer)
				else
					montrer()
				end
			end)
		end
	end)
	-- bouton ADMIN : seulement si le serveur nous a donné l'attribut « Admin »
	local function majAdmin()
		local admin = joueur:GetAttribute("Admin") == true
		if admin then
			creerBouton()
			if not rf then
				task.spawn(function()
					local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
					local f = remotes:WaitForChild("AdminPanneau", 60)
					if f and not rf then
						rf = f
						if etat.ouvert then
							statut("Connecté", nil)
							task.spawn(rafraichir)
						end
					end
				end)
			end
		end
		if U.bouton then U.bouton.Visible = admin end
		if not admin then fermer() end
	end
	joueur:GetAttributeChangedSignal("Admin"):Connect(majAdmin)
	majAdmin()
	-- touche F2 = ouvrir / fermer le panneau (pas en tapant dans une case ; mais F2 ferme toujours)
	UserInputService.InputBegan:Connect(function(input, gpe)
		if input.KeyCode ~= Enum.KeyCode.F2 or joueur:GetAttribute("Admin") ~= true then return end
		if etat.ouvert then
			fermer()
		elseif not gpe then
			ouvrir()
		end
	end)
	joueur:GetAttributeChangedSignal("Invincible"):Connect(majDieu)
	-- en match, un autre menu qui se ferme remet UIOuverte à false : on la garde vraie tant que le panneau est ouvert
	joueur:GetAttributeChangedSignal("UIOuverte"):Connect(function()
		if forceSouris and etat.ouvert and not ctx.dansLobby() and joueur:GetAttribute("UIOuverte") ~= true then
			task.defer(majSouris)
		end
	end)
	ctx.surMode(function(enLobby)
		if not enLobby then
			-- le match commence : le panneau se ferme (il se rouvre en match avec le bouton ADMIN)
			if etat.ouvert then fermer() end
		elseif forceSouris then
			forceSouris = false
			joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil)
		end
		if etat.construit then sur(majDispo, "dispo") end
	end)
end

return M
