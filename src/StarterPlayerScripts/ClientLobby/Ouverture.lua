--[[
	SIX SHOTS — LOBBY : OUVERTURE DES CAISSES (ModuleScript, enfant du LocalScript ClientLobby)
	v1 2026-12-11 (mission LOBBY) ; v2 / v3 / v4 2026-12-12 (écran 2D plein écran, caisse dans un ViewportFrame).
	v5 2026-12-13 (LOBBY v5, agent OUVERTURE : docs/lobby_v5/CONTRAT_OUVERTURE.md, notes
	docs/lobby_v5/ouverture/COMPTE_RENDU.md) : « plus de dopamine » -> une VRAIE MISE EN SCÈNE 3D.

	Découpage (modules frères, chargés ici, pas dans la liste ORDRE du chargeur) :
	  - OuvertureOutils : la caisse 3D (modèle, attributs Effets / Animations, pose), les lots, la luck, M.outils ;
	  - OuvertureScene  : la petite scène privée (salle, socles, vraie caisse, lumières, particules, rayons, confettis
	                      3D, post-effets de la scène, caméra et ses secousses) ;
	  - OuvertureSons   : les 11 sons neufs (AudioPlayer), avec un son déjà en ligne en secours tant qu'ils manquent.
	Ce fichier-ci : le DÉROULÉ (une ligne du temps), l'interface 2D légère par-dessus (nom, rareté, boutons), les
	boutons (EQUIP, VIEW, OPEN ANOTHER, ODDS, CLOSE, OPEN ALL), la file d'attente, le bandeau d'annonce du HOLLYQUILL.

	LE DÉROULÉ (une caisse) :
	  1. fondu, la caisse TOMBE sur son socle (« clonk » : le projecteur s'allume) ;
	  2. trois SECOUSSES, de plus en plus fortes, PAREILLES pour toutes les raretés (rien n'est dit avant) ;
	  3. la serrure CÈDE (déclic) : la VRAIE couleur de la rareté envahit la caisse — jamais une autre, jamais mieux que
	     ce qui sort (c'est le seul indice, il arrive juste avant la révélation et il dit vrai). Plus c'est rare, plus
	     la caisse se retient (elle tremble, ses rayons fuient, la salle s'assombrit dès LEGENDARY) ;
	  4. le couvercle SAUTE : flash, onde de choc, gerbe d'étincelles, pilier de lumière (EPIC+), confettis 3D, la salle
	     prend la couleur de la rareté, ralenti (EPIC+), l'objet JAILLIT en tournant et se présente en grand ;
	  5. la rareté puis le nom, NEW! ou DUPLICATE (+ les pièces qui filent vers le compteur), lot (pièces / XP /
	     caisse), fanfare LEGENDARY / MYTHIC ; HOLLYQUILL (LIMITED) : rouge / or / vert, neige, carillons, le tampon
	     « WINTER 2026  #n » sur la grosse cloche, puis le jingle ;
	  6. les boutons.
	OPEN ALL (2 à 5 caisses, paquets de 5 au-delà) : elles tombent, tremblent ensemble, s'ouvrent l'une après l'autre en
	  accélérant (la meilleure en dernier ; EPIC et plus : son grand moment), puis le RÉCAPITULATIF (une carte par objet,
	  le TOTAL, OPEN ALL / CLOSE).
	PASSER : 1er toucher (clic, tap, Échap) = tout va 3 fois plus vite ; 2e = le résultat tout de suite (OPEN ALL dont
	  la meilleure est EPIC+ et pas encore sortie : on file jusqu'à elle, puis son moment, en court). Réglages : REG.
	Sécurité : une partie qui démarre, la file du match (Pret), un nouveau perso ou la mort ferment tout de suite, sans
	  rien laisser (ce qui n'a pas été vu se rejoue au retour au lobby). Rien ne tourne quand c'est fermé.

	API (inchangée) : M.jouer(res, opts) ; M.jouerLot(liste, opts) ; M.ouvrirLot(caisseId, n, mode, extra) -> ok, message ;
	  M.enCours() ; M.differer(f) ; M.debutDemande() / M.finDemande() ; M.outils (menu des caisses) ; M.init(ctx).
	  res = { caisse, id, rarete, doublon, pieces, numero, lot, luck } ; opts = { mode, cotesVues, surFin }.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et, P

-- modules frères (ModuleScripts à côté de celui-ci)
local function charger(nom)
	local m = script.Parent and script.Parent:FindFirstChild(nom)
	if not m then
		warn("[LOBBY] ouverture : module " .. nom .. " absent")
		return nil
	end
	local ok, r = pcall(require, m)
	if ok and type(r) == "table" then return r end
	warn("[LOBBY] ouverture : " .. nom .. " : " .. tostring(r))
	return nil
end
local Out = charger("OuvertureOutils")
local Son = charger("OuvertureSons")
local Sc = charger("OuvertureScene")
local Fx = charger("OuvertureEffets") -- (v6, 2026-12-30)
local Lots = Out and Out.Lots
local PRET = false

---------------------------------------------------------------------------
-- RÉGLAGES (temps de SCÈNE en secondes : x VITESSE_PASSE au 1er toucher, ralenti au moment fort). Les tables à 8
-- cases sont par rang de rareté : 1 COMMON, 2 UNCOMMON, 3 RARE, 4 EPIC, 5 LEGENDARY, 6 MYTHIC, 7 LIMITED, 8 SEASON 1
-- (ne sort d'aucune caisse : repli prévu).
---------------------------------------------------------------------------
local REG = {
	FONDU = 0.35,               -- fondu au noir à l'arrivée (temps réel)
	FONDU_SORTIE = 0.18,        -- fondu au noir avant de rendre le lobby
	DEBUT_CHUTE = 0.08,         -- la 1re caisse commence à tomber (elle touche le socle 0,42 s plus tard)
	ECART_CHUTE = 0.05,         -- OPEN ALL : écart entre deux caisses qui tombent (la 5e est posée avant la 1re secousse)
	SON_ARRIVEE = 0.10,         -- OV5_Arrivee : son « clonk » (le projecteur), puis le « TOC » 0,40 s après = l'atterrissage
	SECOUSSES = { 0.75, 1.20, 1.60 }, -- calées sur LB_Caisse_Secousse (coups à 0 / 0,45 / 0,85)
	FORCES = { 0.55, 0.75, 1 },
	DECLIC = 1.95,              -- la serrure cède : la VRAIE couleur de la rareté (jamais une autre)
	-- (v6, 2026-12-30) LA MONTÉE : un coup par rareté, de la plus basse de la caisse jusqu'à la vraie (jamais au-dessus)
	MARCHE = { DEBUT = 1.22, PAS = 0.42, AVANT = 0.42, ENCHAINE = -0.25, LOT_APRES = 0.45,
		NOTES = { 1, 1.122, 1.26, 1.498, 1.682, 2, 2, 2 } }, -- LB_Fente_Note : la, si, do#, mi, fa#, la
	FONDU_ENCHAINE = 0.14,      -- OPEN ANOTHER : la suivante arrive presque tout de suite
	GARDE_BOUTONS = 0.45,       -- un toucher pour passer ne doit jamais dépenser : les boutons payants attendent ce temps
	TENUE = { 0.20, 0.32, 0.50, 0.70, 1.00, 1.25, 1.60, 1.25 },   -- du déclic au saut du couvercle
	-- la montée du son de révélation joue AVANT le saut (audio/lobby/SONS.md)
	AVANCE_REVELE = { Revele_Legendary = 0.23, Revele_Mythic = 0.61, Revele_Limited = 0.80 },
	RALENTI = { 1, 1, 1, 0.5, 0.4, 0.33, 0.3, 0.33 },             -- vitesse pendant RALENTI_DUREE après le saut
	RALENTI_DUREE = 0.45,
	MONTEE = 0.75,              -- l'objet jaillit et monte en tournant
	TOURS = { 1.5, 1.5, 2, 2, 2.5, 3, 3, 3 },
	TEXTES = 0.45,              -- la rareté puis le nom, après le saut
	BOUTONS = { 0.9, 0.95, 1.05, 1.25, 1.6, 1.8, 2.8, 1.8 },       -- les boutons, après le saut
	VICTOIRE = 0.95,            -- OV5_Victoire (LEGENDARY / MYTHIC), après le saut
	ECLATS = { 14, 20, 28, 40, 56, 70, 90, 70 },                  -- étincelles du saut
	CONFETTIS = { 0, 10, 26, 40, 56, 70, 80, 70 },                -- confettis 3D (v6 : plus)
	ONDE = { 0, 8, 10, 13, 16, 18, 20, 18 },                      -- onde de choc (studs, 0 = aucune)
	SECOUSSE_ECRAN = { 0.1, 0.15, 0.22, 0.35, 0.5, 0.62, 0.7, 0.62 },
	FLASH = { 0.15, 0.25, 0.35, 0.55, 0.8, 0.95, 1, 0.95 },
	FOND = { 0.35, 0.45, 0.55, 0.7, 0.85, 0.95, 1, 0.95 },        -- la salle prend la couleur de la rareté
	RAYONS = { 0, 0, 0.35, 0.55, 0.8, 1, 1, 1 },                  -- rayons qui tournent derrière l'objet
	BLOOM = { 0, 0, 0.1, 0.25, 0.4, 0.5, 0.6, 0.5 },
	SON_ECLAT = { 1, 1, 2, 2, 3, 3, 3, 3 },                       -- OV5_Eclat_1 / 2 / 3
	VOL_REVELE = { 0.45, 0.5, 0.55, 0.6, 0.6, 0.6, 0.6, 0.6 },
	-- OPEN ALL
	PAS_LOT = 0.55, PAS_LOT_X = 0.82, PAS_LOT_MIN = 0.26,         -- écart entre deux ouvertures (de plus en plus vite)
	TENUE_LOT = 0.14,
	MONTEE_LOT = 0.5,
	FOCUS_LOT = 1.9,            -- la meilleure (EPIC et plus) : son moment, puis le récapitulatif
	FOCUS_LIMITED = 3.3,
	APRES_DERNIERE = 0.7,
	-- LIMITED : instants du son Revele_Limited depuis le saut (temps réel) : carillons, grosse cloche, puis le jingle
	CARILLONS = { 0.294, 0.449, 0.588, 0.722, 0.900, 1.081, 1.261 },
	CLOCHE = 1.653,
	JINGLE = 2.55,
	-- passer
	SKIP_MIN = 0.3,             -- (pas de double-clic accidentel en arrivant)
	VITESSE_PASSE = 3,
	VITESSE_FOCUS = 1.4,
	SECURITE = 16, SECURITE_LOT = 40, -- les boutons finissent toujours par venir
	-- (2026-12-23, demande du user) LA PREMIÈRE CAISSE (C.CAISSE.Premiere) : plus de suspense, une plus grosse explosion.
	-- Rien n'est annoncé avant le déclic (comme les autres) ; la couleur de l'explosion est la vraie (EPIC = violet).
	PREMIERE = {
		SECOUSSES = { 0.75, 1.20, 1.60, 2.35, 2.75, 3.10 }, -- la même série de 3, deux fois (la 2e plus forte et plus aiguë)
		FORCES = { 0.45, 0.6, 0.8, 0.9, 1.05, 1.25 },
		DECLIC = 3.55, TENUE = 1.2, BOUTONS = 1.9,
		RANG_EFFETS = 6,                                   -- effets du saut comme une MYTHIC (sauf l'éclair, plus doux)
		FLASH = 0.7,
		VAGUES = { 0.22, 0.5 },                            -- ondes et confettis de plus, après le saut (temps réel)
	},
}
local SON_REVELE = { -- (noms des sons déjà en ligne dans Style.S.SONS : jamais affichés)
	COMMON = "Revele_Standard", UNCOMMON = "Revele_Uncommon", RARE = "Revele_Rare", EPIC = "Revele_Epic",
	LEGENDARY = "Revele_Legendary", MYTHIC = "Revele_Mythic", LIMITED = "Revele_Limited",
}
local SECOURS_SON = { Lot_Pieces = "Doublon", Lot_XP = "Reclamer", Lot_Caisse = "Caisse_Choc", Recap_Carte = "Texte_Pop" }

local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
local ENCRE = Color3.fromRGB(22, 24, 38)
local FOND = Color3.fromRGB(26, 30, 44)
local CARTE = Color3.fromRGB(40, 46, 66)
local VERT = Color3.fromRGB(110, 210, 40)
local ROUGE = Color3.fromRGB(255, 90, 100)
local GRIS = Color3.fromRGB(176, 184, 206)
local PIECE = Color3.fromRGB(255, 200, 40)
local OR = Color3.fromRGB(255, 196, 70)
local OR_FONCE = Color3.fromRGB(206, 128, 18) -- fond des pilules dorées (le texte blanc s'y lit)
local AX, AY = Enum.AutomaticSize.X, Enum.AutomaticSize.Y
local Z_BANDEAU = 74        -- bandeau d'annonce d'un HOLLYQUILL (dans l'écran du lobby)
local Y_ANNONCE_LOBBY = 140
local Y_ANNONCE_MATCH = 196

local session = nil         -- l'ouverture à l'écran (une caisse ou un OPEN ALL)
local attente = {}          -- ouvertures en attente : { liste, opts }
local mesNumeros = {}       -- numéros d'exemplaires sortis de MES caisses (pas de bandeau d'annonce pour moi)
local bandeauActuel = nil
local Diff = { enVol = 0, liste = {}, attente = false } -- ouvertures parties au serveur ; fonctions à lancer après
local G = {}                -- l'écran à nous (ScreenGui « ArenaOuverture ») et ce qui y reste
local fermer, jouerSuivante, lancer, urgence -- (plus bas)

local U, UI, Tl, Ev, Bt, Scn = {}, {}, {}, {}, {}, {}

---------------------------------------------------------------------------
-- PETITS OUTILS
---------------------------------------------------------------------------
local function parRang(t, rang)
	return t[math.clamp(math.floor(tonumber(rang) or 1), 1, #t)]
end

local function enLigne(nom)
	local id = S.SONS and S.SONS[nom]
	return type(id) == "string" and id ~= ""
end

-- joue un son de l'ouverture (rien quand on file au résultat) ; garde la poignée pour la couper à la fermeture
local function jouer(ss, nom, vitesse, volume)
	if not ss or ss.instant or ss.fini then return nil end
	if SECOURS_SON[nom] and not enLigne(nom) then nom = SECOURS_SON[nom] end
	local h = Son.jouer(nom, vitesse, volume)
	if h then
		table.insert(ss.sons, h)
		if #ss.sons > 40 then table.remove(ss.sons, 1) end
	end
	return h
end

function U.txt(parent, props, ep)
	return Out.txt(parent, props, ep)
end

function U.bouton(genre, parent, texte, props)
	local f = S["bouton" .. genre]
	local ok, b = false, nil
	if type(f) == "function" then ok, b = pcall(f, parent, texte, props) end
	if not ok or not b then
		b = S.boutonAction(parent, texte, ({ Vert = VERT, Bleu = Color3.fromRGB(60, 140, 255), Or = OR })[genre], props)
	end
	return b
end

function U.griser(b, oui, texte)
	if not b then return end
	if type(S.desactiver) == "function" and pcall(S.desactiver, b, oui, texte) then return end
	if texte then b.Text = texte end
	b.AutoButtonColor = false
	b.BackgroundTransparency = oui and 0.5 or 0
	b.TextTransparency = oui and 0.4 or 0
end

function U.liste(parent, ecart, horizontal, alignement)
	local l = S.liste(parent, ecart, horizontal, alignement)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	return l
end

-- pilule de texte (NEW!, DUPLICATE, statut d'un lot...)
function U.pilule(parent, texte, fond, ordre, taille, couleurTexte)
	taille = taille or 22
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, taille + 14), AutomaticSize = AX, BackgroundColor3 = fond, LayoutOrder = ordre or 1 })
	S.arrondi(f, 99)
	S.contour(f, 2, ENCRE, 0)
	S.marge(f, 0, 14, 0, 14)
	U.txt(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = texte, TextSize = taille, TextColor3 = couleurTexte or BLANC }, 2)
	return f
end

-- pastille de la rareté : sa couleur (LIMITED : dégradé qui défile), son nom
function U.rarete(parent, r, props, taille)
	taille = taille or 18
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, taille + 12), AutomaticSize = AX })
	for k, v in pairs(props or {}) do f[k] = v end
	S.arrondi(f, 99)
	S.peindreRarete(f, r.id)
	S.contour(f, 2, ENCRE, 0)
	S.marge(f, 0, 14, 0, 14)
	U.txt(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = r.nom, TextSize = taille, TextColor3 = BLANC }, 2)
	return f
end

-- un « pop » d'échelle (s0 -> 1)
function U.pop(o, s0, duree)
	local e = o:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	e.Scale = s0
	e.Parent = o
	S.tween(e, duree or 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	return e
end

---------------------------------------------------------------------------
-- L'ÉCRAN À NOUS (au-dessus de l'écran du lobby, qui est caché pendant l'ouverture)
---------------------------------------------------------------------------
function G.majEchelle()
	local cam = workspace.CurrentCamera
	if not (cam and G.echelle) then return end
	local vs = cam.ViewportSize
	G.echelle.Scale = S.Ecran.menus(vs)
	-- sous la barre de Roblox (en pixels « virtuels » de l'écran mis à l'échelle)
	local okI, inset = pcall(function() return GuiService:GetGuiInset() end)
	G.yHaut = math.ceil(((okI and inset.Y) or 36) / G.echelle.Scale) + 8
end

function G.racine()
	if G.gui and G.gui.Parent then return G.gui end
	local gui = Instance.new("ScreenGui")
	gui.Name = "ArenaOuverture"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.DisplayOrder = 8
	gui.Enabled = false
	G.echelle = Instance.new("UIScale")
	G.echelle.Parent = gui
	-- fondu au noir (entrée / sortie), par-dessus tout
	G.fondu = S.cadre(gui, { Name = "Fondu", Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 1, ZIndex = 50 })
	gui.Parent = joueur:WaitForChild("PlayerGui")
	G.gui = gui
	G.majEchelle()
	-- sons de survol / clic des boutons
	local SB = ctx.modules and ctx.modules.SonsBoutons
	if SB and type(SB.brancher) == "function" then pcall(SB.brancher, gui) end
	return gui
end

-- hauteur d'un bouton : 44 px RÉELS au moins sous le doigt (le plus petit écran : 800 x 400)
local function hauteurBouton(base)
	base = base or 54
	if not S.tactile() then return base end
	return math.max(base, math.ceil(46 / ((G.echelle and G.echelle.Scale) or 1)))
end

---------------------------------------------------------------------------
-- LA LIGNE DU TEMPS : des événements en temps de scène (ss.t), d'autres en temps réel (calés sur un son)
---------------------------------------------------------------------------
function Tl.planifier(ss, t, f)
	local ev = ss.ev
	local i = #ev + 1
	while i > ss.iev and ev[i - 1].t > t do i -= 1 end
	table.insert(ev, i, { t = t, f = f })
end

function Tl.reel(ss, delai, f)
	table.insert(ss.evR, { t = os.clock() + delai, f = f })
end

local function lancerEv(f)
	local ok, err = pcall(f)
	if not ok then warn("[LOBBY] ouverture (déroulé) : " .. tostring(err)) end
end

function Tl.avancer(ss)
	while ss.iev <= #ss.ev and ss.ev[ss.iev].t <= ss.t do
		local e = ss.ev[ss.iev]
		ss.iev += 1
		lancerEv(e.f)
		if ss.fini then return end
	end
	if #ss.evR > 0 then
		local maintenant, dus = os.clock(), {}
		for i = #ss.evR, 1, -1 do
			if ss.evR[i].t <= maintenant then table.insert(dus, table.remove(ss.evR, i)) end
		end
		table.sort(dus, function(a, b) return a.t < b.t end)
		for _, e in ipairs(dus) do
			lancerEv(e.f)
			if ss.fini then return end
		end
	end
end

-- file au résultat : tout ce qui reste (jusqu'à « jusqua », temps de scène) se fait d'un coup, sans les sons
function Tl.finir(ss, jusqua)
	ss.instant = true
	while ss.iev <= #ss.ev and (not jusqua or ss.ev[ss.iev].t <= jusqua) do
		local e = ss.ev[ss.iev]
		ss.iev += 1
		if e.t > ss.t then ss.t = e.t end
		lancerEv(e.f)
		if ss.fini then return end
	end
	local dus = ss.evR
	ss.evR = {}
	table.sort(dus, function(a, b) return a.t < b.t end)
	for _, e in ipairs(dus) do
		lancerEv(e.f)
		if ss.fini then return end
	end
	ss.instant = false
	-- la scène rattrape : animations à leur fin (la caméra, elle, glisse en douceur jusqu'à sa place)
	pcall(Sc.etape, ss.st, 1.6, 0)
end

function Tl.sonRevele(r)
	return SON_REVELE[r.id] or (((r.rang or 1) >= 6) and "Revele_Mythic") or "Revele_Standard"
end

-- (v6) les raretés que la caisse traverse avant de s'ouvrir : de la plus basse qu'elle contient à la VRAIE
function Tl.marches(ss, it)
	local l = {}
	for rar in pairs((ss.caisse and ss.caisse.chances) or {}) do
		local r = Out.infoRarete(rar)
		if (r.rang or 1) < it.rang then table.insert(l, r) end
	end
	table.sort(l, function(a, b) return (a.rang or 1) < (b.rang or 1) end)
	table.insert(l, it.r)
	return l
end

-- (v6) une marche : toutes les caisses qui montent encore prennent le coup ensemble (k = 0, 1, 2...)
function Tl.marche(ss, k, montent)
	local st = ss.st
	for _, m in ipairs(montent) do Sc.palier(st, m.it.slot, m.r, k, ss.n == 1) end
	jouer(ss, "Caisse_Choc", 0.96 + 0.06 * k, math.min(0.75, 0.42 + 0.07 * k))
	jouer(ss, "Fente_Note", parRang(REG.MARCHE.NOTES, k + 1), math.min(0.7, 0.45 + 0.06 * k))
	Sc.secousseEcran(st, 0.2 + 0.05 * k)
	Sc.coupZoom(st, ss.n == 1 and 0.5 + 0.12 * k or 0.15) -- (un lot : les caisses des bords doivent rester à l'écran)
	if ss.n == 1 then
		local m = montent[1]
		Sc.fond(st, Out.lumiere(m.r), 0.3 + 0.06 * (m.r.rang or 1), 0)
		Sc.cadrer(st, "tenue", m.it.slot, 2.4, math.min(1, 0.2 * (k + 1)))
	end
end

-- (v6) la montée (une caisse, ou toutes celles d'un lot en même temps) ; -> instant du dernier coup
function Tl.montee(ss)
	local st, m = ss.st, REG.MARCHE
	local t = m.DEBUT + (ss.opts.enchaine and m.ENCHAINE or 0)
	if ss.n > 1 then t += (ss.n - 1) * REG.ECART_CHUTE end
	-- un premier coup, neutre
	Tl.planifier(ss, t - m.AVANT, function()
		st.tSecousses = st.t
		st.instantsSecousses = { 0, m.PAS, m.PAS * 2 }
		Sc.secouer(st, 0.7)
		jouer(ss, "Caisse_Choc", 0.9, 0.42)
	end)
	local listes, nb = {}, 0
	for i, it in ipairs(ss.items) do
		listes[i] = Tl.marches(ss, it)
		nb = math.max(nb, #listes[i])
	end
	for s = 1, nb do
		local montent = {}
		for i, it in ipairs(ss.items) do
			if listes[i][s] then table.insert(montent, { it = it, r = listes[i][s] }) end
		end
		Tl.planifier(ss, t + (s - 1) * m.PAS, function() Tl.marche(ss, s - 1, montent) end)
	end
	return t + (nb - 1) * m.PAS
end

-- l'arrivée, les secousses, puis l'ouverture (une caisse) ou les ouvertures (OPEN ALL)
function Tl.construire(ss)
	local st, n = ss.st, ss.n
	for k, it in ipairs(ss.items) do
		local t = REG.DEBUT_CHUTE + (k - 1) * REG.ECART_CHUTE
		Tl.planifier(ss, t, function() Sc.chuter(st, it.slot, 0) end)
		if k >= 2 then Tl.planifier(ss, t + 0.42, function() jouer(ss, "Caisse_Choc", 1 + 0.06 * k, 0.3) end) end
	end
	Tl.planifier(ss, REG.SON_ARRIVEE, function()
		jouer(ss, "OV5_Arrivee", 1, 0.6)
		Sc.allumer(st)
	end)
	Tl.planifier(ss, 0.3, function() UI.montrerHaut(ss) end)
	Tl.planifier(ss, 0.5, function() Sc.cadrer(st, n == 1 and "caisse" or "rangee", ss.items[1].slot, 2.6) end)
	-- (v6) la montée des raretés, coup par coup ; la toute première caisse garde ses 6 secousses neutres
	local PR = ss.premiere and REG.PREMIERE or nil
	if not PR then
		local tD = Tl.montee(ss)
		if n == 1 then
			local tPop = Tl.grande(ss, ss.items[1], tD)
			Tl.planifier(ss, tPop + parRang(REG.BOUTONS, ss.items[1].rang), function() UI.montrerBoutons(ss) end)
		else
			Tl.lot(ss, tD + REG.MARCHE.LOT_APRES)
		end
		return
	end
	local secousses, forces = PR.SECOUSSES, PR.FORCES
	for s = 1, #secousses, 3 do
		Tl.planifier(ss, secousses[s], function()
			st.tSecousses = st.t
			st.instantsSecousses = { 0, secousses[s + 1] - secousses[s], secousses[s + 2] - secousses[s] }
			ss.sonSecousse = jouer(ss, "Caisse_Secousse", 1 + 0.12 * (s - 1) / 3, 0.6)
		end)
	end
	for i, t in ipairs(secousses) do
		Tl.planifier(ss, t, function()
			Sc.secouer(st, forces[i])
			Sc.cadrer(st, "tenue", ss.items[1].slot, 2, (i - 1) * 0.75 / #secousses)
		end)
	end
	local tPop = Tl.grande(ss, ss.items[1], PR.DECLIC)
	Tl.planifier(ss, tPop + PR.BOUTONS, function() UI.montrerBoutons(ss) end)
end

-- LA GRANDE OUVERTURE (une caisse, ou la meilleure d'un OPEN ALL) : déclic à tD ; -> instant du saut
function Tl.grande(ss, it, tD)
	local st, r, rang, slot = ss.st, it.r, it.rang, it.slot
	local tenue = ss.premiere and REG.PREMIERE.TENUE or parRang(REG.TENUE, rang)
	local tPop = tD + tenue
	it.tPop = tPop
	Tl.planifier(ss, tD, function()
		-- la VRAIE couleur, maintenant (et la caméra s'approche en même temps : rien n'est annoncé avant)
		Sc.declic(st, slot, r, true)
		st.focus = slot
		Sc.cadrer(st, "tenue", slot, 1.6, 1)
		Sc.tenir(st, slot, ss.premiere and 0.85 or math.clamp((rang - 2) / 5, 0, 1), tenue)
		Son.couper(ss.sonSecousse, 0.1)
		if rang >= 3 then
			jouer(ss, "Caisse_Declic", 1, 0.55)
			ss.sonCharge = jouer(ss, "OV5_Charge", 1, 0.6)
		end
		if rang >= 5 or ss.premiere then Sc.assombrir(st, 0.45) end
	end)
	local nomRev = Tl.sonRevele(r)
	local avance = REG.AVANCE_REVELE[nomRev]
	if avance then
		Tl.planifier(ss, tPop - avance, function() it.hRevele = jouer(ss, nomRev, 1, parRang(REG.VOL_REVELE, rang)) end)
	end
	Tl.planifier(ss, tPop, function() Ev.grandSaut(ss, it) end)
	Tl.planifier(ss, tPop + REG.TEXTES, function() UI.textes(ss, it) end)
	if rang == 5 or rang == 6 or rang == 8 or ss.premiere then
		Tl.planifier(ss, tPop + REG.VICTOIRE, function() jouer(ss, "OV5_Victoire", 1, 0.6) end)
	end
	return tPop
end

-- une PETITE ouverture (OPEN ALL : toutes sauf la meilleure EPIC+) ; -> instant du saut
function Tl.petite(ss, it, tD, k)
	local st, r, slot = ss.st, it.r, it.slot
	local tPop = tD + REG.TENUE_LOT * ((it.rang >= 4) and 1.6 or 1)
	it.tPop = tPop
	Tl.planifier(ss, tD, function()
		Sc.declic(st, slot, r, false)
		if k == 1 then Son.couper(ss.sonSecousse, 0.1) end
	end)
	Tl.planifier(ss, tPop, function() Ev.petitSaut(ss, it, k) end)
	return tPop
end

function Tl.lot(ss, t0)
	local items, n = ss.items, ss.n
	local t, pas = t0 or REG.DECLIC, REG.PAS_LOT
	for k = 1, n - 1 do
		Tl.petite(ss, items[k], t, k)
		t += pas
		pas = math.max(REG.PAS_LOT_MIN, pas * REG.PAS_LOT_X)
	end
	local best = items[n]
	local tFin
	if best.rang >= 4 then
		local tPop = Tl.grande(ss, best, t)
		ss.barriere = tPop -- (passer : on file jusqu'à elle, puis son moment, en court)
		tFin = tPop + ((best.r.id == "LIMITED") and REG.FOCUS_LIMITED or REG.FOCUS_LOT)
	else
		tFin = Tl.petite(ss, best, t, n) + REG.APRES_DERNIERE
	end
	Tl.planifier(ss, tFin, function() Ev.recap(ss) end)
end

-- le 2e toucher : le résultat tout de suite
function Tl.aller(ss)
	local b = ss.barriere
	if b and ss.t < b then
		Tl.finir(ss, b)
		if ss.fini then return end
		ss.barriere = nil
		ss.vitesse = REG.VITESSE_FOCUS
		Tl.sonsResultat(ss, ss.items[ss.n])
	else
		Tl.finir(ss, nil)
		if ss.fini then return end
		Tl.sonsResultat(ss, (ss.n == 1) and ss.items[1] or nil)
	end
end

-- les sons du résultat quand on a filé (l'accord de la révélation, pas sa montée)
function Tl.sonsResultat(ss, it)
	if not it then
		jouer(ss, "OV5_Recap", 1, 0.6)
		return
	end
	local rang = it.rang
	jouer(ss, "OV5_Eclat_" .. parRang(REG.SON_ECLAT, rang), 1, 0.55)
	local nomRev = Tl.sonRevele(it.r)
	local h = it.hRevele
	if not h then
		h = jouer(ss, nomRev, 1, parRang(REG.VOL_REVELE, rang))
		it.hRevele = h
	end
	local av = REG.AVANCE_REVELE[nomRev]
	if av then Son.avancer(h, av) end
	Sc.flash(ss.st, Out.lumiere(it.r), 0.45)
	if rang >= 3 then Sc.confettis(ss.st, Sc.posCaisse(it.slot), math.floor(parRang(REG.CONFETTIS, rang) / 2), Sc.couleursDe(it.r), 1) end
	if it.r.id == "LIMITED" and not ss.sonJingle then
		Tl.reel(ss, 0.5, function() ss.sonJingle = jouer(ss, "OV5_Jingle_Limited", 1, 0.6) end)
	end
end

---------------------------------------------------------------------------
-- LES MOMENTS
---------------------------------------------------------------------------
-- le couvercle saute (grande ouverture)
function Ev.grandSaut(ss, it)
	local st, r, rang, slot = ss.st, it.r, it.rang, it.slot
	local inst = ss.instant
	it.revele = true
	it.popInstant = inst
	Son.couper(ss.sonCharge, 0.08)
	ss.sonCharge = nil
	local couleurs = Sc.couleursDe(r)
	local re = ss.premiere and REG.PREMIERE.RANG_EFFETS or rang -- (2026-12-23) la première caisse : une plus grosse explosion
	Sc.ouvrir(st, slot, {
		eclats = inst and 8 or parRang(REG.ECLATS, re),
		confettis = inst and 0 or parRang(REG.CONFETTIS, re),
		forceConfettis = 1 + 0.05 * re,
		onde = (not inst and rang >= 2) and parRang(REG.ONDE, re) or nil,
		pilier = (not inst) and rang >= 4,
		couleurs = couleurs,
		rang = (not inst) and re or nil, gros = true, -- (v6 : anneaux, éclats de néon, étoiles)
		trauma = (not inst) and parRang(REG.SECOUSSE_ECRAN, re) or nil,
		flash = (not inst) and (ss.premiere and REG.PREMIERE.FLASH or parRang(REG.FLASH, rang)) or nil,
		etoiles = not inst,
	})
	if ss.premiere and not inst then
		for i, t in ipairs(REG.PREMIERE.VAGUES) do
			Tl.reel(ss, t, function()
				local p = Sc.posCaisse(slot)
				Sc.onde(st, p, couleurs[(i % #couleurs) + 1], 14 + 5 * i, 0.7)
				Sc.confettis(st, p, 34, couleurs, 1.15 + 0.15 * i)
			end)
		end
	end
	Sc.jaillir(st, slot, slot.pres, REG.MONTEE, parRang(REG.TOURS, rang))
	Sc.cadrer(st, "presente", slot, 3.2)
	-- (OUVERTURE v2) lumières « studio » sur l'objet, la caisse vide s'en va en étincelles (plus rien derrière les textes)
	Sc.presenter(st, slot)
	Tl.planifier(ss, ss.t + Sc.GEO.POOF, function()
		if not ss.instant then jouer(ss, "OV5_Pop", 0.8, 0.3) end
	end)
	Sc.assombrir(st, 0)
	Sc.fond(st, Out.lumiere(r), parRang(REG.FOND, re), parRang(REG.RAYONS, re))
	Fx.soleil(st, slot, couleurs, rang)
	st.bloomBonus = parRang(REG.BLOOM, rang)
	if r.degrade then Sc.limited(st, true, r) end
	if ss.n == 1 then
		ss.phase = "resultat"
		ss.tResultat = os.clock()
	else
		ss.grandPlan = true
	end
	UI.cacherIndice(ss, ss.n == 1)
	if inst then return end
	local f = parRang(REG.RALENTI, rang)
	if f < 1 and ss.vitesse <= 1 then ss.ral = { f = f, fin = os.clock() + REG.RALENTI_DUREE } end
	if rang >= 4 then UI.flash(ss, Out.lumiere(r), math.min(0.7, 0.3 + 0.1 * (rang - 4))) end
	if rang >= 3 then Fx.vitesse(ss.effets, S, Out.lumiere(r), math.min(0.9, 0.35 + 0.1 * (rang - 2))) end
	-- sons : l'éclat, la révélation (sa montée a pu commencer avant), l'envol, les scintillements
	jouer(ss, "OV5_Eclat_" .. parRang(REG.SON_ECLAT, rang), 1, 0.6)
	local nomRev = Tl.sonRevele(r)
	local av = REG.AVANCE_REVELE[nomRev]
	if av then
		if not it.hRevele then it.hRevele = jouer(ss, nomRev, 1, parRang(REG.VOL_REVELE, rang)) end
		Son.avancer(it.hRevele, av)
	else
		it.hRevele = jouer(ss, nomRev, 1, parRang(REG.VOL_REVELE, rang))
	end
	Tl.reel(ss, 0.04, function() jouer(ss, "OV5_Envol", 1, 0.55) end)
	if rang >= 3 then Tl.reel(ss, 0.3, function() jouer(ss, "OV5_Scintille", 1, 0.5) end) end
	if r.id == "LIMITED" then Ev.limited(ss, it) end
end

-- LIMITED : carillons (étoiles rouge / or / vert), le tampon sur la grosse cloche, puis le jingle (temps réel)
function Ev.limited(ss, it)
	local st = ss.st
	local d = it.r.degrade or { OR }
	local function ou()
		local obj = it.slot.obj
		return (obj and obj.pos) or it.slot.pres
	end
	for i, t in ipairs(REG.CARILLONS) do
		Tl.reel(ss, t, function()
			local p = ou() + Vector3.new((math.random() - 0.5) * 5, (math.random() - 0.5) * 2.6, 0.6)
			Sc.etoile(st, p, d[(i % #d) + 1], 2.8, 0.55)
			if not ss.instant then Sc.confettis(st, Sc.posCaisse(it.slot), 6, d, 0.8) end
		end)
	end
	Tl.reel(ss, REG.CLOCHE, function()
		UI.tampon(ss, it)
		if ss.instant then return end
		Sc.flash(st, OR, 0.7)
		Sc.secousseEcran(st, 0.4)
		Sc.onde(st, ou(), OR, 18, 0.65)
		Sc.confettis(st, Sc.posCaisse(it.slot), 40, d, 1.25)
	end)
	Tl.reel(ss, REG.JINGLE, function() ss.sonJingle = jouer(ss, "OV5_Jingle_Limited", 1, 0.6) end)
end

-- une petite ouverture d'OPEN ALL
function Ev.petitSaut(ss, it, k)
	local st, r, slot, rang = ss.st, it.r, it.slot, it.rang
	local inst = ss.instant
	it.revele = true
	Sc.ouvrir(st, slot, {
		eclats = inst and 4 or (8 + 3 * rang),
		confettis = (not inst and rang >= 3) and 6 + 3 * (rang - 2) or 0,
		rang = (not inst) and rang or nil,
		onde = (not inst and rang >= 3) and 7 or nil,
		couleurs = Sc.couleursDe(r),
		trauma = (not inst) and (0.08 + 0.03 * rang) or nil,
		flash = (not inst) and (0.1 + 0.05 * rang) or nil,
		etoiles = false,
	})
	Sc.jaillir(st, slot, slot.survol, REG.MONTEE_LOT, 1.5)
	UI.tag(ss, it)
	if inst then return end
	jouer(ss, "OV5_Pop", 1 + 0.065 * (k - 1), 0.6)
	if rang >= 4 then jouer(ss, Tl.sonRevele(r), 1, 0.4) end
end

-- le récapitulatif d'OPEN ALL : les caisses s'effacent, les objets se rangent, une carte par objet, le TOTAL
function Ev.recap(ss)
	if ss.recapFait or ss.fini then return end
	ss.recapFait = true
	ss.phase = "resultat"
	ss.tResultat = os.clock()
	local st = ss.st
	UI.cacherIndice(ss, true)
	UI.cacherBloc(ss)
	local best = ss.items[ss.n]
	Sc.fond(st, Out.lumiere(best.r), math.min(0.7, parRang(REG.FOND, best.rang)), (best.rang >= 4) and 0.5 or 0)
	st.bloomBonus = 0.12
	st.focus = nil
	Fx.soleil(st, nil)
	Sc.presenter(st, nil) -- (v2) les objets rangés, éclairés comme en vitrine
	for k, it in ipairs(ss.items) do
		if it.tag then
			it.tag:Destroy()
			it.tag = nil
		end
		Tl.planifier(ss, ss.t + 0.05 * (k - 1), function() Sc.poof(st, it.slot) end)
		Sc.deplacer(st, it.slot, it.slot.recap, 0.5)
	end
	Sc.cadrer(st, "recap", nil, 2.4)
	jouer(ss, "OV5_Recap", 1, 0.6)
	for k, it in ipairs(ss.items) do
		Tl.planifier(ss, ss.t + 0.15 + 0.09 * (k - 1), function()
			UI.carte(ss, it, it == best and best.rang >= 4)
			jouer(ss, "Recap_Carte", 0.95 + 0.05 * k, 0.55)
		end)
	end
	Tl.planifier(ss, ss.t + 0.25 + 0.09 * ss.n, function() UI.total(ss) end)
	Tl.planifier(ss, ss.t + 0.35 + 0.09 * ss.n, function() UI.montrerBoutons(ss) end)
end

---------------------------------------------------------------------------
-- L'INTERFACE 2D (légère, par-dessus la scène)
---------------------------------------------------------------------------
function UI.construire(ss)
	local gui = G.racine()
	G.majEchelle()
	local ui = S.cadre(gui, { Name = "Ouverture", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 1 })
	ss.ui = ui
	-- voile : assombrit le bas (textes lisibles) et un peu le haut
	local voile = S.cadre(ui, { Name = "Voile", Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, ZIndex = 1 })
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = Out.nsq(0, 0.5, 0.2, 1, 0.5, 1, 0.8, 0.5, 1, 0.3)
	g.Parent = voile
	-- toute la surface : toucher = passer
	local zone = Instance.new("TextButton")
	zone.Name = "Zone"
	zone.Text = ""
	zone.AutoButtonColor = false
	zone.BackgroundTransparency = 1
	zone.BorderSizePixel = 0
	zone.Size = UDim2.fromScale(1, 1)
	zone.ZIndex = 2
	zone:SetAttribute("PasDeSon", true)
	zone:SetAttribute("SansSon", true)
	zone.Parent = ui
	ss.zone = zone
	ss.effets = S.cadre(ui, { Name = "Effets", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 3 })
	ss.cartes = S.cadre(ui, { Name = "Cartes", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 4 })
	-- en haut : le nom de la caisse (+ « x5 »)
	local c = ss.caisse
	local haut = S.cadre(ui, { Name = "Haut", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -80), Size = UDim2.fromOffset(0, 48),
		AutomaticSize = AX, BackgroundTransparency = 1, ZIndex = 6 })
	U.liste(haut, 12, true)
	U.txt(haut, { Size = UDim2.fromOffset(0, 48), AutomaticSize = AX, Text = c and c.nom or "CRATE", TextSize = 34,
		TextColor3 = (c and c.couleur or BLANC):Lerp(BLANC, 0.35), LayoutOrder = 1 }, 2.5)
	if ss.n > 1 then
		local px = S.cadre(haut, { Size = UDim2.fromOffset(0, 40), AutomaticSize = AX, BackgroundColor3 = OR, LayoutOrder = 2 })
		S.arrondi(px, 20)
		S.contour(px, 2.5, ENCRE, 0)
		S.marge(px, 0, 14, 0, 14)
		U.txt(px, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = "x" .. ss.n, TextSize = 28, TextColor3 = BLANC }, 2.5)
	end
	ss.haut = haut
	-- la luck (« LUCK x2 ACTIVE  71:59:12 » ou PERMANENT), sous le nom
	ss.luck = Out.bandeauLuck(ui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 68), ZIndex = 6 }, 32)
	if not ss.premiere then ss.luck.maj(Et) end -- (la première caisse ne dépend pas de la luck : on ne le laisse pas croire)
	-- les pièces (en haut à droite, sous la barre de Roblox) : ce qui va tomber de CETTE ouverture n'y est pas encore
	local pieces = S.cadre(ui, { Name = "Pieces", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, G.yHaut or 64),
		Size = UDim2.fromOffset(0, 42), AutomaticSize = AX, BackgroundColor3 = FOND, BackgroundTransparency = 0.08, ZIndex = 6 })
	S.arrondi(pieces, 21)
	S.contour(pieces, 2, ENCRE, 0)
	S.marge(pieces, 0, 16, 0, 6)
	U.liste(pieces, 6, true)
	S.icPiece(pieces, 30, { LayoutOrder = 1 })
	ss.piecesTexte = U.txt(pieces, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = "", TextSize = 22, TextColor3 = PIECE, LayoutOrder = 2 }, 2)
	ss.piecesCadre = pieces
	UI.majPieces(ss)
	-- « TAP TO SKIP »
	ss.indice = U.txt(ui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, 0, 0, 26),
		Text = S.tactile() and "TAP TO SKIP" or "CLICK TO SKIP", TextSize = 18, TextColor3 = GRIS, TextTransparency = 1, ZIndex = 7 }, 1.5)
	ss.indiceTrait = ss.indice:FindFirstChildOfClass("UIStroke")
	if ss.indiceTrait then ss.indiceTrait.Transparency = 1 end
	-- flash plein écran (le moment fort)
	ss.flash = S.cadre(ui, { Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 9 })
end

function UI.montrerHaut(ss)
	if ss.fini or not ss.haut then return end
	S.tween(ss.haut, 0.35, { Position = UDim2.new(0.5, 0, 0, 14) }, Enum.EasingStyle.Back)
end

-- le compteur de pièces : Et.pieces() moins ce que CETTE ouverture n'a pas encore montré (pas de surprise gâchée)
function UI.majPieces(ss, saut)
	if not ss.piecesTexte then return end
	local n = math.max(0, Et.pieces() - (ss.piecesRestantes or 0))
	ss.piecesTexte.Text = C.formater(n)
	if saut and ss.piecesCadre then U.pop(ss.piecesCadre, 1.25, 0.25) end
end

function UI.flash(ss, couleur, force)
	if not ss.flash or force <= 0 then return end
	ss.flash.BackgroundColor3 = couleur:Lerp(BLANC, 0.5)
	ss.flash.BackgroundTransparency = 1 - force
	S.tween(ss.flash, 0.4, { BackgroundTransparency = 1 })
end

function UI.cacherIndice(ss, oui)
	ss.indiceCache = oui
end

-- n pièces filent de l'objet vers le compteur ; à l'arrivée, le compteur prend « montant »
function UI.volPieces(ss, it, n, montant)
	local ui = ss.ui
	local depart = Sc.projeter(ss.st, (it.slot.obj and it.slot.obj.pos) or it.slot.pres) or Vector2.new(0.5, 0.4)
	local cadre = ss.piecesCadre
	local arrivee = Vector2.new(0.92, 0.08)
	if cadre and ui.AbsoluteSize.X > 2 then
		local c = cadre.AbsolutePosition + cadre.AbsoluteSize / 2 - ui.AbsolutePosition
		arrivee = Vector2.new(c.X / ui.AbsoluteSize.X, c.Y / ui.AbsoluteSize.Y)
	end
	if ss.instant then
		ss.piecesRestantes = math.max(0, (ss.piecesRestantes or 0) - montant)
		UI.majPieces(ss, false)
		return
	end
	for i = 1, n do
		task.delay(i * 0.035, function()
			if ss.fini then return end
			local p = S.icPiece(ss.effets, 26, { AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.new(depart.X, math.random(-60, 60), depart.Y, math.random(-40, 40)) })
			S.tween(p, 0.6, { Position = UDim2.fromScale(arrivee.X, arrivee.Y) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			task.delay(0.62, function()
				p:Destroy()
				if i == n and not ss.fini then
					ss.piecesRestantes = math.max(0, (ss.piecesRestantes or 0) - montant)
					UI.majPieces(ss, true)
					jouer(ss, "Lot_Pieces", 1.1, 0.35)
				end
			end)
		end)
	end
end

-- le bloc des textes du résultat (rareté, nom, ligne du dessous), sous l'objet
function UI.bloc(ss)
	if ss.bloc then return ss.bloc end
	-- (v2) juste sous la zone de l'objet (la caméra l'y tient entier) ; téléphone en paysage : à droite de l'objet
	local mp = Sc.miseEnPage()
	local b = S.cadre(ss.ui, { Name = "Resultat", AnchorPoint = mp.cote and Vector2.new(0.5, 0.5) or Vector2.new(0.5, 0),
		Position = mp.cote and UDim2.fromScale(mp.texteX, mp.texteY) or UDim2.fromScale(0.5, mp.bas + 0.03),
		Size = mp.cote and UDim2.fromScale(mp.texteL, 0) or UDim2.new(1, -40, 0, 0),
		AutomaticSize = AY, BackgroundTransparency = 1, ZIndex = 5 })
	S.liste(b, 6, false, Enum.HorizontalAlignment.Center)
	ss.bloc = b
	return b
end

function UI.cacherBloc(ss)
	if ss.bloc then ss.bloc:Destroy() end
	ss.bloc, ss.sous, ss.tampon, ss.seul100 = nil, nil, nil, nil
end

-- la rareté tombe avec un « pop », puis le nom, puis NEW! / DUPLICATE / ce que fait le lot
function UI.textes(ss, it)
	if it.textesFaits or ss.fini then return end
	it.textesFaits = true
	local r, inst = it.r, ss.instant
	local b = UI.bloc(ss)
	local tete
	if ss.premiere then
		-- (2026-12-23) on fête ce qui est vrai : la rareté sortie, dans sa toute première caisse
		tete = U.txt(b, { Size = UDim2.new(1, 0, 0, 38), Text = string.upper(r.nom) .. "! IN YOUR VERY FIRST CRATE!", TextScaled = true, TextSize = 32,
			TextColor3 = Out.lumiere(r):Lerp(BLANC, 0.25), LayoutOrder = 1 }, 3)
		local lt = Instance.new("UITextSizeConstraint")
		lt.MaxTextSize = S.tactile() and 28 or 32
		lt.Parent = tete
	elseif r.id == "LIMITED" then
		tete = U.txt(b, { Size = UDim2.fromOffset(0, 36), AutomaticSize = AX, Text = "LIMITED EDITION", TextSize = 30, TextColor3 = OR, LayoutOrder = 1 }, 2.5)
	else
		tete = U.rarete(b, r, { LayoutOrder = 1 }, S.tactile() and 24 or 28)
	end
	local grand = S.tactile() and 48 or 66
	local nom = U.txt(b, { Size = UDim2.new(1, 0, 0, grand + 6), Text = it.nom or "?", TextSize = grand, TextScaled = true, LayoutOrder = 2 }, 3)
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = grand
	lim.Parent = nom
	if r.degrade then
		S.peindreRarete(nom, r.id, "TextColor3")
	elseif (r.rang or 1) >= 2 then
		nom.TextColor3 = Out.lumiere(r):Lerp(BLANC, 0.4)
	end
	local sous = S.cadre(b, { Name = "Sous", Size = UDim2.fromOffset(0, 40), AutomaticSize = AX, BackgroundTransparency = 1, LayoutOrder = 3, Visible = false })
	U.liste(sous, 10, true)
	ss.sous = sous
	if r.id == "LIMITED" then UI.creerTampon(ss, it, b) end
	if inst then
		UI.remplirSous(ss, it)
		if r.id == "LIMITED" and it.popInstant then UI.tampon(ss, it) end
		return
	end
	U.pop(tete, 1.8, 0.32)
	jouer(ss, "Texte_Pop", 1, 0.6)
	nom.Visible = false
	Tl.planifier(ss, ss.t + 0.13, function()
		if ss.fini or not nom.Parent then return end
		nom.Visible = true
		if not ss.instant then
			U.pop(nom, 0.4, 0.4)
			if (r.rang or 1) >= 4 and not r.degrade then Fx.reflet(nom, S) end
			jouer(ss, "Texte_Pop", 1.12, 0.6)
		end
		UI.remplirSous(ss, it)
		-- (LIMITED sorti en filant : pas de grosse cloche, le tampon vient avec les textes)
		if r.id == "LIMITED" and it.popInstant then UI.tampon(ss, it) end
	end)
end

function UI.remplirSous(ss, it)
	local sous = ss.sous
	if not sous or it.sousFait then return end
	it.sousFait = true
	local lot = it.lot
	if lot and lot.t ~= "?" then
		local texte = Lots.statut(lot)
		if lot.t == "pieces" then
			S.icPiece(sous, 30, { LayoutOrder = 1 })
			U.pilule(sous, texte, OR_FONCE, 2, 20)
			jouer(ss, "Lot_Pieces", 1, 0.55)
			UI.volPieces(ss, it, 14, math.floor(tonumber(lot.n) or 0))
		elseif lot.t == "xp" then
			U.pilule(sous, texte, Color3.fromRGB(24, 140, 196), 1, 20)
			jouer(ss, "Lot_XP", 1, 0.55)
		elseif lot.t == "caisse" then
			U.pilule(sous, texte, VERT, 1, 20)
			jouer(ss, "Lot_Caisse", 1, 0.55)
		end
	elseif it.res.doublon and it.res.garde then
		-- (2026-12-19, DOUBLONS ET ÉCHANGES) doublon GARDÉ (à échanger ou à vendre dans l'inventaire) : « DUPLICATE  x2 »
		U.pilule(sous, "DUPLICATE", CARTE, 1, 20)
		U.pilule(sous, "x" .. math.max(2, math.floor(tonumber(it.res.n) or 2)), Color3.fromRGB(46, 120, 200), 2, 20)
		jouer(ss, "Doublon", 1, 0.6)
	elseif it.res.doublon then
		local n = math.floor(tonumber(it.res.pieces) or 0)
		U.pilule(sous, "DUPLICATE", CARTE, 1, 20)
		S.icPiece(sous, 30, { LayoutOrder = 2 })
		local montant = U.txt(sous, { Size = UDim2.fromOffset(0, 42), AutomaticSize = AX, Text = "+" .. C.formater(n) .. " COINS", TextSize = 30,
			TextColor3 = PIECE, LayoutOrder = 3 }, 2.5)
		jouer(ss, "Doublon", 1, 0.6)
		UI.volPieces(ss, it, 12, n)
		if not ss.instant and n > 0 then
			-- le montant qui défile
			task.spawn(function()
				local t0 = os.clock()
				while not ss.fini and montant.Parent do
					local k = math.min(1, (os.clock() - t0) / 0.6)
					montant.Text = "+" .. C.formater(math.floor(n * k)) .. " COINS"
					if k >= 1 then break end
					task.wait()
				end
			end)
		end
	elseif it.r.id ~= "LIMITED" then
		U.pilule(sous, "NEW!", VERT, 1, 20)
		if it.objet and it.objet.bundle then U.pilule(sous, "BUNDLE: SHERIFF + KNIFE", OR_FONCE, 2, 18) end
		-- (2027-01-01, mission BUNDLES) une moitié de bundle : « LAST TRAIN BUNDLE » « 1/2 », ou « BUNDLE COMPLETE! » s'il avait déjà l'autre
		-- (les deux moitiés dans le même OPEN 5 : la première à sortir ne dévoile pas la deuxième)
		local paire = it.objet and C.paireDe(C.baseDe(it.objet.id) or it.objet.id)
		local aVoir = false
		for _, x in ipairs(ss.items) do
			aVoir = aVoir or (paire ~= nil and x.objet ~= nil and x.objet.id == paire and not x.res.doublon and not x.revele)
		end
		if paire and Et.possede(paire) and not aVoir then
			U.pilule(sous, "BUNDLE COMPLETE!", OR_FONCE, 2, 18)
		elseif paire and Et.installe(paire) then
			U.pilule(sous, string.upper(it.objet.nom) .. " BUNDLE", OR_FONCE, 2, 18)
			U.pilule(sous, "1/2", OR_FONCE, 3, 18)
		end
		-- (2026-12-23) ce skin reste sur ce compte : dit tout de suite, sans mauvaise surprise dans un échange
		if it.res.lie then U.pilule(sous, "A GIFT: IT CAN'T BE TRADED OR SOLD", CARTE, 4, 16) end
	else
		return
	end
	sous.Visible = true
	if not ss.instant then U.pop(sous, 0.3, 0.35) end
end

-- LIMITED : le tampon « WINTER 2026  #37 » (caché jusqu'à la grosse cloche) et « Only 100 in the whole game! »
function UI.creerTampon(ss, it, b)
	local numero = tonumber(it.res.numero)
	local texte = numero and C.texteExemplaire(numero) or ((C.NOEL and C.NOEL.MARQUE) or "WINTER 2026")
	local t = S.cadre(b, { Name = "Tampon", Size = UDim2.fromOffset(0, 50), AutomaticSize = AX, BackgroundColor3 = Color3.fromRGB(44, 16, 24),
		BackgroundTransparency = 0.05, LayoutOrder = 4, Visible = false })
	S.arrondi(t, 12)
	local tr = S.contour(t, 3, BLANC, 0)
	local d = it.r.degrade
	if d then
		local g = Instance.new("UIGradient")
		local pts = {}
		for i, couleur in ipairs(d) do table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #d - 1), couleur)) end
		g.Color = ColorSequence.new(pts)
		g.Parent = tr
	end
	S.marge(t, 0, 20, 0, 20)
	U.txt(t, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = texte, TextSize = 30, TextColor3 = OR }, 2.5)
	ss.tampon = t
	ss.seul100 = U.txt(b, { Size = UDim2.fromOffset(0, 24), AutomaticSize = AX, Text = "Only 100 in the whole game!", TextSize = 18, TextColor3 = GRIS,
		LayoutOrder = 5, Visible = false }, 1.5)
end

function UI.tampon(ss, it)
	if ss.fini then return end
	if not it.textesFaits then
		local avant = ss.instant
		ss.instant = true
		UI.textes(ss, it)
		ss.instant = avant
	end
	local t = ss.tampon
	if not t or t.Visible then return end
	t.Visible = true
	if ss.seul100 then ss.seul100.Visible = true end
	if ss.instant then return end
	U.pop(t, 2.4, 0.3)
	t.Rotation = -8
	S.tween(t, 0.3, { Rotation = 0 }, Enum.EasingStyle.Back)
end

-- OPEN ALL : petite pastille de la rareté au-dessus de chaque objet sorti
function UI.tag(ss, it)
	if it.tag or ss.fini then return end
	local f = U.rarete(ss.cartes, it.r, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, -1), ZIndex = 4 }, 15)
	it.tag = f
	if not ss.instant then U.pop(f, 0.3, 0.3) end
end

-- OPEN ALL : la carte d'un objet du récapitulatif (rareté, nom, NEW! / +pièces / lot, numéro, EQUIP, BEST!)
function UI.carte(ss, it, meilleur)
	if it.carte or ss.fini then return end
	local r, o = it.r, it.objet
	local porte = S.cadre(ss.cartes, { Name = "Carte", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 2), Size = UDim2.fromOffset(200, 0),
		AutomaticSize = AY, BackgroundTransparency = 1, ZIndex = 4 })
	local carte = S.cadre(porte, { Size = UDim2.new(1, 0, 0, 0), AutomaticSize = AY, BackgroundColor3 = FOND, BackgroundTransparency = 0.06, ZIndex = 4 })
	S.arrondi(carte, 16)
	local tr = S.contour(carte, meilleur and 4 or 2.5, r.degrade and BLANC or Out.lumiere(r), 0)
	if r.degrade then
		local g = Instance.new("UIGradient")
		local pts = {}
		for i, couleur in ipairs(r.degrade) do table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #r.degrade - 1), couleur)) end
		g.Color = ColorSequence.new(pts)
		g.Parent = tr
	end
	S.marge(carte, 12, 8, 10, 8)
	S.liste(carte, 5, false, Enum.HorizontalAlignment.Center)
	local bande = S.cadre(carte, { Size = UDim2.new(1, -8, 0, 6), LayoutOrder = 0 })
	S.arrondi(bande, 3)
	S.peindreRarete(bande, r.id)
	local nom = U.txt(carte, { Size = UDim2.new(1, 0, 0, 26), Text = it.nom or "?", TextSize = 22, TextScaled = true, LayoutOrder = 1 }, 2)
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 22
	lim.Parent = nom
	if r.degrade then
		S.peindreRarete(nom, r.id, "TextColor3")
	elseif (r.rang or 1) >= 3 then
		nom.TextColor3 = Out.lumiere(r):Lerp(BLANC, 0.45)
	end
	U.rarete(carte, r, { LayoutOrder = 2 }, 14)
	if it.lot and it.lot.t ~= "?" then
		local texte, couleur = Lots.statut(it.lot)
		local st = U.txt(carte, { Size = UDim2.new(1, 0, 0, 20), Text = texte, TextScaled = true, TextColor3 = couleur, LayoutOrder = 3 }, 1.5)
		local l2 = Instance.new("UITextSizeConstraint")
		l2.MaxTextSize = 16
		l2.Parent = st
	elseif it.res.doublon and it.res.garde then
		-- (2026-12-19) doublon gardé : « DUPLICATE x2 » (pas de pièces)
		U.pilule(carte, "DUPLICATE x" .. math.max(2, math.floor(tonumber(it.res.n) or 2)), CARTE, 3, 15)
	elseif it.res.doublon then
		local ligne = S.cadre(carte, { Size = UDim2.new(1, 0, 0, 24), BackgroundTransparency = 1, LayoutOrder = 3 })
		U.liste(ligne, 4, true, Enum.HorizontalAlignment.Center)
		S.icPiece(ligne, 20, { LayoutOrder = 1 })
		U.txt(ligne, { Size = UDim2.fromOffset(0, 24), AutomaticSize = AX, LayoutOrder = 2, Text = "+" .. C.formater(math.floor(tonumber(it.res.pieces) or 0)) .. " COINS",
			TextSize = 18, TextColor3 = PIECE }, 1.5)
	elseif r.id ~= "LIMITED" then
		U.pilule(carte, "NEW!", VERT, 3, 15)
	end
	if tonumber(it.res.numero) then
		U.txt(carte, { Size = UDim2.new(1, 0, 0, 20), Text = C.texteNumero(it.res.numero), TextSize = 18, TextColor3 = OR,
			LayoutOrder = 4 }, 1.5)
	end
	if o and not Bt.estEquipe(o) then
		it.bEquip = U.bouton("Vert", carte, Bt.lesDeux(o) and "EQUIP BOTH" or "EQUIP", { Size = UDim2.new(1, -6, 0, hauteurBouton(38)), TextSize = 17, LayoutOrder = 5 })
		it.bEquip.Activated:Connect(function() Bt.equiperLot(ss, it) end)
	end
	if meilleur then
		local ruban = S.cadre(porte, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, -2), Size = UDim2.fromOffset(0, 26),
			AutomaticSize = AX, BackgroundColor3 = OR, ZIndex = 6 })
		S.arrondi(ruban, 13)
		S.contour(ruban, 2, ENCRE, 0)
		S.marge(ruban, 0, 10, 0, 10)
		U.txt(ruban, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = "BEST!", TextSize = 17, TextColor3 = BLANC }, 2)
	end
	it.carte = porte
	U.pop(porte, 0.3, 0.3)
	UI.placerCartes(ss)
end

-- OPEN ALL : le TOTAL gagné en haut (pièces, XP, caisses ; sans mots : rien à traduire)
function UI.pastilleTotal(parent, ordre, icone, texte, couleur)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 42), AutomaticSize = AX, BackgroundColor3 = FOND, BackgroundTransparency = 0.08, LayoutOrder = ordre })
	S.arrondi(f, 21)
	S.contour(f, 2.5, ENCRE, 0)
	S.marge(f, 0, 14, 0, 8)
	U.liste(f, 6, true)
	local ok, ic = pcall(Lots.icone, f, icone, 34, f.ZIndex)
	if ok and ic and ic.cadre then
		ic.cadre.AnchorPoint = Vector2.new(0, 0)
		ic.cadre.LayoutOrder = 1
	end
	U.txt(f, { Size = UDim2.fromOffset(0, 42), AutomaticSize = AX, Text = texte, TextSize = 24, TextColor3 = couleur, LayoutOrder = 2 }, 2)
	return f
end

function UI.total(ss)
	if ss.fini or ss.totalFait then return end
	ss.totalFait = true
	-- ce que le récapitulatif montre est maintenant compté
	ss.piecesRestantes = 0
	UI.majPieces(ss, true)
	local tot = { pieces = 0, xp = 0, caisses = 0 }
	for _, it in ipairs(ss.items) do
		local r = it.lot
		if r and r.t ~= "?" then
			local n = math.floor(tonumber(r.n) or 0)
			if r.t == "pieces" then
				tot.pieces += n
			elseif r.t == "xp" then
				tot.xp += n
			elseif r.t == "caisse" then
				tot.caisses += math.max(1, n)
				tot.idCaisse = tot.idCaisse or r.id
			end
		elseif it.res.doublon then
			tot.pieces += math.floor(tonumber(it.res.pieces) or 0)
		end
	end
	if tot.pieces + tot.xp + tot.caisses <= 0 then return end
	local y = (ss.luck and ss.luck.cadre.Visible) and 132 or 94
	local rangee = S.cadre(ss.ui, { Name = "Total", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, y), Size = UDim2.fromOffset(0, 44),
		AutomaticSize = AX, BackgroundTransparency = 1, ZIndex = 6 })
	U.liste(rangee, 10, true)
	if tot.pieces > 0 then UI.pastilleTotal(rangee, 1, { t = "pieces", n = tot.pieces }, "+" .. C.formater(tot.pieces), PIECE) end
	if tot.xp > 0 then UI.pastilleTotal(rangee, 2, { t = "xp", n = tot.xp }, "+" .. C.formater(tot.xp) .. " XP", Out.CYAN) end
	if tot.caisses > 0 then UI.pastilleTotal(rangee, 3, { t = "caisse", id = tot.idCaisse, n = tot.caisses }, "x" .. tot.caisses, VERT) end
	if ss.instant then return end
	U.pop(rangee, 0.4, 0.3)
	if tot.pieces > 0 then
		jouer(ss, "Lot_Pieces", 1, 0.5)
	elseif tot.xp > 0 then
		jouer(ss, "Lot_XP", 1, 0.5)
	else
		jouer(ss, "Lot_Caisse", 1, 0.5)
	end
end

-- les cartes du récapitulatif suivent leur objet (la caméra glisse) ; largeur selon l'écart entre deux objets
function UI.placerCartes(ss)
	local cam = workspace.CurrentCamera
	if not cam then return end
	local ech = (G.echelle and G.echelle.Scale) or 1
	local largeurV = cam.ViewportSize.X / ech
	local xs = {}
	for k, it in ipairs(ss.items) do
		local obj = it.slot.obj
		local p = Sc.projeter(ss.st, (obj and obj.pos) or it.slot.recap)
		xs[k] = p and p.X or ((k - 0.5) / ss.n)
	end
	local ecart = (ss.n >= 2) and math.abs(xs[2] - xs[1]) or 0.3
	local w = math.clamp(ecart * largeurV * 0.92, 120, 230)
	local y = S.tactile() and 0.46 or 0.5
	for k, it in ipairs(ss.items) do
		if it.carte then
			it.carte.Position = UDim2.fromScale(xs[k], y)
			it.carte.Size = UDim2.fromOffset(w, 0)
		end
	end
end

-- chaque image : pastilles et cartes qui suivent leur objet, l'indice qui clignote, la luck (chaque seconde)
function UI.image(ss, dt)
	local cartes = false
	for _, it in ipairs(ss.items) do
		if it.tag then
			local obj = it.slot.obj
			local p = Sc.projeter(ss.st, ((obj and obj.pos) or it.slot.survol) + Vector3.new(0, 1.3, 0))
			if p then it.tag.Position = UDim2.fromScale(p.X, p.Y) end
			-- (v6) pendant le gros plan sur la dernière caisse, les autres sortent de l'écran : leurs pastilles s'empilaient dans le coin
			it.tag.Visible = p ~= nil and not ss.grandPlan and p.X > 0.08 and p.X < 0.92 and p.Y > 0.1
		end
		if it.carte then cartes = true end
	end
	if cartes then UI.placerCartes(ss) end
	local tr = 1
	local t = os.clock() - ss.t0
	if not ss.indiceCache and t >= 0.6 then tr = 0.35 + 0.3 * math.sin(t * 4) end
	ss.indice.TextTransparency = tr
	if ss.indiceTrait then ss.indiceTrait.Transparency = tr end
	ss.tLuck -= dt
	if ss.tLuck <= 0 then
		ss.tLuck = 1
		if not ss.premiere then ss.luck.maj(Et) end
	end
end

function UI.montrerBoutons(ss)
	if ss.fini or ss.boutonsVisibles then return end
	ss.boutonsVisibles = true
	ss.tBoutons = os.clock()
	ss.phase = "boutons"
	UI.cacherIndice(ss, true)
	Bt.creer(ss)
	Bt.maj(ss)
	ss.barre.Visible = true
	ss.barre.Position = UDim2.new(0.5, 0, 0.915, 30)
	S.tween(ss.barre, 0.3, { Position = UDim2.fromScale(0.5, 0.915) }, Enum.EasingStyle.Back)
end

-- petit message en bas (le message du lobby est caché pendant l'ouverture)
function UI.toast(ss, texte, ok)
	if not ss or ss.fini or not ss.ui then
		pcall(P.toast, texte, ok)
		return
	end
	if ss.toast then ss.toast:Destroy() end
	local f = S.cadre(ss.ui, { Name = "Toast", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0.915, -(hauteurBouton() / 2 + 18)),
		Size = UDim2.fromOffset(0, 44), AutomaticSize = AX, BackgroundColor3 = FOND, BackgroundTransparency = 0.04, ZIndex = 9 })
	S.arrondi(f, 22)
	S.contour(f, 2, ok and VERT or ROUGE, 0)
	S.marge(f, 0, 18, 0, 18)
	U.txt(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = texte or "", TextSize = 20, TextColor3 = ok and BLANC or Color3.fromRGB(255, 150, 155) }, 2)
	ss.toast = f
	if not ok then Son.jouer("Refus") end
	task.delay(2.2, function()
		if ss.toast == f then
			f:Destroy()
			ss.toast = nil
		end
	end)
end

---------------------------------------------------------------------------
-- LES BOUTONS : EQUIP (EQUIP BOTH, OPEN IT) / VIEW / OPEN ANOTHER (+ ODDS) / CLOSE ; OPEN ALL : OPEN ALL (n) / CLOSE
---------------------------------------------------------------------------
-- peut-on rouvrir la même caisse ? "gratuite" (il en a une), "pieces" (assez de pièces), ou nil
function Bt.modeEncore(caisseId)
	local c = C.CAISSE[caisseId or ""]
	if not c then return nil end
	if Et.caisses(c.id) > 0 then return "gratuite" end
	if c.gagnable or tonumber(c.prix) == nil then return nil end
	if Et.restreint() or Et.etat.p == nil then return nil end
	if c.evenement == "noel" and not Et.noelActif() then return nil end
	if Et.pieces() >= c.prix then return "pieces" end
	return nil
end

-- (v6, 2026-12-30) plusieurs d'un coup : "gratuite", n (il en a au moins 2) ; "pieces", 5 (il a de quoi en payer 5) ; ou nil
function Bt.modeCinq(caisseId)
	local c = C.CAISSE[caisseId or ""]
	if not c then return nil end
	local nb = Et.caisses(c.id)
	if nb >= 2 then return "gratuite", math.min(nb, 5) end
	if nb == 0 and Bt.modeEncore(c.id) == "pieces" and Et.pieces() >= c.prix * 5 then return "pieces", 5 end
	return nil
end

-- (v6) un bouton d'ouverture, dans une case de taille fixe (il peut respirer sans pousser ses voisins), son prix en
-- pièces posé sur le bord du haut. Bt.regler(e, visible, texte, prix ou nil, largeur, gris)
function Bt.boutonPrix(parent, genre, largeur, h, ordre)
	local hote = S.cadre(parent, { Name = "Case", Size = UDim2.fromOffset(largeur, h), BackgroundTransparency = 1, LayoutOrder = ordre })
	local b = U.bouton(genre, hote, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
		TextSize = 22, TextScaled = true })
	local lt = Instance.new("UITextSizeConstraint")
	lt.MaxTextSize = 24
	lt.Parent = b
	S.marge(b, 6, 12, 8, 12)
	local pil = S.cadre(hote, { Name = "Prix", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, -9), Size = UDim2.fromOffset(0, 28),
		AutomaticSize = AX, BackgroundColor3 = FOND, ZIndex = 3 })
	S.arrondi(pil, 14)
	S.contour(pil, 2, ENCRE, 0)
	S.marge(pil, 0, 10, 0, 4)
	U.liste(pil, 4, true)
	S.icPiece(pil, 20, { LayoutOrder = 1, ZIndex = 3 })
	local prix = U.txt(pil, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = AX, Text = "", TextSize = 18, TextColor3 = PIECE, LayoutOrder = 2, ZIndex = 3 }, 1.5)
	return { hote = hote, b = b, pil = pil, prix = prix, h = h }
end

function Bt.regler(e, visible, texte, prix, largeur, gris)
	e.hote.Visible = visible
	if not visible then return end
	e.hote.Size = UDim2.fromOffset(largeur, e.h)
	e.pil.Visible = prix ~= nil
	if prix then e.prix.Text = C.formater(prix) end
	U.griser(e.b, gris, texte)
end

-- (v6) un toucher de trop pour passer l'animation ne dépense rien : les boutons payants attendent un instant, et un doigt
-- qui martèle fait repartir l'attente (il faut un vrai clic, posé)
function Bt.tropTot(ss)
	if os.clock() - (ss.tBoutons or 0) >= REG.GARDE_BOUTONS then return false end
	ss.tBoutons = os.clock()
	return true
end

-- (2027-01-01, mission BUNDLES) ce que EQUIP équipe : { { genre, id }, ... }. Le HOLLYQUILL : ses deux armes. Une moitié de bundle :
-- l'autre aussi, si elle est à lui et pas encore dans sa main
function Bt.armes(o)
	local genre = o.type == "couteau" and "couteau" or "sheriff"
	local l = { { genre, o.id } }
	if o.bundle then
		table.insert(l, { "couteau", o.id })
	else
		local autre = C.paireDe(o.id, Et.equipable)
		if autre and Et.installe(autre) and Et.equipable(autre) then table.insert(l, { genre == "couteau" and "sheriff" or "couteau", autre }) end
	end
	return l
end
function Bt.enMain(a) return (a[1] == "couteau" and Et.etat.eqK or Et.etat.eqS) == a[2] end
function Bt.estEquipe(o)
	if not o then return false end
	for _, a in ipairs(Bt.armes(o)) do
		if not Bt.enMain(a) then return false end
	end
	return true
end
-- le bouton dit-il « EQUIP BOTH » ?
function Bt.lesDeux(o)
	if not o then return false end
	local l = Bt.armes(o)
	return l[2] ~= nil and (o.bundle == true or not Bt.enMain(l[2]))
end

function Bt.vitrine()
	local V = ctx.modules.Vitrine
	return (type(V) == "table" and type(V.ouvrir) == "function") and V or nil
end

function Bt.caisseGagnee(it)
	return it.lot and it.lot.t == "caisse" and C.CAISSE[it.lot.id or ""] or nil
end

-- équipe un objet (bundle : le Sheriff ET le couteau) ; -> ok
function Bt.equiperObjet(ss, o)
	local ok, msg, deux = true, nil, Bt.lesDeux(o)
	for i, a in ipairs(Bt.armes(o)) do
		if ok and (i == 1 or o.bundle or not Bt.enMain(a)) then ok, msg = Et.action("Equiper", a[1], a[2]) end
	end
	if ok then
		UI.toast(ss, deux and "Sheriff and knife equipped!" or "Equipped!", true)
	else
		UI.toast(ss, type(msg) == "string" and msg or "Try again", false)
	end
	return ok
end

function Bt.texteEquiper(ss, o)
	if ss.premiere then return "EQUIP NOW" end
	return Bt.lesDeux(o) and "EQUIP BOTH" or "EQUIP"
end

function Bt.creer(ss)
	if ss.barre then return end
	local h = hauteurBouton(54)
	local barre = S.cadre(ss.ui, { Name = "Boutons", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.915), Size = UDim2.new(1, -40, 0, h + 12),
		BackgroundTransparency = 1, ZIndex = 7, Visible = false })
	U.liste(barre, 14, true, Enum.HorizontalAlignment.Center)
	ss.barre = barre
	local function odds()
		local id = ss.caisse and ss.caisse.id
		fermer(ss, true)
		if id then ctx.ouvrir("caisses", { caisse = id, cotes = true }) end
	end
	if ss.n > 1 then
		ss.eCinq = Bt.boutonPrix(barre, "Vert", 230, h, 1)
		ss.eEncore = Bt.boutonPrix(barre, "Bleu", 230, h, 2)
		ss.bCotes = U.bouton("Gris", barre, "ODDS", { Size = UDim2.fromOffset(110, h), LayoutOrder = 3, TextSize = 21 })
		local bF = U.bouton("Gris", barre, "CLOSE", { Size = UDim2.fromOffset(150, h), LayoutOrder = 4, TextSize = 22 })
		ss.eCinq.b.Activated:Connect(function() Bt.encoreLot(ss) end)
		ss.eEncore.b.Activated:Connect(function() Bt.encore(ss) end)
		ss.bCotes.Activated:Connect(odds)
		bF.Activated:Connect(function() fermer(ss) end)
		Fx.respirer(ss.eCinq.b, S)
		return
	end
	local o = ss.items[1].objet
	local bundle = Bt.lesDeux(o)
	-- (v6) le bouton qu'on attend est le gros vert qui respire : OPEN ANOTHER (EQUIP NOW pour la toute première caisse)
	ss.eEncore = Bt.boutonPrix(barre, "Vert", 250, h, 1)
	ss.eCinq = Bt.boutonPrix(barre, "Or", 160, h, 2)
	if not ss.premiere then Fx.respirer(ss.eEncore.b, S) end
	ss.bEquip = U.bouton(ss.premiere and "Vert" or "Bleu", barre, Bt.texteEquiper(ss, o), { Size = UDim2.fromOffset(ss.premiere and 290 or (bundle and 210 or 160), h), LayoutOrder = 3, TextSize = ss.premiere and 28 or 22 })
	if o then
		ss.bVoir = U.bouton("Gris", barre, "VIEW", { Size = UDim2.fromOffset(110, h), LayoutOrder = 4, TextSize = 21 })
		ss.bVoir.Activated:Connect(function() Bt.voir(ss) end)
	end
	ss.bCotes = U.bouton("Gris", barre, "ODDS", { Size = UDim2.fromOffset(100, h), LayoutOrder = 5, TextSize = 21 })
	local bF = U.bouton("Gris", barre, "CLOSE", { Size = UDim2.fromOffset(120, h), LayoutOrder = 6, TextSize = 21 })
	ss.bEquip.Activated:Connect(function()
		Bt.equiper(ss)
		-- (2026-12-28) sa toute première caisse : une fois équipé, l'écran se referme tout seul (un nouveau n'a plus qu'à rejouer)
		if ss.premiere and ss.equipeLocal and not ss.fini then
			task.wait(1)
			if session == ss then fermer(ss) end
		end
	end)
	ss.eEncore.b.Activated:Connect(function() Bt.encore(ss) end)
	ss.eCinq.b.Activated:Connect(function() Bt.encoreLot(ss) end)
	ss.bCotes.Activated:Connect(odds)
	bF.Activated:Connect(function() fermer(ss) end)
end

function Bt.maj(ss)
	if ss.fini then return end
	if ss.n > 1 then
		Bt.majLot(ss)
		return
	end
	if not ss.bEquip then return end
	local it = ss.items[1]
	local o = it.objet
	local c = ss.caisse
	local gagnee = Bt.caisseGagnee(it)
	if gagnee then
		-- caisse gagnée : OPEN IT (pas si c'est la même caisse : OPEN ANOTHER s'en charge)
		ss.bEquip.Visible = Et.caisses(gagnee.id) > 0 and not (c and c.id == gagnee.id)
		U.griser(ss.bEquip, ss.occupe == true, "OPEN IT")
	else
		ss.bEquip.Visible = o ~= nil
		if o then
			local equipe = ss.equipeLocal == true or Bt.estEquipe(o)
			U.griser(ss.bEquip, equipe or ss.occupe == true, equipe and "EQUIPPED" or Bt.texteEquiper(ss, o))
		end
	end
	if ss.bVoir then ss.bVoir.Visible = o ~= nil and Bt.vitrine() ~= nil end
	Bt.majOuvrir(ss)
end

-- (v6) OPEN ANOTHER et OPEN 5 / OPEN ALL (n), avec leur prix (écran d'une caisse et écran d'un lot)
function Bt.majOuvrir(ss)
	local c = ss.caisse
	local gris = ss.occupe == true
	local mode = Bt.modeEncore(c and c.id)
	if mode == "gratuite" then
		Bt.regler(ss.eEncore, true, "OPEN ANOTHER  -  FREE (" .. tostring(Et.caisses(c.id)) .. ")", nil, 310, gris)
	else
		Bt.regler(ss.eEncore, mode ~= nil, "OPEN ANOTHER", c and c.prix, 250, gris)
	end
	local mode5, nb = Bt.modeCinq(c and c.id)
	if mode5 == "gratuite" then
		Bt.regler(ss.eCinq, true, "OPEN ALL (" .. nb .. ")", nil, ss.n > 1 and 250 or 190, gris)
	else
		Bt.regler(ss.eCinq, mode5 ~= nil, "OPEN 5", c and c.prix and c.prix * 5, ss.n > 1 and 250 or 160, gris)
	end
	ss.bCotes.Visible = mode == "pieces"
end

function Bt.majLot(ss)
	for _, it in ipairs(ss.items) do
		local o = it.objet
		if it.bEquip and o then
			local equipe = Bt.estEquipe(o)
			U.griser(it.bEquip, equipe or it.occupe == true, equipe and "EQUIPPED" or (Bt.lesDeux(o) and "EQUIP BOTH" or "EQUIP"))
		end
	end
	if ss.eEncore then Bt.majOuvrir(ss) end
end

-- OPEN IT : ouvre tout de suite la caisse gagnée (gratuite : elle est dans le stock)
function Bt.ouvrirGagnee(ss)
	local c = Bt.caisseGagnee(ss.items[1])
	if ss.occupe or ss.fini or not c or Et.caisses(c.id) <= 0 then return end
	ss.occupe = true
	Bt.maj(ss)
	M.debutDemande()
	local ok, res = Et.action("Ouvrir", c.id, "gratuite")
	M.finDemande()
	ss.occupe = false
	if ok and type(res) == "table" then
		-- (même si l'écran a été fermé entre-temps : la caisse est ouverte, on la montre)
		fermer(ss, true, true)
		M.jouer(res, { mode = "gratuite", cotesVues = false })
	elseif not ss.fini then
		UI.toast(ss, type(res) == "string" and res or "Try again", false)
		Bt.maj(ss)
	end
end

function Bt.equiper(ss)
	if Bt.caisseGagnee(ss.items[1]) then
		Bt.ouvrirGagnee(ss)
		return
	end
	local o = ss.items[1].objet
	if ss.occupe or ss.fini or not o or ss.equipeLocal or Bt.estEquipe(o) then return end
	ss.occupe = true
	Bt.maj(ss)
	local ok = Bt.equiperObjet(ss, o)
	ss.occupe = false
	if ss.fini then return end
	if ok then ss.equipeLocal = true end
	Bt.maj(ss)
end

function Bt.equiperLot(ss, it)
	local o = it.objet
	-- (2026-12-23) cliquer vite : chaque carte a SA demande (équiper une 2e carte n'attend plus la 1re)
	if it.occupe or ss.fini or not o or Bt.estEquipe(o) then return end
	it.occupe = true
	Bt.maj(ss)
	Bt.equiperObjet(ss, o)
	it.occupe = false
	if not ss.fini then Bt.maj(ss) end
end

-- VIEW : la vitrine du skin qu'on vient d'avoir (retour : le menu des caisses)
function Bt.voir(ss)
	local o = ss.items[1].objet
	local V = Bt.vitrine()
	if ss.fini or not o or not V then return end
	fermer(ss, true)
	local ok, err = pcall(V.ouvrir, o.id, { arme = o.type == "couteau" and "couteau" or "sheriff", retour = "caisses" })
	if not ok then warn("[LOBBY] vitrine : " .. tostring(err)) end
end

function Bt.encore(ss)
	if ss.occupe or ss.fini then return end
	local c = ss.caisse
	local mode = Bt.modeEncore(c and c.id)
	if not c or not mode then
		UI.toast(ss, "No crate to open", false)
		Bt.maj(ss)
		return
	end
	-- règle Roblox : on n'achète pas sans avoir vu les chances. Ouverture lancée d'ailleurs que le menu CRATES (achat
	-- Robux, cadeau) : on y passe d'abord, chances en évidence, le bouton OPEN est juste à côté.
	local cotesVues = ss.opts.cotesVues == true
	if mode == "pieces" and Bt.tropTot(ss) then return end
	if mode == "pieces" and not cotesVues then
		fermer(ss, true)
		ctx.ouvrir("caisses", { caisse = c.id, cotes = true })
		return
	end
	-- (v6, demande du user : « une seule fois, pas de message êtes-vous sûr ») le clic ouvre, tout de suite
	ss.occupe = true
	Bt.maj(ss)
	M.debutDemande()
	local ok, res = Et.ouvrirCaisse(c.id, mode, ss.epVue)
	M.finDemande()
	ss.occupe = false
	if ok and type(res) == "table" then
		fermer(ss, true, true)
		M.jouer(res, { mode = mode, cotesVues = cotesVues, enchaine = true })
	elseif res == C.COTES_CHANGEES and not ss.fini then -- (2026-12-31) un couteau vient de sortir : d'abord les nouvelles chances
		fermer(ss, true)
		ctx.ouvrir("caisses", { caisse = c.id, cotes = true })
		P.toast(res, false)
	elseif not ss.fini then
		UI.toast(ss, type(res) == "string" and res or "Try again", false)
		Bt.maj(ss)
	end
end

function Bt.encoreLot(ss)
	if ss.occupe or ss.fini or not ss.caisse then return end
	local id = ss.caisse.id
	local mode, nb = Bt.modeCinq(id)
	if not mode then
		UI.toast(ss, "No crate to open", false)
		Bt.maj(ss)
		return
	end
	local cotesVues = ss.opts.cotesVues == true
	if mode == "pieces" then
		if Bt.tropTot(ss) then return end
		if not cotesVues then -- (même règle que Bt.encore : les chances d'abord)
			fermer(ss, true)
			ctx.ouvrir("caisses", { caisse = id, cotes = true })
			return
		end
	end
	ss.occupe = true
	Bt.maj(ss)
	local ok, msg = M.ouvrirLot(id, nb, mode, { enchaine = true, cotesVues = cotesVues, ep = ss.epVue })
	ss.occupe = false
	if ok then
		fermer(ss, true, true) -- (le nouveau lot attend son tour : il part tout de suite)
	elseif msg == C.COTES_CHANGEES and not ss.fini then -- (2026-12-31) même règle que Bt.encore
		fermer(ss, true)
		ctx.ouvrir("caisses", { caisse = id, cotes = true })
		P.toast(msg, false)
	elseif not ss.fini then
		UI.toast(ss, type(msg) == "string" and msg or "Try again", false)
		Bt.maj(ss)
	end
end

---------------------------------------------------------------------------
-- OUVRIR / FERMER (la caméra, les commandes du perso, l'écran du lobby)
---------------------------------------------------------------------------
local controlesCache = nil
local function controles()
	if controlesCache ~= nil then return controlesCache or nil end
	local ok, c = pcall(function()
		local ps = joueur:FindFirstChild("PlayerScripts")
		local pm = ps and ps:FindFirstChild("PlayerModule")
		return pm and require(pm):GetControls()
	end)
	controlesCache = (ok and c) or false
	return controlesCache or nil
end

local function occupee()
	return session ~= nil or G.demontage == true
end

-- peut-on jouer une ouverture maintenant ? (au lobby, pas en file du match, pas dans la vitrine, rien à l'écran)
local function peutJouer()
	if occupee() or not ctx.dansLobby() or ctx.enAttente() then return false end
	if joueur:GetAttribute("EnArene") == true or joueur:GetAttribute("VitrineOuverte") == true then return false end
	return true
end

local function decrireItems(liste)
	local items = {}
	for i, res in ipairs(liste) do
		local d = Lots.decrire(res)
		local r = Out.infoRarete(d.rarete)
		table.insert(items, { res = res, objet = d.objet, lot = d.lot, nom = d.nom, r = r, rang = r.rang or 1, i = i })
	end
	-- la meilleure en dernier (à droite)
	table.sort(items, function(a, b)
		if a.rang ~= b.rang then return a.rang < b.rang end
		return a.i < b.i
	end)
	return items
end

-- (OUVERTURE v2) écrans qui passaient PAR-DESSUS l'ouverture (HUD du match et son LEVEL UP, barre du passe, bouton
-- de glissade) : cachés le temps de l'ouverture, rendus tels quels après. Le bouton ADMIN se cache seul (Admin.lua) ;
-- le LEVEL UP, lui, est RETENU par le serveur jusqu'à l'action « FinOuverture » envoyée à la fermeture (Economie)
local CACHES_PENDANT = { "ArenaHUD", "BarrePasse", "BarrePasseZoneSure", "ArenaLobbyGlisse", "TouchGui" }
-- (OUVERTURE v2) les halos du LOBBY (Lighting : Bloom, ArenaBloom, rayons du soleil) s'ajoutaient au réglage de
-- l'ouverture (OuvertureBloom, sous la caméra) et brûlaient en blanc tout ce qui est clair (GAIA, neige de la caisse
-- de Noël...) : éteints le temps de l'ouverture, rallumés après. Seul « Enabled » est touché (Lumiere.lua ne suit pas
-- cette propriété : ses valeurs et celles du serveur restent intactes)
local function effetCoupe(e)
	return e:IsA("BloomEffect") or e:IsA("SunRaysEffect")
end

function Scn.prendre(ss)
	local cam = workspace.CurrentCamera
	ss.sauveCam = { cf = cam.CFrame, fov = cam.FieldOfView }
	ss.camPrise = true
	if ctx.gui then
		ss.guiAvant = ctx.gui.Enabled
		ctx.gui.Enabled = false
	end
	ss.cachesAvant = {}
	ss.effetsAvant = {}
	for _, e in ipairs(Lighting:GetChildren()) do
		if effetCoupe(e) and e.Enabled then
			ss.effetsAvant[e] = true
			e.Enabled = false
		end
	end
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	for _, nom in ipairs(pg and CACHES_PENDANT or {}) do
		local g = pg:FindFirstChild(nom)
		if g and g:IsA("ScreenGui") and g.Enabled then
			ss.cachesAvant[g] = true
			g.Enabled = false
		end
	end
	local c = controles()
	if c then pcall(function() c:Disable() end) end
	joueur:SetAttribute("OuvertureCaisse", true)
	joueur:SetAttribute("UIOuverte", true)
	cam.CameraType = Enum.CameraType.Scriptable
	Sc.appliquerCamera(ss.st, 0)
end

function Scn.rendre(ss)
	local cam = workspace.CurrentCamera
	if cam then
		cam.CameraType = Enum.CameraType.Custom
		if ss.sauveCam then
			cam.FieldOfView = ss.sauveCam.fov
			cam.CFrame = ss.sauveCam.cf
		end
		local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
		if hum then cam.CameraSubject = hum end
	end
	UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	if ctx.dansLobby() then
		local c = controles()
		if c then pcall(function() c:Enable() end) end
	end
	if ctx.gui and ss.guiAvant ~= nil then ctx.gui.Enabled = ss.guiAvant end
	for g in pairs(ss.cachesAvant or {}) do
		if g.Parent then g.Enabled = true end
	end
	ss.cachesAvant = nil
	for e in pairs(ss.effetsAvant or {}) do
		if e.Parent then e.Enabled = true end
	end
	ss.effetsAvant = nil
	-- (v2) le serveur peut maintenant envoyer le LEVEL UP qu'il gardait (XP d'un lot)
	task.spawn(Et.action, "FinOuverture")
	joueur:SetAttribute("OuvertureCaisse", nil)
	joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil)
end

local function surImage(dt)
	local ss = session
	if not ss or ss.fini then return end
	dt = math.min(dt, 0.1)
	local f = 1
	local ral = ss.ral
	if ral then
		local reste = ral.fin - os.clock()
		if ss.vitesse > 1 then
			ss.ral = nil
		elseif reste > 0 then
			f = ral.f
		elseif reste > -0.2 then
			f = ral.f + (1 - ral.f) * (-reste / 0.2)
		else
			ss.ral = nil
		end
	end
	local dts = dt * ss.vitesse * f
	ss.t += dts
	Tl.avancer(ss)
	if ss.fini then return end
	Sc.etape(ss.st, dts, dt)
	UI.image(ss, dt)
	UserInputService.MouseBehavior = Enum.MouseBehavior.Default
end

-- toucher l'écran (clic, tap, Échap) : 1er = plus vite ; 2e = le résultat ; après : les boutons
local function toucher(ss)
	if ss.fini or ss.boutonsVisibles then return end
	if os.clock() - ss.t0 < REG.SKIP_MIN then return end
	if ss.phase == "deroule" then
		if not ss.passe then
			ss.passe = 1
			ss.vitesse = REG.VITESSE_PASSE
			ss.ral = nil
			Son.couper(ss.sonSecousse, 0.08)
			Son.couper(ss.sonCharge, 0.08)
		else
			ss.passe = 2
			Tl.aller(ss)
		end
	elseif os.clock() - (ss.tResultat or 0) > 0.3 then
		UI.montrerBoutons(ss)
	end
end

function Scn.ouvrir(liste, opts, partiel)
	local items = decrireItems(liste)
	local c = C.CAISSE[items[1].res.caisse or ""]
	-- (objet donné sans caisse, panneau admin : la caisse STARTER pour le décor ; les boutons, eux, ne rouvrent rien)
	local cVue = c or C.CAISSE.Starter or C.CAISSES[1]
	local fx = Out.Caisse.lireEffets(Out.Caisse.modeleSource(cVue), cVue)
	local ss = { liste = liste, opts = opts or {}, items = items, n = #items, caisse = c, fx = fx, ev = {}, iev = 1, evR = {}, t = 0, vitesse = 1,
		sons = {}, conns = {}, phase = "deroule", t0 = os.clock(), tLuck = 1, piecesRestantes = 0 }
	partiel.ss = ss
	ss.epVue = c and Et.epoqueVue(c.id) or nil -- (2026-12-31) les chances qu'il a vues avant d'ouvrir : « OPEN AGAIN » repart avec
	ss.premiere = ss.n == 1 and c ~= nil and c.premiere == true -- (2026-12-23) sa toute première caisse : REG.PREMIERE
	-- les pièces que CETTE ouverture va montrer (le serveur les a déjà comptées)
	for _, it in ipairs(items) do
		if it.lot and it.lot.t == "pieces" then
			ss.piecesRestantes += math.floor(tonumber(it.lot.n) or 0)
		elseif not it.lot and it.res.doublon then
			ss.piecesRestantes += math.floor(tonumber(it.res.pieces) or 0)
		end
	end
	-- la scène 3D (salle, socles, caisses, objets cachés)
	ss.st = Sc.creer({ n = ss.n, caisse = cVue, fx = fx })
	for k, it in ipairs(items) do
		it.slot = ss.st.slots[k]
		Sc.objet(ss.st, it.slot, it, it.r)
	end
	UI.construire(ss)
	Scn.prendre(ss)
	Tl.construire(ss)
	session = ss
	G.gui.Enabled = true
	G.fondu.BackgroundTransparency = 0
	S.tween(G.fondu, ss.opts.enchaine and REG.FONDU_ENCHAINE or REG.FONDU, { BackgroundTransparency = 1 })
	-- entrées et urgences
	table.insert(ss.conns, ss.zone.Activated:Connect(function() toucher(ss) end))
	table.insert(ss.conns, UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode ~= Enum.KeyCode.Escape and input.KeyCode ~= Enum.KeyCode.ButtonB then return end
		if UserInputService:GetFocusedTextBox() then return end
		if ss.boutonsVisibles then
			fermer(ss)
		else
			toucher(ss)
		end
	end))
	local function vite() urgence(ss) end
	table.insert(ss.conns, joueur.CharacterAdded:Connect(vite))
	local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
	if hum then table.insert(ss.conns, hum.Died:Connect(vite)) end
	table.insert(ss.conns, joueur:GetAttributeChangedSignal("EnArene"):Connect(function()
		if joueur:GetAttribute("EnArene") == true then vite() end
	end))
	table.insert(ss.conns, joueur:GetAttributeChangedSignal("Pret"):Connect(function()
		if joueur:GetAttribute("Pret") == true then vite() end
	end))
	table.insert(ss.conns, workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(function()
		G.majEchelle()
		if ss.piecesCadre then ss.piecesCadre.Position = UDim2.new(1, -16, 0, G.yHaut or 64) end
	end))
	RunService:BindToRenderStep("LobbyOuverture", Enum.RenderPriority.Camera.Value + 4, function(dt)
		local ok, err = pcall(surImage, dt)
		if not ok and not ss.erreurVue then
			ss.erreurVue = true
			warn("[LOBBY] ouverture (image) : " .. tostring(err))
			-- (on montre au moins le résultat et les boutons)
			pcall(Tl.finir, ss, nil)
			pcall(UI.montrerBoutons, ss)
		end
	end)
	-- sécurité : les boutons finissent toujours par venir
	task.delay(ss.n > 1 and REG.SECURITE_LOT or REG.SECURITE, function()
		if ss.fini or ss.boutonsVisibles then return end
		pcall(Tl.finir, ss, nil)
		pcall(UI.montrerBoutons, ss)
	end)
	return ss
end

-- ferme l'ouverture ; immediat = sans fondu ni son (bouton qui enchaîne, urgence) ; enchainer = la suivante tout de
-- suite ; sansSuite = rien après (erreur à l'ouverture)
fermer = function(ss, immediat, enchainer, sansSuite)
	if not ss or ss.fini then return end
	ss.fini = true
	if session == ss then session = nil end
	G.demontage = true
	pcall(function() RunService:UnbindFromRenderStep("LobbyOuverture") end)
	for _, cx in ipairs(ss.conns) do pcall(function() cx:Disconnect() end) end
	for _, h in ipairs(ss.sons) do Son.couper(h, immediat and 0.05 or 0.3) end
	local function demonter()
		pcall(Sc.detruire, ss.st)
		if ss.ui then pcall(function() ss.ui:Destroy() end) end
		if ss.camPrise then
			local ok, err = pcall(Scn.rendre, ss)
			if not ok then warn("[LOBBY] ouverture (fermeture) : " .. tostring(err)) end
		end
		G.demontage = false
		if G.fondu and G.gui then
			if immediat then
				G.fondu.BackgroundTransparency = 1
				if not session then G.gui.Enabled = false end
			else
				local tw = S.tween(G.fondu, 0.25, { BackgroundTransparency = 1 })
				tw.Completed:Connect(function()
					if not session and not G.demontage then G.gui.Enabled = false end
				end)
			end
		end
		if sansSuite then return end
		if type(ss.opts.surFin) == "function" then task.spawn(ss.opts.surFin) end
		-- le menu des caisses recharge ses chances (objets possédés) et ses compteurs
		local Ca = ctx.modules.Caisses
		if Ca and Ca.apresOuverture and ss.caisse then task.spawn(Ca.apresOuverture, ss.caisse.id) end
		if enchainer then jouerSuivante() else task.delay(0.35, jouerSuivante) end
	end
	if immediat or not (G.fondu and ss.ui) then
		demonter()
	else
		Son.jouer("Fermer")
		G.fondu.BackgroundTransparency = 1
		S.tween(G.fondu, REG.FONDU_SORTIE, { BackgroundTransparency = 0 })
		task.delay(REG.FONDU_SORTIE + 0.02, demonter)
	end
end

-- fermeture d'urgence (partie qui démarre, file du match, nouveau perso, mort) : ce qui n'a pas été vu se rejoue
urgence = function(ss)
	if not ss or ss.fini then return end
	local vu
	if ss.n == 1 then vu = ss.items[1].revele == true else vu = ss.recapFait == true end
	if not vu then table.insert(attente, 1, { liste = ss.liste, opts = ss.opts }) end
	fermer(ss, true)
end

lancer = function(liste, opts)
	if not PRET then
		for _, res in ipairs(liste) do
			local nom = (Lots and Lots.decrire(res).nom) or tostring(res.id)
			pcall(ctx.toast, "You got " .. nom .. "!", true)
		end
		return
	end
	if not peutJouer() then
		table.insert(attente, { liste = liste, opts = opts })
		return
	end
	local partiel = {}
	local ok, err = pcall(Scn.ouvrir, liste, opts, partiel)
	if not ok then
		warn("[LOBBY] ouverture : " .. tostring(err))
		if partiel.ss then pcall(fermer, partiel.ss, true, false, true) end
		G.demontage = false
		for _, res in ipairs(liste) do pcall(ctx.toast, "You got " .. Lots.decrire(res).nom .. "!", true) end
	end
end

jouerSuivante = function()
	if #attente == 0 or not peutJouer() then return end
	local e = table.remove(attente, 1)
	lancer(e.liste, e.opts)
end

---------------------------------------------------------------------------
-- API
---------------------------------------------------------------------------
-- (2026-12-23, textures_v7) le serveur a dit ce qui est gagné : sa texture arrive pendant que la caisse s'ouvre
local function charger3D(id)
	local ok, Pret = pcall(function() return require(game:GetService("ReplicatedStorage").PretChargement) end)
	local o = C.OBJET[id]
	if not ok or not o then return end -- (pièces, XP : pas d'arme)
	if o.type ~= "couteau" then Pret.demander("Sheriff", id, 1) end
	if o.type == "couteau" or o.bundle then Pret.demander("Knife", id, 1) end
end

function M.jouer(res, opts)
	if type(res) ~= "table" or type(res.id) ~= "string" then return end
	charger3D(res.id)
	if tonumber(res.numero) then mesNumeros[tonumber(res.numero)] = true end
	lancer({ res }, opts)
end

function M.jouerLot(liste, opts)
	if type(liste) ~= "table" then return end
	local propre = {}
	for _, res in ipairs(liste) do
		if type(res) == "table" and type(res.id) == "string" then
			table.insert(propre, res)
			charger3D(res.id)
			if tonumber(res.numero) then mesNumeros[tonumber(res.numero)] = true end
		end
	end
	-- plus de 5 (panneau admin) : des lots de 5 au plus, l'un après l'autre
	for i = 1, #propre, 5 do
		lancer(table.move(propre, i, math.min(i + 4, #propre), 1, {}), opts)
	end
end

function M.enCours()
	return occupee()
end

-- ouvertures parties au serveur : le bandeau du palier (XP d'un lot) attend leur réponse
function M.debutDemande()
	Diff.enVol += 1
end
function M.finDemande()
	Diff.enVol = math.max(0, Diff.enVol - 1)
end

-- une ouverture est-elle à l'écran, en route (réponse du serveur attendue) ou en file au lobby ?
local function occupeeLarge()
	return occupee() or Diff.enVol > 0 or (#attente > 0 and ctx.dansLobby())
end

-- lance f APRÈS l'ouverture en cours : rien à l'écran ni en route depuis 0,45 s (sert au bandeau « TIER n
-- UNLOCKED » quand l'XP d'un lot fait passer un palier : il vient après la révélation, jamais avant)
function M.differer(f)
	if type(f) ~= "function" then return end
	table.insert(Diff.liste, f)
	if Diff.attente then return end
	Diff.attente = true
	task.spawn(function()
		local debut, libreDepuis = os.clock(), nil
		while os.clock() - debut < 120 do -- (sécurité : jamais plus de 2 min d'attente)
			if occupeeLarge() then
				libreDepuis = nil
			else
				libreDepuis = libreDepuis or os.clock()
				if os.clock() - libreDepuis >= 0.45 then break end
			end
			task.wait(0.1)
		end
		Diff.attente = false
		local l = Diff.liste
		Diff.liste = {}
		for _, g in ipairs(l) do
			task.spawn(function()
				local ok, err = pcall(g)
				if not ok then warn("[LOBBY] ouverture (après) : " .. tostring(err)) end
			end)
		end
	end)
end

-- ouvre n (1..5) caisses d'un coup (action OuvrirLot) et joue le lot ; -> ok, message. mode "gratuite" (défaut) : celles
-- qu'il POSSÈDE ; mode "pieces" (2026-12-30) : 5 payées en pièces, d'un coup. extra = { cotesVues, enchaine }
local function ouvrirInterne(caisseId, n, mode, extra)
	extra = extra or {}
	local opts = { mode = mode or "gratuite", cotesVues = extra.cotesVues ~= false, enchaine = extra.enchaine }
	if mode == "pieces" then
		local ok, res = Et.ouvrirLot(caisseId, 5, "pieces", extra.ep)
		if ok and type(res) == "table" then
			M.jouerLot(res, opts)
			return true
		end
		return false, (res ~= "?") and res or nil
	end
	local nb = Et.caisses(caisseId)
	n = math.min(math.clamp(math.floor(tonumber(n) or 1), 1, 5), nb)
	if n <= 0 then return false, "You don't have this crate" end
	if n == 1 then
		local ok, res = Et.ouvrirCaisse(caisseId, "gratuite", extra.ep)
		if ok and type(res) == "table" then
			M.jouer(res, opts)
			return true
		end
		return false, res
	end
	local ok, res = Et.ouvrirLot(caisseId, n, "gratuite", extra.ep)
	if ok and type(res) == "table" then
		M.jouerLot(res, opts)
		return true
	end
	if res == "?" then
		-- serveur sans OuvrirLot : une par une (sous la limite de 8 actions / s du serveur)
		local liste = {}
		for _ = 1, n do
			local ok1, r1 = Et.action("Ouvrir", caisseId, "gratuite")
			if not ok1 or type(r1) ~= "table" then break end
			table.insert(liste, r1)
			task.wait(0.15)
		end
		if #liste > 0 then
			M.jouerLot(liste, opts)
			return true
		end
	end
	return false, res
end

function M.ouvrirLot(caisseId, n, mode, extra)
	M.debutDemande()
	local ok, a, b = pcall(ouvrirInterne, caisseId, n, mode, extra)
	M.finDemande()
	if not ok then
		warn("[LOBBY] ouverture du lot (demande) : " .. tostring(a))
		return false, "Try again"
	end
	return a, b
end

---------------------------------------------------------------------------
-- BANDEAU D'ANNONCE : « maya2093 unboxed HOLLYQUILL #37! » (tout le serveur ; dans l'écran du lobby)
---------------------------------------------------------------------------
local function bandeauAnnonce(t)
	if type(t) ~= "table" then return end
	local numero = tonumber(t.numero)
	-- c'est moi : mon écran d'ouverture fait déjà la fête
	if numero and (mesNumeros[numero] or Et.exemplaire(t.id or "") == numero) then return end
	local o = C.OBJET[t.id or ""]
	local nomObjet = o and string.upper(o.nom) or "A LIMITED SKIN"
	local texte = tostring(t.nom or "Someone") .. " unboxed " .. nomObjet
		.. (numero and (" " .. C.texteNumero(numero)) or "") .. "!"
	if bandeauActuel then bandeauActuel:Destroy() end
	local y = ctx.dansLobby() and Y_ANNONCE_LOBBY or Y_ANNONCE_MATCH
	local b = S.cadre(ctx.gui, { Name = "AnnonceLimited", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -90),
		Size = UDim2.fromOffset(0, 54), AutomaticSize = AX, BackgroundColor3 = FOND, BackgroundTransparency = 0.04, ZIndex = Z_BANDEAU })
	S.arrondi(b, 18)
	local tr = Instance.new("UIStroke")
	tr.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	tr.Thickness = 3
	tr.Color = BLANC
	tr.Parent = b
	local d = C.RARETE.LIMITED.degrade
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.5, d[2]), ColorSequenceKeypoint.new(1, d[3]) })
	g.Parent = tr
	S.marge(b, 0, 22, 0, 22)
	U.liste(b, 12, true)
	for i = 1, 3, 2 do
		local losange = S.cadre(b, { Size = UDim2.fromOffset(14, 14), Rotation = 45, LayoutOrder = i, ZIndex = Z_BANDEAU })
		S.peindreRarete(losange, "LIMITED")
	end
	U.txt(b, { Size = UDim2.fromOffset(0, 54), AutomaticSize = AX, Text = texte, TextSize = 22, TextColor3 = OR, LayoutOrder = 2, ZIndex = Z_BANDEAU }, 2)
	bandeauActuel = b
	S.tween(b, 0.4, { Position = UDim2.new(0.5, 0, 0, y) }, Enum.EasingStyle.Back)
	pcall(S.son, "Reclamer", 1.1, 0.4)
	task.delay(6.5, function()
		if not b.Parent then return end
		S.tween(b, 0.3, { Position = UDim2.new(0.5, 0, 0, -90) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.32, function()
			b:Destroy()
			if bandeauActuel == b then bandeauActuel = nil end
		end)
	end)
end

---------------------------------------------------------------------------
-- OUTILS PARTAGÉS (menu des caisses : la même caisse 3D vivante, mêmes effets ; + le bandeau de la luck)
---------------------------------------------------------------------------
M.outils = Out and Out.outils or nil

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	if Out then Out.init(ctx) end
	if Son then
		local ok, err = pcall(Son.init, ctx)
		if not ok then warn("[LOBBY] ouverture (sons) : " .. tostring(err)) end
	end
	if Sc and Out and Fx then Sc.init(ctx, Out, Fx) end
	PRET = Out ~= nil and Sc ~= nil and Son ~= nil and Fx ~= nil
	-- caisse achetée en Robux : le serveur l'a ouverte, on joue l'ouverture
	Et.surEvt("ouverture", function(t)
		if type(t) == "table" and type(t.res) == "table" then M.jouer(t.res, nil) end
	end)
	-- (2026-12-18, OUVERTURE v2) TESTS DANS STUDIO SEULEMENT : rejouer un OPEN ALL sans cliquer (simulateur de
	-- téléphone) : LobbyEvt:FireClient(joueur, { t = "ouvertureLot", liste = { res1, res2, ... } }) depuis le serveur.
	-- Purement visuel (le serveur ne donne rien) ; ignoré hors de Studio.
	if RunService:IsStudio() then
		Et.surEvt("ouvertureLot", function(t)
			if type(t) == "table" and type(t.liste) == "table" and #t.liste > 0 then M.jouerLot(t.liste, nil) end
		end)
	end
	Et.surEvt("annonce", function(t)
		local function montrer()
			local ok, err = pcall(bandeauAnnonce, t)
			if not ok then warn("[LOBBY] annonce : " .. tostring(err)) end
		end
		-- (v2) pendant mon ouverture, l'écran du lobby est caché : le bandeau attend la fin au lieu de se perdre
		if occupee() then M.differer(montrer) else montrer() end
	end)
	-- pièces / caisses / équipement qui changent : les boutons et le compteur suivent
	Et.surChange(function()
		local ss = session
		if not ss or ss.fini then return end
		if ss.boutonsVisibles then pcall(Bt.maj, ss) end
		pcall(UI.majPieces, ss, false)
	end)
	-- un match commence : fermeture immédiate (ce qui n'a pas été vu attend le retour au lobby)
	ctx.surMode(function(enLobby)
		if not enLobby then
			if session then urgence(session) end
		elseif #attente > 0 then
			task.delay(0.8, jouerSuivante)
		end
	end)
	-- la file reprend quand on quitte la file du match ou la vitrine
	joueur:GetAttributeChangedSignal("Pret"):Connect(function()
		if joueur:GetAttribute("Pret") ~= true and #attente > 0 then task.delay(0.6, jouerSuivante) end
	end)
	joueur:GetAttributeChangedSignal("VitrineOuverte"):Connect(function()
		if joueur:GetAttribute("VitrineOuverte") ~= true and #attente > 0 then task.delay(0.5, jouerSuivante) end
	end)
end

return M
