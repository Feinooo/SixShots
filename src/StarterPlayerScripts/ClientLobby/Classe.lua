--[[
	SIX SHOTS — LOBBY : CLASSÉ (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY
	Contrat : docs/lobby/CONTRAT_UI.md (agent E2). Notes : docs/lobby/UI_E2.md.

	Panneau RANKED (« classe ») :
	  - à gauche, MON RANG : emblème (S.img("rang_<ID>"), sinon un écusson dessiné), « GOLD II », RP, barre vers la
	    division suivante, duels de placement, victoires / défaites / nuls / meilleur RP ;
	  - à droite : comment ça marche (3 lignes), le gros bouton FIND A DUEL / LEAVE QUEUE (action Classe ; bloqué
	    avant le palier 5 : « Reach tier 5 to unlock Ranked »), la liste des rangs (le mien en évidence) et un
	    raccourci vers le classement RANKED.
	Hors panneau (visibles aussi en match) :
	  - bandeau de file « SEARCHING FOR AN OPPONENT  1:23 » + nombre de joueurs en file + X pour quitter ;
	  - « OPPONENT FOUND! » + compte à rebours (événement classeTrouve, son Classe_Trouve) ;
	  - écran de fin de duel (événement classeFin) : VICTORY / DEFEAT / DRAW, RP qui défilent (+23 / -18), rang
	    avant -> après (Classe_Monte / Classe_Descend), « No RP: too many duels against the same player »,
	    « Your opponent left: you win » ;
	  - sur un serveur de duel : bandeau « RANKED DUEL  -  first to 7 kills ».
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et, P, T

---------------------------------------------------------------------------
-- RÉGLAGES (positions à ajuster à l'écran si besoin)
---------------------------------------------------------------------------
local Y_BANDEAU_LOBBY = 134                    -- lobby : sous le bloc PLAY / RANKED du Hud (Y 14..126)
local POS_BANDEAU_MATCH = UDim2.fromOffset(16, 110) -- match : en haut à gauche, sous les boutons Roblox (et le texte admin)
local Y_BANDEAU_PANNEAU = 4                    -- un panneau est ouvert : petit bandeau tout en haut
local Z_BANDEAU = 72                           -- au-dessus des panneaux (30-33) et de l'ouverture des caisses (70)
local Z_TROUVE = 76
local Z_FIN = 77
local DUREE_FIN = 14                           -- l'écran de fin se ferme tout seul (s)

local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local OR_VICTOIRE = Color3.fromRGB(255, 210, 40)

local U = {}                  -- éléments du panneau
local construit = false
local estOuvert = false
local occupe = false
local enFileLocal = nil       -- réponse du serveur à un clic, en attendant l'état publié (nil = on suit l'état)
local enFileLocalT = 0
local fileDebut = nil         -- os.clock() du début de l'attente (chrono)
local trouveEnCours = false   -- écran OPPONENT FOUND à l'écran
local ecranTrouve = nil
local ecranFin = nil
local B = {}                  -- bandeau de file
local bandeauDuel = nil
local surCoeur = nil          -- connexion Heartbeat du bandeau (chrono + radar)
local jetonPanneau = 0        -- boucle du chrono dans le panneau (une seule à la fois)
local trouveT = 0             -- os.clock() de l'apparition de OPPONENT FOUND

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function son(nom, vitesse, volume)
	local ok, s = pcall(S.son, nom, vitesse, volume)
	return ok and s or nil
end

local function cl()
	return type(Et.etat.cl) == "table" and Et.etat.cl or {}
end

local function rpActuel()
	return tonumber(cl().rp) or C.CLASSE.RP_DEPART
end

local function serveurDuel()
	return Et.global.classeServeur == true or ReplicatedStorage:GetAttribute("ServeurClasse") == true
end

local function enFile()
	if enFileLocal ~= nil then return enFileLocal end
	return cl().file == true
end

local function debloque()
	local c = cl()
	if c.ok ~= nil then return c.ok == true end
	return Et.niveau() >= C.CLASSE.PALIER_MIN
end

local function chrono(s)
	s = math.max(0, math.floor(s))
	return string.format("%d:%02d", math.floor(s / 60), s % 60)
end

local function nbFile()
	local n = tonumber(Et.global.file) or 0
	if enFile() then n = math.max(n, 1) end
	return n
end

local function texteFile()
	local n = nbFile()
	return n .. (n == 1 and " player" or " players") .. " in queue"
end

-- emblème d'un rang ({ id, nom, couleur }) : l'image, sinon un écusson dessiné (losange + initiale)
local function embleme(parent, rg, taille, props)
	local id = S.img("rang_" .. tostring(rg.id))
	local o
	if id then
		o = S.image(parent, { Image = id, Size = UDim2.fromOffset(taille, taille) })
	else
		o = S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundTransparency = 1 })
		local l = S.cadre(o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.66, 0.66),
			Rotation = 45, BackgroundColor3 = rg.couleur })
		S.arrondi(l, math.max(3, math.floor(taille * 0.1)))
		S.contour(l, math.max(2, math.floor(taille / 28)), NOIR, 0)
		local t = S.texte(o, { Size = UDim2.fromScale(1, 1), Text = string.sub(tostring(rg.nom), 1, 1), Font = S.F.titre,
			TextSize = math.max(10, math.floor(taille * 0.34)), TextColor3 = BLANC })
		S.contourTexte(t, 2, NOIR, 0)
	end
	for k, v in pairs(props or {}) do o[k] = v end
	return o
end

---------------------------------------------------------------------------
-- PANNEAU
---------------------------------------------------------------------------
local majTout -- (déclarée plus bas)

local function majBouton()
	if not construit then return end
	local b = U.bouton
	local texte, couleur, couleurTexte, etat, couleurEtat = "FIND A DUEL", T.vert, T.noir, "", T.gris
	if serveurDuel() then
		texte, couleur, couleurTexte = "YOU ARE IN A RANKED DUEL", T.carte2, T.gris
		etat = "First to " .. C.CLASSE.KILLS_VICTOIRE .. " kills wins. Good luck!"
	elseif Et.etat.p == nil then
		texte, couleur, couleurTexte = "LOADING...", T.carte2, T.gris
	elseif not debloque() then
		texte, couleur, couleurTexte = "LOCKED", T.carte2, T.gris
		etat = "Reach tier " .. C.CLASSE.PALIER_MIN .. " to unlock Ranked (you are tier " .. Et.niveau() .. ")"
		couleurEtat = T.accent
	elseif enFile() then
		texte, couleur, couleurTexte = "LEAVE QUEUE", T.rouge, T.texte
		etat = "Searching...  " .. chrono(fileDebut and (os.clock() - fileDebut) or 0) .. "  -  " .. texteFile()
		couleurEtat = T.vert
	else
		local n = nbFile()
		etat = n > 0 and (n .. (n == 1 and " player is" or " players are") .. " looking for a duel right now") or "Duel a real player. No bots!"
	end
	if occupe then couleur, couleurTexte = T.carte2, T.gris end
	b.Text = texte
	b.BackgroundColor3 = couleur
	b.TextColor3 = couleurTexte
	U.etat.Text = etat
	U.etat.TextColor3 = couleurEtat
end

local function majPanneau()
	if not construit then return end
	local c = cl()
	local rp = rpActuel()
	local rg = C.rangDe(rp)
	if U.emblemeId ~= rg.id then
		U.emblemeId = rg.id
		for _, ch in ipairs(U.emblemeZone:GetChildren()) do ch:Destroy() end
		embleme(U.emblemeZone, rg, U.tailleEmbleme)
	end
	U.rang.Text = rg.texte
	U.rang.TextColor3 = rg.couleur
	U.trait.BackgroundColor3 = rg.couleur
	U.rp.Text = C.formater(rp) .. " RP"
	U.barre.BackgroundColor3 = rg.couleur
	if rg.prochain then
		local k = math.clamp((rp - rg.min) / math.max(1, rg.prochain - rg.min), 0, 1)
		U.barre.Size = UDim2.fromScale(k, 1)
		U.prochain.Text = "Next: " .. C.rangDe(rg.prochain).texte .. " at " .. C.formater(rg.prochain) .. " RP"
	else
		U.barre.Size = UDim2.fromScale(1, 1)
		U.prochain.Text = "TOP RANK! Stay on top."
	end
	local n = tonumber(c.n) or 0
	if n < C.CLASSE.PLACEMENT then
		U.placement.Text = "Placement duels: " .. n .. " / " .. C.CLASSE.PLACEMENT .. "  (your RP moves faster)"
	else
		U.placement.Text = C.formater(n) .. " duels played"
	end
	U.stats.v.Text = C.formater(tonumber(c.v) or 0)
	U.stats.d.Text = C.formater(tonumber(c.d) or 0)
	U.stats.nul.Text = C.formater(tonumber(c.nul) or 0)
	U.stats.best.Text = C.formater(math.max(tonumber(c.best) or 0, rp))
	for i, l in ipairs(U.lignesRangs) do
		local moi = i == rg.indice
		l.cadre.BackgroundColor3 = moi and Color3.fromRGB(68, 54, 24) or T.fond
		l.trait.Transparency = moi and 0 or 1
		l.moi.Visible = moi
	end
	majBouton()
end

local function clicBouton()
	if occupe or serveurDuel() or Et.etat.p == nil then return end
	if not debloque() then
		P.toast("Reach tier " .. C.CLASSE.PALIER_MIN .. " to unlock Ranked", false)
		return
	end
	local quitter = enFile()
	occupe = true
	majBouton()
	local ok, msg = Et.action("Classe", quitter and "quitter" or "rejoindre")
	occupe = false
	if ok then
		enFileLocal = not quitter
		enFileLocalT = os.clock()
		fileDebut = (not quitter) and os.clock() or nil
		P.toast(quitter and "You left the queue" or "Searching for an opponent...", true)
	else
		P.toast(type(msg) == "string" and msg or "Try again", false)
	end
	majTout()
end

local function construireGauche(contenu)
	local g = S.cadre(contenu, { Name = "MonRang", Size = UDim2.new(0.42, -8, 1, 0), BackgroundColor3 = T.carte })
	S.arrondi(g, 12)
	S.contour(g, 2, NOIR, 0.2)
	U.trait = S.cadre(g, { Position = UDim2.fromOffset(16, 0), Size = UDim2.new(1, -32, 0, 4), BackgroundColor3 = T.accent })
	S.arrondi(U.trait, 2)
	U.tailleEmbleme = S.tactile() and 132 or 146
	U.emblemeZone = S.cadre(g, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 14), Size = UDim2.fromOffset(U.tailleEmbleme, U.tailleEmbleme),
		BackgroundTransparency = 1 })
	local y = 14 + U.tailleEmbleme + 4
	U.rang = S.texte(g, { Position = UDim2.fromOffset(10, y), Size = UDim2.new(1, -20, 0, 38), Text = "", Font = S.F.titre, TextSize = 34 })
	S.contourTexte(U.rang, 2.5, NOIR, 0)
	U.rp = S.texte(g, { Position = UDim2.fromOffset(10, y + 38), Size = UDim2.new(1, -20, 0, 28), Text = "", Font = S.F.titre, TextSize = 24 })
	S.contourTexte(U.rp, 2, NOIR, 0.2)
	local fondBarre = S.cadre(g, { Position = UDim2.new(0, 24, 0, y + 76), Size = UDim2.new(1, -48, 0, 14), BackgroundColor3 = T.carte2 })
	S.arrondi(fondBarre, 7)
	S.contour(fondBarre, 1.5, NOIR, 0.2)
	U.barre = S.cadre(fondBarre, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = T.accent })
	S.arrondi(U.barre, 7)
	U.prochain = S.texte(g, { Position = UDim2.fromOffset(10, y + 94), Size = UDim2.new(1, -20, 0, 20), Text = "", Font = S.F.gras, TextSize = 14, TextColor3 = T.gris })
	U.placement = S.texte(g, { Position = UDim2.fromOffset(10, y + 116), Size = UDim2.new(1, -20, 0, 20), Text = "", Font = S.F.gras, TextSize = 13, TextColor3 = T.cyan })
	-- 4 petites tuiles de stats
	local stats = S.cadre(g, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 12, 1, -12), Size = UDim2.new(1, -24, 0, 66), BackgroundTransparency = 1 })
	S.liste(stats, 8, true)
	U.stats = {}
	for i, def in ipairs({ { "v", "WINS", T.vert }, { "d", "LOSSES", T.rouge }, { "nul", "DRAWS", T.gris }, { "best", "BEST RP", T.accent } }) do
		local tu = S.cadre(stats, { Size = UDim2.new(0.25, -6, 1, 0), BackgroundColor3 = T.fond, LayoutOrder = i })
		S.arrondi(tu, 8)
		local v = S.texte(tu, { Position = UDim2.fromOffset(0, 8), Size = UDim2.new(1, 0, 0, 28), Text = "0", Font = S.F.titre, TextSize = 24, TextColor3 = def[3] })
		S.contourTexte(v, 1.5, NOIR, 0.2)
		S.texte(tu, { Position = UDim2.fromOffset(0, 38), Size = UDim2.new(1, 0, 0, 18), Text = def[2], Font = S.F.titre, TextSize = 12, TextColor3 = T.gris })
		U.stats[def[1]] = v
	end
end

local function construireDroite(contenu)
	local tactile = S.tactile()
	local d = S.cadre(contenu, { Name = "Duel", Position = UDim2.new(0.42, 8, 0, 0), Size = UDim2.new(0.58, -8, 1, 0), BackgroundTransparency = 1 })
	-- comment ça marche
	local how = S.cadre(d, { Size = UDim2.new(1, 0, 0, 108), BackgroundColor3 = T.carte })
	S.arrondi(how, 12)
	S.contour(how, 2, NOIR, 0.2)
	local titre = S.texte(how, { Position = UDim2.fromOffset(14, 8), Size = UDim2.new(1, -28, 0, 24), Text = "HOW IT WORKS", Font = S.F.titre, TextSize = 18,
		TextColor3 = T.accent, TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(titre, 1.5, NOIR, 0.2)
	local lignes = {
		"1 vs 1 duel against a real player.",
		"First to " .. C.CLASSE.KILLS_VICTOIRE .. " kills wins.",
		"Win to climb, lose and you drop.",
	}
	for i, txt in ipairs(lignes) do
		local yL = 36 + (i - 1) * 23
		local puce = S.cadre(how, { Position = UDim2.fromOffset(16, yL + 6), Size = UDim2.fromOffset(9, 9), Rotation = 45, BackgroundColor3 = T.accent })
		S.contour(puce, 1, NOIR, 0.2)
		S.texte(how, { Position = UDim2.fromOffset(34, yL), Size = UDim2.new(1, -48, 0, 22), Text = txt, Font = S.F.gras, TextSize = 17,
			TextXAlignment = Enum.TextXAlignment.Left })
	end
	-- le gros bouton
	local hB = tactile and 66 or 60
	U.bouton = S.boutonAction(d, "FIND A DUEL", T.vert, { Position = UDim2.fromOffset(0, 118), Size = UDim2.new(1, 0, 0, hB), TextSize = 26 })
	U.etat = S.texte(d, { Position = UDim2.fromOffset(0, 118 + hB + 4), Size = UDim2.new(1, 0, 0, 22), Text = "", Font = S.F.gras, TextSize = 15,
		TextColor3 = T.gris, TextTruncate = Enum.TextTruncate.AtEnd })
	U.bouton.Activated:Connect(clicBouton)
	-- les rangs
	local yR = 118 + hB + 32
	local bloc = S.cadre(d, { Position = UDim2.fromOffset(0, yR), Size = UDim2.new(1, 0, 1, -yR), BackgroundColor3 = T.carte })
	S.arrondi(bloc, 12)
	S.contour(bloc, 2, NOIR, 0.2)
	local hEntete = tactile and 54 or 46
	local tr = S.texte(bloc, { Position = UDim2.fromOffset(14, 0), Size = UDim2.new(0.5, -14, 0, hEntete), Text = "RANKS", Font = S.F.titre, TextSize = 18,
		TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(tr, 1.5, NOIR, 0.2)
	local bClass = S.boutonAction(bloc, "LEADERBOARD", T.carte2, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0, hEntete / 2 + 2),
		Size = UDim2.fromOffset(170, tactile and 44 or 36), TextSize = 15, TextColor3 = T.texte })
	bClass.Activated:Connect(function() ctx.ouvrir("classements", { onglet = "RANKED" }) end)
	local liste = S.defilante(bloc, { Position = UDim2.fromOffset(8, hEntete + 2), Size = UDim2.new(1, -16, 1, -(hEntete + 30)) })
	S.liste(liste, 5)
	S.marge(liste, 2, 4, 2, 2)
	U.lignesRangs = {}
	for i = #C.RANGS, 1, -1 do
		local r = C.RANGS[i]
		local f = S.cadre(liste, { Size = UDim2.new(1, -6, 0, 40), BackgroundColor3 = T.fond, LayoutOrder = #C.RANGS - i + 1 })
		S.arrondi(f, 8)
		local trait = S.contour(f, 2, T.accent, 1)
		embleme(f, r, 34, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 8, 0.5, 0) })
		local nom = S.texte(f, { Position = UDim2.fromOffset(52, 0), Size = UDim2.new(0.5, -52, 1, 0), Text = r.nom, Font = S.F.titre, TextSize = 17,
			TextColor3 = r.couleur, TextXAlignment = Enum.TextXAlignment.Left })
		S.contourTexte(nom, 1.5, NOIR, 0.2)
		local moi = S.texte(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.58, 0.5), Size = UDim2.fromOffset(60, 22), Text = "YOU",
			Font = S.F.titre, TextSize = 13, TextColor3 = T.noir, BackgroundTransparency = 0, BackgroundColor3 = T.accent, Visible = false })
		S.arrondi(moi, 6)
		S.texte(f, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 0), Size = UDim2.new(0.35, 0, 1, 0),
			Text = (r.min > 0) and ("from " .. C.formater(r.min) .. " RP") or "start", Font = S.F.gras, TextSize = 14, TextColor3 = T.gris,
			TextXAlignment = Enum.TextXAlignment.Right })
		U.lignesRangs[i] = { cadre = f, trait = trait, moi = moi }
	end
	S.texte(bloc, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -4), Size = UDim2.new(1, -28, 0, 22),
		Text = "Ranked and normal stats are separate.", Font = S.F.gras, TextSize = 13, TextColor3 = T.gris, TextXAlignment = Enum.TextXAlignment.Left })
end

local function construire(contenu)
	construireGauche(contenu)
	construireDroite(contenu)
	construit = true
end

---------------------------------------------------------------------------
-- BANDEAU DE FILE (« SEARCHING FOR AN OPPONENT  1:23 »)
---------------------------------------------------------------------------
local function quitterFile()
	if occupe then return end
	occupe = true
	local ok, msg = Et.action("Classe", "quitter")
	occupe = false
	if ok then
		enFileLocal = false
		enFileLocalT = os.clock()
		fileDebut = nil
		P.toast("You left the queue", true)
	else
		P.toast(type(msg) == "string" and msg or "Try again", false)
	end
	majTout()
end

local function construireBandeau()
	local b = S.cadre(ctx.gui, { Name = "FileClasse", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, Y_BANDEAU_LOBBY),
		Size = UDim2.fromOffset(600, 62), BackgroundColor3 = T.fond, BackgroundTransparency = 0.05, ZIndex = Z_BANDEAU, Visible = false, Active = true })
	S.arrondi(b, 12)
	S.contour(b, 2.5, T.vert, 0)
	B.cadre = b
	B.onde = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 26, 0.5, 0), Size = UDim2.fromOffset(14, 14),
		BackgroundColor3 = T.vert, BackgroundTransparency = 0.4 })
	S.arrondi(B.onde, 40)
	local point = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 26, 0.5, 0), Size = UDim2.fromOffset(14, 14), BackgroundColor3 = T.vert })
	S.arrondi(point, 7)
	S.contour(point, 1.5, NOIR, 0)
	B.titre = S.texte(b, { Position = UDim2.fromOffset(46, 7), Size = UDim2.new(1, -170, 0, 26), Text = "SEARCHING FOR AN OPPONENT", Font = S.F.titre, TextSize = 18,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.contourTexte(B.titre, 1.5, NOIR, 0.2)
	B.chrono = S.texte(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -62, 0, 7), Size = UDim2.fromOffset(64, 26), Text = "0:00", Font = S.F.titre,
		TextSize = 18, TextColor3 = T.accent, TextXAlignment = Enum.TextXAlignment.Right })
	S.contourTexte(B.chrono, 1.5, NOIR, 0.2)
	B.sous = S.texte(b, { Position = UDim2.fromOffset(46, 34), Size = UDim2.new(1, -110, 0, 20), Text = "", Font = S.F.gras, TextSize = 13, TextColor3 = T.gris,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	B.x = S.boutonAction(b, "X", T.carte2, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -9, 0.5, 0), Size = UDim2.fromOffset(44, 44),
		TextColor3 = T.texte, TextSize = 20 })
	B.x.Activated:Connect(quitterFile)
end

-- forme du bandeau : "lobby" (grand, centré), "match" (compact, en haut à gauche), "panneau" (compact, tout en haut)
local function formeBandeau()
	if not ctx.dansLobby() then return "match" end
	if P.ouvert() ~= nil then return "panneau" end
	return "lobby"
end

local function majTextesBandeau()
	if not B.cadre or not B.cadre.Visible then return end
	local t = fileDebut and (os.clock() - fileDebut) or 0
	B.chrono.Text = chrono(t)
	local forme = B.forme
	if forme == "lobby" then
		B.sous.Text = texteFile() .. "  -  You can keep playing, we'll pull you in"
	else
		B.sous.Text = nbFile() .. " in queue  -  keep playing!"
	end
	-- radar
	local k = (os.clock() % 1.3) / 1.3
	B.onde.Size = UDim2.fromOffset(14 + k * 26, 14 + k * 26)
	B.onde.BackgroundTransparency = 0.35 + k * 0.65
end

local function majBandeau()
	if not B.cadre then return end
	local visible = enFile() and not serveurDuel() and not trouveEnCours
	if visible and not fileDebut then fileDebut = os.clock() end
	if not visible and not enFile() then fileDebut = nil end
	local b = B.cadre
	if visible then
		local forme = formeBandeau()
		if forme ~= B.forme or not b.Visible then
			B.forme = forme
			if forme == "lobby" then
				b.AnchorPoint = Vector2.new(0.5, 0)
				b.Position = UDim2.new(0.5, 0, 0, Y_BANDEAU_LOBBY)
				b.Size = UDim2.fromOffset(600, 62)
				B.titre.Text = "SEARCHING FOR AN OPPONENT"
			elseif forme == "panneau" then
				b.AnchorPoint = Vector2.new(0.5, 0)
				b.Position = UDim2.new(0.5, 0, 0, Y_BANDEAU_PANNEAU)
				b.Size = UDim2.fromOffset(430, 58)
				B.titre.Text = "FINDING A DUEL"
			else
				b.AnchorPoint = Vector2.new(0, 0)
				b.Position = POS_BANDEAU_MATCH
				b.Size = UDim2.fromOffset(360, 58)
				B.titre.Text = "FINDING A DUEL"
			end
		end
		if not b.Visible then
			b.Visible = true
			son("Ouvrir", 1.1, 0.35)
		end
		if not surCoeur then
			surCoeur = RunService.Heartbeat:Connect(function()
				local ok = pcall(majTextesBandeau)
				if not ok and surCoeur then
					surCoeur:Disconnect()
					surCoeur = nil
				end
			end)
		end
		majTextesBandeau()
	else
		b.Visible = false
		B.forme = nil
		if surCoeur then
			surCoeur:Disconnect()
			surCoeur = nil
		end
	end
end

---------------------------------------------------------------------------
-- BANDEAU DU SERVEUR DE DUEL (« RANKED DUEL  -  first to 7 kills »)
---------------------------------------------------------------------------
local function majBandeauDuel()
	local visible = serveurDuel() and ecranFin == nil
	if not visible then
		if bandeauDuel then bandeauDuel.Visible = false end
		return
	end
	if not bandeauDuel then
		local b = S.cadre(ctx.gui, { Name = "DuelClasse", Size = UDim2.fromOffset(0, 44), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = T.fond,
			BackgroundTransparency = 0.05, ZIndex = Z_BANDEAU })
		S.arrondi(b, 10)
		S.contour(b, 2.5, T.accent, 0)
		S.marge(b, 0, 16, 0, 12)
		local l = S.liste(b, 10, true)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		local rg = C.rangDe(rpActuel())
		local e = embleme(b, rg, 32, { LayoutOrder = 1 })
		e.Name = "Embleme"
		local t = S.texte(b, { Size = UDim2.fromOffset(0, 44), AutomaticSize = Enum.AutomaticSize.X, Text = "RANKED DUEL  -  first to " .. C.CLASSE.KILLS_VICTOIRE .. " kills",
			Font = S.F.titre, TextSize = 18, TextColor3 = T.accent, LayoutOrder = 2 })
		S.contourTexte(t, 1.5, NOIR, 0.1)
		bandeauDuel = b
	end
	bandeauDuel.Visible = true
	if ctx.dansLobby() then
		bandeauDuel.AnchorPoint = Vector2.new(0.5, 0)
		bandeauDuel.Position = UDim2.new(0.5, 0, 0, P.ouvert() and Y_BANDEAU_PANNEAU or Y_BANDEAU_LOBBY)
	else
		bandeauDuel.AnchorPoint = Vector2.new(0, 0)
		bandeauDuel.Position = POS_BANDEAU_MATCH
	end
end

---------------------------------------------------------------------------
-- « OPPONENT FOUND! » (classeTrouve)
---------------------------------------------------------------------------
local function ecranAdversaire(t)
	local dans = math.clamp(math.floor(tonumber(t and t.dans) or 4), 1, 10)
	if ecranTrouve then ecranTrouve:Destroy() end
	trouveEnCours = true
	trouveT = os.clock()
	majBandeau()
	P.fermer(true)
	local f = Instance.new("TextButton")
	f.Name = "AdversaireTrouve"
	f.Text = ""
	f.AutoButtonColor = false
	f.BorderSizePixel = 0
	f.BackgroundColor3 = NOIR
	f.BackgroundTransparency = 0.4
	f.Size = UDim2.fromScale(1, 1)
	f.ZIndex = Z_TROUVE
	f.Parent = ctx.gui
	ecranTrouve = f
	local bande = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.new(1, 0, 0, 230),
		BackgroundColor3 = T.fond, BackgroundTransparency = 0.04 })
	for _, y in ipairs({ 0, 1 }) do
		S.cadre(bande, { AnchorPoint = Vector2.new(0, y), Position = UDim2.fromScale(0, y), Size = UDim2.new(1, 0, 0, 5), BackgroundColor3 = T.accent })
	end
	local titre = S.texte(bande, { Position = UDim2.fromOffset(0, 30), Size = UDim2.new(1, 0, 0, 72), Text = "OPPONENT FOUND!", Font = S.F.titre, TextSize = 64,
		TextColor3 = T.accent, TextTransparency = 1 })
	S.contourTexte(titre, 3, NOIR, 0)
	local ech = Instance.new("UIScale")
	ech.Scale = 2
	ech.Parent = titre
	local sous = S.texte(bande, { Position = UDim2.fromOffset(0, 110), Size = UDim2.new(1, 0, 0, 34), Text = "Joining the duel in " .. dans .. "...", Font = S.F.titre,
		TextSize = 28 })
	S.contourTexte(sous, 2, NOIR, 0.1)
	local info = S.texte(bande, { Position = UDim2.fromOffset(0, 152), Size = UDim2.new(1, 0, 0, 24), Text = "1 vs 1  -  first to " .. C.CLASSE.KILLS_VICTOIRE .. " kills wins",
		Font = S.F.gras, TextSize = 17, TextColor3 = T.gris })
	local _ = info
	-- le titre tombe sur l'IMPACT du son (0,331 s)
	son("Classe_Trouve")
	task.delay(0.16, function()
		if not titre.Parent then return end
		S.tween(titre, 0.17, { TextTransparency = 0 })
		S.tween(ech, 0.17, { Scale = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.17, function()
			if not titre.Parent then return end
			ech.Scale = 1.12
			S.tween(ech, 0.25, { Scale = 1 }, Enum.EasingStyle.Back)
		end)
	end)
	task.spawn(function()
		for i = dans, 1, -1 do
			if not f.Parent then return end
			sous.Text = "Joining the duel in " .. i .. "..."
			task.wait(1)
		end
		if f.Parent then sous.Text = "Teleporting..." end
		task.wait(10)
		-- toujours là (téléportation ratée : le serveur prévient) : on rend la main
		if f.Parent then f:Destroy() end
		if ecranTrouve == f then
			ecranTrouve = nil
			trouveEnCours = false
			majBandeau()
		end
	end)
end

---------------------------------------------------------------------------
-- ÉCRAN DE FIN DE DUEL (classeFin)
---------------------------------------------------------------------------
local function fermerFin(f)
	if not f.Parent then return end
	f:Destroy()
	if ecranFin == f then ecranFin = nil end
	majBandeauDuel()
end

local function blocRang(parent, rg, x)
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, x, 0, 0), Size = UDim2.fromOffset(190, 128), BackgroundTransparency = 1 })
	local e = embleme(f, rg, 92, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0) })
	local t = S.texte(f, { Position = UDim2.fromOffset(0, 98), Size = UDim2.new(1, 0, 0, 28), Text = rg.texte, Font = S.F.titre, TextSize = 22, TextColor3 = rg.couleur })
	S.contourTexte(t, 2, NOIR, 0)
	local ech = Instance.new("UIScale")
	ech.Parent = f
	return f, ech, e, t
end

local function construireFin(res)
	local score = tonumber(res.score) or 0
	local avant = tonumber(res.avant) or rpActuel()
	local apres = tonumber(res.apres) or avant
	local delta = tonumber(res.delta) or (apres - avant)
	local rgA, rgB = C.rangDe(avant), C.rangDe(apres)
	local titreTxt, coulTitre, sonTitre = "DRAW", T.cyan, nil
	if score >= 1 then
		titreTxt, coulTitre, sonTitre = "VICTORY", OR_VICTOIRE, "Classe_Victoire"
	elseif score <= 0 then
		titreTxt, coulTitre, sonTitre = "DEFEAT", T.rouge, "Classe_Defaite"
	end
	local f = Instance.new("TextButton")
	f.Name = "FinDuel"
	f.Text = ""
	f.AutoButtonColor = false
	f.BorderSizePixel = 0
	f.BackgroundColor3 = NOIR
	f.BackgroundTransparency = 0.35
	f.Size = UDim2.fromScale(1, 1)
	f.ZIndex = Z_FIN
	f.Parent = ctx.gui
	local boite = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(600, 500), BackgroundColor3 = T.fond, Active = true })
	S.arrondi(boite, 16)
	S.contour(boite, 3, NOIR, 0)
	local echBoite = Instance.new("UIScale")
	echBoite.Scale = 0.85
	echBoite.Parent = boite
	S.tween(echBoite, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	local barre = S.cadre(boite, { Position = UDim2.fromOffset(20, 0), Size = UDim2.new(1, -40, 0, 5), BackgroundColor3 = coulTitre })
	S.arrondi(barre, 3)
	local titre = S.texte(boite, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 0, 64), Text = titreTxt, Font = S.F.titre, TextSize = 60, TextColor3 = coulTitre })
	S.contourTexte(titre, 3, NOIR, 0)
	local echTitre = Instance.new("UIScale")
	echTitre.Scale = 0.6
	echTitre.Parent = titre
	local sousTxt = res.abandon and "Your opponent left: you win" or "RANKED DUEL"
	S.texte(boite, { Position = UDim2.fromOffset(0, 84), Size = UDim2.new(1, 0, 0, 24), Text = sousTxt, Font = S.F.titre, TextSize = 18,
		TextColor3 = res.abandon and T.vert or T.gris })
	-- RP qui défilent
	local rpTxt = S.texte(boite, { Position = UDim2.fromOffset(0, 116), Size = UDim2.new(1, 0, 0, 54), Text = C.formater(avant) .. " RP", Font = S.F.titre, TextSize = 46 })
	S.contourTexte(rpTxt, 2.5, NOIR, 0)
	local coulDelta = delta > 0 and T.vert or (delta < 0 and T.rouge or T.gris)
	local pastille = S.texte(boite, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 174), Size = UDim2.fromOffset(0, 32), AutomaticSize = Enum.AutomaticSize.X,
		Text = (delta >= 0 and "+" or "") .. C.formater(delta) .. " RP", Font = S.F.titre, TextSize = 22, TextColor3 = T.noir, BackgroundTransparency = 0,
		BackgroundColor3 = coulDelta, Visible = false })
	S.arrondi(pastille, 8)
	S.marge(pastille, 0, 14, 0, 14)
	S.contour(pastille, 2, NOIR, 0)
	if res.bloque then
		S.texte(boite, { Position = UDim2.fromOffset(20, 212), Size = UDim2.new(1, -40, 0, 22), Text = "No RP: too many duels against the same player",
			Font = S.F.gras, TextSize = 15, TextColor3 = T.accent })
	end
	-- rang avant -> après
	local zone = S.cadre(boite, { Position = UDim2.fromOffset(0, 244), Size = UDim2.new(1, 0, 0, 130), BackgroundTransparency = 1 })
	local change = rgB.min ~= rgA.min
	local _, _, _, _ = blocRang(zone, rgA, change and -150 or 0)
	local fB, echB, eB, tB = nil, nil, nil, nil
	if change then
		local fleche = S.texte(zone, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 30), Size = UDim2.fromOffset(80, 40), Text = ">",
			Font = S.F.titre, TextSize = 44, TextColor3 = T.gris })
		local _ = fleche
		fB, echB, eB, tB = blocRang(zone, rgB, 150)
		fB.Visible = false
	end
	local monte = change and rgB.min > rgA.min
	local libelle = S.texte(boite, { Position = UDim2.fromOffset(0, 378), Size = UDim2.new(1, 0, 0, 34), Text = "", Font = S.F.titre, TextSize = 28 })
	S.contourTexte(libelle, 2, NOIR, 0)
	if not change and rgB.prochain then
		libelle.Text = "Next: " .. C.rangDe(rgB.prochain).texte .. " at " .. C.formater(rgB.prochain) .. " RP"
		libelle.TextSize = 17
		libelle.TextColor3 = T.gris
	end
	local bOk = S.boutonAction(boite, "CONTINUE", T.accent, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -18),
		Size = UDim2.fromOffset(240, S.tactile() and 58 or 52), TextSize = 22 })
	bOk.Activated:Connect(function() fermerFin(f) end)
	return {
		f = f, titre = titre, echTitre = echTitre, sonTitre = sonTitre, rpTxt = rpTxt, pastille = pastille, avant = avant, apres = apres,
		change = change, monte = monte, fB = fB, echB = echB, eB = eB, tB = tB, libelle = libelle, coulTitre = coulTitre,
	}
end

local function ecranResultat(res)
	if type(res) ~= "table" then return end
	if ecranFin then ecranFin:Destroy() end
	trouveEnCours = false
	if ecranTrouve then
		ecranTrouve:Destroy()
		ecranTrouve = nil
	end
	P.fermer(true)
	local e = construireFin(res)
	local f = e.f
	ecranFin = f
	majBandeauDuel()
	-- le titre claque (« TAAA » de Classe_Victoire à 0,31 s)
	if e.sonTitre then son(e.sonTitre) end
	task.delay(0.22, function()
		if not f.Parent then return end
		S.tween(e.echTitre, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
	end)
	-- les RP défilent
	task.delay(0.8, function()
		if not f.Parent then return end
		e.pastille.Visible = true
		local t0 = os.clock()
		while f.Parent do
			local k = math.clamp((os.clock() - t0) / 1.1, 0, 1)
			k = 1 - (1 - k) ^ 2
			e.rpTxt.Text = C.formater(math.floor(e.avant + (e.apres - e.avant) * k + 0.5)) .. " RP"
			if k >= 1 then break end
			task.wait()
		end
	end)
	-- le nouveau rang
	if e.change then
		task.delay(2.1, function()
			if not f.Parent then return end
			son(e.monte and "Classe_Monte" or "Classe_Descend")
			task.wait(e.monte and 0.24 or 0.1)
			if not f.Parent then return end
			e.fB.Visible = true
			e.echB.Scale = e.monte and 1.6 or 0.6
			S.tween(e.echB, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
			e.libelle.Text = e.monte and "RANK UP!" or "RANK DOWN"
			e.libelle.TextColor3 = e.monte and T.vert or T.rouge
			local ech = Instance.new("UIScale")
			ech.Scale = 1.5
			ech.Parent = e.libelle
			S.tween(ech, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
		end)
	end
	task.delay(DUREE_FIN, function() fermerFin(f) end)
	f.Activated:Connect(function()
		-- on ne ferme pas d'un tap trop rapide (on veut voir le résultat)
		if os.clock() - (e.t0 or 0) > 2.5 then fermerFin(f) end
	end)
	e.t0 = os.clock()
end

---------------------------------------------------------------------------
-- MISES À JOUR / INIT
---------------------------------------------------------------------------
majTout = function()
	-- la réponse locale à un clic s'efface quand le serveur a publié le même état (ou au bout de 6 s)
	if enFileLocal ~= nil then
		if (cl().file == true) == enFileLocal or os.clock() - enFileLocalT > 6 then enFileLocal = nil end
	end
	if not enFile() then fileDebut = nil end
	-- téléportation ratée : on n'est plus en file, l'écran OPPONENT FOUND s'en va
	if ecranTrouve and not enFile() and os.clock() - trouveT > 2 then
		ecranTrouve:Destroy()
		ecranTrouve = nil
		trouveEnCours = false
	end
	majBandeau()
	majBandeauDuel()
	if construit and estOuvert then majPanneau() end
end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	T = S.THEME
	P.enregistrer("classe", {
		titre = "RANKED", largeur = 1000, hauteur = 720, couleur = T.accent,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function()
			estOuvert = true
			jetonPanneau += 1
			local monJeton = jetonPanneau
			majPanneau()
			task.spawn(function()
				-- le chrono de la file tourne dans le panneau
				while estOuvert and monJeton == jetonPanneau do
					if enFile() then majBouton() end
					task.wait(0.5)
				end
			end)
		end,
		fermer = function()
			estOuvert = false
			jetonPanneau += 1
		end,
	})
	construireBandeau()
	Et.surChange(function() majTout() end)
	Et.surEvt("classeTrouve", function(t)
		local ok, err = pcall(ecranAdversaire, t)
		if not ok then warn("[LOBBY] classeTrouve : " .. tostring(err)) end
	end)
	Et.surEvt("classeFin", function(t)
		local ok, err = pcall(ecranResultat, t.res)
		if not ok then warn("[LOBBY] classeFin : " .. tostring(err)) end
	end)
	ctx.surMode(function() majTout() end)
	P.surChange(function() majBandeau() majBandeauDuel() end)
	ReplicatedStorage:GetAttributeChangedSignal("ServeurClasse"):Connect(function() majTout() end)
end

return M
