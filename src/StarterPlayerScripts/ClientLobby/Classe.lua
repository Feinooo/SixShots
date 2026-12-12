--[[
	SIX SHOTS — LOBBY : CLASSÉ (ModuleScript, enfant du LocalScript ClientLobby)
	v1 2026-12-11 (mission LOBBY) ; v2 2026-12-12 (mission LOBBY v2 « façon Arène », lot UI-C).
	Contrats : docs/lobby_v2/CONTRAT_UI_V2.md (§4 UI-C, §5) + docs/lobby/CONTRAT_UI.md. Notes : docs/lobby_v2/UI_C.md.

	Panneau RANKED (« classe ») :
	  - TANT QUE LE CLASSÉ EST FERMÉ (avant Et.global.classeOuverture) : le héros = « RANKED », « OPENS IN » + un gros
	    compte à rebours (S.compteARebours, mis à jour chaque seconde), 3 lignes qui donnent envie, les 7 emblèmes des
	    rangs, « Get ready: reach tier 5! » (ou « You're ready! »), le bouton LOCKED grisé. Un admin (Et.etat.adm) voit
	    en plus « ADMIN: ENTER ANYWAY » (action Classe "rejoindre", le serveur laisse passer les admins).
	  - À L'HEURE D'OUVERTURE (sans recharger) : le panneau de la v1 dans la nouvelle DA. À gauche MON RANG (emblème,
	    « GOLD II », RP, barre vers la division suivante, duels de placement, 4 stats) ; à droite comment ça marche, le
	    gros bouton FIND A DUEL / LEAVE QUEUE (bloqué avant le palier 5), la liste des rangs et LEADERBOARD.
	Hors panneau (visibles aussi en match), comme la v1 :
	  - bandeau de file « SEARCHING FOR AN OPPONENT  1:23 » + nombre de joueurs en file + X pour quitter ;
	  - « OPPONENT FOUND! » + compte à rebours (événement classeTrouve, son Classe_Trouve) ;
	  - écran de fin de duel (classeFin) : VICTORY / DEFEAT / DRAW, RP qui défilent, rang avant -> après ;
	  - sur un serveur de duel : bandeau « RANKED DUEL  -  first to 7 kills ».
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local M = {}

local ctx, C, S, Et, P

---------------------------------------------------------------------------
-- DA « Arène » : outils de Style v2 (UI-A) avec un secours propre si l'un manque encore
---------------------------------------------------------------------------
local POLICE = Enum.Font.FredokaOne
local ENCRE = Color3.fromRGB(22, 24, 38)
local FOND = Color3.fromRGB(26, 30, 44)
local CARTE = Color3.fromRGB(40, 46, 66)
local VERT = Color3.fromRGB(110, 210, 40)
local OR = Color3.fromRGB(255, 196, 40)
local ROUGE = Color3.fromRGB(255, 90, 100)
local CYAN = Color3.fromRGB(90, 210, 255)
local GRIS = Color3.fromRGB(176, 184, 206)
local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
local VIOLET = Color3.fromRGB(150, 80, 255) -- la couleur du classé (portail, enseigne, écran du lobby)
local COULEURS_BOUTON = { Vert = VERT, Bleu = Color3.fromRGB(60, 140, 255), Or = OR, Gris = Color3.fromRGB(74, 82, 108) }

local function appliquer(o, props)
	for k, v in pairs(props or {}) do o[k] = v end
	return o
end

local function essayer(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, r = pcall(f, ...)
	if ok then return r end
	warn("[LOBBY] Style : " .. tostring(r))
	return nil
end

local function trait(t, ep, couleur)
	local s = t:FindFirstChildOfClass("UIStroke")
	if not s then s = S.contourTexte(t, ep or 1.5, couleur or ENCRE, 0) end
	s.Thickness = ep or 1.5
	s.Color = couleur or ENCRE
	s.Transparency = 0
	return s
end

local function txt(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = POLICE
	trait(t, ep or 1.5)
	return t
end

local function titre(parent, texte, props)
	local t = essayer(S.titre, parent, texte, props)
	if not t then
		t = S.texte(parent, { Text = texte, TextSize = 30 })
		trait(t, 2)
	end
	appliquer(t, props)
	t.Font = POLICE
	return t
end

local function panneau(parent, props)
	local f = essayer(S.panneauSombre, parent, props)
	if not f then
		f = S.cadre(parent, { BackgroundColor3 = FOND, BackgroundTransparency = 0.1 })
		S.arrondi(f, 16)
	end
	return appliquer(f, props)
end

local function bouton(genre, parent, texte, props)
	local b = essayer(S["bouton" .. genre], parent, texte, props)
	if not b then
		b = S.boutonAction(parent, texte, COULEURS_BOUTON[genre], props)
		b.Font = POLICE
		b.TextColor3 = genre == "Or" and ENCRE or BLANC
	end
	return b
end

local function griser(b, oui, texte)
	if type(S.desactiver) == "function" then
		local ok = pcall(S.desactiver, b, oui, texte)
		if ok then return end
	end
	if texte then b.Text = texte end
	b.AutoButtonColor = false
	b.BackgroundTransparency = oui and 0.5 or 0
	b.TextTransparency = oui and 0.4 or 0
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

---------------------------------------------------------------------------
-- RÉGLAGES (positions à ajuster à l'écran si besoin)
---------------------------------------------------------------------------
local Y_BANDEAU_LOBBY = 72                     -- lobby : haut centre, sous la pilule des pièces et du palier
local POS_BANDEAU_MATCH = UDim2.fromOffset(16, 110) -- match : en haut à gauche, sous les boutons Roblox
local Y_BANDEAU_PANNEAU = 4                    -- un panneau est ouvert : petit bandeau tout en haut
local Z_BANDEAU = 72                           -- au-dessus des panneaux (30-33) et de l'ouverture des caisses (70)
local Z_TROUVE = 76
local Z_FIN = 77
local DUREE_FIN = 14                           -- l'écran de fin se ferme tout seul (s)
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
local jetonPanneau = 0        -- boucle du panneau (une seule à la fois)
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

-- le panneau montre la vue « ouverte » (FIND A DUEL) : classé ouvert, ou déjà sur un serveur de duel
local function vueOuverte()
	return classeOuvert() or serveurDuel()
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
		S.contour(l, math.max(2, math.floor(taille / 28)), ENCRE, 0)
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Color = ColorSequence.new(BLANC, Color3.fromRGB(175, 175, 175))
		g.Parent = l
		txt(o, { Size = UDim2.fromScale(1, 1), Text = string.sub(tostring(rg.nom), 1, 1), TextSize = math.max(10, math.floor(taille * 0.34)),
			TextColor3 = BLANC }, 2)
	end
	return appliquer(o, props)
end

local function lisere(o, ep, couleur, transp)
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Thickness = ep
	s.Color = couleur
	s.Transparency = transp or 0
	s.Parent = o
	return s
end

---------------------------------------------------------------------------
-- REJOINDRE / QUITTER LA FILE
---------------------------------------------------------------------------
local majTout -- (déclarée plus bas)

local function actionFile(quitter)
	if occupe then return end
	occupe = true
	majTout()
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

local function clicDuel()
	if occupe or serveurDuel() or Et.etat.p == nil then return end
	if not classeOuvert() and Et.etat.adm ~= true then
		P.toast("Ranked opens soon", false)
		return
	end
	if not debloque() and not enFile() then
		P.toast("Reach tier " .. C.CLASSE.PALIER_MIN .. " to unlock Ranked", false)
		return
	end
	actionFile(enFile())
end

-- admin, classé encore fermé : entrer quand même (le serveur vérifie)
local function clicAdmin()
	if occupe or Et.etat.adm ~= true or serveurDuel() then return end
	actionFile(enFile())
end

---------------------------------------------------------------------------
-- PANNEAU : VUE FERMÉE (« RANKED  OPENS IN  9D 14H »)
---------------------------------------------------------------------------
local function majFerme()
	if not construit then return end
	U.compte.Text = compte(heureOuvertureClasse() - workspace:GetServerTimeNow())
	local pret, couleurPret = "", GRIS
	if Et.etat.p ~= nil then
		if debloque() then
			pret, couleurPret = "You're ready! See you there.", VERT
		else
			pret, couleurPret = "Get ready: reach tier " .. C.CLASSE.PALIER_MIN .. "!", OR
		end
	end
	if U.pret.Text ~= pret then U.pret.Text = pret end
	U.pret.TextColor3 = couleurPret
	local adm = Et.etat.adm == true
	U.bAdmin.Visible = adm
	if adm then
		local t = enFile() and "LEAVE QUEUE" or "ADMIN: ENTER ANYWAY"
		local cle = t .. tostring(occupe)
		if U.cleAdmin ~= cle then
			U.cleAdmin = cle
			griser(U.bAdmin, occupe, t)
		end
	end
end

local function construireFerme(contenu)
	local tactile = S.tactile()
	local f = panneau(contenu, { Name = "Ferme", Size = UDim2.fromScale(1, 1), Visible = false })
	U.vueFermee = f
	-- lueur violette derrière le compte à rebours
	local lueur = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.28), Size = UDim2.new(0.7, 0, 0.42, 0),
		BackgroundColor3 = VIOLET, BackgroundTransparency = 0.82 })
	S.arrondi(lueur, 999)
	local gl = Instance.new("UIGradient")
	gl.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(1, 1) })
	gl.Parent = lueur
	local bloc = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -40, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
	S.liste(bloc, 4, false, Enum.HorizontalAlignment.Center)
	titre(bloc, "RANKED", { Size = UDim2.new(1, 0, 0, 56), TextSize = 52, TextColor3 = BLANC, LayoutOrder = 1 })
	txt(bloc, { Size = UDim2.new(1, 0, 0, 26), Text = "OPENS IN", TextSize = 22, TextColor3 = GRIS, LayoutOrder = 2 })
	U.compte = titre(bloc, "", { Size = UDim2.new(1, 0, 0, 88), TextSize = 80, TextColor3 = OR, LayoutOrder = 3 })
	-- 3 lignes qui donnent envie
	local lignes = {
		"1 vs 1 duels against real players.",
		"Climb from IRON to SIXSHOOTER.",
		"First to " .. C.CLASSE.KILLS_VICTOIRE .. " kills wins.",
	}
	for i, l in ipairs(lignes) do
		txt(bloc, { Size = UDim2.new(1, 0, 0, 26), Text = l, TextSize = 20, LayoutOrder = 3 + i })
	end
	-- les 7 emblèmes, du plus bas au plus haut
	local rangs = S.cadre(bloc, { Size = UDim2.new(1, 0, 0, 92), BackgroundTransparency = 1, LayoutOrder = 8 })
	local lr = S.liste(rangs, 12, true, Enum.HorizontalAlignment.Center)
	lr.VerticalAlignment = Enum.VerticalAlignment.Bottom
	for i, r in ipairs(C.RANGS) do
		local dernier = i == #C.RANGS
		local col = S.cadre(rangs, { Size = UDim2.fromOffset(86, dernier and 92 or 80), BackgroundTransparency = 1, LayoutOrder = i })
		embleme(col, r, dernier and 66 or 54, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0) })
		local nom = txt(col, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, 0, 0, 20), Text = r.nom,
			TextSize = 14, TextColor3 = r.couleur, TextScaled = true })
		local lim = Instance.new("UITextSizeConstraint")
		lim.MaxTextSize = 14
		lim.Parent = nom
	end
	U.pret = txt(bloc, { Size = UDim2.new(1, 0, 0, 30), Text = "", TextSize = 19, TextColor3 = GRIS, LayoutOrder = 9 })
	-- LOCKED (grisé : un clic rappelle que ça ouvre bientôt) + bouton admin
	local hB = tactile and 58 or 54
	U.bVerrou = bouton("Gris", bloc, "LOCKED", { Size = UDim2.fromOffset(260, hB), TextSize = 24, LayoutOrder = 10 })
	griser(U.bVerrou, true, "LOCKED")
	U.bVerrou.Activated:Connect(function()
		P.toast("Ranked opens soon", false)
	end)
	U.bAdmin = bouton("Or", bloc, "ADMIN: ENTER ANYWAY", { Size = UDim2.fromOffset(280, tactile and 46 or 40), TextSize = 16, LayoutOrder = 11, Visible = false })
	U.bAdmin.Activated:Connect(clicAdmin)
end

---------------------------------------------------------------------------
-- PANNEAU : VUE OUVERTE (le panneau de la v1, nouvelle DA)
---------------------------------------------------------------------------
local function majBouton()
	if not construit then return end
	local texte, actif, etat, couleurEtat = "FIND A DUEL", true, "", GRIS
	local quitter = false
	if serveurDuel() then
		texte, actif = "YOU ARE IN A RANKED DUEL", false
		etat = "First to " .. C.CLASSE.KILLS_VICTOIRE .. " kills wins. Good luck!"
	elseif Et.etat.p == nil then
		texte, actif = "LOADING...", false
	elseif not debloque() and not enFile() then
		texte, actif = "LOCKED", false
		etat = "Reach tier " .. C.CLASSE.PALIER_MIN .. " to unlock Ranked (you are tier " .. Et.niveau() .. ")"
		couleurEtat = OR
	elseif enFile() then
		quitter = true
		etat = "Searching...  " .. chrono(fileDebut and (os.clock() - fileDebut) or 0) .. "  -  " .. texteFile()
		couleurEtat = VERT
	else
		local n = nbFile()
		etat = n > 0 and (n .. (n == 1 and " player is" or " players are") .. " looking for a duel right now") or "Duel a real player. No bots!"
	end
	U.bDuel.Visible = not quitter
	U.bQuitter.Visible = quitter
	-- (le texte d'un bouton ne change que si son état change : pas de retraduction inutile)
	local cle = tostring(quitter) .. texte .. tostring(actif) .. tostring(occupe)
	if U.cleBouton ~= cle then
		U.cleBouton = cle
		if quitter then
			griser(U.bQuitter, occupe, "LEAVE QUEUE")
		else
			griser(U.bDuel, occupe or not actif, texte)
		end
	end
	if U.etat.Text ~= etat then U.etat.Text = etat end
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
	U.lisereRang.Color = rg.couleur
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
		l.cadre.BackgroundColor3 = moi and Color3.fromRGB(70, 52, 110) or CARTE
		l.trait.Transparency = moi and 0 or 1
		l.moi.Visible = moi
	end
	majBouton()
end

local function construireGauche(parent)
	local g = panneau(parent, { Name = "MonRang", Size = UDim2.new(0.42, -8, 1, 0) })
	-- liseré de la couleur de mon rang (cadre à part : le panneau garde son propre style)
	local bord = S.cadre(g, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	S.arrondi(bord, 16)
	U.lisereRang = lisere(bord, 2.5, VIOLET, 0.3)
	U.tailleEmbleme = S.tactile() and 132 or 146
	U.emblemeZone = S.cadre(g, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 14), Size = UDim2.fromOffset(U.tailleEmbleme, U.tailleEmbleme),
		BackgroundTransparency = 1 })
	local y = 14 + U.tailleEmbleme + 4
	U.rang = titre(g, "", { Position = UDim2.fromOffset(10, y), Size = UDim2.new(1, -20, 0, 38), TextSize = 34 })
	U.rp = txt(g, { Position = UDim2.fromOffset(10, y + 38), Size = UDim2.new(1, -20, 0, 28), Text = "", TextSize = 24 }, 2)
	local fondBarre = S.cadre(g, { Position = UDim2.new(0, 24, 0, y + 76), Size = UDim2.new(1, -48, 0, 14), BackgroundColor3 = CARTE })
	S.arrondi(fondBarre, 7)
	U.barre = S.cadre(fondBarre, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = VIOLET })
	S.arrondi(U.barre, 7)
	U.prochain = txt(g, { Position = UDim2.fromOffset(10, y + 94), Size = UDim2.new(1, -20, 0, 20), Text = "", TextSize = 14, TextColor3 = GRIS })
	U.placement = txt(g, { Position = UDim2.fromOffset(10, y + 116), Size = UDim2.new(1, -20, 0, 20), Text = "", TextSize = 13, TextColor3 = CYAN })
	-- 4 petites tuiles de stats
	local stats = S.cadre(g, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 12, 1, -12), Size = UDim2.new(1, -24, 0, 66), BackgroundTransparency = 1 })
	S.liste(stats, 8, true)
	U.stats = {}
	for i, def in ipairs({ { "v", "WINS", VERT }, { "d", "LOSSES", ROUGE }, { "nul", "DRAWS", GRIS }, { "best", "BEST RP", OR } }) do
		local tu = S.cadre(stats, { Size = UDim2.new(0.25, -6, 1, 0), BackgroundColor3 = CARTE, LayoutOrder = i })
		S.arrondi(tu, 12)
		local v = txt(tu, { Position = UDim2.fromOffset(0, 8), Size = UDim2.new(1, 0, 0, 28), Text = "0", TextSize = 24, TextColor3 = def[3] }, 2)
		txt(tu, { Position = UDim2.fromOffset(0, 38), Size = UDim2.new(1, 0, 0, 18), Text = def[2], TextSize = 12, TextColor3 = GRIS }, 1)
		U.stats[def[1]] = v
	end
end

local function construireDroite(parent)
	local tactile = S.tactile()
	local d = S.cadre(parent, { Name = "Duel", Position = UDim2.new(0.42, 8, 0, 0), Size = UDim2.new(0.58, -8, 1, 0), BackgroundTransparency = 1 })
	-- comment ça marche
	local how = panneau(d, { Size = UDim2.new(1, 0, 0, 108) })
	txt(how, { Position = UDim2.fromOffset(14, 8), Size = UDim2.new(1, -28, 0, 24), Text = "HOW IT WORKS", TextSize = 18, TextColor3 = VIOLET:Lerp(BLANC, 0.35),
		TextXAlignment = Enum.TextXAlignment.Left })
	local lignes = {
		"1 vs 1 duel against a real player.",
		"First to " .. C.CLASSE.KILLS_VICTOIRE .. " kills wins.",
		"Win to climb, lose and you drop.",
	}
	for i, l in ipairs(lignes) do
		local yL = 36 + (i - 1) * 23
		local puce = S.cadre(how, { Position = UDim2.fromOffset(16, yL + 6), Size = UDim2.fromOffset(9, 9), Rotation = 45, BackgroundColor3 = VIOLET })
		S.arrondi(puce, 2)
		txt(how, { Position = UDim2.fromOffset(34, yL), Size = UDim2.new(1, -48, 0, 22), Text = l, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Left })
	end
	-- le gros bouton (FIND A DUEL en vert, LEAVE QUEUE en gris : deux boutons, un seul visible)
	local hB = tactile and 66 or 60
	U.bDuel = bouton("Vert", d, "FIND A DUEL", { Position = UDim2.fromOffset(0, 118), Size = UDim2.new(1, 0, 0, hB), TextSize = 26 })
	U.bQuitter = bouton("Gris", d, "LEAVE QUEUE", { Position = UDim2.fromOffset(0, 118), Size = UDim2.new(1, 0, 0, hB), TextSize = 26, Visible = false })
	U.bDuel.Activated:Connect(clicDuel)
	U.bQuitter.Activated:Connect(clicDuel)
	U.etat = txt(d, { Position = UDim2.fromOffset(0, 118 + hB + 4), Size = UDim2.new(1, 0, 0, 22), Text = "", TextSize = 15, TextColor3 = GRIS,
		TextTruncate = Enum.TextTruncate.AtEnd })
	-- les rangs
	local yR = 118 + hB + 32
	local bloc = panneau(d, { Position = UDim2.fromOffset(0, yR), Size = UDim2.new(1, 0, 1, -yR) })
	local hEntete = tactile and 54 or 46
	txt(bloc, { Position = UDim2.fromOffset(14, 0), Size = UDim2.new(0.5, -14, 0, hEntete), Text = "RANKS", TextSize = 18, TextXAlignment = Enum.TextXAlignment.Left })
	local bClass = bouton("Gris", bloc, "LEADERBOARD", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0, hEntete / 2 + 2),
		Size = UDim2.fromOffset(170, tactile and 44 or 38), TextSize = 15 })
	bClass.Activated:Connect(function() ctx.ouvrir("classements", { onglet = "RANKED" }) end)
	local liste = S.defilante(bloc, { Position = UDim2.fromOffset(8, hEntete + 2), Size = UDim2.new(1, -16, 1, -(hEntete + 30)) })
	S.liste(liste, 5)
	S.marge(liste, 2, 4, 2, 2)
	U.lignesRangs = {}
	for i = #C.RANGS, 1, -1 do
		local r = C.RANGS[i]
		local f = S.cadre(liste, { Size = UDim2.new(1, -6, 0, 40), BackgroundColor3 = CARTE, LayoutOrder = #C.RANGS - i + 1 })
		S.arrondi(f, 10)
		local tr = lisere(f, 2, VIOLET, 1)
		embleme(f, r, 34, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 8, 0.5, 0) })
		txt(f, { Position = UDim2.fromOffset(52, 0), Size = UDim2.new(0.5, -52, 1, 0), Text = r.nom, TextSize = 17, TextColor3 = r.couleur,
			TextXAlignment = Enum.TextXAlignment.Left })
		local moi = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.58, 0.5), Size = UDim2.fromOffset(60, 22),
			BackgroundColor3 = VIOLET, Visible = false })
		S.arrondi(moi, 11)
		txt(moi, { Size = UDim2.fromScale(1, 1), Text = "YOU", TextSize = 13 })
		txt(f, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 0), Size = UDim2.new(0.35, 0, 1, 0),
			Text = (r.min > 0) and ("from " .. C.formater(r.min) .. " RP") or "start", TextSize = 14, TextColor3 = GRIS,
			TextXAlignment = Enum.TextXAlignment.Right }, 1)
		U.lignesRangs[i] = { cadre = f, trait = tr, moi = moi }
	end
	txt(bloc, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -4), Size = UDim2.new(1, -28, 0, 22),
		Text = "Ranked and normal stats are separate.", TextSize = 13, TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
end

-- montre la bonne vue (fermée / ouverte) et la met à jour
local function majVue()
	if not construit then return end
	local ouverte = vueOuverte()
	U.vueFermee.Visible = not ouverte
	U.vueOuverte.Visible = ouverte
	if ouverte then majPanneau() else majFerme() end
end

local function construire(contenu)
	construireFerme(contenu)
	U.vueOuverte = S.cadre(contenu, { Name = "Ouvert", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	construireGauche(U.vueOuverte)
	construireDroite(U.vueOuverte)
	construit = true
end

---------------------------------------------------------------------------
-- BANDEAU DE FILE (« SEARCHING FOR AN OPPONENT  1:23 »)
---------------------------------------------------------------------------
local function construireBandeau()
	local b = S.cadre(ctx.gui, { Name = "FileClasse", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, Y_BANDEAU_LOBBY),
		Size = UDim2.fromOffset(560, 62), BackgroundColor3 = FOND, BackgroundTransparency = 0.06, ZIndex = Z_BANDEAU, Visible = false, Active = true })
	S.arrondi(b, 16)
	lisere(b, 2.5, VERT, 0)
	B.cadre = b
	B.onde = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 26, 0.5, 0), Size = UDim2.fromOffset(14, 14),
		BackgroundColor3 = VERT, BackgroundTransparency = 0.4, ZIndex = Z_BANDEAU })
	S.arrondi(B.onde, 40)
	local point = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 26, 0.5, 0), Size = UDim2.fromOffset(14, 14), BackgroundColor3 = VERT,
		ZIndex = Z_BANDEAU })
	S.arrondi(point, 7)
	B.titre = txt(b, { Position = UDim2.fromOffset(46, 7), Size = UDim2.new(1, -170, 0, 26), Text = "SEARCHING FOR AN OPPONENT", TextSize = 18,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = Z_BANDEAU })
	B.chrono = txt(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -62, 0, 7), Size = UDim2.fromOffset(64, 26), Text = "0:00",
		TextSize = 18, TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = Z_BANDEAU })
	B.sous = txt(b, { Position = UDim2.fromOffset(46, 34), Size = UDim2.new(1, -110, 0, 20), Text = "", TextSize = 13, TextColor3 = GRIS,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = Z_BANDEAU }, 1)
	B.x = bouton("Gris", b, "X", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -9, 0.5, 0), Size = UDim2.fromOffset(44, 44),
		TextSize = 20, ZIndex = Z_BANDEAU })
	B.x:SetAttribute("SonBouton", "Retour") -- (LOBBY v3) son « retour » (SonsBoutons)
	B.x.Activated:Connect(function()
		if enFile() then actionFile(true) end
	end)
end

-- forme du bandeau : "lobby" (centré, en haut), "match" (compact, en haut à gauche), "panneau" (compact, tout en haut)
local function formeBandeau()
	if not ctx.dansLobby() then return "match" end
	if P.ouvert() ~= nil then return "panneau" end
	return "lobby"
end

local function majTextesBandeau()
	if not B.cadre or not B.cadre.Visible then return end
	local t = fileDebut and (os.clock() - fileDebut) or 0
	local ch = chrono(t)
	if B.chrono.Text ~= ch then B.chrono.Text = ch end
	local sous
	if B.forme == "lobby" then
		sous = texteFile() .. "  -  You can keep playing, we'll pull you in"
	else
		sous = nbFile() .. " in queue  -  keep playing!"
	end
	if B.dernierSous ~= sous then
		B.dernierSous = sous
		B.sous.Text = sous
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
			B.dernierSous = nil
			if forme == "lobby" then
				b.AnchorPoint = Vector2.new(0.5, 0)
				b.Position = UDim2.new(0.5, 0, 0, Y_BANDEAU_LOBBY)
				b.Size = UDim2.fromOffset(560, 62)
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
		local b = S.cadre(ctx.gui, { Name = "DuelClasse", Size = UDim2.fromOffset(0, 46), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = FOND,
			BackgroundTransparency = 0.06, ZIndex = Z_BANDEAU })
		S.arrondi(b, 14)
		lisere(b, 2.5, VIOLET, 0)
		S.marge(b, 0, 16, 0, 12)
		local l = S.liste(b, 10, true)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		local rg = C.rangDe(rpActuel())
		local e = embleme(b, rg, 32, { LayoutOrder = 1, ZIndex = Z_BANDEAU })
		e.Name = "Embleme"
		txt(b, { Size = UDim2.fromOffset(0, 46), AutomaticSize = Enum.AutomaticSize.X, Text = "RANKED DUEL  -  first to " .. C.CLASSE.KILLS_VICTOIRE .. " kills",
			TextSize = 18, TextColor3 = OR, LayoutOrder = 2, ZIndex = Z_BANDEAU })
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
local function voile(nom, z, transp)
	local f = Instance.new("TextButton")
	f.Name = nom
	f.Text = ""
	f.AutoButtonColor = false
	f.BorderSizePixel = 0
	f.BackgroundColor3 = NOIR
	f.BackgroundTransparency = transp
	f.Size = UDim2.fromScale(1, 1)
	f.ZIndex = z
	f.Parent = ctx.gui
	return f
end

local function ecranAdversaire(t)
	local dans = math.clamp(math.floor(tonumber(t and t.dans) or 4), 1, 10)
	if ecranTrouve then ecranTrouve:Destroy() end
	trouveEnCours = true
	trouveT = os.clock()
	majBandeau()
	P.fermer(true)
	local f = voile("AdversaireTrouve", Z_TROUVE, 0.4)
	ecranTrouve = f
	local bande = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.new(1, 0, 0, 230),
		BackgroundColor3 = FOND, BackgroundTransparency = 0.04, ZIndex = Z_TROUVE })
	for _, y in ipairs({ 0, 1 }) do
		S.cadre(bande, { AnchorPoint = Vector2.new(0, y), Position = UDim2.fromScale(0, y), Size = UDim2.new(1, 0, 0, 5), BackgroundColor3 = VIOLET, ZIndex = Z_TROUVE })
	end
	local titreT = titre(bande, "OPPONENT FOUND!", { Position = UDim2.fromOffset(0, 30), Size = UDim2.new(1, 0, 0, 72), TextSize = 64,
		TextColor3 = OR, TextTransparency = 1, ZIndex = Z_TROUVE })
	local traitTitre = trait(titreT, 3)
	traitTitre.Transparency = 1
	local ech = Instance.new("UIScale")
	ech.Scale = 2
	ech.Parent = titreT
	local sous = txt(bande, { Position = UDim2.fromOffset(0, 110), Size = UDim2.new(1, 0, 0, 34), Text = "Joining the duel in " .. dans .. "...",
		TextSize = 28, ZIndex = Z_TROUVE }, 2)
	txt(bande, { Position = UDim2.fromOffset(0, 152), Size = UDim2.new(1, 0, 0, 24), Text = "1 vs 1  -  first to " .. C.CLASSE.KILLS_VICTOIRE .. " kills wins",
		TextSize = 17, TextColor3 = GRIS, ZIndex = Z_TROUVE }, 1)
	-- le titre tombe sur l'IMPACT du son (0,331 s)
	son("Classe_Trouve")
	task.delay(0.16, function()
		if not titreT.Parent then return end
		S.tween(titreT, 0.17, { TextTransparency = 0 })
		S.tween(traitTitre, 0.17, { Transparency = 0 })
		S.tween(ech, 0.17, { Scale = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.17, function()
			if not titreT.Parent then return end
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
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, x, 0, 0), Size = UDim2.fromOffset(190, 128),
		BackgroundTransparency = 1, ZIndex = Z_FIN })
	embleme(f, rg, 92, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), ZIndex = Z_FIN })
	txt(f, { Position = UDim2.fromOffset(0, 98), Size = UDim2.new(1, 0, 0, 28), Text = rg.texte, TextSize = 22, TextColor3 = rg.couleur, ZIndex = Z_FIN }, 2)
	local ech = Instance.new("UIScale")
	ech.Parent = f
	return f, ech
end

local function construireFin(res)
	local score = tonumber(res.score) or 0
	local avant = tonumber(res.avant) or rpActuel()
	local apres = tonumber(res.apres) or avant
	local delta = tonumber(res.delta) or (apres - avant)
	local rgA, rgB = C.rangDe(avant), C.rangDe(apres)
	local titreTxt, coulTitre, sonTitre = "DRAW", CYAN, nil
	if score >= 1 then
		titreTxt, coulTitre, sonTitre = "VICTORY", OR_VICTOIRE, "Classe_Victoire"
	elseif score <= 0 then
		titreTxt, coulTitre, sonTitre = "DEFEAT", ROUGE, "Classe_Defaite"
	end
	local f = voile("FinDuel", Z_FIN, 0.35)
	local boite = panneau(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(600, 500),
		BackgroundTransparency = 0.02, Active = true, ZIndex = Z_FIN })
	local bord = S.cadre(boite, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = Z_FIN })
	S.arrondi(bord, 16)
	lisere(bord, 3, coulTitre, 0.2)
	local echBoite = Instance.new("UIScale")
	echBoite.Scale = 0.85
	echBoite.Parent = boite
	S.tween(echBoite, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	local titreF = titre(boite, titreTxt, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 0, 64), TextSize = 60, TextColor3 = coulTitre, ZIndex = Z_FIN })
	local echTitre = Instance.new("UIScale")
	echTitre.Scale = 0.6
	echTitre.Parent = titreF
	local sousTxt = res.abandon and "Your opponent left: you win" or "RANKED DUEL"
	txt(boite, { Position = UDim2.fromOffset(0, 84), Size = UDim2.new(1, 0, 0, 24), Text = sousTxt, TextSize = 18,
		TextColor3 = res.abandon and VERT or GRIS, ZIndex = Z_FIN })
	-- RP qui défilent
	local rpTxt = titre(boite, C.formater(avant) .. " RP", { Position = UDim2.fromOffset(0, 116), Size = UDim2.new(1, 0, 0, 54), TextSize = 46, ZIndex = Z_FIN })
	local coulDelta = delta > 0 and VERT or (delta < 0 and ROUGE or GRIS)
	local pastille = S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 174), Size = UDim2.fromOffset(0, 34),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = coulDelta, Visible = false, ZIndex = Z_FIN })
	S.arrondi(pastille, 17)
	S.marge(pastille, 0, 16, 0, 16)
	txt(pastille, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = (delta >= 0 and "+" or "") .. C.formater(delta) .. " RP",
		TextSize = 22, ZIndex = Z_FIN }, 2)
	if res.bloque then
		txt(boite, { Position = UDim2.fromOffset(20, 212), Size = UDim2.new(1, -40, 0, 22), Text = "No RP: too many duels against the same player",
			TextSize = 15, TextColor3 = OR, ZIndex = Z_FIN })
	end
	-- rang avant -> après
	local zone = S.cadre(boite, { Position = UDim2.fromOffset(0, 244), Size = UDim2.new(1, 0, 0, 130), BackgroundTransparency = 1, ZIndex = Z_FIN })
	local change = rgB.min ~= rgA.min
	blocRang(zone, rgA, change and -150 or 0)
	local fB, echB = nil, nil
	if change then
		txt(zone, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 30), Size = UDim2.fromOffset(80, 40), Text = ">",
			TextSize = 44, TextColor3 = GRIS, ZIndex = Z_FIN }, 2)
		fB, echB = blocRang(zone, rgB, 150)
		fB.Visible = false
	end
	local monte = change and rgB.min > rgA.min
	local libelle = txt(boite, { Position = UDim2.fromOffset(0, 378), Size = UDim2.new(1, 0, 0, 34), Text = "", TextSize = 28, ZIndex = Z_FIN }, 2)
	if not change and rgB.prochain then
		libelle.Text = "Next: " .. C.rangDe(rgB.prochain).texte .. " at " .. C.formater(rgB.prochain) .. " RP"
		libelle.TextSize = 17
		libelle.TextColor3 = GRIS
	end
	local bOk = bouton("Vert", boite, "CONTINUE", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -18),
		Size = UDim2.fromOffset(240, S.tactile() and 58 or 52), TextSize = 22, ZIndex = Z_FIN })
	bOk.Activated:Connect(function() fermerFin(f) end)
	return {
		f = f, echTitre = echTitre, sonTitre = sonTitre, rpTxt = rpTxt, pastille = pastille, avant = avant, apres = apres,
		change = change, monte = monte, fB = fB, echB = echB, libelle = libelle,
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
	e.t0 = os.clock()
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
			e.libelle.TextColor3 = e.monte and VERT or ROUGE
			local ech = Instance.new("UIScale")
			ech.Scale = 1.5
			ech.Parent = e.libelle
			S.tween(ech, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
		end)
	end
	task.delay(DUREE_FIN, function() fermerFin(f) end)
	f.Activated:Connect(function()
		-- on ne ferme pas d'un tap trop rapide (on veut voir le résultat)
		if os.clock() - e.t0 > 2.5 then fermerFin(f) end
	end)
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
	if construit and estOuvert then majVue() end
end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	POLICE = S.POLICE or POLICE
	ENCRE = S.ENCRE or ENCRE
	P.enregistrer("classe", {
		titre = "RANKED", icone = "menu_classe", largeur = 1000, hauteur = 700, couleur = VIOLET,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function()
			estOuvert = true
			jetonPanneau += 1
			local monJeton = jetonPanneau
			majVue()
			task.spawn(function()
				-- chaque demi-seconde : le compte à rebours (vue fermée) ou le chrono de la file ; à l'heure
				-- d'ouverture, la vue ouverte remplace la vue fermée sans recharger
				while estOuvert and monJeton == jetonPanneau do
					task.wait(0.5)
					if not (estOuvert and monJeton == jetonPanneau) then break end
					if vueOuverte() ~= U.vueOuverte.Visible then
						majVue()
					elseif U.vueFermee.Visible then
						majFerme()
					elseif enFile() then
						majBouton()
					end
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
	P.surChange(function()
		majBandeau()
		majBandeauDuel()
	end)
	ReplicatedStorage:GetAttributeChangedSignal("ServeurClasse"):Connect(function() majTout() end)
end

return M
