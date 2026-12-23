--[[
	SIX SHOTS — LOBBY : ZONES (ModuleScript, enfant de ClientLobby)
	2026-12-11 (mission LOBBY) ; 2026-12-12 (LOBBY v2, lot UI-A) ; 2026-12-12 (LOBBY v3, agent MONDE) : plus d'invites ;
	2026-12-12 nuit (LOBBY v4, agent MONDE) : le PORTAIL PLAY FERMÉ / OUVERT en spectacle.
	Contrats : docs/lobby_v4/CONTRAT_MONDE_V4.md (§1, §3) ; marqueurs : docs/lobby_v4/CONTRAT_LOBBY_V4.md (§2-§3) ;
	avant : docs/lobby_v3/CONTRAT_MONDE_V3.md. Notes : docs/lobby_v4/monde/COMPTE_RENDU.md.
	2026-12-13 (LOBBY v5, agent MONDE, docs/lobby_v5/CONTRAT_MONDE.md) : la DA « salon d'hiver » (docs/lobby_v5/DA.md,
	docs/lobby_v5/lobby3d/PLAN.md §6-7) dans tout ce qui est dessiné ici : couleurs des stands de la DA, police moderne
	(Montserrat / Builder Sans), plus de contours noirs, flèches fines, écran d'état graphite. Lobby v5 (attribut
	VersionLobby = 5 de workspace.Lobby) : l'anneau lumineux et le cœur clair des ronds sont MODÉLISÉS, le code
	n'ajoute que la vie (onde, cœur qui s'éclaire, nom du menu, étincelles, flèche) ; lobby v4 : le rond entier est
	dessiné comme avant (attribut « Dessin » = « complet » / « leger » du marqueur Rond_<Zone> : force l'un ou l'autre).
	Le bloc du pilote dans flashEcran (bug du réticule) est gardé tel quel.

	Plus AUCUNE invite « E » : on marche, c'est tout.
	  - 4 RONDS AU SOL (Rond_Boutique / _Inventaire / _Passe / _Caisses ; secours : un rond de 7,5 studs posé sur
	    Marqueur_Zone_<Zone>) : anneau lumineux à la couleur de la zone qui respire, reflet et motif qui tournent, icône
	    + nom du menu au sol, petites particules qui montent, flèche qui flotte au-dessus. Il s'éveille quand on
	    approche. Marcher dessus (ou glisser dessus) ouvre le menu, UNE fois par passage.
	  - PORTAIL PLAY (règle du pilote, commit e1fdc59 : FERMÉ tant qu'aucune partie n'est lancée ; le serveur rend
	    Portail_Jouer_Barriere solide hors match ; entrer dans le portail fermé = Hud.portailFerme()) :
	      * FERMÉ (attente, vote, fin) : les 6 lames de l'iris (Portail_Jouer_Lame_1..6 du lobby v4, pivots
	        Marqueur_Pivot_Lame_i et leurs attributs Ouverture*) bouchent l'ouverture, le voyant (Portail_Jouer_Voyant)
	        est ROUGE (ORANGE pendant le vote), le tourbillon dort derrière. Les 3 dernières secondes du vote : tic, tic,
	        tic, les lames frémissent. On marche dedans : les lames encaissent le choc, le voyant clignote.
	      * OUVERTURE (passage à « Match ») : déclic, les lames se retirent en cascade (une note de la gamme par lame),
	        puis éclat : souffle de particules vers la place, le tourbillon s'allume en VERT, « vwoum » du portail.
	        L'écran dit « JUMP IN! ».
	      * FERMETURE (fin du match) : l'inverse, plus sobre (souffle qui descend, lames qui se referment, « clonk »).
	      * Un joueur qui arrive au lobby (ou en revient) pendant un match voit le portail DÉJÀ ouvert : aucune
	        animation n'est rejouée ; idem pour un portail déjà fermé.
	      * Secours (lobby v3, sans lames) : le tourbillon en palette « fermée » hors match, comme avant.
	    Entrer dans le portail OUVERT = Hud.entrerPortail() + aspiration du tourbillon, flash plein écran, son.
	  - PORTAIL RANKED : même tourbillon en violet + or ; presque éteint derrière la grille tant que le classé est
	    fermé. Entrer = menu « classe » (comme avant). Un Portail_Classe_Voyant éventuel suit la même règle.
	  - ÉCRAN D'ÉTAT du portail PLAY (Portail_Jouer_Ecran ; secours : un bandeau au-dessus de Enseigne_Jouer) :
	    pastille CLOSED (cadenas) ou LIVE, titre (PRESS PLAY! / MAP VOTE / JUMP IN! / NEXT MATCH SOON), chrono, une
	    ligne qui dit quoi faire.
	Les ProximityPrompt « Panneau » que le serveur poserait encore sont coupées chez ce joueur (Enabled = false).
	Tout ce qui est dessiné ici est rangé dans workspace.LobbyZonesClient, retiré du monde pendant un match. Les lames
	et le voyant sont des pièces du lobby (serveur) : ce module ne fait que les poser / colorer CHEZ CE JOUEUR.
	Essai en Play (côté Client) : require(ClientLobby.Zones).essaiPortail("ouvert" | "ferme" | "choc" | nil).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local RONDS_AU_SOL = true        -- les 4 ronds qui ouvrent les menus
local DIAMETRE_SECOURS = 7.5     -- (studs) rond de secours posé sur Marqueur_Zone_<Zone> (lobby v2)
local MARGE_SORTIE = 1.2         -- (studs) il faut sortir de cette marge pour qu'un retour rouvre le menu
local DESSUS_MIN, DESSUS_MAX = -1.5, 7 -- (studs) hauteur du HumanoidRootPart au-dessus du rond pour être « dessus »
local APPROCHE_ROND = 7          -- (studs) plus près que le bord + ça : le rond s'éveille un peu (invitation)
local PPS_ROND = 30              -- pixels par stud de l'image au sol
local FLECHE_RONDS = true        -- petite flèche qui flotte au-dessus de chaque rond
local PPS_VORTEX = 18            -- pixels par stud du tourbillon
local PPS_ECRAN = 40             -- écran d'état du portail PLAY
local FLASH_PORTAIL = true       -- aspiration + flash plein écran en entrant dans un portail
local IMAGES_PAR_S = 30          -- les dessins animés (ronds, tourbillons) sont redessinés au plus 30 fois par seconde
local DISTANCE_ANIM = 180        -- (studs) plus loin de la caméra, un rond / un tourbillon ne s'anime plus
local TEXTURE_ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds" -- texture du moteur Roblox
-- l'iris du portail PLAY (lobby v4)
local IRIS = true                -- false : les lames ne bougent jamais (le tourbillon seul dit fermé / ouvert)
local DUREE_LAME = 0.55          -- (s) course d'une lame si l'attribut OuvertureDuree manque
local DECALAGE_LAME = 0.08       -- (s) cascade entre deux lames si l'attribut OuvertureDecalage manque
local DECLIC = 0.22              -- (s) entre le déclic (le verrou saute) et le départ de la 1re lame
local FACTEUR_FERMETURE = 1.3    -- la fermeture est plus lente (et plus sobre) que l'ouverture
local FRISSON_S = 3              -- (s) fin du vote : tic, tic, tic, les lames frémissent
local SONS_PORTAIL = true        -- sons de l'iris (déclic, notes, vwoum, clonk, tics) : faits maison (S.SONS)
local DISTANCE_SON = 120         -- (studs) au-delà, on n'entend plus le portail ; pleine force à moins de 30
local VORTEX_CACHE_FERME = nil   -- nil = automatique (caché derrière un iris fermé si les lames ne sont pas devant)

-- les ronds : zone (marqueurs), menu (Panneaux), nom affiché, couleur (celle des enseignes de la zone ; un attribut
-- Color3 « Couleur » posé sur le marqueur Rond_<Zone> la remplace)
-- (v5) couleurs de repère des stands de la DA (PLAN.md §7 : en filets de lumière)
local RONDS = {
	{ zone = "Boutique", menu = "boutique", nom = "SHOP", couleur = Color3.fromRGB(255, 196, 80) },
	{ zone = "Inventaire", menu = "inventaire", nom = "INVENTORY", couleur = Color3.fromRGB(90, 160, 255) },
	{ zone = "Passe", menu = "passe", nom = "BATTLE PASS", couleur = Color3.fromRGB(60, 220, 255) },
	{ zone = "Caisses", menu = "caisses", nom = "CRATES", couleur = Color3.fromRGB(255, 200, 90) },
	-- (2026-12-23) le stand « FREE CRATE » (like, favori, ami) (ClientLobby.Amis) ; son marqueur Rond_Amis arrive avec lui
	{ zone = "Amis", menu = "amis", nom = "FREE CRATE", couleur = Color3.fromRGB(110, 225, 130) },
}

-- couleurs des tourbillons : { fond, principale, claire, coeur } (v5 : vert JOUER, violet + champagne CLASSÉ, fermé
-- graphite bleuté, attente ambre chaud)
local PALETTES = {
	jouer = { Color3.fromRGB(122, 64, 26), Color3.fromRGB(240, 150, 70), Color3.fromRGB(250, 210, 150), Color3.fromRGB(255, 247, 232) },
	direct = { Color3.fromRGB(18, 96, 56), Color3.fromRGB(80, 230, 120), Color3.fromRGB(184, 250, 204), Color3.fromRGB(240, 255, 244) },
	classe = { Color3.fromRGB(62, 36, 140), Color3.fromRGB(160, 110, 255), Color3.fromRGB(236, 200, 132), Color3.fromRGB(255, 246, 226) },
	ferme = { Color3.fromRGB(26, 29, 38), Color3.fromRGB(58, 64, 82), Color3.fromRGB(96, 104, 124), Color3.fromRGB(138, 146, 164) },
}

-- le voyant d'état : rouge = fermé, orange = vote (ça va ouvrir), vert = ouvert (violet pour le RANKED ouvert)
local VOYANT = {
	ferme = Color3.fromRGB(255, 64, 60), vote = Color3.fromRGB(255, 160, 40), direct = Color3.fromRGB(80, 230, 120),
	classe = Color3.fromRGB(160, 110, 255),
}

-- écran d'état : couleur du titre et du filet selon ce qui se passe
local THEMES = {
	direct = Color3.fromRGB(80, 230, 120), vote = Color3.fromRGB(255, 200, 90), jouer = Color3.fromRGB(240, 166, 92),
	classe = Color3.fromRGB(160, 110, 255),
}
local ROUGE_DIRECT = Color3.fromRGB(232, 64, 76)
local GRIS_FERME = Color3.fromRGB(70, 76, 94)
local FOND = Color3.fromRGB(33, 36, 45)          -- graphite (bas des plaques)
local FOND_HAUT = Color3.fromRGB(55, 60, 73)     -- graphite (haut : satiné)
local GRAPHITE = Color3.fromRGB(40, 44, 54)      -- texte posé sur un fond clair (cœur des ronds v5)
local CHAMPAGNE = Color3.fromRGB(205, 175, 125)
local BLANC = Color3.new(1, 1, 1)
local LUMIERE = Color3.fromRGB(255, 243, 226)    -- blanc chaud des textes
local ENCRE = Color3.fromRGB(16, 18, 24)         -- ombre fine et légère (jamais un gros contour noir)
local function police(famille, poids, secours)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/" .. famille .. ".json", poids)
	if ok and typeof(f) == "Font" then return f end
	return Font.fromEnum(secours)
end
local POLICE = police("BuilderSans", Enum.FontWeight.Bold, Enum.Font.GothamBold)
local POLICE_TITRE = police("Montserrat", Enum.FontWeight.Bold, Enum.Font.GothamBold)
-- la gamme de ré majeur sur la note du son « Fente_Note » (la) : une note par lame qui se retire
local GAMME = { 1, 1.122, 1.26, 1.335, 1.498, 1.682, 2 }

local ctx, S, P
local hasard = Random.new()
local dossier = nil              -- workspace.LobbyZonesClient
local ronds = {}                 -- les ronds posés
local portails = {}              -- [« jouer » | « classe »] = un portail
local ecran = nil                -- l'écran d'état du portail PLAY
local ecrits = setmetatable({}, { __mode = "k" }) -- dernier texte (anglais) écrit dans chaque label
local poseFermee = setmetatable({}, { __mode = "k" }) -- [lame] = sa pose d'origine (FERMÉE, celle du serveur)
local amorce = true              -- vrai : le prochain tour note où l'on est SANS rien déclencher (apparition, retour)
local instantane = true          -- vrai : le prochain changement d'état des portails se pose sans animation
local forcer = nil               -- essai en Play : « direct » / « ferme » à la place de l'état du serveur
local persoVu = nil
local dernierePos = nil

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props or {}) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function NSK(t, v) return NumberSequenceKeypoint.new(t, v) end
local function CSK(t, c) return ColorSequenceKeypoint.new(t, c) end

-- disque (Frame ronde centrée)
local function disque(parent, taille, couleur, transp, z)
	local f = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(taille, taille),
		BackgroundColor3 = couleur, BackgroundTransparency = transp or 0, BorderSizePixel = 0, ZIndex = z or 1 }, parent)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	return f
end

-- anneau (Frame ronde vide + trait) ; renvoie le cadre et le trait
local function anneau(parent, taille, ep, couleur, transp, z)
	local f = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(taille, taille),
		BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = z or 1 }, parent)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	local t = nouveau("UIStroke", { Thickness = ep, Color = couleur, Transparency = transp or 0, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	return f, t
end

-- pièce invisible, ancrée, qu'on ne touche pas (support d'un dessin, d'une lumière, de particules)
local function plaque(nom, cf, taille, parent)
	return nouveau("Part", { Name = nom, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false,
		Transparency = 1, Size = taille, CFrame = cf }, parent)
end

-- SurfaceGui sur la face avant d'une plaque (rangé DANS la plaque : il disparaît avec elle)
local function surface(part, pps, eclat)
	return nouveau("SurfaceGui", { Name = "Zones_" .. part.Name, Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
		PixelsPerStud = pps, LightInfluence = 0, Brightness = eclat or 1, AlwaysOnTop = false, MaxDistance = 400, Active = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling, ClipsDescendants = true, Adornee = part }, part)
end

-- (v5) texte du monde : Builder Sans gras (FontFace des props pour un titre), blanc chaud ; ep > 0 = ombre fine et
-- légère (moitié de l'épaisseur demandée, translucide : plus de gros contour noir)
local function texte(parent, props, ep)
	local t = nouveau("TextLabel", { BackgroundTransparency = 1, BorderSizePixel = 0, FontFace = POLICE, TextScaled = true, TextColor3 = LUMIERE, Text = "" })
	for k, v in pairs(props) do t[k] = v end
	if ep and ep > 0 then
		nouveau("UIStroke", { Thickness = math.max(1, ep * 0.5), Color = ENCRE, Transparency = 0.5, LineJoinMode = Enum.LineJoinMode.Round }, t)
	end
	t.Parent = parent
	return t
end

-- (v5) version du lobby installé (attribut VersionLobby de workspace.Lobby, posé par LobbyMonde ; défaut 4)
local function versionLobby()
	local l = workspace:FindFirstChild("Lobby")
	return (l and tonumber(l:GetAttribute("VersionLobby"))) or 4
end

-- n'écrit que si le texte (anglais) change : la traduction remplace label.Text, on ne compare donc pas à lui
local function ecrire(label, s)
	if ecrits[label] == s then return end
	ecrits[label] = s
	label.Text = s
end

-- vrai si le point p est dans la boîte (Part) b (un peu de marge en hauteur)
local function dedans(b, p)
	local loc = b.CFrame:PointToObjectSpace(p)
	local d = b.Size / 2
	return math.abs(loc.X) <= d.X and math.abs(loc.Y) <= d.Y + 3 and math.abs(loc.Z) <= d.Z
end

-- (v4) tout contre la boîte (marge en studs devant et derrière sa face mince) : on toque au portail fermé
local function contre(b, p, marge)
	local loc = b.CFrame:PointToObjectSpace(p)
	local d = b.Size / 2
	local mince = math.min(d.X, d.Y, d.Z)
	local mx = d.X == mince and d.X + marge or d.X
	local my = d.Y == mince and d.Y + marge or d.Y + 3
	local mz = d.Z == mince and d.Z + marge or d.Z
	return math.abs(loc.X) <= mx and math.abs(loc.Y) <= my and math.abs(loc.Z) <= mz
end

-- a-t-on traversé la boîte entre deux positions ? (glissade rapide entre deux tours)
local function traverse(b, a, c)
	local l = (c - a).Magnitude
	if l < 0.5 or l > 40 then return false end
	local n = math.ceil(l)
	for i = 1, n - 1 do
		if dedans(b, a:Lerp(c, i / n)) then return true end
	end
	return false
end

-- distance horizontale du point c au segment [a, b]
local function distSegment(a, b, c)
	local abx, abz = b.X - a.X, b.Z - a.Z
	local l2 = abx * abx + abz * abz
	local u = 0
	if l2 > 1e-6 then u = math.clamp(((c.X - a.X) * abx + (c.Z - a.Z) * abz) / l2, 0, 1) end
	local x, z = a.X + abx * u - c.X, a.Z + abz * u - c.Z
	return math.sqrt(x * x + z * z)
end

local function melanger(a, b, k)
	return { a[1]:Lerp(b[1], k), a[2]:Lerp(b[2], k), a[3]:Lerp(b[3], k), a[4]:Lerp(b[4], k) }
end

local function classeOuverte()
	local ok, r = pcall(S.classeOuverte)
	return ok and r == true
end

-- un marqueur « plan » (ou un volume) : position, normale tournée vers la place, largeur, hauteur, épaisseur
local function lirePlan(part, versOu)
	local cf, s = part.CFrame, part.Size
	local axes = { { s.X, cf.RightVector }, { s.Y, cf.UpVector }, { s.Z, cf.LookVector } }
	table.sort(axes, function(a, b) return a[1] < b[1] end)
	local fin, haut, large = axes[1], axes[2], axes[3]
	if math.abs(large[2].Y) > math.abs(haut[2].Y) then haut, large = large, haut end
	local n = fin[2]
	local vers = versOu - cf.Position
	vers = Vector3.new(vers.X, 0, vers.Z)
	if vers.Magnitude > 0.01 and n:Dot(vers) < 0 then n = -n end
	return cf.Position, n, large[1], haut[1], fin[1]
end

-- repère d'un dessin vertical : face avant tournée vers n, haut de l'image vers le ciel
local function repereVertical(pos, n)
	local haut = Vector3.yAxis
	if math.abs(n.Y) > 0.9 then haut = Vector3.zAxis end
	return CFrame.lookAt(pos, pos + n, haut)
end

-- repère d'un dessin posé au sol : face avant vers le ciel, haut de l'image vers le stand (lisible en arrivant)
local function repereSol(pos, versStand)
	local d = Vector3.new(versStand.X, 0, versStand.Z)
	if d.Magnitude < 0.01 then d = Vector3.zAxis end
	return CFrame.lookAt(pos, pos + Vector3.yAxis, d.Unit)
end

-- vaut-il la peine d'animer ce qui est là ? (assez près et à peu près devant la caméra)
local function visible(pos, rayon)
	local cam = workspace.CurrentCamera
	if not cam then return false end
	local d = pos - cam.CFrame.Position
	local dist = d.Magnitude
	if dist > DISTANCE_ANIM + rayon then return false end
	if dist < rayon + 6 then return true end
	return cam.CFrame.LookVector:Dot(d / dist) > 0.15
end

-- un vecteur écrit dans un attribut : Vector3, « X » / « -Y », « 0, 1, 0 », « [0, 1, 0] » ; sinon nil
local function lireVecteur(v)
	if typeof(v) == "Vector3" then return v end
	if type(v) ~= "string" then return nil end
	local s = string.upper((string.gsub(v, "%s", "")))
	local signe, lettre = string.match(s, "^([%+%-]?)([XYZ])$")
	if lettre then
		local w = (lettre == "X" and Vector3.xAxis) or (lettre == "Y" and Vector3.yAxis) or Vector3.zAxis
		return signe == "-" and -w or w
	end
	local n = {}
	for morceau in string.gmatch((string.gsub(v, "[%[%]%(%){}]", " ")), "[^,;%s]+") do
		local x = tonumber(morceau)
		if x then table.insert(n, x) end
	end
	if #n == 3 then return Vector3.new(n[1], n[2], n[3]) end
	return nil
end

-- position de l'oreille du joueur (son perso, sinon la caméra)
local function oreille()
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	if hrp then return hrp.Position end
	local cam = workspace.CurrentCamera
	return cam and cam.CFrame.Position or nil
end

-- un son du lobby joué « depuis » le portail : plus faible de loin, rien au-delà de DISTANCE_SON
local function sonPortail(v, nom, vitesse, volume)
	if not SONS_PORTAIL or not v then return end
	local o = oreille()
	local d = o and (o - v.centre).Magnitude or 0
	local k = math.clamp(1 - (d - 30) / (DISTANCE_SON - 30), 0, 1)
	if k < 0.03 then return end
	pcall(S.son, nom, vitesse, (volume or 0.6) * k)
end

---------------------------------------------------------------------------
-- LES RONDS AU SOL
---------------------------------------------------------------------------
local function construireRond(r)
	local D, coul = r.R * 2, r.couleur
	local k = 1 / 1.36                        -- diamètre du rond dans l'image (le reste = le halo)
	local Dc = D / k
	local px = D * PPS_ROND                   -- diamètre du rond en pixels
	local plan = plaque("Rond_" .. r.def.zone, repereSol(r.centre + Vector3.new(0, 0.06, 0), r.versStand), Vector3.new(Dc, Dc, 0.05), dossier)
	local g = surface(plan, PPS_ROND, 0.95)
	r.gui, r.k = g, k
	if r.leger then
		-- (v5) l'anneau lumineux, le cercle champagne et le cœur clair sont MODÉLISÉS : le code n'ajoute que la vie.
		-- Le cœur s'éclaire un peu (teinte du stand) à l'approche, une onde fine part de l'anneau.
		r.fond = disque(g, k * 0.8, coul, 0.95, 2)
		r.vague, r.traitVague = anneau(g, k, math.max(2, px * 0.012), coul, 0.5, 3)
		-- le nom du menu en capitales graphite sur le cœur clair, un filet de lumière dessous
		local groupe = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1, ZIndex = 6 }, g)
		r.echelle = nouveau("UIScale", { Scale = 1 }, groupe)
		texte(groupe, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(k * 0.58, k * 0.11),
			Text = r.def.nom, TextColor3 = GRAPHITE, FontFace = POLICE_TITRE, ZIndex = 7 }, 0)
		local f = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.56), Size = UDim2.new(k * 0.3, 0, 0, math.max(2, px * 0.012)),
			BackgroundColor3 = coul, BorderSizePixel = 0, ZIndex = 7 }, groupe)
		nouveau("UIGradient", { Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.2, 0), NSK(0.8, 0), NSK(1, 1) }) }, f)
	else
	-- halo doux (3 disques très transparents)
	r.halos = { disque(g, 1, coul, 0.94, 1), disque(g, 0.9, coul, 0.91, 1), disque(g, 0.8, coul, 0.87, 1) }
	-- centre teinté, vague qui s'élargit, anneau principal (avec un reflet blanc qui tourne), filet blanc intérieur
	r.fond = disque(g, k * 0.86, coul, 0.8, 2)
	r.vague, r.traitVague = anneau(g, k, math.max(2, px * 0.02), coul, 0.5, 3)
	local _, trait = anneau(g, k, math.max(4, px * 0.065), BLANC, 0, 4)
	r.trait = trait
	r.reflet = nouveau("UIGradient", { Color = ColorSequence.new({ CSK(0, coul), CSK(0.4, coul), CSK(0.5, coul:Lerp(BLANC, 0.85)), CSK(0.6, coul),
		CSK(1, coul) }) }, trait)
	anneau(g, k * 0.84, math.max(2, px * 0.012), BLANC, 0.35, 4)
	-- motif qui tourne : 12 tirets juste à l'intérieur de l'anneau
	local motif = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(k * 0.93, k * 0.93),
		BackgroundTransparency = 1, ZIndex = 5 }, g)
	local clair = coul:Lerp(BLANC, 0.45)
	for i = 0, 11 do
		local a = math.rad(i * 30)
		local tiret = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + 0.47 * math.cos(a), 0.5 + 0.47 * math.sin(a)),
			Size = UDim2.fromScale(0.1, 0.028), Rotation = i * 30 + 90, BackgroundColor3 = clair, BackgroundTransparency = 0.15, BorderSizePixel = 0,
			ZIndex = 5 }, motif)
		nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, tiret)
	end
	r.motif = motif
	-- icône + nom du menu (un groupe qui « saute » quand on marche dessus)
	local groupe = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1, ZIndex = 6 }, g)
	r.echelle = nouveau("UIScale", { Scale = 1 }, groupe)
	local okIcone = pcall(S.iconeMenu, groupe, r.def.menu, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.4),
		Size = UDim2.fromScale(k * 0.34, k * 0.34), ZIndex = 6 })
	texte(groupe, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, okIcone and 0.62 or 0.5), Size = UDim2.fromScale(k * 0.74, k * 0.15),
		Text = r.def.nom, FontFace = POLICE_TITRE, ZIndex = 7 }, math.max(2, px * 0.012))
	end
	-- petites étincelles qui montent du rond
	local base = plaque("Particules_" .. r.def.zone, CFrame.new(r.centre + Vector3.new(0, 0.12, 0)), Vector3.new(D * 0.72, 0.1, D * 0.72), dossier)
	r.emetteur = nouveau("ParticleEmitter", {
		Texture = TEXTURE_ETINCELLE, Rate = 3, Lifetime = NumberRange.new(1.3, 2.3), Speed = NumberRange.new(1.4, 2.8),
		SpreadAngle = Vector2.new(6, 6), EmissionDirection = Enum.NormalId.Top, Shape = Enum.ParticleEmitterShape.Box,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Size = NumberSequence.new({ NSK(0, 0.05), NSK(0.25, 0.26), NSK(1, 0) }),
		Transparency = NumberSequence.new({ NSK(0, 0.2), NSK(0.7, 0.35), NSK(1, 1) }),
		Color = ColorSequence.new(coul:Lerp(BLANC, 0.35), coul), LightEmission = 1, LightInfluence = 0,
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-90, 90), Drag = 0.6, ZOffset = 0.2,
	}, base)
	-- flèche qui flotte au-dessus (v5 : un chevron fin, lumineux, à la couleur de la zone ; plus de contour noir)
	if FLECHE_RONDS then
		local bb = nouveau("BillboardGui", { Name = "Fleche", Size = UDim2.fromScale(1.3, 1.3), StudsOffset = Vector3.new(0, 4.4, 0), LightInfluence = 0,
			Brightness = 0.95, MaxDistance = 140, AlwaysOnTop = false, Active = false, Adornee = base }, base)
		for _, sens in ipairs({ -1, 1 }) do
			local barre = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + sens * 0.16, 0.42),
				Size = UDim2.fromScale(0.48, 0.09), Rotation = -sens * 45, BackgroundColor3 = coul:Lerp(BLANC, 0.25), BorderSizePixel = 0 }, bb)
			nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, barre)
		end
		r.fleche = bb
	end
end

local function poserRond(def, marqueurs, versPlace)
	local m = marqueurs:FindFirstChild("Rond_" .. def.zone)
	local centre, D
	if m and m:IsA("BasePart") then
		centre = Vector3.new(m.Position.X, m.Position.Y + m.Size.Y / 2, m.Position.Z)
		D = math.max(m.Size.X, m.Size.Z)
	else
		-- secours (lobby v2) : un rond sur le marqueur de la zone (posé au sol, devant le stand)
		m = nil
		local z = marqueurs:FindFirstChild("Marqueur_Zone_" .. def.zone)
		if not (z and z:IsA("BasePart")) then return nil end
		centre = z.Position
		D = DIAMETRE_SECOURS
	end
	D = math.clamp(D, 4, 12)
	local c = m and m:GetAttribute("Couleur")
	-- (v5) rond modélisé (lobby v5, sur son marqueur) : dessin léger ; rond de secours ou lobby v4 : dessin complet
	local dessin = m and m:GetAttribute("Dessin")
	local leger = m ~= nil and (dessin == "leger" or (dessin ~= "complet" and versionLobby() >= 5))
	local r = { def = def, centre = centre, R = D / 2, couleur = typeof(c) == "Color3" and c or def.couleur, leger = leger,
		versStand = centre - versPlace, dedans = false, proche = false, allume = 0, salve = -10, phase = hasard:NextNumber(0, 6) }
	construireRond(r)
	return r
end

local function animerRond(r, t)
	local a = r.allume
	local s = 0.5 + 0.5 * math.sin(t * 2.4 + r.phase)
	if r.leger then
		-- (v5) seulement le cœur qui s'éclaire à l'approche (l'anneau modélisé brille tout seul)
		r.fond.BackgroundTransparency = 0.95 - 0.03 * s - 0.2 * a
	else
		r.trait.Transparency = math.max(0, (1 - a) * (0.22 - 0.2 * s))
		r.reflet.Rotation = (t * 80 + r.phase * 57) % 360
		r.motif.Rotation = (t * (18 + 40 * a)) % 360
		local hT = 0.94 - 0.03 * s - 0.06 * a
		r.halos[1].BackgroundTransparency = hT
		r.halos[2].BackgroundTransparency = hT - 0.03
		r.halos[3].BackgroundTransparency = hT - 0.07
		r.fond.BackgroundTransparency = 0.82 - 0.06 * s - 0.14 * a
	end
	local p = (t * (0.5 + 0.7 * a) + r.phase) % 1
	local tv = r.k * (1 + 0.3 * p)
	r.vague.Size = UDim2.fromScale(tv, tv)
	r.traitVague.Transparency = 0.3 + 0.7 * p
	-- l'icône et le nom sautent un peu quand on vient de marcher dessus
	local u = (t - r.salve) / 0.4
	r.echelle.Scale = (u >= 0 and u < 1) and (1 + 0.2 * math.sin(math.pi * u)) or 1
	local br = r.leger and (0.8 + 0.08 * s + 0.25 * a) or (0.85 + 0.15 * s + 0.5 * a) -- (2026-12-23) moins éblouissant
	if math.abs(br - r.gui.Brightness) > 0.03 then r.gui.Brightness = br end
	if r.fleche then
		r.fleche.StudsOffset = Vector3.new(0, 4.3 + 0.35 * math.sin(t * (3 + 2 * a) + r.phase), 0)
		r.fleche.Enabled = a < 0.5
	end
	local rate = 3 + 9 * a
	if math.abs(r.emetteur.Rate - rate) > 0.5 then r.emetteur.Rate = rate end
end

-- on vient de marcher (ou de glisser) sur un rond : son menu s'ouvre
local function entrerRond(r)
	r.salve = os.clock()
	if r.emetteur then r.emetteur:Emit(14) end
	if not ctx.dansLobby() then return end
	-- inscrit et vote en cours : l'écran du vote passe devant, pas de menu
	if ctx.enAttente() and ReplicatedStorage:GetAttribute("Etat") == "Vote" then return end
	-- une ouverture de caisse est à l'écran : on ne la coupe pas
	local ouv = ctx.modules.Ouverture
	if ouv and type(ouv.enCours) == "function" then
		local ok, oc = pcall(ouv.enCours)
		if ok and oc then return end
	end
	-- (LOBBY v4) la vitrine d'armes est ouverte : on ne la coupe pas non plus
	local vit = ctx.modules.Vitrine
	if vit and type(vit.estOuverte) == "function" then
		local ok, oc = pcall(vit.estOuverte)
		if ok and oc then return end
	end
	if P.ouvert() == r.def.menu then return end
	if type(P.existe) == "function" and not P.existe(r.def.menu) then return end
	ctx.ouvrir(r.def.menu) -- (Panneaux joue le petit son « Ouvrir »)
end

---------------------------------------------------------------------------
-- LES TOURBILLONS DES PORTAILS
---------------------------------------------------------------------------
local function peindreVortex(v, pal)
	local cb = { pal[1], pal[1]:Lerp(pal[2], 0.6), pal[2], pal[2]:Lerp(pal[3], 0.6), pal[3] }
	for i, b in ipairs(v.bandes) do b.cadre.BackgroundColor3 = cb[i] end
	for _, sg in ipairs(v.segments) do sg.cadre.BackgroundColor3 = pal[3]:Lerp(pal[4], sg.u) end
	v.traitHalo.Color = pal[2]
	v.reflet.Color = ColorSequence.new({ CSK(0, pal[2]), CSK(0.4, pal[2]), CSK(0.5, pal[4]), CSK(0.6, pal[2]), CSK(1, pal[2]) })
	for _, c in ipairs(v.cercles) do c.trait.Color = pal[4] end
	for _, gr in ipairs(v.grains) do gr.cadre.BackgroundColor3 = pal[4] end
	v.lueur.BackgroundColor3 = pal[3]
	v.coeur.BackgroundColor3 = pal[4]
	v.flash.BackgroundColor3 = pal[4]
	v.lumiere.Color = pal[2]
	v.emetteur.Color = ColorSequence.new(pal[3], pal[4])
end

local function construireVortex(v)
	local D = v.D
	local plan = plaque("Vortex_" .. v.cle, repereVertical(v.centre, v.n), Vector3.new(D, D, 0.05), dossier)
	local g = surface(plan, PPS_VORTEX, 0.95)
	local px = D * PPS_VORTEX
	v.gui = g
	-- le tunnel : 5 disques du bord (sombre) au centre (clair), chacun avec une ombre qui tourne
	v.bandes = {}
	for i, tl in ipairs({ 1, 0.8, 0.62, 0.45, 0.3 }) do
		local b = disque(g, tl, BLANC, 0.08, 1)
		local gr = nouveau("UIGradient", { Color = ColorSequence.new({ CSK(0, BLANC), CSK(0.5, Color3.fromRGB(196, 196, 196)), CSK(1, BLANC) }) }, b)
		v.bandes[i] = { cadre = b, grad = gr }
	end
	-- les bras de la spirale (2 couches qui tournent à des vitesses différentes)
	v.couches, v.segments = {}, {}
	for c = 1, 2 do
		local couche = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1, ZIndex = 2 }, g)
		v.couches[c] = couche
		for b = 0, 2 do
			for j = 1, 10 do
				local u = j / 11
				local rayon = 0.47 * (1 - u) ^ 0.8
				local ang = b * (2 * math.pi / 3) + u * 4.4 + (c - 1) * 1.05
				local long = (c == 1 and 0.11 or 0.075) * (1 - 0.55 * u)
				local seg = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.fromScale(0.5 + rayon * math.cos(ang), 0.5 + rayon * math.sin(ang)),
					Size = UDim2.fromScale(long, (c == 1 and 0.024 or 0.016) * (1 - 0.4 * u)),
					Rotation = math.deg(ang) + 122, BackgroundColor3 = BLANC, BackgroundTransparency = 0.6 - 0.45 * u, BorderSizePixel = 0,
					ZIndex = 2 }, couche)
				nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, seg)
				table.insert(v.segments, { cadre = seg, u = u })
			end
		end
	end
	-- le bord : une lueur + un liseré avec un reflet qui fait le tour
	v.halo, v.traitHalo = anneau(g, 0.93, math.max(3, px * 0.035), BLANC, 0.55, 3)
	local _, rim = anneau(g, 0.93, math.max(2, px * 0.022), BLANC, 0, 3)
	v.reflet = nouveau("UIGradient", {}, rim)
	-- 2 cercles aspirés vers le centre
	v.cercles = {}
	for i = 1, 2 do
		local f, tr = anneau(g, 0.9, math.max(2, px * 0.012), BLANC, 1, 4)
		v.cercles[i] = { cadre = f, trait = tr, decal = (i - 1) * 0.5 }
	end
	-- 16 grains qui tournent en tombant vers le centre
	v.grains = {}
	for i = 1, 16 do
		v.grains[i] = { cadre = disque(g, 0.03, BLANC, 1, 5), a0 = hasard:NextNumber(0, math.pi * 2), ph = hasard:NextNumber(), vit = hasard:NextNumber(0.45, 0.85) }
	end
	-- le coeur lumineux qui bat, et l'éclair blanc quand quelqu'un entre (ou quand l'iris s'ouvre)
	v.lueur = disque(g, 0.42, BLANC, 0.72, 6)
	v.coeur = disque(g, 0.2, BLANC, 0.35, 6)
	v.flash = disque(g, 1, BLANC, 1, 7)
	-- en 3D : une lumière, et des étincelles aspirées dans le tourbillon
	v.lumiere = nouveau("PointLight", { Range = math.min(24, D * 1.5), Brightness = 1, Shadows = false }, plan)
	local aspi = plaque("Aspiration_" .. v.cle, repereVertical(v.centre + v.n * 0.7, v.n), Vector3.new(D * 0.95, D * 0.95, 0.5), dossier)
	v.emetteur = nouveau("ParticleEmitter", {
		Texture = TEXTURE_ETINCELLE, Rate = 10, Lifetime = NumberRange.new(1.2, 1.6), Speed = NumberRange.new(D * 0.26, D * 0.34),
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
		Size = NumberSequence.new({ NSK(0, 0.1), NSK(0.3, 0.32), NSK(1, 0.04) }),
		Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.2, 0.1), NSK(1, 0.7) }),
		LightEmission = 1, LightInfluence = 0, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120), ZOffset = 0.3,
	}, aspi)
	v.pal = PALETTES[v.cle == "jouer" and "jouer" or "ferme"]
	peindreVortex(v, v.pal)
end

local function poserPortail(cle, marqueurs, versPlace)
	local volume = marqueurs:FindFirstChild(cle == "jouer" and "Portail_Jouer" or "Portail_Classe")
	local mv = marqueurs:FindFirstChild(cle == "jouer" and "Portail_Jouer_Vortex" or "Portail_Classe_Vortex")
	local v = { cle = cle, volume = (volume and volume:IsA("BasePart")) and volume or nil, dedans = false, dernier = -10, flashT = -10,
		phase = hasard:NextNumber(0, 10), temps = 0, voyantFlash = -10, chocT = -10 }
	-- (v4) la barrière du portail PLAY (serveur) : fermé, on « toque » en arrivant contre elle (le seuil est derrière)
	local bar = cle == "jouer" and marqueurs:FindFirstChild("Portail_Jouer_Barriere") or nil
	if bar and bar:IsA("BasePart") then v.barriere = bar end
	if mv and mv:IsA("BasePart") then
		-- lobby v3 / v4 : le plan du vortex couvre l'ouverture
		local pos, n, w, h = lirePlan(mv, versPlace)
		v.D, v.n, v.centre = math.min(w, h), n, pos + n * 0.12
	elseif v.volume then
		-- secours (lobby v2) : un rond posé sur la face du volume côté place, le bas au niveau du bas du volume
		local pos, n, w, h, ep = lirePlan(v.volume, versPlace)
		local D = math.min(w * 0.96, h * 1.75)
		v.D, v.n, v.centre = D, n, pos + n * (ep / 2 + 0.06) + Vector3.new(0, (D - h) / 2, 0)
	else
		return nil
	end
	if v.D >= 1 then construireVortex(v) end
	return v
end

local function animerVortex(v, t, dt)
	-- couleurs (et éclat de l'image) : fondu doux vers la palette voulue
	if v.melange then
		local m = v.melange
		local u = math.min(1, (t - m.t0) / m.duree)
		v.pal = melanger(m.de, m.vers, u)
		peindreVortex(v, v.pal)
		v.gui.Brightness = m.b0 + (m.b1 - m.b0) * u
		if u >= 1 then v.melange = nil end
	end
	local ferme = v.cible == "ferme"
	-- temps propre : le tourbillon accélère (match en cours) ou ralentit (fermé) sans à-coup
	v.temps += dt * (ferme and 0.2 or (v.cible == "direct" and 1.5 or 1))
	local tp = v.temps + v.phase
	for i, b in ipairs(v.bandes) do
		b.grad.Rotation = (tp * (i % 2 == 0 and -50 or 35) * (1 + i * 0.15)) % 360
	end
	v.couches[1].Rotation = -(tp * 40) % 360
	v.couches[2].Rotation = -(tp * 75) % 360
	v.reflet.Rotation = (tp * 120) % 360
	for _, c in ipairs(v.cercles) do
		local p = (tp * 0.6 + c.decal) % 1
		local tl = 0.9 - 0.82 * p
		c.cadre.Size = UDim2.fromScale(tl, tl)
		c.trait.Transparency = ferme and 1 or (1 - 0.75 * math.sin(math.pi * p))
	end
	for _, gr in ipairs(v.grains) do
		if ferme then
			if gr.cadre.Visible then gr.cadre.Visible = false end
		else
			local p = (tp * gr.vit + gr.ph) % 1
			local rayon = 0.46 * (1 - p) ^ 1.25
			local ang = gr.a0 - p * 2.6
			local tl = 0.034 * (1 - 0.55 * p)
			gr.cadre.Visible = true
			gr.cadre.Position = UDim2.fromScale(0.5 + rayon * math.cos(ang), 0.5 + rayon * math.sin(ang))
			gr.cadre.Size = UDim2.fromScale(tl, tl)
			gr.cadre.BackgroundTransparency = p < 0.15 and (1 - p / 0.15 * 0.8) or (0.2 + 0.8 * ((p - 0.15) / 0.85) ^ 2)
		end
	end
	local s = 0.5 + 0.5 * math.sin(tp * 3.2)
	local tc = 0.18 + 0.05 * s
	v.coeur.Size = UDim2.fromScale(tc, tc)
	local tl = 0.38 + 0.08 * s
	v.lueur.Size = UDim2.fromScale(tl, tl)
	-- éclair quand on entre (ou quand l'iris s'ouvre)
	local u = (t - v.flashT) / 0.55
	local enFlash = u >= 0 and u < 1
	v.flash.BackgroundTransparency = enFlash and (0.1 + 0.9 * u) or 1
	if not ferme then
		v.lumiere.Brightness = 0.8 + 0.3 * s + (enFlash and (1 - u) * 2.5 or 0)
	end
end

---------------------------------------------------------------------------
-- L'IRIS DU PORTAIL PLAY (lobby v4) : 6 lames qui bouchent l'ouverture hors match et se retirent au match
---------------------------------------------------------------------------
local function poseDe(inst)
	if inst:IsA("BasePart") then return inst.CFrame end
	return inst:GetPivot()
end

-- une lame (Part ou Model du lobby) ; mk = son Marqueur_Pivot_Lame_i (nil = secours : elle glisse vers le bord et
-- s'efface). Attributs du marqueur (posés par l'installeur du lobby v4) : OuvertureAxe (axe de rotation, repère du
-- marqueur ; défaut = son axe Y), OuvertureAngle (degrés), OuvertureDeplacement (studs, repère du marqueur ; un
-- nombre seul = vers le bord du portail), OuvertureDuree (s), OuvertureDecalage (s, départ dans la cascade ; 0 =
-- automatique). Lobby v4 : axe Y du pivot, +50 degrés, 0,9 s, décalage 0.
local function nouvelleLame(inst, mk, index, v)
	local cf0 = poseFermee[inst]
	if not cf0 then
		cf0 = poseDe(inst)
		poseFermee[inst] = cf0
	end
	local l = { inst = inst, index = index, k = 0, cf0 = cf0, angle = 0 }
	-- vers le bord du portail (dans le plan de l'ouverture), depuis le centre
	local radial = cf0.Position - v.centre
	radial -= v.n * radial:Dot(v.n)
	local versBord = radial.Magnitude > 0.05 and radial.Unit or Vector3.zero
	if mk then
		local P0 = mk.CFrame
		l.P0, l.rel = P0, P0:ToObjectSpace(cf0)
		local axe = lireVecteur(mk:GetAttribute("OuvertureAxe")) or Vector3.yAxis
		l.axe = axe.Magnitude > 1e-3 and axe.Unit or Vector3.yAxis
		-- garde-fou : une lame d'iris tourne autour d'un axe perpendiculaire au portail (lobby v4 : vers la place). Si
		-- le marqueur est mal orienté (UpVector pas posé), on prend la normale du portail, vers la place.
		if math.abs(P0:VectorToWorldSpace(l.axe):Dot(v.n)) < 0.7 then
			warn("[LOBBY] iris : axe du marqueur " .. mk.Name .. " pas perpendiculaire au portail, normale du portail prise")
			l.axe = P0:VectorToObjectSpace(v.n)
		end
		l.angle = tonumber(mk:GetAttribute("OuvertureAngle")) or 0
		local brut = mk:GetAttribute("OuvertureDeplacement")
		local dep = lireVecteur(brut)
		if not dep and tonumber(brut) then dep = P0:VectorToObjectSpace(versBord * tonumber(brut)) end
		if dep and dep.Magnitude > 1e-3 then l.dep = dep end
		l.duree = tonumber(mk:GetAttribute("OuvertureDuree"))
		-- (un décalage de 0, comme posé par le lobby v4, = la cascade automatique du code : DECALAGE_LAME)
		local dec = tonumber(mk:GetAttribute("OuvertureDecalage"))
		if dec and dec > 0 then l.decalage = dec end
	end
	if not l.P0 or (math.abs(l.angle) < 0.01 and not l.dep) then
		-- secours : pas de mouvement connu -> elle glisse un peu vers le bord et s'efface (chez ce joueur)
		l.fondu = true
		l.glisse = versBord * math.clamp(v.D * 0.15, 0.5, 2)
		l.parts = {}
		if inst:IsA("BasePart") then table.insert(l.parts, inst) end
		for _, d in ipairs(inst:GetDescendants()) do
			if d:IsA("BasePart") then table.insert(l.parts, d) end
		end
	end
	l.duree = math.clamp(l.duree or DUREE_LAME, 0.15, 3)
	l.decalage = math.clamp(l.decalage or (index - 1) * DECALAGE_LAME, 0, 3)
	return l
end

-- pose une lame à la fraction k de son ouverture (0 = fermée, 1 = ouverte ; un peu plus de 1 = elle dépasse)
local function poserLame(l, k)
	l.k = k
	local inst = l.inst
	if not inst.Parent then return end
	local cf
	if l.fondu then
		local u = math.clamp(k, 0, 1)
		cf = CFrame.new(l.glisse * u) * l.cf0
		for _, p in ipairs(l.parts) do p.LocalTransparencyModifier = u end
	else
		cf = l.P0
		if l.dep then cf = cf * CFrame.new(l.dep * k) end
		if l.angle ~= 0 then cf = cf * CFrame.fromAxisAngle(l.axe, math.rad(l.angle * k)) end
		cf = cf * l.rel
	end
	if inst:IsA("BasePart") then inst.CFrame = cf else inst:PivotTo(cf) end
end

-- les lames du portail PLAY (index = pièces du lobby dont le nom commence par « Portail_Jouer », hors marqueurs)
local function construireIris(v, visuels, marqueurs)
	local lames, vus = {}, {}
	for _, mk in ipairs(marqueurs:GetChildren()) do
		local i = tonumber(string.match(mk.Name, "^Marqueur_Pivot_Lame_(%d+)$"))
		if mk:IsA("BasePart") and i then
			local nom = mk:GetAttribute("Lame")
			if tonumber(nom) then nom = "Portail_Jouer_Lame_" .. tostring(tonumber(nom)) end
			if type(nom) ~= "string" or nom == "" then nom = "Portail_Jouer_Lame_" .. i end
			for _, inst in ipairs(visuels[nom] or {}) do
				if not vus[inst] then
					vus[inst] = true
					table.insert(lames, nouvelleLame(inst, mk, i, v))
				end
			end
		end
	end
	-- des lames sans marqueur de pivot (secours)
	for nom, liste in pairs(visuels) do
		local i = tonumber(string.match(nom, "^Portail_Jouer_Lame_(%d+)$"))
		for _, inst in ipairs(i and liste or {}) do
			if not vus[inst] then
				vus[inst] = true
				table.insert(lames, nouvelleLame(inst, nil, i, v))
			end
		end
	end
	if #lames == 0 then return nil end
	table.sort(lames, function(a, b) return a.index < b.index end)
	-- le tourbillon est-il DEVANT les lames ? (s'il est dans leur plan ou devant, on le cache derrière l'iris fermé)
	local devant = false
	for _, l in ipairs(lames) do
		if (l.cf0.Position - v.centre):Dot(v.n) < 0.05 then devant = true end
	end
	local cacher = VORTEX_CACHE_FERME
	if cacher == nil then cacher = devant end
	return { lames = lames, cible = 0, anim = nil, cacheVortex = cacher }
end

-- courbes : ouverture = départ vif (le ressort se détend), arrivée avec un petit dépassement (~4 %, dans le
-- cadre) ; fermeture = elles accélèrent, claquent, un tout petit rebond
local function courbeOuvre(u)
	local x = u - 1
	return 1 + 2 * x * x * x + x * x
end
local function courbeFerme(u)
	if u < 0.85 then return (u / 0.85) ^ 2 end
	return 1 - 0.035 * math.sin(math.pi * (u - 0.85) / 0.15)
end

-- vrai si l'iris est au repos, fermé (rien à animer derrière)
local function irisDort(ir)
	return ir.cible == 0 and ir.anim == nil and ir.frisson == nil and not ir.choc
end

-- lance l'ouverture (ouvrir = true) ou la fermeture ; instantane = posé tout de suite, sans son ni effet
local function lancerIris(v, ouvrir, instantane)
	local ir = v.iris
	if not ir then return end
	local cible = ouvrir and 1 or 0
	ir.cible = cible
	ir.frisson, ir.decompte, ir.choc = nil, nil, nil
	if instantane or not IRIS then
		ir.anim = nil
		for _, l in ipairs(ir.lames) do poserLame(l, cible) end
		if v.gui and ir.cacheVortex then v.gui.Enabled = ouvrir end
		return
	end
	local fact = ouvrir and 1 or FACTEUR_FERMETURE
	local decMax = 0
	for _, l in ipairs(ir.lames) do decMax = math.max(decMax, l.decalage) end
	local fin, clac = 0, 0
	local ordre = {}
	for _, l in ipairs(ir.lames) do
		l.k0 = l.k
		l.debut = (ouvrir and (DECLIC + l.decalage) or (decMax - l.decalage)) * fact
		l.dur = l.duree * fact
		l.parti = false
		fin = math.max(fin, l.debut + l.dur)
		clac = math.max(clac, l.debut + 0.85 * l.dur)
		table.insert(ordre, l)
	end
	-- une note par lame, dans l'ordre où elles partent (la, si, do#, ré, mi, fa#)
	table.sort(ordre, function(a, b) return a.debut < b.debut end)
	local n, vues = 0, {}
	for _, l in ipairs(ordre) do
		-- (une lame en plusieurs morceaux : une seule note)
		if vues[l.index] then
			l.note = nil
		else
			vues[l.index] = true
			n += 1
			l.note = GAMME[math.min(n, #GAMME - 1)]
		end
	end
	local t = os.clock()
	-- un joueur inscrit part dans l'arène au début du match : pas de son (il serait coupé au milieu)
	local muet = ouvrir and joueur:GetAttribute("Pret") == true
	ir.anim = { ouvrir = ouvrir, t0 = t, fin = fin, clac = clac, muet = muet }
	v.voyantFlash = t
	-- (tourbillon DEVANT les lames : caché pendant qu'elles bougent, il apparaît à l'éclat)
	if v.gui and ir.cacheVortex then v.gui.Enabled = false end
	if not muet then
		if ouvrir then
			sonPortail(v, "Caisse_Pop", 0.92, 0.5)   -- le déclic : le verrou saute
		else
			sonPortail(v, "Fermer", 0.9, 0.75)       -- souffle qui descend
		end
	end
end

-- l'éclat de l'ouverture : flash du tourbillon, souffle de particules vers la place, lumière, note aiguë
local function eclatOuverture(v)
	local t = os.clock()
	v.flashT, v.voyantFlash = t, t
	if v.gui and v.iris and v.iris.cacheVortex then v.gui.Enabled = v.cible ~= "ferme" end
	if v.emetteur then
		v.emetteur.Enabled = v.cible ~= "ferme"
		v.emetteur:Emit(30)
	end
	if v.lumiere then v.lumiere.Enabled = v.cible ~= "ferme" end
	if v.souffle then v.souffle:Emit(45) end
	if ecran then ecran.popT = t end
	local a = v.iris and v.iris.anim
	if not (a and a.muet) then sonPortail(v, "Fente_Note", GAMME[#GAMME], 0.45) end
end

-- à chaque image (même hors de la vue : la fin doit tomber juste) : lames, cascade, éclat, décompte, choc
local function animerIris(v, t)
	local ir = v.iris
	local a = ir.anim
	if a then
		local tau = t - a.t0
		for _, l in ipairs(ir.lames) do
			local u = math.clamp((tau - l.debut) / l.dur, 0, 1)
			if u > 0 and not l.parti then
				l.parti = true
				if a.ouvrir and not a.muet and l.note then sonPortail(v, "Fente_Note", l.note, 0.32) end
			end
			local p = a.ouvrir and courbeOuvre(u ^ 1.3) or courbeFerme(u)
			poserLame(l, l.k0 + (ir.cible - l.k0) * p)
		end
		if a.ouvrir then
			if not a.vwoum and tau >= a.fin - 0.45 then
				a.vwoum = true
				if not a.muet then sonPortail(v, "Portail", 1, 0.7) end -- son « fwoump » tombe sur l'éclat
			end
			if not a.eclat and tau >= a.fin - 0.06 then
				a.eclat = true
				eclatOuverture(v)
			end
		elseif not a.clonk and tau >= a.clac then
			a.clonk = true
			v.voyantFlash = t
			sonPortail(v, "Manche", 0.78, 0.45) -- les lames se rejoignent : « clonk »
		end
		if tau >= a.fin then
			ir.anim = nil
			for _, l in ipairs(ir.lames) do poserLame(l, ir.cible) end
			if v.gui and ir.cacheVortex then v.gui.Enabled = ir.cible ~= 0 end
		end
		return
	end
	if ir.cible ~= 0 then return end
	-- fermé : fin du vote (3 dernières secondes) = tic, tic, tic et les lames frémissent ; on fonce dedans = choc
	local reste = 0
	if ReplicatedStorage:GetAttribute("Etat") == "Vote" and forcer == nil then
		reste = (tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0) - workspace:GetServerTimeNow()
	end
	local frisson = 0
	if reste > 0 and reste <= FRISSON_S then
		ir.frisson = 1 - reste / FRISSON_S
		local n = math.ceil(reste)
		if ir.decompte ~= n then
			ir.decompte = n
			v.voyantFlash = t
			sonPortail(v, "Roulette_Tic", 1 + (FRISSON_S - n) * 0.12, 1)
		end
		frisson = 0.006 + 0.012 * ir.frisson
	elseif ir.frisson then
		ir.frisson, ir.decompte = nil, nil
	end
	local uc = (t - v.chocT) / 0.4
	local choc = (uc >= 0 and uc < 1) and 0.03 * math.sin(math.pi * uc) * (1 - uc) or 0
	ir.choc = choc > 0 or nil
	if frisson > 0 or choc > 0 or ir.bouge then
		ir.bouge = frisson > 0 or choc > 0
		for i, l in ipairs(ir.lames) do
			local k = choc * (1 + 0.3 * math.sin(i * 2.1)) + frisson * (0.5 + 0.5 * math.sin(t * 46 + i * 1.7))
			poserLame(l, ir.bouge and k or 0)
		end
	end
end

---------------------------------------------------------------------------
-- LE VOYANT D'ÉTAT (Portail_Jouer_Voyant : pièce du lobby qu'on colore, ou emplacement invisible où l'on dessine
-- une lampe) ; rouge = fermé, orange = vote, vert = ouvert
---------------------------------------------------------------------------
local function poserVoyants(v, pieces, versPlace)
	local liste = {}
	for _, p in ipairs(pieces) do
		if p:IsA("BasePart") then
			if p.Transparency >= 0.9 then
				-- emplacement : une lampe ronde dessinée sur sa face avant
				local pos, n, w, h = lirePlan(p, versPlace)
				local d = math.clamp(math.min(w, h), 0.5, 4)
				local plan = plaque("Voyant", repereVertical(pos + n * 0.06, n), Vector3.new(d, d, 0.05), dossier)
				local g = surface(plan, math.clamp(160 / d, 24, 100), 1.05)
				disque(g, 1, FOND, 0, 1) -- (v5) monture graphite, liseré champagne
				anneau(g, 0.94, math.max(1.5, d * 2), CHAMPAGNE, 0.15, 2)
				local lampe = disque(g, 0.78, VOYANT.ferme, 0, 2)
				local reflet = disque(g, 0.26, BLANC, 0.4, 3)
				reflet.Position = UDim2.fromScale(0.38, 0.36)
				table.insert(liste, { lampe = lampe, pos = pos })
			else
				p.Material = Enum.Material.Neon
				table.insert(liste, { part = p, pos = p.Position })
			end
		end
	end
	if #liste == 0 then return end
	v.voyants = liste
	local support = plaque("LumiereVoyant", CFrame.new(liste[1].pos + v.n * 0.6), Vector3.new(0.2, 0.2, 0.2), dossier)
	v.lumiereVoyant = nouveau("PointLight", { Range = 9, Brightness = 1.2, Shadows = false, Color = VOYANT.ferme }, support)
end

local function animerVoyants(v, t)
	local base, eclat
	if v.cible ~= nil and v.cible ~= "ferme" then
		base = v.cle == "jouer" and VOYANT.direct or VOYANT.classe
		eclat = 0.85 + 0.15 * math.sin(t * 2)
	elseif v.cle == "jouer" and ReplicatedStorage:GetAttribute("Etat") == "Vote" and forcer == nil then
		base = VOYANT.vote
		eclat = ((t * 1.6) % 1 < 0.6) and 1 or 0.35       -- clignote : ça va ouvrir
	else
		base = VOYANT.ferme
		eclat = 0.62 + 0.38 * math.sin(t * 2.2)           -- respire doucement : c'est fermé
	end
	local c = base:Lerp(Color3.new(0, 0, 0), (1 - eclat) * 0.5)
	local uf = (t - v.voyantFlash) / 0.35
	if uf >= 0 and uf < 1 then c = c:Lerp(BLANC, 0.75 * (1 - uf)) end
	local uc = (t - v.chocT) / 0.5
	if uc >= 0 and uc < 1 then c = VOYANT.ferme:Lerp(BLANC, 0.5 * (1 - uc) * ((uc * 6) % 1 < 0.5 and 1 or 0)) end
	for _, vo in ipairs(v.voyants or {}) do
		if vo.part then
			if vo.part.Parent then vo.part.Color = c end
		else
			vo.lampe.BackgroundColor3 = c
		end
	end
	if v.lumiereVoyant then
		v.lumiereVoyant.Color = c
		v.lumiereVoyant.Brightness = 0.3 + 0.7 * eclat
	end
	-- (v4) la lampe de la chambre (Lumiere_Portail_Jouer) : elle éclaire les lames de la couleur de l'état, et
	-- jaillit à l'ouverture
	if v.lumiereChambre then
		local ue = (t - (v.flashT or -10)) / 0.8
		local jet = (ue >= 0 and ue < 1) and (1 - ue) * 3 or 0
		v.lumiereChambre.Color = c
		v.lumiereChambre.Brightness = 0.35 + 0.55 * eclat + 0.6 * jet
	end
end

-- (v4) la lampe de la chambre du portail PLAY (marqueur Lumiere_Portail_Jouer, attribut Portee)
local function poserLumiereChambre(v, marqueurs)
	local mk = marqueurs:FindFirstChild("Lumiere_" .. (v.cle == "jouer" and "Portail_Jouer" or "Portail_Classe"))
	if not (mk and mk:IsA("BasePart")) then return end
	local portee = math.clamp(tonumber(mk:GetAttribute("Portee")) or 16, 4, 40)
	local support = plaque("LumiereChambre_" .. v.cle, CFrame.new(mk.Position), Vector3.new(0.2, 0.2, 0.2), dossier)
	v.lumiereChambre = nouveau("PointLight", { Range = portee, Brightness = 1, Shadows = false, Color = VOYANT.ferme }, support)
end

-- toutes les 0,25 s : l'état voulu de chaque portail (vert = match en cours ; violet = classé ouvert)
local function majPortails()
	local snap = instantane
	instantane = false
	for cle, v in pairs(portails) do
		local cible
		if cle == "jouer" then
			-- (2026-12-12, LOBBY v4) FERMÉ tant qu'aucune partie n'est lancée (attente, vote, fin) ; ouvert et vert
			-- pendant le match (demande du user). Le serveur rend la barrière solide hors match (LobbyMonde).
			local direct = ReplicatedStorage:GetAttribute("Etat") == "Match" and ReplicatedStorage:GetAttribute("ServeurClasse") ~= true
			cible = forcer or (direct and "direct" or "ferme")
		else
			cible = classeOuverte() and "classe" or "ferme"
		end
		if cible ~= v.cible then
			local premier = v.cible == nil or snap
			v.cible = cible
			local ouvert = cible ~= "ferme"
			if v.gui then
				local b1 = ouvert and 0.95 or 0.4
				if premier then
					v.pal = PALETTES[cible]
					v.melange = nil
					peindreVortex(v, v.pal)
					v.gui.Brightness = b1
				else
					-- (v4) avec l'iris, le tourbillon s'allume pendant que les lames se retirent
					v.melange = { t0 = os.clock(), de = v.pal, vers = PALETTES[cible], b0 = v.gui.Brightness, b1 = b1,
						duree = (v.iris and ouvert) and 1.1 or 0.8 }
				end
				-- avec l'iris, les particules et la lumière attendent l'éclat de l'ouverture
				local attendre = v.iris ~= nil and ouvert and not premier and IRIS
				v.emetteur.Enabled = ouvert and not attendre
				v.lumiere.Enabled = ouvert and not attendre
			end
			if v.iris then lancerIris(v, ouvert, premier) end
		end
	end
end

-- on revient au lobby (ou on le quitte) : rien ne reste à mi-chemin, et le prochain changement se pose sans animation
local function finirAnimations()
	for _, v in pairs(portails) do
		local ir = v.iris
		if ir then
			ir.anim, ir.frisson, ir.decompte, ir.choc, ir.bouge = nil, nil, nil, nil, nil
			for _, l in ipairs(ir.lames) do poserLame(l, ir.cible) end
			if v.gui and ir.cacheVortex then v.gui.Enabled = ir.cible ~= 0 end
		end
		if v.melange and v.gui then
			v.pal = v.melange.vers
			v.gui.Brightness = v.melange.b1
			v.melange = nil
			peindreVortex(v, v.pal)
		end
		if v.gui and v.cible ~= nil then
			local ouvert = v.cible ~= "ferme"
			v.emetteur.Enabled = ouvert
			v.lumiere.Enabled = ouvert
		end
	end
	instantane = true
end

---------------------------------------------------------------------------
-- FLASH PLEIN ÉCRAN (aspiration puis éclair)
---------------------------------------------------------------------------
local flashGui, flashJeton = nil, 0
local function flashEcran(couleur, fort)
	if not FLASH_PORTAIL then return end
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	if not pg then return end
	if not (flashGui and flashGui.Parent) then
		flashGui = nouveau("ScreenGui", { Name = "LobbyPortailFlash", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 20,
			ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, pg)
	end
	flashJeton += 1
	local jeton = flashJeton
	flashGui:ClearAllChildren()
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize or Vector2.new(1280, 720)
	local clair = couleur:Lerp(BLANC, 0.55)
	local function tw(o, duree, props, sens)
		local t = TweenService:Create(o, TweenInfo.new(duree, Enum.EasingStyle.Quad, sens or Enum.EasingDirection.In), props)
		t:Play()
		return t
	end
	local duree = 0.3
	if fort then
		-- un anneau épais de la couleur du portail qui part des bords et file au centre de l'écran
		local iris = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), SizeConstraint = Enum.SizeConstraint.RelativeYY,
			Size = UDim2.fromScale(2.8, 2.8), BackgroundTransparency = 1 }, flashGui)
		nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, iris)
		local trait = nouveau("UIStroke", { Thickness = vs.Y * 0.3, Color = couleur, Transparency = 0.5 }, iris)
		tw(iris, duree, { Size = UDim2.fromScale(0.04, 0.04) })
		tw(trait, duree, { Thickness = vs.Y * 0.03, Transparency = 0.15 })
		-- des traînées qui filent vers le centre
		local rayon = vs.Magnitude * 0.55
		for i = 1, 10 do
			local a = (i / 10) * math.pi * 2 + hasard:NextNumber(-0.2, 0.2)
			local trainee = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Rotation = math.deg(a),
				Position = UDim2.new(0.5, math.cos(a) * rayon, 0.5, math.sin(a) * rayon), Size = UDim2.fromOffset(vs.Y * 0.35, math.max(3, vs.Y * 0.012)),
				BackgroundColor3 = clair, BackgroundTransparency = 0.25, BorderSizePixel = 0 }, flashGui)
			tw(trainee, duree, { Position = UDim2.new(0.5, math.cos(a) * vs.Y * 0.04, 0.5, math.sin(a) * vs.Y * 0.04),
				Size = UDim2.fromOffset(vs.Y * 0.05, math.max(2, vs.Y * 0.006)), BackgroundTransparency = 0.6 })
		end
	end
	-- l'éclair
	local eclair = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = clair, BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 5 }, flashGui)
	task.delay(fort and duree * 0.85 or 0, function()
		if jeton ~= flashJeton or not eclair.Parent then return end
		-- (2026-12-13, LOBBY v5, bug du réticule) l'anneau et les traînées s'effacent sous l'éclair : avant, ils restaient
		-- jusqu'à 1,2 s au centre de l'écran, pile sur le réticule du match (« gros réticule vert »)
		for _, o in ipairs(flashGui:GetChildren()) do
			if o ~= eclair then o:Destroy() end
		end
		eclair.BackgroundTransparency = fort and 0.05 or 0.5
		tw(eclair, fort and 0.5 or 0.35, { BackgroundTransparency = 1 }, Enum.EasingDirection.Out)
	end)
	task.delay(1.2, function()
		if jeton == flashJeton and flashGui then flashGui:ClearAllChildren() end
	end)
end

-- on vient d'entrer dans un portail
local function entrerPortail(v)
	local maintenant = os.clock()
	if maintenant - v.dernier < 1.5 then return end
	if v.cle == "jouer" then
		if ReplicatedStorage:GetAttribute("ServeurClasse") == true then return end
		-- (2026-12-12, LOBBY v4) portail fermé (aucune partie lancée) : rien ne se lance, un petit message dit quoi faire
		if ReplicatedStorage:GetAttribute("Etat") ~= "Match" then
			v.dernier = maintenant
			v.chocT = maintenant -- les lames encaissent le choc, le voyant clignote
			local hud = ctx.modules.Hud
			if hud and type(hud.portailFerme) == "function" then
				pcall(hud.portailFerme)
			else
				S.son("Refus")
				P.toast("The portal opens when a match starts. Press PLAY!", false)
			end
			return
		end
		v.dernier = maintenant
		S.son("Portail")
		v.flashT = maintenant
		if v.emetteur then v.emetteur:Emit(30) end
		flashEcran((v.pal or PALETTES.jouer)[2], true)
		local hud = ctx.modules.Hud
		if hud and type(hud.entrerPortail) == "function" then
			local ok, err = pcall(hud.entrerPortail)
			if not ok then warn("[LOBBY] portail : " .. tostring(err)) end
		elseif hud and type(hud.jouer) == "function" and not joueur:GetAttribute("Pret") then
			-- (ancien Hud sans entrerPortail) : comme avant, on s'inscrit à la prochaine partie
			pcall(hud.jouer, true)
			P.toast("Joining the next match!", true)
		end
	else
		if ctx.enAttente() and ReplicatedStorage:GetAttribute("Etat") == "Vote" then return end
		v.dernier = maintenant
		S.son("Portail")
		if classeOuverte() then
			v.flashT = maintenant
			if v.emetteur then v.emetteur:Emit(20) end
			flashEcran(PALETTES.classe[2], false)
		else
			v.chocT = maintenant
		end
		ctx.ouvrir("classe")
	end
end

---------------------------------------------------------------------------
-- ÉCRAN D'ÉTAT DU PORTAIL PLAY
---------------------------------------------------------------------------
-- petite pastille (fond, contour) ; renvoie le cadre
local function pilule(parent, couleur, bande)
	local f = nouveau("Frame", { BackgroundColor3 = couleur, BorderSizePixel = 0, Visible = false,
		Position = bande and UDim2.fromScale(0.015, 0.18) or UDim2.fromScale(0.03, 0.1),
		Size = bande and UDim2.fromScale(0.11, 0.64) or UDim2.fromScale(0.16, 0.34) }, parent)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	nouveau("UIStroke", { Thickness = 1.5, Color = BLANC, Transparency = 0.7, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f) -- (v5) liseré fin
	return f
end

local function construireEcran(cf, w, h)
	local plan = plaque("EcranJouer", cf, Vector3.new(w, h, 0.05), dossier)
	local g = surface(plan, PPS_ECRAN, 1.05)
	local bande = (w / h) >= 4.5
	local hpx = h * PPS_ECRAN
	local ep = math.max(2, hpx * 0.022)
	local e = { gui = g, bande = bande, popT = -10 }
	-- (v5) plaque graphite satinée, liseré champagne fin, et un filet de lumière de la couleur de l'état tout autour
	-- (le trait est à l'extérieur : le fond est rentré d'autant)
	local fond = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -2 * ep, 1, -2 * ep),
		BackgroundColor3 = BLANC, BorderSizePixel = 0 }, g)
	nouveau("UICorner", { CornerRadius = UDim.new(bande and 0.3 or 0.1, 0) }, fond)
	nouveau("UIGradient", { Rotation = 90, Color = ColorSequence.new(FOND_HAUT, FOND) }, fond)
	e.bord = nouveau("UIStroke", { Thickness = ep, Color = THEMES.jouer, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, fond)
	local mc = math.max(3, hpx * 0.035)
	local cadre = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -2 * mc, 1, -2 * mc),
		BackgroundTransparency = 1, ZIndex = 0 }, fond)
	nouveau("UICorner", { CornerRadius = UDim.new(bande and 0.3 or 0.08, 0) }, cadre)
	nouveau("UIStroke", { Thickness = math.max(1, hpx * 0.008), Color = CHAMPAGNE, Transparency = 0.25, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, cadre)
	local epT = math.max(2, hpx * (bande and 0.04 or 0.022))
	-- pastille rouge « LIVE » (match en cours)
	local pil = pilule(fond, ROUGE_DIRECT, bande)
	e.point = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.2, 0.5), Size = UDim2.fromScale(0.3, 0.3),
		BackgroundColor3 = BLANC, BorderSizePixel = 0 }, pil)
	nouveau("UIAspectRatioConstraint", { AspectRatio = 1 }, e.point)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, e.point)
	texte(pil, { Position = UDim2.fromScale(0.32, 0.12), Size = UDim2.fromScale(0.62, 0.76), Text = "LIVE" }, 1.5)
	e.pilule = pil
	-- (v4) pastille « CLOSED » + cadenas (aucune partie lancée : le portail est fermé)
	local pf = pilule(fond, GRIS_FERME, bande)
	local cad = nil
	pcall(function()
		cad = S.dessin(pf, "cadenas", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.17, 0.5), Size = UDim2.fromScale(0.62, 0.62) })
	end)
	if typeof(cad) == "Instance" then nouveau("UIAspectRatioConstraint", { AspectRatio = 1 }, cad) end
	texte(pf, { Position = UDim2.fromScale(0.3, 0.14), Size = UDim2.fromScale(0.64, 0.72), Text = "CLOSED" }, 1.5)
	e.piluleFerme = pf
	local _ = epT -- (v5) plus de contour sur les textes de l'écran (fond sombre)
	if bande then
		e.titre = texte(fond, { Position = UDim2.fromScale(0.14, 0.14), Size = UDim2.fromScale(0.32, 0.72), TextXAlignment = Enum.TextXAlignment.Left,
			FontFace = POLICE_TITRE }, 0)
		e.ligne = texte(fond, { Position = UDim2.fromScale(0.47, 0.24), Size = UDim2.fromScale(0.38, 0.52), TextXAlignment = Enum.TextXAlignment.Left }, 0)
		e.chrono = texte(fond, { Position = UDim2.fromScale(0.86, 0.18), Size = UDim2.fromScale(0.12, 0.64) }, 0)
	else
		e.titre = texte(fond, { Position = UDim2.fromScale(0.2, 0.08), Size = UDim2.fromScale(0.6, 0.42), FontFace = POLICE_TITRE }, 0)
		e.chrono = texte(fond, { Position = UDim2.fromScale(0.81, 0.12), Size = UDim2.fromScale(0.16, 0.3) }, 0)
		e.ligne = texte(fond, { Position = UDim2.fromScale(0.06, 0.6), Size = UDim2.fromScale(0.88, 0.26), TextColor3 = Color3.fromRGB(200, 204, 214) }, 0)
	end
	e.echelle = nouveau("UIScale", { Scale = 1 }, e.titre)
	return e
end

local function poserEcran(marqueurs, versPlace)
	local m = marqueurs:FindFirstChild("Portail_Jouer_Ecran")
	if m and m:IsA("BasePart") then
		local pos, n, w, h = lirePlan(m, versPlace)
		return construireEcran(repereVertical(pos + n * 0.12, n), w, h)
	end
	-- secours (lobby v2) : un bandeau juste au-dessus de l'enseigne PLAY (sous le titre du jeu s'il y en a un)
	local ens = marqueurs:FindFirstChild("Enseigne_Jouer")
	if not (ens and ens:IsA("BasePart")) then return nil end
	local pos, n, w, h = lirePlan(ens, versPlace)
	local haut = pos.Y + h / 2
	local libre = 2.6
	local titre = marqueurs:FindFirstChild("Enseigne_Titre")
	if titre and titre:IsA("BasePart") then
		local tpos, _, _, th = lirePlan(titre, versPlace)
		local bas = tpos.Y - th / 2
		if bas > haut then libre = math.min(libre, bas - haut) end
	end
	local hb = math.clamp(libre - 0.3, 1.2, 2.4)
	return construireEcran(repereVertical(Vector3.new(pos.X, haut + 0.15 + hb / 2, pos.Z) + n * 0.06, n), w * 0.85, hb)
end

-- toutes les 0,25 s : ce qui se passe, dit simplement (pour un enfant : peut-on entrer ? que faire ?)
local function majEcran()
	local e = ecran
	if not e then return end
	local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
	local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
	local reste = fin > 0 and math.max(0, math.ceil(fin - workspace:GetServerTimeNow())) or 0
	local chrono = reste > 0 and string.format("%d:%02d", reste // 60, reste % 60) or ""
	local pret = joueur:GetAttribute("Pret") == true
	local theme, titre, ligne, direct, ferme = "jouer", "PRESS PLAY!", "", false, true
	if ReplicatedStorage:GetAttribute("ServeurClasse") == true then
		theme, titre, chrono, ferme = "classe", "RANKED DUEL", "", false
		ligne = (etat == "Match") and "Duel live!" or "Waiting for your opponent..."
	elseif etat == "Match" then
		theme, titre, direct, ferme = "direct", "JUMP IN!", true, false
		local carte = tostring(ReplicatedStorage:GetAttribute("Carte") or "")
		ligne = (carte ~= "") and ("Match live on " .. string.upper(carte)) or "STEP IN TO PLAY!"
	elseif etat == "Vote" then
		-- (2026-12-12, LOBBY v4) hors match le portail est FERMÉ : on dit de cliquer sur PLAY
		theme, titre = "vote", "MAP VOTE"
		ligne = pret and "Vote for the map!" or "PRESS PLAY TO JOIN!"
	elseif etat == "Fin" then
		titre = "NEXT MATCH SOON"
		ligne = pret and "Next match starts soon..." or "PRESS PLAY TO JOIN!"
	else
		chrono = ""
		titre = pret and "GET READY!" or "PRESS PLAY!"
		ligne = pret and "Finding a match..." or "OPENS WHEN A MATCH STARTS"
	end
	-- (2026-12-18, FIN DE PARTIE) partie automatique : plus de « PRESS PLAY » (le match part tout seul à la fin du compte à rebours)
	if ReplicatedStorage:GetAttribute("PartieAuto") == true and ReplicatedStorage:GetAttribute("ServeurClasse") ~= true and etat ~= "Match" then
		if etat == "Vote" then
			titre = "NEXT MATCH"
			if ReplicatedStorage:GetAttribute("DepartRetenu") == true then
				ligne, chrono = "Waiting for players...", ""
			else
				ligne = "Vote for the map!"
			end
		elseif etat == "Fin" then
			titre, ligne = "NEXT MATCH SOON", "Next match starts soon..."
		else
			titre, ligne, chrono = "GET READY!", "Next match starts soon...", ""
		end
	end
	local coul = THEMES[theme]
	if e.theme ~= nil and e.theme ~= theme then e.popT = os.clock() end
	e.theme = theme
	ecrire(e.titre, titre)
	ecrire(e.ligne, ligne)
	ecrire(e.chrono, chrono)
	e.titre.TextColor3 = coul
	e.chrono.TextColor3 = coul
	if not (os.clock() - e.popT < 0.5) then e.bord.Color = coul end
	if e.pilule.Visible ~= direct or e.piluleFerme.Visible ~= ferme then
		e.pilule.Visible = direct
		e.piluleFerme.Visible = ferme
		local pousse = direct or ferme
		if e.bande then
			-- en bandeau, le titre se pousse pour laisser la place à la pastille
			e.titre.Position = UDim2.fromScale(pousse and 0.14 or 0.03, 0.1)
			e.titre.Size = UDim2.fromScale(pousse and 0.32 or 0.43, 0.8)
		end
	end
	if direct then e.point.BackgroundTransparency = (os.clock() % 1 < 0.6) and 0 or 0.8 end
end

-- le titre « saute » et le bord brille en blanc quand l'état change (ouverture / fermeture)
local function animerEcran(e, t)
	local u = (t - e.popT) / 0.5
	if u >= 0 and u < 1 then
		e.echelle.Scale = 1 + 0.22 * math.sin(math.pi * u) * (1 - 0.4 * u)
		e.bord.Color = BLANC:Lerp(e.titre.TextColor3, u)
	elseif e.echelle.Scale ~= 1 then
		e.echelle.Scale = 1
		e.bord.Color = e.titre.TextColor3
	end
end

---------------------------------------------------------------------------
-- INSTALLATION, SURVEILLANCE, ANIMATION
---------------------------------------------------------------------------
-- plus d'invites « E » : une ProximityPrompt « Panneau » du serveur est coupée chez ce joueur
local function couperInvite(d)
	if not d:IsA("ProximityPrompt") then return end
	if type(d:GetAttribute("Panneau")) == "string" then
		d.Enabled = false
		return
	end
	local c
	c = d:GetAttributeChangedSignal("Panneau"):Connect(function()
		if type(d:GetAttribute("Panneau")) == "string" then
			c:Disconnect()
			d.Enabled = false
		end
	end)
end

-- les pièces du lobby utiles aux portails : lames (hors marqueurs ; [nom] = liste) et voyants (pièce visible, sinon
-- emplacement)
local function indexerPortails(lobby, marqueurs)
	local visuels, voyants = {}, { jouer = {}, classe = {} }
	for _, d in ipairs(lobby:GetDescendants()) do
		local nom = d.Name
		if string.sub(nom, 1, 8) == "Portail_" then
			local estMarqueur = d:IsDescendantOf(marqueurs)
			-- (une pièce dans un Model du même nom : c'est le Model qui bouge)
			if (d:IsA("BasePart") or d:IsA("Model")) and not estMarqueur and not (d.Parent and d.Parent.Name == nom) then
				visuels[nom] = visuels[nom] or {}
				table.insert(visuels[nom], d)
			end
			if d:IsA("BasePart") then
				local cle = (string.sub(nom, 1, 20) == "Portail_Jouer_Voyant" and "jouer") or (string.sub(nom, 1, 21) == "Portail_Classe_Voyant" and "classe")
				if cle then table.insert(voyants[cle], d) end
			end
		end
	end
	-- un voyant visible l'emporte sur l'emplacement du même nom
	for cle, liste in pairs(voyants) do
		local vis = {}
		for _, p in ipairs(liste) do
			if p.Transparency < 0.9 then table.insert(vis, p) end
		end
		if #vis > 0 then voyants[cle] = vis end
	end
	return visuels, voyants
end

-- le souffle de particules de l'ouverture (vers la place)
local function poserSouffle(v)
	local D = v.D
	local base = plaque("Souffle_" .. v.cle, repereVertical(v.centre + v.n * 1.2, v.n), Vector3.new(D * 0.6, D * 0.6, 0.3), dossier)
	v.souffle = nouveau("ParticleEmitter", {
		Texture = TEXTURE_ETINCELLE, Rate = 0, Lifetime = NumberRange.new(0.8, 1.4), Speed = NumberRange.new(12, 22),
		SpreadAngle = Vector2.new(38, 38), EmissionDirection = Enum.NormalId.Front, Shape = Enum.ParticleEmitterShape.Box,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Drag = 3.2, Acceleration = Vector3.new(0, 2, 0),
		Size = NumberSequence.new({ NSK(0, 0.15), NSK(0.2, 0.55), NSK(1, 0) }),
		Transparency = NumberSequence.new({ NSK(0, 0), NSK(0.7, 0.2), NSK(1, 1) }),
		Color = ColorSequence.new({ CSK(0, BLANC), CSK(0.35, PALETTES.direct[3]), CSK(1, Color3.fromRGB(255, 220, 90)) }),
		LightEmission = 1, LightInfluence = 0, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-180, 180), ZOffset = 0.5,
	}, base)
end

local function installerTout(lobby, marqueurs)
	if dossier then dossier:ClearAllChildren() end
	-- (v4) les lames reprennent leur pose fermée d'origine avant qu'on les relise (elles seront reposées juste après)
	for _, v in pairs(portails) do
		if v.iris then
			for _, l in ipairs(v.iris.lames) do pcall(poserLame, l, 0) end
		end
	end
	ronds, portails, ecran = {}, {}, nil
	amorce = true
	instantane = true
	local versPlace = lobby:GetPivot().Position
	if RONDS_AU_SOL then
		for _, def in ipairs(RONDS) do
			local ok, r = pcall(poserRond, def, marqueurs, versPlace)
			if ok and r then
				table.insert(ronds, r)
			elseif not ok then
				warn("[LOBBY] rond " .. def.zone .. " : " .. tostring(r))
			end
		end
	end
	local visuels, voyants = indexerPortails(lobby, marqueurs)
	for _, cle in ipairs({ "jouer", "classe" }) do
		local ok, v = pcall(poserPortail, cle, marqueurs, versPlace)
		if ok and v then
			portails[cle] = v
			if cle == "jouer" then
				local okI, ir = pcall(construireIris, v, visuels, marqueurs)
				if okI then v.iris = ir else warn("[LOBBY] iris du portail : " .. tostring(ir)) end
				if v.iris and v.gui then pcall(poserSouffle, v) end
			end
			if #voyants[cle] > 0 then
				local okV, err = pcall(poserVoyants, v, voyants[cle], versPlace)
				if not okV then warn("[LOBBY] voyant " .. cle .. " : " .. tostring(err)) end
			end
			pcall(poserLumiereChambre, v, marqueurs)
		elseif not ok then
			warn("[LOBBY] portail " .. cle .. " : " .. tostring(v))
		end
	end
	local ok, e = pcall(poserEcran, marqueurs, versPlace)
	if ok then ecran = e else warn("[LOBBY] écran du portail : " .. tostring(e)) end
	pcall(majPortails)
	pcall(majEcran)
end

-- toutes les 0,1 s : sur quel rond, dans quel portail ?
local function surveiller()
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	if not hrp or not ctx.dansLobby() or not (dossier and dossier.Parent) then
		amorce = true
		dernierePos = nil
		return
	end
	if perso ~= persoVu then
		persoVu = perso
		amorce = true
	end
	local p = hrp.Position
	local avant = dernierePos
	dernierePos = p
	local premier = amorce
	amorce = false
	if premier then avant = nil end
	for _, r in ipairs(ronds) do
		local dx, dz = p.X - r.centre.X, p.Z - r.centre.Z
		local dist = math.sqrt(dx * dx + dz * dz)
		local dy = p.Y - r.centre.Y
		local hauteurOk = dy >= DESSUS_MIN and dy <= DESSUS_MAX
		r.proche = hauteurOk and dist <= r.R + APPROCHE_ROND
		if r.dedans then
			if dist > r.R + MARGE_SORTIE or dy < DESSUS_MIN - 2 or dy > DESSUS_MAX + 3 then r.dedans = false end
		elseif dist <= r.R and hauteurOk then
			r.dedans = true
			if not premier then entrerRond(r) end
		elseif avant and hauteurOk and (p - avant).Magnitude < 40 and distSegment(avant, p, r.centre) <= r.R then
			-- traversé en glissant entre deux tours : ça ouvre aussi (on est déjà ressorti)
			entrerRond(r)
		end
	end
	for _, v in pairs(portails) do
		local vol = v.volume
		local d = (vol ~= nil and vol.Parent ~= nil) and dedans(vol, p) or false
		-- (v4) fermé : le seuil est derrière les lames ; arriver contre la barrière = toquer (message + choc)
		if not d and v.barriere and v.barriere.Parent and v.cible == "ferme" then d = contre(v.barriere, p, 2.4) end
		if not premier and not v.dedans and (d or (avant and vol and vol.Parent and traverse(vol, avant, p))) then entrerPortail(v) end
		v.dedans = d
	end
end

local function animerTout(t, dt)
	for _, r in ipairs(ronds) do
		-- dessus = allumé ; tout près = un peu éveillé (il invite à marcher dessus)
		local cible = r.dedans and 1 or (r.proche and 0.35 or 0)
		r.allume += (cible - r.allume) * math.min(1, dt * 6)
		if visible(r.centre, r.R) then animerRond(r, t) end
	end
	for _, v in pairs(portails) do
		if v.iris then animerIris(v, t) end
		if visible(v.centre, v.D / 2) then
			-- (v4) derrière un iris fermé au repos, le tourbillon dort : on ne le redessine pas
			if v.gui and not (v.iris and irisDort(v.iris) and not v.melange) then animerVortex(v, t, dt) end
			if v.voyants or v.lumiereChambre then animerVoyants(v, t) end
		end
	end
	if ecran then animerEcran(ecran, t) end
end

local function demarrer()
	local cumul, erreurVue = 0, false
	RunService.Heartbeat:Connect(function(dt)
		if not (dossier and dossier.Parent) then return end
		cumul += dt
		if cumul < 1 / IMAGES_PAR_S then return end
		local pas = math.min(cumul, 0.25)
		cumul = 0
		local ok, err = pcall(animerTout, os.clock(), pas)
		if not ok and not erreurVue then
			erreurVue = true
			warn("[LOBBY] zones (animation) : " .. tostring(err))
		end
	end)
	task.spawn(function()
		local erreurs = 0
		while true do
			task.wait(0.1)
			local ok, err = pcall(surveiller)
			if not ok and erreurs < 3 then
				erreurs += 1
				warn("[LOBBY] zones : " .. tostring(err))
			end
		end
	end)
	task.spawn(function()
		while true do
			task.wait(0.25)
			if dossier and dossier.Parent then
				pcall(majPortails)
				pcall(majEcran)
			end
		end
	end)
end

-- ESSAI en Play (côté Client) : « ouvert » / « ferme » = joue l'ouverture / la fermeture sans attendre le serveur ;
-- « choc » = comme si on fonçait dans le portail fermé ; nil = on revient à l'état du serveur
function M.essaiPortail(quoi)
	if quoi == "choc" then
		local v = portails.jouer
		if v then v.chocT = os.clock() end
		return
	end
	forcer = (quoi == "ouvert" and "direct") or (quoi == "ferme" and "ferme") or nil
	pcall(majPortails)
end

function M.init(contexte)
	ctx = contexte
	S, P = ctx.S, ctx.P
	-- (v5) le monde 3D garde SA DA (Montserrat / Builder Sans) : plus la police des menus (Style.POLICE = Fredoka)
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		for _, d in ipairs(lobby:GetDescendants()) do couperInvite(d) end
		lobby.DescendantAdded:Connect(couperInvite)
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if not marqueurs then return end
		dossier = nouveau("Folder", { Name = "LobbyZonesClient" }, workspace)
		installerTout(lobby, marqueurs)
		-- ESSAI depuis la barre de commande (vue Client) : game.Players.LocalPlayer:SetAttribute("EssaiPortail", "ouvert")
		-- ("ferme", "choc" ; nil = l'état du serveur). Attribut posé chez ce joueur seulement.
		joueur:GetAttributeChangedSignal("EssaiPortail"):Connect(function()
			local q = joueur:GetAttribute("EssaiPortail")
			M.essaiPortail(type(q) == "string" and q ~= "" and q or nil)
		end)
		-- un marqueur utile (ou une lame, un voyant) arrive ou part plus tard (streaming) : on repose tout, une fois
		local prevu = false
		local function pertinent(nom)
			return string.match(nom, "^Rond_") ~= nil or string.match(nom, "^Portail_") ~= nil or string.match(nom, "^Marqueur_Zone_") ~= nil
				or string.match(nom, "^Marqueur_Pivot_Lame_") ~= nil or string.match(nom, "^Lumiere_Portail_") ~= nil
				or nom == "Enseigne_Jouer" or nom == "Enseigne_Titre"
		end
		local function prevoir(c)
			if prevu or not pertinent(c.Name) then return end
			prevu = true
			task.delay(0.5, function()
				prevu = false
				local ok, err = pcall(installerTout, lobby, marqueurs)
				if not ok then warn("[LOBBY] zones : " .. tostring(err)) end
			end)
		end
		marqueurs.ChildAdded:Connect(prevoir)
		marqueurs.ChildRemoved:Connect(prevoir)
		lobby.DescendantAdded:Connect(function(d)
			-- (v4) une lame ou un voyant du portail qui revient (streaming) : reposé dans l'état actuel
			if string.sub(d.Name, 1, 13) == "Portail_Jouer" and not d:IsDescendantOf(marqueurs) then prevoir(d) end
		end)
		-- en match : tout ce qui est dessiné ici sort du monde (plus rien ne tourne, plus rien ne brille) ; les lames
		-- en cours de route se posent tout de suite, et au retour rien n'est rejoué
		ctx.surMode(function(enLobby)
			pcall(finirAnimations)
			if dossier then dossier.Parent = enLobby and workspace or nil end
		end)
		demarrer()
	end)
end

return M
