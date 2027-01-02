--[[
	SIX SHOTS — JEU
	LocalScript à mettre dans StarterPlayer > StarterPlayerScripts.

	En match : caméra FPS faite main (sensibilité réglable), visée (clic droit),
	sprint, glissade / accroupi (Ctrl), inspection (V), Sheriff (1) et couteau (2),
	recul + dispersion réalistes, effets (traçantes, flash, impacts, trous de balle),
	HUD moderne (réticule personnalisable, munitions, vie, armes, aides des touches,
	kill feed, indicateurs de dégâts), écran de mort, écran de fin, tableau des scores.
	Les réglages et les touches viennent du script ArenaMenu (attribut local « ReglagesActifs »).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local StarterGui = game:GetService("StarterGui")
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local TextService = game:GetService("TextService")
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local joueur = Players.LocalPlayer
local camera = workspace.CurrentCamera
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() camera = workspace.CurrentCamera end)

local dossierRemotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local RE = {}
for _, nom in ipairs({ "Tir", "Recharger", "Couteau", "Effet", "Touche", "Degat", "KillFeed", "Kill", "Mort", "Fin", "Message", "Niveau", "Reapparaitre", "Jouer", "Actif" }) do
	RE[nom] = dossierRemotes:WaitForChild(nom)
end
RE.Glisse = dossierRemotes:WaitForChild("Glisse", 10) -- (on prévient le serveur quand on glisse : pose vue par les autres)
RE.CouteauTouche = dossierRemotes:WaitForChild("CouteauTouche", 10) -- (2026-12-09 soir) notre lame a traversé un adversaire
local modeles = ReplicatedStorage:WaitForChild("ArenaModeles")

-- MODE ADMIN : (2026-12-12, LOBBY v4) l'ancien petit texte jaune en haut à gauche (« ADMIN - GOD MODE ... F3 DUMMY
-- ... F8 SLOW BULLETS ») et ses touches F3 à F8 sont SUPPRIMÉS (demande du user) : tout passe par le panneau admin
-- (touche F2 / bouton rouge ADMIN, ClientLobby/Admin) : mannequins, retirer les mannequins, pause des bots, debug et
-- ralenti des balles (onglet MATCH, rubrique TEST TOOLS). F5 était aussi la touche Play de Studio (bots figés en v3).
-- Reste ici le bandeau « BOTS PAUSED » au milieu de l'écran, vu de TOUS les joueurs tant que les bots sont en pause.
do
	local gui = Instance.new("ScreenGui")
	gui.Name = "ArenaAdmin"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 50
	gui.IgnoreGuiInset = true
	local bandeau = Instance.new("TextLabel")
	bandeau.Name = "BotsEnPause"
	bandeau.AnchorPoint = Vector2.new(0.5, 0)
	bandeau.Position = UDim2.new(0.5, 0, 0, 158)
	bandeau.Size = UDim2.fromOffset(340, 40)
	bandeau.BackgroundColor3 = Color3.fromRGB(30, 22, 34)
	bandeau.BackgroundTransparency = 0.15
	bandeau.Font = Enum.Font.FredokaOne
	bandeau.TextSize = 26
	bandeau.TextColor3 = Color3.fromRGB(255, 202, 24)
	bandeau.Text = "BOTS PAUSED"
	bandeau.Visible = false
	Instance.new("UICorner", bandeau).CornerRadius = UDim.new(0, 12)
	bandeau.Parent = gui
	gui.Parent = joueur:WaitForChild("PlayerGui")
	local function majBandeau()
		bandeau.Visible = ReplicatedStorage:GetAttribute("BotsEnPause") == true
	end
	ReplicatedStorage:GetAttributeChangedSignal("BotsEnPause"):Connect(majBandeau)
	majBandeau()
end

local CFG = { cadence = 0.42, recharge = 2, balles = 6, portee = 600, couteau = 0.55, killsVictoire = 0, dureeMatch = 240, reapparition = 3, vitesse = 16 }
-- (2026-12-19, mission AIM ASSIST MOBILE) JOUEURS MOBILE : TOUS LES RÉGLAGES SONT ICI (rangés dans CFG : pas de local
-- de plus au niveau du script). Le serveur n'envoie jamais ces deux clés : elles restent telles quelles.
-- VISÉE AU DOIGT (écran tactile, 2026-12-21) COMME ARÈNE DES REVOLVERS (2 clips iPhone du user, mesurés image par
-- image) : FIRE maintenu avec le Sheriff = visée (zoom), le coup part au RELÂCHÉ (mesuré : le tir sonne 15-45 ms après
-- que le bouton se relâche, jamais à l'appui ; un appui éclair tire aussi, à la hanche). Le zoom de visée d'Arène est le
-- même que le nôtre (x1,5) ; il s'installe en ~0,12 s (en douceur) et repart ~0,10 s juste après le coup.
--  ZOOM / DEZOOM = durée de l'entrée / de la sortie de visée au doigt (secondes)
--  ATTENTE = relâché pendant la cadence (ou pendant la sortie de l'arme) : le coup part dès que possible, au plus tard ça
--  MINI = (2026-12-23) un appui éclair lève quand même l'arme pendant ce temps : en tapotant vite, chaque appui se voit
-- (2026-12-23, le user : « spam FIRE ») relâcher ramène l'arme en main TOUT DE SUITE, même si le coup attend encore la cadence
-- (avant, la visée tenait jusqu'au coup : en tapotant, elle ne retombait jamais). DEZOOM 0,10 -> 0,08 : retombée entre deux appuis.
CFG.VISEE_DOIGT = { ZOOM = 0.12, DEZOOM = 0.08, ATTENTE = 0.5, MINI = 0.06 }
-- AIDE À LA VISÉE (téléphone, tablette et manette ; jamais à la souris). Réglage : SETTINGS > GAMEPLAY > « Aim assist » =
-- STRONG (par défaut) / NORMAL / OFF au doigt, NORMAL (par défaut) / OFF à la manette (REG.aideVisee = "fort" / "normal" /
-- "off" ; à la manette, « fort » compte comme « normal »).
-- (2026-12-22) RECOPIÉE D'ARÈNE DES REVOLVERS : 6 clips iPhone du user mesurés image par image (caméra et ennemi, à 0,1
-- degré près). « fort » = les valeurs mesurées ; « normal » = environ 60 % de ça. Ce qu'Arène fait :
-- FREIN     = réticule sur un ennemi : le doigt tourne la caméra 30 % moins vite (plus rien à ~4 degrés de lui)
-- SUIVRE    = l'ennemi court : la caméra tourne à 39 % de sa vitesse, dans le même sens (il s'échappe, mais moins vite)
-- RECENTRE  = l'ennemi est arrêté : la caméra revient vers lui (1,6 degré/s par degré d'écart, plus mou quand il est loin)
-- MAX       = l'aide ne tourne jamais la caméra de plus de degrés par seconde que ça
-- (2026-12-22, 2e passe : le user ne la sentait pas) elle était COUPÉE pendant FIRE maintenu, et ce pouce-là ne tournait
-- pas la caméra. Dans Arène (clips du 12-21, FIRE maintenu), il la tourne et l'ennemi reste à ~1,4 degré du réticule
-- pendant qu'on se décale. « fort » est donc réglé sur CE résultat (1,6 degré à 35 studs, mesuré hors jeu), plus fort que
-- les valeurs ci-dessus ; « normal » = environ la moitié.
-- SOI       = part de NOTRE déplacement rattrapée : on se décale, la caméra reste sur l'ennemi
-- EN_COURSE = part du recentrage gardée quand l'ennemi court
-- LACHE     = le doigt s'éloigne de l'ennemi à cette vitesse (degrés/s) : elle le laisse partir, sans le retenir
-- RÈGLE DU USER : c'est LUI qui dirige la caméra. Joystick SEUL = elle ne bouge jamais ; il faut un AUTRE doigt posé (zone
-- caméra ou bouton FIRE) ou le stick droit, et un ennemi près du réticule.
-- SANS VISER (2026-12-23, le user : « l'aim assist ne fonctionne vraiment que lorsque je vise »). Mesuré au doigt simulé : doigt
-- POSÉ, l'aide était la même à la hanche et en visée ; mais à la hanche on tourne par petits coups de doigt, et elle s'éteignait
-- dès le doigt levé ; et la vue y est plus large (80 degrés au lieu de 58), donc la même aide y paraît 1,5 fois plus faible.
--  HANCHE    = ce que l'aide devient sans viser (x ces valeurs ; BULLE = taille de la zone où il ralentit ; il attire d'aussi loin) ; en visée : inchangée
--  SILLAGE   = le geste fini, elle finit de se poser sur l'ennemi qu'elle tenait déjà pendant ce temps (s), en s'effaçant. Elle ne
--              démarre jamais seule : sans un geste du joueur juste avant, le joystick ne tourne toujours pas la caméra.
-- Elle bouge la CAMÉRA, jamais la balle (hitbox et serveur inchangés), et ne voit ni à travers les murs, ni les protégés.
CFG.AIDE_VISEE = {
	NIVEAUX = {
		fort = { FREIN = 0.40, SUIVRE = 0.70, RECENTRE = 6, SOI = 0.60, MAX = 90 },
		normal = { FREIN = 0.25, SUIVRE = 0.45, RECENTRE = 3, SOI = 0.35, MAX = 55 },
	},
	HANCHE = { FREIN = 1.4, SUIVRE = 1.2, RECENTRE = 1.5, SOI = 1.25, MAX = 1.4, LACHE = 1.4, BULLE = 1.4 },
	SILLAGE = 0.45,
	SILLAGE_PRES = 8,   -- ... et seulement si le réticule est à moins de 8 degrés de lui quand le doigt se lève
	EN_COURSE = 0.8,
	LACHE = 40,
	CONE = 18,          -- elle s'occupe de l'ennemi le plus près du réticule, à moins de 18 degrés...
	VERTICAL = 0.5,     -- ... où un écart de HAUTEUR compte moitié moins qu'un écart de côté (ennemi en contrebas ou perché :
	                    -- avant, 9 degrés à côté + 12 plus bas = hors du cône, et plus aucune aide)
	GARDE = 1.2,        -- ... et le garde jusqu'à 1,2 fois ça (pas de saut d'un ennemi à l'autre)
	LARGEUR = 11,       -- à cet écart (degrés), le recentrage n'a plus que 37 % de sa force
	HAUTEUR = 0.75,     -- point visé par le recentrage, entre le bassin (0) et la tête (1) : 0.75 = le cou, comme Arène
	FREIN_PLEIN = 1.4,  -- frein entier à moins de 1,4 stud du corps (ligne bassin-tête)...
	FREIN_BORD = 2.4,   -- ... et plus rien à 2,4 studs
	SEUIL = 12,         -- ennemi plus rapide que ça à l'écran (degrés/s) = il court : on le suit au lieu de recentrer
	VERS_SUIVI = 0.35,  -- le passage « recentrer » -> « suivre » prend 0,35 s...
	VERS_CENTRE = 0.08, -- ... et le retour 0,08 s
	PLEINE = 60,        -- aide entière jusqu'à cette distance (studs)...
	PORTEE = 160,       -- ... puis de plus en plus discrète jusqu'à PORTEE (au-delà : plus rien)...
	FORCE_LOIN = 0.15,  -- ... où il ne reste que 15 % de sa force
	DOUCEUR = 0.05,     -- elle s'installe en 0,05 s et s'en va en 0,025 s (pas de saut d'une image à l'autre)
	LISSAGE = 30,       -- vitesse à laquelle elle repère le mouvement de l'ennemi (plus haut = plus vif, mais plus tremblant)
}
-- MANETTE (consoles, ou manette branchée) : stick droit = caméra. VITESSE = degrés par seconde stick à fond (x la
-- sensibilité du joueur), VERTICAL = part de cette vitesse de haut en bas, COURBE > 1 = plus précis près du centre
CFG.MANETTE = { VITESSE = 210, VERTICAL = 0.7, ZONE_MORTE = 0.12, COURBE = 1.8 }
-- icône du bouclier d'apparition (image choisie par le user ; même ID que CONFIG.IMAGE_BOUCLIER du serveur)
local IMAGE_BOUCLIER = "rbxassetid://132117145942717"
-- MOUVEMENT NERVEUX (façon Arène des revolvers) : saut plus sec = même hauteur (~7 studs) mais montée et chute plus rapides,
-- glissade plus rapide, vitesse en visée un peu plus haute
-- (saut un peu long en l'air : gravité un peu plus faible que celle de Roblox, ~0,56 s en l'air pour ~7 studs de haut)
local MVT = { SAUT = 49, GRAVITE_EN_PLUS = -20, VISEE = 12, GLISSE_DEPART = 48, GLISSE_FIN = 24, GLISSE_DUREE = 0.85 }
-- SLIDE-JUMP (2026-12-04, le user trouvait qu'on perdait trop de vitesse) : le saut garde l'INERTIE de la glissade.
--  GARDE = part de la vitesse de DÉPART de la glissade qu'on garde au minimum, même si on saute tard
--  BONUS = +12 % pour le 1er slide-jump d'une série, BONUS_CHAINE = pareil pour les suivants : mesuré sur les clips
--  d'Arène des revolvers du user (2026-12-04), en enchaînant glissade -> saut -> glissade à l'atterrissage -> saut
--  (toutes les ~0,78 s), la vitesse en l'air reste ~2x la marche à CHAQUE saut, elle ne baisse pas
--  MIN / MAX = vitesse en l'air jamais sous MIN ni au-dessus de MAX (pas d'accélération infinie en spammant)
--  PERTE_AIR = freinage en l'air (par seconde, très faible : on garde sa vitesse)
--  ATTERRISSAGE = au sol, la vitesse en trop retombe en douceur vers la marche (le perso « glisse » un peu)
--  TOURNE_SOL / TOURNE_AIR = vitesse à laquelle l'élan tourne vers tes touches (radians par seconde) : l'élan est
--  un VRAI vecteur vitesse, comme dans Arène des revolvers (clip du user 2026-12-04 23:28) ; changer de direction
--  après un atterrissage puis ressauter part de la vitesse ACTUELLE, plus jamais de l'ancienne direction
--  FREIN = touches à l'opposé de l'élan (demi-tour) : la vitesse en trop retombe plus vite
local ELAN = { GARDE = 0.85, BONUS = 1.12, BONUS_CHAINE = 1.12, MIN = 32, MAX = 46, PERTE_AIR = 0.05, ATTERRISSAGE = 7,
	TOURNE_SOL = 7, TOURNE_AIR = 4, FREIN = 6 }
-- PETIT BOOST de vitesse après un kill au couteau (demande du user 2026-12-05 : « vraiment petit, un court instant »,
-- pour être avantagé dans le combat suivant) : +12 % pendant 1,5 s, qui s'efface en douceur sur la fin
local BOOST_COUTEAU = { BONUS = 0.12, DUREE = 1.5 }
local function lireConfig()
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Config") or "") end)
	if ok and type(t) == "table" then
		for k, v in pairs(t) do CFG[k] = v end
	end
end
lireConfig()
ReplicatedStorage:GetAttributeChangedSignal("Config"):Connect(lireConfig)

-- SONS : pour l'instant il n'y a QUE le son du kill. Tous les autres sons sont coupés.
-- Pour en remettre un, ajoute une ligne ici, par ex. : tir = { id = "rbxassetid://105921956799169", volume = 0.7, vitesse = 1 },
-- (anciens ID : tir 105921956799169, touche 72779866218488, tête 119784894042720)
local SONS = {
	-- fondu = secondes d'atténuation à la fin du son (il ne se coupe pas net)
	-- ids = plusieurs sons : un est tiré au hasard à chaque fois
	-- debut = secondes à sauter au début du son (si le fichier commence par un silence)
	-- aigus = baisse des aigus en dB (filtre), ex. -6 : un son moins perçant
	-- frole = { id = "rbxassetid://...", volume = 0.6 } : son d'une balle qui passe tout près (vide pour l'instant)
	kill = { ids = { "rbxassetid://126510074595652", "rbxassetid://92724668342418" }, volume = 0.8, vitesse = 1, fondu = 0.35, debut = 0 },
	-- KILL AU COUTEAU (2026-12-09, le user : « un seul son de kill commun à tous les couteaux », « distinctif, court et
	-- satisfaisant ») : synthèse maison (audio/couteau_baril_sons.py : kill_couteau) : la lame fend l'air, impact sourd
	-- + claquement, anneau de lame (mi aigu = la note du finisher du couteau), petit « tk » de signature
	killCouteau = { id = "rbxassetid://82749560327563", volume = 1.5, fondu = 0 },
	-- PIÈCES (2026-12-07, le user : « change le son des coins, je veux un son full dopamine ») : « Retro Coin Collect -
	-- Daily Sounds », son libre du Creator Store fabriqué de zéro (pas repris d'un autre jeu) :
	--   piece    = le son entier (« ba-DING » 8-bit) : les 3 notes du passage de niveau
	--   pieceTic = sa 2e note seule (on saute les 0,06 s du début) : un « ting » net pour CHAQUE pièce récoltée
	piece = { id = "rbxassetid://138309872562566", volume = 0.4, vitesse = 1 },
	pieceTic = { id = "rbxassetid://138309872562566", volume = 0.2, vitesse = 1, debut = 0.06, fin = 0.4, aigus = -7 }, -- (2026-12-07 : un poil moins fort, moins d'aigus)
	pieceDing = { id = "rbxassetid://132377870366381", volume = 0.18, vitesse = 1, fondu = 0.8, aigus = -4 }, -- « Clear Bell Ding - Daily Sounds » : la dernière pièce
	-- PASSAGE DE NIVEAU (refait le 2026-12-07 au soir : un petit son par geste de l'animation, voir RE.Niveau ; enveloppes
	-- mesurées à l'AudioAnalyzer pour tomber pile sur les images ; 2026-12-08, le user : « un peu plus fort » -> tout x1,45, ~+3 dB ; puis « augmente un peu » -> encore x1,3 ; en même temps sons des pièces x0,75)
	niveauWhoosh = { id = "rbxassetid://80984744279155", volume = 0.65, vitesse = 1, debut = 0.42, aigus = -4 }, -- « Fast Whoosh - Daily Sounds » : monte jusqu'à 0,6 s -> départ à 0,42 = sommet au choc
	niveauImpact = { id = "rbxassetid://9126229267", volume = 0.85, vitesse = 1, fin = 0.45, aigus = -3 },  -- « Whoosh By Fast Airy Swooshing Whipping Thuds » (Pro Sound Effects) : coup sec à 0,05 s
	niveauFanfare = { id = "rbxassetid://89481514209130", volume = 0.78, vitesse = 1, aigus = -3 }, -- « Level Up », EasyPlay Creations (Creator Store), plus bas : c'est le fond
	niveauTic = { id = "rbxassetid://106984966606682", volume = 0.42, vitesse = 1 },                -- « Cartoon Pop » : les 3 tics qui montent
	niveauDing = { id = "rbxassetid://132377870366381", volume = 0.5, vitesse = 1, fondu = 1, aigus = -4 },
	niveauPop = { id = "rbxassetid://106984966606682", volume = 0.72, vitesse = 1 },
	niveauEclat = { id = "rbxassetid://130378474223829", volume = 0.4, vitesse = 1, aigus = -5 },  -- « Coin Pickup - Daily Sounds » joué plus aigu : l'éclat du nouveau niveau
	piecePop = { id = "rbxassetid://106984966606682", volume = 0.38, vitesse = 1 },                 -- « Cartoon Pop - Daily Sounds » : les pièces jaillissent du corps
	-- CHRONO (2026-12-09, parties de 4 min) : le « tic » des 10 dernières secondes = le petit tic RGX du jeu (son du créateur)
	chronoTic = { id = "rbxassetid://99779642647996", volume = 0.2, vitesse = 1.1 },
	-- sons libres du Creator Store (Pro Sound Effects et whooshs gratuits)
	glisse = { id = "rbxassetid://9114658416", volume = 0.45, vitesse = 1.15, fondu = 0.6 },            -- glissade (frottement au sol)
	-- COUTEAU PLUS DOUX (2026-12-06, demande du user : « plus smooth et plus doux ») : swishs feutrés de Pro Sound
	-- Effects (« Swish Paddle Soft / Very Soft »), choisis à l'AudioAnalyzer : montée lente, presque pas d'aigus.
	-- Une variante peut avoir son propre début (le fichier commence par un blanc) et son volume (même force pour toutes).
	-- Avant : whoosh fort et sec 74329390484473 (15x plus fort), « shing » 9113450682 et « clac » 9125933744 (que des aigus métalliques), « fouit » 9119698849
	couteau = { ids = { -- coup de couteau : la lame glisse dans l'air
		{ id = "rbxassetid://9126014226", debut = 0.17, volume = 5.5 },
		{ id = "rbxassetid://9126014600", debut = 0.47, volume = 4.6 },
		{ id = "rbxassetid://9119702705", debut = 0.20, volume = 2.9 },
	}, volume = 1, vitesse = 1, fondu = 0.2 },
	-- SORTIE DU COUTEAU (2026-12-04, calée sur le rythme mesuré dans un clip du user) : 3 sons sur les 3 temps du geste
	-- 2026-12-06 : la sortie du couteau a maintenant ses propres sons, comme la vidéo du user : mêmes moments que dans
	-- son clip (mesurés à 5 ms près), avec des sons Pro Sound Effects choisis à l'AudioAnalyzer pour ressembler à
	-- chaque temps (le son du clip lui-même n'est pas réutilisé). fin = on coupe le fichier là (s), en fondu très court.
	-- COUP DE COUTEAU comme le 2e clip du user (2026-12-06) : son « swish » de lame qui fend l'air. Le son du clip
	-- (un autre jeu) n'est pas réutilisé : son swish a été mesuré (enveloppe + timbre par bandes, image par image) et
	-- comparé à ~50 swishs Pro Sound Effects à l'AudioAnalyzer. Le plus proche = « Sword Swish 102 », joué un peu
	-- plus grave (vitesse 0.8) et coupé juste après le souffle (fin), comme le clip (~0,1 s, aigus brillants).
	coupSwish = { id = "rbxassetid://9119749145", vitesse = 0.8, fin = 0.13, volume = 0.45, fondu = 0 },
	sortieShing = { id = "rbxassetid://9119743543", volume = 1.2, fondu = 0.08 },                                         -- 0,35 s : « shing » net
	sortieShingQueue = { id = "rbxassetid://9113450910", debut = 0.345, fin = 0.5, volume = 0.35, vitesse = 1.6, fondu = 0 }, -- 0,43 s : traîne brillante
	sortieClic = { id = "rbxassetid://9114770858", fin = 0.07, volume = 0.15, fondu = 0 },                               -- 0,70 à 0,78 s : 4 petits clics
	sortieClac = { id = "rbxassetid://9125933744", debut = 0.075, fin = 0.32, volume = 0.8, fondu = 0 },                 -- 0,80 s : « clac », rattrapé
	sortieTup = { id = "rbxassetid://9113532802", volume = 6, vitesse = 0.75, fondu = 0.1 },                              -- + bruit sourd de la paume
	-- petit lancer d'attente (le couteau tourne en l'air) et sa réception :
	lancerCouteau = { id = "rbxassetid://9126014267", debut = 0.2, volume = 3.6, vitesse = 1.05, fondu = 0.25 }, -- 2. le couteau tourne en l'air (souffle doux)
	attrape = { id = "rbxassetid://9113532802", volume = 2.5, vitesse = 1, fondu = 0.1 },                        -- 3. rattrapé : petit « tup » dans la paume
	-- TIR DES ADVERSAIRES (bots ET joueurs) : un seul son, toujours le même, différent de ton skin (demande du user).
	-- 2026-12-06 : le user veut le son du gun de son clip Medal (un autre jeu). On ne reprend pas l'audio d'un autre jeu :
	-- le tir du clip a été mesuré (timbre par bandes + enveloppe) et comparé à ~55 tirs libres du Creator Store à
	-- l'AudioAnalyzer. Le plus proche = « AS_gun_shot-04 » (banque Audioscape) : coup plein et sec, -20 dB en ~0,15 s.
	-- coupe = secondes : le son est fini là (fondu pendant les « fondu » s d'avant), tir court et claquant comme le clip.
	-- (avant : « Revolver Gunshot » 120771468205926, volume 1.3)
	tirAdverse = { id = "rbxassetid://124764074117990", volume = 0.55, vitesse = 1, fondu = 0.22, coupe = 0.32 },
	-- BUNDLE « HOLLYQUILL » (2026-12-10) : sons faits maison (audio/hollyquill/hollyquill_sons.py), chacun calé sur son
	-- geste (GESTES ...Holly) ; le couteau du bundle a aussi son propre son de kill (seule exception au son commun)
	hqkSortie = { id = "rbxassetid://81981087372927", volume = 1, fondu = 0 },          -- HQK_Sortie (0,65 s, sortieCouteauHollyTours)
	-- (2026-12-11) sortie « lancer en l'air » du couteau du bundle : le même HQK_Sortie découpé en 3 morceaux, chacun
	-- calé sur son moment du vol (souffle + shing glacé au lancer, tour en l'air, clac + grelot + tic au rattrapé)
	hqkVolShing = { id = "rbxassetid://81981087372927", debut = 0.03, fin = 0.24, volume = 1, fondu = 0 },
	hqkVolTour = { id = "rbxassetid://81981087372927", debut = 0.18, fin = 0.34, volume = 0.8, fondu = 0 },
	hqkVolRattrape = { id = "rbxassetid://81981087372927", debut = 0.34, volume = 1, fondu = 0 },
	hqkInspect = { id = "rbxassetid://121848284708505", volume = 1, fondu = 0 },         -- HQK_Inspect (1,80 s, inspectionCouteauHolly)
	hqkAttente = { id = "rbxassetid://98470785027420", volume = 1, fondu = 0 },         -- HQK_Attente (1,20 s, attenteCouteauHolly)
	hqkSwish1 = { id = "rbxassetid://126595844475437", volume = 1, fondu = 0 },          -- HQK_Swish_1 (coup 1, même moment que coupSwish)
	hqkSwish2 = { id = "rbxassetid://128701603968881", volume = 1, fondu = 0 },          -- HQK_Swish_2 (coup 2)
	hqkKill = { id = "rbxassetid://100696204710680", volume = 1.5, fondu = 0 },          -- HQK_Kill
	hqAttenteEbroue = { id = "rbxassetid://131980964916113", volume = 1, fondu = 0 },    -- HQ_Attente_Ebroue (1,60 s, attenteHollyEbroue)
	hqAttenteBarillet = { id = "rbxassetid://101381720987040", volume = 1, fondu = 0 },  -- HQ_Attente_Barillet (1,40 s, attenteHollyBarillet)
	-- (2026-12-11) « WYRMFIRE » (le revolver dragon) : sons faits maison (audio/wyrmfire/wyrmfire_sons.py), calés sur ses
	-- attentes (GESTES ...Wyrm) ; les autres sons du skin sont dans AnimsWyrmfire
	wfAttenteFume = { id = "rbxassetid://90934282494160", volume = 1, fondu = 0 },  -- WF_Attente_Fume (1,60 s, attenteWyrmFume)
	wfAttenteCroc = { id = "rbxassetid://93243892683985", volume = 1, fondu = 0 },  -- WF_Attente_Croc (1,20 s, attenteWyrmCroc)
	-- anciens sons de kill : 6729922069, kill_son 99714359500650
}

-- Réglages (remplacés par ceux du menu dès qu'ils arrivent)
-- PAS DE BRUIT DE SAUT : le son « Jumping » de Roblox est coupé pour tous les persos
local function couperSonSaut(o)
	if o:IsA("Sound") and o.Name == "Jumping" then
		o.Volume = 0
		o:GetPropertyChangedSignal("Volume"):Connect(function()
			if o.Volume ~= 0 then o.Volume = 0 end
		end)
	end
end
-- (2026-12-12, saccade au kill) on n'écoute plus TOUT le workspace (chaque kill y ajoute des centaines d'objets : corps
-- du ragdoll, effets) : seulement les persos des joueurs et le dossier des bots, là où sont les sons « Jumping »
do
	local function surveillerSaut(racine)
		racine.DescendantAdded:Connect(couperSonSaut)
		for _, o in ipairs(racine:GetDescendants()) do couperSonSaut(o) end
	end
	local function surJoueurSaut(pl)
		pl.CharacterAdded:Connect(surveillerSaut)
		if pl.Character then surveillerSaut(pl.Character) end
	end
	Players.PlayerAdded:Connect(surJoueurSaut)
	for _, pl in ipairs(Players:GetPlayers()) do surJoueurSaut(pl) end
	task.spawn(function()
		local bots = workspace:WaitForChild("ArenaBots", 60)
		if bots then surveillerSaut(bots) end
	end)
end

local REG = {
	sensi = 1, sensiVisee = 0.7, fov = 80, aides = true,
	viseurStyle = "Cross", viseurCouleur = "#FFFFFF", viseurTaille = 0.8, viseurEcart = 3, viseurEpaisseur = 2,
	viseurContour = true, viseurDynamique = true, volEffets = 0.8,
	aideVisee = "fort", -- aide à la visée au doigt ou à la manette : "fort" / "normal" / "off" (CFG.AIDE_VISEE.NIVEAUX)
	touches = {
		Tirer = "MouseButton1", Viser = "MouseButton2", Recharger = "R", Glisser = "LeftControl",
		Inspecter = "V", Arme1 = "One", Arme2 = "Two", ArmeRapide = "Q", Sauter = "Space",
		Avancer = "W", Reculer = "S", Gauche = "A", Droite = "D", Scores = "Tab", Menu = "M",
	},
}
local NOMS_TOUCHES = {
	MouseButton1 = "LMB", MouseButton2 = "RMB", MouseButton3 = "MMB", LeftControl = "CTRL", RightControl = "RCTRL",
	LeftShift = "SHIFT", RightShift = "RSHIFT", Space = "SPACE", LeftAlt = "ALT", RightAlt = "RALT", Tab = "TAB",
	Return = "ENTER", CapsLock = "CAPS", Backspace = "BKSP", One = "1", Two = "2", Three = "3", Four = "4", Five = "5",
	Six = "6", Seven = "7", Eight = "8", Nine = "9", Zero = "0", Escape = "ESC",
}
local function nomTouche(b) return NOMS_TOUCHES[b or ""] or string.upper(tostring(b or "?")) end

local function estEnfonce(b)
	if type(b) ~= "string" then return false end
	if b:sub(1, 11) == "MouseButton" then
		local ok, t = pcall(function() return Enum.UserInputType[b] end)
		return ok and UserInputService:IsMouseButtonPressed(t) or false
	end
	local ok, kc = pcall(function() return Enum.KeyCode[b] end)
	return (ok and kc and UserInputService:IsKeyDown(kc)) or false
end

local function correspond(input, b)
	if type(b) ~= "string" then return false end
	if input.UserInputType == Enum.UserInputType.Keyboard then return input.KeyCode.Name == b end
	return input.UserInputType.Name == b
end

local CLAVIER = UserInputService.KeyboardEnabled
local TACTILE = UserInputService.TouchEnabled and not CLAVIER

local THEME = {
	fond = Color3.fromRGB(18, 22, 34), carte = Color3.fromRGB(27, 33, 50), carte2 = Color3.fromRGB(40, 48, 72),
	-- (DA « full saturée », cohérente avec ArenaMenu et le HUD)
	accent = Color3.fromRGB(255, 202, 24), cyan = Color3.fromRGB(56, 204, 255),
	texte = Color3.fromRGB(248, 250, 255), gris = Color3.fromRGB(164, 176, 202),
	vert = Color3.fromRGB(40, 225, 105), rouge = Color3.fromRGB(255, 56, 72),
}
local F = { titre = Enum.Font.GothamBlack, gras = Enum.Font.GothamBold, normal = Enum.Font.GothamMedium }

-- état du joueur local
local S = {
	enArene = false, mort = false, uiOuverte = false, attenteYaw = false,
	outil = nil, partsPerso = {},
	balles = 6, dernierTir = 0, dernierCouteau = 0, rechargeDebut = nil, coupDebut = nil, coteCoup = -1, inspectDebut = nil, -- -1 : le 1er coup est la diagonale
	viseMaintenu = false, viseMobile = false, vise = false, adsAlpha = 0,
	sprint = false, sprintMobile = false, sprintAlpha = 0, sprintBloque = 0,
	accroupi = false, accroupiMobile = false, glisse = nil, glisseRecharge = 0,
	yaw = 0, pitch = 0, recup = 0, bloom = 0, recul = 0, secousse = 0,
	bobT = 0, swayX = 0, swayY = 0, vue = nil, scores = {},
	hipBase = 2, hipActuel = 2, vitesseH = 0, auSol = true,
	toucheCamera = nil, toucheDelta = Vector2.zero, tueurPos = nil,
	strafe = 0, avance = 0, killPunch = 0, killCote = 1, pvAffiche = nil,
	rechargeDepart = nil, ballesAffichees = nil, murAlpha = 0,
	spec = nil, specIndex = 0, retourLobby = nil,
}

-- L'arme FPS est réduite ET rapprochée de la caméra dans la même proportion : à l'écran elle est
-- identique, mais elle ne dépasse plus dans les murs quand on est collé à un bord de la map.
local ECHELLE_VUE = 0.25
-- animations propres aux skins 3D (ailes, cristal...) : module à part, ReplicatedStorage.AnimsSkins
local animsSkins = nil
do
	local m = ReplicatedStorage:FindFirstChild("AnimsSkins")
	if m then
		local ok, r = pcall(require, m)
		if ok then animsSkins = r else warn("[SIX SHOTS] AnimsSkins : ", r) end
	end
end
-- (2026-12-23) couleurs à 10 Robux : S.couleurs.modele (l'arme d'une couleur, montée à la demande) et .teinte (traînées)
S.couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins"))
-- (2026-12-31) couteaux à eux (pièces mobiles, gestes, sons, finisher) : registre commun, ReplicatedStorage.Couteaux
S.couteaux = require(ReplicatedStorage:WaitForChild("Couteaux"))
S.couteaux.verserSons(SONS)

-- position de l'arme à la hanche (coordonnées caméra, avant ECHELLE_VUE)
local SHERIFF_HANCHE = CFrame.new(1.05, -1.25, -2.6) * CFrame.Angles(0.12, 0.24, 0.16)
-- COUTEAU : la main est en bas à droite, la lame part vers la gauche (vers le centre),
-- le plat de la lame face à toi et les dents du dos en bas (comme sur la capture)
-- (valeurs identiques à blender/couteau.py : COUTEAU_MAIN / COUTEAU_DIR)
-- PRISE « APEX » (images.jpg) : main droite au bord droit, un peu sous le milieu ; lame presque à plat
-- qui traverse l'écran vers la gauche en remontant légèrement et en s'éloignant (pointe sous le réticule)
-- REPOS COMME LA VIDÉO DU USER (2026-12-06, il a choisi « Repos comme la vidéo ») : relevé sur les dernières images
-- de son clip (FOV 80). Le couteau est plus loin (donc plus petit) et plus bas qu'avant, lame vers la gauche qui
-- descend un peu, dents du dos en bas. Avant : COUTEAU_MAIN (1.62, -1.08, -2.35), COUTEAU_DIR (-0.96, 0.1, -0.26).
local COUTEAU_MAIN = CFrame.new(1.415, -1.492, -4.041)
local COUTEAU_DIR = Vector3.new(-0.9776, -0.2049, -0.0473) -- direction de la lame vue de la caméra (main droite au repos)
-- pendant un coup de couteau, l'avant-bras part de la main vers une ÉPAULE fixe en bas à droite, hors de l'écran
-- (relevé sur le 2e clip du user : angle de l'avant-bras mesuré sur chaque image du coup) ; POIGNET_COUP = part de
-- la direction qui suit en plus la rotation de la main (0 = toujours vers l'épaule)
local EPAULE_COUP = Vector3.new(2.520, -2.296, -1.757)
local POIGNET_COUP = 0.00
local ANGLE_MIN_BRAS_COUP = 35 -- degrés sous l'horizontale à l'écran, au minimum, pour l'avant-bras pendant un coup
-- orientation du couteau au repos : X = normale du plat, Y = dos (dents), Z = -lame. Le plat n'est plus pile face à
-- l'axe de la caméra : il est tourné vers l'œil (le couteau est en bas à droite), comme sur la vidéo
local COUTEAU_ROT = CFrame.fromMatrix(Vector3.zero, Vector3.new(-0.1533, 0.5401, 0.8275), Vector3.new(0.144, -0.8163, 0.5594), -COUTEAU_DIR.Unit)

-- GESTES -----------------------------------------------------------------
local DUREE_COUP = 0.55       -- coup de couteau : armer, grand balayage, le bras revient par le bas
local DUREE_RANGEMENT = 0.15  -- l'arme qu'on range descend hors de l'écran (couteau : 0,10 depuis le 2026-12-09)
local RETARD_SORTIE = 0.08    -- la nouvelle arme commence à sortir pendant que l'autre descend (couteau : 0,05)

-- POIDS de chaque arme : une arme lourde a un ressort plus mou et encaisse les chocs plus longtemps
local POIDS = {
	Knife = { masse = 0.45, raideur = 170, amorti = 17 },
	Sheriff = { masse = 1.0, raideur = 115, amorti = 13 },
}

-- MAIN GAUCHE (couteau) : au repos dans le coin en bas à gauche (même place que le bras gauche fixe)
-- légèrement avancée (plus loin devant et un peu plus haut), comme le bras gauche dans KILLSTREAK
-- 2026-12-06 (demande du user : « le bras gauche de la même taille que le bras droit ») : la main gauche est aussi
-- loin de la caméra que la droite (avant elle était 2x plus près, donc 2x plus grosse à l'écran). Place, direction
-- et rotation du bras relevées sur le 2e clip du user. Avant : (-0.97, -1.34, -2.15).
local MAIN_GAUCHE = CFrame.new(-2.415, -2.27, -3.87)
-- couteau tenu dans la main GAUCHE (avant le lancer) : lame vers le haut et un peu vers la droite,
-- plat face à la caméra ; exprimé comme un décalage à appliquer aux pièces du couteau (déjà tournées par COUTEAU_ROT)
local PRISE_GAUCHE
do
	local d = Vector3.new(0.3, 0.92, -0.25).Unit
	local z = -d
	local face = Vector3.new(0, 0, 1)
	local x = (face - d * face:Dot(d)).Unit
	local rotG = CFrame.fromMatrix(Vector3.zero, x, z:Cross(x), z)
	PRISE_GAUCHE = CFrame.new(0.06, 0.14, -0.08) * rotG * COUTEAU_ROT:Inverse()
end

local jouerGeste -- défini plus bas (avec les gestes)

-- pendant certains gestes (sortie de l'arme, couteau en l'air) on ne peut ni frapper, ni tirer, ni inspecter
local function gesteBloque()
	return (S.geste ~= nil and os.clock() < (S.geste.bloqueJusqua or 0))
		or (S.vue ~= nil and S.vue.vol ~= nil and not S.vue.vol.annulable)
end

-- un petit lancer « pour s'occuper » (inspection, attente) est coupé net si on attaque : le couteau revient en main
local function couperPetitLancer()
	local vue = S.vue
	if vue and vue.vol and vue.vol.annulable then
		vue.porteur = vue.vol.dest
		vue.vol = nil
		-- le couteau revient dans la main en 0,1 s depuis là où il était (pas de téléportation)
		if vue.dernierW then vue.rappel = { debut = os.clock(), W0 = vue.dernierW } end
	end
	if S.geste and (S.geste.def.annulable or S.geste.def.coupable) then
		S.geste.annuleA = S.geste.annuleA or os.clock()
	end
end

local effetsLocaux = Instance.new("Folder")
effetsLocaux.Name = "ArenaEffetsLocaux"
effetsLocaux.Parent = workspace
-- EXPLOSION DES BARILS (2026-12-09) : son et effets joués ICI, au bon moment (voir ReplicatedStorage.ExplosionBaril).
-- Rangé dans S (ce script est à la limite de 200 variables locales).
do
	local m = ReplicatedStorage:FindFirstChild("ExplosionBaril")
	local ok, r = false, nil
	if m then ok, r = pcall(require, m) end
	if ok and r then
		S.fxBaril = r
		r.init({
			dossier = effetsLocaux,
			volume = function() return REG.volEffets or 0.8 end,
			reglages = function() return CFG.balle end,
			-- secousse caméra punchy à proximité (même réglage qu'avant)
			secousse = function(centre, rayon)
				local perso = joueur.Character
				local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
				if not hrp then return end
				local d = (hrp.Position - centre).Magnitude
				if d < rayon then S.secousse = math.max(S.secousse, math.clamp(1.25 * (1 - d / rayon), 0.15, 1.25)) end
			end,
		})
	elseif m then
		warn("[SIX SHOTS] ExplosionBaril : ", r)
	end
end
local paramsTir = RaycastParams.new()
paramsTir.FilterType = Enum.RaycastFilterType.Exclude
-- HITBOX COMPÉTITIVE « CE QUE TU VOIS = CE QUE TU TOUCHES » (facile à ajuster ici) :
--  * c'est NOTRE écran qui décide du touché (retour immédiat, zéro retard de ping) ; le serveur vérifie (verifierTir)
--  * MARGE          : tolérance sur les membres individuels (bras/jambes), comble les micro-ratés en strafe/saut
--  * TETE_MARGE     : marge autour de la tête (headshots nets, jamais avalés par chapeau/cheveux)
--  * TETE_BAS       : extension sous le menton (cou / haut des épaules)
--  * TORSE_TAILLE   : enveloppe unifiée du buste/épaules ancrée sur UpperTorso (zéro trou R15, suit la glissade !)
--  * BASSIN_TAILLE  : enveloppe unifiée des hanches ancrée sur LowerTorso (comble le creux taille/cuisses)
--  * BORD_TOLERANCE : passe 2 si la passe exacte rate -> micro-tolérance bord de silhouette en mouvement rapide
--  * MARGE_MUR      : tolérance quand la cible frôle un mur ou un coin de container
local HITBOX = {
	MARGE = 0.28,
	TETE_BAS = 0.42,
	TETE_MARGE = 0.34,
	TORSE_TAILLE = Vector3.new(3.15, 2.55, 1.75),
	BASSIN_TAILLE = Vector3.new(2.45, 1.65, 1.55),
	BORD_TOLERANCE = 0.22,
	MARGE_MUR = 0.25,
	DEGATS_TETE = 667,
	DEGATS_CORPS = 100,
}
local ACCESSOIRES_TETE = { [Enum.AccessoryType.Hat] = true, [Enum.AccessoryType.Hair] = true, [Enum.AccessoryType.Face] = true }
local paramsMurs = RaycastParams.new()
paramsMurs.FilterType = Enum.RaycastFilterType.Include
pcall(function() paramsMurs.CollisionGroup = "ArenaRayonTir" end)

-- CAMÉRA QUI NE RENTRE JAMAIS DANS LES MURS : une sphère de « rayon » part de « depuis » (un point sûr, hors des
-- murs) vers « vers » ; si un mur de la carte est sur le chemin, on s'arrête juste devant. Utilisé par la
-- caméra du joueur et la caméra spectateur (avant : on pouvait voir à travers la map, clip du user 2026-12-04).
local function pointLibre(depuis, vers, rayon)
	local cartes = workspace:FindFirstChild("ArenaCartes")
	local ecart = vers - depuis
	if not cartes or ecart.Magnitude < 1e-3 then return vers end
	paramsMurs.FilterDescendantsInstances = { cartes }
	local r = workspace:Spherecast(depuis, rayon, ecart, paramsMurs)
	if not r then return vers end
	return depuis + ecart.Unit * math.max(0, r.Distance - 0.05)
end

-- rayon contre boîte orientée : distance d'entrée le long de dir (vecteur unitaire), ou nil
local function rayonBoite(origine, dir, distMax, cf, taille)
	local o = cf:PointToObjectSpace(origine)
	local d = cf:VectorToObjectSpace(dir)
	local h = taille * 0.5
	local tMin, tMax = 0, distMax
	for _, axe in ipairs({ "X", "Y", "Z" }) do
		local oa, da, ha = o[axe], d[axe], h[axe]
		if math.abs(da) < 1e-6 then
			if oa < -ha or oa > ha then return nil end
		else
			local t1, t2 = (-ha - oa) / da, (ha - oa) / da
			if t1 > t2 then t1, t2 = t2, t1 end
			tMin, tMax = math.max(tMin, t1), math.min(tMax, t2)
			if tMin > tMax then return nil end
		end
	end
	return tMin
end

-- persos qu'on peut toucher : les autres joueurs + bots / mannequins
local function ciblesTir()
	local liste = {}
	for _, pl in ipairs(Players:GetPlayers()) do
		if pl ~= joueur and pl.Character then table.insert(liste, pl.Character) end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then
		for _, m in ipairs(bots:GetChildren()) do
			if m:IsA("Model") then table.insert(liste, m) end
		end
	end
	return liste
end

-- CONTOUR ROUGE sur les ennemis (joueurs + bots) : on les repère mieux. Seulement la partie visible (pas à
-- travers les murs). Roblox limite à 31 Highlight par écran : on reste large (12 joueurs max).
-- CONTOUR BLEU tant que le perso est PROTÉGÉ (bouclier d'apparition, demande du user 2026-12-05 : on voit qu'il est
-- invulnérable), puis fondu vers le rouge dès qu'on peut le toucher.
-- 2026-12-05 (nuit) : bleu plus voyant au respawn (le user), sans exagérer : bleu plus vif, contour plein,
-- remplissage 0,62 au lieu de 0,8 (le perso reste lisible dessous).
local CONTOUR = { ROUGE = Color3.fromRGB(255, 45, 45), BLEU = Color3.fromRGB(40, 150, 255), FONDU = 0.35, REMPLI_BLEU = 0.62 }
task.spawn(function()
	while true do
		for _, modele in ipairs(ciblesTir()) do
			local hum = modele:FindFirstChildOfClass("Humanoid")
			local h = modele:FindFirstChild("ContourEnnemi")
			local vivant = hum and hum.Health > 0
			local protege = modele:FindFirstChild("ArenaProtection") ~= nil
			if vivant and not h then
				h = Instance.new("Highlight")
				h.Name = "ContourEnnemi"
				h.FillColor = CONTOUR.BLEU
				h.FillTransparency = protege and CONTOUR.REMPLI_BLEU or 1
				h.OutlineColor = protege and CONTOUR.BLEU or CONTOUR.ROUGE
				h.OutlineTransparency = 0
				h.DepthMode = Enum.HighlightDepthMode.Occluded
				h:SetAttribute("Protege", protege)
				h.Adornee = modele
				h.Parent = modele
			elseif h and not vivant then
				h:Destroy()
			elseif h and h:GetAttribute("Protege") ~= protege then
				h:SetAttribute("Protege", protege)
				TweenService:Create(h, TweenInfo.new(CONTOUR.FONDU, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
					OutlineColor = protege and CONTOUR.BLEU or CONTOUR.ROUGE, FillTransparency = protege and CONTOUR.REMPLI_BLEU or 1,
				}):Play()
			end
		end
		task.wait(0.1)
	end
end)

-- MURS (2026-12-09) : les bras R15 dépassent d'~1 stud de la boîte de collision du perso. Collé de profil contre une
-- paroi fine (containers de Port Cargo : 0,5 stud), le bras passait À TRAVERS et se voyait de l'autre côté (capture
-- du test). Règle : si le CŒUR d'un perso (bassin, tête, 2 côtés du torse) est entièrement caché derrière la carte
-- pour NOTRE caméra, toute pièce de ce perso qui rentre dans un mur devient invisible chez nous
-- (LocalTransparencyModifier). testerTir ignore ces pièces, le serveur refuse les mêmes (verifierTir).
-- Un perso réellement à découvert (un seul point du cœur visible) n'est jamais touché par ce bloc.
do
	local paramsOcc = OverlapParams.new()
	paramsOcc.FilterType = Enum.RaycastFilterType.Include
	pcall(function() paramsOcc.CollisionGroup = "ArenaRayonTir" end)
	local paramsVue = RaycastParams.new()
	paramsVue.FilterType = Enum.RaycastFilterType.Include
	pcall(function() paramsVue.CollisionGroup = "ArenaRayonTir" end)
	local caches = {}  -- [pièce] = true : pièces qu'on a rendues invisibles
	local presMur = {} -- [modèle] = true : sa boîte (sans les pieds) touche la carte
	local prochainTri = 0
	local function montrer(p)
		caches[p] = nil
		if p.Parent then p.LocalTransparencyModifier = 0 end
	end
	local function coeurCache(modele, camPos)
		local points = {}
		for _, nom in ipairs({ "HumanoidRootPart", "Head" }) do
			local p = modele:FindFirstChild(nom)
			if p then table.insert(points, p.Position) end
		end
		local up = modele:FindFirstChild("UpperTorso")
		if up then
			table.insert(points, (up.CFrame * CFrame.new(0.8, 0, 0)).Position)
			table.insert(points, (up.CFrame * CFrame.new(-0.8, 0, 0)).Position)
		end
		for _, pt in ipairs(points) do
			local v = pt - camPos
			local r = workspace:Raycast(camPos, v, paramsVue)
			if not r or r.Distance >= v.Magnitude - 0.05 then return false end
		end
		return #points > 0
	end
	RunService.Heartbeat:Connect(function()
		local cartes = workspace:FindFirstChild("ArenaCartes")
		if not cartes then
			for p in pairs(caches) do montrer(p) end
			return
		end
		paramsOcc.FilterDescendantsInstances = { cartes }
		paramsVue.FilterDescendantsInstances = { cartes }
		local now = os.clock()
		if now >= prochainTri then
			-- 10 fois par seconde : quels persos touchent un mur ? (boîte sans le bas, sinon le sol compte toujours)
			prochainTri = now + 0.1
			table.clear(presMur)
			for _, modele in ipairs(ciblesTir()) do
				if modele:FindFirstChild("HumanoidRootPart") then
					local cf, taille = modele:GetBoundingBox()
					local haut = math.max(0.5, taille.Y - 1.2)
					local boite = Vector3.new(taille.X + 0.3, haut, taille.Z + 0.3)
					if #workspace:GetPartBoundsInBox(cf * CFrame.new(0, (taille.Y - haut) / 2, 0), boite, paramsOcc) > 0 then
						presMur[modele] = true
					end
				end
			end
		end
		local camPos = camera.CFrame.Position
		local vus = {}
		for modele in pairs(presMur) do
			if modele.Parent and coeurCache(modele, camPos) then
				local hrp = modele:FindFirstChild("HumanoidRootPart")
				for _, p in ipairs(modele:GetDescendants()) do
					if p:IsA("BasePart") and p ~= hrp and #workspace:GetPartBoundsInBox(p.CFrame, p.Size, paramsOcc) > 0 then
						caches[p] = true
						p.LocalTransparencyModifier = 1
						vus[p] = true
					end
				end
			end
		end
		for p in pairs(caches) do
			if not vus[p] then montrer(p) end
		end
	end)
end

-- ce que touche un tir : { modele, partie, zone = "tete"/"membre"/"corps", point } ou nil
-- Passe 1 (extra = 0) : précision directe sur tête, enveloppe torse/bassin sans trous et membres.
-- Passe 2 (extra = BORD_TOLERANCE) : uniquement si Passe 1 ne touche personne -> élimine les no-regs à 1-2 px du bord.
local function testerTir(origine, dir, portee)
	local distMur = portee
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		paramsMurs.FilterDescendantsInstances = { cartes }
		pcall(function() paramsMurs.CollisionGroup = "ArenaRayonTir" end)
		local mur = workspace:Raycast(origine, dir * portee, paramsMurs)
		if mur then distMur = mur.Distance end
	end
	-- MURS (2026-12-09) : les marges des hitbox ne doivent JAMAIS faire toucher à travers un mur ou un coin.
	-- Une boîte élargie touchée ne compte que si la VRAIE pièce (sans marge) est visible depuis l'œil, au point
	-- le plus proche de la ligne de tir (on essaie l'entrée dans la boîte, puis le centre projeté sur la ligne).
	-- Avant : un perso collé derrière un mur fin dépassait par sa marge et se faisait toucher.
	local function visible(cf, taille, d)
		if not cartes then return true end
		local h = taille * 0.5
		for _, dist in ipairs({ d, math.max(0, (cf.Position - origine):Dot(dir)) }) do
			local p = cf:PointToObjectSpace(origine + dir * dist)
			local q = cf * Vector3.new(math.clamp(p.X, -h.X, h.X), math.clamp(p.Y, -h.Y, h.Y), math.clamp(p.Z, -h.Z, h.Z))
			local v = q - origine
			local L = v.Magnitude
			if L < 0.05 then return true end
			local r = workspace:Raycast(origine, v, paramsMurs)
			if r == nil or r.Distance >= L - 0.05 then return true end
		end
		return false
	end
	-- le meilleur candidat VISIBLE d'une liste (le plus proche d'abord)
	local function premierVisible(liste)
		table.sort(liste, function(a, b) return a.d < b.d end)
		for _, c in ipairs(liste) do
			if visible(c.cf, c.taille, c.d) then
				return { modele = c.modele, partie = c.partie, zone = c.zone, d = c.d }
			end
		end
		return nil
	end
	local cibles = ciblesTir()
	for passe = 1, 2 do
		local extra = (passe == 1) and 0 or HITBOX.BORD_TOLERANCE
		local meilleur
		for _, modele in ipairs(cibles) do
			local hum = modele:FindFirstChildOfClass("Humanoid")
			if hum and hum.Health > 0 and not modele:FindFirstChild("ArenaProtection") then
				local limite = meilleur and meilleur.d or (distMur + HITBOX.MARGE_MUR)
				local trouve
				local tete = modele:FindFirstChild("Head")
				local candTete, candCorps = {}, {}
				-- (pièces rendues invisibles par le bloc MURS : enfoncées dans un mur, perso caché derrière = on ne les vise pas)
				if tete and tete:IsA("BasePart") and tete.LocalTransparencyModifier >= 1 then tete = nil end
				-- 1) TÊTE (prioritaire : un tir propre dans la tête compte toujours en headshot)
				if tete and tete:IsA("BasePart") then
					local m = HITBOX.TETE_MARGE + extra
					local cf = tete.CFrame * CFrame.new(0, -HITBOX.TETE_BAS / 2, 0)
					local taille = tete.Size + Vector3.new(m * 2, HITBOX.TETE_BAS + m * 2, m * 2)
					local d = rayonBoite(origine, dir, limite, cf, taille)
					if d then
						table.insert(candTete, { modele = modele, partie = tete, zone = "tete", d = d, cf = tete.CFrame, taille = tete.Size })
					end
				end
				-- Accessoires de tête (chapeau, cheveux, visage) : comptent en headshot SI au niveau de la tête ou au-dessus
				-- On renvoie toujours `partie = tete` pour une validation serveur 100 % fiable dans l'historique !
				if tete and tete:IsA("BasePart") then
					local basTete = tete.Position.Y - tete.Size.Y / 2 - HITBOX.TETE_BAS
					local mAcc = HITBOX.TETE_MARGE * 0.6 + extra
					for _, acc in ipairs(modele:GetChildren()) do
						if acc:IsA("Accessory") and ACCESSOIRES_TETE[acc.AccessoryType] then
							local h = acc:FindFirstChild("Handle")
							if h and h:IsA("BasePart") and h.Transparency < 1 and h.LocalTransparencyModifier < 1 then
								local d = rayonBoite(origine, dir, limite, h.CFrame, h.Size + Vector3.one * (mAcc * 2))
								if d and (origine + dir * d).Y >= basTete then
									-- visibilité testée sur la TÊTE (comme le serveur) : pas de faux touché sur un chapeau qui dépasse d'un mur
									table.insert(candTete, { modele = modele, partie = tete, zone = "tete", d = d, cf = tete.CFrame, taille = tete.Size })
								end
							end
						end
					end
				end
				trouve = premierVisible(candTete)
				-- 2) CORPS & ENVELOPPE UNIFIÉE (zéro trou aux aisselles, épaules, taille, glissade)
				if not trouve then
					local upper = modele:FindFirstChild("UpperTorso")
					if upper and upper:IsA("BasePart") and upper.LocalTransparencyModifier < 1 then
						local d = rayonBoite(origine, dir, limite, upper.CFrame, HITBOX.TORSE_TAILLE + Vector3.one * (extra * 2))
						if d then table.insert(candCorps, { modele = modele, partie = upper, zone = "corps", d = d, cf = upper.CFrame, taille = upper.Size }) end
					end
					local lower = modele:FindFirstChild("LowerTorso")
					if lower and lower:IsA("BasePart") and lower.LocalTransparencyModifier < 1 then
						local d = rayonBoite(origine, dir, limite, lower.CFrame, HITBOX.BASSIN_TAILLE + Vector3.one * (extra * 2))
						if d then table.insert(candCorps, { modele = modele, partie = lower, zone = "corps", d = d, cf = lower.CFrame, taille = lower.Size }) end
					end
					local mCorps = HITBOX.MARGE + extra
					for _, p in ipairs(modele:GetChildren()) do
						if p:IsA("BasePart") and p ~= tete and p.Name ~= "HumanoidRootPart" and p.Transparency < 1 and p.LocalTransparencyModifier < 1 then
							local d = rayonBoite(origine, dir, limite, p.CFrame, p.Size + Vector3.one * (mCorps * 2))
							if d then
								local n = p.Name
								local membre = n:find("Arm") or n:find("Hand") or n:find("Leg") or n:find("Foot")
								table.insert(candCorps, { modele = modele, partie = p, zone = membre and "membre" or "corps", d = d, cf = p.CFrame, taille = p.Size })
							end
						end
					end
					trouve = premierVisible(candCorps)
				end
				if trouve then meilleur = trouve end
			end
		end
		if meilleur then
			meilleur.point = origine + dir * meilleur.d
			-- (2026-12-19, kill fantôme) pour S.coupSur : la passe qui a touché (2 = tolérance de bord) et la ligne de tir
			meilleur.passe, meilleur.origine, meilleur.dir = passe, origine, dir
			return meilleur
		end
	end
	return nil
end
local paramsPersos = RaycastParams.new()
paramsPersos.FilterType = Enum.RaycastFilterType.Include
local function persoDe(o)
	local m = o and o:FindFirstAncestorOfClass("Model")
	while m do
		if m:FindFirstChildOfClass("Humanoid") then return m end
		m = m.Parent and m.Parent:FindFirstAncestorOfClass("Model")
	end
	return nil
end

-- contrôles de Roblox (coupés en match sur PC : on gère nous-mêmes les touches)
local controles
task.spawn(function()
	local ok, module = pcall(function()
		return require(joueur:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule"))
	end)
	if ok and module then controles = module:GetControls() end
end)
local function majControles()
	if not controles then return end
	if S.enArene and CLAVIER then controles:Disable() else controles:Enable() end
end

task.spawn(function()
	for _ = 1, 30 do
		local ok = pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.EmotesMenu, false)
		end)
		if ok then break end
		task.wait(0.5)
	end
end)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
-- sons préchargés au lancement : au moment du kill, on joue une copie déjà prête (pas de téléchargement)
local modelesSons = {}
local function modeleSon(id)
	local m = modelesSons[id]
	if not m then
		m = Instance.new("Sound")
		m.Name = "ArenaModeleSon"
		m.SoundId = id
		m.Parent = SoundService
		modelesSons[id] = m
	end
	return m
end
task.spawn(function()
	local aCharger = {}
	for _, s in pairs(SONS) do
		if s.demande then continue end -- (sons d'un couteau à lui : chargés avec ce couteau, S.couteaux.prechargerSons)
		for _, id in ipairs(s.ids or { s.id }) do table.insert(aCharger, modeleSon(type(id) == "table" and id.id or id)) end
	end
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(aCharger) end)
end)

-- PAS de son « ouhh » de Roblox à la mort (pour tous les persos) : on met le son « Died » à 0
local function couperSonMort(perso)
	local function verifier(o)
		if o:IsA("Sound") and o.Name == "Died" then o.Volume = 0 end
	end
	for _, o in ipairs(perso:GetDescendants()) do verifier(o) end
	perso.DescendantAdded:Connect(verifier)
end
local function brancherSonsJoueur(p)
	if p.Character then couperSonMort(p.Character) end
	p.CharacterAdded:Connect(couperSonMort)
end
for _, p in ipairs(Players:GetPlayers()) do brancherSonsJoueur(p) end
Players.PlayerAdded:Connect(brancherSonsJoueur)

-- vitesseMult (optionnel) = hauteur imposée (pas de variation au hasard, toujours le même fichier) : sert aux notes
local function jouerSon(nom, position, volumeMult, vitesseMult)
	local s = SONS[nom]
	if not s then return end
	-- (2026-12-31) `hasard` : un fichier au hasard même avec une hauteur imposée (sons des gestes d'un couteau à lui)
	local id = s.ids and s.ids[(vitesseMult and not s.hasard) and 1 or math.random(1, #s.ids)] or s.id
	local variante = type(id) == "table" and id or nil -- { id, debut, volume } : réglages propres à cette variante
	if variante then id = variante.id end
	if not id or id == "" then return end
	local son = modeleSon(id):Clone() -- copie d'un son déjà chargé : il part tout de suite
	local debut = (variante and variante.debut) or s.debut or 0
	if debut > 0 then son.TimePosition = debut end
	son.Volume = (s.volume or 0.5) * (variante and variante.volume or 1) * (volumeMult or 1) * (REG.volEffets or 0.8)
	son.PlaybackSpeed = (s.vitesse or 1) * (vitesseMult or (0.95 + math.random() * 0.1))
	if s.aigus then -- moins d'aigus : filtre (la bande des aigus, au-dessus de ~4000 Hz, baissée de « aigus » dB)
		local eq = Instance.new("EqualizerSoundEffect")
		eq.LowGain = 0
		eq.MidGain = 0
		eq.HighGain = s.aigus
		eq.Parent = son
	end
	local hote = son
	if position then
		hote = Instance.new("Part")
		hote.Anchored = true
		hote.CanCollide = false
		hote.CanQuery = false
		hote.CanTouch = false
		hote.Transparency = 1
		hote.Size = Vector3.new(0.2, 0.2, 0.2)
		hote.CFrame = CFrame.new(position)
		hote.Parent = effetsLocaux
		son.RollOffMinDistance = 10
		son.RollOffMaxDistance = 300
		son.Parent = hote
	else
		son.Parent = SoundService
	end
	son:Play()
	Debris:AddItem(hote, 6)
	-- fin : on coupe le fichier à ce moment-là (fondu très court), pour n'en garder qu'un morceau
	if s.fin then
		task.delay(math.max(0, (s.fin - debut) / math.max(0.01, son.PlaybackSpeed) - 0.03), function()
			if son.Parent then
				TweenService:Create(son, TweenInfo.new(0.03), { Volume = 0 }):Play()
				Debris:AddItem(son, 0.05)
			end
		end)
	end
	-- atténuation douce à la fin du son
	if s.fondu and s.fondu > 0 then
		task.spawn(function()
			if not son.IsLoaded then son.Loaded:Wait() end
			local duree = math.max(0, son.TimeLength - debut) / math.max(0.01, son.PlaybackSpeed)
			task.wait(math.max(0, duree - s.fondu))
			if son.Parent then
				TweenService:Create(son, TweenInfo.new(s.fondu, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Volume = 0 }):Play()
			end
		end)
	end
	return son
end

-- TIRS DES AUTRES (joueurs et bots, demande du user 2026-12-06) : on entend leurs tirs avec SONS.tirAdverse, un son
-- de revolver sec et claquant (comme le clip Medal du user), TOUJOURS le même (pas celui de ton skin, pas de
-- variation de hauteur), qui part de leur arme
-- (son 3D : on entend aussi de quel côté ça tire). EFFET DE DISTANCE :
--  - plus le tireur est loin, moins c'est fort (atténuation « InverseTapered » : naturelle de près, finit à 0 à LOIN)
--  - de loin le son devient sourd (on enlève les aigus, comme un vrai coup de feu au loin)
local SON_DISTANCE = {
	VOLUME = 1.0,       -- force d'un tir tout proche (multiplie SONS.tirAdverse.volume) : tout près = aussi fort que ton tir
	PUNCH = 2,          -- dB de graves en plus (le « boum » du tir du clip est un peu plus rond que le son brut)
	DOUX = -4,          -- dB d'aigus en moins même de près (le user le trouvait un peu trop aigu)
	PRES = 20,          -- studs : en dessous, plein volume
	LOIN = 500,         -- studs : au-delà, on n'entend plus rien
	SOURD_DEBUT = 25,   -- studs : à partir de là les aigus commencent à baisser
	SOURD_FIN = 200,    -- studs : ici le son est le plus étouffé
	AIGUS_MIN = -26,    -- dB d'aigus en moins tout au loin
	MEDIUMS_MIN = -9,   -- dB de médiums en moins tout au loin (les graves restent : le « boum » s'entend de loin)
}
local function jouerTirDistant(position)
	local cam = workspace.CurrentCamera
	local dist = cam and (cam.CFrame.Position - position).Magnitude or 0
	if dist > SON_DISTANCE.LOIN then return end
	local hote = Instance.new("Part")
	hote.Name = "SonTir"
	hote.Anchored = true
	hote.CanCollide = false
	hote.CanQuery = false
	hote.CanTouch = false
	hote.Transparency = 1
	hote.Size = Vector3.new(0.2, 0.2, 0.2)
	hote.CFrame = CFrame.new(position)
	hote.Parent = effetsLocaux
	Debris:AddItem(hote, 4)
	local sourd = math.clamp((dist - SON_DISTANCE.SOURD_DEBUT) / (SON_DISTANCE.SOURD_FIN - SON_DISTANCE.SOURD_DEBUT), 0, 1)
	sourd = sourd * (2 - sourd) -- étouffe vite au début, puis de moins en moins
	local s = SONS.tirAdverse
	local son = modeleSon(s.id):Clone() -- copie d'un son déjà chargé : il part tout de suite
	son.Volume = s.volume * SON_DISTANCE.VOLUME * (REG.volEffets or 0.8)
	son.PlaybackSpeed = s.vitesse -- toujours la même hauteur
	son.RollOffMode = Enum.RollOffMode.InverseTapered
	son.RollOffMinDistance = SON_DISTANCE.PRES
	son.RollOffMaxDistance = SON_DISTANCE.LOIN
	local eq = Instance.new("EqualizerSoundEffect")
	eq.LowGain = SON_DISTANCE.PUNCH
	eq.MidGain = SON_DISTANCE.MEDIUMS_MIN * sourd
	eq.HighGain = SON_DISTANCE.DOUX + SON_DISTANCE.AIGUS_MIN * sourd
	eq.Parent = son
	son.Parent = hote
	son:Play()
	-- fin en fondu (la queue du coup de feu s'éteint doucement au lieu de couper net) ; « coupe » = fin imposée
	task.spawn(function()
		if not son.IsLoaded then son.Loaded:Wait() end
		local fin = s.coupe or son.TimeLength
		task.wait(math.max(0, fin / math.max(0.01, son.PlaybackSpeed) - s.fondu))
		if son.Parent then
			TweenService:Create(son, TweenInfo.new(s.fondu, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Volume = 0 }):Play()
		end
	end)
end

-- SÉRIE DE KILLS (demande du user) : chaque kill d'une même vie a son propre son, de plus en plus aigu,
-- jusqu'au 4e ; au 5e (et à chaque kill suivant) : « tou-tou-tou-touuuu », le son « ACE ».
-- On repart du 1er son dès qu'on meurt. Notes = carillon sous licence Roblox (déjà utilisé par le skin Gaia),
-- joué à différentes hauteurs : do, mi, sol, do aigu (accord majeur qui monte).
local NOTE_ID = "rbxassetid://97831431233822"
local SERIE_HAUTEUR = { 1.0, 1.12, 1.26, 1.41 } -- hauteur du son de kill pour les kills 1 à 4
-- sons sous licence (Pro Sound Effects, déjà utilisés par le skin Gaia) pour la COUCHE FINALE de l'ACE
local FINAL_WHOOSH, FINAL_CLUNK, FINAL_ESPRIT = "rbxassetid://9125517884", "rbxassetid://9125626478", "rbxassetid://9119467553"
task.spawn(function()
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync({ modeleSon(NOTE_ID), modeleSon(FINAL_WHOOSH), modeleSon(FINAL_CLUNK), modeleSon(FINAL_ESPRIT) })
	end)
end)
-- joue un son à hauteur EXACTE (aucun hasard : le N-ième kill sonne toujours pareil), coupé en douceur après « duree »
local function jouerNote(vitesse, volume, duree, id)
	local son = modeleSon(id or NOTE_ID):Clone()
	son.Volume = volume * (REG.volEffets or 0.8)
	son.PlaybackSpeed = vitesse
	son.Parent = SoundService
	son:Play()
	Debris:AddItem(son, duree + 1)
	-- note coupée en douceur au bout de « duree » (courte = « tou », longue = « touuuu »)
	task.delay(duree, function()
		if son.Parent then
			TweenService:Create(son, TweenInfo.new(math.min(0.25, duree), Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Volume = 0 }):Play()
		end
	end)
end
-- COUCHE FINALE de l'ACE (demande du user : « à partir du 5e c'est le FINAL, plus de sons addictifs qui vont
-- ensemble », en gardant ceux d'avant). Ajoutée par-dessus TOUS les ACE (skin ou normal), tout en do majeur :
--  - un souffle qui MONTE juste avant le grand accord (on sent que ça arrive)
--  - un BOOM grave + le do une octave plus bas sous l'accord (ça remplit, ça « tape »)
--  - « ti-ti-ti-tiiing » : 4 notes cristal qui grimpent tout en haut juste après (la récompense)
--  - un scintillement d'éclats, puis l'ÉCHO de l'accord, plus doux (comme une salle qui résonne)
-- { moment (s), vitesse, volume, duree, id (nil = carillon) }
local COUCHE_FINALE_ACE = {
	{ 0.18, 0.55, 0.35, 0.40, FINAL_WHOOSH },  -- souffle qui monte vers l'accord
	{ 0.44, 0.45, 0.70, 1.20, FINAL_CLUNK },   -- BOOM grave sous l'accord
	{ 0.44, 0.50, 0.45, 1.20 },                -- do grave (octave en dessous)
	{ 0.70, 2.00, 0.30, 0.10 },                -- ti   (do)
	{ 0.78, 2.52, 0.30, 0.10 },                -- ti   (mi)
	{ 0.86, 3.00, 0.30, 0.10 },                -- ti   (sol)
	{ 0.94, 4.00, 0.32, 0.60 },                -- tiiing (do tout en haut)
	{ 0.95, 1.60, 0.25, 0.90, FINAL_ESPRIT },  -- scintillement d'éclats
	{ 1.30, 1.00, 0.20, 0.80 },                -- ÉCHO de l'accord : do
	{ 1.30, 1.50, 0.16, 0.80 },                --                    sol
	{ 1.30, 2.00, 0.18, 0.80 },                --                    do aigu
}
local function jouerCoucheFinaleAce()
	for _, c in ipairs(COUCHE_FINALE_ACE) do
		task.delay(c[1], jouerNote, c[2], c[3], c[4], c[5])
	end
end

-- ACE DU SHERIFF GAIA (5e kill et après) : après plusieurs essais (phrase de 4 notes, « rafale »), le user a choisi
-- le 2026-12-05 de revenir à l'ANCIEN ACE propre au skin : ailes, arpège et accord cristal (AnimsSkins.ace),
-- avec la couche finale par-dessus. Ajouts du user (même jour) :
--  - TOUT le son du 4e kill par-dessus (le « tam » 1.41 + sa note cristal + la touche « cling » du skin)
--  - une montée d'orchestre qui finit sur un arrêt SEC, et cet arrêt doit arriver TÔT : dans le fichier (3,45 s) la
--    montée culmine à ~3,3 s et s'arrête net à 3,45 s -> on la démarre à 2,3 s, en 1,3x : l'arrêt tombe ~0,9 s après
--    le kill, juste après le grand accord cristal de l'ACE (0,45 s)
local ACE_MONTEE = "rbxassetid://9039693350" -- APM Music « Dramatic Whoosh » : montée d'orchestre qui finit par un stop
local MONTEE = { DEBUT = 2.3, VITESSE = 1.3, VOLUME = 0.7 }
task.spawn(function()
	pcall(function() game:GetService("ContentProvider"):PreloadAsync({ modeleSon(ACE_MONTEE) }) end)
end)
local function jouerAceGaia()
	if animsSkins and animsSkins.ace then pcall(animsSkins.ace, S.vue, REG.volEffets) end
	-- le son du 4e kill, en entier (comme jouerSonKill pour n = 4, + la touche du skin)
	jouerSon("kill", nil, 1, SERIE_HAUTEUR[4])
	jouerNote(0.85 + 0.17 * 4, 0.35 + 0.05 * 4, 0.35)
	if animsSkins and animsSkins.kill then pcall(animsSkins.kill, S.vue, REG.volEffets) end
	jouerCoucheFinaleAce()
	local son = modeleSon(ACE_MONTEE):Clone()
	son.Volume = MONTEE.VOLUME * (REG.volEffets or 0.8)
	son.PlaybackSpeed = MONTEE.VITESSE
	son.TimePosition = MONTEE.DEBUT
	son.Parent = SoundService
	son:Play()
	Debris:AddItem(son, 3)
end

-- Chaque N-ième kill d'une vie sonne TOUJOURS pareil (même fichier, même hauteur, aucun hasard) ; la série
-- repart de 0 à la mort et à chaque nouveau perso (réapparition, retour au lobby).
-- renvoie true si c'est l'ACE PROPRE AU SKIN qui a été joué (alors on ne rejoue pas la petite touche de kill du skin)
local function jouerSonKill(auSheriff, auCouteau)
	S.serieKills = (S.serieKills or 0) + 1
	local n = S.serieKills
	-- Série RGX = la série de sons de la PARTIE : remise à 0 à la mort, à chaque nouveau perso et en fin de partie
	-- (2026-12-09 : elle ne suit plus KillStreakPersistant, qui passait d'une partie à l'autre). TOUS les kills la font
	-- monter : au Sheriff, au couteau ou au baril
	S.serieKillsRGX = (S.serieKillsRGX or 0) + 1
	-- KILL AU COUTEAU (2026-12-09, le user : « tous les couteaux doivent utiliser exactement le même son de kill »,
	-- « associé à la catégorie couteau, et non à un skin ») : toujours le même son (même fichier, même hauteur), quel
	-- que soit le skin du Sheriff rangé (avant, un kill au couteau prenait la série RGX ou Water Gun du Sheriff) ; les
	-- séries ci-dessus montent quand même (le kill suivant au Sheriff garde son rang)
	if auCouteau then
		-- (2026-12-10) exception voulue par le user : le couteau du bundle Hollyquill a son propre son de kill
		if S.vue and S.vue.type == "Knife" and S.vue.estHolly and SONS.hqkKill.id ~= "" then
			jouerSon("hqkKill", nil, 1, 1)
		else
			jouerSon("killCouteau", nil, 1, 1)
			-- (2026-12-31) + la signature d'un couteau à lui (SWITCHBACK, LAST TRAIN), selon la série
			if S.vue and S.vue.couteau then
				local nomS, volS, hautS = S.couteaux.kill(S.vue, S.serieKillsRGX)
				if nomS then jouerSon(nomS, nil, volS or 1, hautS or 1) end
			end
		end
		return true
	end
	-- (2026-12-10) BUNDLE HOLLYQUILL (Sheriff en main, sinon rangé dans le sac) : sa série 1 -> 5 (carillon de Noël qui
	-- monte), puis le 5e un cran plus haut à chaque kill ; en main, les piquants se hérissent et les ampoules dansent
	do
		local holly = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.profil == "Hollyquill"
		if not holly and not (S.vue and S.vue.type == "Sheriff") then
			local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
			local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
			holly = sh ~= nil and sh:GetAttribute("Profil") == "Hollyquill"
		end
		if holly and animsSkins and animsSkins.killHolly then
			local ok, joue = pcall(animsSkins.killHolly, S.vue, S.serieKillsRGX, REG.volEffets)
			if ok and joue then
				if S.serieKillsRGX >= 5 then S.secousse = math.max(S.secousse or 0, 0.65) end
				return true
			end
		end
	end
	-- (2026-12-11) WYRMFIRE (Sheriff en main, sinon rangé dans le sac) : sa série 1 -> 5 (le dragon gronde, puis rugit
	-- sur des tambours de guerre), le 5e un cran plus haut à chaque kill ; en main, la lave flambe et les yeux éclatent
	do
		local wyrm = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.profil == "Wyrmfire"
		if not wyrm and not (S.vue and S.vue.type == "Sheriff") then
			local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
			local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
			wyrm = sh ~= nil and sh:GetAttribute("Profil") == "Wyrmfire"
		end
		if wyrm and animsSkins and animsSkins.killWyrm then
			local ok, joue = pcall(animsSkins.killWyrm, S.vue, S.serieKillsRGX, REG.volEffets)
			if ok and joue then
				if S.serieKillsRGX >= 5 then S.secousse = math.max(S.secousse or 0, 0.8) end
				return true
			end
		end
	end
	-- (2026-12-16) LÉGENDAIRE REQUIEM (Sheriff en main ou rangé) : crescendo cloche cathédrale Do mineur 1 -> 5+
	do
		local req = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.profil == "Requiem"
		if not req and not (S.vue and S.vue.type == "Sheriff") then
			local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
			local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
			req = sh ~= nil and sh:GetAttribute("Profil") == "Requiem"
		end
		if req and animsSkins and animsSkins.killRequiem then
			local ok, joue = pcall(animsSkins.killRequiem, S.vue, S.serieKillsRGX, REG.volEffets)
			if ok and joue then
				if S.serieKillsRGX >= 5 then S.secousse = math.max(S.secousse or 0, 0.78) end
				return true
			end
		end
	end
	-- (2026-12-22) SKINS PREMIUM (SkinsPremium : Dawnlotus, Reckoning ; Sheriff en main, sinon rangé) : leur série 1 -> 5
	do
		local profil
		if S.vue and S.vue.type == "Sheriff" then
			profil = S.vue.profil
		else
			local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
			local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
			profil = sh and sh:GetAttribute("Profil")
		end
		local fiche = profil and animsSkins and animsSkins.premium and animsSkins.premium.FICHES[profil]
		if fiche then
			local ok, joue = pcall(animsSkins.killPremium, profil, S.vue, S.serieKillsRGX, REG.volEffets)
			if ok and joue then
				if S.serieKillsRGX >= 5 then S.secousse = math.max(S.secousse or 0, fiche.secousse) end
				return true
			end
		end
	end
	-- skin RGX ? (l'arme en main, sinon le Sheriff rangé dans le sac : un kill au baril sonne comme le skin)
	local rgx = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.estRGX == true
	if not rgx and not (S.vue and S.vue.type == "Sheriff") then
		local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
		local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
		rgx = sh ~= nil and (sh:GetAttribute("EstRGX") == true or sh:FindFirstChild("Aile_Gauche", true) ~= nil)
	end
	-- Sheriff RGX : suite sonore dédiée crescendo 1 -> 2 -> 3 -> 4 -> 5+ (« ça pète ! »), variantes au-delà de 5
	if rgx and animsSkins and animsSkins.killRGX then
		local rangRGX = S.serieKillsRGX
		if auSheriff and S.vue and S.vue.estRGX then
			pcall(animsSkins.killRGX, S.vue, rangRGX, REG.volEffets)
		elseif animsSkins.killRGXSon then
			pcall(animsSkins.killRGXSon, rangRGX, REG.volEffets)
		end
		-- Petit punch caméra supplémentaire à partir du 5e kill
		if rangRGX >= 5 then
			S.secousse = math.max(S.secousse or 0, 0.65)
		end
		return true
	end
	-- Sheriff Water Gun (en main, sinon rangé dans le sac) : sons de kill AQUATIQUES 1 -> 5, puis la série spéciale 6+
	-- (2026-12-09 ; même série que le RGX : remise à 0 à la mort). Renvoie false : la touche visuelle du skin (la
	-- boule bouillonne, le canal flashe) est jouée ensuite par l'appelant.
	local eau = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.estEau == true
	if not eau and not (S.vue and S.vue.type == "Sheriff") then
		local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
		local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
		eau = sh ~= nil and sh:FindFirstChild("Reservoir_Verre_G", true) ~= nil
	end
	if eau and animsSkins and animsSkins.killEau then
		local ok, joue = pcall(animsSkins.killEau, S.serieKillsRGX, REG.volEffets)
		if ok and joue then
			if S.serieKillsRGX >= 5 then S.secousse = math.max(S.secousse or 0, 0.65) end
			return false
		end
	end
	-- (2026-12-15) TIER 3 RARE (profil « Rare » : Valkyrie, Tempest, Phantom, Inferno, Chronos, Ronin, Pulse, Eclipse) :
	-- suite sonore crescendo 1 -> 5+ + flash cinétique (ailes & néons) sur l'arme en main
	do
		local rare = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.profil == "Rare"
		if not rare and not (S.vue and S.vue.type == "Sheriff") then
			local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
			local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
			rare = sh ~= nil and sh:GetAttribute("Profil") == "Rare"
		end
		if rare and animsSkins and animsSkins.killRare then
			local ok, joue = pcall(animsSkins.killRare, S.vue, S.serieKillsRGX, REG.volEffets)
			if ok and joue then
				local k = S.serieKillsRGX
				if k >= 5 then
					S.secousse = math.max(S.secousse or 0, 0.65)
				elseif k >= 2 then
					S.secousse = math.max(S.secousse or 0, 0.14 * (k - 1))
				end
				return true
			end
		end
	end
	-- (2026-12-15) TIER 4 EPIC v2 (profil « Epic » : 10 signatures audio de kill propres à chaque skin)
	do
		local epic = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.profil == "Epic"
		local epicId = epic and S.vue.skinId or nil
		if not epic and not (S.vue and S.vue.type == "Sheriff") then
			local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
			local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
			if sh and sh:GetAttribute("Profil") == "Epic" then
				epic = true
				epicId = sh:GetAttribute("Skin")
			end
		end
		if epic and animsSkins and animsSkins.killEpic then
			local ok, joue = pcall(animsSkins.killEpic, S.vue, S.serieKillsRGX, REG.volEffets, epicId)
			if ok and joue then
				local k = S.serieKillsRGX
				if k >= 5 then
					S.secousse = math.max(S.secousse or 0, 0.72)
				elseif k >= 2 then
					S.secousse = math.max(S.secousse or 0, 0.16 * (k - 1))
				end
				return true
			end
		end
	end
	-- (2026-12-10) SKINS DE BASE (profil « Basique », en main ou rangé dans le sac), sans touche de skin par-dessus.
	-- (2026-12-10 soir, le user : « une série de 1 à 5 ») : la série de la partie, comme le RGX et le Water Gun
	local basique = S.vue ~= nil and S.vue.type == "Sheriff" and S.vue.profil == "Basique"
	if not basique and not (S.vue and S.vue.type == "Sheriff") then
		local perso, sac = joueur.Character, joueur:FindFirstChildOfClass("Backpack")
		local sh = (perso and perso:FindFirstChild("Sheriff")) or (sac and sac:FindFirstChild("Sheriff"))
		basique = sh ~= nil and sh:GetAttribute("Profil") == "Basique"
	end
	if basique and animsSkins and animsSkins.killBasique then
		local ok, joue = pcall(animsSkins.killBasique, REG.volEffets, S.serieKillsRGX)
		if ok and joue then
			local k = S.serieKillsRGX
			if k >= 5 then S.secousse = math.max(S.secousse or 0, 0.65) end
			-- (2026-12-11, le user : « de 1 à 4, que ça monte en intensité ») : à partir du 2e, une note de plus en
			-- plus aiguë et forte par-dessus + une secousse qui grandit
			if k >= 2 and k <= 4 then
				jouerNote(0.85 + 0.17 * k, 0.30 + 0.10 * k, 0.30 + 0.05 * k)
				S.secousse = math.max(S.secousse or 0, 0.15 * (k - 1))
			end
			return true
		end
	end
	if n <= 4 then
		jouerSon("kill", nil, 1, SERIE_HAUTEUR[n])
		-- à partir du 2e kill, une note par-dessus, plus aiguë à chaque kill : on entend la série monter
		if n >= 2 then jouerNote(0.85 + 0.17 * n, 0.35 + 0.05 * n, 0.35) end
	elseif auSheriff and animsSkins and animsSkins.gaia and select(2, pcall(animsSkins.gaia, S.vue)) == true then
		-- ACE du skin Gaia : la « rafale » (voir jouerAceGaia)
		jouerAceGaia()
		return true
	else
		jouerCoucheFinaleAce()
		-- ACE : le kill bien aigu + « tou-tou-tou-touuuu » (3 notes courtes qui montent, puis une longue en haut)
		jouerSon("kill", nil, 1.05, 1.5)
		local notes = {
			{ 0.06, 1.00, 0.45, 0.09 },
			{ 0.18, 1.26, 0.50, 0.09 },
			{ 0.30, 1.50, 0.55, 0.09 },
			{ 0.42, 2.00, 0.70, 0.90 }, -- touuuu
		}
		for _, nt in ipairs(notes) do
			task.delay(nt[1], jouerNote, nt[2], nt[3], nt[4])
		end
	end
end

local function cadre(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = THEME.carte
	for k, v in pairs(props) do f[k] = v end
	f.Parent = parent
	return f
end
local function texte(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.TextColor3 = THEME.texte
	t.Font = F.gras
	t.TextSize = 16
	for k, v in pairs(props) do t[k] = v end
	t.Parent = parent
	return t
end
local function bouton(parent, props)
	local b = Instance.new("TextButton")
	b.BorderSizePixel = 0
	b.BackgroundColor3 = THEME.carte2
	b.TextColor3 = THEME.texte
	b.Font = F.titre
	b.TextSize = 16
	for k, v in pairs(props) do b[k] = v end
	b.Parent = parent
	return b
end
local function arrondi(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r or 8)
	c.Parent = o
	return o
end
local function contour(o, ep, couleur, transparence)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 1
	s.Color = couleur or Color3.new(1, 1, 1)
	s.Transparency = transparence or 0.9
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end
local function echapper(t)
	return (tostring(t):gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end
-- OMBRE DE COIN du HUD (2026-12-07, le user : « fais un truc plus récent », il n'aimait pas les panneaux) : pas de
-- boîtes, juste une ombre douce qui part du coin de l'écran et s'efface vers le centre (comme les FPS récents) ;
-- les chiffres blancs restent lisibles même sur une map claire (sable de Dunes). ZIndex 0 = derrière le HUD.
local function ombreCoin(parent, droite)
	-- deux fondus multipliés (un CanvasGroup qui s'efface vers le HAUT, une couche dedans qui s'efface vers le
	-- CENTRE) : l'ombre n'a aucun bord visible
	local groupe = Instance.new("CanvasGroup")
	groupe.AnchorPoint = droite and Vector2.new(1, 1) or Vector2.new(0, 1)
	groupe.Position = droite and UDim2.fromScale(1, 1) or UDim2.fromScale(0, 1)
	groupe.Size = UDim2.fromOffset(640, 260)
	groupe.BackgroundTransparency = 1
	groupe.BorderSizePixel = 0
	groupe.ZIndex = 0
	groupe.Parent = parent
	local gv = Instance.new("UIGradient")
	gv.Rotation = 90 -- haut -> bas
	gv.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 0.45), NumberSequenceKeypoint.new(1, 0) })
	gv.Parent = groupe
	local f = cadre(groupe, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0) })
	local gh = Instance.new("UIGradient")
	gh.Rotation = droite and 180 or 0 -- du bord de l'écran vers le centre
	gh.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.42), NumberSequenceKeypoint.new(0.5, 0.7), NumberSequenceKeypoint.new(1, 1) })
	gh.Parent = f
	return groupe
end
-- balles : jaune = chargée, sombre = vide (clip du user)
local JAUNE_BALLE = Color3.fromRGB(255, 198, 45)
local VIDE_BALLE = Color3.fromRGB(40, 42, 50)
-- cartes d'armes : fond, et couleur de RARETÉ d'un skin d'après son prix (gris = de base ... orange = légendaire)
local FOND_CARTE = Color3.fromRGB(34, 36, 44)
-- (2026-12-15) = LobbyCommun.C.RARETES (COMMON gris, UNCOMMON vert, RARE bleu, EPIC violet, LEGENDARY or,
-- MYTHIC rouge), mêmes seuils prixEq ; avant, MYTHIC sortait en orange
local RARETES = {
	{ 0, Color3.fromRGB(160, 168, 182) }, { 300, Color3.fromRGB(60, 205, 95) }, { 1000, Color3.fromRGB(50, 135, 255) },
	{ 3000, Color3.fromRGB(165, 85, 255) }, { 8000, Color3.fromRGB(255, 170, 30) }, { 12000, Color3.fromRGB(255, 45, 70) },
}
local function couleurRarete(prix)
	local c = RARETES[1][2]
	for _, r in ipairs(RARETES) do
		if (prix or 0) >= r[1] then c = r[2] end
	end
	return c
end
local function infosSkin(id)
	local ok, liste = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Skins") or "[]") end)
	if ok and type(liste) == "table" then
		for _, s in ipairs(liste) do
			if s.id == id then return s end
		end
	end
	return nil
end

-- réticule (même dessin que l'aperçu du menu)
local function construireViseur(parent, r)
	parent:ClearAllChildren()
	local ok, couleur = pcall(Color3.fromHex, r.viseurCouleur or "#00FF7F")
	if not ok then couleur = Color3.new(1, 1, 1) end
	local th = math.max(1, math.floor(r.viseurEpaisseur or 2))
	local L = math.max(2, math.floor(7 * (r.viseurTaille or 1)))
	local style = r.viseurStyle or "Cross"
	local elems = {}
	local function trait(w, h)
		local f = Instance.new("Frame")
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.BorderSizePixel = 0
		f.BackgroundColor3 = couleur
		f.Size = UDim2.fromOffset(w, h)
		f.Position = UDim2.fromScale(0.5, 0.5)
		f.Parent = parent
		if r.viseurContour then
			local s = Instance.new("UIStroke")
			s.Thickness = 1
			s.Color = Color3.new(0, 0, 0)
			s.Transparency = 0.3
			s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
			s.Parent = f
		end
		return f
	end
	if style == "Cross" or style == "Cross + Dot" or style == "T-Shape" then
		for _, d in ipairs({ Vector2.new(0, -1), Vector2.new(0, 1), Vector2.new(-1, 0), Vector2.new(1, 0) }) do
			if not (style == "T-Shape" and d.Y == -1) then
				local f = (d.X == 0) and trait(th, L) or trait(L, th)
				table.insert(elems, { f = f, d = d })
			end
		end
	end
	if style == "Cross + Dot" or style == "Dot" or style == "Circle" then
		local taille = (style == "Dot") and th + 2 or th
		local f = trait(taille, taille)
		if style == "Dot" then arrondi(f, 99) end
	end
	local cercle
	if style == "Circle" then
		cercle = Instance.new("Frame")
		cercle.AnchorPoint = Vector2.new(0.5, 0.5)
		cercle.Position = UDim2.fromScale(0.5, 0.5)
		cercle.BackgroundTransparency = 1
		cercle.Parent = parent
		arrondi(cercle, 999)
		local s = Instance.new("UIStroke")
		s.Thickness = th
		s.Color = couleur
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Parent = cercle
	end
	return function(ecart)
		for _, e in ipairs(elems) do
			local off = ecart + L / 2
			e.f.Position = UDim2.new(0.5, e.d.X * off, 0.5, e.d.Y * off)
		end
		if cercle then
			local t = math.floor((ecart + L / 2) * 2)
			cercle.Size = UDim2.fromOffset(t, t)
		end
	end
end

---------------------------------------------------------------------------
-- HUD
---------------------------------------------------------------------------
local UI = {}
local gui = Instance.new("ScreenGui")
gui.Name = "ArenaHUD"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 1
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = joueur:WaitForChild("PlayerGui")
-- (LOBBY v3) la barre du passe en match (BarrePasse) suit la même mise en page PC / téléphone
gui:SetAttribute("Tactile", TACTILE)

UI.Ecran = require(ReplicatedStorage:WaitForChild("EchelleEcran")) -- (2026-12-21) tailles par écran + boutons tactiles
UI.echelle = Instance.new("UIScale")
UI.echelle.Parent = gui
UI.combat = cadre(gui, { Name = "Combat", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
-- flash de dégâts sur les BORDS uniquement (laisse le centre / viseur limpide en duel)
do
	UI.flash = Instance.new("CanvasGroup")
	UI.flash.Name = "FlashBords"
	UI.flash.Size = UDim2.fromScale(1, 1)
	UI.flash.BackgroundTransparency = 1
	UI.flash.BorderSizePixel = 0
	UI.flash.GroupTransparency = 1
	UI.flash.ZIndex = 1
	UI.flash.Parent = UI.combat
	local rougeBords = Color3.fromRGB(235, 24, 42)
	local bords = {
		{ UDim2.fromScale(0, 0), UDim2.fromScale(1, 0.16), 90 },
		{ UDim2.fromScale(0, 0.84), UDim2.fromScale(1, 0.16), -90 },
		{ UDim2.fromScale(0, 0), UDim2.fromScale(0.11, 1), 0 },
		{ UDim2.fromScale(0.89, 0), UDim2.fromScale(0.11, 1), 180 },
	}
	for _, b in ipairs(bords) do
		local f = cadre(UI.flash, { Position = b[1], Size = b[2], BackgroundColor3 = rougeBords })
		local g = Instance.new("UIGradient")
		g.Rotation = b[3]
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(0.55, 0.65), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = f
	end
end
UI.viseur = cadre(UI.combat, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(160, 160), BackgroundTransparency = 1 })
-- réticule gardé en pixels réels 1:1 (traits nets même quand le HUD se met à l'échelle)
UI.viseurEchelle = Instance.new("UIScale")
UI.viseurEchelle.Parent = UI.viseur
do
	local function majEchelleHUD()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		local s = UI.Ecran.hud(vs) -- (2026-12-21 : téléphone ~0,6 au lieu de 0,85 ; PC inchangé)
		UI.echelle.Scale = s
		UI.viseurEchelle.Scale = 1 / s
	end
	local function brancherCam(cam)
		if not cam then return end
		cam:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelleHUD)
		majEchelleHUD()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() brancherCam(workspace.CurrentCamera) end)
	brancherCam(camera)
end
UI.viseurGroupe = Instance.new("CanvasGroup")
UI.viseurGroupe.Size = UDim2.fromScale(1, 1)
UI.viseurGroupe.BackgroundTransparency = 1
UI.viseurGroupe.Parent = UI.viseur
local majViseur = construireViseur(UI.viseurGroupe, REG)

-- hitmarker
do
	UI.hit = Instance.new("CanvasGroup")
	UI.hit.AnchorPoint = Vector2.new(0.5, 0.5)
	UI.hit.Position = UDim2.fromScale(0.5, 0.5)
	UI.hit.Size = UDim2.fromOffset(44, 44)
	UI.hit.BackgroundTransparency = 1
	UI.hit.GroupTransparency = 1
	UI.hit.Parent = UI.combat
	-- 4 pétales en X avec un contour noir (style cartoon) ; UIScale = le « rebond » du hitmarker
	UI.hitEchelle = Instance.new("UIScale")
	UI.hitEchelle.Parent = UI.hit
	UI.hitBarres = {}
	for i = 0, 3 do
		local a = 45 + i * 90
		local r = math.rad(a)
		local b = cadre(UI.hit, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, math.cos(r) * 13, 0.5, math.sin(r) * 13),
			Size = UDim2.fromOffset(15, 4), Rotation = a, BackgroundColor3 = Color3.new(1, 1, 1),
		})
		local coin = Instance.new("UICorner")
		coin.CornerRadius = UDim.new(1, 0)
		coin.Parent = b
		local trait = Instance.new("UIStroke")
		trait.Color = Color3.new(0, 0, 0)
		trait.Thickness = 1.5
		trait.Parent = b
		table.insert(UI.hitBarres, b)
	end
end

-- munitions (bas droite)
do
	-- (2026-12-07, clip du user) : juste au-dessus des cartes d'armes, [capsules] [gros chiffre] [/6] ; c'est un
	-- CanvasGroup pour que tout le bloc s'efface d'un coup quand on passe au couteau (et revienne avec le revolver)
	UI.mun = Instance.new("CanvasGroup")
	-- (2026-12-21) au doigt, une seule ligne en bas au milieu comme Arène : [vie] [cartes d'armes] [balles]
	UI.mun.AnchorPoint = Vector2.new(1, 1)
	UI.mun.Position = TACTILE and UDim2.new(0.5, 278, 1, -18) or UDim2.new(1, -28, 1, -110)
	UI.mun.Size = UDim2.fromOffset(240, 66)
	UI.mun.BackgroundTransparency = 1
	UI.mun.BorderSizePixel = 0
	UI.mun.Parent = UI.combat
	if not TACTILE then
		ombreCoin(UI.combat, false)
		ombreCoin(UI.combat, true)
	end
	UI.nomArme = texte(UI.mun, { Visible = false, Text = "" }) -- (le nom est maintenant sur la carte de l'arme)
	UI.balles = texte(UI.mun, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -32, 1, -2), Size = UDim2.fromOffset(80, 52), Text = "6", Font = F.titre, TextSize = TACTILE and 40 or 50, TextXAlignment = Enum.TextXAlignment.Right })
	local tb = Instance.new("UIStroke")
	tb.Thickness = 2.5
	tb.LineJoinMode = Enum.LineJoinMode.Round
	tb.Parent = UI.balles
	UI.ballesEchelle = Instance.new("UIScale")
	UI.ballesEchelle.Parent = UI.balles
	UI.ballesMax = texte(UI.mun, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, 0, 1, -10), Size = UDim2.fromOffset(30, 22), Text = "/6", Font = F.titre, TextSize = 19, TextXAlignment = Enum.TextXAlignment.Left })
	local tm = Instance.new("UIStroke")
	tm.Thickness = 2
	tm.LineJoinMode = Enum.LineJoinMode.Round
	tm.Parent = UI.ballesMax
	-- les 6 balles du barillet : capsules jaunes (chargées) / sombres (vides), la 1re à partir vers la gauche
	UI.pastilles = {}
	for i = 1, 6 do
		local p = arrondi(cadre(UI.mun, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -84 - (i - 1) * 11, 1, -28), Size = UDim2.fromOffset(7, 20), BackgroundColor3 = JAUNE_BALLE }), 4)
		contour(p, 1, Color3.new(0, 0, 0), 0.55)
		UI.pastilles[i] = p
	end
	UI.indice = texte(UI.mun, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), Size = UDim2.fromOffset(240, 16), Text = "", Font = F.titre, TextSize = 11, TextColor3 = JAUNE_BALLE, TextXAlignment = Enum.TextXAlignment.Right })
	do
		local ti = Instance.new("UIStroke")
		ti.Thickness = 1.8
		ti.LineJoinMode = Enum.LineJoinMode.Round
		ti.Parent = UI.indice
	end
end

-- vie (bas gauche) : gros chiffre + barre moderne (dégâts = traînée blanche, soin = vert) + aides des touches au-dessus
local VIE_PLEINE = Color3.fromRGB(60, 200, 255) -- bleu vif (le user ne voulait pas de vert, 2026-12-07)
local VIE_JAUNE = Color3.fromRGB(255, 160, 35)
local VIE_ROUGE = Color3.fromRGB(255, 60, 60)
do
	UI.vie = cadre(UI.combat, {
		AnchorPoint = TACTILE and Vector2.new(1, 1) or Vector2.new(0, 1),
		Position = TACTILE and UDim2.new(0.5, -134, 1, -22) or UDim2.new(0, 32, 1, -26),
		Size = UDim2.fromOffset(TACTILE and 222 or 300, 44), BackgroundTransparency = 1,
	})
	-- (2026-12-07, le user : même écriture que le chiffre des balles) : même police + même contour noir épais arrondi
	UI.vieTexte = texte(UI.vie, { Position = UDim2.fromOffset(0, 2), Size = UDim2.fromOffset(68, 40), Text = "100", Font = F.titre, TextSize = TACTILE and 34 or 38, TextXAlignment = Enum.TextXAlignment.Left })
	do
		local tv = Instance.new("UIStroke")
		tv.Thickness = 2.5
		tv.LineJoinMode = Enum.LineJoinMode.Round
		tv.Parent = UI.vieTexte
	end
	-- indicateur de BOUCLIER (protection d'apparition) à droite de la barre de vie : sans panneau sombre, avec jauge de temps restant
	UI.bouclier = cadre(UI.vie, {
		Position = TACTILE and UDim2.fromOffset(74, -38) or UDim2.fromOffset(314, 4), Size = UDim2.fromOffset(124, 36),
		BackgroundTransparency = 1, Visible = false,
	})
	do -- icône = l'image du bouclier choisie par le user (la même qu'au-dessus de la tête des persos protégés)
		local icone = Instance.new("ImageLabel")
		icone.Position = UDim2.fromOffset(2, 2)
		icone.Size = UDim2.fromOffset(30, 30)
		icone.BackgroundTransparency = 1
		icone.Image = IMAGE_BOUCLIER
		icone.ScaleType = Enum.ScaleType.Fit
		icone.ZIndex = 2
		icone.Parent = UI.bouclier
		UI.bouclierIcone = icone
	end
	do
		local lblB = texte(UI.bouclier, { Position = UDim2.fromOffset(36, 1), Size = UDim2.fromOffset(84, 18), Text = "SHIELD", Font = F.titre, TextSize = 14, TextColor3 = Color3.fromRGB(120, 220, 255), TextXAlignment = Enum.TextXAlignment.Left })
		local sb = Instance.new("UIStroke")
		sb.Thickness = 2
		sb.LineJoinMode = Enum.LineJoinMode.Round
		sb.Parent = lblB
		local fondJauge = arrondi(cadre(UI.bouclier, { Position = UDim2.fromOffset(36, 22), Size = UDim2.fromOffset(80, 6), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.35 }), 3)
		UI.bouclierTrait = contour(fondJauge, 1.5, Color3.new(0, 0, 0), 0.1)
		UI.bouclierBarre = arrondi(cadre(fondJauge, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(80, 210, 255) }), 3)
	end
	UI.vieEchelle = Instance.new("UIScale")
	UI.vieEchelle.Parent = UI.vieTexte
	-- (2026-12-07, le user : même écriture que les noms des cartes d'armes, « SHERIFF » / « KNIFE ») : mêmes réglages
	texte(UI.vie, { Position = UDim2.fromOffset(78, 2), Size = UDim2.fromOffset(120, 16), Text = "HEALTH", Font = F.titre, TextSize = 13, TextStrokeTransparency = 0.5, TextXAlignment = Enum.TextXAlignment.Left })
	UI.vieGain = texte(UI.vie, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 4), Size = UDim2.fromOffset(90, 16), Text = "", Font = F.titre, TextSize = 14, TextColor3 = VIE_PLEINE, TextXAlignment = Enum.TextXAlignment.Right, TextTransparency = 1 })
	do
		local tg = Instance.new("UIStroke")
		tg.Thickness = 2
		tg.Transparency = 1
		tg.LineJoinMode = Enum.LineJoinMode.Round
		tg.Parent = UI.vieGain
		UI.vieGainStroke = tg
	end
	-- la barre (2026-12-07, le user : « coupe-la en deux, en PARALLÉLOGRAMME, change la couleur ») : 2 parallélogrammes
	-- de 50 PV (= 1 coup de couteau chacun), bleu vif / orange / rouge selon la vie, relief, éclat qui balaie la barre
	-- au soin et à l'apparition ; flash blanc + secousse aux dégâts.
	-- Un parallélogramme = un rectangle PENCHÉ et très haut, coupé en haut et en bas par le CanvasGroup (qui découpe
	-- tout ce qui dépasse) : bords nets, sans image.
	UI.viePos = UI.vie.Position
	UI.vieLueur = cadre(UI.vie, { Visible = false }) -- (plus de lueur rectangulaire ; gardé pour majVie)
	local PENTE, H, LARGEUR, ECART = 20, 14, TACTILE and 146 or 224, 7
	local cosP = math.cos(math.rad(PENTE))
	local marge = H * math.tan(math.rad(PENTE)) / 2 + 1
	local largeurMoitie = (LARGEUR - 2 * marge - ECART) / 2
	UI.vieFond = Instance.new("CanvasGroup")
	UI.vieFond.Position = UDim2.fromOffset(76, 20)
	UI.vieFond.Size = UDim2.fromOffset(LARGEUR, H)
	UI.vieFond.BackgroundTransparency = 1
	UI.vieFond.BorderSizePixel = 0
	UI.vieFond.Parent = UI.vie
	local g = Instance.new("UIGradient") -- relief sur toute la barre : haut clair, bas plus sombre
	g.Rotation = 90
	g.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(150, 150, 165))
	g.Parent = UI.vieFond
	local function placer(f, x, w) -- x, w = début et largeur du parallélogramme mesurés à mi-hauteur
		f.Visible = w > 0.5
		f.Size = UDim2.fromOffset(w * cosP, 80)
		f.Position = UDim2.new(0, x + w / 2, 0.5, 0)
	end
	local function bande(z)
		return cadre(UI.vieFond, { AnchorPoint = Vector2.new(0.5, 0.5), Rotation = PENTE, ZIndex = z })
	end
	for i = 0, 1 do -- les 2 fonds sombres
		local f = bande(0)
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BackgroundTransparency = 0.45
		placer(f, marge + i * (largeurMoitie + ECART), largeurMoitie)
	end
	do -- CONTOUR NOIR autour des 2 parallélogrammes (2026-12-07, le user) : un 2e CanvasGroup un peu plus grand (E px
		-- de chaque côté) avec, pour chaque moitié, ses 2 côtés penchés + un trait en haut et en bas, juste à l'extérieur
		-- (l'intérieur vide reste sombre et transparent comme avant)
		local E = 2
		local c = Instance.new("CanvasGroup")
		c.Position = UDim2.fromOffset(76 - E, 20 - E)
		c.Size = UDim2.fromOffset(LARGEUR + 2 * E, H + 2 * E)
		c.BackgroundTransparency = 1
		c.BorderSizePixel = 0
		c.Parent = UI.vie
		local d = E / cosP -- épaisseur du trait mesurée à l'horizontale
		local decal = (H / 2 + E / 2) * math.tan(math.rad(PENTE)) -- le haut part vers la droite, le bas vers la gauche
		for i = 0, 1 do
			local x0 = E + marge + i * (largeurMoitie + ECART) -- bord gauche de la moitié, à mi-hauteur
			for _, cx in ipairs({ x0 - d / 2, x0 + largeurMoitie + d / 2 }) do -- les 2 côtés penchés
				cadre(c, { AnchorPoint = Vector2.new(0.5, 0.5), Rotation = PENTE, Position = UDim2.new(0, cx, 0.5, 0), Size = UDim2.fromOffset(E, 80), BackgroundColor3 = Color3.new(0, 0, 0) })
			end
			for _, hy in ipairs({ { 0, decal }, { H + E, -decal } }) do -- le trait du haut et celui du bas
				cadre(c, { Position = UDim2.fromOffset(x0 - d + hy[2], hy[1]), Size = UDim2.fromOffset(largeurMoitie + 2 * d, E), BackgroundColor3 = Color3.new(0, 0, 0) })
			end
		end
	end
	-- chaque couche (traînée, soin, barre) suit un TÉMOIN invisible : majVie anime le témoin (taille, couleur,
	-- transparence) comme avant, et les 2 moitiés penchées se recalculent
	local function couche(couleur, transp, z)
		local temoin = cadre(UI.vie, { Visible = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = couleur, BackgroundTransparency = transp })
		local moities = { [0] = bande(z), [1] = bande(z) }
		local function maj()
			local p = math.clamp(temoin.Size.X.Scale, 0, 1)
			for i = 0, 1 do
				placer(moities[i], marge + i * (largeurMoitie + ECART), math.clamp(p * 2 - i, 0, 1) * largeurMoitie)
				moities[i].BackgroundColor3 = temoin.BackgroundColor3
				moities[i].BackgroundTransparency = temoin.BackgroundTransparency
			end
		end
		temoin:GetPropertyChangedSignal("Size"):Connect(maj)
		temoin:GetPropertyChangedSignal("BackgroundColor3"):Connect(maj)
		temoin:GetPropertyChangedSignal("BackgroundTransparency"):Connect(maj)
		maj()
		return temoin
	end
	UI.vieTrace = couche(Color3.new(1, 1, 1), 0.45, 1)
	UI.vieSoin = couche(Color3.new(1, 1, 1), 1, 2)
	UI.vieBarre = couche(VIE_PLEINE, 0, 3)
	UI.vieReflet = cadre(UI.vieFond, { AnchorPoint = Vector2.new(0.5, 0.5), Rotation = PENTE, Position = UDim2.fromScale(-0.2, 0), Size = UDim2.fromOffset(24, 80), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 4 })
	local gr = Instance.new("UIGradient")
	gr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.2), NumberSequenceKeypoint.new(1, 1) })
	gr.Parent = UI.vieReflet
	-- touches en COLONNE à gauche, au-dessus de la vie (2026-12-07 : une touche blanche + son action dans une pastille)
	UI.aides = cadre(UI.combat, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 28, 1, -86), Size = UDim2.fromOffset(240, 300), BackgroundTransparency = 1, Visible = not TACTILE })
	local l = Instance.new("UIListLayout")
	l.VerticalAlignment = Enum.VerticalAlignment.Bottom
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(0, 4)
	l.Parent = UI.aides
end

-- CARTES D'ARMES (bas droite, 2026-12-07, clip du user) : une carte par arme avec l'IMAGE 3D de ton skin (le même
-- modèle que dans ta main), la touche dans un badge blanc, le nom du skin et une barre de la couleur de sa rareté.
-- L'arme en main : carte allumée, contour blanc, taille normale ; l'autre s'assombrit et rétrécit (voir majMunitions)
do
	UI.slots = cadre(UI.combat, {
		AnchorPoint = TACTILE and Vector2.new(0.5, 1) or Vector2.new(1, 1),
		Position = TACTILE and UDim2.new(0.5, 0, 1, -10) or UDim2.new(1, -28, 1, -20),
		Size = TACTILE and UDim2.fromOffset(240, 72) or UDim2.fromOffset(262, 82), BackgroundTransparency = 1,
	})
	UI.slot = {}
	for i, info in ipairs({ { "Sheriff", "SHERIFF", "Arme1" }, { "Knife", "KNIFE", "Arme2" } }) do
		local f = arrondi(cadre(UI.slots, {
			AnchorPoint = Vector2.new(0.5, 1), Position = TACTILE and UDim2.new(0, 58 + (i - 1) * 124, 1, 0) or UDim2.new(0, 63 + (i - 1) * 136, 1, 0),
			Size = TACTILE and UDim2.fromOffset(116, 70) or UDim2.fromOffset(126, 78),
			BackgroundColor3 = FOND_CARTE, BackgroundTransparency = 0.35,
		}), 10)
		local echelle = Instance.new("UIScale")
		echelle.Scale = 0.86
		echelle.Parent = f
		local degrade = Instance.new("UIGradient") -- plus sombre en haut, la couleur de la rareté remonte du bas
		degrade.Rotation = 90
		degrade.Color = ColorSequence.new(Color3.fromRGB(120, 120, 130), Color3.new(1, 1, 1))
		degrade.Parent = f
		local trait = contour(f, 2, Color3.new(1, 1, 1), 1)
		local vp = Instance.new("ViewportFrame")
		vp.Position = UDim2.fromOffset(4, 4)
		vp.Size = UDim2.new(1, -8, 1, -34) -- (2026-12-10 : 10 px de moins en bas pour la 2e ligne, le nom du skin)
		vp.BackgroundTransparency = 1
		vp.Ambient = Color3.fromRGB(175, 175, 185)
		vp.LightColor = Color3.new(1, 1, 1)
		vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
		vp.ImageTransparency = 0.45
		vp.ZIndex = 2
		vp.Parent = f
		local badge = arrondi(cadre(f, { Position = UDim2.fromOffset(7, 7), Size = UDim2.fromOffset(20, 17), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = Color3.fromRGB(245, 246, 250), ZIndex = 3, Visible = not TACTILE }), 5)
		do
			local minB = Instance.new("UISizeConstraint")
			minB.MinSize = Vector2.new(20, 17)
			minB.Parent = badge
			local padB = Instance.new("UIPadding")
			padB.PaddingLeft = UDim.new(0, 4)
			padB.PaddingRight = UDim.new(0, 4)
			padB.Parent = badge
			local layB = Instance.new("UIListLayout")
			layB.HorizontalAlignment = Enum.HorizontalAlignment.Center
			layB.VerticalAlignment = Enum.VerticalAlignment.Center
			layB.Parent = badge
		end
		local cle = texte(badge, { Size = UDim2.fromOffset(0, 17), AutomaticSize = Enum.AutomaticSize.X, Text = "", Font = F.titre, TextSize = 11, TextColor3 = Color3.fromRGB(28, 30, 38), ZIndex = 3 })
		-- (2026-12-10, le user) 1re ligne = le nom de l'ARME (SHERIFF / KNIFE), 2e ligne = le nom du SKIN équipé (couleur de
		-- sa rareté). Sans skin à afficher (couteau de base), le nom de l'arme descend seul au milieu de la zone de texte.
		local nom = texte(f, { Position = UDim2.new(0, 9, 1, -26), Size = UDim2.new(1, -18, 0, 15), Text = info[2], Font = F.titre, TextSize = 13, TextStrokeTransparency = 0.5, TextTransparency = 0.4, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 3 })
		local nomSkin = texte(f, { Position = UDim2.new(0, 9, 1, -19), Size = UDim2.new(1, -18, 0, 11), Text = "", Font = F.gras, TextSize = 10, TextStrokeTransparency = 0.55, TextTransparency = 0.25, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, Visible = false, ZIndex = 3, TextScaled = true })
		Instance.new("UITextSizeConstraint", nomSkin).MaxTextSize = 10 -- (2026-12-31) un nom long (« SWITCHBACK ROSEWOOD ») rétrécit au lieu d'être coupé
		local barre = arrondi(cadre(f, { Position = UDim2.new(0, 8, 1, -7), Size = UDim2.new(1, -16, 0, 3), BackgroundColor3 = couleurRarete(0), BackgroundTransparency = 0.6, ZIndex = 3 }), 2)
		if TACTILE then
			-- (2026-12-21) petites cartes : l'image de l'arme et la barre de rareté suffisent (textes illisibles à cette taille)
			nom.Parent, nomSkin.Parent = nil, nil
			vp.Size = UDim2.new(1, -8, 1, -14)
			local b = bouton(f, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", ZIndex = 5 })
			UI["boutonSlot" .. i] = b
		end
		UI.slot[info[1]] = { cadre = f, echelle = echelle, trait = trait, vp = vp, badge = badge, cle = cle, nom = nom, nomSkin = nomSkin, barre = barre, action = info[3], defaut = info[2], couleur = couleurRarete(0) }
	end
end

-- haut : CLASSEMENT DE LA PARTIE (refait le 2026-12-09 au soir d'après Arène des revolvers : chrono + sablier, sous-titre,
-- rangée du top 5 + ta tuile à part). Le contenu est construit dans le bloc TOP_HUD plus bas.
do
	UI.haut = cadre(gui, {
		Name = "TopLeaderboardHUD", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8),
		Size = UDim2.fromOffset(520, 142), BackgroundTransparency = 1, Visible = false, ZIndex = 4,
	})
	UI.hautEchelle = Instance.new("UIScale")
	UI.hautEchelle.Parent = UI.haut
	local function majEchelleHaut()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		local hudScale = math.max(0.01, UI.echelle.Scale)
		local effW, effH = vs.X / hudScale, vs.Y / hudScale
		-- compacte automatiquement sur mobile / petits écrans pour zéro gêne en combat
		local sW = math.clamp((effW - 24) / 520, 0.6, 1)
		local sH = math.clamp(effH / 620, 0.6, 1)
		UI.hautEchelle.Scale = math.min(1, sW, sH)
	end
	UI.echelle:GetPropertyChangedSignal("Scale"):Connect(majEchelleHaut)
	local function brancherCamHaut(cam)
		if not cam then return end
		cam:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelleHaut)
		majEchelleHaut()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() brancherCamHaut(workspace.CurrentCamera) end)
	brancherCamHaut(camera)
end

-- kill feed
do
	-- (2026-12-07, clip du user) : lignes placées à la main (pas de UIListLayout) pour pouvoir les faire défiler
	-- (2026-12-07 : descendu sous le compteur de pièces, qui est maintenant tout en haut à droite)
	UI.feed = cadre(gui, { AnchorPoint = Vector2.new(1, 0), Position = TACTILE and UDim2.new(1, -14, 0, 78) or UDim2.new(1, -24, 0, 52), Size = UDim2.fromOffset(460, 200), BackgroundTransparency = 1 })
	-- (2026-12-23) au lobby, le tableau des joueurs du serveur est à cette place (attribut local « BasTableau » = son bas en pixels,
	-- ClientLobby.JoueursServeur ; absent en match) : le fil des kills passe juste dessous
	if not TACTILE then
		joueur:GetAttributeChangedSignal("BasTableau"):Connect(function()
			local bas = tonumber(joueur:GetAttribute("BasTableau"))
			UI.feed.Position = UDim2.new(1, -24, 0, bas and math.max(52, bas / UI.echelle.Scale + 10) or 52)
		end)
	end
	-- tes kills « Eliminated NOM », en bas au milieu (au-dessus des boutons sur mobile)
	UI.elims = cadre(gui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, TACTILE and -156 or -120), Size = UDim2.fromOffset(560, 4 * 24), BackgroundTransparency = 1 })
end

-- annonces
do
	local function etiquette(props)
		props.TextTransparency = 1
		props.TextStrokeTransparency = 1
		return texte(gui, props)
	end
	UI.annonce = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, 90), Size = UDim2.fromOffset(600, 26), Text = "", Font = F.titre, TextSize = 22 })
	UI.annonceEchelle = Instance.new("UIScale")
	UI.annonceEchelle.Parent = UI.annonce
	UI.sousAnnonce = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, 114), Size = UDim2.fromOffset(600, 18), Text = "", Font = F.titre, TextSize = 14, TextColor3 = THEME.accent })
	-- descendu sous UI.haut (qui finit à Y = 150 : chrono, sous-titre, tuiles du top 5 et ton écart), le classement en haut au milieu
	UI.bandeau = etiquette({ AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 156), Size = UDim2.fromOffset(800, 28), Text = "", Font = F.titre, TextSize = 20, TextColor3 = THEME.accent })
	do
		local sb = Instance.new("UIStroke")
		sb.Thickness = 2.4
		sb.Transparency = 1
		sb.LineJoinMode = Enum.LineJoinMode.Round
		sb.Parent = UI.bandeau
		UI.bandeauEchelle = Instance.new("UIScale")
		UI.bandeauEchelle.Parent = UI.bandeau
	end
	UI.niveau = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.28), Size = UDim2.fromOffset(600, 50), Text = "", Font = F.titre, TextSize = 42, TextColor3 = THEME.accent })
	UI.niveauSous = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.28, 38), Size = UDim2.fromOffset(600, 24), Text = "", Font = F.titre, TextSize = 18 })
end

-- tableau des scores (style DA nette : K/D + série en cours + temps qui reste dans la partie)
do
	UI.tableau = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromOffset(580, 466), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.04, Visible = false, ZIndex = 12 })
	arrondi(UI.tableau, 14)
	contour(UI.tableau, 2.5, Color3.new(0, 0, 0), 0.05)
	arrondi(cadre(UI.tableau, { Position = UDim2.fromOffset(18, 0), Size = UDim2.new(1, -36, 0, 3), BackgroundColor3 = THEME.accent, ZIndex = 13 }), 2)
	local titreTab = texte(UI.tableau, { Position = UDim2.fromOffset(24, 14), Size = UDim2.new(0.55, 0, 0, 28), Text = "SCOREBOARD", Font = F.titre, TextSize = 24, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 13 })
	do
		local st = Instance.new("UIStroke")
		st.Thickness = 2
		st.LineJoinMode = Enum.LineJoinMode.Round
		st.Parent = titreTab
	end
	UI.tableauCarte = texte(UI.tableau, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 14), Size = UDim2.fromOffset(220, 18), Text = "", Font = F.titre, TextSize = 13, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 13 })
	UI.tableauObj = texte(UI.tableau, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 32), Size = UDim2.fromOffset(220, 14), Text = "", Font = F.gras, TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 13 })
	-- barre de progression du leader vers les kills de victoire
	local fondProg = arrondi(cadre(UI.tableau, { Position = UDim2.fromOffset(24, 52), Size = UDim2.new(1, -48, 0, 6), BackgroundColor3 = THEME.carte2, ZIndex = 13 }), 3)
	UI.tableauProg = arrondi(cadre(fondProg, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = THEME.accent, ZIndex = 13 }), 3)

	local entete = cadre(UI.tableau, { Position = UDim2.fromOffset(24, 68), Size = UDim2.new(1, -48, 0, 18), BackgroundTransparency = 1, ZIndex = 13 })
	texte(entete, { Size = UDim2.fromScale(0.46, 1), Text = "PLAYER", TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 13 })
	texte(entete, { Position = UDim2.fromScale(0.46, 0), Size = UDim2.fromScale(0.14, 1), Text = "STREAK", TextSize = 11, TextColor3 = THEME.gris, ZIndex = 13 })
	texte(entete, { Position = UDim2.fromScale(0.60, 0), Size = UDim2.fromScale(0.13, 1), Text = "KILLS", TextSize = 11, TextColor3 = THEME.gris, ZIndex = 13 })
	texte(entete, { Position = UDim2.fromScale(0.73, 0), Size = UDim2.fromScale(0.13, 1), Text = "DEATHS", TextSize = 11, TextColor3 = THEME.gris, ZIndex = 13 })
	texte(entete, { Position = UDim2.fromScale(0.86, 0), Size = UDim2.fromScale(0.14, 1), Text = "K/D", TextSize = 11, TextColor3 = THEME.gris, ZIndex = 13 })

	local scroll = Instance.new("ScrollingFrame")
	scroll.Position = UDim2.fromOffset(24, 92)
	scroll.Size = UDim2.new(1, -48, 1, -108)
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.ScrollBarThickness = 4
	scroll.ScrollBarImageColor3 = THEME.gris
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	scroll.CanvasSize = UDim2.new()
	scroll.ZIndex = 13
	scroll.Parent = UI.tableau
	UI.lignes = scroll
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, 5)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Parent = UI.lignes
end

-- écran de mort (spectateur 3e personne : contours noirs nets, PV en live du joueur regardé, barre de décompte)
do
	local function strokeNet(o, ep)
		local s = Instance.new("UIStroke")
		s.Thickness = ep or 2
		s.Color = Color3.new(0, 0, 0)
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = o
		return s
	end
	UI.mort = cadre(gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	-- léger dégradé en bas pour détacher les textes spectateur sans boîte
	local bas = cadre(UI.mort, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 210), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0 })
	local g = Instance.new("UIGradient")
	g.Rotation = -90
	g.Transparency = NumberSequence.new(0.32, 1)
	g.Parent = bas
	if TACTILE then
		-- (2026-12-21) téléphone à encoche : seul un cadre PLEIN ÉCRAN va jusqu'aux vrais bords ; avant, la bande noire du
		-- bas s'arrêtait net avant les deux côtés
		bas.Size = UDim2.fromScale(1, 1)
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(0.34, 1), NumberSequenceKeypoint.new(1, 1) })
	end
	UI.mortTitre = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 156), Size = UDim2.fromOffset(700, 44), Text = "ELIMINATED", Font = F.titre, TextSize = 40, TextColor3 = THEME.rouge })
	strokeNet(UI.mortTitre, 3)
	UI.mortTitreEchelle = Instance.new("UIScale")
	UI.mortTitreEchelle.Parent = UI.mortTitre
	UI.mortPar = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 200), Size = UDim2.fromOffset(700, 24), Text = "", Font = F.titre, TextSize = 19 })
	strokeNet(UI.mortPar, 2)
	UI.mortPv = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 226), Size = UDim2.fromOffset(700, 18), Text = "", Font = F.gras, TextSize = 13, TextColor3 = Color3.fromRGB(220, 226, 240) })
	strokeNet(UI.mortPv, 1.5)
	-- bas : joueur regardé + sa barre de vie en direct
	UI.specTag = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -156), Size = UDim2.fromOffset(700, 16), Text = "YOUR KILLER", Font = F.titre, TextSize = 12, TextColor3 = THEME.rouge, Visible = false })
	strokeNet(UI.specTag, 1.5)
	UI.specNom = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -122), Size = UDim2.fromOffset(700, 34), Text = "", Font = F.titre, TextSize = 30 })
	strokeNet(UI.specNom, 2.5)
	-- mini-barre de vie en direct du joueur regardé
	UI.specVieZone = cadre(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -104), Size = UDim2.fromOffset(180, 12), BackgroundTransparency = 1, Visible = false })
	local specFond = arrondi(cadre(UI.specVieZone, { Position = UDim2.fromOffset(0, 2), Size = UDim2.fromOffset(132, 8), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.35 }), 4)
	contour(specFond, 1.5, Color3.new(0, 0, 0), 0.1)
	UI.specVieBarre = arrondi(cadre(specFond, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = VIE_PLEINE }), 4)
	UI.specVieTxt = texte(UI.specVieZone, { Position = UDim2.fromOffset(138, 0), Size = UDim2.fromOffset(42, 12), Text = "100", Font = F.titre, TextSize = 12, TextXAlignment = Enum.TextXAlignment.Left })
	strokeNet(UI.specVieTxt, 1.5)

	UI.specAide = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -82), Size = UDim2.fromOffset(700, 16), Text = "", Font = F.gras, TextSize = 12, TextColor3 = Color3.fromRGB(215, 222, 236), RichText = true })
	strokeNet(UI.specAide, 1.4)
	UI.mortChrono = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -54), Size = UDim2.fromOffset(700, 22), Text = "", Font = F.titre, TextSize = 17, TextColor3 = THEME.accent })
	strokeNet(UI.mortChrono, 2)
	local fondChrono = arrondi(cadre(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -44), Size = UDim2.fromOffset(210, 6), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.4 }), 3)
	contour(fondChrono, 1.2, Color3.new(0, 0, 0), 0.15)
	UI.mortBarre = arrondi(cadre(fondChrono, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = THEME.accent }), 3)
	UI.mortAide = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -18), Size = UDim2.fromOffset(700, 18), Text = "", Font = F.titre, TextSize = 14, TextColor3 = THEME.texte, RichText = true })
	strokeNet(UI.mortAide, 1.8)
	-- sur mobile : toucher l'écran = joueur suivant, bouton RESPAWN = réapparaître dans le match
	UI.mortBouton = bouton(UI.mort, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", Visible = TACTILE })
	UI.mortLobby = arrondi(bouton(UI.mort, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -20, 1, -20), Size = UDim2.fromOffset(270, 78), Text = "RESPAWN", TextSize = 26, BackgroundColor3 = THEME.accent, TextColor3 = Color3.fromRGB(12, 14, 20), ZIndex = 2, Visible = TACTILE }), 10)
	contour(UI.mortLobby, 2, Color3.new(0, 0, 0), 0.1)
	-- bouton LOBBY (PC et mobile) : quitter le match depuis le mode spectateur
	UI.mortRetour = arrondi(bouton(UI.mort, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 24, 1, -22), Size = TACTILE and UDim2.fromOffset(176, 62) or UDim2.fromOffset(162, 44), Text = "BACK TO LOBBY", TextSize = TACTILE and 16 or 14, BackgroundColor3 = THEME.carte, ZIndex = 2 }), 10)
	contour(UI.mortRetour, 2, Color3.new(0, 0, 0), 0.1)
end

-- écran de fin de match (DA saturée : titre qui claque, top 5 avec K/D, barre XP + compte à rebours)
do
	local function strokeNet(o, ep)
		local s = Instance.new("UIStroke")
		s.Thickness = ep or 2
		s.Color = Color3.new(0, 0, 0)
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = o
		return s
	end
	UI.fin = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(540, 488), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.03, Visible = false, ZIndex = 15 })
	arrondi(UI.fin, 14)
	contour(UI.fin, 2.5, Color3.new(0, 0, 0), 0.05)
	UI.finEchelle = Instance.new("UIScale")
	UI.finEchelle.Parent = UI.fin
	UI.finBande = arrondi(cadre(UI.fin, { Position = UDim2.fromOffset(18, 0), Size = UDim2.new(1, -36, 0, 4), BackgroundColor3 = THEME.accent, ZIndex = 16 }), 2)
	UI.finTitre = texte(UI.fin, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 0, 44), Text = "MATCH OVER", Font = F.titre, TextSize = 40, ZIndex = 16 })
	strokeNet(UI.finTitre, 3)
	UI.finGagnant = texte(UI.fin, { Position = UDim2.fromOffset(20, 64), Size = UDim2.new(1, -40, 0, 22), Text = "", Font = F.gras, TextSize = 14, TextColor3 = THEME.gris, ZIndex = 16 })
	UI.finListe = cadre(UI.fin, { Position = UDim2.fromOffset(26, 98), Size = UDim2.new(1, -52, 0, 212), BackgroundTransparency = 1, ZIndex = 16 })
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, 6)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Parent = UI.finListe
	-- bloc récompenses + barre d'XP
	local blocGains = arrondi(cadre(UI.fin, { Position = UDim2.new(0, 26, 1, -158), Size = UDim2.new(1, -52, 0, 102), BackgroundColor3 = THEME.carte, ZIndex = 16 }), 10)
	contour(blocGains, 1.5, Color3.new(0, 0, 0), 0.25)
	UI.finGains = texte(blocGains, { Position = UDim2.fromOffset(14, 10), Size = UDim2.new(1, -28, 0, 26), Text = "", Font = F.titre, TextSize = 21, TextColor3 = THEME.accent, ZIndex = 17 })
	strokeNet(UI.finGains, 2)
	UI.finXpLabel = texte(blocGains, { Position = UDim2.fromOffset(16, 44), Size = UDim2.new(1, -32, 0, 16), Text = "", Font = F.gras, TextSize = 12, TextColor3 = THEME.cyan, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 17 })
	local finXpFond = arrondi(cadre(blocGains, { Position = UDim2.fromOffset(16, 64), Size = UDim2.new(1, -32, 0, 9), BackgroundColor3 = THEME.carte2, ZIndex = 17 }), 5)
	UI.finXpBarre = arrondi(cadre(finXpFond, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = THEME.cyan, ZIndex = 17 }), 5)
	UI.finSuite = texte(blocGains, { Position = UDim2.fromOffset(16, 78), Size = UDim2.new(1, -32, 0, 18), Text = "", Font = F.gras, TextSize = 12, TextColor3 = THEME.gris, ZIndex = 17 })
	UI.finChrono = texte(UI.fin, { Position = UDim2.new(0, 20, 1, -38), Size = UDim2.new(1, -40, 0, 22), Text = "", Font = F.titre, TextSize = 13, TextColor3 = THEME.gris, ZIndex = 16 })
end

-- lignes de vitesse (glissade) : traits blancs qui filent du centre vers les bords
do
	UI.vitesseGroupe = Instance.new("CanvasGroup")
	UI.vitesseGroupe.Size = UDim2.fromScale(1, 1)
	UI.vitesseGroupe.BackgroundTransparency = 1
	UI.vitesseGroupe.GroupTransparency = 1
	UI.vitesseGroupe.Parent = UI.combat
	UI.lignesVitesse = {}
	for i = 1, 8 do
		local a = (i / 8) * math.pi * 2 + math.random() * 0.3
		local dx, dy = math.cos(a), math.sin(a)
		local f = cadre(UI.vitesseGroupe, {
			AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(3, 70 + math.random(0, 50)),
			Rotation = math.deg(a) + 90, BackgroundColor3 = Color3.new(1, 1, 1),
		})
		table.insert(UI.lignesVitesse, { f = f, dx = dx, dy = dy, r = 0.55 + math.random() * 0.45, v = 1.4 + math.random() * 1.2 })
	end
end

-- BOUTONS TACTILES (2026-12-21, d'après Arène des revolvers sur l'iPhone du user) : ronds sombres transparents avec un
-- anneau blanc et une icône (EchelleEcran), placés autour du bouton saut de Roblox, en vrais pixels.
-- FIRE maintenu = visée, relâché = tir (CFG.VISEE_DOIGT) ; menu (haut droite) = la pause (PC : touche M).
do
	local function rond(icone, taille)
		return UI.Ecran.boutonRond(UI.combat, icone, taille, { Visible = TACTILE })
	end
	UI.mTir = rond("tir", 86)
	UI.mRecharge = rond("recharge", 46)
	UI.mAccroupi = rond("glisse", 56)
	UI.mSwap = rond("echange", 50) -- (2026-12-07) arme rapide : du Sheriff au couteau et inversement
	UI.mInspecte = rond("inspecte", 44) -- (2026-12-22, demande du user) inspecter l'arme (PC : V, manette : croix du haut)
	if TACTILE then
		-- (2026-12-30) son tout premier match, au doigt : comment tirer est écrit à côté de FIRE (S.aidePremierMatch, plus bas)
		UI.aideTir = cadre(UI.combat, { Name = "AideTir", AnchorPoint = Vector2.new(1, 0.5), Size = UDim2.fromOffset(380, 60), BackgroundTransparency = 1, Visible = false })
		for i, t in ipairs({ "HOLD TO AIM", "RELEASE TO SHOOT" }) do
			local l = texte(UI.aideTir, { Position = UDim2.fromOffset(0, (i - 1) * 30), Size = UDim2.new(1, 0, 0, 30), Text = t, Font = F.titre, TextSize = 24, TextXAlignment = Enum.TextXAlignment.Right,
				TextColor3 = i == 1 and Color3.new(1, 1, 1) or THEME.accent })
			local c = Instance.new("UIStroke")
			c.Thickness = 2.4
			c.LineJoinMode = Enum.LineJoinMode.Round
			c.Parent = l
		end
		UI.mMenu = rond("menu", 36)
		UI.mMenu:SetAttribute("BoutonTactile", nil)
		UI.Ecran.placerAutourDuSaut(gui, UI.echelle, { tir = UI.mTir, recharge = UI.mRecharge, glisse = UI.mAccroupi, echange = UI.mSwap, inspecte = UI.mInspecte }, function(s, _, f)
			local d = 36 * f
			UI.mMenu.Size = UDim2.fromOffset(d / s, d / s)
			UI.mMenu.Position = UDim2.new(1, -(8 + d / 2) / s, 0, (8 + d / 2) / s)
			UI.aideTir.Position = UI.mTir.Position - UDim2.fromOffset(UI.mTir.Size.X.Offset / 2 + 12 / s, 0)
			UI.feed.Position = UDim2.new(1, -8 / s, 0, (14 + d) / s) -- le fil des kills, juste sous le bouton menu
			if UI.pieces then
				UI.pieces.AnchorPoint = Vector2.new(1, 0.5)
				UI.pieces.Position = UDim2.new(1, -(16 + d) / s, 0, (8 + d / 2) / s)
			end
		end)
	end
end

---------------------------------------------------------------------------
-- AFFICHAGES
---------------------------------------------------------------------------
local tweens = {}
local function apparaitre(label, msg, duree, couleur)
	label.Text = msg
	if couleur then label.TextColor3 = couleur end
	if tweens[label] then tweens[label]:Cancel() end
	label.TextTransparency = 0
	local st = label:FindFirstChildOfClass("UIStroke")
	if st then
		st.Transparency = 0
		label.TextStrokeTransparency = 1
		TweenService:Create(st, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, duree or 1.4), { Transparency = 1 }):Play()
	else
		label.TextStrokeTransparency = 0.5
	end
	if label == UI.bandeau and UI.bandeauEchelle then
		UI.bandeauEchelle.Scale = 1.22
		TweenService:Create(UI.bandeauEchelle, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	local tw = TweenService:Create(label, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, duree or 1.4), { TextTransparency = 1, TextStrokeTransparency = 1 })
	tweens[label] = tw
	tw:Play()
end

local tweensHit = {}
local function hitmarker(tete, tue)
	-- tête = jaune, corps = rouge (comme les grands shooters cartoon) ; le kill est plus gros
	local c = tete and Color3.fromRGB(255, 205, 40) or Color3.fromRGB(255, 55, 70)
	for _, b in ipairs(UI.hitBarres) do b.BackgroundColor3 = c end
	for _, tw in ipairs(tweensHit) do tw:Cancel() end
	tweensHit = {}
	local function tw(obj, info, props)
		local t = TweenService:Create(obj, info, props)
		table.insert(tweensHit, t)
		t:Play()
		return t
	end
	local grand = (tue and 2.1 or 1.6) * (tete and 1.15 or 1)
	UI.hit.GroupTransparency = 0
	UI.hit.Rotation = math.random(-8, 8)
	UI.hitEchelle.Scale = 0.6
	-- REBOND : jaillit en grand (70 ms), revient en taille normale avec un petit dépassement, reste un instant,
	-- puis s'efface en rétrécissant
	local jaillir = tw(UI.hitEchelle, TweenInfo.new(0.07, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = grand })
	jaillir.Completed:Connect(function(etat)
		if etat ~= Enum.PlaybackState.Completed then return end
		tw(UI.hitEchelle, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = tue and 1.25 or 1 })
		tw(UI.hit, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, tue and 0.35 or 0.18), { GroupTransparency = 1 })
		tw(UI.hit, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Rotation = 0 })
	end)
end

UI.degatsActifs = {}
local function indicateurDegat(position)
	if not position then return end
	local h = Instance.new("CanvasGroup")
	h.AnchorPoint = Vector2.new(0.5, 0.5)
	h.Size = UDim2.fromOffset(58, 18)
	h.BackgroundTransparency = 1
	h.BorderSizePixel = 0
	h.ZIndex = 4
	h.Parent = UI.combat
	local barre = arrondi(cadre(h, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, 3),
		Size = UDim2.fromOffset(48, 7), BackgroundColor3 = THEME.rouge,
	}), 4)
	contour(barre, 1.5, Color3.new(0, 0, 0), 0.15)
	-- petite pointe vers l'extérieur (direction exacte du tireur)
	local pointe = cadre(h, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, -2),
		Size = UDim2.fromOffset(10, 10), Rotation = 45, BackgroundColor3 = THEME.rouge,
	})
	contour(pointe, 1.5, Color3.new(0, 0, 0), 0.15)
	table.insert(UI.degatsActifs, { f = h, pos = position, t0 = os.clock(), duree = 1.15 })
end

-- IMAGE 3D de l'arme dans sa carte (2026-12-07) : le modèle de ton skin (ArenaModeles, le même que dans ta main),
-- vu de profil (canon à droite, crosse en bas), un peu incliné. Refaite seulement si l'outil ou son skin change.
local function trouverOutil(nom)
	local perso = joueur.Character
	local sac = joueur:FindFirstChildOfClass("Backpack")
	local o = (perso and perso:FindFirstChild(nom)) or (sac and sac:FindFirstChild(nom))
	return (o and o:IsA("Tool")) and o or nil
end
local function majCarteArme(nomArme)
	local s = UI.slot[nomArme]
	local outil = trouverOutil(nomArme)
	if not s or not outil then return end
	local skin = tostring(outil:GetAttribute("Skin") or "")
	local nomPose = outil:GetAttribute("NomSkin")
	if s.outilImage == outil and s.skinImage == skin and s.nomPose == nomPose then return end
	s.outilImage, s.skinImage, s.nomPose = outil, skin, nomPose
	-- NOM AFFICHÉ (2026-12-10, le user) : « SHERIFF » + le nom du skin du revolver (le même que dans le LOADOUT, Stock
	-- compris) ; « KNIFE » SEUL tant qu'il n'existe qu'un couteau. L'outil Knife reçoit le même attribut Skin que le
	-- Sheriff (le couteau prend juste ses couleurs) : ce n'est PAS un skin de couteau, on ne l'affiche donc pas.
	-- Le jour où il y aura plusieurs couteaux, le serveur posera sur l'outil Knife l'attribut « NomSkin » (son nom)
	-- et, si on veut la couleur de rareté, « PrixSkin » : la carte les affiche sans autre changement.
	local nomSkin, prix
	if type(nomPose) == "string" and nomPose ~= "" then
		nomSkin, prix = nomPose, outil:GetAttribute("PrixSkin")
	elseif nomArme == "Sheriff" then
		local info = infosSkin(skin)
		nomSkin, prix = info and tostring(info.nom) or (skin ~= "" and skin or nil), info and info.prix
	end
	s.couleur = couleurRarete(tonumber(prix) or 0)
	-- (2026-12-10) rareté écrite (bundles) : « Exclusive » = au-dessus de toutes, barre en dégradé rouge / or / vert sapin
	-- (2026-12-12, LOBBY v3) « Season1 » (WYRMFIRE, récompense finale du passe de la saison 1) : dégradé cyan / rose / or
	local nommee = ({
		Exclusive = { Color3.fromRGB(255, 46, 86), Color3.fromRGB(255, 196, 70), Color3.fromRGB(46, 214, 120) },
		Season1 = { Color3.fromRGB(255, 70, 200), Color3.fromRGB(0, 214, 255), Color3.fromRGB(255, 214, 64) },
	})[outil:GetAttribute("RareteSkin") or ""]
	if nommee then s.couleur = nommee[1] end
	s.barre.BackgroundColor3 = nommee and Color3.new(1, 1, 1) or s.couleur
	do
		local g = s.barre:FindFirstChild("DegradeRarete")
		if g then g:Destroy() end
		if nommee then
			g = Instance.new("UIGradient")
			g.Name = "DegradeRarete"
			g.Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0, nommee[1]), ColorSequenceKeypoint.new(0.5, nommee[2]), ColorSequenceKeypoint.new(1, nommee[3]),
			})
			g.Parent = s.barre
		end
	end
	s.nom.Text = s.defaut
	s.nomSkin.Text = nomSkin and string.upper(nomSkin) or ""
	s.nomSkin.TextColor3 = s.couleur:Lerp(Color3.new(1, 1, 1), 0.35)
	s.nomSkin.Visible = nomSkin ~= nil
	s.nom.Position = UDim2.new(0, 9, 1, nomSkin and -33 or -26)
	if s.actif then s.cadre.BackgroundColor3 = s.couleur:Lerp(Color3.fromRGB(16, 16, 22), 0.55) end
	s.vp:ClearAllChildren()
	local source = S.couleurs.modele(nomArme, skin) or outil
	local m = Instance.new("Model")
	local plusGrande, volMax = nil, 0
	for _, p in ipairs(source:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.95 then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal")) then ch:Destroy() end
			end
			c.Anchored = true
			c.Parent = m
			local vol = c.Size.X * c.Size.Y * c.Size.Z
			if vol > volMax then plusGrande, volMax = c, vol end
		end
	end
	if not plusGrande then return end
	-- repère de l'arme = celui de sa poignée (Handle) : sur nos modèles le canon / la lame part vers l'AVANT de la
	-- poignée (LookVector) et le dessus de l'arme est son UpVector (vérifié sur Sheriff et Knife)
	local poignee = source:FindFirstChild("Handle")
	m.WorldPivot = (poignee and poignee:IsA("BasePart")) and poignee.CFrame or plusGrande.CFrame
	local cf, taille = m:GetBoundingBox()
	local droite, haute = cf.LookVector, cf.UpVector -- canon / pointe à DROITE, dessus en HAUT
	local regard = haute:Cross(droite)
	local inc = math.rad(nomArme == "Knife" and 18 or 7) -- un peu incliné, canon vers le haut (le revolver moins, il est haut)
	local camCF = CFrame.fromMatrix(cf.Position, droite, haute) * CFrame.Angles(0, 0, -inc)
	local fov = 24
	local aspect = 118 / 44 -- (taille de l'image dans la carte)
	local largeur = taille.Z * math.cos(inc) + taille.Y * math.sin(inc)
	local hauteur = taille.Z * math.sin(inc) + taille.Y * math.cos(inc)
	local t = math.tan(math.rad(fov / 2))
	local d = math.max((largeur * 0.54) / (t * aspect), (hauteur * 0.54) / t) + taille.X * 0.5
	local cam = Instance.new("Camera")
	cam.FieldOfView = fov
	cam.CFrame = camCF - regard * d
	cam.Parent = s.vp
	s.vp.CurrentCamera = cam
	m.Parent = s.vp
end

local function majMunitions()
	local couteau = S.outil and S.outil.Name == "Knife"
	majCarteArme("Sheriff")
	majCarteArme("Knife")
	-- les MUNITIONS s'effacent quand on passe au couteau et reviennent avec le revolver (clip du user)
	local visible = S.outil ~= nil and not couteau
	-- (relevé image par image sur le clip du user) : au couteau, le bloc glisse de ~30 px vers la DROITE en devenant
	-- gris et s'efface en 0,15 s ; au revolver il revient de la droite en 0,2 s et le chiffre fait un petit « pop »
	if UI.munVisible ~= visible then
		UI.munVisible = visible
		UI.munPos = UI.munPos or UI.mun.Position
		if visible then
			UI.mun.Position = UI.munPos + UDim2.fromOffset(28, 0)
			TweenService:Create(UI.mun, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UI.munPos, GroupTransparency = 0, GroupColor3 = Color3.new(1, 1, 1) }):Play()
			UI.ballesEchelle.Scale = 1.25
			TweenService:Create(UI.ballesEchelle, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.1), { Scale = 1 }):Play()
		else
			TweenService:Create(UI.mun, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UI.munPos + UDim2.fromOffset(32, 0), GroupTransparency = 1, GroupColor3 = Color3.fromRGB(150, 150, 155) }):Play()
		end
	end
	-- pendant la recharge, on affiche les balles qui reviennent une par une
	local n = (S.rechargeDebut and S.ballesAffichees) or S.balles
	if not couteau then
		local prec = UI.ballesPrec
		UI.ballesPrec = n
		UI.balles.Text = tostring(n)
		UI.balles.TextColor3 = n <= 1 and THEME.rouge or THEME.texte
		for i, f in ipairs(UI.pastilles) do
			if prec and n < prec and i > n and i <= prec and not S.rechargeDebut then
				-- petit flash + recul de la balle qui vient de partir
				f.BackgroundColor3 = Color3.new(1, 1, 1)
				f.Size = UDim2.fromOffset(7, 12)
				TweenService:Create(f, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(7, 20), BackgroundColor3 = VIDE_BALLE }):Play()
			else
				f.BackgroundColor3 = (i <= n) and JAUNE_BALLE or VIDE_BALLE
			end
		end
	end
	if couteau then
		UI.indice.Text = ""
	elseif S.rechargeDebut then
		UI.indice.Text = "RELOADING" -- (jaune, petit, au-dessus des balles comme sur le clip)
	elseif S.balles == 0 then
		UI.indice.Text = TACTILE and "" or ("PRESS " .. nomTouche(REG.touches.Recharger) .. " TO RELOAD")
	else
		UI.indice.Text = ""
	end
	-- (2026-12-21) au doigt, plus de balles = le bouton RECHARGER bat en jaune (au lieu d'une phrase)
	if TACTILE then UI.Ecran.alerte(UI.mRecharge, visible and S.balles == 0 and not S.rechargeDebut) end
	-- cartes : celle de l'arme en main s'allume (couleur de sa rareté, contour blanc, taille normale), l'autre
	-- s'assombrit et rétrécit
	for nom, s in pairs(UI.slot) do
		local actif = S.outil ~= nil and S.outil.Name == nom
		if s.actif ~= actif then
			s.actif = actif
			local ti = TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
			TweenService:Create(s.echelle, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = actif and 1 or 0.86 }):Play()
			TweenService:Create(s.trait, ti, { Transparency = actif and 0 or 1 }):Play()
			TweenService:Create(s.cadre, ti, {
				BackgroundTransparency = actif and 0.08 or 0.35,
				BackgroundColor3 = actif and s.couleur:Lerp(Color3.fromRGB(16, 16, 22), 0.55) or FOND_CARTE,
			}):Play()
			TweenService:Create(s.vp, ti, { ImageTransparency = actif and 0 or 0.45 }):Play()
			TweenService:Create(s.nom, ti, { TextTransparency = actif and 0 or 0.4 }):Play()
			TweenService:Create(s.nomSkin, ti, { TextTransparency = actif and 0 or 0.45 }):Play()
			TweenService:Create(s.barre, ti, { BackgroundTransparency = actif and 0 or 0.6 }):Play()
		end
	end
end

local function majVie()
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local pv = math.max(0, hum.Health)
	local p = math.clamp(pv / math.max(1, hum.MaxHealth), 0, 1)
	local avant = S.pvAffiche
	S.pvAffiche = pv
	UI.vieTexte.Text = tostring(math.ceil(pv))
	-- couleur vive selon la vie : bleu (plus de la moitié), orange, rouge (25 PV ou moins)
	local couleur = p > 0.5 and VIE_PLEINE or (p > 0.25 and VIE_JAUNE or VIE_ROUGE)
	for _, tw in ipairs(UI.vieTweens or {}) do tw:Cancel() end
	local function tw(obj, info, props)
		local t = TweenService:Create(obj, info, props)
		table.insert(UI.vieTweens, t)
		t:Play()
	end
	UI.vieTweens = {}
	tw(UI.vieLueur, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundColor3 = couleur })
	if avant and pv < avant then
		-- DÉGÂTS : flash blanc de la barre puis sa couleur, la lueur s'allume, le bloc vie tremble
		UI.vieBarre.BackgroundColor3 = Color3.new(1, 1, 1)
		tw(UI.vieBarre, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundColor3 = couleur })
		UI.vieLueur.BackgroundTransparency = 0.45
		tw(UI.vieLueur, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 0.8 })
		S.vieSecousse = (S.vieSecousse or 0) + 1
		local jeton = S.vieSecousse
		task.spawn(function()
			for i = 1, 7 do
				if S.vieSecousse ~= jeton then return end
				local f = (8 - i) / 7
				UI.vie.Position = UI.viePos + UDim2.fromOffset(math.random(-5, 5) * f, math.random(-3, 3) * f)
				task.wait(0.025)
			end
			UI.vie.Position = UI.viePos
		end)
	else
		UI.vieBarre.BackgroundColor3 = couleur
	end
	if not avant or pv >= (avant or 0) + 5 then
		-- éclat qui balaie la barre (apparition, soin)
		UI.vieReflet.Position = UDim2.fromScale(-0.15, 0)
		tw(UI.vieReflet, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.1), { Position = UDim2.fromScale(1.15, 0) })
		if avant then
			UI.vieLueur.BackgroundTransparency = 0.5
			tw(UI.vieLueur, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.2), { BackgroundTransparency = 0.8 })
		end
	end
	if avant and pv >= avant + 5 then
		-- SOIN (vol de vie sur un kill) : la partie gagnée s'allume en vert, la barre monte la rejoindre
		local gain = math.floor(pv - avant + 0.5)
		UI.vieSoin.Size = UDim2.fromScale(p, 1)
		UI.vieSoin.BackgroundTransparency = 0.1
		UI.vieTrace.Size = UDim2.fromScale(p, 1)
		tw(UI.vieBarre, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.08), { Size = UDim2.fromScale(p, 1) })
		tw(UI.vieSoin, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.5), { BackgroundTransparency = 1 })
		UI.vieTexte.TextColor3 = VIE_PLEINE
		tw(UI.vieTexte, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.3), { TextColor3 = (p <= 0.3) and THEME.rouge or THEME.texte })
		UI.vieEchelle.Scale = 1.3
		tw(UI.vieEchelle, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
		UI.vieGain.Text = "+" .. gain .. " HP"
		UI.vieGain.TextTransparency = 0
		if UI.vieGainStroke then UI.vieGainStroke.Transparency = 0 end
		UI.vieGain.Position = UDim2.new(1, 0, 0, 8)
		tw(UI.vieGain, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.new(1, 0, 0, 2) })
		tw(UI.vieGain, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.9), { TextTransparency = 1 })
		if UI.vieGainStroke then tw(UI.vieGainStroke, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.9), { Transparency = 1 }) end
	else
		-- DÉGÂTS : la barre tombe tout de suite, la traînée blanche suit un peu après
		UI.vieBarre.Size = UDim2.fromScale(p, 1)
		UI.vieSoin.BackgroundTransparency = 1
		UI.vieTexte.TextColor3 = (p <= 0.3) and THEME.rouge or THEME.texte
		if avant and pv < avant then
			tw(UI.vieTrace, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.3), { Size = UDim2.fromScale(p, 1) })
			UI.vieEchelle.Scale = 1.15
			tw(UI.vieEchelle, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 })
		else
			UI.vieTrace.Size = UDim2.fromScale(p, 1)
		end
	end
end

-- une balle revient dans le barillet pendant la recharge : la pastille s'allume et le chiffre « saute »
local function popBalle(i)
	local f = UI.pastilles[i]
	if f then
		f.BackgroundColor3 = Color3.new(1, 1, 1)
		f.Size = UDim2.fromOffset(7, 27)
		TweenService:Create(f, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(7, 20), BackgroundColor3 = JAUNE_BALLE }):Play()
	end
	UI.ballesEchelle.Scale = 1.28
	TweenService:Create(UI.ballesEchelle, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

local function construireAides()
	for _, c in ipairs(UI.aides:GetChildren()) do
		if c:IsA("GuiObject") then c:Destroy() end
	end
	local T = REG.touches
	-- colonne compacte à gauche (sans doublon avec 1/2 déjà affichés sur les cartes d'armes en bas à droite)
	for i, a in ipairs({
		{ T.Tirer, "Shoot" }, { T.Viser, "Aim" }, { T.Recharger, "Reload" },
		{ T.Glisser, "Slide" }, { T.Inspecter, "Inspect" }, { T.ArmeRapide, "Quick switch" },
		{ T.Scores, "Scoreboard" }, { T.Menu, "Menu" },
		}) do
		local ligne = arrondi(cadre(UI.aides, { Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = Color3.fromRGB(14, 15, 20), BackgroundTransparency = 0.35, LayoutOrder = i }), 6)
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft = UDim.new(0, 4)
		pad.PaddingRight = UDim.new(0, 9)
		pad.Parent = ligne
		local ll = Instance.new("UIListLayout")
		ll.FillDirection = Enum.FillDirection.Horizontal
		ll.VerticalAlignment = Enum.VerticalAlignment.Center
		ll.SortOrder = Enum.SortOrder.LayoutOrder
		ll.Padding = UDim.new(0, 6)
		ll.Parent = ligne
		local touche = arrondi(cadre(ligne, { Size = UDim2.fromOffset(19, 18), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = Color3.fromRGB(245, 246, 250), LayoutOrder = 1 }), 4)
		local tp = Instance.new("UIPadding")
		tp.PaddingLeft = UDim.new(0, 4)
		tp.PaddingRight = UDim.new(0, 4)
		tp.Parent = touche
		local tl = Instance.new("UIListLayout")
		tl.FillDirection = Enum.FillDirection.Horizontal
		tl.HorizontalAlignment = Enum.HorizontalAlignment.Center
		tl.VerticalAlignment = Enum.VerticalAlignment.Center
		tl.Parent = touche
		texte(touche, { Size = UDim2.fromOffset(0, 18), AutomaticSize = Enum.AutomaticSize.X, Text = nomTouche(a[1]), Font = F.titre, TextSize = 10, TextColor3 = Color3.fromRGB(28, 30, 38) })
		texte(ligne, { Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = a[2], Font = F.gras, TextSize = 12, TextStrokeTransparency = 0.7, LayoutOrder = 2 })
	end
	UI.aides.Visible = REG.aides and not TACTILE
	for _, s in pairs(UI.slot) do s.cle.Text = TACTILE and "" or nomTouche(T[s.action]) end
end

-- AIDES DES TOUCHES : toujours affichées (le user les aime comme dans son clip, 2026-12-07 ; avant elles
-- s'effaçaient au bout de 12 s). Gardée pour l'appel à l'apparition.
local function montrerAides() end

local function lireReglages()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) ~= "string" then return end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" then return end
	for k, v in pairs(t) do
		if k == "touches" and type(v) == "table" then
			for a, b in pairs(v) do REG.touches[a] = b end
		else
			REG[k] = v
		end
	end
	majViseur = construireViseur(UI.viseurGroupe, REG)
	construireAides()
	majMunitions()
end
joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(lireReglages)
lireReglages()
construireAides()

-- FIL DES KILLS (2026-12-07, copié du clip du user) : [tueur] [icône de l'arme] [tête visée = HEADSHOT] [victime].
-- Le nouveau kill arrive par la DROITE en bas de la liste, la liste REMONTE en douceur, la ligne la plus ancienne
-- sort par la droite en s'effaçant (5 lignes max, 6 s chacune). Ton kill = contour blanc, ta mort = fond rouge.
local FEED_H, FEED_PAS, FEED_MAX = 26, 30, TACTILE and 4 or 5 -- (téléphone : pas jusque sur les boutons)
local FEED_BLEU = Color3.fromRGB(110, 200, 255)
local FEED_CORAIL = Color3.fromRGB(255, 120, 105)
local feedLignes = {}
local function feedPlacer()
	for i, l in ipairs(feedLignes) do
		TweenService:Create(l, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.new(1, 0, 0, (i - 1) * FEED_PAS) }):Play()
	end
end
local function feedRetirer(l)
	local i = table.find(feedLignes, l)
	if not i then return end
	table.remove(feedLignes, i)
	TweenService:Create(l, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = l.Position + UDim2.fromOffset(80, 0) }):Play()
	TweenService:Create(l, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { GroupTransparency = 1 }):Play()
	Debris:AddItem(l, 0.25)
	feedPlacer()
end
-- icônes blanches dessinées avec des cadres (pas d'images) : canon / lame vers la DROITE (vers la victime)
-- (blocs do ... end ci-dessous : le script est à la limite des 200 variables locales de Roblox, chaque bloc n'en garde qu'une)
local iconeArme, iconeCible
do
-- icône de l'arme, dessinée avec des cadres (pas d'images), canon / lame vers la DROITE (vers la victime)
function iconeArme(parent, arme, x)
	local ic = cadre(parent, { Position = UDim2.new(0, x, 0.5, -7), Size = UDim2.fromOffset(30, 14), BackgroundTransparency = 1, ZIndex = 3 })
	local B = Color3.new(1, 1, 1)
	local function bloc(p, px, py, w, h, rot, r)
		local b = cadre(p, { Position = UDim2.fromOffset(px, py), Size = UDim2.fromOffset(w, h), Rotation = rot or 0, BackgroundColor3 = B, ZIndex = 3 })
		if r then arrondi(b, r) end
		return b
	end
	if arme == "Baril" then
		-- BARIL EXPLOSIF (2026-12-09 : un kill au baril s'affichait au couteau) : le baril (bords + 2 cerclages) et
		-- l'éclat de son explosion, vers la victime
		bloc(ic, 1, 0, 13, 2, 0, 1)      -- bord du haut
		bloc(ic, 2, 1, 11, 12, 0, 3)     -- corps
		bloc(ic, 1, 12, 13, 2, 0, 1)     -- bord du bas
		for _, y in ipairs({ 4, 8 }) do  -- cerclages
			cadre(ic, { Position = UDim2.fromOffset(2, y), Size = UDim2.fromOffset(11, 2), BackgroundColor3 = Color3.fromRGB(14, 15, 20), BackgroundTransparency = 0.2, ZIndex = 4 })
		end
		for _, r in ipairs({ 0, 45 }) do -- éclat : 2 carrés croisés = étoile à 8 branches, cœur orange
			cadre(ic, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(23, 7), Size = UDim2.fromOffset(9, 9), Rotation = r, BackgroundColor3 = B, ZIndex = 3 })
		end
		cadre(ic, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(23, 7), Size = UDim2.fromOffset(4, 4), Rotation = 45, BackgroundColor3 = Color3.fromRGB(255, 150, 40), ZIndex = 4 })
	elseif arme == "Vide" then
		-- TOMBÉ DANS LE VIDE juste après avoir été touché (2026-12-09) : le bord d'une plateforme et une flèche qui plonge
		bloc(ic, 0, 1, 11, 3, 0, 1)        -- plateforme
		bloc(ic, 8, 1, 3, 7)               -- son bord
		bloc(ic, 18, 0, 3, 10)             -- tige de la flèche
		bloc(ic, 13.75, 9.25, 7, 3, 45)    -- pointe (gauche)
		bloc(ic, 18.25, 9.25, 7, 3, -45)   -- pointe (droite)
	elseif arme == "Knife" or arme == "KnifeFinisher" then
		-- COUTEAU REDESSINÉ (2026-12-07, le user : « petit mauvais affichage ») : pommeau, manche, garde, puis une
		-- vraie LAME de couteau : dos droit qui redescend un peu vers la pointe, tranchant qui remonte vers elle.
		-- Elle est faite de 2 bandes l'une sur l'autre, coupées à la hauteur de la pointe ; chaque bande est un
		-- CanvasGroup (il découpe à ses bords) avec un grand cadre PENCHÉ dedans : en haut le dos, de (11, 0) à la
		-- pointe (16, 3) ; en bas le tranchant, de (7, 7) à la pointe -> pointe nette, sans marche
		bloc(ic, 0, 3, 3, 8, 0, 1)      -- pommeau
		bloc(ic, 2, 4, 9, 6, 0, 2)      -- manche
		bloc(ic, 11, 1, 3, 12, 0, 1)    -- garde
		local function bande(y, h)
			local c = Instance.new("CanvasGroup")
			c.Position = UDim2.fromOffset(14, y)
			c.Size = UDim2.fromOffset(16, h)
			c.BackgroundTransparency = 1
			c.BorderSizePixel = 0
			c.ZIndex = 3
			c.Parent = ic
			return c
		end
		cadre(bande(3, 3), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(8.355, 10.075), Size = UDim2.fromOffset(40, 20), Rotation = 30.96, BackgroundColor3 = B, ZIndex = 3 })  -- dos
		cadre(bande(6, 4), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(7.439, -7.138), Size = UDim2.fromOffset(40, 20), Rotation = -23.96, BackgroundColor3 = B, ZIndex = 3 }) -- tranchant
		if arme == "KnifeFinisher" then
			-- FINISHER DU COUTEAU (2026-12-09) : un trait de coupe horizontal bleu clair en travers de la lame
			cadre(ic, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(21, 6.5), Size = UDim2.fromOffset(19, 2), BackgroundColor3 = Color3.fromRGB(150, 225, 255), ZIndex = 5 })
		end
	else
		bloc(ic, 11, 3, 19, 3)              -- canon
		bloc(ic, 7, 2, 9, 7, 0, 2)          -- barillet
		bloc(ic, 3, 2, 6, 5, 0, 1)          -- carcasse / chien
		bloc(ic, 2, 6, 5, 8, 18, 2)         -- crosse
	end
	return 30
end
-- CIBLE ROUGE = HEADSHOT (2026-12-07) : le même petit logo en bas au milieu (« HEADSHOT ») et dans le fil des kills
-- en haut à droite (entre l'arme et la victime, à la place de l'ancienne case dorée sur l'arme)
local ROUGE_CIBLE = Color3.fromRGB(235, 55, 80)
function iconeCible(parent, x, taille, z)
	local c = arrondi(cadre(parent, { Position = UDim2.new(0, x, 0.5, -taille / 2), Size = UDim2.fromOffset(taille, taille), BackgroundColor3 = ROUGE_CIBLE, ZIndex = z }), math.ceil(taille / 2))
	contour(c, 1.5, Color3.new(0, 0, 0), 0.3)
	local blanc = math.floor(taille * 0.57 + 0.5)
	local coeur = math.max(2, math.floor(taille * 0.29 + 0.5))
	arrondi(cadre(c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(blanc, blanc), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = z + 1 }), math.ceil(blanc / 2))
	arrondi(cadre(c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(coeur, coeur), BackgroundColor3 = ROUGE_CIBLE, ZIndex = z + 2 }), math.ceil(coeur / 2))
	return taille
end
end
-- FLAMME DE SÉRIE (2026-12-07, le user l'adore dans le jeu de son clip) : une flamme en couches (contour sombre,
-- orange, jaune, coeur clair) + une pastille rouge « xN » en bas à gauche. Une couche = une GOUTTE : un cercle en bas
-- et un carré tourné au-dessus qui fait la pointe (un peu penchée). Cadre 24 x 30 (dépasse un peu de la ligne).
local flamme
do
local function goutte(parent, cx, bas, d, couleur, z)
	arrondi(cadre(parent, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(cx, bas), Size = UDim2.fromOffset(d, d), BackgroundColor3 = couleur, ZIndex = z }), math.ceil(d / 2))
	local c = d * 0.57
	local p = cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx + d * 0.03, bas - d * 0.8), Size = UDim2.fromOffset(c, c), Rotation = 38, BackgroundColor3 = couleur, ZIndex = z })
	return { p, p.Position, c }
end
-- ANIMATION DE LA FLAMME (2026-12-07, relevée image par image sur le clip du user) : le corps et la pastille ne
-- bougent pas ; les POINTES ondulent (balancement gauche/droite ~0,55 s, chaque couche un peu en retard sur
-- l'autre, elles s'étirent un peu) et des petites ÉTINCELLES partent de la pointe toutes les ~0,3-0,5 s, montent
-- en dérivant de côté et s'éteignent
local flammesVivantes = {}
local function etincelle(f)
	local chaud = math.random() < 0.5
	local e = arrondi(cadre(f.fl, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(13 + math.random(-3, 3), 5),
		Size = UDim2.fromOffset(3, 3), BackgroundColor3 = chaud and Color3.fromRGB(255, 120, 40) or Color3.fromRGB(255, 205, 70), ZIndex = f.z + 3,
	}), 2)
	TweenService:Create(e, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Position = UDim2.fromOffset(13 + math.random(-7, 7), -5 - math.random(0, 4)),
		Size = UDim2.fromOffset(1, 1), BackgroundTransparency = 1,
	}):Play()
	Debris:AddItem(e, 0.55)
end
RunService.Heartbeat:Connect(function()
	if #flammesVivantes == 0 then return end
	local now = os.clock()
	for i = #flammesVivantes, 1, -1 do
		local f = flammesVivantes[i]
		if not f.fl:IsDescendantOf(joueur) then
			table.remove(flammesVivantes, i)
		else
			local t = now + f.phase
			for k, p in ipairs(f.pointes) do
				local a = t * 11.5 - k * 0.6
				local s = math.sin(a)
				p[1].Rotation = 38 + s * 9
				p[1].Position = p[2] + UDim2.fromOffset(s * 1.3, -math.abs(math.sin(a * 0.7 + 1)) * 1.2)
				local e = p[3] * (1 + 0.1 * math.sin(t * 17 - k))
				p[1].Size = UDim2.fromOffset(e, e)
			end
			if now >= f.prochaine then
				f.prochaine = now + 0.3 + math.random() * 0.2
				etincelle(f)
			end
		end
	end
end)
function flamme(parent, x, dy, n, z)
	local fl = cadre(parent, { Position = UDim2.new(0, x, 0.5, dy), Size = UDim2.fromOffset(24, 30), BackgroundTransparency = 1, ZIndex = z })
	local pointes = {
		goutte(fl, 13, 30, 22, Color3.fromRGB(70, 16, 10), z),
		goutte(fl, 13, 29, 19, Color3.fromRGB(255, 90, 30), z + 1),
		goutte(fl, 13, 27.5, 13, Color3.fromRGB(255, 185, 45), z + 2),
		goutte(fl, 13, 26, 7, Color3.fromRGB(255, 245, 200), z + 3),
	}
	table.insert(flammesVivantes, { fl = fl, pointes = pointes, z = z, phase = math.random() * 10, prochaine = os.clock() + math.random() * 0.3 })
	local b = arrondi(cadre(fl, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(5, 24), Size = UDim2.fromOffset((n >= 100 and 23) or (n >= 10 and 18) or 14, 12), BackgroundColor3 = Color3.fromRGB(150, 18, 32), ZIndex = z + 4 }), 6) -- (2026-12-22 : série cumulée, 2 ou 3 chiffres)
	contour(b, 1, Color3.new(1, 1, 1), 0)
	texte(b, { Size = UDim2.fromScale(1, 1), Text = "x" .. tostring(n), Font = F.titre, TextSize = 8, ZIndex = z + 5 })
	return 22
end
end
local function ajouterKillFeed(tueur, victime, arme, tete, serie)
	local moi = joueur.DisplayName
	local TS = game:GetService("TextService")
	local function largeurTexte(t)
		return TS:GetTextSize(t, 14, F.gras, Vector2.new(1000, 40)).X
	end
	-- les morceaux de la ligne, de gauche à droite : [flamme xN si série] tueur [arme] [cible si headshot] victime
	serie = tonumber(serie) or 0
	local morceaux = {}
	if tueur then
		if serie >= 2 then table.insert(morceaux, { "flamme", serie }) end
		table.insert(morceaux, { "texte", tueur, "tueur" })
		table.insert(morceaux, { "arme", arme })
		if tete then table.insert(morceaux, { "cible" }) end
		table.insert(morceaux, { "texte", victime, "victime" })
	else
		table.insert(morceaux, { "texte", victime, "victime" })
		table.insert(morceaux, { "gris", "died" })
	end
	local function largeurMorceau(m)
		return (m[1] == "arme" and 30) or (m[1] == "cible" and 14) or (m[1] == "flamme" and 22) or largeurTexte(m[2])
	end
	local function ecart(i)
		if morceaux[i - 1][1] == "flamme" then return 4 end
		if morceaux[i][1] == "cible" or morceaux[i - 1][1] == "cible" then return 6 end
		return 8
	end
	local largeur = 12
	for i, m in ipairs(morceaux) do
		if i > 1 then largeur += ecart(i) end
		largeur += largeurMorceau(m)
	end
	largeur += 12
	local l = Instance.new("CanvasGroup")
	l.AnchorPoint = Vector2.new(1, 0)
	l.Size = UDim2.fromOffset(largeur + 4, FEED_H + 24) -- (marge en haut / en bas : la flamme et ses étincelles dépassent de la ligne)
	l.BackgroundTransparency = 1
	l.BorderSizePixel = 0
	l.GroupTransparency = 1
	l.Position = UDim2.new(1, 70, 0, #feedLignes * FEED_PAS)
	l.Parent = UI.feed
	local tue, mort = tueur == moi, victime == moi
	local fond = arrondi(cadre(l, {
		Position = UDim2.fromOffset(2, 12), Size = UDim2.new(1, -4, 1, -24),
		BackgroundColor3 = mort and Color3.fromRGB(215, 40, 60) or Color3.fromRGB(14, 15, 20),
		BackgroundTransparency = mort and 0.08 or 0.4,
	}), 4)
	if tue then contour(fond, 1.5, Color3.new(1, 1, 1), 0.15) end
	-- (2026-12-07, « un peu de couleur ») : tueur en bleu clair (toi en orange), victime en corail, petit trait de
	-- la couleur du tueur à gauche de la ligne
	local couleurTueur = tue and THEME.accent or FEED_BLEU
	if tueur and not mort then
		arrondi(cadre(fond, { Position = UDim2.new(0, 3, 0.5, -7), Size = UDim2.fromOffset(3, 14), BackgroundColor3 = couleurTueur, ZIndex = 3 }), 2)
	end
	local x = 12
	for i, m in ipairs(morceaux) do
		if i > 1 then x += ecart(i) end
		if m[1] == "arme" then
			x += iconeArme(fond, m[2], x)
		elseif m[1] == "cible" then
			x += iconeCible(fond, x, 14, 3)
		elseif m[1] == "flamme" then
			x += flamme(fond, x, -15, m[2], 3)
		else
			local w = largeurTexte(m[2])
			texte(fond, { Position = UDim2.fromOffset(x, 0), Size = UDim2.new(0, w + 2, 1, 0), Text = m[2], TextSize = 14, Font = F.gras, TextColor3 = (m[1] == "gris" and THEME.gris) or (mort and Color3.new(1, 1, 1)) or (m[3] == "tueur" and couleurTueur) or FEED_CORAIL, TextStrokeTransparency = 0.6, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 })
			x += w
		end
	end
	table.insert(feedLignes, l)
	-- arrivée par la droite à sa place en bas de la liste
	-- (2 tweens séparés : si la liste remonte pendant l'arrivée, le fondu n'est pas coupé)
	TweenService:Create(l, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.new(1, 0, 0, (#feedLignes - 1) * FEED_PAS) }):Play()
	TweenService:Create(l, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { GroupTransparency = 0 }):Play()
	if #feedLignes > FEED_MAX then feedRetirer(feedLignes[1]) end
	task.delay(6, function() feedRetirer(l) end)
end

-- TES KILLS en bas au milieu (2026-12-07, demandes du user) : « Eliminated NOM » (Eliminated en rouge) ou, sur un
-- headshot, [cible rouge] « HEADSHOT NOM » (HEADSHOT en rouge plus FONCÉ) ; le NOM est toujours BLANC avec un
-- contour noir ; puis la flamme xN de ta série. (Plus de pièces ici : elles ont leur compteur en haut à droite.)
-- Une ligne par kill ; la nouvelle arrive EN DESSOUS avec un « pop » (petite -> taille normale en ~0,15 s), les
-- autres remontent, chaque ligne reste 2,5 s puis s'efface (4 lignes max)
local ajouterElimination
do
local ELIM_PAS, ELIM_MAX = 28, 4
local ROUGE_ELIM = Color3.fromRGB(255, 72, 72)   -- « Eliminated » : rouge vif
local ROUGE_TETE = Color3.fromRGB(200, 18, 34)   -- « HEADSHOT » : rouge plus foncé
local elimLignes = {}
local function elimPlacer()
	local n = #elimLignes
	for i, l in ipairs(elimLignes) do
		TweenService:Create(l, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.new(0.5, 0, 1, -(n - i) * ELIM_PAS) }):Play()
	end
end
local function elimRetirer(l)
	local i = table.find(elimLignes, l)
	if not i then return end
	table.remove(elimLignes, i)
	TweenService:Create(l, TweenInfo.new(0.3, Enum.EasingStyle.Quad), { GroupTransparency = 1 }):Play()
	Debris:AddItem(l, 0.35)
end
function ajouterElimination(victime, tete, serie)
	local TS = game:GetService("TextService")
	local morceaux = {}
	if tete then
		table.insert(morceaux, { "cible" })
		table.insert(morceaux, { "txt", "HEADSHOT", ROUGE_TETE })
	else
		table.insert(morceaux, { "txt", "Eliminated", ROUGE_ELIM })
	end
	table.insert(morceaux, { "txt", tostring(victime), Color3.new(1, 1, 1) })
	if serie and serie >= 2 then table.insert(morceaux, { "flamme", serie }) end
	local function largeurMorceau(m)
		if m[1] == "txt" then return TS:GetTextSize(m[2], 19, F.titre, Vector2.new(1000, 40)).X end
		return (m[1] == "cible" and 16) or 22
	end
	local function ecart(i)
		return morceaux[i - 1][1] == "cible" and 5 or 7
	end
	local largeur = 8
	for i, m in ipairs(morceaux) do
		if i > 1 then largeur += ecart(i) end
		largeur += largeurMorceau(m)
	end
	largeur += 8
	local l = Instance.new("CanvasGroup")
	l.AnchorPoint = Vector2.new(0.5, 1)
	l.Position = UDim2.new(0.5, 0, 1, 0)
	l.Size = UDim2.fromOffset(largeur, 50)
	l.BackgroundTransparency = 1
	l.BorderSizePixel = 0
	l.Parent = UI.elims
	local x = 8
	for i, m in ipairs(morceaux) do
		if i > 1 then x += ecart(i) end
		local w = largeurMorceau(m)
		if m[1] == "txt" then
			local t = texte(l, { Position = UDim2.fromOffset(x, 0), Size = UDim2.new(0, w + 2, 1, 0), Text = m[2], Font = F.titre, TextSize = 19, TextColor3 = m[3], TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
			local trait = Instance.new("UIStroke") -- contour NOIR net
			trait.Thickness = 2
			trait.Transparency = 0
			trait.LineJoinMode = Enum.LineJoinMode.Round
			trait.Parent = t
		elseif m[1] == "cible" then
			iconeCible(l, x + 1, 15, 2)
		else
			flamme(l, x, -15, m[2], 2)
		end
		x += w
	end
	local ech = Instance.new("UIScale")
	ech.Scale = 0.35
	ech.Parent = l
	TweenService:Create(ech, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	table.insert(elimLignes, l)
	if #elimLignes > ELIM_MAX then elimRetirer(elimLignes[1]) end
	elimPlacer()
	task.delay(2.5, function() elimRetirer(l) end)
	return l -- (2026-12-18) la ligne, pour l'effacer si le kill prédit n'est pas confirmé (S.predireElimination)
end
S.retirerElim = elimRetirer
end

-- COMPTEUR DE PIÈCES (haut droite, 2026-12-07, le user : « un affichage full dopamine pour les petits ») :
-- une pastille sombre bordée d'or avec une PIÈCE « barillet » dessinée (6 trous, comme le nom du jeu) et le total.
-- À chaque kill : un « +10 » doré JAILLIT à gauche du compteur (gros pop), file dans la pièce ; à l'arrivée le
-- son de pièce part (un peu plus aigu à chaque kill de la série), le total DÉFILE jusqu'au nouveau montant en
-- passant en or, la pastille rebondit, la pièce tourne sur elle-même avec un éclat et des petites pièces giclent.
-- Passage de niveau : « +25 » plus gros avec « LEVEL UP » devant et 3 notes qui montent.
-- (2026-12-07 soir : au KILL, les pièces tombent maintenant du corps de la victime : voir rec.recolter plus bas ;
-- le « +N » qui file dans la pièce ne sert plus qu'au passage de niveau)
local gainPieces
do
local OR_CLAIR, OR, OR_FONCE = Color3.fromRGB(255, 236, 140), Color3.fromRGB(255, 196, 40), Color3.fromRGB(150, 85, 10)
local function formatPieces(n)
	local s = tostring(math.floor(n + 0.5))
	local r = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return (r:gsub("^,", ""))
end
-- DESSIN DE LA PIÈCE (2026-12-07, d'après l'image du user) : pièce d'or « dessin animé » vue un peu de côté (la
-- tranche orange foncé dépasse à droite), un cercle gravé, un ÉCLAIR jaune clair au milieu et des reflets blancs en
-- haut à gauche. Tout est en proportions (f doit être carré) : le même dessin sert au compteur, aux « +N », aux
-- pièces qui volent et aux faces des pièces 3D.
local function facePiece(f, z)
	local function rond(taille, couleur, zz, a, b)
		local o = cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(taille, taille), BackgroundColor3 = couleur, ZIndex = zz })
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0.5, 0)
		c.Parent = o
		if a then -- dégradé : clair en haut à gauche, plus orange en bas à droite
			local g = Instance.new("UIGradient")
			g.Rotation = 45
			g.Color = ColorSequence.new(a, b)
			g.Parent = o
		end
		return o
	end
	local blanc = Color3.new(1, 1, 1)
	rond(1, blanc, z, Color3.fromRGB(255, 228, 100), Color3.fromRGB(242, 140, 22)) -- la face
	rond(0.8, Color3.fromRGB(212, 106, 16), z + 1) -- le cercle gravé
	rond(0.72, blanc, z + 1, Color3.fromRGB(255, 216, 72), Color3.fromRGB(248, 158, 30)) -- l'intérieur
	-- l'éclair : 3 traits en zigzag, d'abord épais en orange foncé (son contour), puis fins en jaune clair par-dessus
	local P = { Vector2.new(0.61, 0.24), Vector2.new(0.38, 0.5), Vector2.new(0.62, 0.5), Vector2.new(0.39, 0.77) }
	for passe, reglage in ipairs({ { 0.15, Color3.fromRGB(194, 84, 12) }, { 0.075, Color3.fromRGB(255, 246, 170) } }) do
		for k = 1, 3 do
			local a, b = P[k], P[k + 1]
			local m, d = (a + b) / 2, b - a
			cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(m.X, m.Y), Size = UDim2.fromScale(d.Magnitude + reglage[1] * 0.8, reglage[1]), Rotation = math.deg(math.atan2(d.Y, d.X)), BackgroundColor3 = reglage[2], ZIndex = z + 1 + passe })
		end
	end
	-- reflet blanc en haut à gauche
	local r = cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.26, 0.31), Size = UDim2.fromScale(0.22, 0.07), Rotation = -50, BackgroundColor3 = blanc, BackgroundTransparency = 0.2, ZIndex = z + 4 })
	local cr = Instance.new("UICorner")
	cr.CornerRadius = UDim.new(0.5, 0)
	cr.Parent = r
end
-- la pièce entière (tranche + face) dans un carré h de taille « taille » ; face = un CanvasGroup rond pour l'éclat
local function dessinerPiece(parent, taille, z)
	local h = cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(taille, taille), BackgroundTransparency = 1, ZIndex = z })
	local tranche = cadre(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.55, 0.5), Size = UDim2.fromScale(0.9, 1), BackgroundColor3 = Color3.fromRGB(184, 78, 14), ZIndex = z })
	local ct = Instance.new("UICorner")
	ct.CornerRadius = UDim.new(0.5, 0)
	ct.Parent = tranche
	local face = Instance.new("CanvasGroup") -- découpe l'éclat en rond
	face.AnchorPoint = Vector2.new(0.5, 0.5)
	face.Position = UDim2.fromScale(0.46, 0.5)
	face.Size = UDim2.fromScale(0.9, 0.9)
	face.BackgroundTransparency = 1
	face.BorderSizePixel = 0
	face.ZIndex = z + 1
	face.Parent = h
	local cf = Instance.new("UICorner")
	cf.CornerRadius = UDim.new(0.5, 0)
	cf.Parent = face
	facePiece(face, z + 1)
	local eclat = cadre(face, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(-0.4, 0, 0.5, 0), Size = UDim2.new(0, math.max(3, taille * 0.18), 2, 0), Rotation = 25, BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.25, ZIndex = z + 6 })
	return { h = h, eclat = eclat, taille = taille }
end
local function eclatPiece(p)
	p.eclat.Position = UDim2.new(-0.4, 0, 0.5, 0)
	TweenService:Create(p.eclat, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.new(1.4, 0, 0.5, 0) }):Play()
end
local function tournerPiece(p) -- la pièce tourne sur elle-même (on l'écrase sur la largeur, 2 tours)
	task.spawn(function()
		for _ = 1, 2 do
			local a = TweenService:Create(p.h, TweenInfo.new(0.07, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Size = UDim2.fromOffset(3, p.taille) })
			a:Play()
			a.Completed:Wait()
			local b = TweenService:Create(p.h, TweenInfo.new(0.07, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(p.taille, p.taille) })
			b:Play()
			b.Completed:Wait()
		end
		eclatPiece(p)
	end)
end
local function giclerPieces(centre, n, portee) -- petites pièces qui giclent autour d'un point (coordonnées écran)
	for _ = 1, n do
		local t = math.random(5, 8)
		local c = arrondi(cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(centre.X, centre.Y), Size = UDim2.fromOffset(t, t), BackgroundColor3 = (math.random() < 0.5) and OR or OR_CLAIR, ZIndex = 51 }), math.ceil(t / 2))
		contour(c, 1, OR_FONCE, 0)
		local a = math.random() * math.pi * 2
		local dist = portee * (0.55 + math.random() * 0.45)
		local fin = centre + Vector2.new(math.cos(a) * dist, math.sin(a) * dist * 0.8 + 6)
		TweenService:Create(c, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.fromOffset(fin.X, fin.Y), Size = UDim2.fromOffset(2, 2), BackgroundTransparency = 1 }):Play()
		local tr = c:FindFirstChildOfClass("UIStroke")
		if tr then TweenService:Create(tr, TweenInfo.new(0.45), { Transparency = 1 }):Play() end
		Debris:AddItem(c, 0.5)
	end
end
do
	UI.pieces = cadre(UI.combat, {
		AnchorPoint = Vector2.new(1, 0), Position = TACTILE and UDim2.new(1, -76, 0, 20) or UDim2.new(1, -24, 0, 14),
		Size = UDim2.fromOffset(0, 36), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = Color3.fromRGB(14, 15, 20), BackgroundTransparency = 0.3, ZIndex = 2,
	})
	arrondi(UI.pieces, 18)
	UI.piecesTrait = contour(UI.pieces, 1.5, OR, 0.45)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 5)
	pad.PaddingRight = UDim.new(0, 14)
	pad.Parent = UI.pieces
	local ll = Instance.new("UIListLayout")
	ll.FillDirection = Enum.FillDirection.Horizontal
	ll.VerticalAlignment = Enum.VerticalAlignment.Center
	ll.SortOrder = Enum.SortOrder.LayoutOrder
	ll.Padding = UDim.new(0, 8)
	ll.Parent = UI.pieces
	local place = cadre(UI.pieces, { Size = UDim2.fromOffset(28, 28), BackgroundTransparency = 1, LayoutOrder = 1, ZIndex = 2 })
	UI.piecesIcone = dessinerPiece(place, 26, 3)
	UI.piecesTexte = texte(UI.pieces, { Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X, Text = "0", Font = F.titre, TextSize = 22, LayoutOrder = 2, ZIndex = 3 })
	local tp = Instance.new("UIStroke")
	tp.Thickness = 2
	tp.LineJoinMode = Enum.LineJoinMode.Round
	tp.Parent = UI.piecesTexte
	UI.piecesEchelle = Instance.new("UIScale")
	UI.piecesEchelle.Parent = UI.pieces
end
local piecesValeur = Instance.new("NumberValue") -- montant affiché (il défile vers la cible)
piecesValeur.Changed:Connect(function(v) UI.piecesTexte.Text = formatPieces(v) end)
local piecesCible = joueur:GetAttribute("Pieces") or 0
piecesValeur.Value = piecesCible
UI.piecesTexte.Text = formatPieces(piecesCible)
local piecesEnVol = 0          -- « +N » partis mais pas encore arrivés dans le compteur
local piecesProchainDepart = 0 -- deux kills d'affilée : les « +N » partent l'un après l'autre
local function piecesRouler(vers, duree)
	TweenService:Create(piecesValeur, TweenInfo.new(duree, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = vers }):Play()
end
local function piecesRecaler() -- remet le compteur pile sur le vrai total (fin de match, achat, etc.)
	local vrai = joueur:GetAttribute("Pieces") or 0
	if piecesEnVol > 0 or vrai == piecesCible then return end
	piecesCible = vrai
	if UI.combat.Visible then piecesRouler(vrai, 0.4) else piecesValeur.Value = vrai end
end
joueur:GetAttributeChangedSignal("Pieces"):Connect(function()
	local vrai = joueur:GetAttribute("Pieces") or 0
	if vrai < piecesCible or not UI.combat.Visible then -- achat (ou HUD caché) : tout de suite, sans animation
		if piecesEnVol == 0 then
			piecesCible = vrai
			piecesValeur.Value = vrai
		end
		return
	end
	task.delay(1.6, piecesRecaler) -- un kill : c'est le « +N » qui fera défiler le compteur, on recale juste après
end)
local function piecesArrivee(gain, serie, niveau)
	piecesEnVol = math.max(0, piecesEnVol - 1)
	piecesCible += gain
	piecesRouler(piecesCible, 0.45)
	-- son de pièce : un peu plus aigu à chaque kill de la série ; passage de niveau = 3 notes qui montent
	if niveau then -- (la grosse fanfare est jouée au passage de niveau lui-même : ici une seule note douce)
		jouerSon("pieceTic", nil, 1.1, 1)
	else
		jouerSon("piece", nil, 1, 1 + math.min(math.max((serie or 1) - 1, 0), 6) * 0.06)
	end
	-- total en or qui redevient blanc, pastille qui rebondit, bord qui s'allume, pièce qui tourne, pièces qui giclent
	UI.piecesTexte.TextColor3 = OR
	TweenService:Create(UI.piecesTexte, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.25), { TextColor3 = THEME.texte }):Play()
	UI.piecesEchelle.Scale = niveau and 1.28 or 1.18
	TweenService:Create(UI.piecesEchelle, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	UI.piecesTrait.Transparency = 0
	UI.piecesTrait.Thickness = 2.5
	TweenService:Create(UI.piecesTrait, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Transparency = 0.45, Thickness = 1.5 }):Play()
	tournerPiece(UI.piecesIcone)
	local h = UI.piecesIcone.h
	local place = h.Parent -- (la case fixe de la pièce : son centre ne bouge pas pendant que la pièce tourne)
	local s = (UI.echelle and UI.echelle.Scale) or 1
	giclerPieces((place.AbsolutePosition - UI.combat.AbsolutePosition + place.AbsoluteSize / 2) / s, niveau and 16 or 9, niveau and 46 or 34)
	task.delay(1.6, piecesRecaler)
end
-- PIÈCES QUI TOMBENT DU CORPS (2026-12-07, le user : « lorsque je tue quelqu'un je veux que les pièces tombent de
-- son corps et ça me fait récolter auto toutes les pièces avec un bruit pour chaque pièce ... glic glic gliccc ») :
-- 1. de vraies pièces 3D jaillissent du corps de la victime en tournant (étincelles dorées + petit « pop »), puis
--    retombent et rebondissent au sol ;
-- 2. une par une, de plus en plus vite, elles s'envolent vers le compteur en haut à droite : chacune devient une
--    pièce 2D à l'endroit exact de l'écran où on la voyait et file en tournant sur elle-même (par le bas de l'écran
--    si la victime est derrière nous) ;
-- 3. chaque pièce qui arrive = un « ting » un peu plus aigu que le précédent + le total qui monte + un « +N » doré
--    qui compte à côté + la pastille qui sursaute ; la dernière : la pièce du compteur tourne, éclat, « ding ».
-- (tout est rangé dans la table rec : le script est à la limite des 200 variables locales de Roblox)
local rec = { vol3D = {}, vol2D = {}, prochainTic = 0, reserve3D = {}, reserve2D = {} }
-- (2026-12-12, le user : « de la latence quand je tue quelqu'un, comme un drop ») une pièce = ~40 objets (2 cylindres +
-- 2 dessins SurfaceGui) : les construire ET les mettre dans le jeu au moment du kill (7 pièces sur un headshot) coûtait
-- ~5 ms DANS l'image du kill (mesuré au MicroProfiler ; 2 à 3 fois plus sur un PC modeste) -> saccade. Maintenant : la
-- pièce est dessinée UNE fois (modèle rec.modele3D / rec.modele2D, copié par Clone), une RÉSERVE de 20 pièces (le
-- maximum d'un kill) est créée à l'avance (rec.prechauffer, une par image) et elles restent dans le jeu, garées très
-- loin au-dessus de la carte (PARKING) entre deux kills : au kill, on ne fait que les déplacer. Les pièces 2D (vers le
-- compteur) et les étincelles sont aussi réutilisées.
rec.PARKING = CFrame.new(0, 25000, 0)
function rec.nouvellePiece3D(cf)
	if not rec.modele3D then rec.modele3D = rec.construirePiece3D() end
	local parts = { rec.modele3D[1]:Clone(), rec.modele3D[2]:Clone() }
	for _, p in ipairs(parts) do
		p.CFrame = cf
		p.Parent = effetsLocaux
	end
	return parts
end
-- cf = où la pièce apparaît
function rec.piece3D(cf)
	local libre = table.remove(rec.reserve3D)
	if not libre then return rec.nouvellePiece3D(cf) end
	for _, p in ipairs(libre) do p.CFrame = cf end
	return libre
end
-- une pièce qui a fini son vol : garée pour la suite (au plus 30), sinon détruite
function rec.rendre3D(parts)
	if #rec.reserve3D < 30 then
		for _, p in ipairs(parts) do p.CFrame = rec.PARKING end
		table.insert(rec.reserve3D, parts)
	else
		for _, p in ipairs(parts) do p:Destroy() end
	end
end
-- réserve faite à l'avance (n pièces), une pièce par image pour ne rien saccader
function rec.prechauffer(n)
	task.spawn(function()
		while #rec.reserve3D < n do
			table.insert(rec.reserve3D, rec.nouvellePiece3D(rec.PARKING))
			task.wait()
		end
	end)
end
task.delay(3, rec.prechauffer, 20)
function rec.construirePiece3D()
	-- 2 cylindres debout (leur axe X est horizontal) : la tranche orange foncé et la face or, avec le dessin de la
	-- pièce (cercle gravé + éclair) sur ses 2 côtés ; pas de Neon : il brillait trop, on ne voyait plus une pièce
	local corps = Instance.new("Part")
	corps.Name = "PieceKill"
	corps.Shape = Enum.PartType.Cylinder
	corps.Size = Vector3.new(0.3, 1.6, 1.6)
	corps.Color = Color3.fromRGB(206, 104, 24) -- (au soleil, 184/78/14 virait au rouge)
	corps.Material = Enum.Material.SmoothPlastic
	corps.Reflectance = 0.1
	local face = corps:Clone()
	face.Size = Vector3.new(0.34, 1.36, 1.36)
	face.Color = Color3.fromRGB(255, 200, 56)
	face.Reflectance = 0.15
	for _, cote in ipairs({ Enum.NormalId.Right, Enum.NormalId.Left }) do
		local sg = Instance.new("SurfaceGui")
		sg.Face = cote
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = 50
		sg.LightInfluence = 0 -- les couleurs du dessin telles quelles (éclairée, la pièce brillait trop dans les salles claires)
		sg.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
		sg.Parent = face
		facePiece(cadre(sg, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }), 1)
	end
	local parts = { corps, face }
	for _, p in ipairs(parts) do
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
	end
	return parts -- (le modèle : jamais affiché, on en fait des copies)
end
function rec.piece2D() -- même dessin que la pièce du compteur (sans l'éclat), dans un carré h qu'on écrase pour la faire tourner
	local h = table.remove(rec.reserve2D)
	if h then
		h.Visible = true
		return h
	end
	if not rec.modele2D then rec.modele2D = rec.construirePiece2D() end
	h = rec.modele2D:Clone()
	h.Parent = gui
	return h
end
function rec.construirePiece2D()
	local h = Instance.new("Frame")
	h.AnchorPoint = Vector2.new(0.5, 0.5)
	h.BackgroundTransparency = 1
	h.BorderSizePixel = 0
	h.ZIndex = 52
	local tranche = cadre(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.55, 0.5), Size = UDim2.fromScale(0.9, 1), BackgroundColor3 = Color3.fromRGB(184, 78, 14), ZIndex = 52 })
	local ct = Instance.new("UICorner")
	ct.CornerRadius = UDim.new(0.5, 0)
	ct.Parent = tranche
	local face = cadre(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.46, 0.5), Size = UDim2.fromScale(0.9, 0.9), BackgroundTransparency = 1, ZIndex = 53 })
	facePiece(face, 53)
	return h -- (le modèle : jamais affiché, on en fait des copies)
end
-- le « +N » doré à gauche du compteur : il compte les pièces une par une, puis monte un peu et s'efface
function rec.plus(v, derniere)
	local gv = rec.gainVisu
	if not gv then
		local s = (UI.echelle and UI.echelle.Scale) or 1
		local ap, as = (UI.pieces.AbsolutePosition - UI.combat.AbsolutePosition) / s, UI.pieces.AbsoluteSize / s
		local t = texte(gui, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(ap.X - 10, ap.Y + as.Y / 2), Size = UDim2.fromOffset(0, 44), AutomaticSize = Enum.AutomaticSize.X, Text = "+0", Font = F.titre, TextSize = 34, TextColor3 = Color3.new(1, 1, 1), ZIndex = 50 })
		local dg = Instance.new("UIGradient")
		dg.Rotation = 90
		dg.Color = ColorSequence.new(OR_CLAIR, Color3.fromRGB(255, 160, 20))
		dg.Parent = t
		local tt = Instance.new("UIStroke")
		tt.Thickness = 3
		tt.LineJoinMode = Enum.LineJoinMode.Round
		tt.Parent = t
		local ech = Instance.new("UIScale")
		ech.Parent = t
		gv = { t = t, trait = tt, ech = ech, compte = 0 }
		rec.gainVisu = gv
	end
	gv.compte += v
	gv.t.Text = "+" .. tostring(gv.compte)
	gv.ech.Scale = derniere and 1.45 or 1.2
	TweenService:Create(gv.ech, TweenInfo.new(derniere and 0.3 or 0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	gv.dernier = os.clock()
	task.delay(0.9, function()
		if rec.gainVisu ~= gv or os.clock() - gv.dernier < 0.88 then return end
		rec.gainVisu = nil
		TweenService:Create(gv.t, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = gv.t.Position - UDim2.fromOffset(0, 14), TextTransparency = 1 }):Play()
		TweenService:Create(gv.trait, TweenInfo.new(0.35), { Transparency = 1 }):Play()
		Debris:AddItem(gv.t, 0.4)
	end)
end
-- une pièce arrive dans le compteur : son « ting » (jamais deux en même temps : on les entend toutes), total +1
function rec.arrivee(c)
	local maintenant = os.clock()
	local quand = math.max(maintenant, rec.prochainTic)
	rec.prochainTic = quand + 0.045
	task.delay(quand - maintenant, function()
		local g = c.groupe
		g.arrivees += 1
		local k, derniere = g.arrivees, g.arrivees >= g.n
		-- de plus en plus aigu : 7 demi-tons de la 1re à la dernière pièce (+1 demi-ton par kill de la série, 2 max) ;
		-- (2026-12-07, le user : « enlève un peu d'aigu ») on part plus grave qu'avant (0,8 au lieu de 0,92)
		local demiTons = math.min(math.max((g.serie or 1) - 1, 0), 2) + 7 * (k - 1) / math.max(1, g.n - 1)
		jouerSon("pieceTic", nil, 0.85 + 0.25 * k / g.n, 0.8 * 2 ^ (demiTons / 12))
		piecesCible += c.valeur
		piecesValeur.Value = piecesCible
		rec.plus(c.valeur, derniere)
		UI.piecesEchelle.Scale = derniere and 1.24 or 1.1
		TweenService:Create(UI.piecesEchelle, TweenInfo.new(derniere and 0.35 or 0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		UI.piecesTexte.TextColor3 = OR
		TweenService:Create(UI.piecesTexte, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.25), { TextColor3 = THEME.texte }):Play()
		local place = UI.piecesIcone.h.Parent
		local sc = (UI.echelle and UI.echelle.Scale) or 1
		giclerPieces((place.AbsolutePosition - UI.combat.AbsolutePosition + place.AbsoluteSize / 2) / sc, derniere and 10 or 2, derniere and 38 or 20)
		if derniere then
			tournerPiece(UI.piecesIcone)
			jouerSon("pieceDing", nil, 1, 1.05)
			UI.piecesTrait.Transparency = 0
			UI.piecesTrait.Thickness = 2.5
			TweenService:Create(UI.piecesTrait, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Transparency = 0.45, Thickness = 1.5 }):Play()
			piecesEnVol = math.max(0, piecesEnVol - 1)
			task.delay(1.2, piecesRecaler)
		end
	end)
end
-- la pièce 3D quitte le sol : elle devient une pièce 2D à sa place exacte sur l'écran et file vers le compteur
function rec.versCompteur(c)
	local sc = (UI.echelle and UI.echelle.Scale) or 1
	local vp = camera.ViewportSize
	local sp, _ = camera:WorldToViewportPoint(c.pos)
	local a, t1
	if sp.Z > 0.5 and sp.X > -30 and sp.X < vp.X + 30 and sp.Y > -30 and sp.Y < vp.Y + 30 then
		a = Vector2.new(sp.X, sp.Y) / sc
		t1 = math.clamp(1.6 * vp.Y / (2 * sp.Z * math.tan(math.rad(camera.FieldOfView) / 2)), 12, 64) / sc
	else
		a = Vector2.new((vp.X / 2 + math.random(-80, 80)) / sc, (vp.Y + 16) / sc) -- victime derrière nous : la pièce arrive par le bas
		t1 = 30
	end
	rec.rendre3D(c.parts)
	local place = UI.piecesIcone.h.Parent
	local b = (place.AbsolutePosition - UI.combat.AbsolutePosition + place.AbsoluteSize / 2) / sc
	local h = rec.piece2D()
	h.Position = UDim2.fromOffset(a.X, a.Y)
	h.Size = UDim2.fromOffset(t1, t1)
	table.insert(rec.vol2D, {
		h = h, a = a, b = b, k = Vector2.new(a.X + math.random(-90, 90), b.Y + math.random(10, 90)), -- courbe : monte puis part vers le compteur
		t0 = os.clock(), duree = 0.36, -- (même durée pour toutes : les « ting » gardent le rythme des départs)
		t1 = t1, phase = math.random() * 6.28, groupe = c.groupe, valeur = c.valeur,
	})
end
function rec.pas(dt)
	dt = math.min(dt, 1 / 20)
	local maintenant = os.clock()
	for i = #rec.vol3D, 1, -1 do
		local c = rec.vol3D[i]
		if maintenant >= c.depart then
			table.remove(rec.vol3D, i)
			rec.versCompteur(c)
		else
			c.vel += Vector3.new(0, -70 * dt, 0) -- gravité plus douce que la vraie : on les voit bien voler
			local p = c.pos + c.vel * dt
			if p.Y < c.sol + 0.8 then -- touche le sol : rebondit (de moins en moins), puis reste debout en tournant
				p = Vector3.new(p.X, c.sol + 0.8, p.Z)
				if c.vel.Y < -4 then
					c.vel = Vector3.new(c.vel.X * 0.55, -c.vel.Y * 0.42, c.vel.Z * 0.55)
				else
					c.vel = Vector3.new(c.vel.X * 0.8, 0, c.vel.Z * 0.8)
				end
			end
			c.pos = p
			c.ang += c.vang * dt
			local cf = CFrame.new(p) * CFrame.Angles(0, c.ang, 0)
			for _, q in ipairs(c.parts) do q.CFrame = cf end
		end
	end
	for i = #rec.vol2D, 1, -1 do
		local c = rec.vol2D[i]
		local u = math.min(1, (maintenant - c.t0) / c.duree)
		local e = u * u -- elle accélère jusqu'au compteur
		local pos = (1 - e) * (1 - e) * c.a + 2 * (1 - e) * e * c.k + e * e * c.b
		local taille = c.t1 + (22 - c.t1) * e
		c.h.Position = UDim2.fromOffset(pos.X, pos.Y)
		c.h.Size = UDim2.fromOffset(math.max(2, taille * math.abs(math.cos(c.phase + maintenant * 14))), taille)
		if u >= 1 then
			table.remove(rec.vol2D, i)
			c.h.Visible = false -- gardée pour les kills suivants (rec.piece2D)
			table.insert(rec.reserve2D, c.h)
			rec.arrivee(c)
		end
	end
	if #rec.vol3D == 0 and #rec.vol2D == 0 and rec.lien then
		rec.lien:Disconnect()
		rec.lien = nil
	end
end
function rec.recolter(gain, serie, position)
	gain = math.floor(gain + 0.5)
	local n = math.min(gain, 20) -- 1 pièce = 1 coin (au-delà de 20, chaque pièce en vaut un peu plus)
	piecesEnVol += 1
	local groupe = { n = n, arrivees = 0, serie = serie }
	-- le sol sous la victime (les pièces y rebondissent)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclus = { effetsLocaux, camera }
	for _, p in ipairs(Players:GetPlayers()) do
		if p.Character then table.insert(exclus, p.Character) end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then table.insert(exclus, bots) end
	params.FilterDescendantsInstances = exclus
	local touche = workspace:Raycast(position + Vector3.new(0, 1, 0), Vector3.new(0, -40, 0), params)
	local sol = touche and touche.Position.Y or (position.Y - 3)
	-- étincelles dorées qui éclatent du corps (un seul émetteur, créé une fois et déplacé : les étincelles déjà
	-- lancées restent où elles sont)
	local ancre = rec.ancreEtincelles
	if not ancre or not ancre.Parent then
		ancre = Instance.new("Part")
		ancre.Name = "EtincellesPieces"
		ancre.Anchored = true
		ancre.CanCollide = false
		ancre.CanQuery = false
		ancre.CanTouch = false
		ancre.Transparency = 1
		ancre.Size = Vector3.new(0.2, 0.2, 0.2)
		local et = Instance.new("ParticleEmitter")
		et.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		et.Color = ColorSequence.new(Color3.fromRGB(255, 222, 90))
		et.LightEmission = 1
		et.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0) })
		et.Lifetime = NumberRange.new(0.35, 0.7)
		et.Speed = NumberRange.new(8, 16)
		et.SpreadAngle = Vector2.new(180, 180)
		et.Acceleration = Vector3.new(0, -25, 0)
		et.Drag = 2
		et.Rate = 0
		et.Parent = ancre
		ancre.CFrame = rec.PARKING
		ancre.Parent = effetsLocaux
		rec.ancreEtincelles = ancre
	end
	ancre.CFrame = CFrame.new(position + Vector3.new(0, 0.8, 0))
	ancre:FindFirstChildOfClass("ParticleEmitter"):Emit(18)
	jouerSon("piecePop", nil, 1, 1.05)
	-- les pièces : elles jaillissent en gerbe, puis partent une par une vers le compteur, de plus en plus vite
	local depart = os.clock() + 0.45
	for i = 1, n do
		local angle = math.random() * math.pi * 2
		local vh = 4 + math.random() * 5
		local pos = position + Vector3.new(math.random() - 0.5, 0.6 + math.random() * 0.8, math.random() - 0.5)
		table.insert(rec.vol3D, {
			parts = rec.piece3D(CFrame.new(pos)),
			pos = pos,
			vel = Vector3.new(math.cos(angle) * vh, 15 + math.random() * 8, math.sin(angle) * vh),
			ang = math.random() * 6.28, vang = (math.random() < 0.5 and -1 or 1) * (7 + math.random() * 6),
			sol = sol, depart = depart, groupe = groupe,
			valeur = math.floor(gain * i / n) - math.floor(gain * (i - 1) / n),
		})
		depart += 0.095 - 0.05 * (i - 1) / math.max(1, n - 1)
	end
	-- un passage de niveau arrivé avec ce kill attend la fin de la récolte pour montrer son « +25 »
	piecesProchainDepart = math.max(piecesProchainDepart, depart + 1.1)
	if not rec.lien then rec.lien = RunService.RenderStepped:Connect(rec.pas) end
end
-- le « +N » qui jaillit à gauche du compteur puis file dans la pièce (avec la position du corps : la récolte ci-dessus)
function gainPieces(gain, serie, niveau, position)
	gain = tonumber(gain) or 0
	if gain <= 0 then return end
	if position and not niveau then
		rec.recolter(gain, serie, position)
		return
	end
	piecesEnVol += 1
	local maintenant = os.clock()
	local attente = math.max(0, piecesProchainDepart - maintenant)
	piecesProchainDepart = maintenant + attente + 0.55 -- (le suivant jaillit quand le précédent s'envole)
	task.delay(attente, function()
		-- (positions écran -> positions dans UI.combat, divisées par UI.echelle pour rester exactes à toute résolution)
		local sc = (UI.echelle and UI.echelle.Scale) or 1
		local ap, as = (UI.pieces.AbsolutePosition - UI.combat.AbsolutePosition) / sc, UI.pieces.AbsoluteSize / sc
		local cible = Vector2.new(ap.X + 19, ap.Y + as.Y / 2)
		local depart = Vector2.new(ap.X - (niveau and 116 or 66), ap.Y + as.Y / 2) -- à GAUCHE du compteur, à sa hauteur
		local p = Instance.new("CanvasGroup")
		p.AnchorPoint = Vector2.new(0.5, 0.5)
		p.Position = UDim2.fromOffset(depart.X, depart.Y)
		p.Size = UDim2.fromOffset(niveau and 250 or 150, 48)
		p.BackgroundTransparency = 1
		p.BorderSizePixel = 0
		p.ZIndex = 50
		p.Parent = gui -- (par-dessus tout le HUD, fil des kills compris)
		local ligne = cadre(p, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 0), Size = UDim2.new(1, 0, 0, 48), BackgroundTransparency = 1, ZIndex = 25 })
		local ll = Instance.new("UIListLayout")
		ll.FillDirection = Enum.FillDirection.Horizontal
		ll.HorizontalAlignment = Enum.HorizontalAlignment.Center
		ll.VerticalAlignment = Enum.VerticalAlignment.Center
		ll.SortOrder = Enum.SortOrder.LayoutOrder
		ll.Padding = UDim.new(0, 6)
		ll.Parent = ligne
		local place = cadre(ligne, { Size = UDim2.fromOffset(32, 32), BackgroundTransparency = 1, LayoutOrder = 1, ZIndex = 25 })
		local piece = dessinerPiece(place, 30, 26)
		local t = texte(ligne, { Size = UDim2.fromOffset(0, 44), AutomaticSize = Enum.AutomaticSize.X, Text = "+" .. tostring(gain), Font = F.titre, TextSize = niveau and 40 or 34, TextColor3 = Color3.new(1, 1, 1), LayoutOrder = 2, ZIndex = 26 })
		local dg = Instance.new("UIGradient")
		dg.Rotation = 90
		dg.Color = ColorSequence.new(OR_CLAIR, Color3.fromRGB(255, 160, 20))
		dg.Parent = t
		local tt = Instance.new("UIStroke")
		tt.Thickness = 3
		tt.LineJoinMode = Enum.LineJoinMode.Round
		tt.Parent = t
		if niveau then -- « LEVEL UP » sur la même ligne, devant la pièce
			local lv = texte(ligne, { Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = "LEVEL UP", Font = F.titre, TextSize = 18, TextColor3 = THEME.accent, LayoutOrder = 0, ZIndex = 26 })
			local tl = Instance.new("UIStroke")
			tl.Thickness = 2
			tl.Parent = lv
		end
		-- 1. JAILLIT : tout petit -> plus gros que nature -> taille normale, en montant un peu, avec des pièces qui giclent
		local ech = Instance.new("UIScale")
		ech.Scale = 0.2
		ech.Parent = p
		TweenService:Create(ech, TweenInfo.new(0.13, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = niveau and 1.45 or 1.3 }):Play()
		task.delay(0.13, function()
			TweenService:Create(ech, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut), { Scale = 1 }):Play()
		end)
		TweenService:Create(p, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.fromOffset(depart.X, depart.Y - 4) }):Play()
		giclerPieces(depart, niveau and 10 or 6, 40)
		task.delay(0.12, function() eclatPiece(piece) end)
		-- 2. FILE dans la pièce du compteur en rapetissant, et disparaît dedans
		task.delay(niveau and 0.75 or 0.55, function()
			TweenService:Create(p, TweenInfo.new(0.26, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.fromOffset(cible.X, cible.Y) }):Play()
			TweenService:Create(ech, TweenInfo.new(0.26, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.3 }):Play()
			TweenService:Create(p, TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.18), { GroupTransparency = 1 }):Play()
			task.delay(0.26, function()
				p:Destroy()
				piecesArrivee(gain, serie, niveau)
			end)
		end)
	end)
end
end

local function majTableau()
	for _, c in ipairs(UI.lignes:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	UI.tableauCarte.Text = ReplicatedStorage:GetAttribute("Carte") or ""
	local topKills = (S.scores[1] and tonumber(S.scores[1].k)) or 0
	-- (2026-12-09) parties de 4 min : plus d'objectif de kills, la jauge montre le temps qui reste
	local fin = ReplicatedStorage:GetAttribute("Fin") or 0
	local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
	UI.tableauObj.Text = "LEADER " .. tostring(topKills) .. " KILLS" .. (fin > 0 and string.format("  -  %d:%02d LEFT", reste // 60, reste % 60) or "")
	UI.tableauProg.Size = UDim2.fromScale(fin > 0 and math.clamp(reste / math.max(1, tonumber(CFG.dureeMatch) or 240), 0, 1) or 0, 1)
	for i, s in ipairs(S.scores) do
		local moi = (s.u == joueur.UserId)
		local kd = (s.m or 0) > 0 and string.format("%.2f", (s.k or 0) / s.m) or string.format("%.2f", s.k or 0)
		local sv = tonumber(s.s) or 0
		local ligne = arrondi(cadre(UI.lignes, { Size = UDim2.new(1, -6, 0, 30), BackgroundColor3 = moi and Color3.fromRGB(68, 54, 24) or THEME.carte, LayoutOrder = i, ZIndex = 13 }), 7)
		if moi then contour(ligne, 1.5, THEME.accent, 0.2) end
		-- (2026-12-23, demande du user) les titres qu'il porte (INVENTORY > TITLES), en couleur, à droite de son pseudo
		local lTitres = 0
		local pl = tonumber(s.u) and Players:GetPlayerByUserId(s.u)
		if pl then
			S.communLobby = S.communLobby or require(ReplicatedStorage:WaitForChild("LobbyCommun"))
			for _, id in ipairs(S.communLobby.titresMontres(pl)) do lTitres += 12 + 8 * #id end
			if lTitres > 0 then
				texte(ligne, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(0.46, -4, 0, 0), Size = UDim2.new(0, lTitres, 1, 0), RichText = true, Text = S.communLobby.titresRiches(pl), Font = F.titre,
					TextSize = 11, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 14 })
			end
		end
		if i <= 3 then
			local colR = (i == 1 and Color3.fromRGB(255, 210, 40)) or (i == 2 and Color3.fromRGB(210, 218, 232)) or Color3.fromRGB(220, 140, 74)
			arrondi(cadre(ligne, { Position = UDim2.fromOffset(4, 6), Size = UDim2.new(0, 3, 1, -12), BackgroundColor3 = colR, ZIndex = 14 }), 2)
		end
		texte(ligne, { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(0.46, -16 - lTitres, 1, 0), Text = "#" .. i .. "   " .. tostring(s.n), Font = moi and F.titre or F.gras, TextSize = 13, TextColor3 = moi and THEME.accent or (i == 1 and Color3.fromRGB(255, 224, 96) or THEME.texte), TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 14 })
		texte(ligne, { Position = UDim2.fromScale(0.46, 0), Size = UDim2.fromScale(0.14, 1), Text = sv >= 2 and ("x" .. sv) or "-", Font = F.titre, TextSize = 13, TextColor3 = sv >= 2 and Color3.fromRGB(255, 132, 40) or THEME.gris, ZIndex = 14 })
		texte(ligne, { Position = UDim2.fromScale(0.60, 0), Size = UDim2.fromScale(0.13, 1), Text = tostring(s.k), Font = F.titre, TextSize = 14, TextColor3 = i == 1 and THEME.accent or THEME.texte, ZIndex = 14 })
		texte(ligne, { Position = UDim2.fromScale(0.73, 0), Size = UDim2.fromScale(0.13, 1), Text = tostring(s.m), Font = F.gras, TextSize = 13, TextColor3 = THEME.gris, ZIndex = 14 })
		texte(ligne, { Position = UDim2.fromScale(0.86, 0), Size = UDim2.fromScale(0.14, 1), Text = kd, Font = F.gras, TextSize = 13, TextColor3 = THEME.cyan, ZIndex = 14 })
	end
end

local TOP_HUD = {}
do
-- CLASSEMENT DE LA PARTIE, en haut au milieu (refait le 2026-12-09 au soir d'après le HUD d'Arène des revolvers, le
-- user : « même genre de présentation », « propre, compact, compréhensible tout de suite en combat ») :
--          [sablier] 3:42
--      Free For All · Most kills wins        <- ou l'événement du moment (NEW LEADER, 30 SECONDS LEFT...)
--     12      9      9      7      5              4
--   [####] [####] [####] [####] [####]   |   [####]     <- top 5 + TOI à part (si tu n'es pas dans le top 5)
--     #1     #2     #3     #4     #5             #9
--                                                -8     <- ton écart avec le 1er (ou ton avance si tu es 1er)
-- Une tuile = tête de l'avatar (seule, depuis le 2026-12-10) sur fond ROUGE (les autres) ou BLEU (toi), kills en JAUNE à contour noir
-- au-dessus, rang dans le coin bas-droit (or / argent / bronze pour le podium), flamme de série dans le coin bas-gauche.
-- Le 1er : cadre doré qui tourne, halo et couronne. Les tuiles glissent quand le classement bouge ; prise de la 1re
-- place : la couronne tombe, onde dorée, éclats (+ un son, seulement pour toi). 30 dernières secondes : chrono rouge qui
-- pulse, « tic » les 10 dernières. (Avant : leader à gauche, toi à droite, plaques penchées et suivants en petit.)

-- portraits : la TÊTE de l'avatar de chaque joueur (photo Roblox « HeadShot ») ; les kills en gros chiffres JAUNES à
-- contour NOIR (demande du user 2026-12-05)
local photos = {}
local JAUNE_KILLS = Color3.fromRGB(255, 214, 10)
-- les BOTS n'ont pas de compte Roblox (donc pas de photo) : on copie leur vraie tête 3D (tête + visage + cheveux)
-- depuis leur perso dans workspace.ArenaBots, cadrée de face ; gardée en cache (le bot peut être mort au moment du portrait)
local tetesBots = {} -- [nom du bot] = Model, tête à l'origine (face vers -Z)
-- (2026-12-06) sert aussi aux VRAIS joueurs : on donne leur perso, clé "u<userId>" (le user ne voyait pas sa tête en haut)
local function copieTeteBot(nom, persoJoueur)
	if tetesBots[nom] then return tetesBots[nom] end
	local dossier = workspace:FindFirstChild("ArenaBots")
	local perso = persoJoueur or (dossier and dossier:FindFirstChild(nom))
	local tete = perso and perso:FindFirstChild("Head")
	if not (tete and tete:IsA("BasePart")) then return nil end
	-- (2026-12-10, le user : « la tête DE FACE avec le corps qui se prolonge vers le bas », portrait buste façon Arène)
	-- POSE DE REPOS reconstruite (le perso peut être en train de courir ou de viser) : nos persos n'ont aucun Motor6D
	-- (AnimationConstraint + BallSocketConstraint), mais chaque articulation a une paire de repères « ...RigAttachment »
	-- qui coïncident au repos (comme FinisherCouteau).
	-- (2026-12-10, skins de base) TOUT le corps est copié (de proche en proche par les RigAttachment), même ce qui sort
	-- du cadre : les vêtements 3D (WrapLayer : vestes, pulls...) s'appuient sur les cages (WrapTarget) de tout le haut
	-- du corps ; on les garde maintenant (ils s'affichent dans le ViewportFrame, vérifié en Play avec une veste en cuir)
	local torse = perso:FindFirstChild("UpperTorso") or perso:FindFirstChild("Torso")
	local repos = {} -- [pièce d'origine] = CFrame de repos (torse droit à l'origine)
	local function repere(p, n)
		local a = p and p:FindFirstChild(n)
		return (a and a:IsA("Attachment")) and a or nil
	end
	if torse and torse:IsA("BasePart") then
		repos[torse] = CFrame.new()
		local corps = {}
		for _, o in ipairs(perso:GetChildren()) do
			if o:IsA("BasePart") and o.Name ~= "HumanoidRootPart" then table.insert(corps, o) end
		end
		local avance = true
		while avance do
			avance = false
			for _, p0 in ipairs(corps) do
				if repos[p0] then
					for _, a0 in ipairs(p0:GetChildren()) do
						if a0:IsA("Attachment") and string.sub(a0.Name, -13) == "RigAttachment" then
							for _, p1 in ipairs(corps) do
								local a1 = not repos[p1] and repere(p1, a0.Name)
								if a1 then
									repos[p1] = repos[p0] * a0.CFrame * a1.CFrame:Inverse()
									avance = true
								end
							end
						end
					end
				end
			end
		end
		-- (secours : une tête sans repère de cou garde la pose du moment)
		if not repos[tete] then repos[tete] = torse.CFrame:ToObjectSpace(tete.CFrame) end
	else
		repos[tete] = CFrame.new()
	end
	-- repère du portrait : la TÊTE à l'origine, de face (-Z), droite
	local inv = repos[tete]:Inverse()
	local m = Instance.new("Model")
	m.Name = "TeteBot"
	local function copier(p, cf)
		local ok, c = pcall(function() return p:Clone() end)
		if not ok or not c then return nil end
		-- (2026-12-12) les repères (Attachment) et les valeurs (OriginalSize...) partent aussi : inutiles une fois la pièce
		-- posée, et 2 fois moins d'objets à copier et à afficher dans le portrait
		for _, d in ipairs(c:GetDescendants()) do
			if d:IsA("JointInstance") or d:IsA("Constraint") or d:IsA("WeldConstraint") or d:IsA("Highlight")
				or d:IsA("Attachment") or d:IsA("ValueBase") or d:IsA("LuaSourceContainer") or d:IsA("Sound") then
				d:Destroy()
			end
		end
		c.Anchored = true
		c.CanCollide = false
		c.LocalTransparencyModifier = 0 -- notre propre perso est caché en 1re personne : la copie, elle, doit se voir
		c.CFrame = inv * cf
		c.Parent = m
		return c
	end
	for p, cf in pairs(repos) do
		local c = copier(p, cf)
		if c and p ~= tete then c.Transparency = 0 end -- (notre perso est caché en 1re personne)
	end
	-- vêtements classiques (chemise, t-shirt, pantalon) : il faut un Humanoid (invisible) pour que Roblox les plaque sur
	-- les pièces
	for _, v in ipairs(perso:GetChildren()) do
		if v:IsA("Clothing") or v:IsA("ShirtGraphic") or v:IsA("BodyColors") then pcall(function() v:Clone().Parent = m end) end
	end
	-- (2026-12-10 soir) MÊME type de corps que le perso (R15) : un Humanoid neuf est en R6 par défaut, et Roblox ne
	-- plaquait alors pas la chemise sur UpperTorso / les bras (les bots n'avaient qu'un aplat de couleur au lieu du t-shirt)
	pcall(function()
		local hum = Instance.new("Humanoid")
		local orig = perso:FindFirstChildOfClass("Humanoid")
		hum.RigType = orig and orig.RigType or Enum.HumanoidRigType.R15
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		hum.Parent = m
	end)
	-- tête « dynamique » : sa texture est blanche (Roblox n'y met la couleur de peau que sous un vrai perso), donc
	-- dans le portrait on enlève la texture (la couleur de peau revient) et on remet le visage classique par-dessus
	local copie = m:FindFirstChild("Head")
	if copie and copie:IsA("MeshPart") and copie.TextureID ~= "" then
		copie.TextureID = ""
		if not copie:FindFirstChildOfClass("Decal") then
			local visage = Instance.new("Decal")
			visage.Name = "face"
			visage.Face = Enum.NormalId.Front
			visage.Texture = "rbxasset://textures/face.png"
			visage.Parent = copie
		end
	end
	-- accessoires accrochés aux pièces copiées (cheveux, chapeaux, lunettes, colliers, épaulettes...) ET vêtements 3D
	-- (WrapLayer, 2026-12-10), posés eux aussi au repos : leur repère coïncide avec celui du même nom sur la pièce
	for _, acc in ipairs(perso:GetChildren()) do
		local h = acc:IsA("Accessory") and acc:FindFirstChild("Handle")
		if h and h:IsA("BasePart") then
			for _, a in ipairs(h:GetChildren()) do
				if a:IsA("Attachment") then
					local pose = nil
					for p, cf in pairs(repos) do
						local ap = repere(p, a.Name)
						if ap then pose = cf * ap.CFrame * a.CFrame:Inverse() break end
					end
					if pose then
						copier(h, pose)
						break
					end
				end
			end
		end
	end
	-- (2026-12-10 soir) la TÊTE sort du modèle du Humanoid (sous-modèle à part) : en R15, Roblox recolle le décalque
	-- « face » dans la texture de la tête en suivant ses UV, et sur les têtes dynamiques le visage sortait en morceaux
	-- (un trait et un tiret) ; hors du Humanoid il est simplement projeté de face, comme avant (vérifié en Play)
	if copie then
		local seule = Instance.new("Model")
		seule.Name = "TeteSeule"
		copie.Parent = seule
		seule.Parent = m
	end
	m:SetAttribute("TailleTete", tete.Size.Y)
	tetesBots[nom] = m
	return m
end
-- (2026-12-12, saccade au kill) PORTRAITS PRÉPARÉS À L'AVANCE : une nouvelle tuile au classement (à presque chaque kill
-- en début de partie) copiait la tête 3D et la posait dans un ViewportFrame DANS l'image du kill (3 à 5 ms mesurés).
-- Maintenant chaque perso de la partie a son portrait prêt (S.vuesTetes[clé] = { vp, modele }, un par image, par la
-- boucle placée sous lireScores) ; la tuile n'a plus qu'à le poser.
S.vuesTetes = {}
ReplicatedStorage:GetAttributeChangedSignal("Carte"):Connect(function() -- nouvelle game = nouveaux bots
	table.clear(tetesBots)
	for _, v in pairs(S.vuesTetes) do v.vp:Destroy() end
	table.clear(S.vuesTetes)
end)
local function vueTeteBot(parent, modeleTete, cle)
	local pret = cle and S.vuesTetes[cle]
	if pret and pret.modele == modeleTete then
		S.vuesTetes[cle] = nil
		pret.vp.Parent = parent
		return pret.vp
	end
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(178, 182, 192)
	vp.LightColor = Color3.new(1, 1, 1)
	vp.LightDirection = Vector3.new(0.12, -0.42, 1) -- lumière de FACE (elle part de la caméra), un peu d'en haut
	vp.Parent = parent
	arrondi(vp, 6)
	local h = modeleTete:GetAttribute("TailleTete") or 1.2
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	-- (2026-12-10) PORTRAIT TÊTE + HAUT DES ÉPAULES, cadré sur la taille de la TÊTE (jamais sur les chapeaux : un grand
	-- chapeau est coupé en haut, l'échelle ne bouge pas) : même échelle, même axe, même lumière et même coupe pour tout
	-- le monde. La tête occupe 60 % de la hauteur : haut du crâne à 8 % sous le haut de la tuile, menton à 68 % ; le cou
	-- et le haut des épaules sortent par le bas, coupés juste sous les épaules. Caméra droite face au visage (0°).
	-- (avant, même jour : buste, tête à 46 % et haut du torse visible)
	-- (2026-12-10 soir, le user : « un peu moins les épaules ») tête à 68 % de la hauteur, crâne à 6 % sous le haut,
	-- menton à 74 % : les épaules ne prennent plus que le bas de la tuile et sortent par les côtés (avant : 60 %, 8 %, 68 %)
	local hauteur = h / 0.68
	local centre = Vector3.new(0, -0.10 * hauteur, 0)
	local d = (hauteur / 2) / math.tan(math.rad(cam.FieldOfView / 2))
	cam.CFrame = CFrame.lookAt(centre + Vector3.new(0, 0, -d), centre)
	cam.Parent = vp
	vp.CurrentCamera = cam
	modeleTete:Clone().Parent = vp
	return vp
end

-- Palette (or = le 1er, rouge = les autres, bleu = toi : comme Arène des revolvers)
local TOP_PAL = {
	orClair = Color3.fromRGB(255, 242, 148),
	orVif = Color3.fromRGB(255, 206, 24),
	orChaud = Color3.fromRGB(240, 142, 16),
	argent = Color3.fromRGB(226, 234, 248),
	bronze = Color3.fromRGB(236, 146, 74),
	cyanClair = Color3.fromRGB(145, 238, 255),
	rouge = Color3.fromRGB(255, 56, 72),
	rougeClair = Color3.fromRGB(255, 120, 130),
	encre = Color3.fromRGB(16, 20, 32),
}
-- état et réglages du classement (une seule table : le script est à la limite des variables locales)
--  T = côté d'une tuile, PAS = d'un centre de tuile à l'autre, SEP = place en plus du trait avant TA tuile (hors top 5)
--  Y_TUILE = centre des tuiles (le chrono est en haut à Y = 16, le sous-titre à Y = 38)
local H = {
	T = 50, PAS = 62, SEP = 18, Y_TUILE = 96,
	SOUS = "Free For All  ·  Most kills wins",
	fondAutre = ColorSequence.new(Color3.fromRGB(250, 112, 118), Color3.fromRGB(190, 36, 56)),
	fondMoi = ColorSequence.new(Color3.fromRGB(128, 212, 255), Color3.fromRGB(30, 118, 228)),
	bordOr = ColorSequence.new({ ColorSequenceKeypoint.new(0, TOP_PAL.orClair), ColorSequenceKeypoint.new(0.35, TOP_PAL.orVif), ColorSequenceKeypoint.new(0.7, TOP_PAL.orChaud), ColorSequenceKeypoint.new(1, TOP_PAL.orClair) }),
	neutre = ColorSequence.new(Color3.new(1, 1, 1)),
	moiCle = "u" .. tostring(joueur.UserId),
	tuiles = {}, pret = false, prochainReflet = 0,
}

-- Couronne du 1er, posée en biais sur le coin haut-gauche de son portrait.
-- (2026-12-10 soir, le user : « plus simple, qu'elle fasse moins IA ») couronne PLATE comme une icône de jeu
-- (image faite maison : images_ui/couronne/couronne.py, 3 pointes fines à boule + bandeau, or + contour sombre ;
-- la 1re version en carrés tournés faisait « part de fromage ») :
-- bandeau + 3 pointes, UNE seule couleur d'or et un contour sombre. Plus de halo, de perles, de joyau, d'étoile qui
-- scintille ni de dandinement (elle tombe toujours sur la tuile quand on prend la 1re place).
local function creerCouronne(parent)
	local basePos = UDim2.new(0, 1, 0, 1)
	local baseRot = -14
	local c = cadre(parent, {
		Name = "Couronne", AnchorPoint = Vector2.new(0.55, 0.88), Position = basePos,
		Size = UDim2.fromOffset(27, 20), Rotation = baseRot, BackgroundTransparency = 1, Visible = false, ZIndex = 8, -- (12-10 nuit, le user : « rétrécis un poil » : avant 30 x 22)
	})
	local echelle = Instance.new("UIScale")
	echelle.Parent = c
	local img = Instance.new("ImageLabel")
	img.Size = UDim2.fromScale(1, 1)
	img.BackgroundTransparency = 1
	img.Image = "rbxassetid://72809835422975" -- Couronne_Classement (PNG 256 x 192 transparent)
	img.ScaleType = Enum.ScaleType.Fit
	img.ZIndex = 2
	img.Parent = c
	return { cadre = c, echelle = echelle, basePos = basePos, baseRot = baseRot, animFin = 0 }
end

-- Flamme vivante de Kill Streak sur le coin haut-droit du portrait (gagne en intensité selon la série)
local PALETTES_FLAMME = {
	[1] = { -- série 2-3 : chaud & vif
		echelle = 0.86, vitesse = 10.5, amp = 0.95, rythmeEtincelle = 0.44, auraTrans = 0.82,
		couleurs = { Color3.fromRGB(68, 16, 10), Color3.fromRGB(255, 96, 26), Color3.fromRGB(255, 192, 44), Color3.fromRGB(255, 246, 196) },
		pillFond = Color3.fromRGB(154, 20, 34), pillBord = Color3.new(0, 0, 0), pillTexte = Color3.new(1, 1, 1),
	},
	[2] = { -- série 4-5 : en feu !
		echelle = 0.96, vitesse = 13.2, amp = 1.25, rythmeEtincelle = 0.25, auraTrans = 0.62,
		couleurs = { Color3.fromRGB(82, 10, 12), Color3.fromRGB(255, 48, 24), Color3.fromRGB(255, 162, 28), Color3.fromRGB(255, 252, 224) },
		pillFond = Color3.fromRGB(214, 26, 38), pillBord = TOP_PAL.orVif, pillTexte = Color3.fromRGB(255, 250, 220),
	},
	[3] = { -- série 6+ : infernal / inarrêtable
		echelle = 1.07, vitesse = 16.5, amp = 1.55, rythmeEtincelle = 0.15, auraTrans = 0.44,
		couleurs = { Color3.fromRGB(96, 8, 22), Color3.fromRGB(255, 24, 48), Color3.fromRGB(255, 214, 42), Color3.new(1, 1, 1) },
		pillFond = Color3.fromRGB(255, 62, 24), pillBord = TOP_PAL.orClair, pillTexte = Color3.new(1, 1, 1),
	},
}
local function creerFlammeCarte(parent)
	local fl = cadre(parent, {
		Name = "FlammeSerie", AnchorPoint = Vector2.new(0.56, 0.68), Position = UDim2.new(1, -3, 0, 2),
		Size = UDim2.fromOffset(22, 24), BackgroundTransparency = 1, Visible = false, ZIndex = 7,
	})
	local echelle = Instance.new("UIScale")
	echelle.Scale = 0.86
	echelle.Parent = fl
	local aura = arrondi(cadre(fl, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(11, 14), Size = UDim2.fromOffset(22, 22),
		BackgroundColor3 = Color3.fromRGB(255, 96, 24), BackgroundTransparency = 1, ZIndex = 1,
	}), 11)
	local couches = {}
	local defs = { { 11, 22, 17, 2 }, { 11, 21, 14, 3 }, { 11, 19.8, 9.5, 4 }, { 11, 18.8, 5.2, 5 } }
	for idx, df in ipairs(defs) do
		local cx, bas, d, z = df[1], df[2], df[3], df[4]
		local rond = arrondi(cadre(fl, {
			AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(cx, bas),
			Size = UDim2.fromOffset(d, d), BackgroundColor3 = PALETTES_FLAMME[1].couleurs[idx], ZIndex = z,
		}), math.ceil(d / 2))
		local c = d * 0.58
		local pointe = cadre(fl, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx + d * 0.03, bas - d * 0.78),
			Size = UDim2.fromOffset(c, c), Rotation = 38, BackgroundColor3 = PALETTES_FLAMME[1].couleurs[idx], ZIndex = z,
		})
		table.insert(couches, { rond = rond, pointe = pointe, basePos = pointe.Position, taille = c })
	end
	local pill = arrondi(cadre(fl, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(11, 20),
		Size = UDim2.fromOffset(0, 13), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = PALETTES_FLAMME[1].pillFond, ZIndex = 6,
	}), 6)
	do
		local minP = Instance.new("UISizeConstraint")
		minP.MinSize = Vector2.new(18, 13)
		minP.Parent = pill
		local padP = Instance.new("UIPadding")
		padP.PaddingLeft = UDim.new(0, 4)
		padP.PaddingRight = UDim.new(0, 4)
		padP.Parent = pill
		local layP = Instance.new("UIListLayout")
		layP.HorizontalAlignment = Enum.HorizontalAlignment.Center
		layP.VerticalAlignment = Enum.VerticalAlignment.Center
		layP.Parent = pill
	end
	local pillBord = contour(pill, 1.3, Color3.new(0, 0, 0), 0.05)
	local txt = texte(pill, {
		Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X,
		Text = "", Font = F.titre, TextSize = 9, TextStrokeTransparency = 0.35, ZIndex = 7,
	})
	return {
		cadre = fl, echelle = echelle, aura = aura, couches = couches,
		pill = pill, pillBord = pillBord, txt = txt,
		palier = 1, phase = math.random() * 10, prochaine = os.clock() + 0.2,
	}
end

local function etincelleFlamme(fl, palier)
	local chaud = math.random() < (palier >= 3 and 0.65 or 0.5)
	local taille = palier >= 3 and math.random(3, 4) or 3
	local e = arrondi(cadre(fl.cadre, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(11 + math.random(-3, 3), 4),
		Size = UDim2.fromOffset(taille, taille),
		BackgroundColor3 = chaud and Color3.fromRGB(255, 224, 90) or Color3.fromRGB(255, 92, 32), ZIndex = 8,
	}), 2)
	TweenService:Create(e, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Position = UDim2.fromOffset(11 + math.random(-7, 7), -7 - math.random(0, 5)),
		Size = UDim2.fromOffset(1, 1), BackgroundTransparency = 1,
	}):Play()
	Debris:AddItem(e, 0.5)
end

local function eclatCouronne(parent, intensite)
	local n = intensite or 7
	for i = 1, n do
		local t = math.random(4, 6)
		local sp = cadre(parent, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 4, 0, -4),
			Size = UDim2.fromOffset(t, t), Rotation = 45,
			BackgroundColor3 = (i % 2 == 0) and TOP_PAL.orClair or TOP_PAL.orVif, ZIndex = 9,
		})
		contour(sp, 0.8, Color3.fromRGB(130, 68, 8), 0.15)
		local a = math.rad(-165 + (i - 1) * (150 / math.max(1, n - 1)) + math.random(-10, 10))
		local dist = math.random(14, 24)
		TweenService:Create(sp, TweenInfo.new(0.42, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Position = UDim2.new(0, 4 + math.cos(a) * dist, 0, -4 + math.sin(a) * dist),
			Size = UDim2.fromOffset(1, 1), Rotation = 135, BackgroundTransparency = 1,
		}):Play()
		local st = sp:FindFirstChildOfClass("UIStroke")
		if st then TweenService:Create(st, TweenInfo.new(0.42), { Transparency = 1 }):Play() end
		Debris:AddItem(sp, 0.46)
	end
end

local function balayerEclat(t)
	if not t.eclat or not t.eclat.Parent then return end
	t.eclat.Position = UDim2.new(-0.45, 0, 0.5, 0)
	t.eclat.BackgroundTransparency = 0.28
	TweenService:Create(t.eclat, TweenInfo.new(0.46, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Position = UDim2.new(1.5, 0, 0.5, 0), BackgroundTransparency = 0.55,
	}):Play()
end

local function remplirAvatar(t, s)
	t.avatarBox:ClearAllChildren()
	t.lettre = false
	local joueurU = s.u and Players:GetPlayerByUserId(s.u)
	local teteJoueur = joueurU and joueurU.Character and copieTeteBot("u" .. s.u, joueurU.Character)
	if teteJoueur then
		vueTeteBot(t.avatarBox, teteJoueur, "u" .. s.u)
	elseif s.u then
		t.lettre = true
		local img = Instance.new("ImageLabel")
		img.Size = UDim2.fromScale(1, 1)
		img.BackgroundTransparency = 1
		img.Parent = t.avatarBox
		arrondi(img, 6)
		if photos[s.u] then
			img.Image = photos[s.u]
		else
			task.spawn(function()
				local ok, image = pcall(function()
					return Players:GetUserThumbnailAsync(s.u, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size100x100)
				end)
				if ok then
					photos[s.u] = image
					if img.Parent then img.Image = image end
				end
			end)
		end
	else
		local modeleTete = copieTeteBot(tostring(s.n))
		if modeleTete then
			vueTeteBot(t.avatarBox, modeleTete, tostring(s.n))
		else
			t.lettre = true
			texte(t.avatarBox, { Size = UDim2.fromScale(1, 1), Text = string.upper(string.sub(tostring(s.n), 1, 1)), Font = F.titre, TextSize = 22, TextColor3 = THEME.gris })
		end
	end
end

local function majFlammeCarte(t, sv)
	local fl = t.flamme
	local actif = sv >= 2
	fl.cadre.Visible = actif
	if not actif then
		t.serieVal = sv
		return
	end
	local palier = (sv >= 6 and 3) or (sv >= 4 and 2) or 1
	local p = PALETTES_FLAMME[palier]
	fl.palier = palier
	fl.txt.Text = "x" .. tostring(sv)
	fl.txt.TextColor3 = p.pillTexte
	fl.pill.BackgroundColor3 = p.pillFond
	fl.pillBord.Color = p.pillBord
	fl.aura.BackgroundTransparency = p.auraTrans
	for idx, couche in ipairs(fl.couches) do
		local col = p.couleurs[idx]
		couche.rond.BackgroundColor3 = col
		couche.pointe.BackgroundColor3 = col
	end
	if sv > (t.serieVal or 0) then
		fl.echelle.Scale = p.echelle * 1.52
		TweenService:Create(fl.echelle, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = p.echelle }):Play()
		for _ = 1, (palier >= 2 and 4 or 2) do etincelleFlamme(fl, palier) end
	else
		fl.echelle.Scale = p.echelle
	end
	t.serieVal = sv
end

local function cleDe(s)
	return (s.u and ("u" .. tostring(s.u))) or ("n" .. tostring(s.n))
end

-- rang AFFICHÉ du i-ème du classement : mêmes kills et mêmes morts = même rang (au début, tout le monde est 1er)
function H.rangDe(sc, i)
	local s = sc[i]
	local k, m = tonumber(s.k) or 0, tonumber(s.m) or 0
	while i > 1 and (tonumber(sc[i - 1].k) or 0) == k and (tonumber(sc[i - 1].m) or 0) == m do i -= 1 end
	return i
end

-- couleur du « #N » dans le coin de la tuile : or / argent / bronze pour le podium, blanc ensuite
function H.couleurRang(r)
	return (r == 1 and TOP_PAL.orVif) or (r == 2 and TOP_PAL.argent) or (r == 3 and TOP_PAL.bronze) or Color3.new(1, 1, 1)
end

function H.contourTexte(t, ep)
	local st = Instance.new("UIStroke")
	st.Thickness = ep
	st.LineJoinMode = Enum.LineJoinMode.Round
	st.Parent = t
	return st
end

-- SABLIER dessiné (2 caps + 2 triangles pointe contre pointe : moitiés de carrés tournés de 45°, coupées)
function H.sablier(parent, couleur, z)
	local s = cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(16, 22), BackgroundTransparency = 1, ZIndex = z })
	local morceaux = {}
	local function piece(f) table.insert(morceaux, f) return f end
	piece(arrondi(cadre(s, { Size = UDim2.fromOffset(16, 3), BackgroundColor3 = couleur, ZIndex = z }), 1))
	piece(arrondi(cadre(s, { Position = UDim2.fromOffset(0, 19), Size = UDim2.fromOffset(16, 3), BackgroundColor3 = couleur, ZIndex = z }), 1))
	for i, y in ipairs({ 3, 12 }) do
		local zone = cadre(s, { Position = UDim2.fromOffset(1, y), Size = UDim2.fromOffset(14, 7), BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = z })
		piece(cadre(zone, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(7, i == 1 and 0 or 7),
			Size = UDim2.fromOffset(9.9, 9.9), Rotation = 45, BackgroundColor3 = couleur, ZIndex = z,
		}))
	end
	piece(cadre(s, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(8, 11), Size = UDim2.fromOffset(2, 3), BackgroundColor3 = couleur, ZIndex = z }))
	return s, morceaux
end

-- une TUILE (un joueur) : tête sur fond rouge / bleu, kills au-dessus, rang en bas à droite, flamme en bas à gauche
function H.creerTuile(s)
	local T = H.T
	local t = { source = s, lettre = false, serieVal = 0, killPopFin = 0, haloAnimFin = 0 }
	t.f = cadre(UI.haut, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(T, T), BackgroundTransparency = 1, ZIndex = 5 })
	t.echelle = Instance.new("UIScale")
	t.echelle.Parent = t.f
	t.halo = arrondi(cadre(t.f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 12, 1, 12), BackgroundColor3 = TOP_PAL.orVif, BackgroundTransparency = 1, ZIndex = 1 }), 11)
	t.corps = arrondi(cadre(t.f, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 2 }), 6)
	t.fondGrad = Instance.new("UIGradient")
	t.fondGrad.Rotation = 90
	t.fondGrad.Parent = t.corps
	t.trait = contour(t.corps, 2, TOP_PAL.encre, 0)
	t.trait.LineJoinMode = Enum.LineJoinMode.Round
	t.traitGrad = Instance.new("UIGradient")
	t.traitGrad.Parent = t.trait
	t.clip = arrondi(cadre(t.corps, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 3 }), 6)
	-- lumière douce derrière la tête (le fond « rideau » éclairé au centre de la référence)
	local lum = arrondi(cadre(t.clip, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.4), Size = UDim2.fromScale(0.86, 0.78), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.84, ZIndex = 1 }), 20)
	local gl = Instance.new("UIGradient")
	gl.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(1, 1) })
	gl.Parent = lum
	t.avatarBox = cadre(t.clip, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2 })
	-- reflet de verre en haut de la tuile
	local reflet = cadre(t.clip, { Size = UDim2.fromScale(1, 0.42), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 4 })
	local gr = Instance.new("UIGradient")
	gr.Rotation = 90
	gr.Transparency = NumberSequence.new(0.84, 1)
	gr.Parent = reflet
	t.flash = cadre(t.clip, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, ZIndex = 5 })
	t.eclat = cadre(t.clip, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(-0.5, 0, 0.5, 0), Size = UDim2.new(0, 13, 1.9, 0), Rotation = 24, BackgroundColor3 = TOP_PAL.orClair, BackgroundTransparency = 1, ZIndex = 6 })
	t.k = texte(t.f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, 0), Size = UDim2.fromOffset(64, 23), Text = "0", Font = F.titre, TextSize = 22, TextColor3 = JAUNE_KILLS, ZIndex = 8 })
	H.contourTexte(t.k, 2.6)
	t.kEch = Instance.new("UIScale")
	t.kEch.Parent = t.k
	t.rang = texte(t.f, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, 7, 1, 5), Size = UDim2.fromOffset(40, 18), Text = "#1", Font = F.titre, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 9 })
	H.contourTexte(t.rang, 2.2)
	t.rangEch = Instance.new("UIScale")
	t.rangEch.Parent = t.rang
	t.flamme = creerFlammeCarte(t.f)
	t.flamme.cadre.AnchorPoint = Vector2.new(0.5, 0.5)
	t.flamme.cadre.Position = UDim2.new(0, 4, 1, -7)
	t.couronne = creerCouronne(t.f)
	t.couronne.basePos = UDim2.new(0, -4, 0, 4) -- posée sur le coin de la tuile, loin du chiffre des kills
	t.couronne.cadre.Position = t.couronne.basePos
	remplirAvatar(t, s)
	return t
end

-- style d'une tuile : le 1er (cadre doré qui tourne + halo + couronne), toi (fond bleu, cadre blanc), les autres
function H.styler(t, leader, estMoi)
	local cle = (leader and "L" or "-") .. (estMoi and "M" or "-")
	if t.style == cle then return end
	t.style = cle
	t.leader = leader
	t.fondGrad.Color = estMoi and H.fondMoi or H.fondAutre
	if leader then
		t.trait.Thickness = 3
		t.trait.Color = Color3.new(1, 1, 1)
		t.traitGrad.Color = H.bordOr
		t.halo.BackgroundTransparency = 0.64
	else
		t.trait.Thickness = estMoi and 2.4 or 2
		t.trait.Color = estMoi and Color3.new(1, 1, 1) or TOP_PAL.encre
		t.traitGrad.Color = H.neutre
		t.traitGrad.Rotation = 0
		t.halo.BackgroundTransparency = 1
	end
	t.couronne.cadre.Visible = leader
end

-- +N kills : le chiffre saute (blanc -> jaune), la tuile pulse ; pour toi un « +1 » s'envole
function H.popKills(t, delta, estMoi)
	t.killPopFin = os.clock() + 0.38
	t.kEch.Scale = estMoi and 1.7 or 1.45
	TweenService:Create(t.kEch, TweenInfo.new(estMoi and 0.34 or 0.26, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	t.k.TextColor3 = Color3.new(1, 1, 1)
	TweenService:Create(t.k, TweenInfo.new(0.28, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { TextColor3 = JAUNE_KILLS }):Play()
	t.echelle.Scale = estMoi and 1.12 or 1.06
	TweenService:Create(t.echelle, TweenInfo.new(0.26, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	t.flash.BackgroundTransparency = estMoi and 0.45 or 0.65
	TweenService:Create(t.flash, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	balayerEclat(t)
	if estMoi then
		local plus = texte(t.f, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 26, 0, -14), Size = UDim2.fromOffset(34, 16),
			Text = "+" .. tostring(math.max(1, delta or 1)), Font = F.titre, TextSize = 14, TextColor3 = TOP_PAL.cyanClair, ZIndex = 10,
		})
		local ps = H.contourTexte(plus, 1.8)
		TweenService:Create(plus, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.new(0.5, 30, 0, -32), TextTransparency = 1 }):Play()
		TweenService:Create(ps, TweenInfo.new(0.45), { Transparency = 1 }):Play()
		Debris:AddItem(plus, 0.5)
	end
end

-- PRISE DE LA 1RE PLACE : la couronne tombe sur la tuile, flash blanc, la tuile claque, onde de choc et éclats dorés
function H.animTrone(t, moi)
	local cr = t.couronne
	cr.cadre.Visible = true
	cr.animFin = os.clock() + 0.46
	cr.echelle.Scale = 0.15
	cr.cadre.Rotation = cr.baseRot - 26
	cr.cadre.Position = cr.basePos + UDim2.fromOffset(0, -18)
	TweenService:Create(cr.echelle, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TweenService:Create(cr.cadre, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = cr.baseRot, Position = cr.basePos }):Play()
	t.haloAnimFin = os.clock() + 0.55
	t.halo.BackgroundColor3 = TOP_PAL.orClair
	t.halo.BackgroundTransparency = 0.15
	TweenService:Create(t.halo, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundColor3 = TOP_PAL.orVif, BackgroundTransparency = 0.64 }):Play()
	t.echelle.Scale = moi and 1.32 or 1.22
	TweenService:Create(t.echelle, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	t.flash.BackgroundTransparency = 0.05
	TweenService:Create(t.flash, TweenInfo.new(0.38, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	eclatCouronne(t.f, moi and 11 or 8)
	balayerEclat(t)
	local onde = arrondi(cadre(t.f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 1 }), 12)
	local st = contour(onde, moi and 4 or 3, TOP_PAL.orVif, 0)
	TweenService:Create(onde, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.new(1, 46, 1, 46) }):Play()
	TweenService:Create(st, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Transparency = 1, Thickness = 0.5 }):Play()
	Debris:AddItem(onde, 0.55)
	t.kEch.Scale = 1.5
	TweenService:Create(t.kEch, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	t.killPopFin = os.clock() + 0.36
end

-- TON rang change : le « #N » saute ; la tuile flashe en blanc si tu montes, en rouge si tu descends
function H.animRang(t, monte)
	t.rangEch.Scale = monte and 1.7 or 1.35
	TweenService:Create(t.rangEch, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	if not monte then
		t.flash.BackgroundColor3 = TOP_PAL.rouge
		t.flash.BackgroundTransparency = 0.35
		local tw = TweenService:Create(t.flash, TweenInfo.new(0.42, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 })
		tw.Completed:Once(function() t.flash.BackgroundColor3 = Color3.new(1, 1, 1) end)
		tw:Play()
	end
end

-- ÉVÉNEMENT (« NEW LEADER », « YOU TOOK THE LEAD », « 30 SECONDS LEFT »...) : il prend la place du sous-titre sous le
-- chrono (comme dans la référence), saute, puis le sous-titre revient ; un nouveau remplace l'ancien
function H.evenement(txt, couleur, fort)
	if not UI.haut.Visible then return end
	H.jeton = (H.jeton or 0) + 1
	local jeton = H.jeton
	H.sous.Text = txt
	H.sous.TextColor3 = couleur
	H.sous.TextSize = fort and 17 or 15
	H.sousEch.Scale = 1.7
	TweenService:Create(H.sousEch, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	task.delay(fort and 2.2 or 1.7, function()
		if H.jeton ~= jeton then return end
		H.sous.Text = H.SOUS
		H.sous.TextColor3 = Color3.new(1, 1, 1)
		H.sous.TextSize = 13
		H.sousEch.Scale = 0.8
		TweenService:Create(H.sousEch, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end)
end

-- placement + contenu de toutes les tuiles à partir du classement (attribut « Scores » du serveur, déjà trié)
local function majClassement()
	local sc = S.scores or {}
	local topK = sc[1] and (tonumber(sc[1].k) or 0) or 0
	local actif = topK > 0 -- pas de 1er (ni couronne) tant que personne n'a tué
	local monIdx
	for i, s in ipairs(sc) do
		if s.u == joueur.UserId then
			monIdx = i
			break
		end
	end
	local liste = {}
	for i = 1, math.min(5, #sc) do
		table.insert(liste, { s = sc[i], rang = H.rangDe(sc, i), moi = (i == monIdx), leader = actif and i == 1 })
	end
	local apart = not monIdx or monIdx > 5
	if apart then
		local moi = monIdx and sc[monIdx] or { n = joueur.DisplayName, u = joueur.UserId, k = 0, m = 0, s = 0 }
		table.insert(liste, { s = moi, rang = monIdx and H.rangDe(sc, monIdx) or (#sc + 1), moi = true, apart = (#liste > 0) })
	end
	local n = #liste
	local largeur = n * H.T + (n - 1) * (H.PAS - H.T) + ((apart and n > 1) and H.SEP or 0)
	local x = 260 - largeur / 2 + H.T / 2
	local gardees, maTuile = {}, nil
	for _, e in ipairs(liste) do
		if e.apart then
			x += H.SEP
			H.trait.Position = UDim2.fromOffset(x - (H.PAS + H.SEP) / 2, H.Y_TUILE)
		end
		local cle = cleDe(e.s)
		local t = H.tuiles[cle]
		local pos = UDim2.fromOffset(x, H.Y_TUILE)
		if not t then
			t = H.creerTuile(e.s)
			t.cle = cle
			t.f.Position = pos
			if H.pret then
				t.echelle.Scale = 0.3
				TweenService:Create(t.echelle, TweenInfo.new(0.26, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			end
		elseif t.f.Position ~= pos then
			TweenService:Create(t.f, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = pos }):Play()
		end
		t.source = e.s
		H.styler(t, e.leader, e.moi)
		local kills = tonumber(e.s.k) or 0
		t.k.Text = tostring(kills)
		if t.kills and kills > t.kills then H.popKills(t, kills - t.kills, e.moi) end
		t.kills = kills
		t.rang.Text = "#" .. tostring(e.rang)
		t.rang.TextColor3 = H.couleurRang(e.rang)
		t.rang.Visible = actif -- (avant le 1er kill tout le monde est à égalité : pas cinq « #1 » dorés)
		majFlammeCarte(t, tonumber(e.s.s) or 0)
		gardees[cle] = t
		if e.moi then maTuile = t end
		x += H.PAS
	end
	for cle, t in pairs(H.tuiles) do
		if not gardees[cle] then
			TweenService:Create(t.echelle, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.2 }):Play()
			Debris:AddItem(t.f, 0.18)
		end
	end
	H.tuiles = gardees
	H.trait.Visible = apart and n > 1
	-- ton ÉCART sous ta tuile : ton retard sur le 1er (« -6 », rouge), ton avance si tu es 1er (« +3 », or), « TIED »
	local monK = maTuile and maTuile.kills or 0
	local k2 = sc[2] and (tonumber(sc[2].k) or 0) or 0
	if actif and maTuile then
		H.ecart.Parent = maTuile.f
		if monIdx == 1 then
			local tie = (#sc > 1 and topK == k2)
			H.ecart.Text = tie and "TIED" or ("+" .. tostring(topK - k2))
			H.ecart.TextColor3 = TOP_PAL.orVif
		else
			local d = monK - topK
			H.ecart.Text = (d < 0) and tostring(d) or "TIED"
			H.ecart.TextColor3 = (d < 0) and TOP_PAL.rougeClair or TOP_PAL.orVif
		end
		H.ecart.Visible = true
	else
		H.ecart.Visible = false
	end
	-- prise de la 1re place / changement de TON rang (pas d'animation au tout premier affichage)
	local cleL = actif and cleDe(sc[1]) or nil
	local rangAff = monIdx and H.rangDe(sc, monIdx)
	local moiLeader = actif and monIdx == 1
	if H.pret then
		if cleL and cleL ~= H.cleLeader then
			local tL = H.tuiles[cleL]
			if tL then H.animTrone(tL, moiLeader) end
			if moiLeader then
				H.evenement("YOU TOOK THE LEAD", TOP_PAL.orVif, true)
				if UI.haut.Visible then
					-- juste après le son du kill (jamais par-dessus) : un « ding » clair + un éclat
					task.delay(0.16, function()
						jouerSon("niveauDing", nil, 0.75, 1.18)
						jouerSon("niveauEclat", nil, 0.55, 1.1)
					end)
				end
			elseif H.cleLeader == H.moiCle then
				H.evenement("LEAD LOST", TOP_PAL.rougeClair, false)
			elseif H.cleLeader == nil then
				H.evenement("FIRST BLOOD", TOP_PAL.orVif, false)
			else
				H.evenement("NEW LEADER", TOP_PAL.orVif, false)
			end
		end
		if rangAff and H.monRang and rangAff ~= H.monRang and maTuile then
			H.animRang(maTuile, rangAff < H.monRang)
		end
	end
	H.cleLeader = cleL
	H.monRang = rangAff
	H.pret = true
end

-- CHRONO (chaque image) : la fin vient du serveur (attribut « Fin », la même heure pour tout le monde)
local function majChrono(now)
	local fin = ReplicatedStorage:GetAttribute("Fin") or 0
	local enMatch = ReplicatedStorage:GetAttribute("Etat") == "Match" and fin > 0
	local reste = enMatch and math.max(0, fin - workspace:GetServerTimeNow()) or 0
	local sec = math.ceil(reste)
	if sec ~= H.sec then
		local avant = H.sec
		H.sec = sec
		H.chrono.Text = string.format("%d:%02d", sec // 60, sec % 60)
		if enMatch and avant and sec < avant then
			if sec >= 1 and sec <= 10 then -- 10 dernières secondes : le chrono saute et fait « tic »
				H.chronoEch.Scale = (sec <= 3) and 1.3 or 1.16
				TweenService:Create(H.chronoEch, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
				jouerSon("chronoTic", nil, (sec <= 3) and 1.6 or 1, (sec <= 3) and 1.22 or 1)
			elseif sec == 30 then
				H.evenement("30 SECONDS LEFT", TOP_PAL.rougeClair, false)
				jouerSon("chronoTic", nil, 1.4, 0.9)
			elseif sec == 60 then
				H.evenement("1 MINUTE LEFT", Color3.new(1, 1, 1), false)
			end
		end
	end
	-- 30 dernières secondes : le chrono (et le sablier) passent au ROUGE et pulsent (plus vite à la fin)
	local urgent = enMatch and sec <= 30
	if urgent then
		local p = 0.5 + 0.5 * math.sin(now * ((sec <= 10) and 9 or 5.5))
		local c = TOP_PAL.rouge:Lerp(Color3.fromRGB(255, 150, 70), p * 0.45)
		H.chrono.TextColor3 = c
		for _, f in ipairs(H.sablierBlanc) do f.BackgroundColor3 = c end
	elseif H.urgent then
		H.chrono.TextColor3 = Color3.new(1, 1, 1)
		for _, f in ipairs(H.sablierBlanc) do f.BackgroundColor3 = Color3.new(1, 1, 1) end
	end
	H.urgent = urgent
end

local function majAvatarsManquants()
	for _, t in pairs(H.tuiles) do
		local s = t.lettre and t.source
		if s then
			local jU = s.u and Players:GetPlayerByUserId(s.u)
			if (not s.u and copieTeteBot(tostring(s.n))) or (jU and jU.Character and jU.Character:FindFirstChild("Head")) then
				remplirAvatar(t, s)
			end
		end
	end
end

-- construction : sablier + chrono (blancs à contour noir) centrés ensemble, sous-titre, trait avant TA tuile, écart
do
	local ligne = cadre(UI.haut, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(260, 16), Size = UDim2.fromOffset(240, 32), BackgroundTransparency = 1, ZIndex = 6 })
	local lay = Instance.new("UIListLayout")
	lay.FillDirection = Enum.FillDirection.Horizontal
	lay.HorizontalAlignment = Enum.HorizontalAlignment.Center
	lay.VerticalAlignment = Enum.VerticalAlignment.Center
	lay.SortOrder = Enum.SortOrder.LayoutOrder
	lay.Padding = UDim.new(0, 8)
	lay.Parent = ligne
	H.chronoEch = Instance.new("UIScale")
	H.chronoEch.Parent = ligne
	local boite = cadre(ligne, { Size = UDim2.fromOffset(18, 24), BackgroundTransparency = 1, LayoutOrder = 1, ZIndex = 6 })
	local noir = H.sablier(boite, Color3.new(0, 0, 0), 6)
	local en = Instance.new("UIScale")
	en.Scale = 1.24
	en.Parent = noir
	local _, blancs = H.sablier(boite, Color3.new(1, 1, 1), 7)
	H.sablierBlanc = blancs
	H.chrono = texte(ligne, { Size = UDim2.fromOffset(0, 32), AutomaticSize = Enum.AutomaticSize.X, Text = "0:00", Font = F.titre, TextSize = 28, LayoutOrder = 2, ZIndex = 7 })
	H.contourTexte(H.chrono, 2.6)
	H.sous = texte(UI.haut, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(260, 38), Size = UDim2.fromOffset(440, 16), Text = H.SOUS, Font = F.titre, TextSize = 13, ZIndex = 6 })
	H.contourTexte(H.sous, 1.8)
	H.sousEch = Instance.new("UIScale")
	H.sousEch.Parent = H.sous
	H.trait = arrondi(cadre(UI.haut, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(2, 40), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.45, Visible = false, ZIndex = 4 }), 1)
	H.ecart = texte(UI.haut, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 1, 12), Size = UDim2.fromOffset(60, 16), Text = "", Font = F.titre, TextSize = 14, Visible = false, ZIndex = 9 })
	H.contourTexte(H.ecart, 2)
end

-- animations vivantes : chrono, cadre doré qui tourne, couronne du 1er, reflets, flammes de série
RunService.Heartbeat:Connect(function()
	if not UI.haut.Visible then return end
	local now = os.clock()
	majChrono(now)
	for _, t in pairs(H.tuiles) do
		if t.leader then
			t.traitGrad.Rotation = (now * 78) % 360
			-- (2026-12-10 soir) la couronne du 1er reste immobile (plus de dandinement ni d'étoile qui scintille)
			if now >= (t.haloAnimFin or 0) then
				t.halo.BackgroundTransparency = 0.62 + 0.1 * math.sin(now * 2.8)
			end
			if now >= H.prochainReflet then
				H.prochainReflet = now + 3.2
				balayerEclat(t)
			end
		end
		if now >= (t.killPopFin or 0) and t.kEch.Scale ~= 1 then t.kEch.Scale = 1 end
		local fl = t.flamme
		if fl.cadre.Visible then
			local p = PALETTES_FLAMME[fl.palier] or PALETTES_FLAMME[1]
			local temps = now + fl.phase
			for kIdx, couche in ipairs(fl.couches) do
				local ang = temps * p.vitesse - kIdx * 0.58
				local s = math.sin(ang)
				couche.pointe.Rotation = 38 + s * (8 * p.amp)
				couche.pointe.Position = couche.basePos + UDim2.fromOffset(s * 1.1 * p.amp, -math.abs(math.sin(ang * 0.72 + 1)) * 1.1 * p.amp)
				local dim = couche.taille * (1 + 0.09 * p.amp * math.sin(temps * (p.vitesse * 1.45) - kIdx))
				couche.pointe.Size = UDim2.fromOffset(dim, dim)
			end
			if fl.palier >= 2 then
				fl.aura.BackgroundTransparency = p.auraTrans + 0.12 * math.sin(now * (fl.palier >= 3 and 9 or 5.5))
			end
			if now >= fl.prochaine then
				fl.prochaine = now + p.rythmeEtincelle * (0.75 + math.random() * 0.5)
				etincelleFlamme(fl, fl.palier)
			end
		end
	end
end)

ReplicatedStorage:GetAttributeChangedSignal("Carte"):Connect(function() -- nouvelle partie : classement neuf
	H.ecart.Parent = UI.haut
	H.ecart.Visible = false
	for _, t in pairs(H.tuiles) do t.f:Destroy() end
	H.tuiles = {}
	H.cleLeader, H.monRang, H.pret, H.sec = nil, nil, false, nil
	H.jeton = (H.jeton or 0) + 1
	H.sous.Text = H.SOUS
	H.sous.TextColor3 = Color3.new(1, 1, 1)
	H.sous.TextSize = 13
end)

local function lireScores()
	H.majScores = os.clock() -- (la boucle des portraits attend le calme)
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Scores") or "[]") end)
	S.scores = (ok and type(t) == "table") and t or {}
	if UI.tableau.Visible then majTableau() end
	majClassement()
end
ReplicatedStorage:GetAttributeChangedSignal("Scores"):Connect(lireScores)
lireScores()
TOP_HUD.majAvatars = majAvatarsManquants
-- portraits préparés (voir S.vuesTetes) : pendant une partie, toutes les 0,5 s, les persos présents depuis au moins
-- 2 s (apparence chargée) qui n'ont pas encore de portrait prêt en reçoivent un, UN PAR IMAGE
task.spawn(function()
	local vus = setmetatable({}, { __mode = "k" }) -- perso -> première fois vu
	while true do
		task.wait(0.5)
		if S.enArene and ReplicatedStorage:GetAttribute("Etat") == "Match" then
			local now = os.clock()
			local persos = {}
			local dossier = workspace:FindFirstChild("ArenaBots")
			if dossier then
				for _, m in ipairs(dossier:GetChildren()) do
					if m:IsA("Model") then table.insert(persos, { cle = m.Name, perso = nil, modele = m }) end
				end
			end
			for _, pl in ipairs(Players:GetPlayers()) do
				if pl.Character and pl:GetAttribute("EnArene") then
					table.insert(persos, { cle = "u" .. pl.UserId, perso = pl.Character, modele = pl.Character })
				end
			end
			for _, e in ipairs(persos) do
				vus[e.modele] = vus[e.modele] or now
				-- (au calme seulement : jamais dans la seconde et demie qui suit un kill ; et pas pour ceux qui sont déjà
				-- affichés en haut, leur portrait est dans leur tuile)
				local cleTuile = e.perso and e.cle or ("n" .. e.cle)
				if os.clock() - (H.majScores or 0) > 1.5 and not H.tuiles[cleTuile]
					and not S.vuesTetes[e.cle] and now - vus[e.modele] >= 2 and e.modele:FindFirstChild("Head") then
					local ok, tete = pcall(copieTeteBot, e.cle, e.perso)
					if ok and tete then
						local okV, vp = pcall(vueTeteBot, nil, tete)
						if okV and vp then S.vuesTetes[e.cle] = { vp = vp, modele = tete } end
					end
					task.wait() -- un portrait par image
				end
			end
		end
	end
end)
end

---------------------------------------------------------------------------
-- VUE FPS (arme + bras)
---------------------------------------------------------------------------
-- ranger = true : l'arme actuelle n'est pas effacée d'un coup, elle descend hors de l'écran (rangement)
local function detruireVue(ranger)
	local function effacerSortante()
		if S.vueSortante then
			if animsSkins and animsSkins.nettoyer then pcall(animsSkins.nettoyer, S.vueSortante) end
			S.vueSortante.modele:Destroy()
			S.vueSortante = nil
		end
	end
	if not ranger then effacerSortante() end
	if S.vue then
		if animsSkins and animsSkins.nettoyer then pcall(animsSkins.nettoyer, S.vue) end
		if ranger and S.vue.aDejaBouge then
			effacerSortante()
			S.vue.sortieDebut = os.clock()
			S.vueSortante = S.vue
		else
			S.vue.modele:Destroy()
		end
		S.vue = nil
	end
	S.geste = nil
end

local function nouveauRessort()
	return { p = Vector3.zero, v = Vector3.zero, a = Vector3.zero, w = Vector3.zero }
end

local function construireVue(outil)
	-- le couteau sort TOUT DE SUITE (comme la vidéo du user) : l'arme d'avant disparaît d'un coup, sans descendre
	detruireVue(outil.Name ~= "Knife")
	if not S.enArene and not S.vitrine then return end -- (LOBBY v4) S.vitrine : vitrine d'armes du lobby (ReplicatedStorage.ServiceVitrine)
	local modele = S.couleurs.modele(outil.Name, tostring(outil:GetAttribute("Skin"))) or outil
	local handle = modele:FindFirstChild("Handle")
	if not handle then return end
	local m = Instance.new("Model")
	m.Name = "ArenaVueArme"
	local parts = {}
	local bout, poignee, compteurEcran
	local estRGX = (outil.Name == "Sheriff") and (modele:GetAttribute("EstRGX") == true or (modele:FindFirstChild("Aile_Gauche", true) ~= nil and modele:FindFirstChild("Shroud_Haut", true) ~= nil))
	local accentRGX = modele:GetAttribute("AccentRGX") or Color3.fromRGB(43, 255, 110)
	local reflets, brillants, eclats = {}, {}, {}
	-- le couteau est tourné dans la main (voir COUTEAU_ROT) ; le Sheriff garde son orientation
	local rotModele = (outil.Name == "Knife") and COUTEAU_ROT or CFrame.new()
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				-- on garde les repères et la texture de la lame (SurfaceAppearance)
				if not (ch:IsA("Attachment") or ch:IsA("SurfaceAppearance")) then ch:Destroy() end
			end
			c.Anchored = true
			c.CanCollide = false
			c.CanQuery = false
			c.CanTouch = false
			c.CastShadow = false
			c.Size = c.Size * ECHELLE_VUE
			for _, att in ipairs(c:GetChildren()) do
				if att:IsA("Attachment") then att.Position = att.Position * ECHELLE_VUE end
			end
			c.Parent = m
			local o = rotModele * handle.CFrame:ToObjectSpace(p.CFrame)
			-- LAME SANS POINTS NOIRS (le user, 2026-12-06 : « les traits noirs sur la lame sont très bizarres ») :
			-- la lame = Teinte_Lame + bandes Poli_Biseau / Clair_Fil / Poli_ContreTranchant collées bord à bord. Aux
			-- jointures il reste des fentes plus fines qu'un pixel : on y voit le décor et le contour cartoon
			-- (Highlight) dessine un petit rond noir autour de chacune -> pointillés qui clignotent le long de la lame.
			-- On fait chevaucher les morceaux de < 1 pixel à l'écran : bandes un poil plus épaisses (devant la lame,
			-- pas de scintillement), plus hautes, et allongées seulement côté garde (la pointe, en -Z, ne bouge pas).
			-- (2026-12-31) pas pour un couteau à lui : ses morceaux se chevauchent déjà, l'étirement y OUVRAIT une fente.
			if outil.Name == "Knife" and not S.couteaux.FICHES[outil:GetAttribute("Profil") or ""] then
				if p.Name == "Teinte_Lame" then
					c.Size = c.Size * Vector3.new(1, 1.05, 1.012)
				elseif string.find(p.Name, "Poli", 1, true) or string.find(p.Name, "Clair", 1, true) then
					local kz = (p.Name == "Clair_Fil" and 1.05) or (p.Name == "Poli_ContreTranchant" and 1.08) or 1.03
					c.Size = c.Size * Vector3.new(1.04, 1.08, kz)
					o = o * CFrame.new(0, 0, (kz - 1) * p.Size.Z / 2)
				end
			end
			table.insert(parts, { p = c, o = o, nom = p.Name })
			if p.Name == "Compteur_Ecran" then
				compteurEcran = c
				if animsSkins and animsSkins.construireCompteur then
					-- (2026-12-09) l'écran affiche les KILLS À VIE de cette arme (famille du skin), plus la série persistante
					pcall(animsSkins.construireCompteur, c, accentRGX, animsSkins.killsArme and animsSkins.killsArme(joueur, outil:GetAttribute("Skin")) or 0)
				end
			end
			if p == handle then
				bout = c:FindFirstChild("Bout")
				poignee = c
			end
			-- reflets du soleil (bandes « Reflet_1..6 ») et acier poli qui s'éclaire quand le soleil tape
			local n = tonumber(string.match(p.Name, "Reflet_(%d+)"))
			if n then
				c.Transparency = 1
				c.Material = Enum.Material.Neon
				c.Color = Color3.new(1, 1, 1)
				-- 2026-12-06 nuit : le user ne veut plus les « petits traits blancs » quand il bouge = ces bandes qui
				-- s'allumaient en travers de la lame. Elles restent invisibles (la lueur douce Eclat_Lame est gardée).
			elseif string.find(p.Name, "Poli", 1, true) or string.find(p.Name, "Clair", 1, true) then
				table.insert(brillants, { p = c, couleur = c.Color, reflet = c.Reflectance })
			elseif string.find(p.Name, "Teinte", 1, true) then
				-- ÉCLAT : une copie blanche lumineuse de la lame, posée par-dessus, invisible au repos ;
				-- elle s'allume quand le soleil tape sur le plat de la lame ou quand la lame tourne vite
				local eclat = c:Clone()
				for _, ch in ipairs(eclat:GetChildren()) do ch:Destroy() end
				if eclat:IsA("MeshPart") then eclat.TextureID = "" end
				eclat.Name = "Eclat_Lame"
				eclat.Material = Enum.Material.Neon
				eclat.Color = Color3.fromRGB(255, 250, 245)
				eclat.Reflectance = 0
				eclat.Transparency = 1
				eclat.Size = c.Size * Vector3.new(1.35, 1.004, 1.004) -- un poil plus épaisse : pas de scintillement
				eclat.Parent = m
				table.insert(parts, { p = eclat, o = rotModele * handle.CFrame:ToObjectSpace(p.CFrame), nom = "Eclat_Lame" })
				table.insert(eclats, eclat)
			end
		end
	end
	local function piece(classe, taille, couleur, offset, nom)
		local p = Instance.new(classe)
		p.Size = taille * ECHELLE_VUE
		p.Color = couleur
		p.Material = Enum.Material.SmoothPlastic
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Parent = m
		table.insert(parts, { p = p, o = offset, nom = nom })
	end
	-- couleur de ton avatar (Body Colors)
	local perso = joueur.Character
	local peau = Color3.fromRGB(234, 184, 146)
	local couleurs = perso and perso:FindFirstChildOfClass("BodyColors")
	if couleurs then
		peau = couleurs.RightArmColor3
	else
		local mainReelle = perso and (perso:FindFirstChild("RightHand") or perso:FindFirstChild("Right Arm"))
		if mainReelle then peau = mainReelle.Color end
	end
	local couleurPoing = peau:Lerp(Color3.new(0, 0, 0), 0.18)
	-- BRAS façon low-poly (comme la capture) : gros avant-bras qui s'élargit vers le coude, poing qui tient l'arme.
	-- grip / versCoude sont en coordonnées CAMÉRA ; ref = position de base de l'arme (pour les convertir)
	-- BrasMesh (fait dans Blender, blender/couteau.py) : repère pris sur ses marqueurs Main / Coude / Haut
	local brasMesh = ReplicatedStorage:FindFirstChild("BrasMesh")
	local brasRepere, brasEchelle
	if brasMesh then
		local function trouver(n)
			for _, o in ipairs(brasMesh:GetDescendants()) do
				if o:IsA("BasePart") and string.find(o.Name, n, 1, true) then return o end
			end
		end
		local mMain, mCoude, mHaut = trouver("Marqueur_Main"), trouver("Marqueur_Coude"), trouver("Marqueur_Haut")
		if mMain and mCoude and mHaut then
			local z = (mCoude.Position - mMain.Position).Unit
			local y = mHaut.Position - mMain.Position
			y = (y - z * y:Dot(z)).Unit
			brasRepere = CFrame.fromMatrix(mMain.Position, y:Cross(z), y, z)
			brasEchelle = 4.8 / math.max(0.01, (mCoude.Position - mMain.Position).Magnitude)
		else
			brasMesh = nil
		end
	end
	-- opts (facultatif) : ech = épaisseur (1 = normal), L = longueur, roulis = rotation du bras sur son axe (rad)
	local function bras(ref, grip, versCoude, nom, avecPoing, opts)
		opts = opts or {}
		local ech = opts.ech or 1
		local W, H, E, L = 0.96 * ech, 0.93 * ech, 0.02 * ech, opts.L or 4.6 -- bloc carré façon bras Roblox
		local e = versCoude.Unit
		if brasMesh then
			-- le poing (marqueur Main) est sur la prise, l'avant-bras part vers le coude
			local cadre = ref:Inverse() * CFrame.lookAt(grip, grip - e, Vector3.new(0, 1, 0))
			if opts.roulis then cadre = cadre * CFrame.Angles(0, 0, opts.roulis) end
			-- opts sur le modèle 3D : épaisseur (X, Y) et longueur (Z, vers le coude ; le bout côté main ne bouge pas)
			local ez = (opts.L or 4.8) / 4.8
			local echV = Vector3.new(ech, ech, ez)
			for _, src in ipairs(brasMesh:GetDescendants()) do
				if src:IsA("BasePart") and not string.find(src.Name, "Marqueur", 1, true)
					and (avecPoing or not string.find(src.Name, "Poing", 1, true)) then
					local p = src:Clone()
					for _, ch in ipairs(p:GetChildren()) do ch:Destroy() end
					local loc = brasRepere:ToObjectSpace(src.CFrame)
					p.Size = src.Size * brasEchelle * ECHELLE_VUE * echV
					p.Color = peau
					p.Material = Enum.Material.SmoothPlastic
					if p:IsA("MeshPart") then p.TextureID = "" end
					p.Anchored = true
					p.CanCollide = false
					p.CanQuery = false
					p.CanTouch = false
					p.CastShadow = false
					p.Parent = m
					table.insert(parts, { p = p, o = cadre * CFrame.new(loc.Position * brasEchelle * echV) * loc.Rotation, nom = nom })
				end
			end
			return
		end
		local debut = grip + e * (avecPoing and 0.26 * ech or 0)
		local centre = debut + e * (L / 2)
		local o = ref:Inverse() * CFrame.lookAt(centre, centre - e, Vector3.new(0, 1, 0))
		if opts.roulis then o = o * CFrame.Angles(0, 0, opts.roulis) end
		piece("Part", Vector3.new(W, H, L), peau, o, nom)
		-- 4 biseaux : rien côté main, de plus en plus épais vers le coude
		piece("WedgePart", Vector3.new(W, E, L), peau, o * CFrame.new(0, H / 2 + E / 2, 0), nom)
		piece("WedgePart", Vector3.new(W, E, L), peau, o * CFrame.new(0, -(H / 2 + E / 2), 0) * CFrame.Angles(0, 0, math.pi), nom)
		piece("WedgePart", Vector3.new(H, E, L), peau, o * CFrame.new(W / 2 + E / 2, 0, 0) * CFrame.Angles(0, 0, -math.pi / 2), nom)
		piece("WedgePart", Vector3.new(H, E, L), peau, o * CFrame.new(-(W / 2 + E / 2), 0, 0) * CFrame.Angles(0, 0, math.pi / 2), nom)
		if avecPoing then
			piece("Part", Vector3.new(W * 0.92, H * 1.02, 0.5 * ech), couleurPoing, o * CFrame.new(0, 0, -L / 2 - 0.25 * ech), nom)
		end
	end
	-- chaque bras garde un COUDE FIXE hors de l'écran : quand la main tourne (coup, inspection...), seul le
	-- poignet tourne et l'avant-bras se réoriente vers le coude, au lieu de balayer l'écran devant la caméra
	local function brasAccroche(ref, grip, versCoude, nom, avecPoing, opts)
		local avant = #parts
		bras(ref, grip, versCoude, nom, avecPoing, opts)
		local e = versCoude.Unit
		local repos = ref:Inverse() * CFrame.lookAt(grip, grip - e, Vector3.new(0, 1, 0))
		local info = { grip = ref:PointToObjectSpace(grip), coude = grip + e * 3.5, versCoude = e * 3.5, refRot = ref.Rotation }
		for i = avant + 1, #parts do
			parts[i].loc = repos:Inverse() * parts[i].o
			parts[i].bras = info
			-- longueur visible du bras (de la prise jusqu'au bout du dernier morceau), pour savoir s'il sort de l'écran
			local c = ref * parts[i].o
			local s = parts[i].p.Size
			info.longueur = math.max(info.longueur or 0, (c.Position - grip):Dot(e) + math.max(s.X, s.Y, s.Z) / 2)
		end
		-- bras rallongé : on garde la longueur d'avant pour le calcul « le bout du bras sort-il de l'écran ? »
		if opts and opts.longueurTest then info.longueur = opts.longueurTest end
	end
	if outil.Name == "Sheriff" then
		-- un seul bras (le droit), qui arrive d'en bas à droite et tient la crosse
		-- (2026-12-06, demande du user : même taille à l'écran que le bras droit qui tient le couteau ; le Sheriff est
		-- plus près de la caméra que le couteau, donc son bras est moins épais)
		brasAccroche(SHERIFF_HANCHE, SHERIFF_HANCHE * Vector3.new(0, -0.12, 0.14), Vector3.new(0.9, -1.05, 1.5), "Bras", true, { ech = 0.6 })
	else
		-- bras droit qui tient le manche + bout du bras gauche dans le coin en bas à gauche
		-- (mêmes valeurs que blender/couteau.py, réglées sur la capture avec le rendu couteau_jeu.png)
		-- (prise : même place sur le manche qu'avant, recalculée pour l'orientation de repos de la vidéo)
		-- (bras long : pendant les coups la main part loin devant, le bras doit toujours sortir de l'écran comme dans le clip)
		brasAccroche(COUTEAU_MAIN, COUTEAU_MAIN.Position + Vector3.new(0.202, 0.176, -0.089), Vector3.new(0.9, -0.75, 0.8), "Bras", true, { L = 12, longueurTest = 4.86 })
		-- bras GAUCHE : exprimé dans le repère de SA main (MAIN_GAUCHE), pour qu'elle puisse bouger seule ; même
		-- épaisseur que le droit, direction et rotation sur son axe relevées sur le 2e clip du user
		brasAccroche(MAIN_GAUCHE, MAIN_GAUCHE.Position, Vector3.new(-0.54, -0.471, 0.698), "BrasFixe", true, { roulis = 0.133 })
	end
	S.ligneVisee = modele:GetAttribute("LigneVisee") or 0.87
	S.centreBarillet = modele:GetAttribute("CentreBarillet") or Vector3.new(0, 0.5, -0.42)
	-- CONTOUR NOIR façon dessin animé autour de l'arme et du bras en main (Highlight : trait d'épaisseur
	-- constante à l'écran, rien à refaire dans Blender, marche pour tous les skins)
	local contourVue = Instance.new("Highlight")
	contourVue.Name = "ContourCartoon"
	contourVue.FillTransparency = 1
	contourVue.OutlineColor = Color3.new(0, 0, 0)
	contourVue.OutlineTransparency = 0
	contourVue.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
	contourVue.Adornee = m
	contourVue.Parent = m
	m.Parent = camera
	table.sort(reflets, function(a, b) return a.n < b.n end)
	-- centre de masse du couteau (le manche de la M9 est lourd : 35 % de la prise vers la pointe) :
	-- c'est autour de ce point qu'il tourne quand il vole
	local pivot = Vector3.new(-0.8, 0, 0)
	if outil.Name == "Knife" and bout then
		pivot = rotModele * (bout.Position / ECHELLE_VUE * 0.35)
	end
	-- rôle de chaque pièce : main droite, main gauche, arme (et le chien du Sheriff qui pivote)
	for _, piece in ipairs(parts) do
		if piece.nom == "Bras" then
			piece.role = "droite"
		elseif piece.nom == "BrasFixe" then
			piece.role = "gauche"
		else
			piece.role = "arme"
			piece.chien = string.find(piece.nom, "Chien", 1, true) ~= nil
			piece.barillet = string.sub(piece.nom, 1, 8) == "Barillet"
			piece.grue = string.sub(piece.nom, 1, 4) == "Grue" -- (skins de base : bras qui porte le barillet, voir la recharge)
		end
	end
	-- (le couteau sort plus vite, 2026-12-09 ; le Sheriff garde le délai d'avant : prise en main du Gaia inchangée)
	local debut = os.clock() + (S.vueSortante and (outil.Name == "Knife" and 0.05 or RETARD_SORTIE) or 0)
	S.vue = {
		modele = m, parts = parts, type = outil.Name, bout = bout, debut = debut,
		poignee = poignee, reflets = reflets, brillants = brillants, eclats = eclats, pivot = pivot,
		estRGX = estRGX, accentRGX = accentRGX, compteurEcran = compteurEcran,
		skinId = outil:GetAttribute("Skin"), -- (2026-12-09) pour lire les kills à vie de l'arme (écran du RGX)
		killsAffiches = (animsSkins and animsSkins.killsArme) and animsSkins.killsArme(joueur, outil:GetAttribute("Skin")) or 0,
		estEau = modele:FindFirstChild("Reservoir_Verre_G", true) ~= nil, -- Sheriff « Water Gun » (voir AnimsWaterGun)
		-- les deux armes sortent dans la main DROITE (c'est elle qui lance le couteau en l'air) ;
		-- avant, le couteau partait de la main gauche : sa lame apparaissait en bas à gauche à la sortie
		porteur = "droite",
		ressortD = nouveauRessort(), ressortG = nouveauRessort(), ressortArme = nouveauRessort(),
		axeChien = modele:GetAttribute("AxeChien"), chien = 0, chienCible = 0,
		-- (2026-12-10) skins de base : profil « Basique » (fiche SKINS du serveur, PAS les noms de pièces) -> sons et pièces
		-- mécaniques communs (AnimsSkins : offsetsBasique) ; axes de la détente et de bascule de la grue
		profil = modele:GetAttribute("Profil"), axeDetente = modele:GetAttribute("AxeDetente"), axeGrue = modele:GetAttribute("AxeGrue"),
		-- (2026-12-10) bundle Hollyquill (Sheriff ET couteau) : ses gestes (GESTES ...Holly) et AnimsHollyquill, qui lit
		-- les attributs de l'outil (axes des piquants, du grelot) et la rotation du couteau dans la main
		estHolly = modele:GetAttribute("Profil") == "Hollyquill", attributs = modele:GetAttributes(), rotModele = rotModele,
		-- (2026-12-11) Wyrmfire (le revolver dragon, Sheriff seulement : couteau de base) : ses gestes (GESTES ...Wyrm)
		estWyrm = outil.Name == "Sheriff" and modele:GetAttribute("Profil") == "Wyrmfire",
		-- (2026-12-15) Tier 3 RARE (Valkyrie..Vortex, Sheriff seulement : couteau de base) : ailes/glissière cinétiques
		estRare = outil.Name == "Sheriff" and modele:GetAttribute("Profil") == "Rare",
		-- (2026-12-22) skin premium (Dawnlotus, Reckoning) : son module d'animations (interface : voir SkinsPremium)
		premium = outil.Name == "Sheriff" and animsSkins and animsSkins.premium and animsSkins.premium.anims(modele:GetAttribute("Profil"), outil:GetAttribute("Skin")) or nil,
		-- (2026-12-15) Tier 4 EPIC (Astral..Frostwyrm, Sheriff seulement : couteau de base) : double-cinétique + noyau rotatif
		estEpic = outil.Name == "Sheriff" and modele:GetAttribute("Profil") == "Epic",
		-- (2026-12-16) LÉGENDAIRE REQUIEM (Sheriff seulement : couteau de base) : reliquaire gothique maudit
		estRequiem = outil.Name == "Sheriff" and modele:GetAttribute("Profil") == "Requiem",
		-- (2026-12-31) couteau à lui (SWITCHBACK, QUICKDRAW...) : son module d'animations (registre Couteaux) ; nil = Classic
		couteau = outil.Name == "Knife" and S.couteaux.anims(modele:GetAttribute("Profil"), outil:GetAttribute("Skin")) or nil,
		-- sa lame ne compte jamais pour le touché, même si son module n'a pas pu se charger (lame fantôme)
		aLui = outil.Name == "Knife" and not table.find({ "", "Hollyquill" }, modele:GetAttribute("Profil") or ""),
		-- l'éclat blanc de l'acier (Eclat_Lame) : à peine visible sur une lame peinte ou gravée, il effaçait le dessin au soleil
		partEclat = outil.Name == "Knife" and string.sub(tostring(outil:GetAttribute("Skin")), 1, 2) == "K_" and 0.15 or 1,
	}
	if S.vue.couteau then S.couteaux.prechargerSons(S.vue.profil) end
	-- (2027-01-02) l'AUTRE arme se charge pendant qu'on tient celle-ci : à sa toute première sortie, le couteau était invisible
	S.armesChargees = S.armesChargees or {}
	local sac = joueur:FindFirstChildOfClass("Backpack")
	-- téléchargée ne suffit pas : Roblox prépare sa peinture la première fois qu'elle est À L'ÉCRAN (essayé : hors champ, rien ne
	-- se prépare). Une copie transparente à 99 % devant la caméra, 2 s : personne ne la voit
	local function preparer(o)
		pcall(function() game:GetService("ContentProvider"):PreloadAsync({ o }) end)
		-- pendant l'écran de chargement la file est pleine et les 2 s passaient pour rien : on attend qu'il soit fini
		local limite = os.clock() + 20
		while joueur:GetAttribute("ChargementFini") ~= true and os.clock() < limite do task.wait(0.25) end
		if not o.Parent then return end
		local copie, morceaux = Instance.new("Folder"), {}
		copie.Name = "ArmePreparee"
		for _, p in ipairs(o:GetDescendants()) do
			if p:IsA("MeshPart") and p.Transparency < 1 then
				local c = p:Clone()
				for _, e in ipairs(c:GetChildren()) do if not e:IsA("SurfaceAppearance") then e:Destroy() end end
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
				c.Transparency = 0.99
				c.Parent = copie
				table.insert(morceaux, c)
			end
		end
		copie.Parent = camera
		local fin = os.clock() + 2
		while os.clock() < fin do
			for _, c in ipairs(morceaux) do c.CFrame = camera.CFrame * CFrame.new(0, 0, -5) end
			game:GetService("RunService").RenderStepped:Wait()
		end
		copie:Destroy()
	end
	task.spawn(function()
		-- si l'autre arme n'est pas encore dans le sac (le serveur les donne une par une), on l'attend (15 s au plus)
		local fin, vue = os.clock() + 15, false
		while not vue and sac and sac.Parent and os.clock() < fin do
			for _, o in ipairs(sac:GetChildren()) do
				if o:IsA("Tool") and o:FindFirstChildWhichIsA("MeshPart", true) then
					vue = true
					local cle = o.Name .. tostring(o:GetAttribute("Skin"))
					if not S.armesChargees[cle] then
						S.armesChargees[cle] = true
						task.spawn(preparer, o)
					end
				end
			end
			task.wait(0.25)
		end
	end)
	-- cache tout jusqu'au premier calcul de position (évite un flash à l'origine)
	for _, piece in ipairs(parts) do piece.p.CFrame = camera.CFrame * CFrame.new(0, -50, 0) end
	if jouerGeste then
		-- 2026-12-09 (demande du user) : TOUS les Sheriff (RGX compris) reprennent la prise en main du Gaia
		-- (sortieSheriff, inchangée). Le RGX garde son allumage des LEDs et son son, calés sur le même instant (~0,36 s).
		-- (sortieSheriffRGX reste dans GESTES pour revenir en arrière facilement)
		local nomSortie = (outil.Name == "Knife") and "sortieCouteau" or "sortieSheriff"
		-- (2026-12-10) bundle Hollyquill : SES sorties (sortieSheriff des autres skins inchangée)
		if S.vue.estHolly then nomSortie = (outil.Name == "Knife") and "sortieCouteauHolly" or "sortieSheriffHolly" end
		-- (2026-12-11) Wyrmfire : le dragon se dresse et FRAPPE (sortieSheriffWyrm)
		if S.vue.estWyrm then nomSortie = "sortieSheriffWyrm" end
		-- (2026-12-16) LÉGENDAIRE REQUIEM : sortie télékinétique fluide (sortieSheriffRequiem)
		if S.vue.estRequiem then nomSortie = "sortieSheriffRequiem" end
		-- (2026-12-15) Tier 3 RARE : sortie cinétique nerveuse (déploiement ailes + glissière + vague néon)
		if S.vue.estRare then nomSortie = "sortieSheriffRare" end
		if S.vue.premium then nomSortie = S.vue.premium.SORTIE end
		if S.vue.couteau then nomSortie = S.vue.couteau.SORTIE end
		-- (2026-12-15) Tier 4 EPIC v2 : sortie 100 % sur mesure par skin (AnimsEpic.GESTES)
		if S.vue.estEpic then
			nomSortie = (animsSkins and animsSkins.nomSortieEpic and animsSkins.nomSortieEpic(S.vue.skinId)) or "sortieSheriffEpic"
		end
		jouerGeste(nomSortie, debut)
	end
end

local connexionsOutil = {}
local function desequiper(immediat)
	-- (2026-12-10, le user : « je tape avec le couteau puis je reprends vite mon gun, j'entends pas le son ») : le souffle
	-- du coup part au milieu du geste (~0,19 s après le clic) ; si on range le couteau avant, on le joue tout de suite
	if not S.mort and S.outil and S.outil.Name == "Knife" and S.coupDebut and S.coupSons and not S.coupSons[1]
		and os.clock() - S.coupDebut < 0.3 then
		S.coupSons[1] = true
		-- (2026-12-10) couteau du bundle Hollyquill : ses swishs à lui
		if S.vue and S.vue.estHolly and SONS.hqkSwish1.id ~= "" then
			jouerSon(S.numCoup == 2 and "hqkSwish2" or "hqkSwish1", nil, 1, 1)
		else
			local souffles = S.vue and S.vue.couteau and S.vue.couteau.SWISH
			jouerSon(souffles and souffles[S.numCoup == 2 and 2 or 1] or "coupSwish", nil, 1, 1)
		end
	end
	S.outil = nil
	S.inspectDebut = nil
	detruireVue(not immediat) -- on range l'arme (elle descend), sauf à la mort / au changement de perso
	majMunitions()
end

local demanderRecharge -- (définie plus bas)
local function equiper(outil)
	desequiper()
	S.outil = outil
	S.coupDebut = nil
	local recu = os.clock()
	construireVue(outil)
	-- (2026-12-31) MÊME DÉLAI POUR TOUS LES COUTEAUX : « on peut frapper dès 0,16 s » comptait à partir du montage de la
	-- vue, or un modèle avec moins de pièces se monte plus vite (mesuré : 4 ms, donc parfois une image d'avance sur le
	-- Classic). Le délai part maintenant de l'appui sur la touche ; + 0,01 s = le montage du Classic, son délai ne bouge pas.
	if outil.Name == "Knife" and S.geste and (S.geste.def.bloque or 0) > 0 then
		local demande = S.demandeArme or 0
		if os.clock() - demande > 0.15 then demande = recu end -- couteau donné par le serveur (réapparition), ou PC figé
		S.geste.bloqueJusqua = demande + S.geste.def.bloque + 0.01
	end
	-- couteau : ses sons sont joués par le geste de sortie lui-même ; RGX & Epic v2 : son dédié joué par AnimsSkins
	if outil.Name ~= "Knife" and not (S.vue and (S.vue.estRGX or S.vue.estEpic or S.vue.premium)) then jouerSon("sortir") end
	majMunitions()
	-- RECHARGE AUTO (demande du user 2026-12-07) : on ressort le revolver à 0 balle (ex. vidé, couteau, retour) ->
	-- il se recharge tout seul, juste après l'animation de sortie
	if outil.Name == "Sheriff" and S.balles <= 0 and not S.rechargeDebut then
		task.delay(0.3, function()
			if S.outil == outil and S.balles <= 0 and not S.rechargeDebut and demanderRecharge then demanderRecharge() end
		end)
	end
end

local function equiperNom(nom)
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	if not hum or S.mort then return end
	S.demandeArme = os.clock() -- (2026-12-31) voir « MÊME DÉLAI POUR TOUS LES COUTEAUX » dans equiper
	if S.outil and S.outil.Name == nom then
		if S.rechargeDebut then return end -- pas de ressortie de l'arme pendant une recharge (elle continue)
		-- re-appui sur la touche de l'arme déjà en main : on REJOUE l'animation de sortie (et son son), autant de fois
		-- qu'on veut (demande du user 2026-12-05 : « comme ça on peut spam »). L'arme reste équipée : seule la vue
		-- est effacée tout de suite (pas de rangement) puis reconstruite
		local outil = S.outil
		desequiper(true)
		equiper(outil)
		return
	end
	local sac = joueur:FindFirstChildOfClass("Backpack")
	local outil = sac and sac:FindFirstChild(nom)
	if outil then hum:EquipTool(outil) end
end

---------------------------------------------------------------------------
-- EFFETS
---------------------------------------------------------------------------
local function partieEffet(taille, cf, couleur, mat, forme)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = mat or Enum.Material.Neon
	p.Parent = effetsLocaux
	return p
end

local function traceur(a, b)
	local d = (b - a).Magnitude
	if d < 1 then return end
	local p = partieEffet(Vector3.new(0.05, 0.05, d), CFrame.lookAt(a, b) * CFrame.new(0, 0, -d / 2), Color3.fromRGB(255, 225, 160))
	TweenService:Create(p, TweenInfo.new(0.09), { Transparency = 1, Size = Vector3.new(0.01, 0.01, d) }):Play()
	Debris:AddItem(p, 0.12)
end

local function flash(position, petit, echelle)
	local t = (petit and 0.25 or 0.5) * (echelle or 1)
	local p = partieEffet(Vector3.new(t, t, t), CFrame.new(position), Color3.fromRGB(255, 205, 110), Enum.Material.Neon, Enum.PartType.Ball)
	local l = Instance.new("PointLight")
	l.Range = 14
	l.Brightness = 3
	l.Color = Color3.fromRGB(255, 190, 110)
	l.Parent = p
	TweenService:Create(p, TweenInfo.new(0.06), { Transparency = 1, Size = Vector3.new(t * 2, t * 2, t * 2) }):Play()
	Debris:AddItem(p, 0.07)
	if petit then return end
	local fumee = partieEffet(Vector3.new(0.4, 0.4, 0.4), CFrame.new(position), Color3.fromRGB(200, 200, 200), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	fumee.Transparency = 0.6
	TweenService:Create(fumee, TweenInfo.new(0.5), { Transparency = 1, Size = Vector3.new(1.6, 1.6, 1.6), CFrame = CFrame.new(position + Vector3.new(0, 0.6, 0)) }):Play()
	Debris:AddItem(fumee, 0.55)
end

local function flashRGX(position, couleur, echelle)
	local col = (typeof(couleur) == "Color3") and couleur or Color3.fromRGB(43, 255, 110)
	local k = echelle or 1
	local core = partieEffet(Vector3.one * (0.20 * k), CFrame.new(position), col:Lerp(Color3.new(1, 1, 1), 0.72), Enum.Material.Neon, Enum.PartType.Ball)
	local l = Instance.new("PointLight")
	l.Range = 13
	l.Brightness = 3.2
	l.Color = col
	l.Parent = core
	TweenService:Create(core, TweenInfo.new(0.065, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Transparency = 1, Size = Vector3.one * (0.48 * k),
	}):Play()
	Debris:AddItem(core, 0.08)

	-- 2 lames en croix cyber stylisées (orientées face caméra, courtes pour ne jamais gêner le viseur)
	local camRot = camera.CFrame.Rotation
	local baseRot = math.random() * math.pi
	for i = 0, 1 do
		local blade = partieEffet(
			Vector3.new(0.62 * k, 0.055 * k, 0.055 * k),
			CFrame.new(position) * camRot * CFrame.Angles(0, 0, baseRot + i * math.pi * 0.5),
			col,
			Enum.Material.Neon
		)
		TweenService:Create(blade, TweenInfo.new(0.06, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Transparency = 1, Size = Vector3.new(0.95 * k, 0.015 * k, 0.015 * k),
		}):Play()
		Debris:AddItem(blade, 0.075)
	end

	-- Anneau énergétique cyber fin
	local anneau = partieEffet(
		Vector3.new(0.03 * k, 0.24 * k, 0.24 * k),
		CFrame.new(position) * camRot * CFrame.Angles(0, math.pi * 0.5, 0),
		col,
		Enum.Material.Neon,
		Enum.PartType.Cylinder
	)
	anneau.Transparency = 0.2
	TweenService:Create(anneau, TweenInfo.new(0.085, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Transparency = 1, Size = Vector3.new(0.015 * k, 0.72 * k, 0.72 * k),
	}):Play()
	Debris:AddItem(anneau, 0.1)
end

local function ejecterEtincellesRGX(cfBarillet, couleur)
	local col = (typeof(couleur) == "Color3") and couleur or Color3.fromRGB(43, 255, 110)
	local basePos = cfBarillet.Position
	for i = 1, 7 do
		local p = Instance.new("Part")
		p.Size = Vector3.new(0.035, 0.035, 0.11)
		p.CFrame = CFrame.new(basePos) * CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)
		p.Color = (i % 2 == 0) and col:Lerp(Color3.new(1, 1, 1), 0.45) or col
		p.Material = Enum.Material.Neon
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Massless = true
		p.Parent = effetsLocaux
		p.AssemblyLinearVelocity = camera.CFrame.RightVector * (-1.8 - math.random() * 1.4)
			+ camera.CFrame.LookVector * (-0.8 + math.random() * 0.9)
			+ Vector3.new(0, 0.8 - math.random() * 2.2, 0)
		p.AssemblyAngularVelocity = Vector3.new(math.random(-18, 18), math.random(-18, 18), math.random(-18, 18))
		TweenService:Create(p, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = 1 }):Play()
		Debris:AddItem(p, 0.5)
	end
end

local function impact(point, normale, inst, chair)
	if chair then
		local p = partieEffet(Vector3.new(0.4, 0.4, 0.4), CFrame.new(point), Color3.fromRGB(170, 20, 20), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
		TweenService:Create(p, TweenInfo.new(0.3), { Size = Vector3.new(1.4, 1.4, 1.4), Transparency = 1 }):Play()
		Debris:AddItem(p, 0.35)
		return
	end
	local couleur = (inst and inst:IsA("BasePart")) and inst.Color or Color3.fromRGB(200, 180, 140)
	local poussiere = partieEffet(Vector3.new(0.3, 0.3, 0.3), CFrame.new(point), couleur, Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	TweenService:Create(poussiere, TweenInfo.new(0.4), { Size = Vector3.new(1.6, 1.6, 1.6), Transparency = 1 }):Play()
	Debris:AddItem(poussiere, 0.45)
	for _ = 1, 3 do
		local dir = (normale or Vector3.new(0, 1, 0)) + Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5)
		local e = partieEffet(Vector3.new(0.08, 0.08, 0.08), CFrame.new(point), Color3.fromRGB(255, 200, 100))
		TweenService:Create(e, TweenInfo.new(0.2), { CFrame = CFrame.new(point + dir.Unit * 1.5), Transparency = 1 }):Play()
		Debris:AddItem(e, 0.25)
	end
	if normale and inst and inst.Anchored then
		local trou = partieEffet(Vector3.new(0.22, 0.22, 0.04), CFrame.lookAt(point + normale * 0.02, point + normale * 1), Color3.fromRGB(20, 20, 20), Enum.Material.SmoothPlastic, Enum.PartType.Cylinder)
		trou.Size = Vector3.new(0.04, 0.22, 0.22)
		trou.CFrame = CFrame.lookAt(point + normale * 0.02, point + normale) * CFrame.Angles(0, math.pi / 2, 0)
		Debris:AddItem(trou, 10)
	end
end

-- BALLES VISIBLES : même physique que le serveur (voir « BALLES PHYSIQUES » dans le script serveur, réglages
-- reçus dans CFG.balle). Chaque tir lance une petite traînée lumineuse qui VOYAGE, tombe un peu de loin, ricoche
-- sur les surfaces dures touchées en rasant et traverse les pièces fines. Les traînées viennent d'une réserve
-- (pool) au lieu d'être recréées à chaque tir. Les dégâts, eux, sont décidés par le serveur.
local BALLE_DEFAUT = {
	VITESSE = 2500, GRAVITE = 0.15, DUREE = 0.5, RICOCHET_ANGLE = 12, RICOCHET_DURETE = 5, RICOCHETS_MAX = 2,
	PERTE_RICOCHET = 0.25, PENETRATION = 3, FROLEMENT = 5, DURETES = { Default = 5 },
}
local function reglagesBalle() return CFG.balle or BALLE_DEFAUT end
local LOIN = CFrame.new(0, 1e6, 0)
local LONGUEUR_TRAINEE = 16
local reserveTrainees = {}
local ballesVisu = {}
local paramsVisu = RaycastParams.new()
paramsVisu.FilterType = Enum.RaycastFilterType.Exclude
pcall(function() paramsVisu.CollisionGroup = "ArenaRayonTir" end)
local paramsSortieVisu = RaycastParams.new()
paramsSortieVisu.FilterType = Enum.RaycastFilterType.Include
pcall(function() paramsSortieVisu.CollisionGroup = "ArenaRayonTir" end)

local function prendreTrainee(couleur)
	local p = table.remove(reserveTrainees)
	if not p or not p.Parent then
		p = partieEffet(Vector3.new(0.07, 0.07, 1), LOIN, couleur or Color3.fromRGB(255, 225, 160))
	else
		p.Color = couleur or Color3.fromRGB(255, 225, 160)
	end
	return p
end
local function rendreTrainee(p)
	p.CFrame = LOIN
	table.insert(reserveTrainees, p)
end

-- DEBUG (admin F6) : chemin du client en blanc fin, chemin du serveur en rouge épais transparent ; impacts en
-- boules (rouge = mur, rose = perso, jaune = ricochet, bleu = traversée). Celles du serveur sont plus grosses et
-- plus pâles : une boule du client doit tomber DANS celle du serveur pour le même tir.
local COULEURS_DEBUG = {
	impact = Color3.fromRGB(255, 80, 60), perso = Color3.fromRGB(255, 60, 220),
	ricochet = Color3.fromRGB(255, 210, 50), penetration = Color3.fromRGB(60, 170, 255),
}
local function traitDebug(a, b, couleur, epaisseur, transparence)
	local d = (b - a).Magnitude
	if d < 0.05 then return end
	local p = partieEffet(Vector3.new(epaisseur, epaisseur, d), CFrame.lookAt(a, b) * CFrame.new(0, 0, -d / 2), couleur)
	p.Transparency = transparence
	Debris:AddItem(p, 4)
end
local function bouleDebug(pos, genre, taille, transparence)
	local p = partieEffet(Vector3.one * taille, CFrame.new(pos), COULEURS_DEBUG[genre] or COULEURS_DEBUG.impact, Enum.Material.Neon, Enum.PartType.Ball)
	p.Transparency = transparence
	Debris:AddItem(p, 5)
end

local function dureteBalle(partie)
	local a = partie:GetAttribute("Hardness")
	if typeof(a) == "number" then return a end
	local d = reglagesBalle().DURETES
	return d[partie.Material.Name] or d.Default or 5
end

-- même règle que le serveur : "ricochet" / "penetration" (+ vitesse, position, puissance) ou "impact"
local function resoudreBalle(res, vel, puissance)
	local B = reglagesBalle()
	local partie = res.Instance
	local dir = vel / math.max(vel.Magnitude, 1e-6)
	local n = res.Normal
	local durete = (partie ~= workspace.Terrain and partie:IsA("BasePart")) and dureteBalle(partie) or (B.DURETES.Default or 5)
	local rasant = math.deg(math.asin(math.clamp(-dir:Dot(n), 0, 1)))
	if rasant <= B.RICOCHET_ANGLE and durete >= B.RICOCHET_DURETE then
		return "ricochet", (vel - 2 * vel:Dot(n) * n) * (1 - B.PERTE_RICOCHET), res.Position + n * 0.01, puissance
	end
	if puissance > 0 and partie ~= workspace.Terrain and partie:IsA("BasePart") then
		local sonde = math.min(partie.Size.Magnitude, 64)
		paramsSortieVisu.FilterDescendantsInstances = { partie }
		local s = workspace:Raycast(res.Position + dir * sonde, -dir * sonde, paramsSortieVisu)
		if s then
			local cout = (s.Position - res.Position).Magnitude * durete
			if cout <= puissance then
				return "penetration", vel * math.sqrt((puissance - cout) / puissance), s.Position + dir * 0.01, puissance - cout
			end
		end
	end
	return "impact"
end

-- origine/dir = le vrai départ de la balle (caméra du tireur) ; depart = bout du canon (pour dessiner la traînée)
local function lancerBalleVisu(origine, dir, depart, tireur, couleurTrainee)
	local B = reglagesBalle()
	local debug = joueur:GetAttribute("DebugBalles") == true
	table.insert(ballesVisu, {
		pos = origine, vel = dir.Unit * B.VITESSE, t = 0, dist = 0, ricochets = 0, puissance = B.PENETRATION,
		exclus = { camera, effetsLocaux, tireur }, trainee = prendreTrainee(couleurTrainee), avant = depart or origine,
		chemin = debug and { origine } or nil,
		locale = (tireur ~= nil and tireur == joueur.Character), -- notre propre balle : elle prédit l'explosion d'un baril
	})
end

local function etapeBalleVisu(b, dt)
	local B = reglagesBalle()
	local g = Vector3.new(0, -workspace.Gravity * B.GRAVITE, 0)
	local reste = b.vel * dt + g * (0.5 * dt * dt)
	b.vel += g * dt
	local pos = b.pos
	for _ = 1, 8 do
		local long = reste.Magnitude
		if long < 1e-4 then break end
		paramsVisu.FilterDescendantsInstances = b.exclus
		local res = workspace:Raycast(pos, reste, paramsVisu)
		if not res then
			pos += reste
			break
		end
		local o = res.Instance
		local modele = o:FindFirstAncestorOfClass("Model")
		local perso = modele and (modele:FindFirstChildOfClass("Humanoid") and modele
			or (modele.Parent and modele.Parent:FindFirstChildOfClass("Humanoid") and modele.Parent))
		if perso then
			-- un perso : giclée, et la balle continue à travers (comme sur le serveur)
			impact(res.Position, res.Normal, o, true)
			table.insert(b.exclus, perso)
			if b.chemin then bouleDebug(res.Position, "perso", 0.4, 0.1) end
		elseif o:GetAttribute("BarilExplosif") and S.fxBaril and S.fxBaril.dejaExplose(o) then
			-- baril déjà sauté chez nous (prédiction) mais pas encore côté serveur : la balle passe à travers
			table.insert(b.exclus, o:FindFirstAncestorOfClass("Model") or o)
		else
			if o:GetAttribute("BarilExplosif") then
				-- BARIL (2026-12-09) : « ting » d'impact tout de suite ; si c'est NOTRE balle, l'explosion suit MECHE s
				-- après, sans attendre le serveur (ReplicatedStorage.ExplosionBaril)
				impact(res.Position, nil, o, false) -- (sans normale : pas de trou de balle qui flotterait après l'explosion)
				if S.fxBaril then S.fxBaril.impact(res.Position, res.Normal, o, b.locale) end
				b.pos, b.fini = res.Position, true
				return
			end
			local avant = b.vel.Magnitude
			local genre, nv, np, puissance = resoudreBalle(res, b.vel, b.puissance)
			if genre == "ricochet" and b.ricochets >= B.RICOCHETS_MAX then genre = "impact" end
			impact(res.Position, res.Normal, o, false)
			if b.chemin then
				table.insert(b.chemin, res.Position)
				bouleDebug(res.Position, genre, 0.4, 0.1)
			end
			if genre == "impact" then
				b.pos, b.fini = res.Position, true
				return
			end
			if genre == "ricochet" then b.ricochets += 1 end
			b.vel, b.puissance = nv, puissance
			reste = nv.Unit * math.max(long - res.Distance, 0) * (nv.Magnitude / math.max(avant, 1e-6))
			pos = np
		end
	end
	b.dist += (pos - b.pos).Magnitude
	b.pos = pos
	if b.chemin then table.insert(b.chemin, pos) end
	if b.t >= B.DUREE or b.dist >= CFG.portee then b.fini = true end
end

RunService.RenderStepped:Connect(function(dt)
	if #ballesVisu == 0 then return end
	local total = dt * (ReplicatedStorage:GetAttribute("TempsBalles") or 1)
	local n = math.max(1, math.ceil(total * 60))
	for i = #ballesVisu, 1, -1 do
		local b = ballesVisu[i]
		for _ = 1, n do
			if b.fini then break end
			b.t += total / n
			etapeBalleVisu(b, total / n)
		end
		-- traînée : les derniers studs parcourus (au 1er pas, depuis le bout du canon)
		local a, c = b.avant, b.pos
		local d = (c - a).Magnitude
		if d > 0.05 then
			local L = math.min(d, LONGUEUR_TRAINEE)
			local dir = (c - a) / d
			b.trainee.Size = Vector3.new(0.07, 0.07, L)
			b.trainee.CFrame = CFrame.lookAt(c, c + dir) * CFrame.new(0, 0, L / 2)
		end
		b.avant = b.pos
		if b.fini then
			table.remove(ballesVisu, i)
			local p = b.trainee
			task.delay(0.03, function() rendreTrainee(p) end) -- reste visible le temps d'une image à l'impact
			if b.chemin then
				for k = 2, #b.chemin do traitDebug(b.chemin[k - 1], b.chemin[k], Color3.new(1, 1, 1), 0.05, 0.1) end
			end
		end
	end
end)

---------------------------------------------------------------------------
-- TIR / COUTEAU / RECHARGE / INSPECTION
---------------------------------------------------------------------------
local function devier(dir, angle)
	if angle <= 0 then return dir end
	local cf = CFrame.lookAt(Vector3.zero, dir)
	local r = math.sqrt(math.random()) * angle
	local t = math.random() * math.pi * 2
	return (cf * CFrame.Angles(math.sin(t) * r, math.cos(t) * r, 0)).LookVector
end

-- précision parfaite : les balles partent toujours droit (saut, glissade, marche, hanche)
local function ecartActuel()
	return 0
end

local function enMatch()
	return ReplicatedStorage:GetAttribute("Etat") == "Match"
end

demanderRecharge = function()
	if not S.enArene or S.mort or S.rechargeDebut or S.balles >= CFG.balles then return end
	if not S.outil or S.outil.Name ~= "Sheriff" then return end
	S.viseMaintenu, S.viseMobile = false, false -- la visée s'annule tout de suite (sans attendre le serveur)
	S.tirAuRelache, S.tirDiffere = nil, nil -- (2026-12-21) la visée au doigt aussi : relâcher FIRE ne tirera pas
	S.inspectDebut = nil
	RE.Recharger:FireServer()
end

local afficherToucheLocal -- défini plus bas (après nombreDegat)

local function tirer()
	if not S.outil or S.outil.Name ~= "Sheriff" or not (enMatch() or S.vitrine) then return end -- (LOBBY v4 : + vitrine du lobby, sans réseau)
	local t = os.clock()
	if t - S.dernierTir < CFG.cadence or S.rechargeDebut then return end
	if gesteBloque() then return end -- le gun n'est pas encore calé dans la main
	if S.balles <= 0 then
		S.dernierTir = t
		jouerSon("vide")
		-- (2026-12-10) skins de base : clic du tir à vide + le chien s'abat (puis se réarme)
		if S.vue and S.vue.profil == "Basique" and animsSkins and animsSkins.sonBasique then
			pcall(animsSkins.sonBasique, "vide", REG.volEffets)
			S.vue.chien = 0
		elseif S.vue and S.vue.estHolly and animsSkins and animsSkins.sonHolly then
			pcall(animsSkins.sonHolly, "vide", REG.volEffets)
			S.vue.chien = 0
		elseif S.vue and S.vue.estWyrm and animsSkins and animsSkins.sonWyrm then
			-- (2026-12-11) Wyrmfire : clic sec et petit souffle de fumée froide
			pcall(animsSkins.sonWyrm, "vide", REG.volEffets)
			S.vue.chien = 0
		elseif S.vue and S.vue.premium then
			pcall(S.vue.premium.son, "vide", REG.volEffets)
			S.vue.chien = 0
		elseif S.vue and S.vue.estRare and animsSkins and animsSkins.sonRare then
			pcall(animsSkins.sonRare, "vide", REG.volEffets)
			S.vue.chien = 0
		elseif S.vue and S.vue.estEpic and animsSkins and animsSkins.sonEpic then
			pcall(animsSkins.sonEpic, "vide", REG.volEffets, S.vue.skinId)
			S.vue.chien = 0
		elseif S.vue and S.vue.estRequiem and animsSkins and animsSkins.sonRequiem then
			pcall(animsSkins.sonRequiem, "vide", REG.volEffets)
			S.vue.chien = 0
		end
		demanderRecharge()
		return
	end
	S.dernierTir, S.tirReel = t, t -- (2027-01-02) tirReel : une balle est partie (le clic à vide faisait jouer le coup de feu du skin)
	S.balles -= 1
	S.inspectDebut = nil
	if S.vue then
		S.vue.tirImpulsion = true -- recul en ressort (poids de l'arme), voir le render
		S.vue.chien = S.vue.estRGX and -0.24 or 0 -- le chien percute net avant de se réarmer
		if S.vue.estRGX then S.vue.chienCible = 0.44 end
	end
	if S.geste and S.geste.def.annulable then S.geste.annuleA = os.clock() end
	S.sprintBloque = t + 0.45
	S.sprint = false
	majMunitions()
	local origine = camera.CFrame.Position
	local dir = devier(camera.CFrame.LookVector, ecartActuel())
	-- c'est NOTRE écran qui décide du touché (hitbox Arène des revolvers, testerTir) ; le serveur vérifie avec
	-- les hitbox replacées à l'heure du tir. Retour (hitmarker, son, chiffre) tout de suite, sans attendre.
	-- (LOBBY v4) vitrine d'armes du lobby (S.vitrine) : le même tir à l'écran, sans test de touché ni serveur
	local touche = (not S.vitrine) and testerTir(origine, dir, CFG.portee) or nil
	-- (dernier argument : OÙ on voyait la partie touchée, pour la 2e chance du serveur si sa remontée dans le temps rate)
	if not S.vitrine then
		RE.Tir:FireServer(origine, dir, touche and touche.partie or nil, touche and touche.zone or nil, workspace:GetServerTimeNow(),
			touche and touche.partie.Position or nil)
	end
	if touche and afficherToucheLocal then afficherToucheLocal(touche) end
	local kick = (S.vise or S.tirDiffere) and 0.03 or 0.045 -- (tir au doigt relâché : même recul qu'en visée)
	S.pitch += kick
	S.recup += kick * 0.7
	S.yaw += (math.random() - 0.5) * 0.016
	S.recul = 1
	S.bloom = math.min(S.bloom + 0.02, 0.06)
	S.secousse = 0.5
	if S.vue and S.vue.estEau then
		jouerSon("tir", nil, 0.5, 1.2) -- Water Gun : la détonation du jeu en plus léger ; le coup de pression et l'eau viennent d'AnimsWaterGun
	elseif S.vue and S.vue.premium then
		-- skin premium : la détonation et ses couches viennent de son module, au même instant
	elseif not (S.vue and (S.vue.estRGX or S.vue.estRare or S.vue.estEpic or S.vue.estRequiem)) then
		jouerSon("tir")
	end
	local depart = (S.vue and S.vue.bout) and S.vue.bout.WorldPosition or origine
	if S.vue and S.vue.estRGX then
		local colRGX = S.vue.accentRGX or Color3.fromRGB(43, 255, 110)
		lancerBalleVisu(origine, dir, depart, joueur.Character, colRGX:Lerp(Color3.new(1, 1, 1), 0.35))
		flashRGX(depart, colRGX, (S.vue and S.vue.bout) and ECHELLE_VUE or 1)
	elseif S.vue and S.vue.estRare and animsSkins and animsSkins.tirRare then
		local colRare = S.vue.accentRGX or Color3.fromRGB(64, 214, 255)
		lancerBalleVisu(origine, dir, depart, joueur.Character, colRare:Lerp(Color3.new(1, 1, 1), 0.35))
		pcall(animsSkins.tirRare, depart, dir, (S.vue and S.vue.bout) and ECHELLE_VUE or 1, effetsLocaux, colRare, REG.volEffets, S.vue.skinId)
	elseif S.vue and S.vue.estEpic and animsSkins and animsSkins.tirEpic then
		local colEpic = S.vue.accentRGX or Color3.fromRGB(165, 85, 255)
		lancerBalleVisu(origine, dir, depart, joueur.Character, colEpic:Lerp(Color3.new(1, 1, 1), 0.38))
		pcall(animsSkins.tirEpic, depart, dir, (S.vue and S.vue.bout) and ECHELLE_VUE or 1, effetsLocaux, colEpic, REG.volEffets, S.vue.skinId)
	elseif S.vue and S.vue.estEau and animsSkins and animsSkins.tirEau then
		-- Water Gun : traînée bleu clair + giclée d'eau sous pression au bout du canon (pas de flamme)
		lancerBalleVisu(origine, dir, depart, joueur.Character, S.couleurs.teinte(S.vue.skinId, Color3.fromRGB(150, 232, 255)))
		pcall(animsSkins.tirEau, depart, dir, (S.vue and S.vue.bout) and ECHELLE_VUE or 1, effetsLocaux, S.vue.skinId)
	elseif S.vue and S.vue.estHolly and animsSkins and animsSkins.tirHolly then
		-- (2026-12-10) Hollyquill : traînée blanc doré, petite flamme + neige poudreuse et paillettes d'or au bout du canon
		lancerBalleVisu(origine, dir, depart, joueur.Character, S.couleurs.teinte(S.vue.skinId, Color3.fromRGB(255, 236, 196)))
		flash(depart, true, (S.vue and S.vue.bout) and ECHELLE_VUE or 1)
		pcall(animsSkins.tirHolly, depart, dir, (S.vue and S.vue.bout) and ECHELLE_VUE or 1, effetsLocaux, S.vue.skinId)
	elseif S.vue and S.vue.premium then
		-- (2026-12-22) skin premium : traînée et flash de bouche à ses couleurs
		lancerBalleVisu(origine, dir, depart, joueur.Character, S.vue.premium.TRAINEE)
		pcall(S.vue.premium.tir, depart, dir, S.vue.bout and ECHELLE_VUE or 1, effetsLocaux)
	elseif S.vue and S.vue.estWyrm and animsSkins and animsSkins.tirWyrm then
		-- (2026-12-11) Wyrmfire : traînée orange braise, JET DE FEU par la gueule du dragon (flammes, braises, fumée)
		lancerBalleVisu(origine, dir, depart, joueur.Character, S.couleurs.teinte(S.vue.skinId, Color3.fromRGB(255, 150, 60)))
		pcall(animsSkins.tirWyrm, depart, dir, (S.vue and S.vue.bout) and ECHELLE_VUE or 1, effetsLocaux, S.vue.skinId)
	elseif S.vue and S.vue.estRequiem and animsSkins and animsSkins.tirRequiem then
		-- (2026-12-16) LÉGENDAIRE REQUIEM : traînée améthyste royale + flash spectral court + anneau runique
		lancerBalleVisu(origine, dir, depart, joueur.Character, S.couleurs.teinte(S.vue.skinId, Color3.fromRGB(168, 92, 255)))
		pcall(animsSkins.tirRequiem, depart, dir, (S.vue and S.vue.bout) and ECHELLE_VUE or 1, effetsLocaux, S.vue.skinId)
	elseif S.vue and S.couleurs.PAR_ID[S.vue.skinId] and S.vue.type == "Sheriff" then
		-- (2026-12-23) une couleur du Gaia (le Gaia d'origine garde la flamme du jeu) : traînée et éclat à sa teinte
		local c = S.couleurs.PAR_ID[S.vue.skinId].accent
		lancerBalleVisu(origine, dir, depart, joueur.Character, c:Lerp(Color3.new(1, 1, 1), 0.38))
		flashRGX(depart, c, S.vue.bout and ECHELLE_VUE or 1)
	else
		lancerBalleVisu(origine, dir, depart, joueur.Character)
		flash(depart, true, (S.vue and S.vue.bout) and ECHELLE_VUE or 1) -- flamme à l'échelle de l'arme FPS
	end
end

-- COUTEAU : LE TOUCHÉ SUIT LA LAME À L'ÉCRAN (2026-12-10, clips du user : « la range du couteau est bizarre » ;
-- voir CONFIG.COUTEAU du serveur). Avant (2026-12-09 soir) : un couloir de 1,5 stud autour du viseur, testé de 0,04
-- à 0,17 s après le clic. Mesuré en jeu (coup figé pas à pas) : le coup 1 balaie l'écran de haut-droite à bas-gauche
-- entre 0 et 0,18 s, le coup 2 de bas-gauche à bas-droite entre 0,06 et 0,44 s -> toute la moitié droite du coup 2
-- et les côtés des deux coups ne touchaient jamais, même quand la lame traversait le perso à l'écran.
-- Maintenant, à chaque image de la fenêtre du coup (fenetres[numCoup]) : des rayons partent de NOTRE œil à travers
-- la lame (pointe, milieu, garde) et à travers ses positions entre l'image d'avant et celle-ci (repère caméra : le
-- balayage reste juste si on tourne vite ou si les images sont lentes). Seule la lame VISIBLE compte (dans l'écran).
-- Un rayon touche une pièce du corps (tête, enveloppes torse / bassin du Sheriff, membres) s'il passe à moins de
-- LAME studs d'elle, à moins de PORTEE studs de l'œil. Corps collé (moins de PRES studs, ±ANGLE_PRES° du regard) :
-- touché quoi qu'il arrive. Jamais à travers un mur.
-- Le 1er trouvé part au serveur (RE.CouteauTouche, avec le rayon qui a touché), qui vérifie ; rien trouvé à la fin
-- de la fenêtre = coup dans le vide. (Les barils restent décidés au clic par le serveur : barrel-jump inchangé.)
-- (2026-12-10, 3e clip du user : « règle la range du couteau ») La lame seule était trop stricte : relevé sur son clip,
-- un adversaire pile dans le viseur à 5-9 studs était raté quand la lame passait juste sous lui à l'écran, comme
-- celui qui saute sur nous / nous passe par-dessus, ou qui arrive au contact juste après le passage de la lame.
-- On touche donc AUSSI ce qu'on vise, comme dans un FPS compétitif (CONFIG.COUTEAU.JOUEUR du serveur) :
--  * VISEUR : couloir de VISEE studs autour du regard, jusqu'à PORTEE studs de l'œil ;
--  * DE PRÈS : cône de ±ANGLE_PRES° à moins de PRES studs (il saute sur nous), et tout autour à moins de COLLE studs ;
--  * de 0 à DUREE s après le clic (il nous fonce dessus pendant le coup) ; si on range le couteau pendant ce temps
--    (on reprend vite le gun), un dernier essai au viseur : le coup parti compte quand même.
-- Le rayon envoyé au serveur va de l'œil au point touché.
do
	local DEFAUT = { portee = 10.5, lame = 0.6, pres = 5.5, anglePres = 70, visee = 1.8, colle = 2.5, duree = 0.30, -- (secours : le serveur envoie CONFIG.COUTEAU.JOUEUR ; 12-10 nuit : 9 -> 10,5)
		fenetres = { { 0.00, 0.19 }, { 0.06, 0.45 } } }
	local PAS_BALAYAGE = math.rad(1.2) -- entre deux images, un rayon tous les ~1,2° du balayage de la lame
	-- point de la boîte le plus proche du segment [a, b] (q) et point du segment le plus proche de q (s)
	local function proche(a, b, cf, demi)
		local ab = b - a
		local L2 = ab:Dot(ab)
		local function surSegment(p)
			local u = L2 > 1e-9 and math.clamp((p - a):Dot(ab) / L2, 0, 1) or 0
			return a + ab * u
		end
		local s = surSegment(cf.Position)
		local q = s
		for _ = 1, 6 do
			local o = cf:PointToObjectSpace(s)
			q = cf * Vector3.new(math.clamp(o.X, -demi.X, demi.X), math.clamp(o.Y, -demi.Y, demi.Y), math.clamp(o.Z, -demi.Z, demi.Z))
			s = surSegment(q)
		end
		return q, s
	end
	-- rayon (œil, dir unitaire) épais de LAME studs (ou « epaisseur ») contre la pièce : (ok, score, point de la pièce) ;
	-- score bas = meilleur
	local function toucheRayon(Z, oeil, dir, cf, taille, epaisseur)
		local q, s = proche(oeil, oeil + dir * Z.portee, cf, taille * 0.5)
		local v = q - oeil
		local dist = v.Magnitude
		if dist > Z.portee or v:Dot(dir) < -0.3 then return false end
		local lateral = (q - s).Magnitude
		if lateral > (epaisseur or Z.lame) then return false end
		return true, dist + lateral * 2, q
	end
	-- de près : tout autour à moins de COLLE studs de l'œil (sauf dans le dos), ou à moins de PRES studs dans un cône
	-- de ±ANGLE_PRES° autour du regard (un adversaire qui saute sur nous ou nous passe par-dessus)
	local function toucheColle(Z, oeil, look, cf, taille)
		local demi = taille * 0.5
		local q = proche(oeil, oeil, cf, demi) -- point du corps le plus proche de l'œil
		local v = q - oeil
		local dist = v.Magnitude
		if dist < 0.05 then return true, 0, q end
		if dist <= (Z.colle or 0) and math.deg(math.acos(math.clamp(v:Dot(look) / dist, -1, 1))) <= 100 then return true, dist, q end
		q = proche(oeil, oeil + look * Z.pres, cf, demi) -- point du corps le plus près du regard
		v = q - oeil
		dist = v.Magnitude
		if dist > Z.pres then return false end
		if dist >= 0.05 and math.deg(math.acos(math.clamp(v:Dot(look) / dist, -1, 1))) > Z.anglePres then return false end
		return true, dist, q
	end
	-- directions (repère caméra) de la pointe, du milieu et de la garde de la lame du couteau tenu
	-- (2026-12-31) un couteau à lui (SWITCHBACK, QUICKDRAW...) touche EXACTEMENT comme le Classic : sa lame affichée ne
	-- compte pas, on prend la lame du Classic jouant les gestes du Classic aux mêmes instants (S.fantome)
	local function dirsLame(cf)
		local vueM = camera:FindFirstChild("ArenaVueArme")
		local lame = vueM and vueM:FindFirstChild("Teinte_Lame")
		local aLui = S.vue and S.vue.aLui
		local fantome = aLui and S.vue.lameFantome
		if not fantome and (aLui or not lame) then return nil end -- (jamais la vraie lame d'un couteau à lui : le viseur seul)
		local place = fantome and fantome.cf or lame.CFrame
		local L = fantome and fantome.demi or lame.Size.Z * 0.5 -- la pointe est en -Z de la pièce
		local dirs = {}
		for i, z in ipairs({ -L, 0, L }) do
			dirs[i] = cf:PointToObjectSpace(place * Vector3.new(0, 0, z)).Unit
		end
		return dirs
	end
	-- cette direction (repère caméra) tombe-t-elle dans l'écran ?
	local function aLEcran(d, tanV, tanH)
		if d.Z > -0.02 then return false end
		return math.abs(d.X / -d.Z) <= tanH * 1.02 and math.abs(d.Y / -d.Z) <= tanV * 1.02
	end
	-- distance d'un point au segment [a, a + dir * L]
	local function distSegment(p, a, dir, L)
		local u = math.clamp((p - a):Dot(dir), 0, L)
		return (a + dir * u - p).Magnitude
	end
	local function visible(oeil, q, centre)
		local cartes = workspace:FindFirstChild("ArenaCartes")
		if not cartes then return true end
		paramsMurs.FilterDescendantsInstances = { cartes }
		for _, p in ipairs({ q, centre }) do
			local d = p - oeil
			if d.Magnitude < 0.4 then return true end
			local r = workspace:Raycast(oeil, d, paramsMurs)
			if r == nil or r.Distance >= d.Magnitude - 0.35 then return true end
		end
		return false
	end
	-- meilleure pièce touchée : de près, au viseur (si « viser »), ou par un des rayons de la lame. Rend
	-- { partie, score, dir } (dir = de l'œil vers le point touché, envoyé au serveur comme « regard »)
	local function chercher(Z, oeil, look, rayons, viser)
		local meilleur
		for _, modele in ipairs(ciblesTir()) do
			local hum = modele:FindFirstChildOfClass("Humanoid")
			local hrp = modele:FindFirstChild("HumanoidRootPart")
			if hum and hum.Health > 0 and hrp and not modele:FindFirstChild("ArenaProtection") then
				-- tri rapide : seulement les rayons qui passent près du perso (rayon de ~4,5 studs autour du bassin)
				local centre = hrp.Position
				local proches = {}
				for _, dirW in ipairs(rayons) do
					if distSegment(centre, oeil, dirW, Z.portee) <= 4.5 then table.insert(proches, dirW) end
				end
				local peutViser = viser and (centre - oeil).Magnitude <= Z.portee + 3.5
				if #proches > 0 or peutViser then
					for _, p in ipairs(modele:GetChildren()) do
						if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 1 and p.LocalTransparencyModifier < 1 then
							local taille = (p.Name == "UpperTorso" and HITBOX.TORSE_TAILLE) or (p.Name == "LowerTorso" and HITBOX.BASSIN_TAILLE) or p.Size
							local ok, score, q = false, nil, nil
							if peutViser then
								ok, score, q = toucheColle(Z, oeil, look, p.CFrame, taille)
								if not ok then ok, score, q = toucheRayon(Z, oeil, look, p.CFrame, taille, Z.visee) end
							end
							if not ok then
								for _, dirW in ipairs(proches) do
									local ok2, s2, q2 = toucheRayon(Z, oeil, dirW, p.CFrame, taille)
									if ok2 and (not ok or s2 < score) then ok, score, q = true, s2, q2 end
								end
							end
							if ok and (not meilleur or score < meilleur.score) and visible(oeil, q, p.Position) then
								local v = q - oeil
								meilleur = { partie = p, score = score, dir = v.Magnitude > 0.05 and v.Unit or look }
							end
						end
					end
				end
			end
		end
		return meilleur
	end
	RunService:BindToRenderStep("ArenaCouteauTouche", Enum.RenderPriority.Last.Value + 10, function()
		local c = S.coupTest
		if not c then return end
		local Z = CFG.couteauZone
		if not (Z and Z.lame and Z.fenetres and Z.visee and Z.duree) then Z = DEFAUT end
		local f = Z.fenetres[c.num or 1] or Z.fenetres[#Z.fenetres]
		local t = os.clock() - c.debut
		local viser = t <= Z.duree + 0.02 -- le viseur et la zone de près comptent de 0 à DUREE s après le clic
		local cf = camera.CFrame
		-- l'œil = la caméra (vue FPS) ; si la caméra est loin de la tête (vue reculée), on mesure depuis la tête
		local oeil = cf.Position
		local perso = joueur.Character
		local tete = perso and perso:FindFirstChild("Head")
		if tete and (oeil - tete.Position).Magnitude > 2.5 then oeil = tete.Position end
		local function envoyer(trouve)
			S.coupTest = nil
			if RE.CouteauTouche then
				RE.CouteauTouche:FireServer(trouve.partie, trouve.partie.Position, oeil, trouve.dir, workspace:GetServerTimeNow())
				-- (2026-12-18, FIN DE PARTIE / kills) le coup touche : retour tout de suite à l'écran (S.toucheCouteauLocale)
				if S.toucheCouteauLocale then S.toucheCouteauLocale(trouve.partie) end
			end
		end
		if S.mort or not S.outil or S.outil.Name ~= "Knife" then
			-- couteau rangé PENDANT le coup (on reprend vite le gun) : le coup parti compte quand même, dernier essai au viseur
			S.coupTest = nil
			if not S.mort and viser then
				local trouve = chercher(Z, oeil, cf.LookVector, {}, true)
				if trouve then envoyer(trouve) end
			end
			return
		end
		if t > math.max(f[2], Z.duree) + 0.02 then
			S.coupTest = nil
			return
		end
		local dirs = dirsLame(cf)
		-- rayons à travers la lame visible (pendant la fenêtre du coup) : pointe / milieu / garde, + le balayage depuis
		-- l'image d'avant (avant la fenêtre, on note juste où est la lame)
		local rayons = {}
		if dirs and t >= f[1] and t <= f[2] + 0.02 then
			local tanV = math.tan(math.rad(camera.FieldOfView) / 2)
			local vp = camera.ViewportSize
			local tanH = tanV * vp.X / math.max(vp.Y, 1)
			for i, d in ipairs(dirs) do
				local avant = c.prec and c.prec[i]
				local n = 1
				if avant then n = math.clamp(math.ceil(math.acos(math.clamp(avant:Dot(d), -1, 1)) / PAS_BALAYAGE), 1, 16) end
				for k = 1, n do
					local dk = avant and avant:Lerp(d, k / n).Unit or d
					if aLEcran(dk, tanV, tanH) then table.insert(rayons, cf:VectorToWorldSpace(dk)) end
				end
			end
		end
		c.prec = dirs
		local trouve = chercher(Z, oeil, cf.LookVector, rayons, viser)
		if trouve then envoyer(trouve) end
	end)
end

local function couteau()
	if not S.outil or S.outil.Name ~= "Knife" or not (enMatch() or S.vitrine) then return end -- (LOBBY v4 : + vitrine du lobby, sans réseau)
	if gesteBloque() then return end -- le couteau est encore en l'air
	couperPetitLancer()
	local t = os.clock()
	if t - S.dernierCouteau < CFG.couteau then return end
	-- comme le clip : le 1er coup part du repos ; si on enchaîne, le 2e suit, puis on recommence (1, 2, 1, 2...)
	if t - S.dernierCouteau > 1.2 then S.numCoup = 0 end
	S.dernierCouteau = t
	S.coupDepart = S.coupDebut and S.coupActuel or nil -- l'ancien coup n'était pas fini : on part de sa pose
	-- (2026-12-11) il coupe la coupe du finisher (bras sans vrille) : ce coup garde le bras sans vrille (voir COUP DE COUTEAU)
	S.coupStable = ((S.coupDepart and S.coupDepart.stable) or 0) > 0
	S.coupDebut = t
	S.coupGel = nil
	S.inspectDebut = nil
	S.coupVariation = 0.88 + math.random() * 0.12 -- jamais deux coups identiques
	if S.geste and S.geste.def.annulable then S.geste.annuleA = t end
	S.coteCoup = -S.coteCoup
	S.numCoup = (S.numCoup or 0) % 2 + 1 -- coups 1, 2, 1, 2... (COUPS_COUTEAU, déclarée plus bas dans le script)
	-- le touché d'un adversaire se décide pendant que la lame de CE coup balaie l'écran (bloc « LE TOUCHÉ SUIT LA LAME »)
	-- (LOBBY v4) vitrine d'armes du lobby (S.vitrine) : le même coup à l'écran, sans test de touché ni serveur
	S.coupTest = (not S.vitrine) and { debut = t, num = S.numCoup } or nil
	S.coupSons = {} -- le son du coup part au bon moment du geste (voir le bloc COUP DE COUTEAU)
	S.inspectDebut = nil
	if S.vitrine then return end
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	RE.Couteau:FireServer(camera.CFrame.LookVector, workspace:GetServerTimeNow(), hrp and hrp.Position or camera.CFrame.Position)
end

local function action()
	if S.mort or S.uiOuverte or not S.outil then return end
	if S.outil.Name == "Sheriff" then tirer() else couteau() end
end

-- (2026-12-22, le user : « fais en sorte qu'on puisse spam l'inspection, je crois qu'on peut pas avec le couteau ») chaque
-- appui la RELANCE, au couteau comme au Sheriff. Pour que la main ne saute pas, la nouvelle part de la pose où on en
-- était (S.poseInspect, gardée à chaque image) et la rejoint en 0,08 s (bloc « INSPECTION RELANCÉE »).
local function inspecter()
	if not S.outil or S.mort or S.rechargeDebut or S.vise then return end
	if S.outil.Name == "Knife" and S.geste then
		-- (2026-12-09) T pendant la sortie du couteau (lame en l'air) : l'inspection part toute seule dès qu'il est
		-- rattrapé et calé (avant : la touche était ignorée) ; (2026-12-10) pareil pour la sortie du couteau Hollyquill
		if (S.geste.nom == "sortieCouteau" or S.geste.nom == "sortieCouteauHolly" or S.geste.def.sortie) and S.geste.def.inspectApres then
			local depart = S.geste.debut + S.geste.def.inspectApres
			if os.clock() < depart then S.geste.inspectApres = depart return end
		end
	end
	if gesteBloque() then return end
	S.inspectFondu = nil
	if (S.geste or S.inspectDebut) and S.poseInspect then
		S.inspectFondu = table.clone(S.poseInspect)
		S.inspectFondu.debut = os.clock()
		if S.sonInspect and S.sonInspect.Parent then -- le long son de l'inspection d'avant est coupé (sinon ils s'empilent)
			TweenService:Create(S.sonInspect, TweenInfo.new(0.05), { Volume = 0 }):Play()
			Debris:AddItem(S.sonInspect, 0.1)
		end
	end
	if S.geste and S.geste.def.annulable then S.geste = nil end
	if S.outil.Name == "Knife" then
		if S.vue and S.vue.porteur == "droite" and not S.vue.vol then
			jouerGeste((S.vue.couteau and S.couteaux.inspection(S.vue)) or (S.vue.estHolly and "inspectionCouteauHolly") or "inspectionCouteau")
		end
		return
	end
	S.inspectDebut = os.clock()
	S.inspectEtapes = nil
end

-- vitesse gardée en l'air par un slide-jump : on garde l'inertie de la glissade (au moins ELAN.GARDE de sa vitesse
-- de départ, même si on saute tard), +12 % (ELAN.BONUS / BONUS_CHAINE) ; bornée par ELAN.MAX
-- (en enchaînant saut / glissade / saut / glissade on reste rapide sans accélérer à l'infini)
local function vitesseElan(g)
	local v = g and (g.vitesse or g.vDepart) or 34
	local garde = (g and g.vDepart or MVT.GLISSE_DEPART) * ELAN.GARDE
	local bonus = (S.glisseChaine or 0) == 0 and ELAN.BONUS or ELAN.BONUS_CHAINE
	return math.clamp(math.max(v, garde) * bonus, ELAN.MIN, ELAN.MAX)
end

-- MUR DEVANT (2026-12-07, bug du user : « slide, saut, je tape le mur et je suis buggé dans le mur ») : l'élan
-- du slide-jump imposait la vitesse à chaque image, même contre un mur -> le perso était plaqué dedans (collé en
-- l'air par le frottement, ou coincé). On cherche le mur sur le chemin (boîte de la taille du corps, au-dessus
-- des marches) pour retirer la part de la vitesse qui pousse dedans.
local paramsMur = RaycastParams.new()
paramsMur.FilterType = Enum.RaycastFilterType.Exclude
paramsMur.RespectCanCollide = true
local function murDevant(hrp, d, dist)
	paramsMur.FilterDescendantsInstances = { hrp.Parent, camera }
	return workspace:Blockcast(CFrame.new(hrp.Position + Vector3.new(0, 0.4, 0)), Vector3.new(1.8, 3.2, 1.8), d * dist, paramsMur)
end

-- SLIDE-JUMP « ÉCLAIR » (2026-12-07, clip du user : en enchaînant très vite, la vitesse retombait à ~40) : quand
-- glisser et sauter tombent presque en même temps à l'atterrissage (espace maintenu, ou les deux touches à la
-- fois), le perso ressautait AVANT que la glissade ait pu partir -> pas de slide-jump, l'élan s'usait. Maintenant
-- ce cas compte comme un vrai slide-jump : même vitesse qu'un slide-jump normal (voir vitesseElan).
local function elanSlideJump(hrp)
	if os.clock() - (S.elanSlide or 0) < 0.25 then return end -- déjà fait pour ce saut
	local v = hrp.AssemblyLinearVelocity
	local plat = Vector3.new(v.X, 0, v.Z)
	local dir = (S.elan and S.elan.v.Magnitude > 1 and S.elan.v.Unit) or (plat.Magnitude > 1 and plat.Unit)
	if not dir then return end
	local avant = math.max(S.elan and S.elan.v.Magnitude or 0, plat.Magnitude, MVT.GLISSE_DEPART * ELAN.GARDE)
	S.elan = { v = dir * math.clamp(avant * ELAN.BONUS_CHAINE, ELAN.MIN, ELAN.MAX), decolle = os.clock() }
	S.elanSlide = os.clock()
	S.glisseChaine = (S.glisseChaine or 0) + 1
	S.glisseEnchaine = os.clock() + 1.6
	S.glisseTampon = nil
	jouerSon("glisse")
end

local function appuiGlisser()
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	if not hum or not hrp or S.mort then return end
	if S.glisse then
		-- réappuyer pendant la glissade ne la coupe PLUS (comme Arène des revolvers : dans les clips du user, il
		-- réappuie souvent juste avant de sauter ; l'annuler faisait perdre tout l'élan du slide-jump)
		return
	end
	local vitesse = S.vitesseH
	-- glisser JUSTE APRÈS avoir sauté (0,15 s) : les deux touches presque en même temps = slide-jump quand même
	if not S.vol and os.clock() - (S.sautDebut or 0) < 0.15 and vitesse > 10 then
		elanSlideJump(hrp)
		return
	end
	-- appui un peu AVANT d'atterrir (ou pendant le vol d'un bumper) : on garde la demande et on glisse dès qu'on
	-- touche le sol
	if not S.auSol or S.vol then
		S.glisseTampon = os.clock()
		return
	end
	-- direction de la glissade : là où on va ; si on est presque arrêté (ex. pile à la fin d'un bumper, qui pose le
	-- perso à vitesse 0) mais qu'on appuie sur une direction, on glisse quand même vers là (2026-12-07)
	local v = hrp.AssemblyLinearVelocity
	local plat = Vector3.new(v.X, 0, v.Z)
	local entree = S.dirEntree or Vector3.zero
	entree = Vector3.new(entree.X, 0, entree.Z)
	-- (2026-12-19, demande du user) glissade ENCHAÎNÉE ou juste en ATTERRISSANT (glissade -> saut -> glissade en
	-- retombant) : elle part vers les TOUCHES, là où on veut aller, et plus dans le sens de l'élan du saut (elle garde
	-- toute sa vitesse, voir « depart » plus bas). Sans touche appuyée : comme avant, dans le sens où l'on va.
	local versTouches = entree.Magnitude > 0.1
		and (os.clock() < (S.glisseEnchaine or 0) or os.clock() - (S.atterriA or 0) < 0.35)
	local dirGlisse = (versTouches and entree.Unit) or (vitesse > 10 and plat.Magnitude > 1 and plat.Unit)
		or (entree.Magnitude > 0.1 and entree.Unit) or nil
	if dirGlisse then -- (> 10 : on peut glisser en visant, vitesse de visée 12) pas de temps d'attente : on peut reglisser aussitôt
		do
			-- vitesse de départ : 42, ou plus si on enchaîne juste après un slide-jump (on garde l'élan)
			local depart = MVT.GLISSE_DEPART
			local enchaine = os.clock() < (S.glisseEnchaine or 0)
			if enchaine then
				-- glissade ENCHAÎNÉE (glissade -> saut -> glissade à l'atterrissage...) : elle redonne le MÊME élan qu'une
				-- glissade normale, comme dans Arène des revolvers (la vitesse ne baisse plus d'un saut à l'autre) ;
				-- pas d'accélération infinie : le slide-jump reste borné par ELAN.MAX
				S.glisseChaine = (S.glisseChaine or 0) + 1
				depart = math.max(MVT.GLISSE_DEPART, S.elan and S.elan.v.Magnitude or 0)
			else
				S.glisseChaine = 0
				if S.elan then depart = math.max(depart, S.elan.v.Magnitude) end
			end
			S.glisseEnchaine = os.clock() + 1.6
			S.glisse = { debut = os.clock(), dir = dirGlisse, vDepart = math.min(depart, 78) }
			S.elan = nil
			S.glisseRecharge = os.clock() + 1.2
			S.sprint = false
			jouerSon("glisse")
		end
	end
	-- pas d'accroupi : à l'arrêt, la touche ne fait rien
end

local function relacheGlisser() end

---------------------------------------------------------------------------
-- TOUCHES
---------------------------------------------------------------------------
-- JUMP PADS (refaits le 2026-12-05, clip du user : en arrivant de côté, en glissade ou en sautant, le pad le faisait
-- à peine décoller puis l'envoyait dans un mur) : le perso est PILOTÉ à chaque image jusqu'au centre de la plateforme
-- du haut (attribut « Cible » du pad, posé par le serveur), quelle que soit sa vitesse en arrivant. Même calcul que
-- pour les bots (serveur) : parabole qui monte HAUT studs au-dessus de la cible, avance à plat qui ralentit en
-- arrivant (on se pose pile au centre, sans glisser hors de la plateforme).
local VOL_PAD = { HAUT = 9, GRAVITE = 150, RAPPEL = 10 }
local function volPad(depart, cible)
	local g = VOL_PAD.GRAVITE
	local apex = math.max(depart.Y, cible.Y) + VOL_PAD.HAUT
	local montee = math.sqrt(2 * (apex - depart.Y) / g)
	local descente = math.sqrt(2 * (apex - cible.Y) / g)
	return { depart = depart, cible = cible, duree = montee + descente, vy = g * montee, debut = os.clock() }
end
-- position et vitesse voulues t secondes après le départ
local function posVol(v, t)
	local g = VOL_PAD.GRAVITE
	local u = math.clamp(t / v.duree, 0, 1)
	local plat = Vector3.new(v.cible.X - v.depart.X, 0, v.cible.Z - v.depart.Z)
	local y = v.depart.Y + v.vy * t - 0.5 * g * t * t
	local pos = Vector3.new(v.depart.X, y, v.depart.Z) + plat * math.sin(u * math.pi / 2)
	local vit = plat * (math.cos(u * math.pi / 2) * math.pi / 2 / v.duree) + Vector3.new(0, v.vy - g * t, 0)
	return pos, vit
end
local padsListe = {}
local function lancerVolPad(pad)
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	if not hrp or not hum or hrp.Anchored or S.mort or S.vol then return end
	local now = os.clock()
	if now < (S.padRecharge or 0) then return end
	local rebond = pad:GetAttribute("Rebond")
	if type(rebond) == "number" then
		-- Vrai trampoline libre : propulse vers le haut dans la direction choisie + contrôle aérien WASD fluide
		local vel = hrp.AssemblyLinearVelocity
		local velH = Vector3.new(vel.X, 0, vel.Z)
		local ent = S.dirEntree
		local md = (ent and ent.Magnitude > 0.05) and Vector3.new(ent.X, 0, ent.Z) or Vector3.new(hum.MoveDirection.X, 0, hum.MoveDirection.Z)
		local dir = Vector3.zero
		if md.Magnitude > 0.08 then
			dir = md.Unit
		elseif velH.Magnitude > 4 then
			dir = velH.Unit
		end
		local vh = dir.Magnitude > 0 and math.clamp(math.max(velH.Magnitude, hum.WalkSpeed) * 1.25, 38, 54) or 0
		S.vol = nil
		S.padSource = "pad"
		S.padVelH = dir * vh
		S.padRebond = rebond
		S.padMaxH = 54
		S.padSteer = 5.2
		S.padDebut = now
		S.padFin = now + 1.15
		S.padAir = now + 1.35
		S.padAirT = now
		S.padRecharge = now + 0.45
		S.glisse = nil
		S.glisseTampon = nil
		S.elan = nil
		S.accroupi = false
		-- Freefall évite l'écrasement de AssemblyLinearVelocity.Y par JumpPower sur la frame suivante
		hum:ChangeState(Enum.HumanoidStateType.Freefall)
		hrp.AssemblyLinearVelocity = Vector3.new(S.padVelH.X, rebond, S.padVelH.Z)
		return
	end
	local cible = pad:GetAttribute("Cible")
	if typeof(cible) ~= "Vector3" then return end
	S.vol = volPad(hrp.Position, cible)
	S.padFin = S.vol.debut + S.vol.duree
	S.padRecharge = S.padFin + 0.5
	S.glisse = nil
	S.glisseTampon = nil
	S.elan = nil
	S.accroupi = false
	hum:ChangeState(Enum.HumanoidStateType.Jumping)
	local _, vit = posVol(S.vol, 0)
	hrp.AssemblyLinearVelocity = vit
end
-- à chaque image : un pad sous les pieds (même pris de côté, en glissade ou en retombant d'un saut) -> décollage ;
-- en vol libre (trampoline) -> contrôle directionnel fluide en l'air ; en vol guidé -> suit la parabole
local function majPads(hum, hrp)
	local now = os.clock()
	local v = S.vol
	if v then
		local t = now - v.debut
		if t >= v.duree then
			local vel = hrp.AssemblyLinearVelocity
			hrp.AssemblyLinearVelocity = Vector3.new(0, math.min(vel.Y, 0), 0)
			S.vol = nil
			if S.glisseTampon and now - S.glisseTampon < 0.5 then
				S.glisseTampon = nil
				appuiGlisser()
			end
			return
		end
		local pos, vit = posVol(v, t)
		hrp.AssemblyLinearVelocity = vit + (pos - hrp.Position) * VOL_PAD.RAPPEL
		local etat = hum:GetState()
		if t < v.duree * 0.8 and etat ~= Enum.HumanoidStateType.Jumping and etat ~= Enum.HumanoidStateType.Freefall then
			hum:ChangeState(Enum.HumanoidStateType.Freefall)
		end
		return
	end
	if S.padAir then
		local tVol = now - (S.padDebut or now)
		if now >= S.padAir or (tVol >= 0.22 and hum.FloorMaterial ~= Enum.Material.Air) then
			local vFin = S.padVelH
			local etaitBaril = (S.padSource == "baril")
			S.padAir = nil
			S.padVelH = nil
			S.padSource = nil
			S.padFin = nil -- libère immédiatement S.elan et GraviteEnPlus à l'atterrissage !
			if hum.FloorMaterial ~= Enum.Material.Air then
				-- Conservation d'élan à l'atterrissage d'un barrel-jump + fenêtre combo Double-Satchel (1,35 s)
				if etaitBaril and vFin and vFin.Magnitude > 26 then
					S.barilChainFin = now + 1.35
					S.barilVelPrec = vFin
				end
				if S.glisseTampon and now - S.glisseTampon < 0.5 then
					if etaitBaril and vFin and vFin.Magnitude > 26 then
						S.elan = { v = vFin * 0.92, decolle = now }
					end
					S.glisseTampon = nil
					appuiGlisser()
				elseif etaitBaril and vFin and vFin.Magnitude > 26 then
					S.elan = { v = vFin * 0.90, decolle = now }
				end
			end
		else
			local dt = math.clamp(now - (S.padAirT or now), 0, 0.05)
			S.padAirT = now
			local vel = hrp.AssemblyLinearVelocity
			local curH = S.padVelH or Vector3.new(vel.X, 0, vel.Z)
			local ent = S.dirEntree
			local md = (ent and ent.Magnitude > 0.05) and Vector3.new(ent.X, 0, ent.Z) or Vector3.new(hum.MoveDirection.X, 0, hum.MoveDirection.Z)
			local maxH = S.padMaxH or 54
			local steer = S.padSteer or 5.2
			if S.padSource == "baril" then
				-- Physique d'air-strafe fluide façon Raze (conserve le momentum stacké, courbe douce vers WASD, frein si sens opposé)
				curH *= math.exp(-dt * 0.22)
				local curMag = curH.Magnitude
				if md.Magnitude > 0.05 then
					local mdU = md.Unit
					if curMag > 6 then
						local align = (curH / curMag):Dot(mdU)
						if align < -0.55 then
							-- Appui opposé : freinage contrôlé pour viser précisément un rebord ou une passerelle
							curH *= math.exp(-dt * 3.8)
						else
							-- Virage air-strafe qui garde toute la vitesse stackée
							local a1 = math.atan2(curH.X, curH.Z)
							local ecart = (math.atan2(mdU.X, mdU.Z) - a1 + math.pi) % (2 * math.pi) - math.pi
							local a = a1 + math.clamp(ecart, -steer * dt, steer * dt)
							local vitCible = math.clamp(math.max(curMag, 38), 26, maxH)
							curH = Vector3.new(math.sin(a), 0, math.cos(a)) * vitCible
						end
					else
						curH = curH:Lerp(mdU * 38, math.clamp(dt * 4.5, 0, 1))
					end
				end
			elseif md.Magnitude > 0.05 then
				local cibleV = math.max(46, math.min(maxH, curH.Magnitude))
				curH = curH:Lerp(md.Unit * cibleV, math.clamp(dt * steer, 0, 1))
			end
			-- Sécurité anti-mur / anti-clipping en vol (trampoline & double-satchel) : retire la composante rentrant dans le mur
			local hMag = curH.Magnitude
			if hMag > 1 then
				local mur = murDevant(hrp, curH / hMag, hMag * dt + 1.6)
				if mur then
					local n = Vector3.new(mur.Normal.X, 0, mur.Normal.Z)
					if n.Magnitude > 0.3 then
						n = n.Unit
						local dedans = curH:Dot(n)
						if dedans < 0 then curH -= n * dedans end
					end
				end
			end
			S.padVelH = curH
			if S.padSource == "baril" then S.barilVelPrec = curH end
			local vy = vel.Y
			if tVol < 0.07 then
				paramsMur.FilterDescendantsInstances = { hrp.Parent, camera }
				local plaf = workspace:Raycast(hrp.Position, Vector3.new(0, 4.5, 0), paramsMur)
				if not plaf then
					local minVy = (S.padRebond or 108) - workspace.Gravity * tVol
					if vy < minVy then vy = minVy end
				end
				if hum:GetState() ~= Enum.HumanoidStateType.Freefall then
					hum:ChangeState(Enum.HumanoidStateType.Freefall)
				end
			end
			hrp.AssemblyLinearVelocity = Vector3.new(curH.X, vy, curH.Z)
		end
	end
	if S.mort or now < (S.padRecharge or 0) then return end
	local p = hrp.Position
	for i = #padsListe, 1, -1 do
		local pad = padsListe[i]
		if not pad.Parent then
			table.remove(padsListe, i)
		else
			local d = p - pad.Position
			local r = math.max(pad.Size.X, pad.Size.Z) / 2 + 1.2
			if d.Y > -1 and d.Y < 4.5 and d.X * d.X + d.Z * d.Z <= r * r then
				lancerVolPad(pad)
				return
			end
		end
	end
end
local function brancherPad(pad)
	if not table.find(padsListe, pad) then table.insert(padsListe, pad) end
	pad.Touched:Connect(function(touche)
		local perso = joueur.Character
		if perso and touche:IsDescendantOf(perso) then lancerVolPad(pad) end
	end)
end
for _, pad in ipairs(CollectionService:GetTagged("ArenaPad")) do brancherPad(pad) end
CollectionService:GetInstanceAddedSignal("ArenaPad"):Connect(brancherPad)

-- réapparaître dans le match (pendant le mode spectateur) ; sinon retour au lobby au bout de 10 s
local function demanderReapparition()
	if not S.mort or S.reapDemandee then return end
	S.reapDemandee = true
	UI.mortChrono.Text = "RESPAWNING..."
	RE.Reapparaitre:FireServer()
end

---------------------------------------------------------------------------
-- MODE SPECTATEUR (après la mort) : on suit ton tueur, clic gauche = joueur suivant
---------------------------------------------------------------------------
local function combattantsVivants()
	local liste = {}
	for _, p in ipairs(Players:GetPlayers()) do
		if p ~= joueur and p:GetAttribute("EnArene") and p.Character then table.insert(liste, p.Character) end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then
		for _, m in ipairs(bots:GetChildren()) do table.insert(liste, m) end
	end
	local vivants = {}
	for _, m in ipairs(liste) do
		local h = m:FindFirstChildOfClass("Humanoid")
		if h and h.Health > 0 and m:FindFirstChild("HumanoidRootPart") then table.insert(vivants, m) end
	end
	table.sort(vivants, function(a, b) return a.Name < b.Name end)
	return vivants
end

local function regarder(m)
	S.spec = m
	S.specPerdu = nil
	S.specSnap = true
	if m then
		local p = Players:GetPlayerFromCharacter(m)
		UI.specNom.Text = string.upper(p and p.DisplayName or m.Name)
		UI.specTag.Visible = (m == S.specTueur)
		UI.specVieZone.Visible = true
	else
		UI.specNom.Text = "NO ONE TO SPECTATE"
		UI.specTag.Visible = false
		UI.specVieZone.Visible = false
	end
end

local function specSuivant(sens)
	local l = combattantsVivants()
	if #l == 0 then regarder(nil) return end
	local i = table.find(l, S.spec) or 0
	i = (i - 1 + (sens or 1)) % #l + 1
	regarder(l[i])
end

-- caméra à la 3e personne derrière l'épaule du joueur regardé, sans passer à travers les murs
local function cameraSpectateur(dt)
	local m = S.spec
	local h = m and m.Parent and m:FindFirstChildOfClass("Humanoid")
	local r = m and m.Parent and m:FindFirstChild("HumanoidRootPart")
	if not (h and r and h.Health > 0) then
		UI.specVieZone.Visible = false
		-- il est mort / parti : on reste 1 seconde puis on passe au suivant
		S.specPerdu = S.specPerdu or os.clock()
		if os.clock() - S.specPerdu > 1 then specSuivant(1) end
		return
	end
	-- mise à jour en direct des PV du joueur regardé
	do
		local pv = math.max(0, h.Health)
		local frac = math.clamp(pv / math.max(1, h.MaxHealth), 0, 1)
		UI.specVieZone.Visible = true
		UI.specVieBarre.Size = UDim2.fromScale(frac, 1)
		UI.specVieBarre.BackgroundColor3 = frac > 0.5 and VIE_PLEINE or (frac > 0.25 and VIE_JAUNE or VIE_ROUGE)
		UI.specVieTxt.Text = tostring(math.ceil(pv))
	end
	local look = r.CFrame.LookVector
	look = Vector3.new(look.X, 0, look.Z)
	look = look.Magnitude > 0.01 and look.Unit or Vector3.new(0, 0, -1)
	local droite = look:Cross(Vector3.yAxis)
	-- la tête du joueur regardé peut être sous un mur en pente : on part de son centre (toujours hors des murs)
	local tete = pointLibre(r.Position, r.Position + Vector3.new(0, 1.6, 0), 0.4)
	local voulu = tete - look * 7.5 + droite * 1.8 + Vector3.new(0, 1.4, 0)
	paramsTir.FilterDescendantsInstances = { m, joueur.Character, camera, effetsLocaux }
	local res = workspace:Raycast(tete, voulu - tete, paramsTir)
	if res then
		local d = (res.Position - tete).Magnitude
		voulu = tete + (voulu - tete).Unit * math.max(0.5, d - 0.6)
	end
	voulu = pointLibre(tete, voulu, 0.4)
	local cfV = CFrame.lookAt(voulu, tete + look * 8)
	if S.specSnap then
		camera.CFrame = cfV
		S.specSnap = false
	else
		camera.CFrame = camera.CFrame:Lerp(cfV, math.min(1, dt * 10))
	end
	-- le glissement en douceur peut couper un coin de mur : on revérifie la position finale
	local c = camera.CFrame
	camera.CFrame = c - c.Position + pointLibre(tete, c.Position, 0.4)
end

UserInputService.InputBegan:Connect(function(input, gpe)
	if not S.enArene then return end
	-- n'importe quelle touche : on n'est plus « à l'arrêt » ; un geste pour s'occuper s'arrête en douceur
	S.dernierInput = os.clock()
	if S.geste and S.geste.def.annulable and not (S.vue and S.vue.vol) then
		S.geste.annuleA = S.geste.annuleA or os.clock()
	end
	local T = REG.touches
	if S.mort and not gpe then
		if correspond(input, T.Sauter) then demanderReapparition() return end
		if correspond(input, T.Tirer) then specSuivant(1) return end
		if correspond(input, T.Viser) then specSuivant(-1) return end
	end
	if correspond(input, T.Menu) and not gpe then
		joueur:SetAttribute("DemandePause", os.clock())
		return
	end
	if correspond(input, T.Scores) and not gpe then
		UI.tableau.Visible = true
		majTableau()
		return
	end
	if gpe or S.uiOuverte then return end
	if correspond(input, T.Tirer) then
		S.tirMaintenu = true -- (couteau : rester appuyé = coups en continu, voir plus bas)
		action()
	end
	if correspond(input, T.Viser) and not S.rechargeDebut then S.viseMaintenu = true end -- pas de visée pendant la recharge
	if correspond(input, T.Recharger) then demanderRecharge() end
	if correspond(input, T.Glisser) then appuiGlisser() end
	if correspond(input, T.Inspecter) then inspecter() end
	if correspond(input, T.Arme1) then equiperNom("Sheriff") end
	if correspond(input, T.Arme2) then equiperNom("Knife") end
	-- ARME RAPIDE (2026-12-07, le user : touche Q, réglable dans le menu) : du Sheriff au couteau et inversement
	if correspond(input, T.ArmeRapide) then equiperNom((S.outil and S.outil.Name == "Sheriff") and "Knife" or "Sheriff") end
end)

-- (2026-12-21) VISÉE AU DOIGT, comme Arène des revolvers (clips mobile du user mesurés image par image) : FIRE maintenu
-- avec le Sheriff = visée, le coup part quand on RELÂCHE (même si le doigt a glissé hors du bouton). Si la cadence ou la
-- sortie de l'arme ne le permet pas encore, il part dès que possible (CFG.VISEE_DOIGT.ATTENTE s au plus) ; l'arme, elle,
-- est déjà revenue en main (2026-12-23). Recharge, changement d'arme, mort ou menu pendant l'appui = pas de coup.
-- (Fonctions rangées dans S : pas de local de plus au niveau du script, limite des registres Luau.)
S.essaiTirDiffere = function()
	if not S.tirDiffere then return end
	if os.clock() > S.tirDiffere or S.mort or S.uiOuverte or S.rechargeDebut or not (S.outil and S.outil.Name == "Sheriff") then
		S.tirDiffere = nil
		return
	end
	local avant = S.dernierTir
	tirer()
	if S.dernierTir ~= avant then S.tirDiffere = nil end -- parti (ou clic à vide : la recharge suit)
end
S.relacheTirMobile = function()
	if not S.tirAuRelache then return end
	S.tirAuRelache = nil
	if S.mort or S.uiOuverte or S.rechargeDebut or not (S.outil and S.outil.Name == "Sheriff") then return end
	S.tirDiffere = os.clock() + CFG.VISEE_DOIGT.ATTENTE
	S.essaiTirDiffere()
end

UserInputService.InputEnded:Connect(function(input)
	local T = REG.touches
	if correspond(input, T.Scores) then UI.tableau.Visible = false end
	if correspond(input, T.Viser) then S.viseMaintenu = false end
	if correspond(input, T.Glisser) then relacheGlisser() end
	if correspond(input, T.Tirer) then S.tirMaintenu = false end
	if input == S.tirAuRelache then S.relacheTirMobile() end
	if input == S.tirMobile then S.tirMobile = nil end
end)

-- COUPS DE COUTEAU EN CONTINU (2026-12-07, le user : « rester appuyé pour mettre des coups sans s'arrêter ») : tant
-- que le tir est maintenu (souris, ou bouton FIRE sur mobile) avec le couteau en main, un nouveau coup part dès que
-- le précédent le permet (la même cadence qu'en cliquant très vite : CFG.couteau)
RunService.Heartbeat:Connect(function()
	if S.tirMobile and S.tirMobile.UserInputState ~= Enum.UserInputState.Begin and S.tirMobile.UserInputState ~= Enum.UserInputState.Change then
		if S.tirMobile == S.tirAuRelache then S.relacheTirMobile() end -- (2026-12-21) visée au doigt : le relâché tire
		S.tirMobile = nil -- (doigt levé, même hors du bouton)
	end
	S.essaiTirDiffere() -- (2026-12-21) relâché pendant la cadence : le coup part dès qu'elle le permet
	if S.tirMaintenu and not S.tirManette and not estEnfonce(REG.touches.Tirer) then S.tirMaintenu = false end -- relâché hors du jeu (menu, alt-tab)
	if not (S.tirMaintenu or S.tirMobile) or not S.enArene or S.mort or S.uiOuverte then return end
	if S.outil and S.outil.Name == "Knife" and os.clock() - (S.dernierCouteau or 0) >= CFG.couteau then couteau() end
end)

UserInputService.InputChanged:Connect(function(input, gpe)
	if not S.enArene or gpe or S.uiOuverte then return end
	if input.UserInputType == Enum.UserInputType.MouseWheel then
		equiperNom((S.outil and S.outil.Name == "Sheriff") and "Knife" or "Sheriff")
	end
end)

-- caméra au doigt (partie droite de l'écran, JAMAIS la zone du joystick)
-- (2026-12-22, le user : « si je me déplace de gauche à droite, la cam ne bouge pas ») avant, la zone caméra commençait à
-- 35 % de l'écran alors que le joystick de Roblox va jusqu'à 40 % : un pouce posé entre les deux faisait marcher ET
-- tournait la caméra. Elle commence maintenant après le bord du joystick (et jamais avant 42 %).
S.bordJoystick = function()
	local bord = camera.ViewportSize.X * 0.42
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	local tg = pg and pg:FindFirstChild("TouchGui")
	local zone = tg and tg:FindFirstChild("TouchControlFrame")
	for _, nom in ipairs({ "DynamicThumbstickFrame", "ThumbstickFrame" }) do
		local f = zone and zone:FindFirstChild(nom)
		if f and f:IsA("GuiObject") and f.Visible then
			bord = math.max(bord, math.min(f.AbsolutePosition.X + f.AbsoluteSize.X, camera.ViewportSize.X * 0.5))
		end
	end
	return bord
end
UserInputService.TouchStarted:Connect(function(touch, gpe)
	if gpe or not S.enArene then return end
	if touch.Position.X > S.bordJoystick() then S.toucheCamera = touch end
end)
UserInputService.TouchMoved:Connect(function(touch)
	-- (2026-12-22, 2e passe) le pouce posé sur FIRE dirige AUSSI la caméra, comme dans Arène : on vise en le glissant,
	-- on tire en le levant (avant, il fallait un 3e doigt pour viser en marchant)
	if touch == S.toucheCamera or (touch == S.tirMobile and S.enArene and not S.uiOuverte) then
		S.toucheDelta += Vector2.new(touch.Delta.X, touch.Delta.Y)
	end
end)
UserInputService.TouchEnded:Connect(function(touch)
	if touch == S.toucheCamera then S.toucheCamera = nil end
end)

-- bouton FIRE : avec le couteau, le coup part dès qu'on appuie, et le garder appuyé = coups en continu (voir plus haut)
-- (2026-12-21) avec le Sheriff, comme Arène des revolvers : appuyer = viser, RELÂCHER = tirer (S.relacheTirMobile) ;
-- chargeur vide = recharge tout de suite, comme avant
UI.mTir.InputBegan:Connect(function(input)
	-- (2026-12-22) le doigt de la caméra qui PASSE sur le bouton en glissant n'est pas un appui (un coup partait tout seul)
	if input == S.toucheCamera then return end
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
		-- (2026-12-23) deux pouces qui se relaient sur FIRE : le nouvel appui vaut relâché du précédent (son coup n'est pas perdu)
		if S.tirAuRelache and S.tirAuRelache ~= input then S.relacheTirMobile() end
		S.tirMobile = input
		S.appuisTir = (S.appuisTir or 0) + 1
		S.tirAuRelache = nil
		local sheriff = S.outil and S.outil.Name == "Sheriff" and not S.rechargeDebut and not S.mort and not S.uiOuverte
		if sheriff and S.balles > 0 then
			S.tirAuRelache = input
			S.viseJusqua = os.clock() + CFG.VISEE_DOIGT.MINI
		elseif sheriff then
			-- (2026-12-23) barillet vide, juste après la dernière balle : l'appui attend la cadence au lieu d'être ignoré, puis recharge
			S.tirDiffere = os.clock() + CFG.VISEE_DOIGT.ATTENTE
			S.essaiTirDiffere()
		else
			action()
		end
	end
end)
UI.mSwap.Activated:Connect(function() equiperNom((S.outil and S.outil.Name == "Sheriff") and "Knife" or "Sheriff") end)
UI.mRecharge.Activated:Connect(demanderRecharge)
UI.mAccroupi.Activated:Connect(appuiGlisser)
-- INSPECTER (2026-12-22) : part dès que le doigt touche (pas quand il se lève), pour pouvoir le marteler
UI.mInspecte.InputBegan:Connect(function(input)
	if input == S.toucheCamera or S.uiOuverte then return end
	if input.UserInputState ~= Enum.UserInputState.Begin then return end -- (un doigt qui glisse dessus n'est pas un appui)
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then inspecter() end
end)
if UI.mMenu then UI.mMenu.Activated:Connect(function() joueur:SetAttribute("DemandePause", os.clock()) end) end
UI.mortBouton.Activated:Connect(function() if S.mort then specSuivant(1) end end)
UI.mortLobby.Activated:Connect(demanderReapparition)
-- (2026-12-30) LE TOUT PREMIER MATCH, AU DOIGT : le but de la partie en clair, puis comment tirer (jusqu'à 3 appuis sur FIRE,
-- 20 s au plus). Le bouton INSPECTER, collé à FIRE, n'arrive qu'après ce match (des doigts l'attrapaient par erreur).
-- S.nouveauDoigt() : au doigt, et sa première caisse est encore à gagner (attribut « Lobby », pc = true)
S.nouveauDoigt = function()
	local brut = joueur:GetAttribute("Lobby")
	return TACTILE and type(brut) == "string" and string.find(brut, '"pc":true', 1, true) ~= nil
end
if TACTILE then
	local function majInspecte() UI.mInspecte.Visible = not S.nouveauDoigt() end
	joueur:GetAttributeChangedSignal("Lobby"):Connect(majInspecte)
	majInspecte()
	task.spawn(function()
		local vu, butDit = 0, false
		while vu < 24 and (S.appuisTir or 0) < 3 do
			local dt = task.wait(0.2)
			if type(joueur:GetAttribute("Lobby")) == "string" and not S.nouveauDoigt() then break end
			local oui = S.nouveauDoigt() and S.enArene and not S.mort and not S.uiOuverte and UI.combat.Visible
			if oui then
				vu += dt
				if not butDit then
					butDit = true
					UI.annonce.TextSize = 27
					apparaitre(UI.annonce, "Free For All  ·  Most kills wins", 3.6, THEME.accent)
				end
			end
			local aider = oui and vu > 4.2 -- (le but d'abord, seul)
			UI.aideTir.Visible = aider
			UI.Ecran.alerte(UI.mTir, aider)
		end
		UI.aideTir.Visible = false
		UI.Ecran.alerte(UI.mTir, false)
	end)
end
UI.mortRetour.Activated:Connect(function()
	if not S.mort or S.reapDemandee then return end
	S.reapDemandee = true
	UI.mortChrono.Text = "BACK TO LOBBY..."
	RE.Jouer:FireServer(false)
end)
-- MANETTE (2026-12-22 : avant, rien ne marchait à la manette en match). Système d'entrées à jour de Roblox (InputContext /
-- InputAction), actif seulement en match, hors menu, quand la manette est l'entrée préférée. Bouger (stick gauche) et
-- sauter (A) restent ceux de Roblox. Stick droit = caméra (CFG.MANETTE), R2 = tirer, L2 = viser, X = recharger, B =
-- glisser, Y = changer d'arme, croix haut = inspecter, croix droite = scores, croix bas = menu ; mort : A = réapparaître,
-- R2 / L2 = joueur suivant / précédent. (Tout reste dans ce bloc : limite des registres Luau.)
S.stickCamera = Vector2.zero
S.lireStick = function() return Vector2.zero end
do
	local ok, err = pcall(function()
		local ctx = Instance.new("InputContext")
		ctx.Name = "ManetteArene"
		ctx.Enabled = false
		local function act(nom, touche, sorte)
			local a = Instance.new("InputAction")
			a.Name = nom
			a.Type = sorte or Enum.InputActionType.Bool
			local b = Instance.new("InputBinding")
			b.KeyCode = touche
			b.Parent = a
			a.Parent = ctx
			return a
		end
		local function quand(nom, touche, appui, relache)
			local a = act(nom, touche)
			a.Pressed:Connect(function() if S.enArene and not S.uiOuverte then appui() end end)
			if relache then a.Released:Connect(relache) end
		end
		local regard = act("Regard", Enum.KeyCode.Thumbstick2, Enum.InputActionType.Direction2D)
		quand("Tirer", Enum.KeyCode.ButtonR2, function()
			if S.mort then specSuivant(1) return end
			S.tirManette, S.tirMaintenu = true, true -- (couteau : rester appuyé = coups en continu)
			action()
		end, function() S.tirManette, S.tirMaintenu = false, false end)
		quand("Viser", Enum.KeyCode.ButtonL2, function()
			if S.mort then specSuivant(-1) return end
			if not S.rechargeDebut then S.viseMaintenu = true end
		end, function() S.viseMaintenu = false end)
		quand("Recharger", Enum.KeyCode.ButtonX, function() if not S.mort then demanderRecharge() end end)
		quand("Glisser", Enum.KeyCode.ButtonB, function() if not S.mort then appuiGlisser() end end, function() relacheGlisser() end)
		quand("Arme", Enum.KeyCode.ButtonY, function()
			if not S.mort then equiperNom((S.outil and S.outil.Name == "Sheriff") and "Knife" or "Sheriff") end
		end)
		quand("Inspecter", Enum.KeyCode.DPadUp, function() inspecter() end)
		quand("Scores", Enum.KeyCode.DPadRight, function()
			UI.tableau.Visible = true
			majTableau()
		end, function() UI.tableau.Visible = false end)
		quand("Menu", Enum.KeyCode.DPadDown, function() joueur:SetAttribute("DemandePause", os.clock()) end)
		quand("Reapparaitre", Enum.KeyCode.ButtonA, function() if S.mort then demanderReapparition() end end)
		ctx.Parent = ReplicatedStorage
		local function maj()
			local manette = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
			ctx.Enabled = manette and joueur:GetAttribute("EnArene") == true and joueur:GetAttribute("UIOuverte") ~= true
			if not ctx.Enabled and S.tirManette then S.tirManette, S.tirMaintenu, S.viseMaintenu = false, false, false end
		end
		UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(maj)
		joueur:GetAttributeChangedSignal("EnArene"):Connect(maj)
		joueur:GetAttributeChangedSignal("UIOuverte"):Connect(maj)
		maj()
		-- le stick droit de cette image, en « pixels » comme le doigt et la souris ; S.stickCamera = sa poussée (0 à 1)
		S.lireStick = function(dt)
			local v = ctx.Enabled and regard:GetState() or Vector2.zero
			local M = CFG.MANETTE
			local m = v.Magnitude
			if m <= M.ZONE_MORTE then
				S.stickCamera = Vector2.zero
				return S.stickCamera
			end
			S.stickCamera = v / m * math.min(1, (m - M.ZONE_MORTE) / (1 - M.ZONE_MORTE)) ^ M.COURBE
			return Vector2.new(S.stickCamera.X, -S.stickCamera.Y * M.VERTICAL) * (math.rad(M.VITESSE) * dt / 0.0022)
		end
	end)
	if not ok then warn("[ArenaJeu] manette : " .. tostring(err)) end
end

-- AFK : on prévient le serveur (au plus toutes les 2 s) dès qu'on touche une touche, un bouton de souris,
-- l'écran (mobile) ou la manette ; 30 s sans rien en match = retour au lobby (voir serveur, CONFIG.AFK)
local dernierEnvoiActif = 0
UserInputService.InputBegan:Connect(function(input)
	local t = input.UserInputType
	if t == Enum.UserInputType.MouseMovement or t == Enum.UserInputType.Focus then return end
	local now = os.clock()
	if now - dernierEnvoiActif > 2 then
		dernierEnvoiActif = now
		RE.Actif:FireServer()
	end
end)
if UI.boutonSlot1 then UI.boutonSlot1.Activated:Connect(function() equiperNom("Sheriff") end) end
if UI.boutonSlot2 then UI.boutonSlot2.Activated:Connect(function() equiperNom("Knife") end) end

-- Synchronisation temps réel du COMPTEUR RGX (vue FPS + modèles 3e personne) : depuis le 2026-12-09 il affiche les
-- KILLS À VIE de l'arme (attribut « KillsArmes », par famille de skin), plus la série persistante
S.killStreakPersistant = tonumber(joueur:GetAttribute("KillStreakPersistant")) or 0
S.serieKillsRGX = 0 -- série de sons de kill de la partie (voir jouerSonKill)
local function syncCompteurMonde(pl)
	if not (pl and animsSkins and animsSkins.majCompteur and animsSkins.killsArme) then return end
	local ch = pl.Character
	local tool = ch and ch:FindFirstChild("Sheriff")
	local ec = tool and tool:FindFirstChild("Compteur_Ecran")
	if ec then
		pcall(animsSkins.majCompteur, ec, animsSkins.killsArme(pl, tool:GetAttribute("Skin")), nil, tool:GetAttribute("AccentRGX"))
	end
end
local function brancherCompteurJoueur(pl)
	-- Ne jamais afficher le SurfaceGui 3e personne sur notre propre personnage (invisible en FPS : sinon il flotte dans le vide)
	if pl == joueur then return end
	local function surPersoPl(ch)
		ch.ChildAdded:Connect(function(o)
			if o:IsA("Tool") and o.Name == "Sheriff" then
				task.defer(syncCompteurMonde, pl)
			end
		end)
		task.defer(syncCompteurMonde, pl)
	end
	if pl.Character then surPersoPl(pl.Character) end
	pl.CharacterAdded:Connect(surPersoPl)
	pl:GetAttributeChangedSignal("KillsArmes"):Connect(function()
		syncCompteurMonde(pl)
	end)
end
for _, pl in ipairs(Players:GetPlayers()) do brancherCompteurJoueur(pl) end
Players.PlayerAdded:Connect(brancherCompteurJoueur)

joueur:GetAttributeChangedSignal("KillStreakPersistant"):Connect(function()
	S.killStreakPersistant = tonumber(joueur:GetAttribute("KillStreakPersistant")) or 0
end)
-- (2026-12-09) un kill au Sheriff fait monter les kills à vie de son skin : l'écran du RGX en main se met à jour avec
-- son flash de kill (« overdrive » à partir du 5e kill de la série en cours). La série de SONS ne dépend plus de lui.
joueur:GetAttributeChangedSignal("KillsArmes"):Connect(function()
	local vue = S.vue
	if not (vue and vue.type == "Sheriff" and vue.estRGX and animsSkins and animsSkins.killsArme and animsSkins.notifierKillStreak) then return end
	local nv = animsSkins.killsArme(joueur, vue.skinId)
	local anc = vue.killsAffiches or nv
	vue.killsAffiches = nv
	pcall(animsSkins.notifierKillStreak, vue, nv, (nv > anc) and "kill" or nil, REG.volEffets, S.serieKillsRGX)
end)

joueur:GetAttributeChangedSignal("Balles"):Connect(function()
	S.balles = joueur:GetAttribute("Balles") or S.balles
	majMunitions()
end)
-- (LOBBY v4) le début de la recharge est rangé dans S.debutRecharge (mêmes lignes qu'avant) : la vitrine d'armes du
-- lobby le rejoue sans serveur ; en match, c'est toujours l'attribut « Recharge » du serveur qui l'appelle
S.debutRecharge = function()
	S.rechargeDebut = os.clock()
	S.rechargeDepart = S.balles
	-- la recharge annule la visée : il faudra recliquer pour viser une fois la recharge finie
	S.viseMaintenu = false
	S.viseMobile = false
	S.tirAuRelache, S.tirDiffere = nil, nil -- (2026-12-21) visée au doigt : relâcher FIRE ne tirera pas
	S.ballesAffichees = S.balles
	S.douillesEjectees = false
	S.ejecterMaintenant = false
	S.inspectDebut = nil
	if not (S.vue and (S.vue.estRGX or S.vue.estEpic)) then
		jouerSon("recharge")
		task.delay(CFG.recharge * 0.75, function()
			if S.rechargeDebut then jouerSon("recharge") end
		end)
	end
end
joueur:GetAttributeChangedSignal("Recharge"):Connect(function()
	if joueur:GetAttribute("Recharge") then
		S.debutRecharge()
	else
		S.rechargeDebut = nil
		local avant = S.ballesAffichees
		S.ballesAffichees = nil
		S.balles = joueur:GetAttribute("Balles") or S.balles
		-- si le serveur finit avant l'affichage, les dernières balles « arrivent » quand même
		if avant and S.balles > avant and not (S.outil and S.outil.Name == "Knife") then
			for i = avant + 1, S.balles do popBalle(i) end
		end
	end
	majMunitions()
end)
joueur:GetAttributeChangedSignal("UIOuverte"):Connect(function()
	S.uiOuverte = joueur:GetAttribute("UIOuverte") == true
	if S.uiOuverte then
		S.viseMaintenu = false
		UI.tableau.Visible = false
	end
end)

---------------------------------------------------------------------------
-- MODE ARÈNE / MENU + PERSONNAGE
---------------------------------------------------------------------------
local function appliquerMode()
	-- (LOBBY v4) la vitrine d'armes du lobby se ferme d'abord : la vue FPS, la caméra et l'état d'ArenaJeu reviennent
	if S.vitrine and S.fermerVitrine then pcall(S.fermerVitrine) end
	-- (2026-12-13, LOBBY v5, bug du réticule) pas de vue FPS / HUD / réticule tant que le serveur prépare le perso du
	-- match (attribut EntreeArene) : avant, tout ça s'appliquait à l'ancien perso du lobby (écran bleu dans le portail)
	S.enArene = joueur:GetAttribute("EnArene") == true and joueur:GetAttribute("EntreeArene") ~= true
	UI.combat.Visible = S.enArene and not S.mort
	UI.haut.Visible = S.enArene
	if TACTILE then UI.feed.Visible = S.enArene end -- (2026-12-21) petit écran : pas de fil des kills au lobby
	majControles()
	if S.enArene then
		if S.outil and not S.vue then construireVue(S.outil) end
	else
		detruireVue()
		UI.mort.Visible = false
		UI.tableau.Visible = false
	end
end
joueur:GetAttributeChangedSignal("EnArene"):Connect(appliquerMode)

-- (2026-12-13, LOBBY v5) ÉCRAN D'ENTRÉE DANS LE MATCH. Pendant que le serveur prépare le perso du match (attribut
-- EntreeArene ; (2026-12-23, demande du user) le temps que la map et les bots soient VRAIMENT chargés chez lui, 8 s au plus :
-- ReplicatedStorage.ChargementMap + ServerScriptService.EntreeMatch), un écran sombre avec le nom de la map couvre l'ancien
-- perso du lobby ; il s'efface dès que le nouveau perso est placé et que la vue FPS a pris sa place.
do
	local tg = Instance.new("ScreenGui")
	tg.Name = "ArenaTransition"
	tg.IgnoreGuiInset = true
	tg.ResetOnSpawn = false
	tg.DisplayOrder = 19 -- sous le flash du portail du lobby (20), au-dessus de tout le reste
	tg.Enabled = false
	tg.Parent = joueur:WaitForChild("PlayerGui")
	local fond = Instance.new("Frame")
	fond.Size = UDim2.fromScale(1, 1)
	fond.BackgroundColor3 = Color3.new(1, 1, 1)
	fond.BorderSizePixel = 0
	fond.Parent = tg
	local deg = Instance.new("UIGradient")
	deg.Rotation = 90
	deg.Color = ColorSequence.new(Color3.fromRGB(30, 36, 56), Color3.fromRGB(9, 10, 17))
	deg.Parent = fond
	local nom = Instance.new("TextLabel")
	nom.AnchorPoint = Vector2.new(0.5, 0.5)
	nom.Position = UDim2.fromScale(0.5, 0.46)
	nom.Size = UDim2.fromScale(0.7, 0.08)
	nom.BackgroundTransparency = 1
	nom.Font = F.titre
	nom.TextScaled = true
	nom.TextColor3 = Color3.fromRGB(240, 242, 248)
	nom.Text = ""
	nom.Parent = fond
	local barre = Instance.new("Frame")
	barre.AnchorPoint = Vector2.new(0.5, 0.5)
	barre.Position = UDim2.fromScale(0.5, 0.54)
	barre.Size = UDim2.new(0.24, 0, 0, 5)
	barre.BackgroundColor3 = Color3.fromRGB(52, 60, 86)
	barre.BorderSizePixel = 0
	barre.Parent = fond
	local plein = Instance.new("Frame") -- (2026-12-23) la vraie progression du chargement (avant : une barre qui battait)
	plein.Size = UDim2.fromScale(0, 1)
	plein.BackgroundColor3 = Color3.fromRGB(80, 230, 120)
	plein.BorderSizePixel = 0
	plein.Parent = barre
	for _, f in ipairs({ barre, plein }) do Instance.new("UICorner", f).CornerRadius = UDim.new(1, 0) end
	task.spawn(function() pcall(function() require(ReplicatedStorage:WaitForChild("ChargementMap", 30)) end) end) -- (charge dès le vote)
	local jeton = 0
	local function fondu(alpha, duree)
		local ti = TweenInfo.new(duree, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(fond, ti, { BackgroundTransparency = alpha }):Play()
		TweenService:Create(nom, ti, { TextTransparency = alpha }):Play()
		TweenService:Create(barre, ti, { BackgroundTransparency = alpha }):Play()
		TweenService:Create(plein, ti, { BackgroundTransparency = alpha }):Play()
	end
	local function montrer()
		jeton += 1
		local j = jeton
		local carte = ReplicatedStorage:GetAttribute("Carte")
		nom.Text = type(carte) == "string" and string.upper(carte) or ""
		if not tg.Enabled then
			fond.BackgroundTransparency, nom.TextTransparency, barre.BackgroundTransparency, plein.BackgroundTransparency = 1, 1, 1, 1
			tg.Enabled = true
		end
		plein.Size = UDim2.fromScale(0, 1)
		fond.Active = true -- (2026-12-23) les clics s'arrêtent à l'écran (sinon : un tir à l'aveugle, et la protection saute)
		fondu(0, 0.12)
		-- (2026-12-23) la map, ses fichiers et les bots arrivent ; ensuite seulement on dit au serveur de nous placer
		task.spawn(function()
			local no = joueur:GetAttribute("EntreeNo")
			local ok, err = pcall(function()
				require(ReplicatedStorage:WaitForChild("ChargementMap", 5)).attendre(function() return j == jeton end, function(a)
					TweenService:Create(plein, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(a, 1) }):Play()
				end)
			end)
			if not ok then warn("[SIX SHOTS] ChargementMap : " .. tostring(err)) end
			local r = ReplicatedStorage.ArenaRemotes:FindFirstChild("EntreePrete")
			if j == jeton and r then r:FireServer(no) end
		end)
		task.delay(13, function() -- sécurité : jamais d'écran bloqué (le serveur n'attend pas plus de 8 s)
			if j == jeton and tg.Enabled then
				fond.Active = false
				fondu(1, 0.3)
				task.delay(0.35, function() if j == jeton then tg.Enabled = false end end)
			end
		end)
	end
	local function cacher()
		jeton += 1
		local j = jeton
		if not tg.Enabled then return end
		-- une image pour que la vue FPS soit en place sous l'écran, puis fondu
		RunService.RenderStepped:Wait()
		-- (2026-12-23) en match : les premières images d'une map sont lentes, l'écran s'ouvre quand elles sont fluides (1,5 s au plus)
		if joueur:GetAttribute("EnArene") == true then
			pcall(function() require(ReplicatedStorage:WaitForChild("ChargementMap", 5)).stable(function() return j == jeton end) end)
		end
		if j ~= jeton then return end
		fond.Active = false
		fondu(1, 0.3)
		task.delay(0.35, function() if j == jeton then tg.Enabled = false end end)
	end
	joueur:GetAttributeChangedSignal("EntreeArene"):Connect(function()
		local entre = joueur:GetAttribute("EntreeArene") == true
		if not entre then
			-- le perso du match est déjà placé par le serveur : on prend son orientation tout de suite
			local perso = joueur.Character
			local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
			if hrp and joueur:GetAttribute("EnArene") == true then
				local look = hrp.CFrame.LookVector
				S.yaw = math.atan2(-look.X, -look.Z)
				S.pitch = 0
			end
		end
		appliquerMode()
		if entre then montrer() else task.spawn(cacher) end
	end)
end

local function surPerso(perso)
	S.mort = false
	S.serieKills = 0 -- nouveau perso (réapparition, nouveau match) : la série de sons de kill repart du 1er
	S.serieKillsRGX = 0 -- (2026-12-09) idem pour la série RGX : chaque partie repart du 1er son
	S.vol, S.padFin, S.boostCouteau = nil, nil, nil -- pas de vol de jump pad ni de boost hérités de l'ancien perso
	S.glisse = nil
	S.elan, S.glisseTampon, S.elanSlide = nil, nil, nil -- (LOBBY v5) ni l'élan d'une glissade de l'ancien perso
	S.accroupi = false
	S.accroupiMobile = false
	S.viseMobile = false
	S.tirAuRelache, S.tirDiffere = nil, nil -- (2026-12-21) visée au doigt
	S.rechargeDebut = nil
	S.ballesAffichees = nil
	S.pvAffiche = nil
	S.killPunch = 0
	S.murAlpha = 0
	S.spec = nil
	S.specTueur = nil
	S.mortId = nil
	S.tueurPos = nil
	S.recup = 0
	UI.mort.Visible = false
	desequiper(true)
	S.balles = joueur:GetAttribute("Balles") or CFG.balles
	-- (2026-12-24) [pièce] = true, et une pièce qui part en sort : l'arme était rajoutée à chaque changement d'arme sans
	-- jamais être enlevée, et cette liste est parcourue à chaque image (de plus en plus longue dans une longue vie)
	local parts = {}
	S.partsPerso = parts
	local function ajouter(o)
		if o:IsA("BasePart") then parts[o] = true end
	end
	for _, o in ipairs(perso:GetDescendants()) do ajouter(o) end
	perso.DescendantAdded:Connect(ajouter)
	perso.DescendantRemoving:Connect(function(o) parts[o] = nil end)
	local hum = perso:WaitForChild("Humanoid", 10)
	if not hum then return end
	-- (2026-12-12) hauteur des hanches du NOUVEAU perso, tout de suite : avant, la valeur de l'ancien perso (abaissée si
	-- on était mort en glissade) était réécrite sur le nouveau pendant 0,25 s, puis relevée comme « base »
	S.hipBase, S.hipActuel, S.hipEcrit = hum.HipHeight, hum.HipHeight, hum.HipHeight
	hum.HealthChanged:Connect(majVie)
	majVie()
	montrerAides()
	-- POSE DE GLISSADE vue par les AUTRES joueurs : plus d'anim « assis » ; on prévient le serveur (RE.Glisse, voir
	-- la boucle principale) et chaque client dessine la vraie pose de glissade + ses effets (script PosesPersos)
	S.glisseEnvoyee = nil
	-- slide-jump aussi sur mobile (bouton saut de Roblox) : si on saute pendant une glissade, on garde l'élan
	hum.StateChanged:Connect(function(_, etat)
		if etat == Enum.HumanoidStateType.Jumping then S.sautDebut = os.clock() end
		if etat == Enum.HumanoidStateType.Jumping and S.glisse then
			S.elan = { v = S.glisse.dir * vitesseElan(S.glisse), decolle = os.clock() }
			S.elanSlide = os.clock()
			S.glisse = nil
		elseif etat == Enum.HumanoidStateType.Jumping and not S.vol and S.glisseTampon and os.clock() - S.glisseTampon < 0.5 then
			-- glissade demandée en l'air, mais on a ressauté dès l'atterrissage (espace maintenu) : slide-jump quand même
			local r = perso:FindFirstChild("HumanoidRootPart")
			if r then elanSlideJump(r) end
		elseif etat == Enum.HumanoidStateType.Jumping and S.elan then
			-- saut normal pendant qu'on a encore de l'élan : on garde la vitesse ACTUELLE (vecteur), rien de mémorisé
			S.elan.decolle = os.clock()
		end
	end)
	hum.Died:Connect(function()
		S.mort = true
		S.serieKills = 0 -- mort : la série de sons de kill repart du 1er
		S.serieKillsRGX = 0 -- idem pour la série RGX
		-- le corps n'est plus tenu droit par notre rotation (il tombe librement)
		local racine = perso:FindFirstChild("HumanoidRootPart")
		local ao = racine and racine:FindFirstChild("ArenaRegard")
		if ao then ao.Enabled = false end
		UI.combat.Visible = false
		detruireVue()
	end)
	perso.ChildAdded:Connect(function(o)
		if o:IsA("Tool") then equiper(o) end
	end)
	perso.ChildRemoved:Connect(function(o)
		if o == S.outil then desequiper() end
	end)
	for _, o in ipairs(perso:GetChildren()) do
		if o:IsA("Tool") then equiper(o) end
	end
	-- on attend que le serveur ait placé le perso avant de prendre son orientation
	S.attenteYaw = true
	task.delay(0.25, function()
		local hrp = perso:FindFirstChild("HumanoidRootPart")
		if hrp then
			local look = hrp.CFrame.LookVector
			S.yaw = math.atan2(-look.X, -look.Z)
			S.pitch = 0
		end
		S.attenteYaw = false
		-- poussière qui jaillit du sol devant toi pendant une glissade
		if hrp then
			local att = Instance.new("Attachment")
			att.Name = "ArenaGlisse"
			att.Position = Vector3.new(0, -(hum.HipHeight + hrp.Size.Y / 2) + 0.2, -1.2)
			att.Parent = hrp
			local pe = Instance.new("ParticleEmitter")
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new(Color3.fromRGB(205, 195, 175))
			pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 2.4) })
			pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) })
			pe.Lifetime = NumberRange.new(0.3, 0.55)
			pe.Rate = 80
			pe.Speed = NumberRange.new(3, 7)
			pe.SpreadAngle = Vector2.new(55, 55)
			pe.EmissionDirection = Enum.NormalId.Top
			pe.Drag = 4
			pe.Enabled = false
			pe.Parent = att
			S.poussiere = pe
		end
	end)
	appliquerMode()
end
joueur.CharacterAdded:Connect(surPerso)
if joueur.Character then task.spawn(surPerso, joueur.Character) end
appliquerMode()

---------------------------------------------------------------------------
-- ÉVÉNEMENTS DU SERVEUR
---------------------------------------------------------------------------
RE.Effet.OnClientEvent:Connect(function(type, modele, a, b, c)
	if modele and modele == joueur.Character then return end
	if type == "Tir" then
		-- a = départ de la balle, b = direction : on simule la même balle que le serveur
		local outil = modele and modele:FindFirstChild("Sheriff")
		local h = outil and outil:FindFirstChild("Handle")
		local bout = h and h:FindFirstChild("Bout")
		local depart = (bout and bout.WorldPosition) or a
		local idSkin = outil and outil:GetAttribute("Skin") -- (2026-12-23) couleurs à 10 Robux : ses teintes à elle
		if typeof(b) == "Vector3" and animsSkins and animsSkins.tirEau and outil and outil:FindFirstChild("Reservoir_Verre_G", true) then
			-- le tireur a un Water Gun : traînée bleu clair + giclée d'eau au lieu de la flamme
			if typeof(a) == "Vector3" then lancerBalleVisu(a, b, depart, modele, S.couleurs.teinte(idSkin, Color3.fromRGB(150, 232, 255))) end
			pcall(animsSkins.tirEau, depart, b, 1, effetsLocaux, idSkin)
			-- son 3D du pistolet à eau (pression d'eau) à la place de la détonation
			if animsSkins.tirEauDistant then
				local ok, joue = pcall(animsSkins.tirEauDistant, depart, REG.volEffets, effetsLocaux)
				if ok and joue then return end
			end
		elseif outil and animsSkins and animsSkins.premium and animsSkins.premium.anims(outil:GetAttribute("Profil")) then
			-- (2026-12-22) le tireur a un skin premium : sa traînée, son flash, sa couche de tir en 3D
			local mod = animsSkins.premium.anims(outil:GetAttribute("Profil"), idSkin)
			if typeof(a) == "Vector3" and typeof(b) == "Vector3" then lancerBalleVisu(a, b, depart, modele, mod.TRAINEE) end
			if typeof(b) == "Vector3" then pcall(mod.tir, depart, b, 1, effetsLocaux) end
			pcall(mod.tirDistant, depart, REG.volEffets)
		elseif outil and outil:GetAttribute("Profil") == "Rare" then
			local colRare = outil:GetAttribute("AccentRGX") or Color3.fromRGB(64, 214, 255)
			if typeof(a) == "Vector3" and typeof(b) == "Vector3" then
				lancerBalleVisu(a, b, depart, modele, colRare:Lerp(Color3.new(1, 1, 1), 0.35))
			end
			if animsSkins and animsSkins.tirRareDistant then
				pcall(animsSkins.tirRareDistant, depart, colRare, effetsLocaux)
			else
				flash(depart)
			end
		elseif outil and outil:GetAttribute("Profil") == "Epic" then
			local colEpic = outil:GetAttribute("AccentRGX") or Color3.fromRGB(165, 85, 255)
			if typeof(a) == "Vector3" and typeof(b) == "Vector3" then
				lancerBalleVisu(a, b, depart, modele, colEpic:Lerp(Color3.new(1, 1, 1), 0.38))
			end
			if animsSkins and animsSkins.tirEpicDistant then
				pcall(animsSkins.tirEpicDistant, depart, b, colEpic, effetsLocaux, outil:GetAttribute("Skin"))
			else
				flash(depart)
			end
		else
			local pal = S.couleurs.PAR_ID[idSkin]
			if typeof(a) == "Vector3" and typeof(b) == "Vector3" then
				lancerBalleVisu(a, b, depart, modele, pal and pal.accent:Lerp(Color3.new(1, 1, 1), 0.38) or nil)
			end
			if pal and pal.base == "Gaia" then flashRGX(depart, pal.accent, 1) else flash(depart) end
			-- (2026-12-10) le tireur a le Hollyquill : neige et paillettes d'or au bout du canon, + sa couche d'hiver
			if typeof(b) == "Vector3" and outil and outil:GetAttribute("Profil") == "Hollyquill" and animsSkins and animsSkins.tirHolly then
				pcall(animsSkins.tirHolly, depart, b, 1, effetsLocaux, idSkin)
				if animsSkins.tirHollyDistant then pcall(animsSkins.tirHollyDistant, depart, REG.volEffets, effetsLocaux) end
			end
		end
		-- (2026-12-11) le tireur a le Wyrmfire : le jet de feu sort de la gueule du dragon, + sa couche de feu en 3D
		if typeof(b) == "Vector3" and outil and outil:GetAttribute("Profil") == "Wyrmfire" and animsSkins and animsSkins.tirWyrm then
			pcall(animsSkins.tirWyrm, depart, b, 1, effetsLocaux, idSkin)
			if animsSkins.tirWyrmDistant then pcall(animsSkins.tirWyrmDistant, depart, REG.volEffets, effetsLocaux) end
		end
		-- (2026-12-16) le tireur a le Requiem : flash spectral améthyste + couche spectrale 3D
		if typeof(b) == "Vector3" and outil and outil:GetAttribute("Profil") == "Requiem" and animsSkins and animsSkins.tirRequiem then
			pcall(animsSkins.tirRequiem, depart, b, 1, effetsLocaux, idSkin)
			if animsSkins.tirRequiemDistant then pcall(animsSkins.tirRequiemDistant, depart, REG.volEffets, effetsLocaux) end
		end
		jouerTirDistant(depart) -- son 3D du tir : moins fort et plus sourd quand c'est loin
	elseif type == "Frole" then
		-- une balle vient de passer tout près de ta tête
		S.secousse = math.max(S.secousse, 0.45)
		jouerSon("frole", a)
	elseif type == "DebugBalle" then
		-- admin F6 : trajet et impacts calculés par le SERVEUR (gros et pâles)
		for k = 2, #(a or {}) do traitDebug(a[k - 1], a[k], Color3.fromRGB(255, 70, 70), 0.16, 0.65) end
		for _, imp in ipairs(b or {}) do bouleDebug(imp.p, imp.g, 1.1, 0.7) end
	elseif type == "ExplosionBaril" then
		-- modele = le baril, a = centre : le serveur annonce l'explosion au moment où elle a lieu ; son, effets et
		-- secousse sont joués tout de suite (rien si on l'a déjà prédite avec notre propre balle)
		if S.fxBaril then S.fxBaril.serveur(modele, a) end
	elseif type == "PropulsionBaril" then
		-- BARREL-JUMP & DOUBLE-SATCHEL (façon Raze) : propulse dans la direction voulue ET stacke la vitesse si on
		-- enchaîne un 2e/3e baril en plein vol ou à peine redescendu (double-jump aérien fluide + conservation d'élan)
		local perso = joueur.Character
		local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
		local hum = perso and perso:FindFirstChildOfClass("Humanoid")
		if hrp and hum and not hrp.Anchored and not S.mort and typeof(a) == "Vector3" then
			local now = os.clock()
			local f = (typeof(b) == "number") and math.clamp(b, 0.25, 1.15) or 1
			local vel = hrp.AssemblyLinearVelocity
			local velH = Vector3.new(vel.X, 0, vel.Z)
			local diff = hrp.Position - a
			local awayH = Vector3.new(diff.X, 0, diff.Z)
			local awayMag = awayH.Magnitude
			local ent = S.dirEntree
			local md = Vector3.zero
			if ent and ent.Magnitude > 0.05 then
				md = Vector3.new(ent.X, 0, ent.Z).Unit
			elseif hum.MoveDirection.Magnitude > 0.05 then
				md = Vector3.new(hum.MoveDirection.X, 0, hum.MoveDirection.Z).Unit
			end
			local camH = Vector3.new(-math.sin(S.yaw), 0, -math.cos(S.yaw))
			local surBaril = (diff.Y >= 2.0 and awayMag < 2.8)
			local dirH
			local sauteDessus = false
			if awayMag >= 1.2 then
				local aw = awayH / awayMag
				if md.Magnitude > 0.05 then
					local align = aw:Dot(md)
					if surBaril then
						dirH = md * 0.8 + aw * 0.2
					elseif align >= -0.25 then
						dirH = aw * 0.55 + md * 0.45
					else
						dirH = md * 0.68 + aw * 0.32
						sauteDessus = true
					end
					dirH = (dirH.Magnitude > 0.05) and dirH.Unit or md
				else
					dirH = aw
				end
			else
				dirH = (md.Magnitude > 0.05) and md or camH
			end
			-- Détection enchaînement Double-Satchel (en plein vol OU dans la fenêtre 1,35 s après atterrissage)
			local enVolBaril = (S.padAir ~= nil and now < S.padAir)
			local justeAtterri = (now < (S.barilChainFin or 0))
			local enElanRapide = (S.elan ~= nil and S.elan.v.Magnitude > 28) or (velH.Magnitude > 30)
			local estChain = enVolBaril or justeAtterri or enElanRapide
			local stack = (enVolBaril or justeAtterri) and math.min((S.barilStack or 1) + 1, 3) or 1
			S.barilStack = stack

			-- Récupère le meilleur momentum horizontal existant (en vol, en S.elan ou mémoire juste-atterri)
			local vCur = velH
			if enVolBaril and S.padVelH and S.padVelH.Magnitude > vCur.Magnitude then
				vCur = S.padVelH
			elseif S.elan and S.elan.v and S.elan.v.Magnitude > vCur.Magnitude then
				vCur = S.elan.v
			elseif justeAtterri and S.barilVelPrec and S.barilVelPrec.Magnitude > vCur.Magnitude then
				vCur = S.barilVelPrec
			end

			local vy = 56 + 40 * f
			local vh = 28 + 36 * f
			if surBaril then
				vy = math.min(104, vy + 6)
				if md.Magnitude < 0.05 and awayMag < 1.2 and not estChain then vh = math.min(vh, 30) end
			elseif sauteDessus then
				vy = math.min(102, vy + 6)
			end

			-- Stack de vitesse horizontal (Stack 1 = 68, Stack 2 Double Satchel = 96, Stack 3 Triple = 114)
			local capH = (stack >= 3) and 114 or ((stack == 2) and 96 or 68)
			local vH = dirH * vh
			if estChain and vCur.Magnitude > 14 then
				local dotChain = vCur.Unit:Dot(dirH)
				if dotChain > -0.2 then
					vH = vCur * 0.65 + (dirH * vh) * 0.90
				else
					-- Virage sec aérien façon Raze : conserve la vitesse stackée dans la nouvelle direction !
					local magStack = math.max(vh, vCur.Magnitude * 0.52 + vh * 0.85)
					vH = dirH * magStack
				end
				if vH.Magnitude > capH then vH = vH.Unit * capH end
			end
			-- Relance verticale Double-Jump (annule la chute + léger bonus vertical sur stack 2/3)
			if stack >= 2 then
				vy = math.clamp(vy + math.max(0, vel.Y) * 0.22 + (stack - 1) * 4, 68, 112)
				jouerSon("glisse")
			end

			-- Sécurité anti-clipping au décollage : si un mur est collé dans vH, on glisse le long du mur + on monte proprement
			if vH.Magnitude > 1 then
				local mur = murDevant(hrp, vH.Unit, 3.4)
				if mur then
					local n = Vector3.new(mur.Normal.X, 0, mur.Normal.Z)
					if n.Magnitude > 0.3 then
						n = n.Unit
						local dedans = vH:Dot(n)
						if dedans < 0 then
							vH -= n * dedans
							if vH.Magnitude < 6 then vH = n * 16 end
							vy = math.min(108, vy + 6)
						end
					end
				end
			end
			-- Sécurité plafond bas (ex. sous un container ouvert)
			paramsMur.FilterDescendantsInstances = { perso, camera }
			if workspace:Raycast(hrp.Position, Vector3.new(0, 4.5, 0), paramsMur) then
				vy = math.min(vy, 28)
			end
			S.vol = nil
			S.glisse = nil
			S.glisseTampon = nil
			S.elan = nil
			S.accroupi = false
			S.padSource = "baril"
			S.padVelH = vH
			S.padRebond = vy
			S.padMaxH = math.max(68, math.min(114, vH.Magnitude))
			S.padSteer = 3.2
			S.padDebut = now
			S.padFin = now + 1.40
			S.padAir = now + 1.65
			S.padAirT = now
			S.barilChainFin = now + 2.60
			S.barilVelPrec = vH
			S.secousse = math.max(S.secousse, math.min(1.25, (0.9 + (stack - 1) * 0.18) * f))
			hum:ChangeState(Enum.HumanoidStateType.Freefall)
			hrp.AssemblyLinearVelocity = Vector3.new(vH.X, vy, vH.Z)
		end
	elseif type == "Recharge" or type == "Couteau" then
		local r = modele and modele:FindFirstChild("HumanoidRootPart")
		if r then jouerSon(type == "Recharge" and "recharge" or "couteau", r.Position, 0.7) end
	end
end)

-- chiffre de dégâts à l'endroit touché : il apparaît, puis se CASSE en 2 moitiés qui s'écartent
-- 100 (tête) = doré et plus gros, 50 = blanc ; les deux avec un contour noir épais (UIStroke, plus gras que TextStroke)
local function nombreDegat(point, degats, tete)
	local ancre = partieEffet(Vector3.new(0.1, 0.1, 0.1), CFrame.new(point), Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
	ancre.Transparency = 1
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(180, 80)
	bb.AlwaysOnTop = true
	bb.LightInfluence = 0
	local decalage = Vector3.new((math.random() - 0.5) * 1.2, 0.6, 0)
	bb.StudsOffsetWorldSpace = decalage
	bb.Adornee = ancre
	bb.Parent = ancre
	local boite = Instance.new("Frame")
	boite.Size = UDim2.fromScale(1, 1)
	boite.BackgroundTransparency = 1
	boite.Parent = bb
	local echelle = Instance.new("UIScale")
	echelle.Scale = 0.4
	echelle.Parent = boite
	local couleur = tete and Color3.fromRGB(255, 196, 40) or Color3.new(1, 1, 1)
	local contourCouleur = Color3.new(0, 0, 0)
	local taille = tete and 33 or 25 -- un peu plus petit qu'avant (40 / 30)
	-- le chiffre est coupé entre le 1er caractère et le reste : « 5 | 0 », « 1 | 00 »
	local texteComplet = tostring(degats)
	local morceaux = { string.sub(texteComplet, 1, 1), string.sub(texteComplet, 2) }
	local largeurs = {}
	for i, m in ipairs(morceaux) do
		largeurs[i] = TextService:GetTextSize(m, taille, F.titre, Vector2.new(400, 100)).X
	end
	local total = largeurs[1] + largeurs[2]
	local etiquettes = {}
	local x = -total / 2
	for i, m in ipairs(morceaux) do
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.AnchorPoint = Vector2.new(0, 0.5)
		t.Size = UDim2.fromOffset(largeurs[i] + 2, taille + 6)
		t.Position = UDim2.new(0.5, x, 0.5, 0)
		t.Text = m
		t.Font = F.titre
		t.TextSize = taille
		t.TextColor3 = couleur
		t.TextStrokeTransparency = 1
		local contour = Instance.new("UIStroke")
		contour.Color = contourCouleur
		contour.Thickness = 2.5
		contour.LineJoinMode = Enum.LineJoinMode.Round
		contour.Parent = t
		t.Parent = boite
		etiquettes[i] = { label = t, x = x, contour = contour }
		x += largeurs[i]
	end
	-- REBOND : jaillit petit -> gros (80 ms) puis revient à sa taille avec un dépassement
	local pop = TweenService:Create(echelle, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = tete and 1.7 or 1.45 })
	pop.Completed:Connect(function()
		if echelle.Parent then TweenService:Create(echelle, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play() end
	end)
	pop:Play()
	TweenService:Create(bb, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { StudsOffsetWorldSpace = decalage + Vector3.new(0, 1.2, 0) }):Play()
	task.delay(0.3, function()
		if not boite.Parent then return end
		-- le 1er morceau tombe à gauche en tournant, le reste tombe à droite
		local chute = TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		for i, e in ipairs(etiquettes) do
			local sens = (i == 1) and -1 or 1
			TweenService:Create(e.label, chute, { Position = UDim2.new(0.5, e.x + sens * 20, 0.5, 46), Rotation = sens * 35 }):Play()
			TweenService:Create(e.label, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.15), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
			TweenService:Create(e.contour, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.15), { Transparency = 1 }):Play()
		end
	end)
	Debris:AddItem(ancre, 1)
end

-- douilles qui tombent quand le barillet s'ouvre
local function ejecterDouilles(cfBarillet)
	for i = 0, 5 do
		local a = math.rad(i * 60)
		local pos = (cfBarillet * CFrame.new(math.sin(a) * 0.15, math.cos(a) * 0.15, 0.2)).Position
		local d = Instance.new("Part")
		d.Shape = Enum.PartType.Cylinder
		d.Size = Vector3.new(0.22, 0.08, 0.08)
		d.CFrame = CFrame.new(pos) * CFrame.Angles(0, math.pi / 2, 0)
		d.Color = Color3.fromRGB(205, 160, 60)
		d.Material = Enum.Material.Metal
		d.CanCollide = false
		d.CanQuery = false
		d.CanTouch = false
		d.CastShadow = false
		d.Massless = true
		d.Parent = effetsLocaux
		d.AssemblyLinearVelocity = camera.CFrame.LookVector * -1.5 + camera.CFrame.RightVector * (math.random() * 1.5 - 2.5) + Vector3.new(0, -3 - math.random() * 2, 0)
		d.AssemblyAngularVelocity = Vector3.new(math.random() * 20 - 10, math.random() * 20 - 10, math.random() * 20 - 10)
		Debris:AddItem(d, 1.2)
	end
end

-- touché décidé par notre écran (Sheriff) : hitmarker + son + chiffre tout de suite. Le serveur confirme
-- ensuite (RE.Touche).
-- (2026-12-18, FIN DE PARTIE / kills) LE KILL AUSSI, TOUT DE SUITE : en ligne, le son du kill, la croix de kill, le coup
-- d'arme et la touche de kill du skin attendaient la réponse du serveur (RE.Touche = un aller-retour réseau : 150 à
-- 184 ms à l'écran sur le clip du user). Quand notre écran SAIT que le coup tue (S.killProbable : cible vivante, pas
-- protégée, pas invincible, ses PV moins les dégâts de l'arme <= 0 ; un tir de Sheriff tue toujours), tout part au
-- moment du coup. Le serveur reste seul juge du reste (score, pièces, « Eliminated », fil des kills, finisher : ils
-- viennent toujours de lui). S'il ne confirme pas (rare : la cible venait d'être tuée par un autre, tir refusé), rien
-- n'est rejoué et la série de sons de kill revient où elle en était (le kill suivant garde le bon son).
S.killsPredits = setmetatable({}, { __mode = "k" }) -- [modèle de la victime] = { t, perso, arme, expire }
S.touchesCouteau = setmetatable({}, { __mode = "k" }) -- [modèle] = os.clock() du coup de couteau déjà montré
-- dégâts du serveur (Config « degats »), sinon ceux du jeu
S.degatsArme = function(zone, arme)
	local d = type(CFG.degats) == "table" and CFG.degats or {}
	if arme == "Knife" then return tonumber(d.couteau) or 50 end
	if zone == "tete" then return tonumber(d.tete) or HITBOX.DEGATS_TETE end
	if zone == "membre" then return tonumber(d.membre) or HITBOX.DEGATS_CORPS end
	return tonumber(d.corps) or HITBOX.DEGATS_CORPS
end
-- vrai si ce coup tue à coup sûr d'après notre écran (jamais dans la vitrine du lobby ni hors match, ni dans les
-- derniers instants du chrono : le serveur y bloque les dégâts)
S.killProbable = function(modele, degats)
	if S.vitrine or not enMatch() or typeof(modele) ~= "Instance" or not modele.Parent then return false end
	local p = S.killsPredits[modele]
	if p and not p.expire then return false end -- déjà tué par notre coup d'avant (la réponse du serveur est en route)
	local hum = modele:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 or modele:FindFirstChild("ArenaProtection") then return false end
	local pj = Players:GetPlayerFromCharacter(modele)
	if pj and pj:GetAttribute("Invincible") then return false end
	local fin = ReplicatedStorage:GetAttribute("Fin") or 0
	if fin > 0 and workspace:GetServerTimeNow() + joueur:GetNetworkPing() + 0.15 >= fin then return false end
	return hum.Health - (degats or 0) <= 0
end
-- (2026-12-19, KILL FANTÔME : clip du user, un kill entendu et affiché, mais la cible ne meurt pas) le serveur
-- (verifierTir) avait refusé un coup que notre écran acceptait au BORD de la silhouette, grâce aux marges du client
-- (passe 2, marges des membres, enveloppes, visibilité « point d'entrée OU centre »). Le kill ne part donc d'avance que
-- si le coup est SÛR : notre écran refait ici les contrôles du serveur. Sinon rien ne change au tir (croix, son de
-- touché, chiffre : tout de suite) et le kill arrive avec la réponse du serveur (RE.Touche), un aller-retour plus tard.
-- (2026-12-24, le user : « vérifie qu'il n'y a pas de décalage quand je tue ») une cible QUI GLISSE et un tir AU BORD
-- attendaient toujours le serveur (mesuré : son du kill 76-125 ms après le clic sans lag, contre 15-20 ms). Depuis que
-- le serveur accepte la position vue par le tireur (verifierParVue, 0bb98d9), seul un MUR peut encore faire refuser ces
-- coups : cible entièrement à découvert (CHAMP LIBRE, point 3) = coup sûr. À moitié cachée : les contrôles stricts.
S.coupSur = function(touche)
	local modele, partie, origine, dir = touche.modele, touche.partie, touche.origine, touche.dir
	if typeof(origine) ~= "Vector3" or typeof(dir) ~= "Vector3" then return false end
	if typeof(modele) ~= "Instance" or typeof(partie) ~= "Instance" or not partie:IsA("BasePart") or not partie.Parent then return false end
	-- 1. tireur qui file (saut de baril, double satchel) : le serveur jette sans rien dire un tir parti à plus de
	--    24 studs de SA tête à lui (qui a du retard sur la nôtre)
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	local teteTireur = perso and perso:FindFirstChild("Head")
	if not hrp or not teteTireur then return false end
	if hrp.AssemblyLinearVelocity.Magnitude * (joueur:GetNetworkPing() + 0.1) + (teteTireur.Position - origine).Magnitude > 18 then return false end
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		paramsMurs.FilterDescendantsInstances = { cartes }
		pcall(function() paramsMurs.CollisionGroup = "ArenaRayonTir" end)
	end
	-- point vu depuis l'œil, rien de la carte devant (même seuil que le serveur)
	local function vu(pt)
		if not cartes then return true end
		local v = pt - origine
		if v.Magnitude < 0.05 then return true end
		local r = workspace:Raycast(origine, v, paramsMurs)
		return r == nil or r.Distance >= v.Magnitude - 0.05
	end
	-- 2. la pièce que le serveur teste (la tête sur un headshot), à son point le plus proche de la ligne de tir, est
	--    visible (verifierTir : « cible derrière un mur »)
	local test = partie
	if touche.zone == "tete" then test = modele:FindFirstChild("Head") or partie end
	local cf, demi = test.CFrame, test.Size * 0.5
	local enFace = origine + dir * math.max(0, (cf.Position - origine):Dot(dir)) -- (la ligne de tir, à hauteur de la pièce)
	local o = cf:PointToObjectSpace(enFace)
	local q = cf * Vector3.new(math.clamp(o.X, -demi.X, demi.X), math.clamp(o.Y, -demi.Y, demi.Y), math.clamp(o.Z, -demi.Z, demi.Z))
	if not vu(q) then return false end
	-- le cœur du perso (bassin, tête, 2 côtés du torse) : combien de points voit-on ?
	local nbCoeur, nbVus = 0, 0
	local function point(pt)
		nbCoeur += 1
		if vu(pt) then nbVus += 1 end
	end
	for _, nom in ipairs({ "HumanoidRootPart", "Head" }) do
		local p = modele:FindFirstChild(nom)
		if p then point(p.Position) end
	end
	local up = modele:FindFirstChild("UpperTorso")
	if up then
		point((up.CFrame * CFrame.new(0.8, 0, 0)).Position)
		point((up.CFrame * CFrame.new(-0.8, 0, 0)).Position)
	end
	-- 3. CHAMP LIBRE : tout le cœur est visible et rien de la carte n'est sur la ligne de tir jusqu'à la cible. Le serveur
	--    ne peut plus refuser, même au bord du corps ou en glissade (dessinée couchée chez nous, debout chez lui)
	if nbCoeur >= 4 and nbVus == nbCoeur and vu(enFace) then return true end
	-- 4. cible à moitié cachée : ni tolérance de bord ni glissade, et la ligne de tir traverse la VRAIE silhouette
	--    (pièces sans marge ni enveloppe), sans rien de la carte avant
	if touche.passe ~= 1 or modele:GetAttribute("Glisse") == true then return false end
	local dReel
	local function traverse(p)
		local d = rayonBoite(origine, dir, CFG.portee, p.CFrame, p.Size)
		if d and (not dReel or d < dReel) then dReel = d end
	end
	for _, p in ipairs(modele:GetChildren()) do
		if p:IsA("BasePart") then
			if p.Name ~= "HumanoidRootPart" and p.Transparency < 1 and p.LocalTransparencyModifier < 1 then traverse(p) end
		elseif p:IsA("Accessory") and ACCESSOIRES_TETE[p.AccessoryType] then
			local h = p:FindFirstChild("Handle")
			if h and h:IsA("BasePart") and h.Transparency < 1 and h.LocalTransparencyModifier < 1 then traverse(h) end
		end
	end
	if not dReel or not vu(origine + dir * dReel) then return false end
	-- 5. pièce qui rentre dans la carte alors que le cœur du perso est caché (verifierTir : « pièce enfoncée dans un mur »)
	if cartes and nbVus == 0 then
		local op = OverlapParams.new()
		op.FilterType = Enum.RaycastFilterType.Include
		op.FilterDescendantsInstances = { cartes }
		pcall(function() op.CollisionGroup = "ArenaRayonTir" end)
		if #workspace:GetPartBoundsInBox(cf, test.Size, op) > 0 then return false end
	end
	return true
end
-- la série de sons de kill revient d'un cran (kill joué d'avance que le serveur n'a pas confirmé)
S.annulerSerie = function(p)
	if p.perso ~= joueur.Character then return end -- mort ou nouveau perso entre-temps : la série est déjà repartie de 0
	S.serieKills = math.max(0, (S.serieKills or 0) - 1)
	S.serieKillsRGX = math.max(0, (S.serieKillsRGX or 0) - 1)
end
-- note un kill joué d'avance ; sans réponse du serveur à temps (3 pings, au moins 1 s), la série revient comme avant
S.noterKillPredit = function(modele, arme)
	-- (2026-12-19) heure = celle du coup (la même que celle envoyée au serveur, à la milliseconde près) : un refus du
	-- serveur retrouve ce coup-là (S.refuserKill) ; p.sons et p.elim sont remplis par l'appelant
	local p = { t = os.clock(), perso = joueur.Character, arme = arme, heure = workspace:GetServerTimeNow() }
	S.killsPredits[modele] = p
	task.delay(math.max(1, joueur:GetNetworkPing() * 3 + 0.5), function()
		if S.killsPredits[modele] ~= p or p.expire then return end
		p.expire = true
		S.annulerSerie(p)
		S.annulerMortPredite(modele) -- (2026-12-19) pas de réponse à temps : le corps revient (le kill viendra du serveur)
	end)
	return p
end
-- le serveur annonce un kill : vrai s'il a déjà été joué au moment du coup (alors on ne le rejoue pas)
S.confirmerKill = function(modele, arme)
	local p = modele and S.killsPredits[modele]
	if not p and not modele and not S.vitrine then
		-- (modèle perdu en route, très rare) : le plus ancien kill de cette arme encore en attente
		for m, q in pairs(S.killsPredits) do
			if q.arme == arme and not q.expire and os.clock() - q.t < 3 and (not p or q.t < p.t) then modele, p = m, q end
		end
	end
	if not p then return false end
	S.killsPredits[modele] = nil
	if p.expire and p.perso == joueur.Character then
		-- confirmé après l'attente (gros ralentissement du réseau) : la série reprend ce kill, sans rejouer le son
		S.serieKills = (S.serieKills or 0) + 1
		S.serieKillsRGX = (S.serieKillsRGX or 0) + 1
	end
	return true
end
-- le serveur dit « touché, pas tué » alors que le kill a été joué (très rare) : la série revient comme avant
S.annulerKill = function(modele)
	local p = modele and S.killsPredits[modele]
	if not p then return end
	S.killsPredits[modele] = nil
	p.refuse = true -- (2026-12-24) la coupe du finisher du couteau, si elle n'est pas encore partie, ne partira pas
	if not p.expire then S.annulerSerie(p) end
	S.annulerMortPredite(modele) -- (2026-12-19) le corps qui était tombé au tir revient tel qu'il était
	-- (2026-12-19, kill fantôme) ce qui reste du kill joué d'avance s'efface tout de suite : la queue du son de kill est
	-- coupée (fondu de 0,08 s) et la ligne « Eliminated NOM » / « HEADSHOT NOM » s'en va (avant : ~1 s à l'écran)
	for _, son in ipairs(p.sons or {}) do
		if son.Parent then
			TweenService:Create(son, TweenInfo.new(0.08), { Volume = 0 }):Play()
			Debris:AddItem(son, 0.1)
		end
	end
	p.sons = nil
	local e = p.elim
	p.elim = nil
	if e then
		if S.elimsPredites[e.nom] == e then S.elimsPredites[e.nom] = nil end
		if e.ligne and S.retirerElim then S.retirerElim(e.ligne) end
	end
end
-- (2026-12-19, kill fantôme) le serveur a REFUSÉ un coup (RE.Touche avec 0 dégât : tir ou coup de couteau non validé,
-- cible protégée ou déjà morte...) : si CE coup-là avait joué un kill d'avance, il est défait tout de suite.
-- heure = l'heure du coup renvoyée par le serveur : le refus d'un coup plus ancien ne défait pas un kill plus récent.
S.refuserKill = function(modele, arme, heure)
	local p = S.killsPredits[modele]
	if not p or p.arme ~= arme then return end
	if type(heure) == "number" and p.heure and math.abs(p.heure - heure) > 0.15 then return end
	S.annulerKill(modele)
end
-- (2026-12-19) joue fn() et rend la liste des sons qu'elle vient de lancer (tous les sons de kill, de jouerSon comme
-- des modules des skins, sont posés dans SoundService au moment même) : un kill refusé peut ainsi couper sa queue
S.sonsLances = function(fn)
	local avant = {}
	for _, o in ipairs(SoundService:GetChildren()) do avant[o] = true end
	local ok, err = pcall(fn)
	if not ok then warn("[Kill] son :", err) end
	local sons = {}
	for _, o in ipairs(SoundService:GetChildren()) do
		if o:IsA("Sound") and not avant[o] then table.insert(sons, o) end
	end
	return sons
end

-- (2026-12-18, FIN DE PARTIE / kills, pilote) la ligne « Eliminated NOM » / « HEADSHOT NOM » en bas au milieu part elle
-- aussi au moment du coup qui tue à coup sûr (elle attendait RE.Kill = un aller-retour). RE.Kill ne la remontre pas
-- (S.elimsPredites[nom]) ; sans réponse du serveur à temps, elle s'efface comme d'habitude, plus tôt (pas de faux kill
-- qui reste à l'écran). Seulement pour les vrais joueurs et les bots (jamais les mannequins d'entraînement).
S.elimsPredites = {} -- [nom affiché] = { t, ligne }
S.predireElimination = function(modele, tete)
	if typeof(modele) ~= "Instance" then return end
	local hum = modele:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local pj = Players:GetPlayerFromCharacter(modele)
	local nom = pj and pj.DisplayName or hum.DisplayName
	if not pj and (not modele.Parent or modele.Parent.Name ~= "ArenaBots" or nom == "" or nom == "DUMMY" or nom == "SHIELDED DUMMY") then return end
	-- (2026-12-22) la flamme de la ligne montre la série CUMULÉE (attribut du serveur + nos kills pas encore confirmés,
	-- celui-ci compris) ; en duel classé, la série de la vie comme avant
	local n = S.serieKills
	if ReplicatedStorage:GetAttribute("ServeurClasse") ~= true then
		local enAttente = 0
		for _, q in pairs(S.killsPredits) do
			if not q.expire then enAttente += 1 end
		end
		n = (S.killStreakPersistant or 0) + math.max(1, enAttente)
	end
	local ok, ligne = pcall(ajouterElimination, nom, tete, n)
	if not ok then return end
	local e = { t = os.clock(), ligne = ligne, nom = nom }
	S.elimsPredites[nom] = e
	task.delay(math.max(1, joueur:GetNetworkPing() * 3 + 0.5), function()
		if S.elimsPredites[nom] ~= e then return end
		S.elimsPredites[nom] = nil
		if ligne and S.retirerElim then S.retirerElim(ligne) end
	end)
	return e -- (2026-12-19) gardée dans la fiche du kill : effacée tout de suite si le serveur refuse le coup
end

-- (2026-12-19, MORT PRÉDITE : le user, « encore un décalage entre mon tir et la mort de la cible », PC et téléphone)
-- le son et la croix du kill partaient au tir, mais le CORPS ne mourait qu'avec R.Finisher du serveur, un aller-retour
-- plus tard (Studio sans lag : 193-204 ms après le clic). Quand le kill part d'avance (S.killProbable + S.coupSur), le
-- finisher de notre Sheriff part aussi, dans la même image (script Finishers : predire). Même choix du finisher que
-- le serveur (ArenaServer, lancerFinisher). Le serveur reste seul juge : s'il ne confirme pas, annulerPredit.
S.serviceFinishers = function()
	local m = ReplicatedStorage:FindFirstChild("ServiceVitrine")
	local ok, service = pcall(function() return m and require(m) end)
	return ok and type(service) == "table" and service.finishers or nil
end
-- (2026-12-24) arme = "Knife" : le finisher du couteau aussi. Rend le corps sur lequel il se joue (nil = rien de joué)
S.mortPredite = function(touche, arme)
	arme = arme or "Sheriff"
	local fin = S.serviceFinishers()
	if not (fin and fin.predire) then return nil end
	local perso = joueur.Character
	local sac = joueur:FindFirstChildOfClass("Backpack")
	local outil = (perso and perso:FindFirstChild(arme)) or (sac and sac:FindFirstChild(arme))
	if not outil then return nil end
	local nom, couleur
	if arme == "Knife" then
		nom = S.couteaux.nomFinisher(outil) -- (2026-12-31) la même règle que le serveur (registre Couteaux)
	else
		nom = outil:GetAttribute("Finisher")
		if type(nom) ~= "string" or nom == "" then
			nom = outil:FindFirstChild("Wing_Left", true) and "Gaia" or (outil:FindFirstChild("Reservoir_Verre_G", true) and "Eau") or "RGX"
		end
		couleur = outil:GetAttribute("AccentRGX")
	end
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	-- série du serveur (attribut « Serie ») + nos kills joués d'avance pas encore confirmés (celui-ci compris) : les
	-- finishers spéciaux à 5 kills (YULE STORM, THE QUEEN...) partent au bon kill
	local enAttente = 0
	for _, q in pairs(S.killsPredits) do
		if not q.expire then enAttente += 1 end
	end
	local serie = (tonumber(joueur:GetAttribute("Serie")) or 0) + math.max(1, enAttente)
	local ok, joue, corps = pcall(fin.predire, nom, touche.modele, touche.point, hrp and hrp.Position or nil, touche.zone == "tete",
		typeof(couleur) == "Color3" and couleur or nil, serie, arme)
	if not ok then warn("[Kill] mort prédite :", joue) end
	return ok and joue and (corps or touche.modele) or nil
end
S.annulerMortPredite = function(modele)
	local fin = S.serviceFinishers()
	if fin and fin.annulerPredit and typeof(modele) == "Instance" then pcall(fin.annulerPredit, modele) end
end

afficherToucheLocal = function(touche)
	local tete = touche.zone == "tete"
	-- (2026-12-19, kill fantôme) le kill ne part d'avance que si le coup est SÛR d'être accepté (S.coupSur) ; sinon il
	-- arrive avec la réponse du serveur (S.reactionTouche), le touché, lui, reste instantané
	local tue = S.killProbable(touche.modele, S.degatsArme(touche.zone, "Sheriff")) and S.coupSur(touche)
	hitmarker(tete, tue)
	jouerSon(tete and "tete" or "touche")
	nombreDegat(touche.point, tete and HITBOX.DEGATS_TETE or HITBOX.DEGATS_CORPS, tete)
	if tue then
		local p = S.noterKillPredit(touche.modele, "Sheriff")
		-- dans la MÊME image, juste après la fin de tirer() (qui pose le recul du tir après cet appel)
		task.defer(function()
			-- le son de kill normal TOUJOURS (c'est lui qu'on reconnaît à l'oreille, selon la série) + la touche du skin par-dessus
			-- (2026-12-19) les sons lancés sont gardés (p.sons) : coupés si le serveur refuse le coup
			p.sons = S.sonsLances(function()
				local aceSkin = jouerSonKill(true)
				if not aceSkin and animsSkins and animsSkins.kill then pcall(animsSkins.kill, S.vue, REG.volEffets) end
			end)
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
			p.elim = S.predireElimination(touche.modele, tete)
			S.mortPredite(touche) -- (2026-12-19) et le corps meurt (finisher) dans cette même image
		end)
	end
end

-- (2026-12-18) COUP DE COUTEAU QUI TOUCHE (décidé par notre écran et envoyé par RE.CouteauTouche) : croix, « morsure »
-- de la lame, son et chiffre tout de suite, et le kill s'il est sûr. Le petit boost de vitesse du kill au couteau
-- attend toujours le serveur (S.reactionTouche) : rien ne change au jeu.
S.toucheCouteauLocale = function(partie)
	if S.vitrine or typeof(partie) ~= "Instance" then return end
	local modele = partie.Parent
	if not (modele and modele:IsA("Model")) then return end
	local degats = S.degatsArme("corps", "Knife")
	local tue = S.killProbable(modele, degats)
	S.touchesCouteau[modele] = os.clock()
	hitmarker(false, tue)
	-- la lame « mord » (le geste se fige 40 ms) + petit coup de caméra
	if S.outil and S.outil.Name == "Knife" and S.coupDebut and not S.coupGel then
		S.coupGel = { debut = os.clock() }
		S.secousse = math.max(S.secousse, 0.7)
	end
	if tue then
		local p = S.noterKillPredit(modele, "Knife")
		-- couteau qui tue : son son de kill SEUL (un seul son par kill) ; (2026-12-19) gardé pour être coupé si le serveur refuse
		local corps
		p.sons = S.sonsLances(function()
			jouerSonKill(false, true)
			-- (2026-12-24) et le corps meurt (finisher du couteau) dans cette même image, comme au Sheriff : il attendait le
			-- serveur (mesuré : 80-173 ms après le coup sans lag, 192-273 ms en 4G)
			corps = S.mortPredite({ modele = modele, point = partie.Position, zone = "corps" }, "Knife")
		end)
		if corps then
			-- la coupe horizontale part 0,30 s après, comme au signal du serveur (qui ne la rejouera pas)
			local t = os.clock()
			S.coupesPredites[modele] = p
			task.delay(0.30, function()
				if not p.refuse and not p.expire then S.coupeFinisher(corps, t) end
			end)
		end
		S.killPunch = 1
		S.killCote = (math.random() < 0.5) and -1 or 1
		S.recul = math.max(S.recul, 1.5)
		p.elim = S.predireElimination(modele, false)
	else
		jouerSon("touche")
	end
	nombreDegat(partie.Position, degats, false)
end

-- (LOBBY v4) la réaction à un touché est rangée dans S.reactionTouche (mêmes lignes qu'avant) : la vitrine d'armes du
-- lobby la rejoue pour ses kills de démonstration ; en match, c'est toujours le remote du serveur qui l'appelle
-- (2026-12-18) 6e valeur = le modèle touché (envoyé par le serveur) : relie la réponse au coup déjà montré à l'écran
S.reactionTouche = function(tete, tue, degats, point, arme, modele)
	if arme == "Sheriff" then
		-- déjà affiché au moment du tir (afficherToucheLocal), le kill aussi s'il était sûr
		if tue then
			if S.confirmerKill(modele, "Sheriff") then return end
			hitmarker(tete, true)
			-- le son de kill normal TOUJOURS (c'est lui qu'on reconnaît à l'oreille, selon la série) + la touche du skin par-dessus
			local aceSkin = jouerSonKill(true)
			if not aceSkin and animsSkins and animsSkins.kill then pcall(animsSkins.kill, S.vue, REG.volEffets) end
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
		elseif modele then
			S.annulerKill(modele)
		end
		return
	end
	-- (2026-12-18) coup de couteau déjà montré au moment du coup (S.toucheCouteauLocale) : pas remontré
	local vu = arme == "Knife" and modele ~= nil and S.touchesCouteau[modele] ~= nil and os.clock() - S.touchesCouteau[modele] < 3
	if vu then S.touchesCouteau[modele] = nil end
	local dejaJoue = tue and S.confirmerKill(modele, arme)
	if not vu then
		hitmarker(tete, tue)
		-- coup de couteau qui touche : la lame « mord » (le geste se fige 40 ms) + petit coup de caméra
		if S.outil and S.outil.Name == "Knife" and S.coupDebut and not S.coupGel then
			S.coupGel = { debut = os.clock() }
			S.secousse = math.max(S.secousse, 0.7)
		end
		-- headshot = « ding », sinon « tock » ; si ça tue, le carillon du kill s'ajoute par-dessus
		-- (couteau qui tue : son son de kill SEUL, il a déjà son impact : un seul son par kill)
		if not (tue and arme == "Knife") then jouerSon(tete and "tete" or "touche") end
	elseif tue and not dejaJoue then
		hitmarker(tete, true) -- montré « touché » au coup, le serveur dit « tué »
	end
	if tue then
		if not dejaJoue then jouerSonKill(false, arme == "Knife") end
		if arme == "Knife" then S.boostCouteau = os.clock() + BOOST_COUTEAU.DUREE end -- petit boost de vitesse
		if not dejaJoue then
			-- KILL : coup de recul satisfaisant (caméra qui claque vers le haut, petit zoom, l'arme rue)
			S.killPunch = 1
			S.killCote = (math.random() < 0.5) and -1 or 1
			S.recul = math.max(S.recul, 1.5)
		end
	elseif modele then
		S.annulerKill(modele)
	end
	if point and degats and not vu then nombreDegat(point, degats, tete) end
end
RE.Touche.OnClientEvent:Connect(function(tete, tue, degats, point, arme, modele, heure)
	modele = typeof(modele) == "Instance" and modele or nil
	-- (2026-12-19, kill fantôme) 0 dégât = le serveur a REFUSÉ ce coup (ou il n'a rien fait) : rien à montrer (le touché
	-- était déjà affiché au coup) ; s'il avait joué un kill d'avance, celui-ci est défait tout de suite
	if not tue and degats == 0 then
		if modele then S.refuserKill(modele, arme, heure) end
		return
	end
	S.reactionTouche(tete, tue, degats, point, arme, modele)
end)

RE.Degat.OnClientEvent:Connect(function(position, degats)
	UI.flash.GroupTransparency = math.clamp(0.68 - (degats or 0) / 260, 0.2, 0.72)
	TweenService:Create(UI.flash, TweenInfo.new(0.42, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { GroupTransparency = 1 }):Play()
	S.secousse = math.max(S.secousse, 0.8)
	indicateurDegat(position)
end)

RE.Kill.OnClientEvent:Connect(function(victime, tete, gain, serie, position, serieVue) -- (2026-12-22) serieVue : série cumulée
	-- (2026-12-07 : « Eliminated NOM » en bas au milieu comme sur le clip du user, au lieu du gros texte au centre)
	-- (2026-12-18, FIN DE PARTIE) déjà montrée au moment du coup (S.predireElimination) : pas remontrée
	local dejaElim = S.elimsPredites and S.elimsPredites[victime]
	if dejaElim then S.elimsPredites[victime] = nil else ajouterElimination(victime, tete, tonumber(serieVue) or tonumber(serie)) end
	-- les pièces gagnées tombent du corps de la victime puis filent dans le compteur en haut à droite, un « ting » par
	-- pièce (sans position du corps : l'ancien « +N » qui file dans le compteur)
	gainPieces(gain, tonumber(serie), nil, typeof(position) == "Vector3" and position or nil)
end)

RE.KillFeed.OnClientEvent:Connect(ajouterKillFeed)

-- FINISHER DU COUTEAU (2026-12-09) : notre kill au couteau -> 0,30 s après (le corps de la victime est figé, voir
-- ReplicatedStorage.FinisherCouteau), la coupe HORIZONTALE (GESTES.coupFinisher) ; sa lame passe le milieu de l'écran
-- à 0,50 s, quand le corps est coupé. Jamais si on a refrappé, changé d'arme ou qu'un geste bloque entre-temps : rien
-- n'est bloqué, et un clic pendant la coupe la remplace aussitôt (fondu depuis la pose en cours).
-- (LOBBY v4) la coupe est rangée dans S.coupeFinisher(modele, recu) (mêmes lignes qu'avant) : la vitrine d'armes du
-- lobby la rejoue pour son finisher de démonstration ; en match, c'est toujours le remote « Finisher » qui l'appelle
S.coupesPredites = setmetatable({}, { __mode = "k" }) -- (2026-12-24) [victime] = fiche du kill dont la coupe est déjà prévue
S.coupeFinisher = function(modele, recu)
	if S.mort or not S.outil or S.outil.Name ~= "Knife" or not S.vue or S.vue.type ~= "Knife" then return end
	if (S.dernierCouteau or 0) > recu or gesteBloque() then return end
	local t = os.clock()
	S.coupDepart = S.coupDebut and S.coupActuel or nil
	S.coupStable = ((S.coupDepart and S.coupDepart.stable) or 0) > 0
	S.coupDebut = t
	S.coupGel = nil
	S.inspectDebut = nil
	if S.geste and (S.geste.def.annulable or S.geste.def.coupable) then S.geste.annuleA = S.geste.annuleA or t end
	S.numCoup = 3 -- (COUPS_COUTEAU[3] = GESTES.coupFinisher)
	S.coupSons = {}
	-- HAUTEUR : le corps ne peut se séparer qu'à la taille (pièces R15) -> c'est la LAME qui vient à la taille, à
	-- l'écran (mesuré en jeu : à 5 studs la taille du corps affaissé est à 80 % de la hauteur de l'écran, la main
	-- de la coupe à 57 %). Le module du finisher a posé sur le corps le point de la coupe ; 1 unité de piste en
	-- hauteur = 12,5 % de l'écran à ce moment-là (mesuré en jeu) et le milieu de la lame passe 3 % au-dessus de
	-- la main. Limité pour garder la main dans l'écran.
	S.coupDecalY = 0
	local pc = typeof(modele) == "Instance" and modele:GetAttribute("CoupeCouteau")
	if typeof(pc) == "Vector3" then
		local cam = workspace.CurrentCamera
		local p, devant = cam:WorldToViewportPoint(pc)
		if devant then S.coupDecalY = math.clamp((0.565 - (p.Y / cam.ViewportSize.Y + 0.03)) / 0.125, -2.4, 0.6) end
	end
end
task.spawn(function()
	local r = dossierRemotes:WaitForChild("Finisher", 30)
	if not r then return end
	r.OnClientEvent:Connect(function(nom, modele, _, _, _, _, tueur)
		-- (2026-12-11 : + coupe givrée ; 2026-12-24 : aussi « CouteauHollyquill@<couleur> », sa coupe ne partait pas)
		if tueur ~= joueur or type(nom) ~= "string" or nom:sub(1, 7) ~= "Couteau" then return end
		-- (2026-12-24) kill déjà joué au moment du coup : sa coupe est déjà prévue
		local p = typeof(modele) == "Instance" and S.coupesPredites[modele]
		if p then
			S.coupesPredites[modele] = nil
			if not p.refuse and not p.expire then return end
		end
		local recu = os.clock()
		task.delay(0.30, function() S.coupeFinisher(modele, recu) end)
	end)
end)

RE.Message.OnClientEvent:Connect(function(msg)
	apparaitre(UI.bandeau, msg, 2.5, THEME.accent)
end)

-- PASSAGE DE PALIER EN MATCH (~1,42 s, compact, haut d'écran pour ne jamais gêner la visée) :
-- synchronisé avec les sons et confettis de BarrePasse (Palier + Caisse_Pop + Lot_XP + Reclamer).
RE.Niveau.OnClientEvent:Connect(function(niveau, bonus)
	-- au lobby (ouverture de caisse / connexion), ClientLobby.Passe affiche déjà son propre bandeau + son Palier
	if not S.enArene and joueur:GetAttribute("BarrePasseTest") ~= true then return end
	if UI.niveauFete then UI.niveauFete:Destroy() end
	local grand = TACTILE and 0.72 or 0.82
	local function tw(o, t, props, style, dir, delai)
		TweenService:Create(o, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out, 0, false, delai or 0), props):Play()
	end
	local function trait(o, ep, couleur)
		local s = Instance.new("UIStroke")
		s.Thickness = ep
		s.Color = couleur or Color3.new(0, 0, 0)
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = o
		return s
	end
	local NOIR, BLANC, JAUNE = Color3.new(0, 0, 0), Color3.new(1, 1, 1), Color3.fromRGB(255, 224, 66)
	local CYAN = Color3.fromRGB(70, 220, 255)
	local PENTE = 20
	local tanP, cosP = math.tan(math.rad(PENTE)), math.cos(math.rad(PENTE))
	local W, H, E = 400, 68, 3 -- bandeau compact : largeur, hauteur, contour noir
	local XB = 32 -- centre du bandeau, décalé pour le losange du palier à gauche
	local XL = XB - W / 2 - 6 -- centre du losange
	local niv = tonumber(niveau) or 1
	local fete = Instance.new("CanvasGroup")
	fete.AnchorPoint = Vector2.new(0.5, 0.5)
	fete.Position = UDim2.fromScale(0.5, 0.21)
	fete.Size = UDim2.fromOffset(860 * grand, 290 * grand)
	fete.BackgroundTransparency = 1
	fete.BorderSizePixel = 0
	fete.ZIndex = 70
	fete.Parent = gui
	UI.niveauFete = fete
	Debris:AddItem(fete, 1.75)
	local boite = cadre(fete, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(860, 290), BackgroundTransparency = 1, ZIndex = 70 })
	local echBoite = Instance.new("UIScale")
	echBoite.Scale = grand
	echBoite.Parent = boite
	local function para(x, w, h, couleur, z)
		local c = Instance.new("CanvasGroup")
		c.AnchorPoint = Vector2.new(0.5, 0.5)
		c.Position = UDim2.new(0.5, x, 0.5, 0)
		c.Size = UDim2.fromOffset(w + h * tanP + 4, h)
		c.BackgroundTransparency = 1
		c.BorderSizePixel = 0
		c.ZIndex = z
		c.Parent = boite
		local r = cadre(c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(0, h * 3), Rotation = PENTE, BackgroundColor3 = couleur, ZIndex = z })
		return c, r, w * cosP
	end
	-- bandeau or vif (dégradé passe de combat) à contour noir
	local _, rectN, largeurN = para(XB, W + 2 * E / cosP, H + 2 * E, NOIR, 71)
	local cadreB, rectB, largeurB = para(XB, W, H, BLANC, 72)
	local gC = Instance.new("UIGradient")
	gC.Color = ColorSequence.new(Color3.fromRGB(255, 224, 72), Color3.fromRGB(255, 136, 18))
	gC.Rotation = -PENTE
	gC.Parent = rectB
	local gR = Instance.new("UIGradient")
	gR.Rotation = 90
	gR.Color = ColorSequence.new(BLANC, Color3.fromRGB(210, 195, 175))
	gR.Parent = cadreB
	local eclairB = cadre(cadreB, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(largeurB, H * 3), Rotation = PENTE, BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 73 })
	tw(rectN, 0.12, { Size = UDim2.fromOffset(largeurN, (H + 2 * E) * 3) }, Enum.EasingStyle.Quint)
	tw(rectB, 0.12, { Size = UDim2.fromOffset(largeurB, H * 3) }, Enum.EasingStyle.Quint)
	-- « TIER UP » : blanc, contour noir, épaisseur noire dessous
	local mot = cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, XB + 20, 0.5, -2), Size = UDim2.fromOffset(W, H), BackgroundTransparency = 1, ZIndex = 75 })
	local echMot = Instance.new("UIScale")
	echMot.Scale = 2.2
	echMot.Parent = mot
	local labelsMot = {}
	for _, d in ipairs({ { 5, NOIR, 75 }, { 0, BLANC, 76 } }) do
		local t = texte(mot, { Position = UDim2.fromOffset(0, d[1]), Size = UDim2.fromScale(1, 1), Text = "TIER UP!", Font = F.titre, TextSize = 52, TextColor3 = d[2], TextTransparency = 1, ZIndex = d[3] })
		table.insert(labelsMot, { t = t, s = trait(t, 3.5) })
	end
	for _, l in ipairs(labelsMot) do
		l.s.Transparency = 1
		tw(l.t, 0.06, { TextTransparency = 0 })
		tw(l.s, 0.06, { Transparency = 0 })
	end
	tw(echMot, 0.12, { Scale = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	-- losange du palier (cyan -> bleu électrique pour contraster avec le bandeau or)
	local losange = cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, XL, 0.5, 0), Size = UDim2.fromOffset(72, 72), Rotation = 45, BackgroundColor3 = BLANC, ZIndex = 77 })
	arrondi(losange, 12)
	local gL = Instance.new("UIGradient")
	gL.Rotation = 45
	gL.Color = ColorSequence.new(Color3.fromRGB(90, 232, 255), Color3.fromRGB(38, 108, 255))
	gL.Parent = losange
	trait(losange, 4)
	local eclairL = arrondi(cadre(losange, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 78 }), 12)
	local echL = Instance.new("UIScale")
	echL.Scale = 0
	echL.Parent = losange
	local chiffre = texte(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, XL, 0.5, -1), Size = UDim2.fromOffset(105, 58), Text = tostring(math.max(1, niv - 1)), Font = F.titre, TextSize = niv >= 100 and 28 or 38, TextColor3 = BLANC, ZIndex = 79 })
	trait(chiffre, 3.5)
	local echC = Instance.new("UIScale")
	echC.Scale = 0
	echC.Parent = chiffre
	-- traits « /// » de chaque côté
	local traits = {}
	for _, cote in ipairs({ -1, 1 }) do
		local x0 = cote < 0 and (XL - 58) or (XB + W / 2 + 26)
		for k = 0, 2 do
			local x = x0 + cote * k * 16
			local b = cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, x, 0.5, 0), Size = UDim2.fromOffset(8, 40), Rotation = PENTE, BackgroundColor3 = (k == 1) and CYAN or JAUNE, BackgroundTransparency = 1, ZIndex = 71 })
			local s = trait(b, 2)
			s.Transparency = 1
			table.insert(traits, { b = b, s = s, x = x, cote = cote })
		end
	end
	-- micro-secousse au choc et au changement de chiffre
	local t0 = os.clock()
	local cx
	cx = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		if not fete.Parent or t > 0.75 then
			boite.Position = UDim2.fromScale(0.5, 0.5)
			cx:Disconnect()
			return
		end
		local a = 0
		if t >= 0.12 and t < 0.30 then a = 7 * (1 - (t - 0.12) / 0.18) end
		if t >= 0.48 and t < 0.66 then a = 5 * (1 - (t - 0.48) / 0.18) end
		boite.Position = UDim2.new(0.5, math.noise(t * 44, 1.3) * a * 2, 0.5, math.noise(t * 44, 7.9) * a * 2)
	end)
	-- 0,12 s : CHOC
	task.delay(0.12, function()
		if not fete.Parent then return end
		eclairB.BackgroundTransparency = 0.12
		tw(eclairB, 0.2, { BackgroundTransparency = 1 })
		echMot.Scale = 1.1
		tw(echMot, 0.15, { Scale = 1 }, Enum.EasingStyle.Back)
		tw(echL, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
		tw(echC, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
		for _, tr in ipairs(traits) do
			tr.b.BackgroundTransparency = 0
			tr.s.Transparency = 0
			tw(tr.b, 0.42, { Position = UDim2.new(0.5, tr.x + tr.cote * 36, 0.5, 0) }, Enum.EasingStyle.Quart)
			tw(tr.b, 0.2, { BackgroundTransparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0.24)
			tw(tr.s, 0.2, { Transparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0.24)
		end
	end)
	-- 0,24 / 0,32 / 0,40 s : 3 « pop » qui montent vite en hauteur
	for k, t in ipairs({ 0.24, 0.32, 0.40 }) do
		task.delay(t, function()
			if not fete.Parent then return end
			echL.Scale = 1.15
			tw(echL, 0.08, { Scale = 1 })
			jouerSon("niveauTic", nil, 0.95, 1.05 + k * 0.17)
		end)
	end
	-- 0,48 s : le NOUVEAU palier claque + double onde + 10 éclats + drop sonore dopamine
	task.delay(0.48, function()
		if not fete.Parent then return end
		chiffre.Text = tostring(niv)
		chiffre.TextSize = niv >= 100 and 28 or 38
		echC.Scale = 1.85
		tw(echC, 0.28, { Scale = 1 }, Enum.EasingStyle.Back)
		echL.Scale = 1.42
		tw(echL, 0.28, { Scale = 1 }, Enum.EasingStyle.Back)
		eclairL.BackgroundTransparency = 0
		tw(eclairL, 0.26, { BackgroundTransparency = 1 })
		for idx, col in ipairs({ BLANC, JAUNE }) do
			local d = (idx - 1) * 0.05
			local anneau = arrondi(cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, XL, 0.5, 0), Size = UDim2.fromOffset(66, 66), BackgroundTransparency = 1, ZIndex = 76 }), 1000)
			local sA = trait(anneau, idx == 1 and 5 or 3.5, col)
			tw(anneau, 0.36, { Size = UDim2.fromOffset(idx == 1 and 195 or 230, idx == 1 and 195 or 230) }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, d)
			tw(sA, 0.36, { Transparency = 1, Thickness = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, d)
			Debris:AddItem(anneau, 0.45)
		end
		for i = 1, 10 do
			local a = (i - 0.5) / 10 * math.pi * 2
			local dx, dy = math.cos(a), math.sin(a)
			local e = cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, XL + dx * 46, 0.5, dy * 46), Size = UDim2.fromOffset(6, 18), Rotation = math.deg(a) + 90, BackgroundColor3 = (i % 2 == 0) and CYAN or JAUNE, ZIndex = 76 })
			trait(e, 1.5)
			tw(e, 0.36, { Position = UDim2.new(0.5, XL + dx * 114, 0.5, dy * 114), Size = UDim2.fromOffset(2, 6) }, Enum.EasingStyle.Quart)
			Debris:AddItem(e, 0.37)
		end
		jouerSon("niveauDing", nil, 1.05, 1.12)
		jouerSon("niveauPop", nil, 0.95, 1.05)
		jouerSon("niveauEclat", nil, 1.1, 1.55)
	end)
	-- 1,22 s : sortie rapide (fini à 1,42 s)
	task.delay(1.22, function()
		if not fete.Parent then return end
		tw(fete, 0.2, { GroupTransparency = 1, Position = UDim2.new(0.5, 0, 0.21, -20 * grand) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		tw(echMot, 0.2, { Scale = 0.85 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		jouerSon("niveauWhoosh", nil, 0.45, 1.6)
	end)
	-- sons d'attaque (la fanfare « Palier » + « Lot_XP » + « Caisse_Pop » est jouée par BarrePasse à 0,18 s)
	jouerSon("niveauWhoosh", nil, 0.85, 1.12)
	task.delay(0.1, function() jouerSon("niveauImpact", nil, 0.95, 1.08) end)
	if (tonumber(bonus) or 0) > 0 then
		task.delay(0.1, function() gainPieces(bonus, 0, true) end)
	end
end)

RE.Mort.OnClientEvent:Connect(function(tueur, delai, positionTueur, pvTueur, modeleTueur)
	S.mort = true
	S.serieKills = 0
	S.tueurPos = positionTueur
	S.specTueur = modeleTueur
	UI.combat.Visible = false
	UI.mort.Visible = true
	if UI.mortTitreEchelle then
		UI.mortTitreEchelle.Scale = 1.35
		TweenService:Create(UI.mortTitreEchelle, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	UI.mortPar.Text = tueur and ("BY " .. string.upper(tueur)) or ""
	UI.mortPv.Text = (tueur and pvTueur) and (string.upper(tueur) .. " HAD " .. pvTueur .. " HP LEFT") or ""
	S.reapDemandee = false
	local jaune = '<font color="#FFCA18">'
	UI.specAide.Text = TACTILE and "TAP THE SCREEN  -  NEXT PLAYER"
		or (jaune .. nomTouche(REG.touches.Tirer) .. "</font>  NEXT PLAYER     " .. jaune .. nomTouche(REG.touches.Viser) .. "</font>  PREVIOUS")
	UI.mortAide.Text = TACTILE and "" or ("PRESS  " .. jaune .. nomTouche(REG.touches.Sauter) .. "</font>  TO RESPAWN")
	-- on commence par regarder celui qui t'a tué
	if modeleTueur and modeleTueur.Parent and modeleTueur ~= joueur.Character then
		regarder(modeleTueur)
	else
		S.spec = nil
		specSuivant(1)
	end
	local id = {}
	S.mortId = id
	local dureeTotal = math.max(1, delai or CFG.reapparition)
	-- (2026-12-30) son tout premier match, au doigt : il revient tout seul au bout de 3 s (beaucoup attendaient sans voir RESPAWN)
	local retourSeul = S.nouveauDoigt()
	if retourSeul then dureeTotal = math.min(dureeTotal, 3) end
	UI.mortBarre.Size = UDim2.fromScale(1, 1)
	if UI.mortBarreTween then UI.mortBarreTween:Cancel() end
	UI.mortBarreTween = TweenService:Create(UI.mortBarre, TweenInfo.new(dureeTotal, Enum.EasingStyle.Linear), { Size = UDim2.fromScale(0, 1) })
	UI.mortBarreTween:Play()
	task.spawn(function()
		for i = math.ceil(dureeTotal), 1, -1 do
			if not UI.mort.Visible or S.reapDemandee or S.mortId ~= id then return end
			UI.mortChrono.Text = "RESPAWN IN " .. i .. "s"
			task.wait(1)
		end
		if UI.mort.Visible and S.mortId == id and not S.reapDemandee then
			UI.mortChrono.Text = "RESPAWNING..."
			if retourSeul then demanderReapparition() end
		end
	end)
end)

RE.Fin.OnClientEvent:Connect(function(data)
	-- (2026-12-09) fin de partie : la série de sons de kill repart de 0 pour la prochaine (les stats des armes, elles, restent)
	S.serieKills = 0
	S.serieKillsRGX = 0
	UI.mort.Visible = false
	UI.tableau.Visible = false
	-- (2026-12-19, FIN DE PARTIE v2, stats_lobby) joueur resté AU LOBBY pendant le match : le panneau « MATCH RESULTS »
	-- du lobby (ClientLobby/ResultatsMatch, qui pose l'attribut local « ResultatsLobby ») remplace cet écran
	if joueur:GetAttribute("EnArene") ~= true and joueur:GetAttribute("ResultatsLobby") == true then
		S.finId = {}
		UI.fin.Visible = false
		return
	end
	-- (2026-12-18, FIN DE PARTIE) la cinématique des deux premiers (StarterPlayerScripts.CinematiqueFinClient) remplace
	-- cet écran : si elle est installée, on attend que le serveur dise si ce joueur la regarde (attribut joueur
	-- « CinematiqueFin » : "prep" = il la prépare, "oui" = elle se joue) ; sinon, l'écran de fin habituel.
	if ReplicatedStorage:GetAttribute("CinematiqueFinActive") then
		local debutAttente = os.clock()
		while joueur:GetAttribute("CinematiqueFin") == nil and os.clock() - debutAttente < 1.5 do task.wait() end
		while joueur:GetAttribute("CinematiqueFin") == "prep" and os.clock() - debutAttente < 6 do task.wait() end
		if joueur:GetAttribute("CinematiqueFin") == "oui" then
			S.finId = {}
			UI.fin.Visible = false
			return
		end
	end
	for _, c in ipairs(UI.finListe:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	local gagne = data.rang == 1 and data.gagnant ~= nil
	UI.finTitre.Text = gagne and "VICTORY" or "MATCH OVER"
	UI.finTitre.TextColor3 = gagne and THEME.accent or THEME.texte
	UI.finBande.BackgroundColor3 = gagne and THEME.accent or THEME.cyan
	-- (2026-12-09) égalité de kills en tête : on dit comment elle a été tranchée (à la place du nom de la carte)
	local departage = (data.departage == "morts" and "TIE-BREAK: FEWER DEATHS") or (data.departage == "premier" and "TIE-BREAK: REACHED IT FIRST") or nil
	UI.finGagnant.Text = data.gagnant and ("WINNER: " .. string.upper(data.gagnant) .. "  -  " .. tostring(data.killsGagnant) .. ((tonumber(data.killsGagnant) == 1) and " KILL  -  " or " KILLS  -  ") .. (departage or tostring(data.carte))) or "NO WINNER"
	for i, s in ipairs(data.top or {}) do
		local moi = (s.u ~= nil and s.u == joueur.UserId) or (s.u == nil and s.n == joueur.DisplayName)
		local colR = (i == 1 and Color3.fromRGB(255, 210, 40)) or (i == 2 and Color3.fromRGB(210, 218, 232)) or (i == 3 and Color3.fromRGB(220, 140, 74)) or THEME.gris
		local kd = (s.m or 0) > 0 and string.format("%.2f", (s.k or 0) / s.m) or string.format("%.2f", s.k or 0)
		local ligne = arrondi(cadre(UI.finListe, { Size = UDim2.new(1, 0, 0, 36), BackgroundColor3 = moi and Color3.fromRGB(68, 54, 24) or THEME.carte, LayoutOrder = i, ZIndex = 16 }), 8)
		if moi then contour(ligne, 1.5, THEME.accent, 0.2) end
		if i <= 3 then
			arrondi(cadre(ligne, { Position = UDim2.fromOffset(4, 7), Size = UDim2.new(0, 3, 1, -14), BackgroundColor3 = colR, ZIndex = 17 }), 2)
		end
		texte(ligne, { Position = UDim2.fromOffset(14, 0), Size = UDim2.fromOffset(32, 36), Text = "#" .. i, Font = F.titre, TextSize = 15, TextColor3 = colR, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 17 })
		texte(ligne, { Position = UDim2.fromOffset(48, 0), Size = UDim2.new(0.56, -48, 1, 0), Text = tostring(s.n), Font = (moi or i == 1) and F.titre or F.gras, TextSize = 15, TextColor3 = moi and THEME.accent or (i == 1 and Color3.fromRGB(255, 224, 96) or THEME.texte), TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 17 })
		texte(ligne, { Position = UDim2.fromScale(0.56, 0), Size = UDim2.fromScale(0.24, 1), Text = tostring(s.k) .. " / " .. tostring(s.m), Font = F.titre, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 17 })
		texte(ligne, { Position = UDim2.fromScale(0.80, 0), Size = UDim2.new(0.20, -12, 1, 0), Text = kd .. " KD", Font = F.gras, TextSize = 12, TextColor3 = THEME.cyan, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 17 })
	end
	UI.finGains.Text = (data.pieces or 0) > 0 and ("+" .. data.pieces .. " COINS     +" .. tostring(data.xp) .. " XP") or "MATCH COMPLETE"
	-- barre d'XP animée jusqu'au palier actuel (valeurs directes du serveur : jamais en retard sur les attributs)
	do
		local niv = data.niv or joueur:GetAttribute("Niveau") or 1
		local xp = (data.xpActuel ~= nil) and data.xpActuel or (joueur:GetAttribute("Xp") or 0)
		local xpMax = data.xpMax or joueur:GetAttribute("XpMax") or 100
		local frac = math.clamp(xp / math.max(1, xpMax), 0, 1)
		UI.finXpLabel.Text = "TIER " .. tostring(niv) .. "   -   " .. tostring(xp) .. " / " .. tostring(xpMax) .. " XP"
		UI.finXpBarre.Size = UDim2.fromScale(0, 1)
		TweenService:Create(UI.finXpBarre, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.2), { Size = UDim2.fromScale(frac, 1) }):Play()
	end
	local suite = data.suite or 0
	UI.finSuite.Text = (data.rang and ("You finished #" .. data.rang) or "") .. (suite > 0 and ("   -   WIN STREAK " .. suite) or "")
	UI.fin.Visible = true
	if UI.finEchelle then
		UI.finEchelle.Scale = 0.88
		TweenService:Create(UI.finEchelle, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	if gagne then
		jouerSon("niveauImpact", nil, 0.8, 1)
		task.delay(0.08, function() jouerSon("niveauFanfare", nil, 0.75, 1) end)
	end
	local jeton = {}
	S.finId = jeton
	local duree = math.ceil(data.duree or 10)
	task.spawn(function()
		for i = duree, 1, -1 do
			if S.finId ~= jeton or not UI.fin.Visible then return end
			UI.finChrono.Text = "NEXT VOTE IN " .. i .. "s"
			task.wait(1)
		end
		if S.finId == jeton then UI.fin.Visible = false end
	end)
end)

-- rattrapage des têtes 3D du classement en haut (le chrono, lui, avance à chaque image dans le bloc TOP_HUD)
task.spawn(function()
	while true do
		if S.enArene and TOP_HUD.majAvatars then TOP_HUD.majAvatars() end
		task.wait(0.2)
	end
end)

---------------------------------------------------------------------------
-- BOUCLE PRINCIPALE : caméra, déplacements, vue FPS, réticule
---------------------------------------------------------------------------
local function deplacer(dt, hum, hrp, fige)
	local T = REG.touches
	if not hum.UseJumpPower or hum.JumpPower ~= MVT.SAUT then
		hum.UseJumpPower = true
		hum.JumpPower = MVT.SAUT
	end
	local x, z = 0, 0
	local actif = not S.uiOuverte and not fige and not S.mort
	if actif and CLAVIER then
		if estEnfonce(T.Avancer) then z += 1 end
		if estEnfonce(T.Reculer) then z -= 1 end
		if estEnfonce(T.Droite) then x += 1 end
		if estEnfonce(T.Gauche) then x -= 1 end
	end
	local avant = Vector3.new(-math.sin(S.yaw), 0, -math.cos(S.yaw))
	local droite = Vector3.new(math.cos(S.yaw), 0, -math.sin(S.yaw))
	local dir = avant * z + droite * x
	if dir.Magnitude > 1 then dir = dir.Unit end
	-- direction voulue par le joueur (touches, ou joystick sur mobile) : l'élan tourne vers elle
	if CLAVIER then
		S.dirEntree = dir
	else
		local md = hum.MoveDirection
		S.dirEntree = Vector3.new(md.X, 0, md.Z)
	end

	S.sprint = false -- pas de course : seulement la glissade

	local vitesse = CFG.vitesse
	if S.glisse then
		local p = (os.clock() - S.glisse.debut) / MVT.GLISSE_DUREE
		-- (2026-12-07 : quitter le sol moins de 0,15 s - petite bosse, joint entre deux dalles à pleine vitesse - ne
		-- coupe plus la glissade : avant, l'élan du slide-jump suivant était perdu « quand on va trop vite »)
		local quitteSol = not S.auSol and os.clock() - (S.dernierSol or 0) > 0.15
		if p >= 1 or (quitteSol and p > 0.3) then
			S.glisse = nil
			S.accroupi = false
		else
			-- la vitesse part de vDepart et redescend vers GLISSE_FIN (bien plus vite qu'en marchant), en douceur à la fin
			local v0 = S.glisse.vDepart or MVT.GLISSE_DEPART
			vitesse = v0 - (v0 - MVT.GLISSE_FIN) * (1 - (1 - p) ^ 2)
			S.glisse.vitesse = vitesse
			dir = S.glisse.dir
		end
	end
	if not S.glisse then
		if S.accroupi then
			vitesse = 8
		elseif S.vise and (S.viseMaintenu or S.viseMobile) then -- (2026-12-19/21) la visée au doigt (FIRE maintenu) ne ralentit pas
			vitesse = MVT.VISEE
		elseif S.sprint then
			vitesse = 24
		end
	end
	if fige or S.uiOuverte then vitesse = fige and 0 or vitesse end
	-- petit boost après un kill au couteau (BOOST_COUTEAU), qui s'efface sur les 40 derniers % (pas en glissade)
	local boost = S.boostCouteau and S.boostCouteau - os.clock()
	if boost and boost > 0 and not S.glisse and not fige then
		vitesse *= 1 + BOOST_COUTEAU.BONUS * math.min(1, boost / (BOOST_COUTEAU.DUREE * 0.4))
	end
	hum.WalkSpeed = vitesse
	if CLAVIER or S.glisse then
		hum:Move(S.uiOuverte and Vector3.zero or dir, false)
	end
	if actif and CLAVIER and estEnfonce(T.Sauter) then
		-- SLIDE-JUMP : sauter pendant une glissade garde sa vitesse en l'air (+15 %)
		if S.glisse and (S.auSol or os.clock() - (S.dernierSol or 0) < 0.15) then
			S.elan = { v = S.glisse.dir * vitesseElan(S.glisse), decolle = os.clock() }
			S.elanSlide = os.clock()
		end
		S.accroupi = false
		S.glisse = nil
		hum.Jump = true
	end
	-- (2026-12-12, le user : « parfois je vois l'autre joueur les jambes dans le sol ») la hauteur NATURELLE des hanches
	-- change après l'apparition quand l'avatar finit de charger (corps Rthro, « femme », échelles...) : le moteur la
	-- recalcule. Avant, on réimposait à chaque image l'ancienne valeur relevée à l'apparition -> perso enfoncé dans le
	-- sol, vu par tous les autres (toi, en vue FPS, tu ne le voyais pas). Si la valeur n'est plus celle qu'on a écrite,
	-- c'est le moteur : elle devient la nouvelle base (en gardant l'abaissement de la glissade en cours).
	if S.hipEcrit and math.abs(hum.HipHeight - S.hipEcrit) > 0.01 then
		local abaisse = S.hipBase - S.hipActuel
		S.hipBase = hum.HipHeight
		S.hipActuel = S.hipBase - abaisse
	end
	local cibleHip = S.hipBase - ((S.accroupi or S.glisse) and 1.3 or 0)
	S.hipActuel += (cibleHip - S.hipActuel) * math.min(1, dt * 12)
	-- on ne réécrit la hauteur que si elle change (la réécrire à chaque image dérange le Humanoid pour rien)
	if math.abs(hum.HipHeight - S.hipActuel) > 0.002 then hum.HipHeight = S.hipActuel end
	S.hipEcrit = hum.HipHeight
end

---------------------------------------------------------------------------
-- GESTES HUMAINS : poses clés reliées par une courbe fluide (Catmull-Rom), pas d'arrêt sec.
-- pose = { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] } dans le repère de la main (vue caméra),
-- distances AVANT ECHELLE_VUE. Pour le couteau (lame vers la gauche) : roulis négatif = la pointe monte.
-- courbe (facultative) = vitesse sur le segment qui part de cette clé :
--   "vif"  = part vite et freine (on arrive en douceur)   "lent" = part doucement et accélère (on prend son élan)
--   "tenu" = doux aux deux bouts (pose tenue)
---------------------------------------------------------------------------
local COURBES = {
	vif = function(u) return 1 - (1 - u) * (1 - u) end,
	lent = function(u) return u * u end,
	tenu = function(u) return u * u * (3 - 2 * u) end,
}

local function poseCles(cles, p, cote)
	cote = cote or 1
	p = math.clamp(p, 0, 1)
	local i = 1
	while i < #cles - 1 and p > cles[i + 1][1] do i += 1 end
	local a, b = cles[i], cles[i + 1]
	local avant, apres = cles[math.max(1, i - 1)], cles[math.min(#cles, i + 2)]
	local u = math.clamp((p - a[1]) / math.max(1e-4, b[1] - a[1]), 0, 1)
	local courbe = a[8] and COURBES[a[8]]
	if courbe then u = courbe(u) end
	local v = {}
	for k = 2, 7 do
		local p0, p1, p2, p3 = avant[k], a[k], b[k], apres[k]
		v[k] = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u)
	end
	-- cote = -1 : geste en miroir (gauche/droite)
	return CFrame.new(v[2] * cote, v[3], v[4]) * CFrame.Angles(v[5], v[6] * cote, v[7] * cote)
end

-- piste d'UNE valeur : { { moment 0..1, valeur }, ... }, reliée en douceur (arrêt doux sur chaque clé)
local function valeurCles(cles, p)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then
			local u = (p - a[1]) / math.max(1e-4, b[1] - a[1])
			u = u * u * (3 - 2 * u)
			return a[2] + (b[2] - a[2]) * u
		end
	end
	return cles[#cles][2]
end

-- PISTE DE LA SORTIE DU COUTEAU (2026-12-06), relevée image par image sur la vidéo du user (60 i/s, FOV 80) :
-- une ligne par image du clip = { moment (s depuis l'appui), couteau x, y, z, qx, qy, qz, qw [, main x, y, z, qx, qy, qz, qw] },
-- décalage depuis la pose de repos (COUTEAU_MAIN / COUTEAU_ROT), repère caméra avant ECHELLE_VUE. Sans « main », la
-- main tient le couteau ; avec, le couteau est EN L'AIR et la main fait son propre chemin (lâché 0,25 s, rattrapé 0,80 s).
local PISTE_SORTIE_COUTEAU = {}
do
	local brut = {
		{ 0, 0.2, -1.991, 1.34, -0.3619, -0.2811, 0.1449, 0.8769 },
		{ 0.05, 0.145, -1.435, 1.322, -0.3619, -0.2811, 0.1449, 0.8769 },
		{ 0.09, 0.101, -0.99, 1.309, -0.3619, -0.2811, 0.1449, 0.8769 },
		{ 0.127, 0.061, -0.582, 1.296, -0.3619, -0.2811, 0.1449, 0.8769 },
		{ 0.143, 0.025, -0.397, 1.284, -0.3835, -0.2464, 0.1015, 0.8843 },
		{ 0.16, 0.056, -0.186, 1.286, -0.4016, -0.2071, 0.0254, 0.8917 },
		{ 0.177, 0.104, -0.002, 1.284, -0.4142, -0.1433, -0.0984, 0.8934 },
		{ 0.193, 0.014, 0.198, 1.294, -0.4001, -0.1137, -0.2145, 0.8838 },
		{ 0.21, -0.255, 0.508, 1.331, -0.3692, -0.1656, -0.31, 0.8603 },
		{ 0.227, -0.516, 0.774, 1.29, -0.3504, -0.1963, -0.4062, 0.8208 },
		{ 0.243, -0.631, 0.978, 1.141, -0.3435, -0.1469, -0.5312, 0.7604 },
		{ 0.26, -0.751, 1.307, 0.87, -0.3265, -0.035, -0.6899, 0.6451, -0.685, 1.193, 1.035, -0.3251, -0.0985, -0.5743, 0.7449 },
		{ 0.277, -0.851, 1.816, 0.528, -0.3009, 0.068, -0.8035, 0.5092, -0.692, 1.382, 1.038, -0.3012, -0.0913, -0.5321, 0.7861 },
		{ 0.293, -0.867, 2.3, 0.228, 0.2802, -0.1106, 0.8643, -0.4029, -0.572, 1.164, 0.992, -0.276, -0.0837, -0.4876, 0.824 },
		{ 0.31, -0.866, 2.696, 0.002, 0.2623, -0.115, 0.9016, -0.3241, -0.366, 0.648, 0.922, -0.2497, -0.0757, -0.4412, 0.8586 },
		{ 0.327, -0.888, 3.014, -0.15, 0.245, -0.1143, 0.9271, -0.2595, -0.096, -0.055, 0.829, -0.2224, -0.0674, -0.393, 0.8897 },
		{ 0.36, -1.042, 3.771, -0.424, 0.1792, -0.2265, 0.9562, -0.0482, 0.335, -1.308, 0.641, -0.1652, -0.0501, -0.2919, 0.9407 },
		{ 0.377, -1.074, 3.922, -0.513, 0.1256, -0.2848, 0.9503, 0.0065, 0.387, -1.549, 0.586, -0.1355, -0.0411, -0.2395, 0.9605 },
		{ 0.393, -1.085, 4.029, -0.587, 0.0704, -0.3013, 0.9497, 0.0479, 0.401, -1.726, 0.531, -0.1053, -0.0319, -0.186, 0.9764 },
		{ 0.41, -1.091, 4.118, -0.622, 0.0401, -0.2473, 0.9638, 0.091, 0.388, -1.854, 0.478, -0.0746, -0.0226, -0.1319, 0.9882 },
		{ 0.427, -1.103, 4.205, -0.635, 0.0325, -0.152, 0.9779, 0.1398, 0.357, -1.95, 0.428, -0.0437, -0.0132, -0.0771, 0.996 },
		{ 0.443, -1.118, 4.278, -0.655, 0.0329, -0.0872, 0.9776, 0.1889, 0.32, -2.03, 0.382, -0.0125, -0.0038, -0.0221, 0.9997 },
		{ 0.46, -1.139, 4.336, -0.683, 0.0366, -0.0905, 0.9641, 0.2467, 0.285, -2.108, 0.341, -0.0009, -0.0003, -0.0008, 1 },
		{ 0.477, -1.153, 4.381, -0.713, 0.0394, -0.1338, 0.9398, 0.3121, 0.264, -2.164, 0.316, -0.006, -0.0021, -0.0057, 1 },
		{ 0.493, -1.158, 4.415, -0.743, 0.0341, -0.1822, 0.91, 0.3707, 0.24, -2.213, 0.293, -0.0154, -0.0054, -0.0145, 0.9998 },
		{ 0.51, -1.164, 4.446, -0.767, 0.0202, -0.2264, 0.8767, 0.424, 0.213, -2.253, 0.272, -0.0285, -0.0099, -0.0269, 0.9992 },
		{ 0.527, -1.167, 4.468, -0.775, 0.0038, -0.2676, 0.8354, 0.4801, 0.183, -2.284, 0.254, -0.0449, -0.0156, -0.0423, 0.998 },
		{ 0.543, -1.156, 4.474, -0.764, -0.0141, -0.3044, 0.778, 0.5494, 0.148, -2.307, 0.237, -0.064, -0.0222, -0.0603, 0.9959 },
		{ 0.56, -1.129, 4.462, -0.757, -0.0495, -0.328, 0.7067, 0.6249, 0.108, -2.32, 0.222, -0.0854, -0.0296, -0.0804, 0.9927 },
		{ 0.577, -1.091, 4.42, -0.762, -0.0982, -0.3325, 0.6324, 0.6928, 0.061, -2.322, 0.209, -0.1085, -0.0377, -0.1022, 0.9881 },
		{ 0.593, -1.052, 4.325, -0.76, -0.1342, -0.3272, 0.5554, 0.7526, 0.009, -2.315, 0.196, -0.1329, -0.0461, -0.1251, 0.9821 },
		{ 0.61, -1.013, 4.148, -0.754, -0.158, -0.3136, 0.465, 0.8127, -0.07, -2.289, 0.182, -0.158, -0.0548, -0.1487, 0.9746 },
		{ 0.627, -0.989, 3.905, -0.763, -0.1822, -0.2934, 0.3775, 0.8592, -0.184, -2.236, 0.169, -0.1833, -0.0636, -0.1725, 0.9657 },
		{ 0.643, -0.983, 3.593, -0.781, -0.2034, -0.2727, 0.2969, 0.8922, -0.312, -2.162, 0.16, -0.2082, -0.0723, -0.196, 0.9555 },
		{ 0.66, -0.989, 3.195, -0.805, -0.2242, -0.2502, 0.2144, 0.9172, -0.446, -2.071, 0.153, -0.2325, -0.0807, -0.2188, 0.9442 },
		{ 0.677, -0.993, 2.785, -0.833, -0.2487, -0.2226, 0.1429, 0.9317, -0.572, -1.967, 0.147, -0.2554, -0.0886, -0.2404, 0.9322 },
		{ 0.693, -0.993, 2.352, -0.836, -0.272, -0.196, 0.0718, 0.9394, -0.679, -1.855, 0.143, -0.2768, -0.096, -0.2605, 0.92 },
		{ 0.71, -0.999, 1.819, -0.789, -0.2957, -0.17, -0.0214, 0.9398, -0.787, -1.682, 0.14, -0.296, -0.1027, -0.2786, 0.9078 },
		{ 0.727, -1.026, 1.212, -0.69, -0.3225, -0.1405, -0.1321, 0.9267, -0.877, -1.437, 0.145, -0.3129, -0.1086, -0.2945, 0.8964 },
		{ 0.743, -1.069, 0.73, -0.545, -0.3399, -0.1199, -0.2221, 0.9059, -0.94, -1.171, 0.15, -0.3269, -0.1135, -0.3077, 0.8863 },
		{ 0.76, -1.1, 0.446, -0.364, -0.3458, -0.1179, -0.2778, 0.8884, -0.995, -0.908, 0.141, -0.3379, -0.1173, -0.318, 0.878 },
		{ 0.777, -1.113, 0.262, -0.182, -0.3471, -0.1221, -0.31, 0.8766, -1.06, -0.48, 0.086, -0.3454, -0.1199, -0.3251, 0.8722 },
		{ 0.793, -1.113, 0.084, -0.037, -0.3484, -0.1221, -0.3275, 0.8697, -1.1, -0.088, 0.018, -0.3491, -0.1212, -0.3286, 0.8692 },
		{ 0.81, -1.106, -0.096, 0.059, -0.3509, -0.1201, -0.331, 0.8677 },
		{ 0.843, -1.025, -0.509, 0.168, -0.3553, -0.1091, -0.2743, 0.8869 },
		{ 0.877, -0.732, -0.888, 0.164, -0.3471, -0.0674, -0.1668, 0.9204 },
		{ 0.893, -0.656, -0.949, 0.172, -0.3321, -0.0654, -0.1442, 0.9299 },
		{ 0.91, -0.551, -1.008, 0.171, -0.3147, -0.0537, -0.1294, 0.9388 },
		{ 0.927, -0.437, -1.037, 0.161, -0.2945, -0.038, -0.1121, 0.9483 },
		{ 0.96, -0.327, -0.854, 0.178, -0.1859, -0.0692, -0.0121, 0.9801 },
		{ 0.977, -0.284, -0.774, 0.17, -0.1326, -0.0599, 0.0112, 0.9893 },
		{ 0.993, -0.212, -0.689, 0.151, -0.0701, -0.0364, 0.023, 0.9966 },
		{ 1.01, -0.14, -0.62, 0.129, -0.0151, -0.0124, 0.0233, 0.9995 },
		{ 1.043, -0.045, -0.496, 0.08, 0.0332, 0.0097, 0.0168, 0.9993 },
		{ 1.06, -0.027, -0.439, 0.063, 0.027, 0.0108, 0.016, 0.9994 },
		{ 1.077, -0.011, -0.355, 0.047, 0.014, 0.0084, 0.0158, 0.9997 },
		{ 1.093, -0, -0.246, 0.036, 0.0122, 0.0033, 0.0166, 0.9998 },
		{ 1.11, 0.001, -0.149, 0.031, 0.0316, -0.0005, 0.019, 0.9993 },
		{ 1.127, -0.002, -0.087, 0.026, 0.0591, -0.0012, 0.022, 0.998 },
		{ 1.16, -0.007, 0.003, 0.004, 0.0934, -0.0019, 0.0253, 0.9953 },
		{ 1.177, -0.005, 0.01, -0.006, 0.0947, -0.0011, 0.0239, 0.9952 },
		{ 1.21, 0.004, -0.006, -0.047, 0.0964, 0.0079, 0.0143, 0.9952 },
		{ 1.227, 0.008, -0.016, -0.063, 0.0948, 0.0141, 0.0099, 0.9953 },
		{ 1.243, 0.012, -0.028, -0.077, 0.0889, 0.0203, 0.0052, 0.9958 },
		{ 1.26, 0.016, -0.035, -0.082, 0.0702, 0.0223, 0.0007, 0.9973 },
		{ 1.277, 0.018, -0.035, -0.074, 0.0356, 0.0169, -0.0018, 0.9992 },
		{ 1.293, 0.015, -0.026, -0.052, 0.0007, 0.0054, -0.0016, 1 },
		{ 1.31, 0.008, -0.014, -0.019, -0.0202, -0.0077, 0.0001, 0.9998 },
		{ 1.327, 0, -0.003, 0.015, -0.0267, -0.018, 0.0013, 0.9995 },
		{ 1.343, -0.005, 0.005, 0.043, -0.0253, -0.0245, 0.0013, 0.9994 },
		{ 1.36, -0.008, 0.007, 0.06, -0.0238, -0.0272, -0.0002, 0.9993 },
		{ 1.393, -0.01, 0.012, 0.062, -0.0459, -0.0125, -0.0078, 0.9988 },
		{ 1.41, -0.01, 0.015, 0.052, -0.0598, -0.0017, -0.0105, 0.9982 },
		{ 1.427, -0.011, 0.02, 0.046, -0.0703, 0.0044, -0.011, 0.9975 },
		{ 1.443, -0.011, 0.025, 0.045, -0.0737, 0.0046, -0.0093, 0.9972 },
		{ 1.46, -0.011, 0.029, 0.047, -0.0722, 0.0029, -0.007, 0.9974 },
		{ 1.493, -0.009, 0.04, 0.052, -0.0628, -0.0012, -0.0013, 0.998 },
		{ 1.56, 0, 0, 0, 0, 0, 0, 1 },
	}
	for _, l in ipairs(brut) do
		local arme = CFrame.new(l[2], l[3], l[4], l[5], l[6], l[7], l[8])
		local main = l[9] and CFrame.new(l[9], l[10], l[11], l[12], l[13], l[14], l[15]) or arme
		table.insert(PISTE_SORTIE_COUTEAU, { t = l[1], arme = arme, main = main })
	end
end
-- place de la main et du couteau à ce moment de la piste (entre deux images du clip : interpolées)
local function lirePiste(piste, tau)
	local n = #piste
	if tau <= piste[1].t then return piste[1].main, piste[1].arme end
	if tau >= piste[n].t then return piste[n].main, piste[n].arme end
	local i = 1
	while piste[i + 1].t < tau do i += 1 end
	local a, b = piste[i], piste[i + 1]
	local u = (tau - a.t) / (b.t - a.t)
	return a.main:Lerp(b.main, u), a.arme:Lerp(b.arme, u)
end

-- PISTES DES COUPS DE COUTEAU (2026-12-06), relevées image par image sur le 2e clip du user (60 i/s, FOV 80), même
-- format que la sortie : { moment (s depuis le clic), x, y, z, qx, qy, qz, qw } = décalage de la main depuis le repos.
-- Les moments où la main est hors de l'écran (sortie à gauche / en bas) sont complétés en douceur.
-- PISTE_GAUCHE_COUP : la main gauche plonge hors de l'écran pendant le coup et remonte au retour (relevé aussi).
local function construirePiste(brut)
	local piste = {}
	for _, l in ipairs(brut) do
		local cf = CFrame.new(l[2], l[3], l[4], l[5], l[6], l[7], l[8])
		table.insert(piste, { t = l[1], arme = cf, main = cf })
	end
	return piste
end
local PISTE_COUP_1 = construirePiste({
	{ 0, 0.828, 1.154, 1.604, -0.3131, 0.9206, -0.229, 0.0455 },
	{ 0.027, 1.091, 1.351, 0.736, -0.4427, 0.8691, -0.2081, 0.0735 },
	{ 0.043, 1.646, 1.209, -3.091, -0.5587, 0.7379, -0.3292, 0.187 },
	{ 0.06, 0.785, 0.713, -5.078, -0.5886, 0.7553, -0.2486, 0.1458 },
	{ 0.077, -0.338, 0.11, -5.847, -0.6031, 0.7766, -0.1573, 0.0919 },
	{ 0.093, -1.564, -0.519, -6.337, -0.6099, 0.7902, -0.0528, 0.0306 },
	{ 0.11, -4.751, -2.368, -7.823, -0.5476, 0.8335, 0.0667, -0.0322 },
	{ 0.143, -6.458, -2.959, -3.925, -0.4741, 0.8429, 0.2364, -0.0946 },
	{ 0.16, -6.438, -2.905, -2.176, -0.4513, 0.8372, 0.2889, -0.1097 },
	{ 0.177, -7.166, -3.665, -1.476, -0.4419, 0.8293, 0.3203, -0.1199 },
	{ 0.215, -8.047, -4.988, -0.753, -0.4419, 0.8293, 0.3203, -0.1199 },
	{ 0.33, -3.647, -5.388, -0.453, -0.2396, -0.0335, 0.0073, 0.9703 },
	{ 0.45, -0.047, -3.788, -0.253, -0.2396, -0.0335, 0.0073, 0.9703 },
	{ 0.505, 0.303, -2.338, -0.253, -0.2396, -0.0335, 0.0073, 0.9703 },
	{ 0.56, 0.248, -0.964, -0.253, -0.2396, -0.0335, 0.0073, 0.9703 },
	{ 0.57, 0.419, -0.92, -0.24, -0.133, -0.0222, 0.0336, 0.9903 },
	{ 0.587, 0.282, -0.732, -0.24, 0.0086, 0.0014, 0.0339, 0.9994 },
	{ 0.604, 0.228, -0.654, -0.164, 0.0086, 0.0015, 0.0371, 0.9993 },
	{ 0.62, 0.04, -0.353, 0.152, 0.0214, 0.004, 0.0523, 0.9984 },
	{ 0.654, -0.065, -0.108, 0.216, 0.0473, 0.008, 0.0361, 0.9982 },
	{ 0.67, -0.052, -0.051, 0.109, 0.0604, 0.0092, 0.0195, 0.9979 },
	{ 0.754, -0.014, 0.001, 0.015, -0.0173, -0.0023, 0.0018, 0.9998 },
	{ 0.78, 0, 0, 0, 0, 0, 0, 1 },
})
local PISTE_COUP_2 = construirePiste({
	{ 0, -2.847, -3.088, 0.147, -0.3055, -0.0464, 0.0185, 0.9509 },
	{ 0.042, -3.947, -2.288, 0.147, -0.3055, -0.0464, 0.0185, 0.9509 },
	{ 0.059, -4.055, -1.336, 0.127, -0.3055, -0.0464, 0.0185, 0.9509 },
	{ 0.075, -4.872, -1.116, 0.118, 0.0213, 0.0045, 0.0745, 0.997 },
	{ 0.092, -3.955, -0.163, -0.276, 0.0687, 0.012, 0.0417, 0.9967 },
	{ 0.109, -3.196, -0.023, -1.581, 0.0262, 0.0003, -0.1179, 0.9927 },
	{ 0.125, -1.855, 0.297, -2.836, -0.0608, 0.0051, -0.2127, 0.9752 },
	{ 0.142, -0.129, 0.45, -3.958, -0.1247, 0.0192, -0.2779, 0.9523 },
	{ 0.159, 1.175, 0.42, -4.085, -0.1498, 0.0267, -0.2996, 0.9419 },
	{ 0.175, 1.779, 0.37, -4.026, -0.1581, 0.0291, -0.3047, 0.9388 },
	{ 0.192, 2.66, 0.203, -3.397, -0.1918, 0.0357, -0.3042, 0.9324 },
	{ 0.209, 3.529, -0.091, -2.419, -0.2378, 0.0443, -0.3012, 0.9224 },
	{ 0.225, 3.726, -0.197, -2.077, -0.2502, 0.047, -0.3016, 0.9188 },
	{ 0.242, 3.899, -0.309, -1.806, -0.2584, 0.0491, -0.3027, 0.9161 },
	{ 0.259, 4.048, -0.466, -1.405, -0.2663, 0.0524, -0.3081, 0.9118 },
	{ 0.275, 4.119, -0.535, -1.299, -0.2703, 0.0541, -0.3106, 0.9097 },
	{ 0.292, 4.283, -0.756, -0.91, -0.2695, 0.0576, -0.3225, 0.9055 },
	{ 0.325, 4.263, -0.833, -0.57, -0.2732, 0.0603, -0.3281, 0.9022 },
	{ 0.342, 4.604, -1.148, -0.31, -0.2639, 0.0634, -0.3455, 0.8983 },
	{ 0.359, 4.893, -1.331, -0.431, -0.2553, 0.0632, -0.3526, 0.898 },
	{ 0.392, 5.116, -1.64, -0.304, -0.2462, 0.0649, -0.367, 0.8947 },
	{ 0.409, 5.158, -1.84, -0.233, -0.2329, 0.0653, -0.3821, 0.8919 },
	{ 0.425, 5.269, -2.195, -0.281, -0.1911, 0.057, -0.4008, 0.8942 },
	{ 0.465, 5.253, -3.688, -0.253, -0.1911, 0.057, -0.4008, 0.8942 },
	{ 0.505, 2.753, -3.188, -0.253, -0.1543, -0.0258, 0.0335, 0.9871 },
	{ 0.542, 0.616, -1.124, -0.24, -0.1543, -0.0258, 0.0335, 0.9871 },
	{ 0.559, 0.575, -1.066, -0.24, -0.1458, -0.0243, 0.0336, 0.9884 },
	{ 0.575, 0.419, -0.92, -0.24, -0.133, -0.0222, 0.0336, 0.9903 },
	{ 0.592, 0.282, -0.732, -0.24, 0.0086, 0.0014, 0.0339, 0.9994 },
	{ 0.609, 0.228, -0.654, -0.164, 0.0086, 0.0015, 0.0371, 0.9993 },
	{ 0.625, 0.04, -0.353, 0.152, 0.0214, 0.004, 0.0523, 0.9984 },
	{ 0.659, -0.065, -0.108, 0.216, 0.0473, 0.008, 0.0361, 0.9982 },
	{ 0.675, -0.052, -0.051, 0.109, 0.0604, 0.0092, 0.0195, 0.9979 },
	{ 0.759, -0.014, 0.001, 0.015, -0.0173, -0.0023, 0.0018, 0.9998 },
	{ 0.78, 0, 0, 0, 0, 0, 0, 1 },
})
local PISTE_GAUCHE_COUP_1 = construirePiste({
	{ 0, 0, 0, 0, 0, 0, 0, 1 },
	{ 0.01, 0, -0.27, 0, 0, 0, 0, 1 },
	{ 0.027, 0, -0.974, 0, 0, 0, 0, 1 },
	{ 0.06, 0, -2.35, 0, 0, 0, 0, 1 },
	{ 0.35, 0, -2.35, 0, 0, 0, 0, 1 },
	{ 0.377, 0, -1.227, 0, 0, 0, 0, 1 },
	{ 0.393, 0, -0.974, 0, 0, 0, 0, 1 },
	{ 0.427, 0, -0.74, 0, 0, 0, 0, 1 },
	{ 0.443, 0, -0.65, 0, 0, 0, 0, 1 },
	{ 0.46, 0, -0.613, 0, 0, 0, 0, 1 },
	{ 0.477, 0, -0.433, 0, 0, 0, 0, 1 },
	{ 0.51, 0, -0.307, 0, 0, 0, 0, 1 },
	{ 0.527, 0, -0.289, 0, 0, 0, 0, 1 },
	{ 0.543, 0, -0.235, 0, 0, 0, 0, 1 },
	{ 0.56, 0, -0.216, 0, 0, 0, 0, 1 },
	{ 0.62, 0, 0, 0, 0, 0, 0, 1 },
	{ 0.65, 0, 0.045, 0, 0, 0, 0, 1 },
	{ 0.72, 0, 0, 0, 0, 0, 0, 1 },
	{ 0.78, 0, 0, 0, 0, 0, 0, 1 },
})
local PISTE_GAUCHE_COUP_2 = construirePiste({
	{ 0, 0, 0, 0, 0, 0, 0, 1 },
	{ 0.009, 0, -1.281, 0, 0, 0, 0, 1 },
	{ 0.03, 0, -2.35, 0, 0, 0, 0, 1 },
	{ 0.37, 0, -2.35, 0, 0, 0, 0, 1 },
	{ 0.392, 0, -0.505, 0, 0, 0, 0, 1 },
	{ 0.409, 0, -0.361, 0, 0, 0, 0, 1 },
	{ 0.425, 0, -0.198, 0, 0, 0, 0, 1 },
	{ 0.442, 0, -0.108, 0, 0, 0, 0, 1 },
	{ 0.459, 0, -0.036, 0, 0, 0, 0, 1 },
	{ 0.475, 0, -0.018, 0, 0, 0, 0, 1 },
	{ 0.492, 0, 0.018, 0, 0, 0, 0, 1 },
	{ 0.509, 0, 0.054, 0, 0, 0, 0, 1 },
	{ 0.525, 0, 0.063, 0, 0, 0, 0, 1 },
	{ 0.575, 0, 0.063, 0, 0, 0, 0, 1 },
	{ 0.59, 0, 0.045, 0, 0, 0, 0, 1 },
	{ 0.66, 0, 0.045, 0, 0, 0, 0, 1 },
	{ 0.675, 0, 0, 0, 0, 0, 0, 1 },
	{ 0.78, 0, 0, 0, 0, 0, 0, 1 },
})

-- Chaque geste : duree (s), bloque (s pendant lesquelles on ne peut pas attaquer), pistes droite / gauche,
-- et des moments clés (0..1) : lacher / attrape (vol de l'arme), cale (gun calé dans la paume après un tour),
-- chien (le pouce arme le chien). tour = tour du gun autour du doigt ; roule = couteau roulé dans les doigts ;
-- barillet = le pouce fait rouler le barillet. annulable = s'arrête en douceur si on bouge / appuie.
local GESTES = {
	-- Gestes relevés image par image sur les clips Medal du user (60 i/s) : même rythme et mêmes trajectoires,
	-- avec nos armes et nos bras.
	-- SORTIE DU COUTEAU, refaite le 2026-12-06 COMME LA VIDÉO DU USER (« au pixel près ») : trajectoire relevée
	-- image par image sur son clip (60 i/s, FOV 80) et rejouée telle quelle (PISTE_SORTIE_COUTEAU) :
	--  0,00 s : appui sur la touche, l'autre arme disparaît d'un coup ; la main monte du bas à droite avec le couteau
	--  0,25 s : coup de poignet, le couteau part en l'air en faisant un tour complet dans le plan de l'écran ; il
	--           monte jusqu'en haut de l'écran pendant que la main redescend hors de l'écran
	--  0,80 s : il retombe, la main remonte d'en bas et l'ATTRAPE, puis le cale à sa place de repos (vers 1,2 s)
	--  sons aux mêmes moments que le clip : shing à 0,35 s, petits clics puis « clac » à 0,80 s
	-- Le bras gauche entre par le bas à gauche vers 1,0 s. On peut frapper dès 0,22 s : le couteau revient en main.
	-- 2026-12-09 (« plus rapide, sensation de FPS compétitif ») : la MÊME piste rejouée 1,4x plus vite (vitessePiste,
	-- sons compris) : lancé 0,18 s, rattrapé 0,57 s, calé ~0,85 s. On peut frapper dès 0,16 s. T pendant le vol :
	-- l'inspection part à 0,75 s (inspectApres, en s).
	-- (2026-12-11, le user : « la sortie du couteau j'aime pas trop, trouve autre chose d'unique ») : NOTRE sortie,
	-- « le retournement » : la main monte du bas à droite couteau en PRISE INVERSÉE (lame vers le bas) en le faisant
	-- rouler dans les doigts (shing), marque un temps, puis un coup de poignet sec le RETOURNE en prise normale
	-- (souffle), il claque en main (clac), la main encaisse le poids et se pose. 0,85 s ; on peut frapper dès 0,16 s.
	-- (l'ancienne, le lancer en l'air, reste plus bas sous le nom sortieCouteauVol)
	sortieCouteau = {
		duree = 0.85, bloque = 0.16, coupable = true, brasSuit = true, inspectApres = 0.6,
		brasFin = { 0.55, 0.85 },
		roules = { { debut = 0.04, fin = 0.30, tours = 1 } },
		sons = {
			{ 0.04, "sortieShing" }, { 0.12, "sortieShingQueue" },
			{ 0.32, "coupSwish", 0.8, 1.15 },
			{ 0.43, "sortieClac" }, { 0.45, "sortieTup" }, { 0.58, "sortieClic", 0.9, 1.05 },
		},
		droite = { -- la main seule (le couteau pivote dans la paume : flip)
			{ 0.00, 0.40, -1.20, 0.20, 0.25, 0.10, 0.25, "vif" },    -- caché sous le bas droit
			{ 0.24, 0.12, -0.30, 0.05, 0.12, 0.05, 0.12 },           -- monte en roulant le couteau dans les doigts
			{ 0.36, 0.06, -0.16, 0.02, 0.08, 0.03, 0.10, "vif" },    -- un temps, lame vers le bas
			{ 0.50, -0.04, 0.04, 0.00, -0.06, -0.03, -0.06, "vif" }, -- coup de poignet qui retourne le couteau
			{ 0.64, 0.00, -0.035, 0.02, -0.04, 0.00, 0.03, "tenu" }, -- il claque en main, la main encaisse
			{ 0.82, 0, 0.01, 0, 0.01, 0, -0.01 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		flip = { { 0.00, -1.2 }, { 0.36, -1.2 }, { 0.50, 0.22 }, { 0.62, -0.05 }, { 0.76, 0 } }, -- pointe en haut à gauche -> rabattue
		gauche = { -- le bras gauche entre par le bas à gauche au moment du retournement
			{ 0.00, -0.63, -2.16, 0, 0.25, 0, 0.30 },
			{ 0.40, -0.63, -2.16, 0, 0.25, 0, 0.30, "vif" },
			{ 0.62, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	sortieCouteauVol = {
		duree = 1.56 / 1.4, vitessePiste = 1.4, bloque = 0.16, coupable = true, brasSuit = true, inspectApres = 0.75,
		-- (2026-12-09, le user : « je ne veux plus voir le bras revenir artificiellement à sa position ») : l'avant-bras
		-- quitte la main et rejoint sa place PENDANT que la main rattrape et cale le couteau (rattrapé à 51 %, calé à
		-- 76 %) : un seul mouvement. Avant, il restait lié à la main jusqu'à 84 % puis se recalait seul, la main déjà
		-- immobile (mesuré en jeu : l'avant-bras tournait encore de ~17° pendant les 0,18 dernières secondes).
		brasFin = { 0.50, 0.78 },
		piste = PISTE_SORTIE_COUTEAU,
		-- (moments avancés de 13 ms : mesuré en jeu, un son part une image après son moment)
		sons = { -- { moment (s depuis l'appui), son, volume, hauteur }
			{ 0.321, "sortieShing" }, { 0.407, "sortieShingQueue" },
			{ 0.684, "sortieClic", 1, 1 }, { 0.719, "sortieClic", 0.9, 1.07 }, { 0.739, "sortieClic", 1, 0.96 }, { 0.759, "sortieClic", 1.1, 1.03 },
			{ 0.772, "sortieClac" }, { 0.787, "sortieTup" },
		},
		gauche = { -- le bras gauche monte du bas à gauche (1,0 s -> 1,18 s)
			{ 0.00, -0.63, -2.16, 0, 0.25, 0, 0.30 }, -- (x1,8 depuis que la main gauche est plus loin : même trajet à l'écran)
			{ 0.63, -0.63, -2.16, 0, 0.25, 0, 0.30, "vif" },
			{ 0.76, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION DU COUTEAU (T), refaite le 2026-12-04 (le user la trouvait « très bizarre » : la main faisait un
	-- tour complet sur elle-même, impossible pour un vrai poignet). Gestes de vrai bras :
	--  1. on lève le couteau vers le milieu de l'écran et on le rapproche, lame à plat : on admire un flanc
	--  2. l'avant-bras pivote AUTOUR DE LA LAME (rotLame) : la lame reste pointe en haut à gauche et montre son
	--     autre flanc, on l'admire
	--  3. l'avant-bras revient, et le couteau fait UN tour dans les doigts (roulé autour de la lame) en revenant en main
	-- Léger tremblement de main pendant qu'on admire. Frapper le coupe net ; bouger ne l'arrête pas.
	-- 2026-12-09 (« plus rapide, plus dynamique, plus de personnalité, sans temps mort ») : 2,0 s au lieu de 3,2 s,
	-- mêmes poses (vrai poignet) mais montée sèche en 0,24 s en faisant TOURNER la lame dans les doigts, poses
	-- admirées raccourcies, pivot plus vif, et le tour dans les doigts au retour.
	inspectionCouteau = {
		duree = 2.0, bloque = 0, coupable = true, brasSuit = true, tremble = true,
		roules = { { debut = 0.01, fin = 0.15, tours = 1 }, { debut = 0.80, fin = 0.93, tours = 1 } },
		-- souffles de lame aux deux tours dans les doigts et au pivot, petit clic quand il retombe en main (sons du jeu)
		sons = { { 0.03, "coupSwish", 0.4, 1.45 }, { 0.98, "coupSwish", 0.25, 1.2 }, { 1.60, "coupSwish", 0.35, 1.55 }, { 1.86, "sortieClic", 0.9, 1.05 } },
		rotLame = { { 0.00, 0 }, { 0.38, 0 }, { 0.50, 2.7 }, { 0.66, 2.78 }, { 0.80, 0 } }, -- ~155° : l'autre flanc
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.12, -0.75, 0.42, 0.15, 0.10, 0.35, -0.30, "vif" },    -- lève le couteau devant soi d'un coup, lame qui tourne
			{ 0.37, -0.79, 0.46, 0.18, 0.12, 0.40, -0.36, "tenu" },   -- on l'admire (dérive lente)
			{ 0.50, -0.74, 0.45, 0.16, 0.08, 0.32, -0.30 },           -- l'avant-bras pivote : l'autre flanc
			{ 0.66, -0.77, 0.48, 0.18, 0.10, 0.36, -0.34, "tenu" },   -- on l'admire
			{ 0.80, -0.42, 0.24, 0.05, 0.05, 0.12, -0.10 },           -- l'avant-bras revient en descendant
			{ 0.92, -0.06, 0.03, 0.00, 0.02, 0, -0.02, "vif" },        -- tour dans les doigts, retour en main
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- SORTIE DU SHERIFF, copiée du clip Medal du user (Arène des revolvers, 2026-12-04, 60 i/s) : la main monte du
	-- bas à droite, le gun crosse en l'air / canon vers le bas, il TOURNE AUTOUR DE LA MAIN vers l'avant (tour autour
	-- du doigt), passe couché canon vers la gauche, puis pivote d'un coup en joue. ~0,35 s visibles, comme le clip.
	-- (2026-12-11, le user : « j'aime bien mais il manque un truc, plus naturel ») : le MÊME tour aux mêmes instants
	-- (moments x 0,55/0,70 : la montée et le tour durent toujours 0,34 s, on tire toujours dès 0,4 s), puis 0,15 s de
	-- plus pour le POIDS : le gun tombe dans la paume, le nez pique un peu, la main remonte et se pose. La main gauche
	-- accompagne (elle se replie pendant le tour, revient se placer au calage) et la caméra suit l'épaule (camera).
	sortieSheriff = {
		duree = 0.70, bloque = 0.4, cale = 0.471, chien = 0.55,
		tour = { debut = 0.0, fin = 0.487, tours = 0.55 }, -- crosse en l'air au départ, couché à l'envers canon à gauche, puis en joue
		droite = {
			{ 0.000, 0.55, -1.55, 0.35, 0.30, 0.35, 0.25, "vif" },   -- caché sous le bas droit de l'écran
			{ 0.173, 0.28, -0.48, 0.10, 0.12, 0.70, 0.15 },          -- monte en bas à droite, le gun roule vers l'avant
			{ 0.354, -0.05, -0.14, 0.00, 0.00, 1.15, 0.10 },         -- couché, canon vers la gauche
			{ 0.519, 0.02, -0.02, 0.00, -0.04, 0.05, -0.04, "vif" }, -- pivote en joue
			{ 0.610, 0.01, -0.05, 0.03, -0.08, 0.015, 0.025, "tenu" }, -- le poids : le gun s'enfonce dans la paume, le nez pique
			{ 0.760, 0.00, 0.012, -0.008, 0.022, 0.00, -0.008, "tenu" }, -- la main remonte, dépasse à peine
			{ 0.880, 0, -0.003, 0, -0.005, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
		gauche = { -- la main gauche se replie pendant le tour puis revient se placer quand le gun claque en main
			{ 0.00, -0.10, -0.30, 0.05, -0.12, 0, 0.12 },
			{ 0.30, -0.06, -0.20, 0.03, -0.08, 0, 0.08 },
			{ 0.52, 0.03, 0.03, -0.02, 0.04, 0, -0.03, "tenu" },
			{ 0.75, 0, -0.01, 0, -0.01, 0, 0.01 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		camera = { -- (tangage, lacet, roulis en radians) l'épaule tire la vue vers le gun, puis la vue encaisse le calage
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.17, 0, 0, 0, -0.006, -0.004, -0.012 },
			{ 0.40, 0, 0, 0, 0.004, 0.002, 0.006 },
			{ 0.56, 0, 0, 0, -0.011, 0, 0.002, "vif" },
			{ 0.76, 0, 0, 0, 0.003, 0, -0.002, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- SORTIE DU SHERIFF RGX (skin Mythique) : GRAND geste ample de la main au dégainé (arme totalement ÉTEINTE
	-- pendant toute la montée), puis verrouillage net en main (0.37 s) où les LEDs et le compteur S'ALLUMENT en vague !
	sortieSheriffRGX = {
		duree = 0.72, bloque = 0.38, cale = 0.51, chien = 0.54,
		droite = {
			{ 0.00,  0.96, -1.85,  0.55, -0.95,  0.90,  0.65, "vif" }, -- grand départ bas-droite, poignet cassé vers le bas (éteint)
			{ 0.18,  0.38, -0.78,  0.12, -0.28,  1.18, -0.22 },        -- LARGE balayage de la main vers le centre-gauche (silhouettes sombres)
			{ 0.38, -0.34,  0.24, -0.28,  0.22,  0.62, -0.44, "vif" }, -- grand arc haut-gauche : présente le flanc & le compteur éteint
			{ 0.52, -0.05, -0.06,  0.05, -0.09, -0.08,  0.10, "vif" }, -- PRISE BIEN EN MAIN (verrouillage net -> ALLUMAGE LEDs !)
			{ 0.70,  0.03,  0.025, -0.02, 0.035, 0.025, -0.035 },      -- calage ferme dans la paume pendant la vague lumineuse
			{ 0.88,  0.00,  0.005,  0.00, 0.008, 0.00,   0.00 },
			{ 1.00,  0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION DU SHERIFF RGX (T — moment "flex" Mythique) :
	--  1. Lève et présente le FLANC GAUCHE face caméra (compteur digital kill streak, rouages internes, barillet qui tourne)
	--  2. Pivote en souplesse par-dessus pour admirer le rail, la coque fumée translucide et le FLANC DROIT + vague LED
	--  3. Petit coup sec de verrouillage Overclock, puis retour fluide en main (zéro clipping avec le bras/caméra)
	inspectionSheriffRGX = {
		duree = 4.4,
		barillet = { debut = 0.16, fin = 0.78, tours = 3 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.11, -0.04, 0.22, -0.44, 0.08, 0.88, -0.22 },          -- flanc GAUCHE face caméra : compteur kill streak + rouages + barillet
			{ 0.40, -0.07, 0.25, -0.46, 0.13, 0.86, -0.26, "tenu" },  -- on admire le flanc gauche + turbine Overclock
			{ 0.52, -0.26, 0.30, -0.34, 0.58, 0.32, 0.52 },           -- bascule fluide : coque translucide + 7 bobines cuivre + vague LED
			{ 0.64, -0.40, 0.22, -0.28, 0.22, -0.58, 0.72 },          -- flanc DROIT + aile droite + lueur interne RGX
			{ 0.78, -0.36, 0.24, -0.30, 0.25, -0.52, 0.66, "tenu" },  -- tenue sur le flanc droit
			{ 0.86, -0.10, 0.08, -0.08, 0.08, 0.10, -0.08, "vif" },   -- claquement sec de verrouillage Overclock
			{ 0.96, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION DU SHERIFF « WATER GUN » (T), 3,4 s : on présente le flanc GAUCHE (réservoir d'eau face caméra), on
	-- SECOUE doucement l'arme (deux coups de poignet : l'eau clapote pour de vrai, voir AnimsWaterGun), on bascule
	-- par-dessus sur le flanc DROIT (le pouce arme la pompe : le piston recule, le ressort se tend), puis retour sec
	-- en main. Les sons sont un seul fichier calé sur ces moments (audio/watergun_sons.py, son_inspect). Mêmes poses de base que l'inspection RGX
	-- (déjà réglées : aucun passage dans la caméra ni dans le bras).
	inspectionSheriffEau = {
		duree = 3.4,
		barillet = { debut = 0.1, fin = 0.8, tours = 0 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.11, -0.04, 0.22, -0.44, 0.08, 0.88, -0.22 },          -- flanc GAUCHE face caméra : le réservoir au milieu de l'écran
			{ 0.18, 0.07, 0.25, -0.45, 0.10, 0.86, -0.02, "vif" },    -- coup de poignet : l'eau part d'un côté...
			{ 0.25, -0.16, 0.22, -0.45, 0.10, 0.88, -0.42, "vif" },   -- ...puis de l'autre
			{ 0.32, -0.05, 0.24, -0.46, 0.12, 0.87, -0.24 },
			{ 0.44, -0.07, 0.25, -0.46, 0.13, 0.86, -0.26, "tenu" },  -- on regarde l'eau se calmer
			{ 0.56, -0.26, 0.30, -0.34, 0.58, 0.32, 0.52 },           -- bascule par-dessus
			{ 0.66, -0.40, 0.22, -0.28, 0.22, -0.58, 0.72 },          -- flanc DROIT : coup de pompe du pouce à 0,70 (piston + ressort)
			{ 0.80, -0.36, 0.24, -0.30, 0.25, -0.52, 0.66, "tenu" },
			{ 0.90, -0.10, 0.08, -0.08, 0.08, 0.10, -0.08, "vif" },   -- retour sec en main
			{ 0.97, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION DU SHERIFF (T) : deux poses lentes pour admirer l'arme (de profil, tout le flanc à plat face
	-- à l'écran, canon horizontal vers la gauche, le pouce fait rouler le barillet ; puis le dessus, canon vers le haut à gauche), puis retour.
	inspectionSheriff = {
		duree = 4.4,
		barillet = { debut = 0.14, fin = 0.36, tours = 1 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.10, 0.26, 0.23, -0.59, 0.15, 0.82, -0.35 },           -- de 3/4 : flanc tourné vers l'écran, en biais (canon vers la gauche et vers le fond), gun au milieu de l'écran
			{ 0.42, 0.24, 0.25, -0.60, 0.19, 0.81, -0.39, "tenu" },
			{ 0.52, -0.35, 0.30, -0.30, 0.90, 0.50, 1.10 },          -- le dessus, canon vers le haut à gauche
			{ 0.84, -0.37, 0.33, -0.33, 0.95, 0.56, 1.16, "tenu" },
			{ 0.97, 0, 0, 0, 0, 0, 0 },                               -- retour d'un seul mouvement, sans rebond
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- COUPS DE COUTEAU (clic gauche), refaits le 2026-12-06 COMME LE 2e CLIP DU USER (« au pixel près ») : 2 coups qui
	-- s'enchaînent (1, 2, 1, 2...), main rejouée image par image (PISTE_COUP_1 / 2), bras gauche qui plonge (PISTE_GAUCHE_COUP)
	-- et swish de lame au même instant que dans le clip (SONS.coupSwish ; moments avancés de 13 ms comme la sortie)
	coupClip1 = { duree = 0.78, piste = PISTE_COUP_1, pisteG = PISTE_GAUCHE_COUP_1, sons = { { 0.187, "coupSwish", 1, 1 } } },
	coupClip2 = { duree = 0.78, piste = PISTE_COUP_2, pisteG = PISTE_GAUCHE_COUP_2, fondu = 0.05, sons = { { 0.189, "coupSwish", 1, 1 } } },
	-- FINISHER DU COUTEAU (2026-12-09, le user : « une coupe horizontale, et non verticale », « un mouvement naturel,
	-- précis et satisfaisant ») : le corps de la victime est figé (ReplicatedStorage.FinisherCouteau) et, 0,30 s après
	-- le kill, on fait UNE coupe horizontale EN REVERS, de la gauche vers la droite : le coup qui a tué finit en bas à
	-- gauche, la main remonte à gauche (lame à plat, le fil devant), balaie l'écran à mi-hauteur (la lame passe le
	-- milieu à 0,20 s = le moment où le corps est coupé), accompagne le mouvement à droite, puis revient au repos en
	-- ramenant la lame par l'avant (jamais vers la caméra). Clés = { moment s, x, y, z (décalage de la main, mêmes
	-- unités que les autres coups), direction de la lame en degrés autour de la verticale (0 = vers la gauche comme au
	-- repos, -90 = droit devant, -180 = vers la droite), pente de la lame, repos (1 = orientation de repos, 0 = lame à
	-- plat) }. Tout est relié en courbes douces (Catmull-Rom), échantillonné à 120 i/s et lu comme les pistes des coups
	-- 1 et 2. Pas de son ici : la coupe est dans le son du finisher (sinon on l'entendrait deux fois).
	coupFinisher = (function()
		local D0 = COUTEAU_DIR.Unit
		local E0 = Vector3.new(0.144, -0.8163, 0.5594).Unit -- fil de la lame au repos (2e colonne de COUTEAU_ROT)
		local versRepos = CFrame.fromMatrix(Vector3.zero, D0, E0, D0:Cross(E0)):Inverse()
		-- (2026-12-09, mesuré en jeu sur la 1re version : la main balayait à mi-hauteur de l'écran, au-dessus de la taille
		-- de la victime, et la lame pointait droit devant au milieu (vue de bout, cachée par la main) -> la main passe
		-- plus bas (à hauteur de taille vers 4-8 studs) et la lame reste penchée vers la gauche au milieu (-35° : à -60°,
		-- vue en raccourci, l'avant-bras la cachait encore) : on la voit balayer l'écran, sa pointe derrière la main)
		local CLES = {
			{ 0.00, 0, 0, 0, -3, -0.2, 1 },
			{ 0.10, -2.4, 0.55, -0.3, 12, 0.06, 0 },
			{ 0.15, -1.8, 0.75, -1.0, -5, 0.03, 0 },
			{ 0.20, -0.7, 0.8, -1.7, -35, 0, 0 },
			{ 0.25, 0.4, 0.72, -1.4, -100, -0.02, 0 },
			{ 0.31, 1.0, 0.55, -0.6, -150, -0.05, 0 },
			{ 0.42, 0.9, 0.45, -0.35, -160, -0.08, 0 },
			{ 0.56, 0.6, 0.25, -0.5, -110, -0.12, 0.1 },
			{ 0.68, 0.25, 0.08, -0.25, -45, -0.16, 0.5 },
			{ 0.80, 0, 0, 0, -3, -0.2, 1 },
		}
		local n = #CLES
		local piste = {}
		for i = 0, 96 do
			local tau = i / 120
			local j = 1
			while j < n - 1 and tau > CLES[j + 1][1] do j += 1 end
			local a, b = CLES[j], CLES[j + 1]
			local avant, apres = CLES[math.max(1, j - 1)], CLES[math.min(n, j + 2)]
			local u = math.clamp((tau - a[1]) / (b[1] - a[1]), 0, 1)
			local v = {}
			for k = 2, 7 do
				local p0, p1, p2, p3 = avant[k], a[k], b[k], apres[k]
				v[k] = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u)
			end
			local angle = math.rad(v[5])
			local d = Vector3.new(-math.cos(angle), v[6], math.sin(angle)).Unit
			local e = Vector3.new(-d.Z, -0.15, d.X)
			e = (e - d * e:Dot(d)).Unit
			local aPlat = CFrame.fromMatrix(Vector3.zero, d, e, d:Cross(e)) * versRepos
			local cf = CFrame.new(v[2], v[3], v[4]) * aPlat:Lerp(CFrame.identity, math.clamp(v[7], 0, 1))
			table.insert(piste, { t = tau, arme = cf, main = cf })
		end
		-- (decalY : moments où le décalage en hauteur vers la taille de la victime arrive puis repart, voir S.coupDecalY)
		-- (2026-12-11) entreeBas : si la main est à droite quand la coupe part (kill au coup 2), elle passe sous l'écran
		-- au lieu de le traverser ; brasStable : le bras ne vrille pas (voir le bloc COUP DE COUTEAU et cadreBras)
		return { duree = 0.80, piste = piste, fondu = 0.09, brasFin = { 0.56, 0.76 }, decalY = { 0.04, 0.12, 0.42, 0.70 },
			entreeBas = { seuilX = 1.0, y = -4.2, t1 = 0.045, t2 = 0.075, fin = 0.14 }, brasStable = true }
	end)(),
	attenteCouteauRoule = {
		duree = 1.2, bloque = 0, annulable = true,
		roule = { debut = 0.2, fin = 0.8, tours = 1 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.18, -0.05, 0.08, 0.05, 0.05, -0.2, 0 },
			{ 0.82, -0.05, 0.08, 0.05, 0.05, -0.2, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},

	-- ===================== BUNDLE « HOLLYQUILL » (2026-12-10, le « hérisson de Noël ») =====================
	-- Ses gestes à lui (les autres skins gardent les leurs). Les sons sont des fichiers faits maison calés sur ces
	-- moments (docs/hollyquill/CONTRAT_SONS.md) ; les piquants, les ampoules, la neige : AnimsHollyquill.
	-- vrilleCanon = l'arme ROULE sur elle-même autour de l'axe du canon (comme un hérisson qui se déroule) ;
	-- frisson = l'arme frissonne (on s'ébroue) : { debut, fin (0..1), hz, roulis (rad), x }.
	-- SORTIE DU SHERIFF (0,80 s) : la main monte du bas à droite pendant que le revolver fait un tour complet sur
	-- lui-même autour du canon (le plus vite vers 0,2 s), il se cale d'un coup à 0,34 s (clac + grelots), le pouce
	-- arme le chien à 0,40 s, puis les ampoules s'allument une à une (0,44 -> 0,64 s) et les piquants se hérissent.
	-- On peut tirer dès 0,40 s (comme la sortie des autres skins).
	sortieSheriffHolly = {
		duree = 0.80, bloque = 0.40, cale = 0.425, chien = 0.50,
		vrilleCanon = { debut = 0.0, fin = 0.43, tours = 1 },
		droite = {
			{ 0.00, 0.62, -1.60, 0.40, -0.55, 0.45, 0.10, "vif" },     -- caché sous le bas droit de l'écran, canon vers le bas
			{ 0.20, 0.34, -0.62, 0.16, -0.12, 0.30, 0.05 },           -- monte en roulant sur lui-même
			{ 0.36, 0.06, -0.08, 0.02, 0.05, 0.08, 0.02 },
			{ 0.425, -0.02, 0.03, -0.02, 0.06, -0.02, -0.03, "vif" }, -- se cale d'un coup dans la paume (0,34 s)
			{ 0.55, 0.01, -0.015, 0.00, -0.02, 0.01, 0.01 },
			{ 0.75, 0, 0.004, 0, 0.004, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION DU SHERIFF (T, 3,6 s) : on présente le flanc gauche (0,30 s) et les piquants se hérissent en vague
	-- pendant que les ampoules chantent (0,45 -> 0,95 s) ; le pouce fait tourner le barillet (cliquets de bois, 1,05 ->
	-- 1,65 s) ; on bascule sur le flanc droit (1,85 -> 2,10 s) ; on SECOUE l'arme (2,35 s : la neige tombe, grelots) ;
	-- retour en main en faisant tourner l'arme autour du doigt (2,95 -> 3,25 s), verrou à 3,28 s.
	inspectionSheriffHolly = {
		duree = 3.6,
		barillet = { debut = 0.29, fin = 0.46, tours = 2 },
		tour = { debut = 0.80, fin = 0.905, tours = 1 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.085, -0.10, 0.26, -0.40, 0.12, 0.92, -0.12 },          -- flanc GAUCHE au milieu de l'écran
			{ 0.26, -0.12, 0.27, -0.42, 0.14, 0.90, -0.16, "tenu" },   -- on admire (piquants en vague, ampoules)
			{ 0.30, -0.13, 0.26, -0.43, 0.22, 0.86, -0.02 },           -- on incline : le pouce fait tourner le barillet
			{ 0.46, -0.13, 0.27, -0.44, 0.24, 0.85, -0.04, "tenu" },
			{ 0.545, -0.30, 0.34, -0.32, 0.55, 0.30, 0.60 },           -- bascule par-dessus
			{ 0.585, -0.38, 0.24, -0.30, 0.20, -0.62, 0.70 },          -- flanc DROIT
			{ 0.635, -0.36, 0.25, -0.30, 0.22, -0.58, 0.66 },
			{ 0.65, -0.33, 0.21, -0.30, 0.16, -0.52, 0.82, "vif" },    -- on SECOUE (la neige tombe)
			{ 0.67, -0.39, 0.27, -0.30, 0.26, -0.61, 0.56, "vif" },
			{ 0.70, -0.36, 0.24, -0.30, 0.22, -0.57, 0.68, "tenu" },
			{ 0.80, -0.35, 0.24, -0.30, 0.22, -0.55, 0.66 },
			{ 0.905, -0.02, 0.02, -0.01, 0.03, 0, 0, "vif" },          -- retour en main, l'arme tourne autour du doigt
			{ 0.915, 0, -0.025, 0, -0.04, 0, 0 },                       -- verrou (3,28 s)
			{ 0.96, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « ON S'ÉBROUE » (1,6 s) : on lève un peu l'arme, elle frissonne comme un hérisson mouillé (0,10 -> 0,60 s,
	-- piquants hérissés, grelots), petite secousse : la neige tombe (0,70 s), clic du pouce (1,20 s)
	attenteHollyEbroue = {
		duree = 1.6, bloque = 0, annulable = true,
		frisson = { debut = 0.0625, fin = 0.375, hz = 11, roulis = 0.07, x = 0.012 },
		sons = { { 0.0, "hqAttenteEbroue" } },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.08, -0.03, 0.06, 0.02, 0.10, 0.06, 0.08 },
			{ 0.40, -0.03, 0.07, 0.02, 0.11, 0.06, 0.06, "tenu" },
			{ 0.44, -0.02, 0.03, 0.01, 0.02, 0.03, 0.02, "vif" },
			{ 0.48, -0.03, 0.05, 0.02, 0.07, 0.05, 0.05 },
			{ 0.72, -0.03, 0.05, 0.02, 0.07, 0.05, 0.05, "tenu" },
			{ 0.75, -0.02, 0.04, 0.01, 0.03, 0.03, 0.02 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « BARILLET » (1,4 s) : on incline l'arme, le pouce fait rouler le barillet (cliquets de bois qui
	-- ralentissent, 0,12 -> 0,95 s), il s'arrête net (1,05 s : clic + grelot, étincelle à l'étoile)
	attenteHollyBarillet = {
		duree = 1.4, bloque = 0, annulable = true,
		barillet = { debut = 0.086, fin = 0.68, tours = 2 },
		sons = { { 0.0, "hqAttenteBarillet" } },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.10, -0.06, 0.09, 0.04, 0.10, 0.22, 0.32 },
			{ 0.70, -0.07, 0.10, 0.05, 0.11, 0.24, 0.35, "tenu" },
			{ 0.75, -0.05, 0.07, 0.04, 0.06, 0.18, 0.26, "vif" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- SORTIE DU COUTEAU (0,65 s, plus rapide que celle du couteau de base) : la main monte du bas à droite, la lame sort
	-- (shing glacé 0,12 s), le couteau fait DEUX tours dans les doigts (0,16 -> 0,36 s), il est calé d'un coup (clac +
	-- grelot 0,38 s). On peut frapper dès 0,14 s (couteau de base : 0,16 s) ; T : l'inspection part une fois calé.
	-- (2026-12-11 : remplacée par le lancer en l'air, sortieCouteauHolly juste en dessous ; gardée ici si on y revient)
	sortieCouteauHollyTours = {
		duree = 0.65, bloque = 0.14, coupable = true, brasSuit = true, brasFin = { 0.55, 0.85 }, inspectApres = 0.42,
		cale = 0.585,
		roules = { { debut = 0.246, fin = 0.554, tours = 2 } },
		sons = { { 0.0, "hqkSortie" } },
		droite = {
			{ 0.00, 0.35, -2.05, 1.15, -0.35, 0.30, 0.25, "vif" },
			{ 0.18, 0.12, -0.55, 0.40, -0.10, 0.22, -0.25 },
			{ 0.40, -0.12, 0.20, 0.08, 0.08, 0.14, -0.50 },
			{ 0.585, 0.03, -0.05, 0, -0.03, -0.02, 0.08, "vif" },
			{ 0.76, 0, 0.01, 0, 0.012, 0, -0.01 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		gauche = {
			{ 0.00, -0.63, -2.16, 0, 0.25, 0, 0.30 },
			{ 0.45, -0.63, -2.16, 0, 0.25, 0, 0.30, "vif" },
			{ 0.75, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- SORTIE DU COUTEAU DU BUNDLE (2026-12-11, le user : « fais valdinguer le couteau à la prise en main comme avant avec
	-- le couteau de base, sauf que je veux cette animation pour le couteau du bundle et uniquement ») : le LANCER EN
	-- L'AIR d'avant (même piste relevée sur son clip, même vitesse x1,4 : lancé 0,18 s, rattrapé 0,57 s, calé ~0,85 s ;
	-- on peut frapper dès 0,16 s), avec les sons du bundle (HQK_Sortie découpé : souffle + shing glacé au lancer, tour
	-- en l'air, clac + grelot au rattrapé) ; le grelot se balance tout seul pendant le vol (pendule d'AnimsHollyquill).
	-- Le couteau de base garde « le retournement » (sortieCouteau).
	sortieCouteauHolly = {
		duree = 1.56 / 1.4, vitessePiste = 1.4, bloque = 0.16, coupable = true, brasSuit = true, inspectApres = 0.75,
		brasFin = { 0.50, 0.78 },
		piste = PISTE_SORTIE_COUTEAU,
		sons = { -- { moment sur la piste (s ; x1,4 plus vite en vrai), son, volume, hauteur }
			{ 0.200, "hqkVolShing" }, { 0.340, "hqkVolTour" },
			{ 0.716, "hqkVolRattrape" }, { 0.787, "sortieTup" },
		},
		gauche = { -- le bras gauche monte du bas à gauche pendant que le couteau retombe
			{ 0.00, -0.63, -2.16, 0, 0.25, 0, 0.30 },
			{ 0.63, -0.63, -2.16, 0, 0.25, 0, 0.30, "vif" },
			{ 0.76, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION DU COUTEAU (T, 1,8 s, plus rapide que celle du couteau de base) : on dresse la lame devant soi comme
	-- une bougie (swish 0,02 s) et elle tourne sur elle-même (le givre scintille, 0,30 -> 0,75 s) ; bascule en avant
	-- avec un tour dans les doigts (swish 0,85 s) : on montre le dos hérissé ; retour en fouettant (swish 1,30 s) ;
	-- calé en main (clac + grelot 1,60 s).
	inspectionCouteauHolly = {
		duree = 1.8, bloque = 0, coupable = true, brasSuit = true, tremble = true,
		roules = { { debut = 0.01, fin = 0.11, tours = 1 }, { debut = 0.47, fin = 0.56, tours = 1 }, { debut = 0.72, fin = 0.80, tours = -1 } },
		rotLame = { { 0.00, 0 }, { 0.16, 0 }, { 0.42, math.pi * 2 } },
		sons = { { 0.0, "hqkInspect" } },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.11, -0.62, 0.42, 0.22, 0.10, 0.30, -1.25, "vif" },
			{ 0.42, -0.64, 0.45, 0.24, 0.12, 0.32, -1.30, "tenu" },
			{ 0.52, -0.55, 0.34, 0.18, 0.40, 0.25, -0.55 },
			{ 0.68, -0.60, 0.38, 0.20, 0.45, 0.30, -0.60, "tenu" },
			{ 0.76, -0.40, 0.25, 0.10, 0.15, 0.15, -0.20 },
			{ 0.89, -0.03, 0.02, 0, 0.01, 0, -0.01, "vif" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE DU COUTEAU (1,2 s) : deux tours dans les doigts (0,20 -> 0,80 s), petit coup de poignet : le grelot
	-- se balance et sonne (0,85 s)
	attenteCouteauHolly = {
		duree = 1.2, bloque = 0, annulable = true,
		roules = { { debut = 0.17, fin = 0.67, tours = 2 } },
		sons = { { 0.0, "hqkAttente" } },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.16, -0.06, 0.09, 0.05, 0.05, -0.18, -0.06 },
			{ 0.67, -0.06, 0.09, 0.05, 0.05, -0.18, -0.06, "tenu" },
			{ 0.71, -0.02, 0.13, 0.03, 0.16, -0.10, 0.10, "vif" },
			{ 0.78, -0.04, 0.08, 0.04, 0.04, -0.14, -0.04 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},

	-- ===================== « WYRMFIRE » (2026-12-11, le revolver dragon, MYTHIC) =====================
	-- Ses gestes à lui (couteau de base : rien ici). Rien du Hollyquill (règle du user) : pas de tour sur lui-même, pas de
	-- frisson, pas de barillet roulé au pouce. Le dragon SE DRESSE, FRAPPE, MONTRE SA GUEULE, RESPIRE. Les sons sont des
	-- fichiers faits maison calés sur ces moments (docs/wyrmfire/CONTRAT_SONS.md) ; la mâchoire, la lave, les yeux, la
	-- fumée et le feu : AnimsWyrmfire.
	-- SORTIE DU SHERIFF (0,85 s) : la main monte du bas, canon vers le ciel (le dragon se dresse en inspirant, 0 -> 0,26 s),
	-- il se ramasse un instant puis FRAPPE vers l'avant (0,28 s, sommet 0,30 s : la gueule s'ouvre), il est ramené et calé
	-- en main (0,40 s : la mâchoire claque), le pouce arme le chien (0,48 s), la lave chauffe (0,50 -> 0,80 s).
	-- On peut tirer dès 0,42 s.
	sortieSheriffWyrm = {
		duree = 0.85, bloque = 0.42, cale = 0.47, chien = 0.565,
		droite = {
			{ 0.00, 0.06, -1.45, 0.28, 1.10, 0.22, -0.10, "vif" },    -- caché sous le bas de l'écran, canon vers le ciel
			{ 0.18, 0.03, -0.52, 0.15, 0.95, 0.16, -0.08 },           -- le dragon se dresse en inspirant
			{ 0.30, 0.00, -0.17, 0.13, 0.78, 0.10, -0.05, "tenu" },   -- il se ramasse (en arrière)
			{ 0.36, -0.02, 0.02, -0.17, -0.12, -0.02, 0.02, "vif" },  -- il FRAPPE vers l'avant (0,30 s)
			{ 0.47, 0.01, -0.02, 0.02, 0.04, 0.00, 0.00, "vif" },     -- ramené et calé en main (0,40 s)
			{ 0.58, 0.00, -0.012, 0.005, -0.02, 0, 0, "tenu" },       -- le poids, le pouce arme le chien
			{ 0.78, 0, 0.004, 0, 0.006, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		camera = { -- la vue suit la frappe, puis encaisse le calage
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.30, 0, 0, 0, 0.004, 0, 0 },
			{ 0.37, 0, 0, 0, -0.014, 0, 0.004, "vif" },
			{ 0.48, 0, 0, 0, 0.005, 0, -0.002, "vif" },
			{ 0.70, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION DU SHERIFF (T, 3,40 s) : on lève l'arme, la TÊTE DU DRAGON tournée vers soi (0,30 s), ses yeux s'allument
	-- (0,40 s), la gueule s'ouvre lentement (0,55 -> 0,80 s) et il expire fumée et flammes (0,70 -> 1,30 s), puis CLAC
	-- (1,40 s) ; on le fait pivoter pour montrer son flanc droit sur toute sa longueur (1,60 -> 1,85 s), son cœur de lave
	-- bat deux fois (2,00 et 2,35 s) ; coup de poignet vers le bas (2,70 -> 2,85 s : gerbe d'étincelles), calé en main
	-- (3,05 s). Le barillet ne tourne pas (tours = 0).
	inspectionSheriffWyrm = {
		duree = 3.4,
		barillet = { debut = 0, fin = 1, tours = 0 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.088, 0.14, 0.20, -0.42, 0.10, 1.75, 0.05 },             -- la tête du dragon face à soi (0,30 s)
			{ 0.24, 0.15, 0.21, -0.43, 0.14, 1.78, 0.04, "tenu" },      -- la gueule s'ouvre, il expire
			{ 0.40, 0.15, 0.22, -0.44, 0.18, 1.80, 0.00, "tenu" },
			{ 0.415, 0.15, 0.20, -0.43, 0.09, 1.78, 0.02, "vif" },      -- CLAC (1,40 s) : la tête tressaille
			{ 0.47, 0.15, 0.21, -0.43, 0.12, 1.76, 0.03, "tenu" },
			{ 0.545, -0.32, 0.22, -0.32, 0.10, -1.05, 0.20 },           -- pivot : le flanc droit sur toute sa longueur (1,85 s)
			{ 0.588, -0.32, 0.225, -0.32, 0.11, -1.04, 0.20, "tenu" },  -- 1er battement de cœur (2,00 s)
			{ 0.60, -0.32, 0.236, -0.32, 0.12, -1.04, 0.20, "vif" },
			{ 0.64, -0.32, 0.225, -0.32, 0.11, -1.05, 0.20 },
			{ 0.691, -0.32, 0.226, -0.32, 0.11, -1.05, 0.20, "tenu" },  -- 2e battement (2,35 s)
			{ 0.703, -0.32, 0.242, -0.32, 0.13, -1.05, 0.21, "vif" },
			{ 0.75, -0.30, 0.225, -0.32, 0.11, -1.02, 0.20 },
			{ 0.79, -0.22, 0.24, -0.32, 0.28, -0.72, 0.15 },            -- on lève le poignet...
			{ 0.825, -0.10, 0.03, -0.25, -0.45, -0.35, 0.05, "vif" },   -- ...coup sec vers le bas (2,80 s : étincelles)
			{ 0.897, 0, -0.01, 0.01, 0.02, 0, 0, "vif" },               -- calé en main (3,05 s)
			{ 0.95, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LE DRAGON FUME » (1,6 s) : il lève un peu la tête en inspirant (0,10 -> 0,60 s), puis la baisse et souffle
	-- de la fumée par les naseaux (0,70 -> 1,30 s), petit grognement (1,40 s)
	attenteWyrmFume = {
		duree = 1.6, bloque = 0, annulable = true,
		sons = { { 0.0, "wfAttenteFume" } },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.36, -0.02, 0.05, 0.03, 0.12, 0.10, 0.04 },
			{ 0.44, -0.02, 0.05, 0.03, 0.12, 0.10, 0.04, "tenu" },
			{ 0.80, -0.01, 0.02, 0.00, -0.04, 0.06, 0.02 },
			{ 0.88, -0.01, 0.02, 0.00, -0.04, 0.06, 0.02, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « CROCS » (1,2 s) : le dragon se ramasse et CLAQUE des mâchoires deux fois en mordant l'air (0,25 et
	-- 0,55 s), puis gronde (0,60 -> 1,00 s)
	attenteWyrmCroc = {
		duree = 1.2, bloque = 0, annulable = true,
		sons = { { 0.0, "wfAttenteCroc" } },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.15, 0.00, 0.03, 0.04, 0.10, 0.04, 0.00 },
			{ 0.21, 0.00, 0.00, -0.05, -0.06, 0.02, 0.00, "vif" },
			{ 0.33, 0.00, 0.035, 0.04, 0.12, -0.04, 0.00 },
			{ 0.46, 0.00, -0.005, -0.06, -0.08, 0.00, 0.00, "vif" },
			{ 0.60, 0.00, 0.01, 0.00, 0.02, 0.00, 0.00, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- =======================================================================
	-- TIER 3 RARE (2026-12-15 : Valkyrie, Tempest, Phantom, Inferno, Chronos, Ronin, Pulse, Eclipse)
	-- =======================================================================
	-- SORTIE CINÉTIQUE (0,68 s) : demi-tour nerveux, les ailes & la glissière se déploient en montée puis claquent en main
	sortieSheriffRare = {
		duree = 0.68, bloque = 0.36, cale = 0.48, chien = 0.54,
		tour = { debut = 0.0, fin = 0.44, tours = 0.50 },
		droite = {
			{ 0.000, 0.52, -1.48, 0.32, 0.25, 0.40, 0.22, "vif" },
			{ 0.180, 0.22, -0.42, 0.06, 0.08, 0.85, -0.05 },
			{ 0.360, -0.10, -0.04, -0.06, 0.06, 0.92, -0.16 },
			{ 0.500, 0.01, -0.03, 0.01, -0.06, 0.04, 0.03, "vif" },
			{ 0.640, 0.00, 0.014, -0.01, 0.026, -0.01, -0.015, "tenu" },
			{ 0.840, 0, -0.004, 0, -0.006, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.22, 0, 0, 0, -0.005, -0.003, -0.010 },
			{ 0.52, 0, 0, 0, -0.010, 0, 0.004, "vif" },
			{ 0.76, 0, 0, 0, 0.003, 0, -0.002, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION CINÉTIQUE (T — 4,0 s) : présente le flanc gauche + ailes ouvertes & 2 tours de barillet, bascule
	-- par-dessus (glissière reculée révélant le noyau lumineux), flanc droit, puis claquement sec de verrouillage !
	inspectionSheriffRare = {
		duree = 4.0,
		barillet = { debut = 0.14, fin = 0.72, tours = 2 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.11, 0.08, 0.22, -0.48, 0.12, 0.86, -0.26 },
			{ 0.36, 0.05, 0.25, -0.50, 0.16, 0.84, -0.30, "tenu" },
			{ 0.50, -0.26, 0.30, -0.34, 0.68, 0.38, 0.72 },
			{ 0.66, -0.38, 0.23, -0.30, 0.24, -0.56, 0.68 },
			{ 0.75, -0.35, 0.24, -0.31, 0.26, -0.52, 0.64, "tenu" },
			{ 0.82, -0.06, 0.05, -0.06, -0.05, 0.08, -0.06, "vif" },
			{ 0.94, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE CINÉTIQUE (2,2 s) : légère inclinaison du poignet pendant que les volets & la glissière ventilent deux fois
	attenteRare = {
		duree = 2.2, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.22, 0.02, 0.04, -0.08, 0.08, 0.28, -0.14 },
			{ 0.50, 0.00, 0.05, -0.10, 0.11, 0.30, -0.18, "tenu" },
			{ 0.76, -0.03, 0.04, -0.06, 0.06, -0.12, 0.10 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- =======================================================================
	-- TIER 4 EPIC (2026-12-15 : Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova, Frostwyrm)
	-- =======================================================================
	-- SORTIE ÉPIQUE (0,74 s) : spin complet 360° + allumage en vague 5 temps + claquement ailes & spin-up du noyau
	sortieSheriffEpic = {
		duree = 0.74, bloque = 0.36, cale = 0.50, chien = 0.56,
		tour = { debut = 0.0, fin = 0.46, tours = 1.00 },
		droite = {
			{ 0.000, 0.54, -1.52, 0.34, 0.28, 0.42, 0.24, "vif" },
			{ 0.180, 0.20, -0.36, 0.04, 0.10, 0.90, -0.08 },
			{ 0.380, -0.12, 0.02, -0.08, 0.10, 0.96, -0.20 },
			{ 0.520, 0.01, -0.035, 0.01, -0.07, 0.05, 0.04, "vif" },
			{ 0.660, 0.00, 0.018, -0.01, 0.030, -0.01, -0.018, "tenu" },
			{ 0.850, 0, -0.005, 0, -0.007, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.22, 0, 0, 0, -0.006, -0.004, -0.013 },
			{ 0.52, 0, 0, 0, -0.013, 0, 0.005, "vif" },
			{ 0.78, 0, 0, 0, 0.004, 0, -0.002, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION OVERDRIVE (T — 4,3 s) : flanc gauche + plongée dorsale face caméra sur le noyau gyroscopique en
	-- lévitation/double-rotation entre les rails fendus + ailes 44° + 3 tours de barillet + verrouillage sec !
	inspectionSheriffEpic = {
		duree = 4.3,
		barillet = { debut = 0.12, fin = 0.74, tours = 3 },
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.10, 0.09, 0.24, -0.50, 0.14, 0.90, -0.28 },
			{ 0.30, 0.06, 0.27, -0.52, 0.18, 0.88, -0.32, "tenu" },
			{ 0.44, -0.22, 0.36, -0.36, 0.82, 0.26, 0.68 },
			{ 0.56, -0.24, 0.38, -0.34, 0.88, 0.18, 0.74, "tenu" },
			{ 0.68, -0.40, 0.24, -0.30, 0.24, -0.60, 0.70 },
			{ 0.76, -0.36, 0.25, -0.31, 0.26, -0.54, 0.66, "tenu" },
			{ 0.83, -0.06, 0.05, -0.06, -0.06, 0.09, -0.07, "vif" },
			{ 0.94, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE ÉPIQUE (2,5 s) : inclinaison double-face + purge réacteur et double battement d'ailes
	attenteEpic = {
		duree = 2.5, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.20, 0.03, 0.06, -0.10, 0.14, 0.34, -0.18 },
			{ 0.48, -0.02, 0.08, -0.12, 0.22, 0.24, 0.14, "tenu" },
			{ 0.76, -0.04, 0.05, -0.07, 0.08, -0.16, 0.12 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
}
-- (2026-12-15) Fusion des 30 gestes Épiques v2 (10 sorties, 10 inspections, 10 attentes) exportés par AnimsEpic
-- dans GESTES, sans aucun local supplémentaire au niveau du script (limite des 200 registres Luau).
do
	local gEpic = animsSkins and animsSkins.epic and animsSkins.epic.GESTES
	if type(gEpic) == "table" then
		for nomG, defG in pairs(gEpic) do
			GESTES[nomG] = defG
		end
	end
	local gReq = animsSkins and animsSkins.requiem and animsSkins.requiem.GESTES
	if type(gReq) == "table" then
		for nomG, defG in pairs(gReq) do
			GESTES[nomG] = defG
		end
	end
end
-- (2026-12-22) gestes des skins premium (sortie, inspection, attentes)
do
	local premium = animsSkins and animsSkins.premium
	for nomG, defG in pairs(premium and premium.gestes() or {}) do GESTES[nomG] = defG end
end
-- les 4 coups de couteau joués à la suite au clic gauche (S.numCoup : 1 = A, 2 = B, 3 = C, 4 = D)
local COUPS_COUTEAU = { GESTES.coupClip1, GESTES.coupClip2, GESTES.coupFinisher } -- (3 = la coupe du finisher)
S.couteaux.preparer(GESTES, COUPS_COUTEAU) -- (2026-12-31) + les gestes des couteaux à eux, aux temps du Classic

-- LAME FANTÔME (2026-12-31, mission COUTEAUX) : un couteau à lui ne doit toucher ni plus ni moins que le Classic, or le
-- touché suit la lame à l'écran (ArenaCouteauTouche). Pour ces couteaux on calcule donc, à chaque image, où serait la lame
-- du CLASSIC : mêmes gestes, mêmes instants, mêmes fondus, même main (marche, saut, mur...). C'est la copie du calcul de
-- la boucle de rendu pour les gestes du Classic (sortie, inspection, roulé, coups 1 et 2, coupe) : si on change l'un, on
-- change l'autre. Preuve : attribut TestFantome = true sur workspace, avec le Classic en main -> l'écart maximal entre la
-- vraie lame et la lame fantôme s'écrit dans les attributs FantomeEcart (studs) et FantomeAngle (degrés) : 0 attendu.
do
	local AXE = COUTEAU_DIR.Unit
	local RIEN = CFrame.new()
	local function souple(x) return x * x * (3 - 2 * x) end
	local function part(p, a, b) return math.clamp((p - a) / (b - a), 0, 1) end
	local boite
	local function boiteClassic()
		if not boite then
			local m = S.couleurs.modele("Knife", S.couteaux.CLASSIC)
			local h, l = m and m:FindFirstChild("Handle"), m and m:FindFirstChild("Teinte_Lame")
			if h and l then -- (mêmes place et longueur que dans construireVue)
				boite = { o = COUTEAU_ROT * h.CFrame:ToObjectSpace(l.CFrame), demi = l.Size.Z * ECHELLE_VUE * 1.012 / 2 }
			end
		end
		return boite
	end
	S.fantome = function(vue, t, camCF, RsansPiste, rueKill, special, impA)
		local b = boiteClassic()
		if not b then return end
		local f = vue.fantome
		if not f then
			f = { piste = RIEN }
			vue.fantome = f
		end
		-- 1. le geste en cours (sortie, inspection, attente) : son équivalent du Classic
		local piste, tourA, flip = RIEN, nil, 0
		local g = S.geste
		local def = g and GESTES[g.def.equivalent or g.nom]
		if def and def.droite then
			local pG = (t - g.debut) / def.duree
			local fige = workspace:GetAttribute("GesteFige")
			if type(fige) == "number" then pG = math.clamp(fige, 0, 0.999) end
			local poids = g.annuleA and 1 - math.clamp((t - g.annuleA) / 0.15, 0, 1) or 1
			if pG < 1 and poids > 0 then
				pG = math.max(pG, 0)
				piste = RIEN:Lerp(poseCles(def.droite, pG), poids)
				if def.rotLame then piste = piste * CFrame.fromAxisAngle(AXE, valeurCles(def.rotLame, pG) * poids) end
				if def.tremble then
					local e = math.sin(math.clamp(pG, 0, 1) * math.pi) * poids
					piste = piste * CFrame.Angles(math.sin(t * 7.3) * 0.012 * e, math.sin(t * 5.1) * 0.014 * e, math.sin(t * 6.2) * 0.01 * e)
				end
				for _, r in ipairs(def.roules or (def.roule and { def.roule }) or {}) do
					if pG > r.debut and pG < r.fin then
						local u = (pG - r.debut) / (r.fin - r.debut)
						tourA = CFrame.fromAxisAngle(AXE, math.pi * 2 * r.tours * (u * u * (3 - 2 * u)) * poids)
					end
				end
				if def.flip then flip = valeurCles(def.flip, pG) * poids end
			end
		end
		-- inspection relancée en plein milieu : fondu depuis la pose d'avant (bloc « INSPECTION RELANCÉE »)
		local r = S.inspectFondu
		if r ~= f.fonduRef then
			f.fonduRef = r
			f.fonduPiste, f.fonduTour = f.piste, f.tour
		end
		if r then
			local a = souple(math.clamp((t - r.debut) / 0.08, 0, 1))
			piste = f.fonduPiste:Lerp(piste, a)
			if f.fonduTour or tourA then tourA = (f.fonduTour or RIEN):Lerp(tourA or RIEN, a) end
		end
		f.piste, f.tour = piste, tourA
		-- 2. le coup (bloc « COUP DE COUTEAU »)
		local coup = RIEN
		if S.coupDebut then
			local tc = t - S.coupDebut
			if S.coupGel and t < S.coupGel.debut + 0.04 then tc = S.coupGel.debut - S.coupDebut end
			local fige = workspace:GetAttribute("CoupFige")
			if type(fige) == "number" then tc = fige end
			if f.coupRef ~= S.coupSons then -- (une table neuve à chaque coup)
				f.coupRef = S.coupSons
				f.depart = f.actuel
			end
			local d = COUPS_COUTEAU[S.numCoup or 1] or COUPS_COUTEAU[1]
			coup = (lirePiste(d.piste, tc))
			if d.decalY and S.coupDecalY then
				local k = d.decalY
				coup = CFrame.new(0, S.coupDecalY * souple(part(tc, k[1], k[2])) * (1 - souple(part(tc, k[3], k[4]))), 0) * coup
			end
			local dep = f.depart
			if dep then
				local eb = d.entreeBas
				local dessous = eb and dep.X > eb.seuilX
				local a = math.clamp(tc / (dessous and eb.fin or d.fondu or 0.1), 0, 1)
				if a >= 1 then
					f.depart = nil
				elseif dessous then
					local rejoint = (lirePiste(d.piste, eb.fin))
					local sousDroite = CFrame.new(dep.X, eb.y, dep.Z) * dep.Rotation
					local sousGauche = CFrame.new(rejoint.X, eb.y, rejoint.Z) * rejoint.Rotation
					if tc < eb.t1 then
						coup = dep:Lerp(sousDroite, souple(tc / eb.t1))
					elseif tc < eb.t2 then
						coup = sousDroite:Lerp(sousGauche, souple((tc - eb.t1) / (eb.t2 - eb.t1)))
					else
						coup = sousGauche:Lerp(coup, souple((tc - eb.t2) / (eb.fin - eb.t2)))
					end
				else
					coup = dep:Lerp(coup, a)
				end
			end
			f.actuel = coup
		else
			f.actuel, f.depart = nil, nil
		end
		-- 3. la lame, au même endroit de la vue
		local W = RsansPiste * piste * rueKill * special * coup * impA
		if tourA then W = W * tourA end
		if flip ~= 0 then W = W * CFrame.fromAxisAngle(W:VectorToObjectSpace(Vector3.zAxis), flip) end
		local rel = W * b.o
		vue.lameFantome = { cf = camCF * CFrame.new(rel.Position * ECHELLE_VUE) * rel.Rotation, demi = b.demi }
	end
	-- (test) écart entre la lame affichée et la lame fantôme, depuis que TestFantome est allumé
	S.testFantome = function(vue)
		local lame = vue.modele:FindFirstChild("Teinte_Lame")
		if not (lame and vue.lameFantome) or vue.vol then return end
		local o = vue.lameFantome.cf:ToObjectSpace(lame.CFrame)
		local _, angle = o:ToAxisAngle()
		workspace:SetAttribute("FantomeEcart", math.max(workspace:GetAttribute("FantomeEcart") or 0, o.Position.Magnitude))
		workspace:SetAttribute("FantomeAngle", math.max(workspace:GetAttribute("FantomeAngle") or 0, math.deg(math.abs(angle))))
		workspace:SetAttribute("FantomeImages", (workspace:GetAttribute("FantomeImages") or 0) + 1)
	end
end

jouerGeste = function(nom, debut)
	local def = GESTES[nom]
	if not def then return end
	debut = debut or os.clock()
	S.geste = { nom = nom, def = def, debut = debut, faits = {}, bloqueJusqua = debut + (def.bloque or 0) }
end

-- RESSORTS (poids) : un décalage (position + rotation) qui revient à zéro en oscillant un peu.
-- Pas fixes de 1/120 s pour rester stable même quand l'image rame.
local function majRessort(r, raideur, amorti, dt)
	local n = math.max(1, math.ceil(dt * 120))
	local h = dt / n
	for _ = 1, n do
		r.v += (-r.p * raideur - r.v * amorti) * h
		r.p += r.v * h
		r.w += (-r.a * raideur - r.w * amorti) * h
		r.a += r.w * h
	end
	return CFrame.new(r.p) * CFrame.Angles(r.a.X, r.a.Y, r.a.Z)
end
-- position d'une pièce de bras : la main suit son repère F (position + torsion du poignet), mais l'avant-bras
-- vise toujours le coude fixe (hors écran) -> il ne peut jamais passer devant la caméra
-- poidsCoup (facultatif, 0..1) : pendant un coup de couteau le coude n'est plus fixe, il suit la main et
-- l'avant-bras part en diagonale raide vers le bas à droite (DIR_BRAS_COUP), comme dans KILLSTREAK
-- poidsRigide (facultatif, 0..1) : à 1, tout le bras (poing compris) tourne AVEC l'arme, comme s'il la tenait
-- vraiment (le coude suit l'orientation de la main) ; sert pendant l'inspection du Sheriff
-- hautStable (facultatif, 0..1) : le bras ne vrille plus avec le poignet (coupe du finisher du couteau, voir plus bas)
local function cadreBras(F, piece, poidsCoup, poidsRigide, hautStable)
	local b = piece.bras
	if not b then return F * piece.o end
	local main = F * b.grip
	local coude = b.coude
	if poidsCoup and poidsCoup > 0 then
		local d = ((S.epaule or EPAULE_COUP) - main).Unit -- (2027-01-02) S.epaule : l'épaule à lui d'un coup (ANDROMEDA)
		if POIGNET_COUP > 0 then
			d = (d * (1 - POIGNET_COUP) + ((F.Rotation * b.refRot:Inverse()) * b.versCoude).Unit * POIGNET_COUP).Unit
		end
		-- sur le clip, l'avant-bras descend TOUJOURS d'au moins ~35° sous l'horizontale à l'écran (mesuré : 31° à 95°) ;
		-- quand la main part loin à gauche, l'épaule fixe donnerait un bras presque à plat qui traverse l'écran :
		-- on le redresse vers le bas (dichotomie continue, pas de saut d'une image à l'autre)
		if main.Z < -0.2 then
			local function angleEcran(v)
				local a, c = main, main + v * 0.05
				local ax, ay = a.X / -a.Z, a.Y / -a.Z
				local cx, cy = c.X / -c.Z, c.Y / -c.Z
				return math.deg(math.atan2(-(cy - ay), cx - ax))
			end
			if angleEcran(d) < ANGLE_MIN_BRAS_COUP then
				local bas = Vector3.new(0.25, -1, 0.35).Unit
				local lo, hi = 0, 1
				for _ = 1, 14 do
					local m = (lo + hi) / 2
					if angleEcran(d:Lerp(bas, m).Unit) < ANGLE_MIN_BRAS_COUP then lo = m else hi = m end
				end
				d = d:Lerp(bas, hi).Unit
			end
		end
		coude = coude:Lerp(main + d * 3.5, poidsCoup)
	end
	if poidsRigide and poidsRigide > 0 then
		local tourne = F.Rotation * b.refRot:Inverse() -- rotation de la main depuis le repos
		local v = tourne * b.versCoude
		local n = v.Magnitude
		-- un bras DROIT arrive toujours du bas à droite : on empêche l'avant-bras de passer à gauche ou au-dessus
		v = Vector3.new(math.max(v.X, 1.2 * n), math.min(v.Y, -0.3 * n), v.Z).Unit * n
		-- le bout du bras ne doit jamais se voir (on dirait un bras coupé) : tant qu'il est dans l'écran,
		-- on incline l'avant-bras vers le bas (et un peu vers la caméra) pour qu'il sorte par le bas
		local L = b.longueur or n
		local tv = math.tan(math.rad(camera.FieldOfView) / 2)
		local vp = camera.ViewportSize
		local th = tv * vp.X / math.max(vp.Y, 1)
		local function dedans(d)
			local bout = main + d * L
			return bout.Z < -0.05 and math.abs(bout.X) < -bout.Z * th * 1.05 and math.abs(bout.Y) < -bout.Z * tv * 1.05
		end
		-- calcul CONTINU (dichotomie) de la plus petite inclinaison vers le bas à droite qui sort le bout de l'écran :
		-- avant, on inclinait par paliers fixes et le bras sautait d'un palier à l'autre quand la main bougeait
		local u = v.Unit
		if dedans(u) then
			local sortie = Vector3.new(0.6, -0.7, 0.4).Unit
			local lo, hi = 0, 1
			for _ = 1, 16 do
				local m = (lo + hi) / 2
				if dedans(u:Lerp(sortie, m).Unit) then lo = m else hi = m end
			end
			u = u:Lerp(sortie, hi).Unit
		end
		v = u * n
		-- lissage dans le temps (toutes les pièces du bras d'une même image reçoivent la même direction)
		local maintenant = os.clock()
		if b.dirLisse and maintenant - b.tLisse < 0.2 then
			v = b.dirLisse:Lerp(v, 1 - math.exp(-(maintenant - b.tLisse) * 20))
		end
		b.dirLisse, b.tLisse = v, maintenant
		coude = coude:Lerp(main + v, poidsRigide)
	end
	local dir = coude - main
	if dir.Magnitude < 0.3 then return F * piece.o end
	dir = dir.Unit
	local haut = (F.Rotation * b.refRot:Inverse()) * Vector3.yAxis
	-- (2026-12-11) hautStable : pendant la coupe du finisher (lame à plat), le haut de la main est presque dans l'axe
	-- de l'avant-bras, et le bras tournait sur lui-même de 60 à 75° d'une image à l'autre (bug vu par le user au 2e coup
	-- de couteau, celui qui tue). On prend le haut du bras AU REPOS, juste incliné vers sa direction actuelle (rotation
	-- la plus courte, sans torsion) : il ne peut jamais être dans l'axe du bras, et au repos c'est le même.
	if hautStable and hautStable > 0 then
		local d0 = b.versCoude.Unit
		local axe = d0:Cross(dir)
		local s = axe.Magnitude
		local hs = Vector3.yAxis
		if s > 1e-4 then hs = CFrame.fromAxisAngle(axe / s, math.atan2(s, d0:Dot(dir))) * Vector3.yAxis end
		haut = haut:Lerp(hs, hautStable)
		haut = haut.Magnitude > 1e-3 and haut.Unit or hs
	end
	if math.abs(dir:Dot(haut)) > 0.95 then haut = Vector3.yAxis end
	return CFrame.lookAt(main, main - dir, haut) * piece.loc
end
-- un choc (vitesse ajoutée), divisé par la masse : une arme lourde bouge moins mais plus longtemps
local function impulsion(r, lineaire, angulaire, masse)
	r.v += lineaire / masse
	r.w += angulaire / masse
end

-- AIDE À LA VISÉE (2026-12-19 ; refaite le 2026-12-22 d'après les clips d'Arène du user ; réglages : CFG.AIDE_VISEE en haut)
-- Au doigt et à la manette (UserInputService.PreferredInput ; clavier / souris = coupée), selon le réglage « Aim assist »
-- du joueur, Sheriff en main, en match, et SEULEMENT pendant que le joueur dirige la caméra : doigt posé sur la zone
-- caméra ou sur FIRE (même immobile, comme dans Arène), ou stick droit poussé. Joystick seul = la caméra ne bouge jamais.
--  * FREIN      : réticule sur l'ennemi -> le geste du joueur tourne la caméra un peu moins vite ;
--  * SUIVI      : l'ennemi court -> la caméra le suit en partie ; nous nous décalons -> elle rattrape une part (SOI) ;
--  * RECENTRAGE : la caméra revient en douceur vers son cou ; si le doigt s'éloigne de lui, elle lâche (LACHE).
-- Jamais : à travers un mur, sur un ennemi protégé (bouclier d'apparition), mort ou déjà tué par notre coup (kill prédit),
-- ni trop loin. La balle, la hitbox (testerTir) et le serveur ne changent pas : le tir part toujours dans l'axe du réticule.
-- (Fonctions rangées dans S.aideVisee : pas de local de plus au niveau du script, limite des registres Luau.)
do
	local A = CFG.AIDE_VISEE
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	pcall(function() params.CollisionGroup = "ArenaRayonTir" end)
	-- ce que le joueur utilise : S.entree = "doigt", "manette" ou "souris". Relu à CHAQUE image (S.majEntree, appelée avant la
	-- rotation) : suivi par un signal, un raté au chargement coupait l'aide toute la partie, sans rien afficher.
	-- Un doigt vraiment posé compte toujours comme un doigt.
	S.entree = TACTILE and "doigt" or "souris"
	function S.majEntree()
		if S.toucheCamera or (TACTILE and S.tirMobile) then
			S.entree = "doigt"
			return
		end
		local ok, v = pcall(function() return UserInputService.PreferredInput end)
		if not ok then return end
		S.entree = (v == Enum.PreferredInput.Touch and "doigt") or (v == Enum.PreferredInput.Gamepad and "manette") or "souris"
	end
	S.majEntree()

	-- état (lisible depuis Studio pour les mesures : S.aideEtat)
	local E = { cible = nil, c = nil, pPrec = nil, oeilPrec = nil, vYaw = 0, vPitch = 0, course = 0, gain = 0, gainF = 0,
		dYaw = 0, dPitch = 0, vSoi = 0, lache = 0, yawAvant = 0, appel = 0, liste = {}, listeT = 0, cartes = nil, tourne = 0 }
	S.aideEtat = E

	-- yaw / pitch d'une direction (mêmes conventions que S.yaw / S.pitch)
	local function angles(v)
		local u = v.Unit
		return math.atan2(-u.X, -u.Z), math.asin(math.clamp(u.Y, -1, 1))
	end
	local function ecartAngle(a) return (a + math.pi) % (2 * math.pi) - math.pi end
	local function vu(oeil, p)
		local v = p - oeil
		local r = workspace:Raycast(oeil, v, params)
		return r == nil or r.Distance >= v.Magnitude - 0.3
	end
	-- le corps d'un ennemi : le bassin (point fixe qui sert à mesurer son déplacement) et la tête
	local function corpsDe(modele)
		local bas = modele:FindFirstChild("LowerTorso") or modele:FindFirstChild("Torso")
		if not (bas and bas:IsA("BasePart")) or bas.LocalTransparencyModifier >= 1 then return nil end
		local tete = modele:FindFirstChild("Head")
		return bas, (tete and tete:IsA("BasePart")) and tete.Position or bas.Position
	end
	-- écart du réticule affiché -> point le plus proche sur la ligne bas -> haut, vu depuis l'œil (radians) :
	-- x = côté, y = haut, sa longueur et cos(pitch)
	local function ecart(bas, haut, oeil)
		local yaw, pitch = S.yaw + E.dYaw, S.pitch + E.dPitch
		local cosP = math.cos(pitch)
		local y1, p1 = angles(bas - oeil)
		local y2, p2 = angles(haut - oeil)
		local ax, ay = ecartAngle(y1 - yaw) * cosP, p1 - pitch
		local dx, dy = ecartAngle(y2 - y1) * cosP, p2 - p1
		local l2 = dx * dx + dy * dy
		local t = l2 > 1e-9 and math.clamp(-(ax * dx + ay * dy) / l2, 0, 1) or 0
		local ex, ey = ax + dx * t, ay + dy * t
		return ex, ey, math.sqrt(ex * ex + ey * ey), cosP
	end
	-- la force choisie par le joueur (nil = aide coupée ; manette = normale au plus ; valeur inconnue = forte au doigt)
	local function niveau()
		if REG.aideVisee == "off" then return nil end
		if S.entree == "manette" then return A.NIVEAUX.normal end
		return A.NIVEAUX[REG.aideVisee] or A.NIVEAUX.fort
	end
	local function active(fige)
		return S.enArene and not S.vitrine and not S.mort and not S.uiOuverte
			and not fige and S.outil ~= nil and S.outil.Name == "Sheriff" and not S.rechargeDebut
	end
	-- (2026-12-23) les réglages du moment : ceux du niveau en visée, renforcés à la hanche (A.HANCHE), en douceur entre les deux
	local reglages = {}
	local function selonVisee(N)
		local h = 1 - math.clamp(S.adsAlpha or 0, 0, 1)
		for cle, k in pairs(A.HANCHE) do reglages[cle] = (N[cle] or A[cle] or 1) * (1 + (k - 1) * h) end
		return reglages
	end
	-- le joueur dirige-t-il la caméra en ce moment ? (doigt sur la zone caméra ou sur FIRE ; jamais celui du joystick)
	local function dirige()
		if S.entree == "doigt" then
			for _, t in ipairs({ S.toucheCamera or false, S.tirMobile or false }) do
				if t and (t.UserInputState == Enum.UserInputState.Begin or t.UserInputState == Enum.UserInputState.Change) then return true end
			end
			return false
		end
		return S.entree == "manette" and S.stickCamera ~= nil and S.stickCamera.Magnitude > 0
	end
	-- 1 = il dirige la caméra ; juste après son geste, retombe à 0 en A.SILLAGE s, et seulement si elle tenait déjà un ennemi
	local function tenue()
		if dirige() then
			E.leveA = nil
			return 1
		end
		if not E.cible then return 0 end
		if not E.leveA then
			if (E.err or 1) > math.rad(A.SILLAGE_PRES) then return 0 end
			E.leveA = os.clock()
		end
		return math.clamp(2 * (1 - (os.clock() - E.leveA) / A.SILLAGE), 0, 1)
	end
	local function forceDistance(dist)
		if dist <= A.PLEINE then return 1 end
		return 1 - (1 - A.FORCE_LOIN) * math.clamp((dist - A.PLEINE) / math.max(1, A.PORTEE - A.PLEINE), 0, 1)
	end
	-- l'ennemi visé : le plus près du réticule dans le cône ; l'ancien est gardé un peu plus loin (A.GARDE) et passe
	-- devant un nouveau à écart presque égal
	local function choisir(oeil)
		local cartes = workspace:FindFirstChild("ArenaCartes")
		if not cartes then return nil end -- (pas de carte = murs inconnus : rien)
		if E.cartes ~= cartes then
			E.cartes = cartes
			params.FilterDescendantsInstances = { cartes }
		end
		if os.clock() - E.listeT > 0.1 then
			E.liste, E.listeT = ciblesTir(), os.clock()
		end
		local cone = math.rad(A.CONE)
		local meilleur, scoreMin = nil, math.huge
		for _, modele in ipairs(E.liste) do
			local hum = modele.Parent and modele:FindFirstChildOfClass("Humanoid")
			local predit = S.killsPredits and S.killsPredits[modele]
			if hum and hum.Health > 0 and not modele:FindFirstChild("ArenaProtection") and not (predit and not predit.expire) then
				local bas, haut = corpsDe(modele)
				if bas then
					local p = bas.Position
					local dist = (p - oeil).Magnitude
					if dist > 2 and dist <= A.PORTEE then
						local ancien = modele == E.cible
						local cou = p:Lerp(haut, A.HAUTEUR)
						local cx, cy = ecart(cou, cou, oeil)
						local err = math.sqrt(cx * cx + (cy * A.VERTICAL) ^ 2)
						local score = err * (ancien and 0.75 or 1)
						if err <= cone * (ancien and A.GARDE or 1) and score < scoreMin then
							-- le cou, ou la tête si elle seule dépasse d'un abri
							local point = (vu(oeil, cou) and cou) or (vu(oeil, haut) and haut) or nil
							if point then
								scoreMin = score
								meilleur = { modele = modele, p = p, haut = haut, point = point, dist = dist,
									force = forceDistance(dist) * (1 - math.clamp((err - cone) / (cone * (A.GARDE - 1)), 0, 1)) }
							end
						end
					end
				end
			end
		end
		return meilleur
	end
	-- vers une valeur en douceur : monte en A.DOUCEUR s, retombe deux fois plus vite (elle lâche vite)
	local function douceur(actuel, cible, dt)
		local tau = (cible < actuel) and A.DOUCEUR * 0.5 or A.DOUCEUR
		return actuel + (cible - actuel) * (1 - math.exp(-dt / math.max(tau, 1e-3)))
	end

	S.aideVisee = {}
	-- une erreur ici ne doit pas casser la caméra (pcall), mais elle se voit une fois dans la console
	function S.aideErreur(e)
		if E.erreur then return end
		E.erreur = true
		warn("[AIDE À LA VISÉE] " .. tostring(e))
	end
	-- tout oublier (doigt levé, mort, menu, couteau, recharge, vitrine, lobby...) : la caméra s'arrête net
	function S.aideVisee.oublier()
		E.cible, E.c, E.pPrec, E.oeilPrec = nil, nil, nil, nil
		E.vYaw, E.vPitch, E.course, E.gain, E.gainF, E.tourne = 0, 0, 0, 0, 0, 0
		E.vSoi, E.lache, E.leveA = 0, 0, nil
	end
	-- AVANT le geste : choisit l'ennemi visé et renvoie le multiplicateur du geste (1 = rien)
	function S.aideVisee.frein(dt, fige)
		local maintenant = os.clock()
		if maintenant - E.appel > 0.25 then S.aideVisee.oublier() end -- (pas appelée depuis un moment : retour du lobby...)
		E.appel = maintenant
		E.c = nil
		local N = niveau()
		local tient = (N and active(fige)) and tenue() or 0
		if tient <= 0 then
			S.aideVisee.oublier()
			return 1
		end
		N = selonVisee(N)
		-- l'œil de cette image et le réticule tel qu'il est affiché (secousses, coup du kill, geste compris)
		local perso = joueur.Character
		local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
		local oeil = hrp and (hrp.Position + Vector3.new(0, 1.55, 0)) or camera.CFrame.Position
		local yC, pC = angles(camera.CFrame.LookVector)
		E.dYaw = math.clamp(ecartAngle(yC - S.yaw), -0.1, 0.1)
		E.dPitch = math.clamp(pC - S.pitch, -0.1, 0.1)
		local c = choisir(oeil)
		if not c or (E.leveA and c.modele ~= E.cible) then -- (doigt levé : jamais un nouvel ennemi)
			S.aideVisee.oublier()
			return 1
		end
		c.force *= tient
		if c.modele ~= E.cible then
			E.cible, E.pPrec, E.oeilPrec, E.vYaw, E.vPitch, E.course, E.gain = c.modele, nil, nil, 0, 0, 0, 0
			E.vSoi, E.lache = 0, 0
		end
		c.oeil, c.niveau = oeil, N
		E.yawAvant = S.yaw
		E.c = c
		local _, _, err = ecart(c.p, c.haut, oeil)
		local plein = math.max(math.atan(A.FREIN_PLEIN * N.BULLE / c.dist), math.rad(0.6))
		local bord = math.max(math.atan(A.FREIN_BORD * N.BULLE / c.dist), plein + math.rad(0.6))
		E.gainF = douceur(E.gainF, N.FREIN * c.force * (1 - math.clamp((err - plein) / (bord - plein), 0, 1)), dt)
		return 1 - E.gainF
	end
	-- APRÈS le geste : suivi et recentrage (ils tournent la caméra, jamais la balle)
	function S.aideVisee.suivre(dt)
		local c = E.c
		E.c, E.tourne = nil, 0
		if not c or dt <= 0 then return end
		local oeil, N = c.oeil, c.niveau
		-- déplacement PROPRE de l'ennemi : sa place d'avant et celle de maintenant vues du MÊME œil (le nôtre peut bouger :
		-- ça ne compte pas) ; un bond (réapparition, téléport) remet sa vitesse à zéro
		if E.pPrec and (c.p - E.pPrec).Magnitude < 6 then
			local y0, p0 = angles(E.pPrec - oeil)
			local y1, p1 = angles(c.p - oeil)
			local l = 1 - math.exp(-dt * A.LISSAGE)
			E.vYaw += (ecartAngle(y1 - y0) / dt - E.vYaw) * l
			E.vPitch += ((p1 - p0) / dt - E.vPitch) * l
		else
			E.vYaw, E.vPitch = 0, 0
		end
		-- NOTRE déplacement : l'ennemi de cette image, vu de notre œil d'avant et de maintenant
		local soi = 0
		if E.oeilPrec and (oeil - E.oeilPrec).Magnitude < 6 then
			soi = ecartAngle((angles(c.p - oeil)) - (angles(c.p - E.oeilPrec))) / dt
		end
		E.vSoi += (soi - E.vSoi) * (1 - math.exp(-dt * A.LISSAGE))
		E.pPrec, E.oeilPrec = c.p, oeil
		local ex, ey, _, cosP = ecart(c.point, c.point, oeil)
		local err = math.sqrt(ex * ex + (ey * A.VERTICAL) ^ 2)
		E.err = err
		-- course : 0 = on recentre, 1 = on suit (l'ennemi court)
		local court = math.sqrt((E.vYaw * cosP) ^ 2 + E.vPitch ^ 2) > math.rad(A.SEUIL)
		if court then
			E.course = math.min(1, E.course + dt / A.VERS_SUIVI)
		else
			E.course = math.max(0, E.course - dt / A.VERS_CENTRE)
		end
		E.gain = douceur(E.gain, c.force, dt)
		-- le geste du joueur l'éloigne de l'ennemi : l'aide lâche (elle ne retient jamais celui qui veut partir)
		local geste = (S.yaw - E.yawAvant) * cosP / dt
		local part = geste * ex < 0 and math.clamp(math.abs(geste) / math.rad(N.LACHE), 0, 1) or 0
		E.lache += (part - E.lache) * (1 - math.exp(-dt / 0.04))
		local tient = 1 - E.lache
		local r = (1 - E.course * (1 - A.EN_COURSE)) * N.RECENTRE * math.exp(-(err / math.rad(A.LARGEUR)) ^ 2) * tient
		local s = E.course * N.SUIVRE
		local aX = (r * ex + (s * E.vYaw + N.SOI * E.vSoi * tient) * cosP) * dt * E.gain
		local aY = (r * ey + s * E.vPitch) * dt * E.gain
		-- jamais plus de N.MAX degrés par seconde (pas d'à-coup)
		local n = math.sqrt(aX * aX + aY * aY)
		local maxi = math.rad(N.MAX) * dt
		if n > maxi then aX, aY, n = aX / n * maxi, aY / n * maxi, maxi end
		if n > 0 then
			S.yaw += aX / math.max(cosP, 0.2)
			S.pitch = math.clamp(S.pitch + aY, -1.45, 1.45)
		end
		E.tourne = n
	end
end

RunService:BindToRenderStep("ArenaJeu", Enum.RenderPriority.Camera.Value + 1, function(dt)
	if not S.enArene and not S.vitrine then return end -- (LOBBY v4 : + la vue FPS de la vitrine d'armes du lobby)
	dt = math.min(dt, 0.1)
	S.recul *= math.exp(-dt * 14)
	S.bloom *= math.exp(-dt * 5)
	S.secousse *= math.exp(-dt * 9)
	S.killPunch *= math.exp(-dt * 6)
	-- courbe du kill : monte très vite puis redescend en douceur (0 -> 1 -> 0)
	local kick = 4 * S.killPunch * (1 - S.killPunch)

	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	local hrp = (not S.vitrine) and perso and perso:FindFirstChild("HumanoidRootPart") or nil -- (LOBBY v4 : vitrine = sans perso)
	local fige = ReplicatedStorage:GetAttribute("Etat") == "Fin"

	if S.uiOuverte or S.mort or S.vitrine then -- (mort : souris libre pour cliquer sur BACK TO LOBBY ; LOBBY v4 : vitrine)
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
	else
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
		UserInputService.MouseIconEnabled = false
	end
	camera.CameraType = Enum.CameraType.Scriptable

	-- vise / états
	-- (2026-12-21) VISÉE AU DOIGT (bouton FIRE, Sheriff), comme Arène des revolvers : FIRE maintenu = visée ; relâché = l'arme
	-- revient tout de suite en main (2026-12-23), même si le coup attend la cadence. Rien hors du Sheriff, mort, menu, fin.
	S.vise = (S.viseMaintenu or S.viseMobile or S.tirAuRelache ~= nil or os.clock() < (S.viseJusqua or 0)) and S.outil ~= nil and S.outil.Name == "Sheriff" and not S.mort and not S.uiOuverte and not fige and not S.rechargeDebut -- on peut viser en glissant (demande du user)
	if S.vise then S.inspectDebut = nil end
	if TACTILE then
		-- (2026-12-21) au doigt, l'entrée et la sortie de visée ont la durée mesurée dans Arène (CFG.VISEE_DOIGT : zoom en
		-- 0,12 s, dézoom en 0,10 s), en douceur au départ et à l'arrivée ; avant : approche exponentielle (95 % en 0,21 s)
		S.adsT = math.clamp((S.adsT or S.adsAlpha) + (S.vise and dt / CFG.VISEE_DOIGT.ZOOM or -dt / CFG.VISEE_DOIGT.DEZOOM), 0, 1)
		S.adsAlpha = S.adsT * S.adsT * (3 - 2 * S.adsT)
	else
		S.adsAlpha += ((S.vise and 1 or 0) - S.adsAlpha) * math.min(1, dt * 14)
	end
	-- slide-jump : sauter COUPE l'animation de glissade (caméra penchée, arme baissée, lignes) ; la vitesse, elle,
	-- est gardée par S.elan
	local enElan = S.glisse ~= nil
	S.glisseAlpha = (S.glisseAlpha or 0) + (((enElan and 1) or 0) - (S.glisseAlpha or 0)) * math.min(1, dt * (enElan and 12 or 18))
	if S.poussiere and S.poussiere.Parent then S.poussiere.Enabled = S.glisse ~= nil end
	-- GLISSADE vue par les AUTRES : on prévient le serveur au début et à la fin (attribut « Glisse » sur notre perso) ;
	-- chaque client dessine alors la pose de glissade et ses effets (script PosesPersos)
	do
		local veut = S.glisse ~= nil and not S.mort
		if veut ~= (S.glisseEnvoyee == true) and RE.Glisse then
			S.glisseEnvoyee = veut
			RE.Glisse:FireServer(veut)
		end
	end
	-- lignes de vitesse sur les bords de l'écran pendant la glissade
	UI.vitesseGroupe.GroupTransparency = 1 -- lignes de vitesse enlevées
	-- BOUCLIER d'apparition : indicateur sans panneau sombre + jauge qui se vide sur 2 s
	do
		local perso = joueur.Character
		local protege = perso ~= nil and perso:FindFirstChild("ArenaProtection") ~= nil and not S.mort
		if protege and not S.bouclierDebut then S.bouclierDebut = os.clock() end
		if not protege then S.bouclierDebut = nil end
		UI.bouclier.Visible = protege
		if protege and UI.bouclierBarre then
			local reste = math.clamp(1 - (os.clock() - S.bouclierDebut) / 2, 0, 1)
			UI.bouclierBarre.Size = UDim2.fromScale(reste, 1)
			if UI.bouclierIcone then UI.bouclierIcone.ImageTransparency = 0.12 - 0.12 * math.cos(os.clock() * 10) end
		end
	end
	-- INDICATEURS DE DÉGÂTS directionnels : suivent la rotation de la caméra en direct
	if #UI.degatsActifs > 0 then
		local now = os.clock()
		local camPos = camera.CFrame.Position
		local look = camera.CFrame.LookVector
		local right = camera.CFrame.RightVector
		local lookH = Vector3.new(look.X, 0, look.Z)
		local rightH = Vector3.new(right.X, 0, right.Z)
		if lookH.Magnitude > 0.001 and rightH.Magnitude > 0.001 then
			lookH, rightH = lookH.Unit, rightH.Unit
			for i = #UI.degatsActifs, 1, -1 do
				local d = UI.degatsActifs[i]
				local u = (now - d.t0) / d.duree
				if u >= 1 or not d.f.Parent then
					if d.f.Parent then d.f:Destroy() end
					table.remove(UI.degatsActifs, i)
				else
					local v = d.pos - camPos
					v = Vector3.new(v.X, 0, v.Z)
					if v.Magnitude > 0.1 then
						local a = math.atan2(v.Unit:Dot(rightH), v.Unit:Dot(lookH))
						d.f.Position = UDim2.new(0.5, math.sin(a) * 124, 0.5, -math.cos(a) * 124)
						d.f.Rotation = math.deg(a)
					end
					d.f.GroupTransparency = u * u
				end
			end
		end
	end
	if S.glisseAlpha > 0.02 then
		for _, l in ipairs(UI.lignesVitesse) do
			l.r += dt * l.v
			if l.r > 1 then l.r = 0.55 + math.random() * 0.1 end
			l.f.Position = UDim2.fromScale(0.5 + l.dx * l.r * 0.55, 0.5 + l.dy * l.r * 0.55)
			l.f.BackgroundTransparency = 0.2 + (1 - l.r) * 0.6
		end
	end
	S.sprintAlpha += ((S.sprint and 1 or 0) - S.sprintAlpha) * math.min(1, dt * 10)
	if hrp then
		local v = hrp.AssemblyLinearVelocity
		S.vitesseH = Vector3.new(v.X, 0, v.Z).Magnitude
	end
	-- déplacement gauche/droite et avant/arrière par rapport à là où on regarde (lissé)
	do
		local lat, av = 0, 0
		if hrp and not S.mort then
			local v = hrp.AssemblyLinearVelocity
			lat = v:Dot(Vector3.new(math.cos(S.yaw), 0, -math.sin(S.yaw))) / CFG.vitesse
			av = v:Dot(Vector3.new(-math.sin(S.yaw), 0, -math.cos(S.yaw))) / CFG.vitesse
		end
		local l = math.min(1, dt * 7)
		S.strafe += (math.clamp(lat, -1.2, 1.2) - S.strafe) * l
		S.avance += (math.clamp(av, -1.2, 1.2) - S.avance) * l
	end
	local etaitAuSol = S.auSol
	-- (2026-12-07 : juste après un saut, FloorMaterial dit encore « sol » quelques images -> une glissade demandée
	-- tout de suite partait EN L'AIR et effaçait l'élan du slide-jump. Pendant 0,25 s après un saut = en l'air.
	-- (Pas toute la chute : en retombant, le sol est vu juste avant de toucher et la glissade doit partir SANS attendre.)
	local etatHum = hum and hum:GetState()
	S.auSol = (S.vitrine ~= nil) or hum ~= nil and hum.FloorMaterial ~= Enum.Material.Air and etatHum ~= Enum.HumanoidStateType.Jumping -- (LOBBY v4 : vitrine)
		and os.clock() - (S.sautDebut or 0) > 0.25
	if S.auSol then S.dernierSol = os.clock() end -- (marge « au sol » : à pleine vitesse le sol « clignote » sur les bosses)
	-- atterrissage : plus on est resté longtemps en l'air, plus les bras encaissent
	if not S.auSol and etaitAuSol then
		S.decollage = os.clock()
		S.decollageImpulsion = true -- les bras restent un instant en arrière quand on décolle
	elseif S.auSol and not etaitAuSol and S.decollage then
		S.atterriA = os.clock() -- (2026-12-19) une glissade juste en retombant part vers les touches (appuiGlisser)
		local enAir = os.clock() - S.decollage
		-- glissade demandée avant d'atterrir (0,5 s max ; avant 0,3 s : à pleine vitesse on appuie plus tôt et la
		-- demande était perdue) : elle part maintenant. Pendant un vol de bumper, c'est la fin du vol qui la lance.
		if S.glisseTampon and os.clock() - S.glisseTampon < 0.5 and not S.glisse then
			if S.vol then
				-- (gardée pour la fin du vol, voir majPads)
			else
				S.glisseTampon = nil
				appuiGlisser()
			end
		end
		if not S.vol then S.glisseTampon = nil end
		if enAir > 0.2 then
			S.atterrissage = 1
			S.atterrissageForce = math.clamp(enAir / 0.9, 0.35, 1)
			S.atterrissageImpulsion = S.atterrissageForce -- choc dans les ressorts des bras
		end
		S.decollage = nil
	end
	S.atterrissage = (S.atterrissage or 0) * math.exp(-dt * 5)
	S.enAirAlpha = (S.enAirAlpha or 0) + (((S.auSol or S.mort) and 0 or 1) - (S.enAirAlpha or 0)) * math.min(1, dt * 6)

	-- rotation de la caméra
	local delta = Vector2.zero
	if not S.uiOuverte and not S.mort and not S.vitrine then
		-- (2026-12-19) écran tactile : la sensibilité de visée suit le zoom en douceur (la visée au tir arrive en plein geste)
		local facteur = 0.0022 * (REG.sensi or 1)
			* ((TACTILE and (1 + ((REG.sensiVisee or 0.7) - 1) * S.adsAlpha)) or (S.vise and (REG.sensiVisee or 0.7)) or 1)
		-- (2026-12-22) AIDE À LA VISÉE (CFG.AIDE_VISEE, S.aideVisee plus haut) : le geste du doigt ou du stick est un peu
		-- freiné sur un ennemi, puis l'aide suit ou recentre. Souris : rien ne change. Au doigt, le déplacement de la
		-- « souris » est ignoré : seul le doigt posé sur la zone caméra tourne la vue (jamais celui du joystick).
		S.majEntree()
		local geste = S.toucheDelta + S.lireStick(dt)
		local okA, frein = pcall(S.aideVisee.frein, dt, fige)
		if not okA then S.aideErreur(frein) end
		delta = geste * ((okA and type(frein) == "number") and frein or 1)
		if S.entree ~= "doigt" then delta += UserInputService:GetMouseDelta() end
		S.yaw -= delta.X * facteur
		S.pitch = math.clamp(S.pitch - delta.Y * facteur, -1.45, 1.45)
		local okB, erreur = pcall(S.aideVisee.suivre, dt)
		if not okB then S.aideErreur(erreur) end
	else
		S.aideVisee.oublier()
	end
	S.toucheDelta = Vector2.zero
	if S.recup > 0 then
		local r = math.min(S.recup, dt * 0.3)
		S.pitch -= r
		S.recup -= r
	end

	if hum and hrp and not S.mort then
		deplacer(dt, hum, hrp, fige)
		-- ÉLAN (slide-jump) = un VRAI vecteur vitesse horizontal, comme dans Arène des revolvers :
		--  * il TOURNE vers tes touches (vite au sol, un peu moins en l'air) ; sans touche, en l'air, on garde sa lancée
		--  * au sol, la vitesse en trop retombe en douceur vers la marche : le perso « glisse » un peu (sans touche, il
		--    glisse jusqu'à l'arrêt) ; demi-tour = ça freine plus fort
		--  * un nouveau saut part de la vitesse ACTUELLE (avant : un saut juste après l'atterrissage ressortait
		--    l'ancienne vitesse à 100 % dans l'ancienne direction -> propulsé n'importe où, clip du user 2026-12-04)
		--  * fini dès qu'on est revenu à la vitesse normale : le Humanoid reprend la main
		if S.elan then
			local en = S.elan
			-- vitesse normale de cette image (marche 21, visée 12...), mise par deplacer. Bornée : si on saute dans les
			-- tout premiers instants d'une glissade, deplacer a encore mis la vitesse de GLISSADE (48) -> l'élan (46)
			-- paraissait « plus lent que la normale » et était coupé net (bug « si j'enchaîne trop vite », 2026-12-07)
			local base = math.min(hum.WalkSpeed, 30) -- (marche + boost couteau < 30 ; élan toujours >= ELAN.MIN = 32)
			if fige or S.glisse or os.clock() < (S.padFin or 0) then
				S.elan = nil -- figé, nouvelle glissade, ou un jump pad reprend la main
			else
				local entree = S.dirEntree or Vector3.zero
				local auSol = S.auSol and os.clock() - (en.decolle or 0) > 0.15 -- (au décollage le sol est encore « touché » 1-2 images)
				local v = en.v
				local vit = v.Magnitude
				local d = vit > 0.01 and v / vit or entree
				if entree.Magnitude > 0.1 then
					-- tourner vers les touches, à vitesse limitée (fluide, pas de virage sec à 46)
					local a1 = math.atan2(d.X, d.Z)
					local ecart = (math.atan2(entree.X, entree.Z) - a1 + math.pi) % (2 * math.pi) - math.pi
					local pas = (auSol and ELAN.TOURNE_SOL or ELAN.TOURNE_AIR) * dt
					local a = a1 + math.clamp(ecart, -pas, pas)
					d = Vector3.new(math.sin(a), 0, math.cos(a))
					if math.abs(ecart) > 2 then -- touches à l'opposé : on freine (la vitesse en trop retombe vite)
						vit = base + (vit - base) * math.exp(-dt * ELAN.FREIN)
					end
				elseif auSol then
					base = 0 -- plus de touche au sol : on glisse jusqu'à l'arrêt
				end
				if auSol then
					vit = base + (vit - base) * math.exp(-dt * ELAN.ATTERRISSAGE)
				else
					vit *= math.exp(-dt * ELAN.PERTE_AIR)
				end
				-- mur sur le chemin : on garde seulement la part de la vitesse qui LONGE le mur (voir murDevant)
				local mur = vit > 0.5 and murDevant(hrp, d, vit * dt + 1.2)
				if mur then
					local n = Vector3.new(mur.Normal.X, 0, mur.Normal.Z)
					if n.Magnitude > 0.3 then
						n = n.Unit
						local vplat = d * vit
						local dedans = vplat:Dot(n)
						if dedans < 0 then
							vplat -= n * dedans
							vit = vplat.Magnitude
							if vit > 0.01 then d = vplat / vit end
						end
					end
				end
				if vit <= base + 0.5 and (auSol or entree.Magnitude > 0.1) or (mur and vit < 2) then
					S.elan = nil -- revenu à la vitesse normale (ou arrêté net par un mur : le Humanoid reprend la main)
				else
					en.v = d * vit
					local vy = hrp.AssemblyLinearVelocity.Y
					hrp.AssemblyLinearVelocity = Vector3.new(d.X * vit, vy, d.Z * vit)
					-- le Humanoid vise la MÊME vitesse dans la MÊME direction : sinon il freine le perso entre deux images
					hum.WalkSpeed = vit
					if CLAVIER then hum:Move(d, false) end
				end
			end
		end
		-- saut plus sec : un peu plus de gravité pour NOTRE perso en l'air (pas pendant un jump pad, réglé sur la gravité normale)
		do
			local force = hrp:FindFirstChild("GraviteEnPlus")
			if not force then
				local a = Instance.new("Attachment")
				a.Name = "GraviteEnPlusPoint"
				a.Parent = hrp
				force = Instance.new("VectorForce")
				force.Name = "GraviteEnPlus"
				force.Attachment0 = a
				force.RelativeTo = Enum.ActuatorRelativeTo.World
				force.ApplyAtCenterOfMass = true
				force.Parent = hrp
			end
			-- masse infinie quand le perso est ancré (début de manche) : pas de force dans ce cas
			local masse = hrp.AssemblyMass
			local ok = not hrp.Anchored and masse > 0 and masse < 1e5
			force.Force = ok and Vector3.new(0, -MVT.GRAVITE_EN_PLUS * masse, 0) or Vector3.zero
			-- l'état du Humanoid (et pas FloorMaterial, qui reste « au sol » au début du saut)
			local etat = hum:GetState()
			local enLAir = etat == Enum.HumanoidStateType.Jumping or etat == Enum.HumanoidStateType.Freefall
			force.Enabled = ok and enLAir and os.clock() >= (S.padFin or 0)
		end
		-- JUMP PADS : pad sous les pieds -> décollage, puis vol piloté jusqu'à la plateforme du haut
		majPads(hum, hrp)
		-- ROTATION DU CORPS par un AlignOrientation rigide (avant : hrp.CFrame réécrit à chaque image = une petite
		-- « téléportation » par image). Chez les AUTRES joueurs, ton perso tourne maintenant en douceur (la vitesse de
		-- rotation est répliquée avec le reste de la physique). Ta caméra, elle, suit toujours S.yaw directement.
		do
			local ao = hrp:FindFirstChild("ArenaRegard")
			if not ao then
				local att = Instance.new("Attachment")
				att.Name = "ArenaRegardPoint"
				att.Parent = hrp
				ao = Instance.new("AlignOrientation")
				ao.Name = "ArenaRegard"
				ao.Mode = Enum.OrientationAlignmentMode.OneAttachment
				ao.Attachment0 = att
				ao.RigidityEnabled = true
				ao.Enabled = false
				ao.Parent = hrp
			end
			ao.CFrame = CFrame.Angles(0, S.yaw, 0)
			local actif = not S.attenteYaw and not hrp.Anchored
			if ao.Enabled ~= actif then ao.Enabled = actif end
			if not S.attenteYaw then hum.AutoRotate = false end
		end
		local pos = hrp.Position + Vector3.new(0, 1.55, 0)
		-- COLLISION DE LA CAMÉRA (clip du user 2026-12-04 : contre un mur en pente qui surplombe, ou en glissade
		-- dessous, l'œil entrait dans le mur et on voyait à travers la map) : une petite sphère part du centre du
		-- perso (toujours hors des murs) vers l'œil ; si un mur est sur le chemin, l'œil s'arrête juste devant.
		pos = pointLibre(hrp.Position, pos, 0.35)
		local t = os.clock()
		local secousse = CFrame.Angles(math.sin(t * 60) * 0.004 * S.secousse, math.cos(t * 55) * 0.004 * S.secousse, 0)
		local inclinaison = CFrame.Angles(0, 0, 0.035 * (S.glisseAlpha or 0) * (1 - 0.7 * S.adsAlpha)) -- caméra à peine penchée en glissade (moins en visée)
		-- la caméra penche du côté où on se déplace (moins en visée)
		local penche = CFrame.Angles(0, 0, -0.03 * S.strafe * (1 - 0.6 * S.adsAlpha))
		-- coup de recul du kill : la caméra claque vers le haut et tourne un peu sur le côté
		local coupKill = CFrame.Angles(0.03 * kick, 0, 0.022 * kick * S.killCote)
		camera.CFrame = CFrame.new(pos) * CFrame.Angles(0, S.yaw, 0) * CFrame.Angles(S.pitch, 0, 0) * secousse * inclinaison * penche * coupKill
			* ((S.geste and S.cameraGeste) or CFrame.new()) -- (2026-12-11) la caméra suit le geste (sortie du Sheriff)
	elseif S.vitrine and S.vitrine.camCF then
		-- (LOBBY v4) vitrine d'armes du lobby : la caméra fixe de sa scène + le recul, les secousses, le coup du kill et
		-- le mouvement de geste du match (mêmes formules que ci-dessus)
		camera.CFrame = S.vitrine.camCF * CFrame.Angles(0, S.yaw, 0) * CFrame.Angles(S.pitch, 0, 0)
			* CFrame.Angles(math.sin(os.clock() * 60) * 0.004 * S.secousse, math.cos(os.clock() * 55) * 0.004 * S.secousse, 0)
			* CFrame.Angles(0.03 * kick, 0, 0.022 * kick * S.killCote) * ((S.geste and S.cameraGeste) or CFrame.new())
	elseif S.mort and UI.mort.Visible then
		cameraSpectateur(dt)
	end
	local enVol = os.clock() < (S.padFin or 0)
	local boostFov = enVol and ((S.padSource == "baril" and (S.barilStack or 1) >= 2) and 1.13 or 1.08) or 1
	-- zoom de visée : x0,72 du champ de vision = x1,5 à l'écran, le même que celui d'Arène (mesuré sur les clips du user)
	-- (2026-12-21) au doigt, il est appliqué APRÈS le lissage : il suit exactement la durée de S.adsAlpha (0,12 s)
	local fovCible = (REG.fov or 80) * (TACTILE and 1 or (1 - 0.28 * S.adsAlpha)) * (1 + 0.04 * (S.glisseAlpha or 0)) * (1 + 0.04 * math.clamp((S.vitesseH - 19) / 20, 0, 1)) * boostFov
	S.fovBase = S.fovBase or camera.FieldOfView
	S.fovBase += (fovCible - S.fovBase) * math.min(1, dt * 14)
	-- petit zoom « punch » sur un kill (appliqué par-dessus, sans fausser le lissage)
	camera.FieldOfView = S.fovBase * (TACTILE and (1 - 0.28 * S.adsAlpha) or 1) * (1 - 0.07 * kick)

	if not S.vitrine then -- (LOBBY v4 : la vitrine ne cache pas le perso du lobby)
		for p in pairs(S.partsPerso) do p.LocalTransparencyModifier = 1 end
	end

	-- réticule
	local vs = camera.ViewportSize
	local pixels = 0
	if REG.viseurDynamique then
		pixels = math.tan(ecartActuel()) / math.tan(math.rad(camera.FieldOfView / 2)) * (vs.Y / 2)
	end
	majViseur((REG.viseurEcart or 4) + pixels)
	UI.viseurGroupe.GroupTransparency = math.clamp(S.adsAlpha * 1.6 + S.sprintAlpha * 0.7, 0, 1)
	-- RECHARGE : les balles reviennent une par une à droite, la dernière tombe pile à la fin
	if S.rechargeDebut and S.ballesAffichees and S.rechargeDepart then
		local p = (os.clock() - S.rechargeDebut) / CFG.recharge
		local manque = CFG.balles - S.rechargeDepart
		local n = S.rechargeDepart + math.floor(math.clamp((p - 0.25) / 0.75, 0, 1) * manque + 1e-6)
		if n > S.ballesAffichees then
			local couteau = S.outil and S.outil.Name == "Knife"
			for i = S.ballesAffichees + 1, n do
				if not couteau then popBalle(i) end
			end
			S.ballesAffichees = n
			majMunitions()
		end
	end
	-- vie basse : la barre clignote doucement
	if S.pvAffiche and S.pvAffiche > 0 and S.pvAffiche <= 30 then
		UI.vieBarre.BackgroundTransparency = 0.35 - 0.35 * math.cos(os.clock() * 7)
	elseif UI.vieBarre.BackgroundTransparency ~= 0 then
		UI.vieBarre.BackgroundTransparency = 0
	end

	-- vue FPS
	local t = os.clock()
	local camCF = camera.CFrame
	-- RANGEMENT : l'arme qu'on vient de ranger descend hors de l'écran en basculant (elle accélère)
	do
		local vs = S.vueSortante
		if vs then
			local p = (t - vs.sortieDebut) / (vs.type == "Knife" and 0.1 or DUREE_RANGEMENT)
			if p >= 1 then
				vs.modele:Destroy()
				S.vueSortante = nil
			else
				local e = p * p
				local bas = CFrame.new(0.05 * e, -0.9 * e, 0.25 * e) * CFrame.Angles(-0.8 * e, 0, 0.15 * e)
				for _, piece in ipairs(vs.parts) do
					if piece.dernier then
						local rel = bas * piece.dernier
						piece.p.CFrame = camCF * CFrame.new(rel.Position * ECHELLE_VUE) * rel.Rotation
					end
				end
				if vs.compteurEcran and animsSkins and animsSkins.syncCompteur then
					animsSkins.syncCompteur(vs.compteurEcran, t)
				end
			end
		end
	end
	local vue = S.vue
	if not vue then return end
	local ads = S.adsAlpha
	local prof = POIDS[vue.type] or POIDS.Knife

	-- À L'ARRÊT : après 8 à 12 s sans rien faire, le perso s'occupe les mains (tour de gun, petit lancer...)
	if delta.Magnitude > 2 or S.vitesseH > 0.5 or not S.auSol then
		S.dernierInput = t
		if S.geste and S.geste.def.annulable and not vue.vol then S.geste.annuleA = S.geste.annuleA or t end
	end
	S.dernierInput = S.dernierInput or t
	S.prochaineAttente = S.prochaineAttente or (8 + math.random() * 4)
	if not S.geste and not vue.vol and not S.inspectDebut and not S.coupDebut and not S.rechargeDebut
		and not S.vise and not S.mort and t - S.dernierInput > S.prochaineAttente then
		local choix = (vue.type == "Sheriff") and { "attenteSheriffTour", "attenteSheriffBarillet" }
			or { "attenteCouteauLancer", "attenteCouteauRoule" }
		-- (2026-12-10) bundle Hollyquill : ses attentes à lui
		if vue.estHolly then
			choix = (vue.type == "Sheriff") and { "attenteHollyEbroue", "attenteHollyBarillet" } or { "attenteCouteauHolly" }
		end
		-- (2026-12-11) Wyrmfire : ses attentes à lui (le couteau de base garde les siennes)
		if vue.estWyrm then choix = { "attenteWyrmFume", "attenteWyrmCroc" } end
		-- (2026-12-16) LÉGENDAIRE REQUIEM : ses 2 attentes surnaturelles exclusives
		if vue.estRequiem then choix = { "attenteRequiemAppel", "attenteRequiemLame" } end
		-- (2026-12-15) Tier 3 RARE : flexion cinétique des ailes & de la glissière
		if vue.estRare then choix = { "attenteRare", "attenteSheriffBarillet" } end
		if vue.premium then choix = vue.premium.ATTENTES end
		if vue.couteau then choix = vue.couteau.ATTENTES end
		-- (2026-12-15) Tier 4 EPIC v2 : attente dédiée à chaque skin + barillet
		if vue.estEpic then
			choix = { (animsSkins and animsSkins.nomAttenteEpic and animsSkins.nomAttenteEpic(vue.skinId)) or "attenteEpic", "attenteSheriffBarillet" }
		end
		jouerGeste(choix[math.random(1, #choix)])
		S.dernierInput = t
		S.prochaineAttente = 8 + math.random() * 4
	end

	-- INERTIE des bras : un ressort (et pas un simple lissage) -> quand on tourne vite, les bras traînent
	-- derrière, dépassent un peu quand on s'arrête, puis se recalent. Arme lourde = ressort plus mou.
	do
		local k, c = prof.raideur * 0.9, prof.amorti
		-- FLUIDITÉ : on part de la VITESSE de la souris (pixels par seconde), lissée, et pas du mouvement brut de
		-- l'image : la souris n'envoie pas toujours autant de mouvement à chaque image (une image en reçoit beaucoup,
		-- la suivante presque rien) et les bras tremblaient en tournant, comme si le jeu saccadait.
		local dtS = math.clamp(dt, 1 / 240, 1 / 20)
		local vS = delta / dtS
		S.vitSouris = (S.vitSouris or Vector2.zero):Lerp(vS, 1 - math.exp(-dtS * 22))
		local cibleX = math.clamp(-S.vitSouris.X * 0.005 / 60, -0.12, 0.12)
		local cibleY = math.clamp(-S.vitSouris.Y * 0.005 / 60, -0.1, 0.1)
		S.swayVX = (S.swayVX or 0) + ((cibleX - S.swayX) * k - (S.swayVX or 0) * c) * dt
		S.swayVY = (S.swayVY or 0) + ((cibleY - S.swayY) * k - (S.swayVY or 0) * c) * dt
		S.swayX = math.clamp(S.swayX + S.swayVX * dt, -0.2, 0.2)
		S.swayY = math.clamp(S.swayY + S.swayVY * dt, -0.18, 0.18)
	end
	-- en GLISSADE les jambes ne courent plus : pas de balancement de marche (avant, la vitesse de la glissade
	-- donnait le balancement de course le plus fort, on avait l'impression de courir en glissant)
	local glA = S.glisseAlpha or 0
	local m = math.clamp(S.vitesseH / 16, 0, 1.5) * (S.auSol and 1 or 0.2) * (1 - glA)
	S.bobT += dt * (5 + 6 * m)
	local bobForce = (1 - ads * 0.85) * (1 + S.sprintAlpha * 0.8) * (vue.type == "Sheriff" and 1.15 or 1)
	-- balancement de la marche en « 8 » : chaque main monte et descend à chaque pas et roule un peu ;
	-- la gauche est décalée d'un demi-pas (les épaules alternent)
	local sb, cb = math.sin(S.bobT), math.cos(S.bobT)
	local bob = CFrame.new(sb * 0.04 * m * bobForce, -math.abs(cb) * 0.045 * m * bobForce, 0)
		* CFrame.Angles(math.abs(cb) * 0.025 * m * bobForce, sb * 0.015 * m * bobForce, sb * 0.035 * m * bobForce)
	local bobG = CFrame.new(-sb * 0.035 * m * bobForce, -math.abs(sb) * 0.04 * m * bobForce, 0)
		* CFrame.Angles(math.abs(sb) * 0.02 * m * bobForce, 0, -sb * 0.03 * m * bobForce)
	local swayForce = 1 - ads * 0.8
	local sway = CFrame.Angles(S.swayY * 0.6 * swayForce, S.swayX * swayForce, S.swayX * 0.8 * swayForce)
	-- RESPIRATION à l'arrêt : les bras ne sont jamais parfaitement immobiles
	local repos = (1 - math.clamp(m, 0, 1)) * (1 - ads * 0.85) * (1 - glA)
	local respiration = CFrame.new(math.sin(t * 0.9) * 0.008 * repos, math.sin(t * 1.8) * 0.013 * repos, 0)
		* CFrame.Angles(math.sin(t * 1.8 + 0.6) * 0.012 * repos, math.sin(t * 0.7) * 0.006 * repos, math.sin(t * 0.9) * 0.01 * repos)
	-- BALANCIER EN VISÉE (demande du user) : très léger va-et-vient gauche-droite de l'arme (~3,5 s l'aller-retour),
	-- en « 8 » très aplati. Purement visuel : la balle part toujours du centre de l'écran.
	do
		local f = t * 1.8
		local x = math.sin(f)
		respiration = respiration * CFrame.new(x * 0.012 * ads, math.sin(f * 2) * 0.003 * ads, 0)
			* CFrame.Angles(0, -x * 0.006 * ads, -x * 0.008 * ads)
	end
	-- en l'air les bras flottent un peu (le choc du décollage / de l'atterrissage passe par les ressorts)
	local air = S.enAirAlpha or 0
	local saut = CFrame.new(0, 0.04 * air, 0) * CFrame.Angles(0.05 * air, 0, 0)

	-- ================= GESTE EN COURS : pistes des deux mains + tours de l'arme ===================
	local pisteD, pisteG = CFrame.new(), CFrame.new()
	local pisteArme -- place du couteau quand une piste relevée le fait voler hors de la main (sortie du couteau)
	local tourArme -- rotation de l'arme dans la main (tour autour du doigt, couteau roulé dans les doigts)
	S.flipArme = nil -- (2026-12-11) angle du couteau qui pivote dans la paume, dans le plan de l'écran (voir def.flip)
	local spinGeste = 0
	local DOIGT = Vector3.new(0, 0.24, -0.33) -- doigt sur la détente du Sheriff (axe du tour)
	local g = S.geste
	S.cameraGeste = nil
	-- (2026-12-09) inspection du couteau demandée pendant sa sortie : elle part dès que le couteau est calé
	if g and g.inspectApres and t >= g.inspectApres and S.vue and not S.vue.vol then
		g.inspectApres = nil
		jouerGeste((S.vue.couteau and S.couteaux.inspection(S.vue)) or (S.vue.estHolly and "inspectionCouteauHolly") or "inspectionCouteau", t)
		g = S.geste
	end
	local pG
	if g then
		local def = g.def
		pG = (t - g.debut) / def.duree
		-- (test) attribut GesteFige (0..1) sur workspace : le geste reste figé à ce moment, pour le vérifier en capture
		local figeTest = workspace:GetAttribute("GesteFige")
		if type(figeTest) == "number" then pG = math.clamp(figeTest, 0, 0.999) end
		local poids = 1
		if g.annuleA then poids = 1 - math.clamp((t - g.annuleA) / 0.15, 0, 1) end
		if pG >= 1 or poids <= 0 then
			S.geste = nil
			g = nil
		else
			pG = math.max(pG, 0)
			if def.piste then
				-- piste relevée image par image : la main et le couteau ont chacun leur place (il vole un moment)
				local main, arme = lirePiste(def.piste, pG * def.duree * (def.vitessePiste or 1))
				pisteD = CFrame.new():Lerp(main, poids)
				pisteArme = CFrame.new():Lerp(arme, poids)
			elseif def.droite then pisteD = CFrame.new():Lerp(poseCles(def.droite, pG), poids) end
			-- la main tourne AUTOUR DE LA LAME (= l'avant-bras qui pivote) : appliqué en dernier, la lame reste où
			-- elle est et montre son autre flanc (avec le tangage des clés, elle balayait l'écran et piquait vers le bas)
			if def.rotLame then
				pisteD = pisteD * CFrame.fromAxisAngle(COUTEAU_DIR.Unit, valeurCles(def.rotLame, pG) * poids)
			end
			-- léger tremblement de main (on tient le couteau à bout de bras pour l'admirer), plus fort au milieu
			if def.tremble then
				local f = math.sin(math.clamp(pG, 0, 1) * math.pi) * poids
				pisteD = pisteD * CFrame.Angles(math.sin(t * 7.3) * 0.012 * f, math.sin(t * 5.1) * 0.014 * f, math.sin(t * 6.2) * 0.01 * f)
			end
			if def.gauche then pisteG = CFrame.new():Lerp(poseCles(def.gauche, pG), poids) end
			-- (2026-12-11) la caméra suit le geste (rotation seule, appliquée à la caméra à l'image suivante)
			if def.camera then S.cameraGeste = CFrame.new():Lerp(poseCles(def.camera, pG), poids) end
			-- tour autour du doigt : part vite puis ralentit (frottement) et finit pile droit
			if def.tour and pG > def.tour.debut and pG < def.tour.fin then
				local u = (pG - def.tour.debut) / (def.tour.fin - def.tour.debut)
				local angle = -math.pi * 2 * def.tour.tours * (1 - u) ^ 2.2 * poids
				tourArme = CFrame.new(DOIGT) * CFrame.Angles(angle, 0, 0) * CFrame.new(-DOIGT)
			end
			-- couteau roulé dans les doigts (autour de l'axe de la lame) ; roules = plusieurs tours dans le même geste
			for _, r in ipairs(def.roules or (def.roule and { def.roule }) or {}) do
				if pG > r.debut and pG < r.fin then
					local u = (pG - r.debut) / (r.fin - r.debut)
					tourArme = CFrame.fromAxisAngle(COUTEAU_DIR.Unit, math.pi * 2 * r.tours * (u * u * (3 - 2 * u)) * poids)
				end
			end
			-- (2026-12-11) RETOURNEMENT : le couteau pivote DANS la paume (dans le plan de sa lame), la main et le bras
			-- restent naturels ; flip = angle (rad) au fil du geste, 0 = prise normale
			if def.flip then S.flipArme = valeurCles(def.flip, pG) * poids end
			if def.barillet and pG > def.barillet.debut then
				local u = math.clamp((pG - def.barillet.debut) / (def.barillet.fin - def.barillet.debut), 0, 1)
				spinGeste = (1 - (1 - u) ^ 2) * math.pi * 2 * def.barillet.tours
			end
			-- (2026-12-10, Hollyquill) VRILLE : l'arme roule sur elle-même autour de l'axe du canon (douce au départ et à
			-- l'arrivée, finit pile ses tours) ; FRISSON : elle frissonne (on s'ébroue), plus fort au milieu
			if def.vrilleCanon and pG > def.vrilleCanon.debut and pG < def.vrilleCanon.fin then
				local v = def.vrilleCanon
				local u = (pG - v.debut) / (v.fin - v.debut)
				local c = S.centreBarillet or Vector3.new(0, 0.5, -0.42)
				tourArme = CFrame.new(c) * CFrame.Angles(0, 0, math.pi * 2 * v.tours * (u * u * (3 - 2 * u)) * poids) * CFrame.new(-c)
			end
			if def.frisson and pG > def.frisson.debut and pG < def.frisson.fin then
				local f = def.frisson
				local e = math.sin(math.pi * (pG - f.debut) / (f.fin - f.debut)) * poids
				local o = math.sin((t - g.debut) * math.pi * 2 * f.hz)
				tourArme = (tourArme or CFrame.new()) * CFrame.new(f.x * o * e, 0, 0) * CFrame.Angles(0, 0, f.roulis * o * e)
			end
		end
	end

	local tour -- tour du doigt pendant l'inspection
	local special, spin, sortieBarillet = CFrame.new(), spinGeste, 0
	local function seg(p, a, b) return math.clamp((p - a) / (b - a), 0, 1) end
	local function sortieDos(x) -- dépasse un peu puis revient (effet « clac »)
		local c1, c3 = 2.2, 3.2
		return 1 + c3 * (x - 1) ^ 3 + c1 * (x - 1) ^ 2
	end
	local function doux(x) return x * x * (3 - 2 * x) end
	local inspectLancer = false
	local poidsMainArme = 0 -- 1 = le bras droit tourne avec le gun (inspection), 0 = coude fixe
	-- geste « bras qui suit » (lancer / inspection du couteau) : tout l'avant-bras bouge avec la main, comme un vrai bras
	if g and g.def.brasSuit and pG then
		if g.def.brasFin then
			-- (2026-12-09) le bras rejoint sa place PENDANT que la main finit son geste (voir sortieCouteau.brasFin)
			poidsMainArme = math.clamp(pG / 0.12, 0, 1) * (1 - doux(seg(pG, g.def.brasFin[1], g.def.brasFin[2])))
		else
			poidsMainArme = math.clamp(pG / 0.12, 0, 1) * math.clamp((1 - pG) / 0.16, 0, 1)
		end
		-- geste coupé (on frappe pendant la sortie) : le bras se libère avec le même fondu que la main (0,15 s) au
		-- lieu de sauter d'un coup à la fin du fondu
		if g.annuleA then poidsMainArme *= 1 - math.clamp((t - g.annuleA) / 0.15, 0, 1) end
	end
	if S.rechargeDebut and vue.type == "Sheriff" then
		-- RECHARGE : coup de poignet sec à gauche -> le barillet jaillit sur le côté,
		-- canon vers le ciel -> les douilles tombent, on revient, coup sec à droite -> il claque et se referme
		local p = math.clamp((t - S.rechargeDebut) / CFG.recharge, 0, 1)
		local penche = sortieDos(seg(p, 0, 0.1)) * (1 - doux(seg(p, 0.82, 1)))
		local leve = doux(seg(p, 0.14, 0.26)) * (1 - doux(seg(p, 0.34, 0.5)))
		local coupFerme = math.sin(seg(p, 0.68, 0.76) * math.pi)
		special = CFrame.new(-0.2 * penche, 0.12 * penche + 0.15 * leve, 0.1 * penche)
			* CFrame.Angles(0.25 * penche + 0.75 * leve + 0.15 * coupFerme, 0.15 * penche, 0.95 * penche - 0.55 * coupFerme)
		sortieBarillet = math.max(0, sortieDos(seg(p, 0.04, 0.13))) * (1 - seg(p, 0.68, 0.73))
		spin = seg(p, 0.68, 0.9) * math.pi * 3
		-- skin avec sa propre recharge (ex. Gaia / RGX : ailes + cœur énergétique) : son geste remplace celui du barillet classique
		-- (2026-12-10) 2e et 3e valeurs (Hollyquill) : sa bascule et ses tours du barillet (sinon : barillet fixe)
		local geste, basculeSkin, spinSkin = nil, nil, nil
		if animsSkins and animsSkins.recharge then geste, basculeSkin, spinSkin = animsSkins.recharge(vue, p) end
		if geste then
			special = geste
			sortieBarillet = basculeSkin or 0
			spin = spinSkin or 0
		end
		if p >= 0.18 and not S.douillesEjectees then
			S.douillesEjectees = true
			if vue.estRGX then
				S.ejecterEtincellesRGX = true
			elseif not vue.estEau and not vue.cartouchesModele then -- (Water Gun : pas de douilles, il se recharge à la pompe ; skins de base : leurs vraies balles tombent, AnimsSkins)
				S.ejecterMaintenant = true
			end
		end
	elseif S.inspectDebut then
		local defI = (vue.estRGX and GESTES.inspectionSheriffRGX) or (vue.estEau and GESTES.inspectionSheriffEau)
			or (vue.estHolly and GESTES.inspectionSheriffHolly) or (vue.estWyrm and GESTES.inspectionSheriffWyrm)
			or (vue.estRequiem and GESTES.inspectionSheriffRequiem)
			or (vue.premium and GESTES[vue.premium.INSPECT])
			or (vue.estRare and GESTES.inspectionSheriffRare)
			or (vue.estEpic and (GESTES[(animsSkins and animsSkins.nomInspectEpic and animsSkins.nomInspectEpic(vue.skinId)) or "inspectionSheriffEpic"] or GESTES.inspectionSheriffEpic))
			or GESTES.inspectionSheriff
		local duree = defI.duree
		local p = (t - S.inspectDebut) / duree
		if p >= 1 then
			S.inspectDebut = nil
			S.inspectEtapes = nil
		else
			S.inspectEtapes = S.inspectEtapes or {}
			-- INSPECTION : toute la main passe par des poses clés (courbe fluide) avec un léger tremblement
			local cles = defI.droite
			local main = math.sin(p * math.pi) -- tremblement de main, plus fort au milieu de l'inspection
			local tremble = CFrame.Angles(math.sin(t * 7.3) * 0.012 * main, math.sin(t * 5.1) * 0.015 * main, math.sin(t * 6.2) * 0.01 * main)
			special = poseCles(cles, p) * tremble
			-- le coude revient en place EN MÊME TEMPS que le gun (pas de petit recalage du bras à la fin)
			poidsMainArme = math.clamp(p / 0.08, 0, 1) * (1 - doux(seg(p, 0.84, 0.97)))
			-- le pouce fait rouler le barillet pendant la première pose
			local b = defI.barillet
			spin = (1 - (1 - seg(p, b.debut, b.fin)) ^ 2) * math.pi * 2 * b.tours
			-- (2026-12-10) inspection avec un tour autour du doigt (Hollyquill, Seraph, Kitsune) : part vite, ralentit, finit pile droit
			local tr = defI.tour
			if tr and p > tr.debut and p < tr.fin then
				local u = (p - tr.debut) / (tr.fin - tr.debut)
				-- (2026-12-23) souple = true : départ et arrivée en douceur (Mosquito) ; sinon le tour part d'un coup, comme avant
				local reste = tr.souple and 1 - u * u * (3 - 2 * u) or (1 - u) ^ 2.2
				tour = CFrame.new(DOIGT) * CFrame.Angles(-math.pi * 2 * tr.tours * reste, 0, 0) * CFrame.new(-DOIGT)
			end
			-- (2026-12-15) inspection avec vrille axiale autour du canon (Nova) : douce au départ et à l'arrivée, tours entiers
			local vr = defI.vrilleCanon
			if vr and p > vr.debut and p < vr.fin then
				local u = (p - vr.debut) / (vr.fin - vr.debut)
				local c = S.centreBarillet or Vector3.new(0, 0.5, -0.42)
				tour = (tour or CFrame.new()) * CFrame.new(c) * CFrame.Angles(0, 0, math.pi * 2 * vr.tours * (u * u * (3 - 2 * u))) * CFrame.new(-c)
			end
		end
	end

	-- INSPECTION RELANCÉE en plein milieu (voir inspecter) : on repart de la pose d'avant, sans saut
	do
		local f = S.inspectFondu
		local a = f and (t - f.debut) / 0.08 or 1 -- (0,08 s : assez court pour que chaque appui se voie)
		if a >= 1 or not (g or S.inspectDebut) then
			S.inspectFondu = nil
		else
			a = doux(math.max(a, 0))
			local rien = CFrame.new()
			pisteD, pisteG = f.pisteD:Lerp(pisteD, a), f.pisteG:Lerp(pisteG, a)
			special = f.special:Lerp(special, a)
			if f.tourArme or tourArme then tourArme = (f.tourArme or rien):Lerp(tourArme or rien, a) end
			if f.tour or tour then tour = (f.tour or rien):Lerp(tour or rien, a) end
			-- le barillet a 6 chambres : il finit juste son cran au lieu de rembobiner ses tours
			spin += ((f.spin + math.pi / 6) % (math.pi / 3) - math.pi / 6) * (1 - a)
			poidsMainArme = f.bras + (poidsMainArme - f.bras) * a
		end
		local p = S.poseInspect or {}
		S.poseInspect = p
		p.pisteD, p.pisteG, p.special, p.tourArme, p.tour, p.spin, p.bras = pisteD, pisteG, special, tourArme, tour, spin, poidsMainArme
	end

	-- COUP DE COUTEAU (si ça touche, le geste se fige 40 ms : la lame « mord »)
	local coup, coupGauche = CFrame.new(), CFrame.new()
	local poidsBrasCoup = 0 -- 0 = coude fixe (repos), 1 = bras en diagonale qui suit la main (coup)
	S.epaule = nil -- l'épaule à lui d'un coup (champ « epaule » du geste), posée plus bas pendant ce coup seulement
	local hautStableCoup = 0 -- 1 = le bras ne vrille pas avec le poignet (coupe du finisher, voir cadreBras)
	if S.coupDebut and vue.type == "Knife" then
		local tc = t - S.coupDebut
		if S.coupGel then
			if t < S.coupGel.debut + 0.04 then
				tc = S.coupGel.debut - S.coupDebut
			elseif not S.coupGel.fini then
				S.coupGel.fini = true
				S.coupDebut += 0.04
				tc = t - S.coupDebut
			end
		end
		local c = S.coteCoup
		local defCoup = (vue.couteau and S.couteaux.coup(vue, S.numCoup)) or COUPS_COUTEAU[S.numCoup or 1] or COUPS_COUTEAU[1]
		-- (test) attribut CoupFige (s depuis le clic) sur workspace : le coup reste figé à ce moment, pour le vérifier en capture
		local figeCoup = workspace:GetAttribute("CoupFige")
		if type(figeCoup) == "number" then tc = figeCoup end
		S.coupTc = tc
		local p = tc / (defCoup.duree or DUREE_COUP)
		if p < 1 then
			if defCoup.piste then
				-- trajectoire relevée image par image sur le clip du user, rejouée telle quelle
				coup = (lirePiste(defCoup.piste, tc))
				-- (finisher du couteau) la coupe passe à la hauteur de la taille de la victime à l'écran
				if defCoup.decalY and S.coupDecalY then
					local k = defCoup.decalY
					coup = CFrame.new(0, S.coupDecalY * doux(seg(tc, k[1], k[2])) * (1 - doux(seg(tc, k[3], k[4]))), 0) * coup
				end
			else
				coup = poseCles(defCoup.droite, p)
			end
			-- son calé sur le geste (comme le clip), une seule fois par coup
			if defCoup.sons and S.coupSons then
				for i, s in ipairs(defCoup.sons) do
					if not S.coupSons[i] and tc >= s[1] then
						S.coupSons[i] = true
						-- (2026-12-10) couteau du bundle Hollyquill : ses swishs à lui (même moment)
						local nomS = s[2]
						if nomS == "coupSwish" and vue.estHolly and SONS.hqkSwish1.id ~= "" then
							nomS = (S.numCoup == 2) and "hqkSwish2" or "hqkSwish1"
						end
						jouerSon(nomS, nil, s[3], s[4] or 1)
					end
				end
			end
			if defCoup.pisteG then
				coupGauche = (lirePiste(defCoup.pisteG, tc))
			elseif defCoup.gauche then
				coupGauche = poseCles(defCoup.gauche, p)
			else
				-- le bras gauche part un peu à l'opposé (le corps tourne avec le coup)
				local s = math.sin(p * math.pi)
				coupGauche = CFrame.new(0.1 * s * c, -0.05 * s, 0.06 * s) * CFrame.Angles(0, -0.1 * s * c, 0.05 * s * c)
			end
			if defCoup.piste then
				-- l'avant-bras rejoint vite la direction du clip (vers l'épaule) et revient au repos pendant le retour
				-- (brasFin : moments où l'avant-bras revient au repos, 0,6 -> 0,75 s par défaut)
				poidsBrasCoup = math.clamp(tc / 0.03, 0, 1)
					* (1 - doux(seg(tc, defCoup.brasFin and defCoup.brasFin[1] or 0.6, defCoup.brasFin and defCoup.brasFin[2] or 0.75)))
			else
				poidsBrasCoup = math.clamp(p / 0.12, 0, 1) * math.clamp((1 - p) / 0.15, 0, 1)
			end
			if defCoup.epaule then -- { x, y, z, t1, t2 } : cette épaule jusqu'à t1, celle de tous les coups à partir de t2
				local ep = defCoup.epaule
				S.epaule = Vector3.new(ep[1], ep[2], ep[3]):Lerp(EPAULE_COUP, doux(seg(tc, ep[4], ep[5])))
			end
			-- (2026-12-11) bras « sans vrille » pendant la coupe du finisher ET pendant un coup qui l'interrompt (S.coupStable,
			-- sinon il revrille d'un coup au clic) ; il rejoint le bras normal à la fin, quand la main est revenue au repos
			if defCoup.brasStable or S.coupStable then
				local d = defCoup.duree or DUREE_COUP
				hautStableCoup = 1 - doux(seg(tc, d - 0.16, d))
			end
			-- coup relancé avant la fin du précédent : fondu (0,1 s par défaut) depuis la pose où on en était
			if S.coupDepart then
				local a = math.clamp(tc / (defCoup.fondu or 0.1), 0, 1)
				-- (2026-12-11, bug vu par le user : « au 2e clic de couteau mon bras part en couilles ») le 2e coup tue et la
				-- coupe du finisher part alors que la main est encore à DROITE (fin du coup 2) : le fondu lui faisait
				-- traverser tout le bas de l'écran en 0,09 s et le bras vrillait. Maintenant (entreeBas) la main finit de
				-- sortir par le bas, passe cachée sous l'écran et remonte à gauche, là où la coupe commence. Moments t1
				-- (sortie) / t2 (traversée) / fin (remontée), hauteur y sous l'écran, seulement si la main est à droite.
				local eb = defCoup.entreeBas
				local parDessous = eb and S.coupDepart.d.X > eb.seuilX
				if parDessous then a = math.clamp(tc / eb.fin, 0, 1) end
				if a >= 1 then
					S.coupDepart = nil
				else
					if parDessous then
						local dep = S.coupDepart.d
						local rejoint = (lirePiste(defCoup.piste, eb.fin))
						local sousDroite = CFrame.new(dep.X, eb.y, dep.Z) * dep.Rotation
						local sousGauche = CFrame.new(rejoint.X, eb.y, rejoint.Z) * rejoint.Rotation
						if tc < eb.t1 then
							coup = dep:Lerp(sousDroite, doux(tc / eb.t1))
						elseif tc < eb.t2 then
							coup = sousDroite:Lerp(sousGauche, doux((tc - eb.t1) / (eb.t2 - eb.t1)))
						else
							coup = sousGauche:Lerp(coup, doux((tc - eb.t2) / (eb.fin - eb.t2)))
						end
					else
						coup = S.coupDepart.d:Lerp(coup, a)
					end
					coupGauche = S.coupDepart.g:Lerp(coupGauche, a)
					poidsBrasCoup = S.coupDepart.poids + (poidsBrasCoup - S.coupDepart.poids) * a
					local s0 = S.coupDepart.stable or 0
					hautStableCoup = s0 + (hautStableCoup - s0) * a
				end
			end
			S.coupActuel = { d = coup, g = coupGauche, poids = poidsBrasCoup, stable = hautStableCoup }
			if vue.couteau then -- (2026-12-31) couteau à lui : il peut pivoter ou rouler dans la main pendant le coup
				local flip, roule = S.couteaux.figureCoup(vue, defCoup, S.coupSons, tc)
				S.flipArme = (S.flipArme or 0) + flip
				if roule ~= 0 then tourArme = (tourArme or CFrame.new()) * CFrame.fromAxisAngle(COUTEAU_DIR.Unit, roule) end
			end
		else
			S.coupDebut = nil
			S.coupActuel, S.coupDepart = nil, nil
			vue._figure = nil
		end
	end

	-- hanche : en bas à droite, tourné vers le réticule / visée : au centre, vu de derrière
	local base
	if vue.type == "Sheriff" then
		local visee = CFrame.new(0, -(S.ligneVisee or 0.87), -2.7)
		base = SHERIFF_HANCHE:Lerp(visee, ads)
	else
		base = COUTEAU_MAIN -- la main ; l'orientation du couteau est déjà dans ses pièces (COUTEAU_ROT)
	end
	local sprintPose = CFrame.new():Lerp(CFrame.new(-0.1, -0.35, 0.2) * CFrame.Angles(-0.5, 0.75, 0.25), S.sprintAlpha)
	local sprintPoseG = CFrame.new():Lerp(CFrame.new(0, -0.25, 0.15) * CFrame.Angles(-0.3, 0.3, 0.15), S.sprintAlpha)
	local accroupiPose = S.accroupi and CFrame.new(-0.05, 0.03, 0) * CFrame.Angles(0, 0, 0.08) or CFrame.new()
	-- POSE DE GLISSADE (en douceur, suit glisseAlpha) : les bras se baissent un peu et penchent, sans balancer ;
	-- seulement une fine vibration de frottement au sol, plus forte quand on glisse vite
	do
		local ga = (S.glisseAlpha or 0) * (1 - ads) -- en visée l'arme reste centrée (le viseur ne bouge pas)
		if ga > 0.001 then
			local vib = ga * math.clamp(((S.glisse and S.glisse.vitesse) or MVT.GLISSE_FIN) - MVT.GLISSE_FIN, 0, 24) / 24
			accroupiPose = accroupiPose * CFrame.new(-0.06 * ga + math.sin(t * 43) * 0.004 * vib, -0.1 * ga + math.sin(t * 57) * 0.005 * vib, 0.06 * ga)
				* CFrame.Angles(-0.05 * ga, 0.04 * ga, 0.13 * ga)
		end
	end
	-- l'arme traîne un peu derrière le mouvement : elle glisse à l'opposé et penche du côté où on va
	local fm = 1 - ads * 0.75
	local mouvement = CFrame.new(-0.07 * S.strafe * fm, -0.02 * math.abs(S.strafe) * fm, 0.06 * S.avance * fm)
		* CFrame.Angles(0.03 * S.avance * fm, 0.07 * S.strafe * fm, -0.16 * S.strafe * fm)
	-- kill : l'arme rue vers le haut un peu plus longtemps que le recul normal
	local rueKill = CFrame.new(0, 0.03 * kick, 0.08 * kick) * CFrame.Angles(0.22 * kick * (1 - 0.6 * ads), 0, 0.08 * kick * S.killCote)
	-- MUR TOUT PRÈS : l'arme se replie (reculée vers toi, canon relevé) au lieu de rentrer dans le mur
	do
		paramsTir.FilterDescendantsInstances = { joueur.Character, camera, effetsLocaux }
		local o = camCF.Position
		local dMin = math.huge
		for _, d in ipairs({ camCF.LookVector, (camCF * CFrame.new(0.45, -0.4, -1)).Position - o }) do
			local res = workspace:Raycast(o, d.Unit * 2, paramsTir)
			if res then dMin = math.min(dMin, (res.Position - o).Magnitude) end
		end
		local cible = math.clamp((1.3 - dMin) / 0.8, 0, 1)
		S.murAlpha += (cible - S.murAlpha) * math.min(1, dt * 12)
	end
	local mur = S.murAlpha
	local repli = CFrame.new(-0.1 * mur, 0.15 * mur, 1.4 * mur) * CFrame.Angles(0.85 * mur, -0.15 * mur, 0.2 * mur)

	-- ================= RESSORTS : tir, décollage, atterrissage (le poids de l'arme) =================
	if vue.tirImpulsion then
		vue.tirImpulsion = false
		local f = 1 - 0.52 * ads
		if vue.estRGX then
			-- Recul sec, lourd et percutant façon Sheriff RGX (kick net puis retour rapide sur la cible)
			impulsion(vue.ressortD, Vector3.new(0, 0.64, 3.70) * f, Vector3.new(3.15 * f, 0, (math.random() - 0.5) * 0.42), prof.masse)
			impulsion(vue.ressortArme, Vector3.new(0, 0.08, 0.35) * f, Vector3.new(1.25 * f, 0, 0), prof.masse)
		else
			impulsion(vue.ressortD, Vector3.new(0, 0.5, 3.2) * f, Vector3.new(2.6 * f, 0, (math.random() - 0.5) * 0.5), prof.masse)
		end
	end
	if S.decollageImpulsion then
		S.decollageImpulsion = nil
		impulsion(vue.ressortD, Vector3.new(0, -0.7, 0), Vector3.new(-0.4, 0, 0), prof.masse)
		impulsion(vue.ressortG, Vector3.new(0, -0.6, 0), Vector3.new(-0.3, 0, 0), 0.6)
	end
	if S.atterrissageImpulsion then
		local f = S.atterrissageImpulsion * (1 - ads * 0.6)
		S.atterrissageImpulsion = nil
		impulsion(vue.ressortD, Vector3.new(0, -1.6 * f, 0.3 * f), Vector3.new(-1.2 * f, 0, 0.3 * f), prof.masse)
		impulsion(vue.ressortG, Vector3.new(0, -1.4 * f, 0.2 * f), Vector3.new(-0.8 * f, 0, -0.3 * f), 0.6)
	end
	local raideurD = vue.estRGX and 154 or prof.raideur
	local amortiD = vue.estRGX and 16.5 or prof.amorti
	local impD = majRessort(vue.ressortD, raideurD, amortiD, dt)
	local impG = majRessort(vue.ressortG, 150, 15, dt)
	local impA = majRessort(vue.ressortArme, 260, 18, dt)

	-- ================= LES DEUX MAINS =================
	local loco = accroupiPose * mouvement * repli * saut
	local RsansPiste = base * sprintPose * loco * bob * sway * respiration * impD
	local R = RsansPiste * pisteD * rueKill * special * coup
	local coudeCoup = poidsBrasCoup > 0 and poidsBrasCoup or nil
	local G = MAIN_GAUCHE * sprintPoseG * loco * bobG * sway * respiration * impG * pisteG * coupGauche
	local function cadreArme(qui)
		if qui == "gauche" then return G * PRISE_GAUCHE end
		return R
	end

	-- lance l'arme en l'air : départ = prise actuelle, arrivée = prise de la main qui attrape
	local function lancerArme(Wsource, dest, T, H, tours, annulable, cleAttrape, Wdest, vrille, decale)
		local DIR = COUTEAU_DIR.Unit
		local d0 = Wsource.Rotation * DIR
		local d1 = Wdest.Rotation * DIR
		-- écart d'angle (vu de la caméra) entre la lame au départ et à l'arrivée, dans le sens des
		-- aiguilles d'une montre : c'est le sens du coup de poignet (roulis négatif), donc pas d'à-coup au lâcher
		local ecart = (math.atan2(d0.Y, d0.X) - math.atan2(d1.Y, d1.X)) % (math.pi * 2)
		if ecart > math.pi * 2 - 0.4 then ecart -= math.pi * 2 end
		local P0 = Wsource * vue.pivot
		local P1 = Wdest * vue.pivot
		local h = H * (0.93 + math.random() * 0.14)
		vue.vol = {
			debut = t, T = math.max(0.1, T), H = h, P0 = P0, O0 = Wsource.Rotation,
			total = -(ecart + math.pi * 2 * tours), dest = dest, annulable = annulable, cleAttrape = cleAttrape,
			roulis = (0.12 + math.random() * 0.13) * ((math.random() < 0.5) and -1 or 1),
			vrille = math.pi * 2 * (vrille or 0), -- tourne sur lui-même autour de la lame (tours entiers)
			decale = decale, -- décalage au sommet du vol (repère caméra, avant ECHELLE_VUE)
			vitesseChute = math.abs((P1.Y - P0.Y) / T - 4 * h / T),
		}
		vue.porteur = "air"
	end

	-- moments clés du geste (une seule fois chacun)
	if g then
		local def = g.def
		if def.lacher and not g.faits.lacher and not g.annuleA and pG >= def.lacher then
			g.faits.lacher = true
			local cle = def.droite and poseCles(def.droite, def.attrape) or nil
			local Wdest = cle and (RsansPiste * cle) or R
			lancerArme(cadreArme(def.source or "droite"), def.dest or "droite", (def.attrape - def.lacher) * def.duree,
				def.hauteur, def.tours, def.annulable or def.coupable, cle, Wdest, def.vrille, def.decaleVol)
			jouerSon("lancerCouteau") -- souffle doux du couteau qui part en l'air
		end
		-- sons calés sur le geste (sortie du couteau) : chacun une seule fois, pas après une annulation
		if def.sons and not g.annuleA then
			local tau = pG * def.duree * (def.vitessePiste or 1)
			for i, s in ipairs(def.sons) do
				if not g.faits[i] and tau >= s[1] then
					g.faits[i] = true
					local son = jouerSon(s[2], nil, s[3], s[4] or 1)
					if s[2] == "hqkInspect" then S.sonInspect = son end -- (coupé si on relance l'inspection)
					if son and def.equivalent then S.couteaux.suivreSon(S, son, g) end -- (couteau à lui) coupé avec son geste
				end
			end
		end
		if def.cale and not g.faits.cale and pG >= def.cale then
			-- le gun claque dans la paume après le tour : la main encaisse, le gun dépasse un peu puis revient
			g.faits.cale = true
			impulsion(vue.ressortD, Vector3.new(0, -0.45, 0.05), Vector3.new(-0.5, 0, 0), prof.masse)
			impulsion(vue.ressortArme, Vector3.zero, Vector3.new(-2.8, 0, 0), prof.masse)
		end
		if vue.premium and def.chien and not g.faits.chien and pG >= def.chien then
			g.faits.chien = true -- (skin premium : le clic du chien est déjà dans le son de sa sortie)
			vue.chienCible = 0.42
		end
		if def.chien and not g.faits.chien and pG >= def.chien then
			g.faits.chien = true
			vue.chienCible = 0.42 -- le pouce arme le chien
			if not (vue.estRGX or vue.estEpic or vue.estRequiem) then jouerSon("sortir", nil, 0.45) end
		end
	end
	if inspectLancer then
		lancerArme(R, "droite", 0.36, 0.3, 1, true, nil, R)
		jouerSon("couteau", nil, 0.2)
	end

	-- ================= L'ARME : dans une main, ou en vol =================
	-- sécurité : si la sortie du couteau a été interrompue avant le lancer, il revient dans la main droite
	if vue.porteur == "gauche" and not vue.vol and not (S.geste and S.geste.nom == "sortieCouteau") then
		vue.porteur = "droite"
	end
	local W
	local vol = vue.vol
	if vol then
		local u = (t - vol.debut) / vol.T
		-- (test) GesteFige fige aussi le couteau EN VOL au même moment du geste (sinon le vol continue en temps réel)
		do
			local figeTest = workspace:GetAttribute("GesteFige")
			local dg = S.geste and S.geste.def
			if type(figeTest) == "number" and dg and dg.lacher and dg.attrape then
				u = math.clamp((figeTest - dg.lacher) / (dg.attrape - dg.lacher), 0, 1)
			end
		end
		-- cible : la prise de la main qui attrape, là où elle sera au moment de l'attraper
		local Wdest = (vol.dest == "gauche") and cadreArme("gauche") or (vol.cleAttrape and (RsansPiste * vol.cleAttrape) or R)
		if u >= 1 then
			-- ATTRAPÉ : la main encaisse le poids (plus il tombe vite, plus le choc est fort)
			vue.vol = nil
			vue.porteur = vol.dest
			local choc = math.clamp(vol.vitesseChute / 20, 0.3, 1.0)
			impulsion(vue.ressortD, Vector3.new(0, -0.7 * choc, 0.12 * choc), Vector3.new(-0.35 * choc, 0, 0.9 * choc), prof.masse)
			impulsion(vue.ressortArme, Vector3.zero, Vector3.new(0, 0, 1.3 * choc), prof.masse) -- le couteau dépasse un peu dans la main
			S.secousse = math.max(S.secousse, 0.35 * choc)
			jouerSon("attrape", nil, 0.6 + 0.4 * choc) -- petit « tup » feutré dans la paume
			W = cadreArme(vol.dest) * impA
		else
			-- vraie parabole (gravité constante) + rotation à vitesse constante autour du centre de masse
			local P1 = Wdest * vue.pivot
			local pos = vol.P0:Lerp(P1, u) + Vector3.new(0, 4 * vol.H * u * (1 - u), 0)
			if vol.decale then pos += vol.decale * math.sin(math.pi * u) end
			local O = CFrame.Angles(0, 0, vol.total * u) * vol.O0 * CFrame.Angles(0, vol.roulis * math.sin(math.pi * u), 0)
			if vol.vrille ~= 0 then
				-- VRILLE : à vitesse presque RÉGULIÈRE (comme un vrai objet lancé, et pour qu'on la voie bien),
				-- à peine plus vive au coup de poignet ; elle finit pile ses tours aux 4/5 du vol
				-- (avant le moment où il se replace dans le sens de la prise)
				local v = math.clamp(u / 0.8, 0, 1)
				O = O * CFrame.fromAxisAngle(COUTEAU_DIR.Unit, vol.vrille * (0.75 * v + 0.25 * (1 - (1 - v) ^ 2)))
			end
			local s = math.clamp((u - 0.75) / 0.25, 0, 1)
			O = O:Lerp(Wdest.Rotation, s * s * (3 - 2 * s)) -- arrive pile dans le sens de la prise
			W = CFrame.new(pos) * O * CFrame.new(-vue.pivot)
		end
	else
		W = cadreArme(vue.porteur) * impA
		-- piste relevée (sortie du couteau) : le couteau suit sa propre place, la main la sienne
		if pisteArme and vue.porteur == "droite" then
			W = RsansPiste * pisteArme * rueKill * special * coup * impA
		end
		-- couteau rappelé en plein vol (on a frappé) : il rejoint la main en 0,1 s
		local rp = vue.rappel
		if rp then
			local a = (t - rp.debut) / 0.1
			if a >= 1 then
				vue.rappel = nil
			else
				W = rp.W0:Lerp(W, a * a * (3 - 2 * a))
			end
		end
	end
	vue.dernierW = W
	if vue.type == "Knife" and (vue.aLui or workspace:GetAttribute("TestFantome")) then
		S.fantome(vue, t, camCF, RsansPiste, rueKill, special, impA)
	end
	if tourArme then W = W * tourArme end
	-- (+ = sens inverse des aiguilles d'une montre à l'écran, autour de l'origine de l'arme)
	if S.flipArme and S.flipArme ~= 0 then W = W * CFrame.fromAxisAngle(W:VectorToObjectSpace(Vector3.zAxis), S.flipArme) end
	if tour then W = W * tour end
	local cf = camCF * W

	-- chien du Sheriff : s'abat au tir, puis se réarme
	vue.chien += ((vue.chienCible or 0) - vue.chien) * math.min(1, dt * 9)
	local chienCF
	if vue.axeChien and vue.chien ~= 0 then
		chienCF = CFrame.new(vue.axeChien) * CFrame.Angles(vue.chien, 0, 0) * CFrame.new(-vue.axeChien)
	end
	-- tout ce qui s'appelle « Barillet... » tourne autour de l'axe du barillet
	local pivot
	local centre = S.centreBarillet or Vector3.new(0, 0.5, -0.42)
	if spin ~= 0 then
		pivot = CFrame.new(centre) * CFrame.Angles(0, 0, spin) * CFrame.new(-centre)
	end
	-- barillet qui bascule à gauche autour d'un axe sous lui (parallèle au canon)
	-- (2026-12-10) skins de base : autour de leur Marqueur_AxeGrue, et la « Grue* » suit la bascule sans tourner
	vue.bascule = nil
	if sortieBarillet > 0 then
		local axe = vue.axeGrue or (centre + Vector3.new(-0.04, -0.26, 0))
		local bascule = CFrame.new(axe) * CFrame.Angles(0, 0, sortieBarillet * math.rad(80)) * CFrame.new(-axe)
		vue.bascule = bascule
		pivot = bascule * (pivot or CFrame.new())
		if S.ejecterMaintenant then
			S.ejecterMaintenant = false
			ejecterDouilles(cf * bascule * CFrame.new(centre))
		end
	end
	if S.ejecterEtincellesRGX then
		S.ejecterEtincellesRGX = false
		local cfB = camCF * CFrame.new((W * centre) * ECHELLE_VUE) * W.Rotation
		ejecterEtincellesRGX(cfB, vue.accentRGX)
	end
	local extras
	if animsSkins then
		local defInspectAct = (vue.estRGX and GESTES.inspectionSheriffRGX) or (vue.estEau and GESTES.inspectionSheriffEau)
			or (vue.estHolly and GESTES.inspectionSheriffHolly) or (vue.estWyrm and GESTES.inspectionSheriffWyrm)
			or (vue.estRequiem and GESTES.inspectionSheriffRequiem)
			or (vue.premium and GESTES[vue.premium.INSPECT])
			or (vue.estRare and GESTES.inspectionSheriffRare)
			or (vue.estEpic and (GESTES[(animsSkins and animsSkins.nomInspectEpic and animsSkins.nomInspectEpic(vue.skinId)) or "inspectionSheriffEpic"] or GESTES.inspectionSheriffEpic))
			or GESTES.inspectionSheriff
		local ok, r = pcall(animsSkins.offsets, vue, {
			centre = S.centreBarillet, tir = S.tirReel or 0, sortie = vue.debut,
			volume = REG.volEffets, ads = ads,
			glisse = S.glisseAlpha or 0, vitesseH = S.vitesseH or 0,
			enAir = S.enAirAlpha or 0, atterrissage = S.atterrissage or 0,
			balles = S.balles, vitrine = S.vitrine ~= nil and S.vitrine ~= false, -- (aperçu du lobby : sons d'attente sans limite)
			recharge = S.rechargeDebut, rechargeDuree = CFG.recharge,
			inspect = S.inspectDebut, inspectDuree = defInspectAct and defInspectAct.duree,
			-- (2026-12-10) Hollyquill : série de kills de la partie (piquants), geste en cours (attentes, couteau)
			serie = S.serieKillsRGX, geste = S.geste and S.geste.nom, gesteDebut = S.geste and S.geste.debut,
			-- (2026-12-31) couteaux à eux (registre Couteaux) : le geste et le coup en cours
			gesteRef = S.geste, coupRef = S.coupDebut and S.coupSons or nil, coupNum = S.numCoup, coupTemps = S.coupTc,
		}, t)
		if ok then extras = r end
		-- (2026-12-22) inspection relancée : les pièces du skin (ailes, mâchoire, pétales...) reviennent aussi sans saut
		local f = S.inspectFondu
		-- (2026-12-31) pas pour un couteau à lui : son moteur raccorde déjà ses pièces, un 2e fondu décollait les ailes de leur axe
		if extras and f and f.extras and not vue.couteau then
			local a = doux(math.clamp((t - f.debut) / 0.08, 0, 1))
			local mel = table.clone(extras)
			for nom, c in pairs(f.extras) do
				if typeof(c) == "CFrame" then mel[nom] = c:Lerp(typeof(extras[nom]) == "CFrame" and extras[nom] or CFrame.new(), a) end
			end
			for nom, c in pairs(extras) do
				if typeof(c) == "CFrame" and f.extras[nom] == nil then mel[nom] = CFrame.new():Lerp(c, a) end
			end
			extras = mel
		end
		if S.poseInspect then S.poseInspect.extras = extras end
	end
	for _, piece in ipairs(vue.parts) do
		local rel
		if piece.role == "droite" then
			rel = cadreBras(R, piece, coudeCoup, poidsMainArme, hautStableCoup)
		elseif piece.role == "gauche" then
			rel = cadreBras(G, piece)
		else
			local a = W
			if piece.chien and chienCF then a = a * chienCF end
			if pivot and piece.barillet and not (extras and extras.ignorerBarillet) then a = a * pivot end
			if piece.grue and vue.bascule then a = a * vue.bascule end
			if extras and extras[piece.nom] then a = a * extras[piece.nom] end
			rel = a * piece.o
		end
		piece.dernier = rel
		-- même place à l'écran, mais réduite et rapprochée (voir ECHELLE_VUE)
		piece.p.CFrame = camCF * CFrame.new(rel.Position * ECHELLE_VUE) * rel.Rotation
	end
	if vue.compteurEcran and animsSkins and animsSkins.syncCompteur then
		animsSkins.syncCompteur(vue.compteurEcran, t)
	end
	vue.aDejaBouge = true
	if vue.type == "Knife" and not vue.aLui and workspace:GetAttribute("TestFantome") then S.testFantome(vue) end

	-- REFLET DU SOLEIL sur la lame : on calcule où part la lumière du soleil qui rebondit sur le plat
	-- de la lame. Si elle arrive dans l'œil, l'acier poli s'éclaire et une bande de lumière apparaît ;
	-- quand la lame tourne (coups, inspection, lancer), le reflet glisse le long de la lame.
	if vue.poignee and vue.bout and (#vue.reflets > 0 or #vue.brillants > 0 or #vue.eclats > 0) then
		local cfP = vue.poignee.CFrame
		local normale = cfP.RightVector -- le plat de la lame
		local pointe = vue.bout.WorldPosition
		local axe = pointe - cfP.Position
		if axe.Magnitude > 1e-3 then
			axe = axe.Unit
			local milieu = (pointe + cfP.Position) / 2
			local regard = (milieu - camCF.Position).Unit
			local rebond = regard - 2 * regard:Dot(normale) * normale -- direction réfléchie par la lame
			local d = rebond:Dot(Lighting:GetSunDirection())
			-- le soleil arrive pile dans l'œil : gros éclat blanc
			local eclat = math.clamp((d - 0.5) / 0.5, 0, 1) ^ 2
			-- la lame renvoie aussi la lumière du ciel : elle luit doucement dès qu'elle est tournée vers le soleil
			local lueur = math.clamp((d + 0.3) / 1.3, 0, 1) ^ 2
			-- quand la lame tourne vite (coup, lancer, inspection), elle accroche la lumière au passage
			local prec = vue.normalePrec or normale
			vue.normalePrec = normale
			local vitesse = (normale - prec).Magnitude / math.max(dt, 1 / 240)
			local accroche = math.clamp((vitesse - 3) / 9, 0, 1) * (0.45 + 0.55 * lueur)
			vue.flash = math.max((vue.flash or 0) * math.exp(-dt * 9), accroche)
			local total = math.clamp(eclat + vue.flash * 0.8, 0, 1)
			-- petit scintillement permanent de l'acier
			local miroite = 0.08 + 0.06 * math.sin(t * 1.3 + rebond.X * 6)
			local force = math.max(total, miroite * (1 - total))
			for _, e in ipairs(vue.eclats) do
				e.Transparency = 1 - math.clamp(0.1 * lueur + 0.5 * eclat + 0.35 * vue.flash, 0, 0.7) * vue.partEclat
			end
			local n = #vue.reflets
			if n > 0 then
				-- position du reflet le long de la lame (1 = près de la garde, n = vers la pointe) ;
				-- pendant un mouvement rapide, la bande de lumière court le long de la lame
				local position = 1 + (math.clamp(rebond:Dot(axe) * 1.6, -1, 1) * 0.5 + 0.5) * (n - 1)
				if vue.flash > 0.05 then position = 1 + ((t * 9) % 1) * (n - 1) end
				for _, r in ipairs(vue.reflets) do
					local poids = math.max(0, 1 - math.abs(r.n - position) / 1.2)
					r.p.Transparency = 1 - math.clamp(total * poids * 0.9, 0, 0.9)
				end
			end
			local blanc = Color3.new(1, 1, 1)
			for _, b in ipairs(vue.brillants) do
				b.p.Color = b.couleur:Lerp(blanc, force * 0.75)
				b.p.Reflectance = math.clamp(b.reflet + force * 0.3, 0, 1)
			end
		end
	end
end)

-- (LOBBY v4) VITRINE D'ARMES DU LOBBY « comme la collection de Valorant » (ClientLobby/Vitrine.lua) : elle APPELLE le
-- code du match (vue FPS, GESTES, sons, effets) grâce à ce petit service partagé (ReplicatedStorage.ServiceVitrine).
-- Tout est rangé dans une fonction : aucun local de plus au niveau du script (limite des 200 registres).
task.spawn(function()
	local m = ReplicatedStorage:FindFirstChild("ServiceVitrine")
	local ok, service = pcall(function() return m and require(m) end)
	if not ok or type(service) ~= "table" then return end
	service.jeu = {
		S = S, GESTES = GESTES, CFG = CFG, REG = REG, animsSkins = animsSkins, modeles = modeles,
		jouerGeste = jouerGeste, construireVue = construireVue, detruireVue = detruireVue,
		equiper = equiper, desequiper = desequiper, inspecter = inspecter, tirer = tirer, couteau = couteau,
		jouerSon = jouerSon, jouerSonKill = jouerSonKill, gesteBloque = gesteBloque,
	}
end)

print("[SIX SHOTS] Jeu prêt.")
