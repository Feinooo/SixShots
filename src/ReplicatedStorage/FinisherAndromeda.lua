--[[
	SIX SHOTS — LES DEUX FINISHERS DU COUTEAU « ANDROMEDA » (MYTHIC, id Andromeda, 2027-01-02). ModuleScript « FinisherAndromeda » dans
	ReplicatedStorage, lancé par Finishers via le registre Couteaux. Objets : ReplicatedStorage.AndromedaEffets (docs/skins_v2/finishers/
	event_horizon/decors.py) ; moments : docs/skins_v2/DIRECTION_ARTISTIQUE.md §4, les sons KA_Finisher et KA_Finisher_Special sont calés dessus.
	  NORMAL « EVENT HORIZON » (1,70 s) : un point noir s'ouvre au coeur de la victime et grandit en bille noire, cernée d'un disque d'or et de
	    feu. Elle s'étire, s'enroule et file dedans : le ventre d'abord, la tête et les pieds en dernier. 0,70 : avalée, la bille rote. 0,95 : la
	    bille se referme, un anneau de lumière file à plat. Une étoile reste.
	  À 5 KILLS ET PLUS « MILKY WAY » (3,60 s) : une étoile s'allume sur son coeur, elle se lève, bras écartés, et devient poussière d'étoiles en
	    partant des pieds. La poussière monte en hélice et s'ouvre en une galaxie de 9 studs, deux bras, au-dessus du sol, penchée vers le tueur.
	    2,60 : le noyau bat deux fois ; 2,90 : elle se replie en un trait de lumière qui monte.
	LE CORPS N'EST NI COUPÉ NI ÉCRASÉ : il est étiré comme une pâte, chaque membre suit le même tourbillon (aspirer), tout reste relié.
	ÉQUITÉ : la galaxie est au-dessus des têtes, à travers on voit, et elle s'efface à moitié si un adversaire visible passe derrière. Le disque
	devient transparent dès que la victime est avalée. Qui ne voit pas la victime n'a qu'une petite galaxie basse. Rien ne traverse un mur, un sol ou un plafond (place, borner).
	Coût : NOTES.md. Tout est local, sans collision ni ombre, et disparaît à la fin.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, pic = O.seg, O.out3, O.in2, O.doux, O.outBack, O.pic
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique
local V3 = Vector3.new

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = {
	normal = "rbxassetid://91220460920798",  -- KA_Finisher.wav (« rbxassetid://0 » : un souffle du jeu le remplace)
	special = "rbxassetid://108734412490332", -- KA_Finisher_Special.wav (idem)
}
local VOLUME = { normal = 1.18, special = 1.24 } -- (au niveau de LAST TRAIN : à 1,40 et 1,48 la somme avec le son de kill saturait)
local IMAGES = {
	disque = "rbxassetid://81708655039780",   -- EH_Disque.png
	lentille = "rbxassetid://74271210810300", -- EH_Lentille.png
	onde = "rbxassetid://122390317889401",     -- EH_Onde.png
	etoile = "rbxassetid://101736572569301",   -- AN_Etoile.png
	semis = "rbxassetid://103789662798399",    -- AN_Semis.png
	galaxie = "rbxassetid://119100788442067",  -- MW_Galaxie.png
	trait = "rbxassetid://76007771548584",    -- MW_Trait.png
}
-- les trois images peintes en couleurs, pour les couleurs à 10 Robux (couleurs/*.png ; « rbxassetid://0 » : elle garde l'image de base)
local PEINTURES = {
	RedGiant = { galaxie = "rbxassetid://122593750761342", disque = "rbxassetid://87761487409505", lentille = "rbxassetid://97303680622539" },
	Pulsar = { galaxie = "rbxassetid://127691158169527", disque = "rbxassetid://101899740935304", lentille = "rbxassetid://130072625035150" },
	Stardust = { galaxie = "rbxassetid://108334355008007", disque = "rbxassetid://106737024163016", lentille = "rbxassetid://73772910840617" },
	Wormhole = { galaxie = "rbxassetid://100603074833715", disque = "rbxassetid://77718519865252", lentille = "rbxassetid://100927335659353" },
}
-- comment une image est posée dans l'espace, sur une plaque invisible : "gui" = SurfaceGui sans lumière du lieu (les couleurs peintes, au soleil
-- comme à l'ombre) ; "decal" = Decal (éclairé par le lieu). Même place, même sens dans les deux cas.
local PLAQUES = "gui"

M.SERIE_SPECIAL = 5
local NORMAL = {
	FIN = 1.70, SON = "normal", ECLAT = 0.70,
	OUVRE = { 0.02, 0.30 }, DISQUE = { 0.05, 0.34 }, ASPIRE = { 0.07, 0.69 }, AVALE = 0.70, FERME = { 0.95, 1.05 }, ONDE = { 0.96, 1.42 }, ETOILE = 0.97,
	TOURS = 0.72,          -- tours que fait la victime avant d'être avalée
}
local SPECIAL = {
	special = true,
	FIN = 3.60, SON = "special", ECLAT = 1.35, DERIVE = 1.5, -- (DERIVE : en se levant, elle recule un peu, dans le champ du tueur)
	GERME = 0.04, LEVE = { 0.06, 0.62 }, POUDRE = { 0.55, 1.35 }, VOLUTE = { 0.42, 1.58 }, GALAXIE = { 1.05, 1.85 },
	BAT = { 2.60, 2.76 }, REPLI = { 2.90, 3.14 }, TRAIT = { 3.02, 3.34 }, QUEUE = { 3.20, 3.52 }, SOMMET = 3.60,
}
M.NORMAL, M.SPECIAL, M.IMAGES, M.PEINTURES = NORMAL, SPECIAL, IMAGES, PEINTURES

local BILLE, DISQUE, ONDE = 0.60, 2.15, 6   -- rayons, en studs
local DEVANT = 0.70                         -- la bille s'ouvre à cette distance devant le milieu de la poitrine, vers le tueur
local DIGERE = 0.55                         -- une fois la victime avalée, le disque laisse voir à travers (équité : ne pas monter)
local INCLINE, ROULIS = math.rad(17), math.rad(-15) -- le disque penche vers le tueur, et de côté
local GALAXIE = { rayon = 5.6, pres = 0.90, penche = math.rad(18), recul = 4.2, dessous = 5.1 }
-- (pres : à cette taille quand le tueur est à 5 studs ou moins ; dessous : son bord le plus bas passe à cette hauteur au-dessus des pieds, donc
-- au-dessus des têtes. Rayon 5,6 = le bord de l'image ; les bras peints font 9 studs d'un bout à l'autre, le reste n'est que des étoiles)
local TABLEAU = { rayon = 2.9, penche = math.rad(56), dessous = 2.3 } -- un mur juste derrière la victime
local BASSE = { rayon = 2.0, penche = math.rad(44), recul = 1.2 }      -- un plafond bas
local CACHEE = { rayon = 2.2, trait = 3 }   -- pour qui ne voit pas la victime
local LEVEE, TRAIT = 2, 14                  -- de combien elle se lève ; longueur du trait de lumière
local VOILEE = 0.45                         -- opacité de la galaxie, et de la bille repue, quand un adversaire visible est derrière
local MARGE = 0.25                          -- rien à moins de ça d'un mur

-- teintes (repères K_Andromeda de CouleursSkins ; le néon de Roblox éclaircit beaucoup : elles sont exprès un peu sombres)
local OR = Color3.fromRGB(212, 162, 74)       -- l'anneau, les pépites (sans néon), l'onde, l'étoile dehors
local AMBRE = Color3.fromRGB(235, 158, 48)    -- l'éclat des étoiles (image)
local CREME = Color3.fromRGB(255, 226, 178)   -- le coeur des étoiles (image), la lumière
local BRAISE = Color3.fromRGB(190, 92, 26)    -- les pépites du bord (sans néon), la poussière aspirée
local CIEL = Color3.fromRGB(22, 26, 70)       -- la nuit qui prend la victime (dans une couleur : jamais rouge)
local BRAS = Color3.fromRGB(96, 168, 226)     -- les étoiles du bord (néon), la poussière
local BLEU = Color3.fromRGB(58, 92, 190)      -- les étoiles proches du noyau (néon)
local ROSE = Color3.fromRGB(196, 62, 140)     -- les nébuleuses (néon)
local NOYAU = Color3.fromRGB(190, 134, 62)    -- les étoiles du noyau (néon)
local LUEUR = Color3.fromRGB(214, 190, 150)   -- les étoiles au coeur du noyau (néon)
local NOIR = Color3.new(0, 0, 0)              -- la bille : néon noir = aucune lumière ni reflet
local BLANC = Color3.new(1, 1, 1)
local HAUT, PI = Vector3.yAxis, math.pi

local AUCUNE = "rbxassetid://0"
local variante = string.match(tostring(script:GetAttribute("Variante") or ""), "Andromeda_(%w+)$")
local function image(nom)
	local p = variante and PEINTURES[variante] and PEINTURES[variante][nom]
	return p and p ~= AUCUNE and p or IMAGES[nom]
end

local function fiche(serie) return (tonumber(serie) or 1) >= M.SERIE_SPECIAL and SPECIAL or NORMAL end
function M.eclat(serie) return fiche(serie).ECLAT end

local B = O.banque("AndromedaFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local NOMS = { "Bille", "Anneau", "Ceinture_1", "Ceinture_2", "Volute_1", "Volute_2", "Etoiles_Coeur", "Etoiles_Bras_1", "Etoiles_Bras_2", "Etoiles_Nebuleuse", "Etoiles_Or" }
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("AndromedaEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("AndromedaEffets", 20) then
		local l = {}
		for nom in pairs(IMAGES) do table.insert(l, image(nom)) end
		pcall(O.precharger, ReplicatedStorage.AndromedaEffets, l)
		pcall(charger)
	end
end)

local function mix(a, b, x) return a + (b - a) * x end
local function aPlat(v) return v * V3(1, 0, 1) end

---------------------------------------------------------------------------
-- LES IMAGES DANS L'ESPACE : une plaque invisible, l'image sur ses deux faces. Vue depuis +Z : X à droite, Y en haut.
-- couches = { { image, couleur, taille (1 = toute la plaque) }... }, de dessous en dessus
---------------------------------------------------------------------------
local function plaque(f, couches)
	local e = { p = O.hote(CFrame.new(f.centre), V3(0.2, 0.2, 0.05), f.dossier), vues = {}, guis = {}, tr = 1, l = 0.2, h = 0.2 }
	e.p.Name = "Plaque_" .. couches[1][1]
	for _, face in ipairs({ Enum.NormalId.Back, Enum.NormalId.Front }) do
		if PLAQUES == "gui" then
			local g = Instance.new("SurfaceGui")
			g.Face = face
			g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
			g.CanvasSize = Vector2.new(1024, 1024)
			g.LightInfluence = 0
			g.Active = false
			g.Enabled = false
			for i, c in ipairs(couches) do
				local x = Instance.new("ImageLabel")
				x.BackgroundTransparency = 1
				x.BorderSizePixel = 0
				x.AnchorPoint = Vector2.new(0.5, 0.5)
				x.Position = UDim2.fromScale(0.5, 0.5)
				x.Size = UDim2.fromScale(c[3] or 1, c[3] or 1)
				x.ZIndex = i
				x.Image, x.ImageColor3, x.ImageTransparency = image(c[1]), c[2], 1
				x.Parent = g
				table.insert(e.vues, x)
			end
			g.Parent = e.p
			table.insert(e.guis, g)
		else
			for i, c in ipairs(couches) do
				local d = Instance.new("Decal")
				d.Texture, d.Color3, d.Face, d.Transparency, d.ZIndex = image(c[1]), c[2], face, 1, i
				d.Parent = e.p
				table.insert(e.vues, d)
			end
		end
	end
	return e
end
-- cf : le plan de l'image (sa face vue est +Z) ; l : sa largeur ; h : sa hauteur (la même sans rien dire)
local function peindre(f, e, cf, l, tr, h)
	if not e then return end
	tr = math.clamp(tr, 0, 1)
	if l < 0.02 then tr = 1 end
	if tr > 0.995 then
		if e.tr < 1 then
			e.tr = 1
			for _, x in ipairs(e.vues) do if PLAQUES == "gui" then x.ImageTransparency = 1 else x.Transparency = 1 end end
			for _, g in ipairs(e.guis) do g.Enabled = false end
		end
		return
	end
	h = h or l
	if math.abs(e.l - l) > 0.003 * l or math.abs(e.h - h) > 0.003 * h then
		e.l, e.h = l, h
		e.p.Size = V3(l, h, 0.05)
	end
	if math.abs(e.tr - tr) > 0.004 then
		if e.tr >= 1 then for _, g in ipairs(e.guis) do g.Enabled = true end end
		e.tr = tr
		for _, x in ipairs(e.vues) do if PLAQUES == "gui" then x.ImageTransparency = tr else x.Transparency = tr end end
	end
	table.insert(f.bulkP, e.p)
	table.insert(f.bulkC, cf)
end
-- face à la caméra, tournée de `a` ; le haut de l'image suit `haut`
local function versCamera(f, p, a, haut)
	local z = f.cam - p
	z = z.Magnitude > 0.05 and z.Unit or -f.away
	local x = (haut or HAUT):Cross(z)
	x = x.Magnitude > 0.02 and x.Unit or f.cote
	return CFrame.fromMatrix(p, x, z:Cross(x), z) * CFrame.Angles(0, 0, a or 0)
end
-- une étoile : un grand éclat d'or, un coeur crème
local function etoile(f) return plaque(f, { { "etoile", AMBRE }, { "etoile", CREME, 0.66 } }) end

-- un objet du modèle, étiré de (kx, ky, kz) dans son repère ; sa taille n'est réécrite que si elle change
local function poser3(f, e, cf, kx, ky, kz)
	local k = V3(math.max(kx, 0.002), math.max(ky, 0.002), math.max(kz, 0.002))
	local R = e.g.rel.Rotation
	if e.k3 == nil or (e.k3 - k).Magnitude > 0.003 * k.Magnitude then
		e.k3 = k
		-- (le maillage peut arriver tourné dans son propre repère : l'étirement est donné dans celui de l'objet)
		local a, b, c = R.RightVector * k, R.UpVector * k, R.LookVector * k
		e.p.Size = V3(math.max(e.g.taille.X * a.Magnitude, 0.01), math.max(e.g.taille.Y * b.Magnitude, 0.01), math.max(e.g.taille.Z * c.Magnitude, 0.01))
	end
	table.insert(f.bulkP, e.p)
	table.insert(f.bulkC, cf * CFrame.new(e.g.rel.Position * k) * R)
end
local function cloner(f, nom, couleur, matiere)
	local e = O.cloner(gab, nom, f.dossier, { Color = couleur, Material = matiere or Enum.Material.Neon, Transparency = 1 })
	table.insert(f.objets, e)
	return e
end
-- transparence d'un objet (écrite seulement si elle change pour de bon)
local function montre(e, tr)
	tr = math.clamp(tr, 0, 1)
	if tr > 0.985 then tr = 1 elseif tr < 0.015 then tr = 0 end
	if math.abs(e.p.Transparency - tr) > 0.008 or (tr ~= e.p.Transparency and (tr == 0 or tr == 1)) then e.p.Transparency = tr end
	return tr < 1
end

---------------------------------------------------------------------------
-- LA PLACE
---------------------------------------------------------------------------
local function rayon(f, p, d, portee)
	local r = workspace:Raycast(p, d * portee, f.params)
	return r and r.Distance or portee
end
-- distance libre à plat autour d'un point, dans 16 directions (la plus petite de deux hauteurs)
local function autourDe(f, p, portee, h)
	local l = {}
	for i = 1, 16 do
		local a = (i - 1) / 16 * 2 * PI
		local d = V3(math.cos(a), 0, math.sin(a))
		l[i] = math.min(rayon(f, p, d, portee), rayon(f, p - HAUT * (h or 1), d, portee))
	end
	return l
end
-- le plus grand rayon d'un cercle de centre c dans le plan (e1, e2), et de quel côté ça bloque
local function rondLibre(f, c, e1, e2, R)
	local mini, pousse = R, Vector3.zero
	for i = 1, 16 do
		local a = (i - 1) / 16 * 2 * PI
		local d = e1 * math.cos(a) + e2 * math.sin(a)
		local l = rayon(f, c, d, R + MARGE) - MARGE
		mini = math.min(mini, l)
		if l < R then pousse = pousse - aPlat(d) * (R - l) end
	end
	return math.max(mini, 0.4), pousse / 4
end
-- un point du corps reste du bon côté des murs, du sol et du plafond
local function borner(f, p)
	local d = aPlat(p - f.H)
	local m = d.Magnitude
	if m > 0.5 then
		local libre = O.libreVers(f.autour, d / m) - 0.45
		if m > libre then p = p - d * (1 - math.max(libre, 0.3) / m) end
	end
	return V3(p.X, math.clamp(p.Y, math.min(f.ySol + 0.12, p.Y + 9), f.yPlafond - 0.2), p.Z)
end

---------------------------------------------------------------------------
-- LA VICTIME
---------------------------------------------------------------------------
-- levée, bras écartés, la tête en arrière, les pieds qui pendent (angles en radians, autour des articulations R15)
local LEVE = {
	Waist = { 0.10, 0, 0 }, Neck = { 0.30, 0, 0 },
	RightShoulder = { 0.12, 0, 1.42 }, LeftShoulder = { 0.12, 0, -1.42 }, RightElbow = { 0.16, 0, 0.06 }, LeftElbow = { 0.16, 0, -0.06 },
	RightWrist = { 0.20, 0, 0 }, LeftWrist = { 0.20, 0, 0 }, RightHip = { 0.06, 0, 0.07 }, LeftHip = { -0.10, 0, -0.07 },
	RightKnee = { -0.30, 0, 0 }, LeftKnee = { -0.12, 0, 0 }, RightAnkle = { -0.55, 0, 0 }, LeftAnkle = { -0.50, 0, 0 },
}
-- dans quel ordre elle devient poussière : des pieds (0) vers la tête (1), et des mains vers les épaules
local ORDRE = {
	Foot = { 0, 0.10 }, LowerLeg = { 0.10, 0.34 }, UpperLeg = { 0.30, 0.56 }, LowerTorso = { 0.54, 0.66 }, UpperTorso = { 0.64, 1.10 },
	Hand = { 0.22, 0.34 }, LowerArm = { 0.32, 0.56 }, UpperArm = { 0.54, 0.90 }, Torso = { 0.54, 1.05 },
}
-- ... et la tête, les épaules et le buste s'effacent ensemble, en lumière (jamais une tête seule en l'air)
local FOND = { Head = { 0.65, 0.80 }, UpperTorso = { 0.67, 0.83 }, UpperArm = { 0.63, 0.78 }, Torso = { 0.67, 0.83 } }

-- EVENT HORIZON : à quel moment chaque bout de membre est pris (0 le premier, 1 le dernier) : { le bout du bas, le bout du haut }. C'est la
-- distance au ventre le long du corps : une main reste dehors quand l'épaule est déjà avalée, et le bras devient un spaghetti
local CHAINE = {
	UpperTorso = { 0.18, 0.20 }, LowerTorso = { 0.26, 0.18 }, Torso = { 0.26, 0.20 }, UpperArm = { 0.48, 0.14 }, LowerArm = { 0.70, 0.48 }, Hand = { 0.80, 0.70 },
	UpperLeg = { 0.60, 0.28 }, LowerLeg = { 0.88, 0.60 }, Foot = { 1, 0.88 }, Head = { 0.24, 0.84 },
}
local MINCE = { Head = 0.74, UpperTorso = 0.62, LowerTorso = 0.58, Torso = 0.6, Hand = 0.55, Foot = 0.6 } -- (sa largeur une fois étiré ; les autres 0,42)
local function sansCote(nom) return (string.gsub(string.gsub(nom, "^Right", ""), "^Left", "")) end

-- chaque membre : p, w0 (sa place au kill), S0 (sa taille), t0 (sa transparence), decals, mesh (les vieux chapeaux : c'est Scale qui compte)
local function membres(f)
	local liste, par = {}, {}
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, S0 = m.p.Size, t0 = m.t0, decals = {}, nom = m.p.Name, suit = m.p.Parent ~= f.modele }
		local sm = m.p:FindFirstChildWhichIsA("SpecialMesh")
		if sm and sm.MeshType == Enum.MeshType.FileMesh then e.maille, e.echelle = sm, sm.Scale end
		e.vetement = m.p:FindFirstChildWhichIsA("WrapLayer") ~= nil -- (un vêtement 3D ne s'étire pas avec le corps : il s'efface)
		par[m.p] = e
		table.insert(liste, e)
	end
	for _, d in ipairs(f.corps.decals) do
		local e = par[d.p.Parent]
		table.insert((e or liste[1]).decals, d)
	end
	f.membres, f.parPiece = liste, par
end
local function tailler(e, S)
	if e.S and (e.S - S).Magnitude < 0.01 then return end
	e.S = S
	if e.maille then
		e.maille.Scale = V3(e.echelle.X * S.X / e.S0.X, e.echelle.Y * S.Y / e.S0.Y, e.echelle.Z * S.Z / e.S0.Z)
	else
		e.p.Size = S
	end
end
local function effacer(e, k) -- k : 0 visible, 1 disparu
	if e.k == k then return end
	e.k = k
	e.p.Transparency = e.t0 + (1 - e.t0) * k
	for _, d in ipairs(e.decals) do d.p.Transparency = d.t0 + (1 - d.t0) * k end
end
local function toutEffacer(f)
	if f.disparu then return end
	f.disparu = true
	for _, e in ipairs(f.membres) do if e.p.Parent then effacer(e, 1) end end
end

-- les articulations R15 : f.ordre = { membre... } parents d'abord (comme FinisherLastTrain)
local function squelette(f)
	local liste, racine = f.membres, nil
	for _, e in ipairs(liste) do if e.nom == "LowerTorso" then racine = e end end
	for _, e in ipairs(liste) do if not racine and (e.nom == "UpperTorso" or e.nom == "Torso") then racine = e end end
	racine = racine or liste[1]
	local joints, paires = {}, {}
	for _, e in ipairs(liste) do
		for _, a in ipairs(e.suit and {} or e.p:GetChildren()) do -- (les membres seulement : un vêtement 3D peut porter des repères du même nom)
			if a:IsA("Attachment") and string.sub(a.Name, -13) == "RigAttachment" then
				local nom = string.sub(a.Name, 1, -14)
				local p = paires[nom]
				if p then
					table.insert(joints, { nom = nom, a = p.e, b = e, ca = p.cf, cb = a.CFrame })
				else
					paires[nom] = { e = e, cf = a.CFrame }
				end
			end
		end
	end
	if #joints < 3 then
		for _, d in ipairs(f.modele:GetDescendants()) do
			if d:IsA("Motor6D") and LEVE[d.Name] and f.parPiece[d.Part0] and f.parPiece[d.Part1] then
				table.insert(joints, { nom = d.Name, a = f.parPiece[d.Part0], b = f.parPiece[d.Part1], ca = d.C0, cb = d.C1 })
			end
		end
	end
	local S = { racine }
	racine.pose = true
	local i = 1
	while S[i] do
		local e = S[i]
		for _, j in ipairs(joints) do
			local autre, c0, c1
			if j.a == e and not j.b.pose then autre, c0, c1 = j.b, j.ca, j.cb elseif j.b == e and not j.a.pose then autre, c0, c1 = j.a, j.cb, j.ca end
			if autre then
				autre.pose, autre.parent, autre.joint, autre.c0, autre.c1inv = true, e, j.nom, c0, c1:Inverse()
				autre.T0 = c0:Inverse() * (e.w0:Inverse() * autre.w0) * c1
				table.insert(S, autre)
			end
		end
		i = i + 1
	end
	-- le reste (cheveux, chapeau, vêtements, arme) suit le membre auquel il est attaché, sinon le plus proche
	local articules = #S
	for _, e in ipairs(liste) do
		if not e.pose then
			local w = e.p:FindFirstChildWhichIsA("Weld")
			local q = w and ((w.Part1 and f.parPiece[w.Part1]) or (w.Part0 and f.parPiece[w.Part0]))
			if not q or q == e or not q.pose then
				local dMin = math.huge
				for k = 1, articules do
					local d = (S[k].w0.Position - e.w0.Position).Magnitude
					if d < dMin then q, dMin = S[k], d end
				end
			end
			e.parent, e.rel = q, q.w0:Inverse() * e.w0
			table.insert(S, e)
		end
	end
	f.ordre, f.racine, f.articules = S, racine, articules
end
-- pose le corps : sa racine, et à quel point il a pris la pose (0 à 1)
local function poser(f, racine, v)
	for _, e in ipairs(f.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			local a, T = LEVE[e.joint], e.T0
			if a and v > 0 then
				local rz = a[3]
				if math.abs(rz) > 1 then rz = math.clamp(rz, -f.ecarte, f.ecarte) end
				T = T:Lerp(CFrame.Angles(a[1], a[2], rz), v)
			end
			e.w = e.parent.w * e.c0 * T * e.c1inv
		else
			e.w = e.parent.w * e.rel
		end
	end
end

---------------------------------------------------------------------------
-- EVENT HORIZON
---------------------------------------------------------------------------
-- la place d'un point du corps dans le tourbillon. Au départ, le plan est celui de l'écran du tueur (debout) ; à la fin, celui du disque.
-- Ce qui est près part le premier et tourne le plus vite : c'est ça qui étire
local function polaire(f, p, n)
	local q = f.plan0:VectorToObjectSpace(p - f.H)
	return { r = math.sqrt(q.X * q.X + q.Y * q.Y), a = math.atan2(q.Y, q.X), c = q.Z, n = n }
end
local function chute(f, t, n)
	local a, b = f.C.ASPIRE[1], f.C.ASPIRE[2]
	local d = b - a
	local u = seg(t, a + d * 0.30 * n, a + d * (0.50 + 0.50 * n))
	local tire = 0.26 * n * n * doux(seg(t, a, a + d * (0.30 + 0.30 * n))) -- (d'abord, le bout s'allonge : la marée)
	return (1 - u * u) * (1 + tire), -f.C.TOURS * 2 * PI * u ^ 1.6 * (1.15 - 0.30 * n), u
end
local function tourbillon(f, t, q)
	local k, tour, u = chute(f, t, q.n)
	local a, r = q.a + tour, q.r * k
	local P = f.plan0:Lerp(f.plan1, doux(u))
	return borner(f, f.H + P:VectorToWorldSpace(V3(r * math.cos(a), r * math.sin(a), q.c * (1 - u) * k))), k, tour, P, u
end
local function aspirer(f, t)
	if t >= f.C.AVALE then
		toutEffacer(f)
		return
	end
	for _, e in ipairs(f.ordre) do
		if e.p.Parent and e.suit and not e.a then
			-- cheveux, chapeau : ils s'étirent avec leur membre
			local q = e.parent
			local k = V3(q.S.X / q.S0.X, q.S.Y / q.S0.Y, q.S.Z / q.S0.Z)
			local R = e.rel.Rotation
			tailler(e, V3(math.max(e.S0.X * (R.RightVector * k).Magnitude, 0.06), math.max(e.S0.Y * (R.UpVector * k).Magnitude, 0.06), math.max(e.S0.Z * (R.LookVector * k).Magnitude, 0.06)))
			e.w = q.w * CFrame.new(e.rel.Position * k) * R
			local trop = (e.w * V3(0, e.S.Y / 2, 0)).Y - f.yPlafond + 0.15
			if trop > 0 then e.w = e.w - HAUT * trop end
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, e.w)
			if e.vetement then effacer(e, seg(t, 0.06, 0.16)) elseif q.k == 1 then effacer(e, 1) end
		elseif e.p.Parent then
			local A, ka, ta, _, ua = tourbillon(f, t, e.a)
			local Z, kz, tz, P, uz = tourbillon(f, t, e.z)
			local d, tour, k = Z - A, (ta + tz) / 2, (ka + kz) / 2
			local L = d.Magnitude
			-- son travers tourne avec lui ; il s'affine en s'étirant
			local base = P * CFrame.Angles(0, 0, tour) * e.rel0
			local y = L > 0.04 and d / L or base.UpVector
			local z = -base.LookVector
			z = z - y * z:Dot(y)
			if z.Magnitude < 0.05 then z = base.RightVector - y * base.RightVector:Dot(y) end
			z = z.Unit
			local fin = math.max(math.clamp(k, 0, 1) ^ 0.35 * mix(1, e.mince, doux(seg(t, f.C.ASPIRE[1], f.C.ASPIRE[1] + 0.30))), 0.12)
			local S = V3(math.max(e.S0.X * fin, 0.06), math.max(L * 1.10 + 0.05, 0.06), math.max(e.S0.Z * fin, 0.06))
			if t < 0.03 then S = e.S0 end
			tailler(e, S)
			e.w = CFrame.fromMatrix((A + Z) / 2, y:Cross(z), y, z)
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, e.w)
			if math.min(ua, uz) >= 0.995 then effacer(e, 1) end
		end
	end
end

local function dessinerTrou(f, t, dt)
	local C = f.C
	aspirer(f, t)
	local s = f.taille
	-- LA BILLE : elle s'ouvre, gonfle un peu à chaque bouchée, rote, et se referme
	local r = BILLE * s * outBack(seg(t, C.OUVRE[1], C.OUVRE[2]), 1.3)
	local bouchees = 0.05 * (pic(t - 0.36, 0.03, 0.08) + pic(t - 0.47, 0.03, 0.08) + pic(t - 0.58, 0.03, 0.08))
	local glou = pic(t - C.AVALE + 0.03, 0.05, 0.16)                       -- (la dernière bouchée)
	local creux = 1 - 0.12 * pic(t - C.AVALE - 0.135, 0.05, 0.07)          -- (elle rote, à 0,835)
	local ferme = seg(t, C.FERME[1], C.FERME[2])
	local gonfle = 1 + 0.14 * pic(t - C.FERME[1] + 0.06, 0.05, 0.06)
	r = r * (1 + bouchees + 0.24 * glou) * creux * gonfle * (1 - in2(ferme))
	local plat = 0.20 * glou
	local visible = t >= C.OUVRE[1] and ferme < 1
	-- ÉQUITÉ : la victime avalée, un adversaire visible juste derrière la bille ? elle devient transparente (regardé dix fois par seconde)
	if visible and t >= C.AVALE - 0.05 and unique(f, "regard", math.floor(t * 10)) then
		f.voulu = O.adversaireDerriere(f, function(p)
			local d, h = p - f.cam, f.H - f.cam
			local u = d:Dot(h) / math.max(d:Dot(d), 0.01)
			return u > 0 and u < 1 and (d * u - h).Magnitude < r + 0.5
		end) and VOILEE or 1
	end
	f.opacite = f.opacite + math.clamp(f.voulu - f.opacite, -8 * dt, 4 * dt)
	montre(f.bille, visible and 1 - f.opacite or 1)
	if visible then poser3(f, f.bille, CFrame.new(f.H), r * (1 + plat * 0.5), r * (1 - plat), r * (1 + plat * 0.5)) end

	-- LE DISQUE : l'image, et de l'or massif par-dessus. Il tourne de plus en plus vite, et finit dans la bille
	local ouvre = outBack(seg(t, C.DISQUE[1], C.DISQUE[2]), 1.1)
	local R = f.disqueR * ouvre * (1 + 0.10 * glou) * (1 - in2(ferme))
	local a = -(6.5 * t + 5.5 * t * t) + 9 * ferme
	local op = seg(t, C.DISQUE[1], C.DISQUE[1] + 0.08) * (1 - seg(ferme, 0.7, 1)) * mix(1, DIGERE, seg(t, C.AVALE - 0.05, C.AVALE + 0.09))
	peindre(f, f.disque, (f.plan1 + f.H) * CFrame.Angles(0, 0, a), 2 * R / 0.96, 1 - op)
	local n = CFrame.fromMatrix(f.H, f.plan1.RightVector, f.plan1.LookVector * -1, -f.plan1.UpVector) -- (le disque à plat : sa normale est +Y)
	local kd = R / 2.15
	for i, c in ipairs(f.or_) do
		local la = ferme < 1 and op > 0.02
		montre(c.e, la and 1 - math.min(op * 1.02, 1) or 1)
		if la then poser3(f, c.e, n * CFrame.Angles(0, a * c.v + i, 0), kd, kd, kd) end
	end
	-- LA LENTILLE : l'anneau de photons et l'arche, toujours face à la caméra
	local nl = -f.plan1.LookVector
	peindre(f, f.lentille, versCamera(f, f.H + (f.cam - f.H).Unit * 0.06, 0, nl), 2 * r * (1 + plat * 0.5) / 0.56, 1 - f.opacite * op * seg(t, 0.10, 0.22) * (1 - seg(ferme, 0.3, 0.9)), 2 * r * (1 - plat) / 0.56)

	-- LA POUSSIÈRE qu'elle avale, puis ce qu'elle renvoie
	for i, tp in ipairs({ 0.08, 0.20, 0.32, 0.44, 0.56 }) do
		if t >= tp and unique(f, "poussiere" .. i, 1) and t < tp + 0.2 then emettre(f.ePoussiere, 4 * f.lod) end
	end
	-- L'ONDE : elle file à plat, à la hauteur de la bille
	local o = seg(t, C.ONDE[1], C.ONDE[2])
	if o > 0 and unique(f, "onde", 1) and t < C.ONDE[2] then emettre(f.eEclats, 10 * f.lod) end
	local ro = mix(0.5, f.ondeR, out3(o))
	peindre(f, f.onde, CFrame.fromMatrix(f.H, f.cote, f.away, HAUT) * CFrame.Angles(0, 0, -0.9 * o), 2 * ro / 0.94, o > 0 and o < 1 and 0.04 + 0.96 * in2(o) or 1)
	-- L'ÉTOILE qui reste
	local e = t - C.ETOILE
	local te = (0.55 + 0.95 * pic(e, 0.05, 0.22) + 0.45 * pic(t - 1.22, 0.05, 0.20)) * seg(e, 0, 0.03) * (1 - in2(seg(t, C.FIN - 0.28, C.FIN - 0.02))) * (1 + 0.13 * math.sin(e * 21))
	peindre(f, f.etoile, versCamera(f, f.H, 0.25 * e), 2.4 * s * te, e > 0 and 0 or 1)
	if f.lum then
		f.lum.Brightness = 0.9 * f.lod * (seg(t, 0.05, 0.3) * (1 - ferme) * (1 + 0.5 * glou) + 1.9 * pic(t - C.FERME[2] + 0.03, 0.03, 0.30))
	end
end

local function preparerTrou(f, posTueur, ecart)
	local C = f.C
	local s = math.clamp((f.haut - f.bas) / 5, 0.75, 1.5)
	f.taille = s
	local torse = f.coeur
	local avance = math.min(DEVANT * s, 0.30 * ecart)
	avance = math.min(avance, rayon(f, torse, -f.away, avance + 0.8) - 0.7)
	f.H = torse - f.away * math.max(avance, 0)
	f.autour = autourDe(f, f.H, 5, 1.2)
	-- les deux plans : debout face au tueur, puis le disque (penché vers le tueur, et de côté)
	f.plan0 = CFrame.fromMatrix(Vector3.zero, f.cote, HAUT, -f.away)
	local n = (HAUT * math.cos(INCLINE) - f.away * math.sin(INCLINE)).Unit
	n = CFrame.fromAxisAngle(-f.away, ROULIS):VectorToWorldSpace(n)
	local x = (f.cote - n * f.cote:Dot(n)).Unit
	f.plan1 = CFrame.fromMatrix(Vector3.zero, x, n:Cross(x), n)
	f.disqueR = math.min(DISQUE * s, 0.62 * math.max(ecart - avance, 1.6), (rondLibre(f, f.H, x, n:Cross(x), DISQUE * s)))
	f.ondeR = math.min(rondLibre(f, f.H, f.cote, f.away, f.vue and ONDE or 2.5), f.vue and ONDE or 2.5)
	-- chaque membre : ses deux bouts dans le tourbillon
	squelette(f)
	for _, e in ipairs(f.ordre) do
		if e.suit and e.parent then
			e.a = nil -- (cheveux, chapeau, vêtement : ils suivent leur membre)
		else
			local h = e.w0.UpVector * (e.S0.Y / 2)
			local c = CHAINE[sansCote(e.nom)]
			local function loin(p) return math.clamp((p - f.coeur).Magnitude / (2.9 * s), 0.2, 1) end
			e.a = polaire(f, e.w0.Position - h, c and c[1] or loin(e.w0.Position - h))
			e.z = polaire(f, e.w0.Position + h, c and c[2] or loin(e.w0.Position + h))
			e.rel0 = f.plan0:Inverse() * e.w0.Rotation
			e.mince = MINCE[sansCote(e.nom)] or 0.42
		end
	end
	f.pointCoupe = f.H
	f.opacite, f.voulu = 1, 1

	f.bille = cloner(f, "Bille", NOIR)
	f.disque = plaque(f, { { "disque", BLANC } })
	f.or_ = { { e = cloner(f, "Anneau", OR, Enum.Material.SmoothPlastic), v = 0.7 }, { e = cloner(f, "Ceinture_1", OR, Enum.Material.SmoothPlastic), v = 1.15 } }
	if f.lod >= 0.7 then table.insert(f.or_, { e = cloner(f, "Ceinture_2", BRAISE, Enum.Material.SmoothPlastic), v = 0.82 }) end
	f.lentille = plaque(f, { { "lentille", BLANC } })
	f.onde = plaque(f, { { "onde", OR } })
	f.etoile = etoile(f)
	local h = O.hote(CFrame.new(f.H), Vector3.one * 0.2, f.dossier)
	local boule = O.hote(CFrame.new(f.H), Vector3.one * math.min(4.4 * s, 2 * f.disqueR + 0.6), f.dossier)
	f.ePoussiere = O.emetteur(boule, {
		Texture = image("etoile"), Color = ColorSequence.new(AMBRE), LightEmission = 0.2, Lifetime = nombre(0.22, 0.34), Speed = nombre(5, 7), Shape = Enum.ParticleEmitterShape.Sphere,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, Size = suite(0, 0.15, 0.3, 0.62, 1, 0.12), Transparency = suite(0, 0.4, 0.3, 0, 1, 0.2),
		RotSpeed = nombre(-200, 200), Rotation = nombre(0, 90),
	})
	f.eEclats = O.emetteur(h, {
		Texture = image("etoile"), Color = ColorSequence.new(AMBRE), LightEmission = 0.2, Lifetime = nombre(0.30, 0.55), Speed = nombre(3, math.clamp(f.ondeR * 1.9, 3.1, 9)), SpreadAngle = Vector2.new(180, 180),
		Drag = 4, Size = suite(0, 0.5, 0.5, 0.3, 1, 0), Transparency = suite(0, 0, 0.7, 0.1, 1, 1), RotSpeed = nombre(-160, 160), Rotation = nombre(0, 90),
	})
	if f.lod >= 0.9 then f.lum = O.lumiereFinisher(f, h, CREME, 10) end
end

---------------------------------------------------------------------------
-- MILKY WAY
---------------------------------------------------------------------------
-- le corps devient poussière : chaque membre se raccourcit par le bout qui part le premier ; là où il finit, la poussière s'envole
local function poudrer(f, t)
	local C = f.C
	if t >= C.ECLAT then
		toutEffacer(f)
		return
	end
	local v = doux(seg(t, C.LEVE[1], C.LEVE[2]))
	local flotte = 0.05 * math.sin((t - 0.3) * 5) * v
	local r0 = f.racine.w0
	local monte = f.leve * v + flotte
	local racine = CFrame.new(r0.Position + HAUT * (monte + f.redresse * v) + f.away * (f.derive * v)) * r0.Rotation:Lerp(f.debout, v)
	poser(f, racine, v)
	-- (en se redressant d'une glissade, ses pieds ne passent pas sous le sol)
	local creve = 0
	for _, e in ipairs(v < 1 and f.ordre or {}) do
		if not e.suit then creve = math.max(creve, f.ySol + 0.1 - (e.w * V3(0, -e.S0.Y / 2, 0)).Y) end
	end
	if creve > 0 and f.bas > f.ySol - 0.6 then
		for _, e in ipairs(f.ordre) do e.w = e.w + HAUT * creve end
	end
	local s = seg(t, C.POUDRE[1], C.POUDRE[2])
	local n = 0
	for _, e in ipairs(f.ordre) do
		if e.p.Parent then
			local x = e.part and seg(s, e.part[1], e.part[2]) or 0
			if e.fond then effacer(e, seg(s, e.fond[1], e.fond[2])) end
			if x >= 1 then
				effacer(e, 1)
			elseif x > 0 then
				local L = math.max(e.S0.Y * (1 - x), 0.05)
				tailler(e, V3(e.S0.X * (1 - 0.25 * x), L, e.S0.Z * (1 - 0.25 * x)))
				e.w = e.w * CFrame.new(0, (e.S0.Y - L) / 2, 0)
				-- le bord : c'est de là que part la poussière
				if n < #f.bords then
					n = n + 1
					f.bords[n].CFrame = CFrame.new(f.hote.CFrame:PointToObjectSpace(e.w * V3(0, -L / 2, 0)))
				end
			end
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, e.w)
		end
	end
	if s > 0 and s < 1 and n > 0 then
		local i = math.floor((t - C.POUDRE[1]) * 22 * f.lod)
		if unique(f, "poudre", i) then
			emettre(f.eBords[i % n + 1], 1)
			if n > 2 then emettre(f.eBords[(i + 1) % n + 1], 1) end
		end
	end
	-- des étoiles s'allument sur elle ; quand le buste s'efface, elles s'envolent
	for i, tp in ipairs({ 0.16, 0.26, 0.36, 0.50, 0.66, 0.82 }) do
		if t >= tp and unique(f, "ciel" .. i, 1) and t < tp + 0.2 then emettre(f.eCiel, 3 * f.lod) end
	end
	for i, tp in ipairs({ 1.04, 1.10, 1.16, 1.22, 1.28 }) do
		if t >= tp and unique(f, "envol" .. i, 1) and t < tp + 0.2 then emettre(f.eEnvol, 4 * f.lod) end
	end
	if f.hCiel then f.hCiel.CFrame = CFrame.new(f.coeur + HAUT * (racine.Position.Y - r0.Position.Y - 0.5) + f.away * (f.derive * v)) end
	-- la nuit la prend, un fil d'or autour
	if f.voile then
		local q = seg(t, 0.10, 0.50)
		local part = 1 - seg(t, C.ECLAT - 0.28, C.ECLAT - 0.12) -- (le corps s'efface un peu avant son voile : on voit partir une nuit, jamais un corps pâle)
		f.voile.FillTransparency = 1 - 0.96 * q * part
		f.voile.OutlineTransparency = 1 - seg(t, 0.05, 0.30) * part
	end
end

-- un rayon de la caméra au point p traverse-t-il la galaxie ?
local function traverse(f, p)
	local d = p - f.cam
	local k = d:Dot(f.n)
	if math.abs(k) < 1e-4 then return false end
	local u = (f.G - f.cam):Dot(f.n) / k
	return u > 0 and u < 1 and (f.cam + d * u - f.G).Magnitude < f.R
end

local function dessinerGalaxie(f, t, dt)
	local C = f.C
	poudrer(f, t)
	-- LE GERME : une étoile s'allume sur son coeur, puis monte devenir le noyau
	local ouvre = seg(t, C.GALAXIE[1], C.GALAXIE[2])
	local repli = seg(t, C.REPLI[1], C.REPLI[2])
	local va = doux(seg(t, 0.90, 1.35))
	local vl = doux(seg(t, C.LEVE[1], C.LEVE[2]))
	local coeur = (f.coeur + HAUT * ((f.leve + f.redresse) * vl) + f.away * (f.derive * vl - 0.62)):Lerp(f.G, va)
	local bat = 0
	for _, b in ipairs(C.BAT) do bat = math.max(bat, pic(t - b, 0.035, 0.15)) end

	-- LES VOLUTES : la poussière monte en hélice autour d'elle, et se verse dans la galaxie
	for i, e in ipairs(f.volutes) do
		local a, b = C.VOLUTE[1] + 0.10 * (i - 1), C.VOLUTE[2]
		local x = seg(t, a, b)
		local la = x > 0 and x < 1
		local op = math.min(seg(t, a, a + 0.14), 1 - seg(t, b - 0.34, b))
		montre(e, la and 1 - op * f.opacite or 1)
		if la then
			local pied, tete = f.yPied + f.leve * 0.7 * x, f.yPied + f.leve + f.stature
			local bas = mix(pied + 0.1, f.G.Y - 0.3, in2(seg(t, a + 0.30, b - 0.10)))
			local haut = math.min(mix(pied + 0.5, math.max(f.G.Y, tete), doux(seg(t, a, a + 0.55))), f.yPlafond - 0.5)
			local verse = in2(seg(t, a + 0.35, b))
			local axe = (V3(f.coeur.X, 0, f.coeur.Z) + f.away * (f.derive * vl)):Lerp(V3(f.G.X, 0, f.G.Z), verse)
			local r = mix(f.voluteR * (1 + 0.10 * (i - 1)), f.R * 0.42, verse) * mix(1, 0.72, doux(seg(t, a + 0.1, a + 0.5)) * (1 - verse))
			poser3(f, e, CFrame.new(axe.X, bas, axe.Z) * CFrame.Angles(0, (i - 1) * 2.6 + 7.5 * (t - a) + 3.5 * (t - a) ^ 2, 0), r, math.max(haut - bas, 0.5), r)
		end
	end

	-- LA GALAXIE : petite et rapide, elle s'ouvre en ralentissant ; ses bras se déroulent. À la fin, elle se referme en tournant plus vite
	local la = t >= C.GALAXIE[1] and repli < 1
	local k = math.max(0.10 + 0.90 * out3(ouvre), 0.05) * (1 + 0.05 * bat) * (1 - 0.93 * in2(repli))
	local tour = f.angle0 - 0.85 * (t - C.GALAXIE[1]) - 6.2 * out3(seg(t, C.GALAXIE[1], 2.05)) - 6.5 * repli ^ 2.2
	local R = f.R * k
	local cadre = CFrame.fromMatrix(f.G, f.e1, f.n, f.e1:Cross(f.n))
	local op = seg(t, C.GALAXIE[1], C.GALAXIE[1] + 0.20) * f.opacite
	for i, z in ipairs(f.zones) do
		local onde = pic(t - C.BAT[1] - z.r * 0.20, 0.05, 0.16)         -- (le battement court vers le bord)
		montre(z.e, la and 1 - op * (1 - 0.25 * seg(repli, 0.6, 1)) or 1)
		if la then
			local retard = z.r * 1.5 * (1 - doux(seg(t, C.GALAXIE[1], 1.90)))
			local kz = R * (1 + 0.05 * onde)
			poser3(f, z.e, cadre * CFrame.Angles(0, tour + retard, 0), kz, f.R * mix(1, f.etire, in2(repli)) * mix(0.4, 1, ouvre), kz)
		end
	end
	local peinte = seg(t, C.GALAXIE[1] + 0.06, C.GALAXIE[1] + 0.42) * (1 - seg(repli, 0.45, 0.95)) * f.opacite
	peindre(f, f.galaxie, cadre * CFrame.Angles(-PI / 2, 0, 0) * CFrame.Angles(0, 0, tour), 2 * R, 1 - peinte)
	-- (à chaque battement, le noyau jette quelques étoiles)
	for i, b in ipairs(C.BAT) do
		if t >= b and unique(f, "bat" .. i, 1) and t < b + 0.2 then emettre(f.ePluie, 5 * f.lod) end
	end

	-- LE COEUR
	local germe = pic(t - C.GERME, 0.10, 0.5)
	local tc = (0.75 + 1.1 * germe) * seg(t, C.GERME, C.GERME + 0.08) * (1 + 0.07 * math.sin(t * 17))
	tc = mix(tc, 2.1 * f.echelle, va) * (1 + 0.85 * bat + 1.5 * pic(t - C.ECLAT + 0.20, 0.07, 0.16)) -- (elle flambe quand le buste s'en va)
	local y = f.G.Y
	-- LE TRAIT : la galaxie repliée file vers le haut ; l'étoile est à sa tête
	local tete = out3(seg(t, C.TRAIT[1], C.TRAIT[2]))
	local queue = in2(seg(t, C.QUEUE[1], C.QUEUE[2]))
	if t >= C.TRAIT[1] then
		y = f.G.Y + f.trait * tete
		-- (l'image s'efface à ses deux bouts : elle dépasse un peu de chaque côté de ce qu'on voit)
		local b = mix(f.G.Y, y, queue)
		local plus = 0.22 * (y - b) + 0.3
		f.a1.CFrame = CFrame.new(f.hote.CFrame:PointToObjectSpace(V3(f.G.X, math.min(y + plus, f.yPlafond - 0.1), f.G.Z)))
		f.a0.CFrame = CFrame.new(f.hote.CFrame:PointToObjectSpace(V3(f.G.X, math.max(b - plus, f.ySol + 0.3), f.G.Z)))
		-- (ce que voit le tueur une fois le trait parti : quelques étoiles d'or qui retombent)
		for i, tp in ipairs({ C.TRAIT[1], C.TRAIT[1] + 0.06 }) do
			if t >= tp and unique(f, "chute" .. i, 1) and t < tp + 0.2 then emettre(f.eChute, 6 * f.lod) end
		end
		tc = 1.5 * f.echelle * (1 + 0.8 * pic(t - C.TRAIT[2] + 0.02, 0.04, 0.16)) * (1 - in2(seg(t, C.SOMMET - 0.20, C.SOMMET - 0.01)))
	elseif repli > 0 then
		tc = tc * (1 + 0.5 * repli)
	end
	tc = math.min(tc, math.max(f.yPlafond - y - 0.1, 0.3) * 1.6) -- (sous un plafond bas)
	local allume = t >= C.TRAIT[1] and queue < 1
	for _, b in ipairs(f.traits) do if b.Enabled ~= allume then b.Enabled = allume end end
	peindre(f, f.etoile, versCamera(f, t >= C.TRAIT[1] and V3(f.G.X, y, f.G.Z) or coeur, 0.3 * t), 1.25 * tc, t >= C.GERME and 0 or 1)
	if f.lum then
		f.hL.CFrame = CFrame.new(coeur)
		f.lum.Brightness = f.lod * (0.5 * seg(t, 0.05, 0.3) + 0.6 * ouvre + 1.3 * bat) * (1 - seg(t, 3.0, 3.3))
	end
	-- ÉQUITÉ : un adversaire visible derrière elle ? elle s'efface à moitié (regardé dix fois par seconde)
	if la and unique(f, "regard", math.floor(t * 10)) then f.voulu = O.adversaireDerriere(f, function(p) return traverse(f, p) end) and VOILEE or 1 end
	f.opacite = f.opacite + math.clamp(f.voulu - f.opacite, -6 * dt, 3 * dt)
end

local function preparerGalaxie(f, posTueur, ecart)
	local C = f.C
	squelette(f)
	f.yPied = f.bas > f.ySol - 0.6 and math.max(f.bas, f.ySol) or f.bas
	-- debout, tournée comme elle l'était
	local r0 = f.racine.w0
	local vers = aPlat(r0.LookVector)
	vers = vers.Magnitude > 0.1 and vers.Unit or -f.away
	f.debout = CFrame.fromMatrix(Vector3.zero, vers:Cross(HAUT), HAUT, -vers)
	-- ses bras : moins écartés près d'un mur
	local autour = autourDe(f, f.coeur + HAUT * 0.4, 5, -1)
	local pres = 1 - seg(ecart, 4, 6.5)                      -- (tueur tout près : elle monte moins et recule plus, sa tête reste dans l'écran)
	f.derive = C.DERIVE + 0.8 * pres
	for i, l in ipairs(autour) do -- (elle ne recule pas dans un mur, même de biais)
		local a = (i - 1) / 16 * 2 * PI
		local k = V3(math.cos(a), 0, math.sin(a)):Dot(f.away)
		if k > 0.15 and l < 4.9 then f.derive = math.clamp((l - 1.9) / k, 0, f.derive) end
	end
	if f.derive > 0.2 and math.min(unpack(autour)) < 4.9 then -- (les murs, vus aussi de là où elle sera)
		for i, l in ipairs(autourDe(f, f.coeur + HAUT * 0.4 + f.away * f.derive, 5, -1)) do autour[i] = math.min(autour[i], l) end
	end
	f.autour = autour
	local epaules = f.debout.RightVector
	local place = math.min(O.libreVers(autour, epaules), O.libreVers(autour, -epaules)) - 0.3
	f.ecarte = math.asin(math.clamp((place - 1.5) / 2.3, 0.04, 0.99))
	-- debout, où sont ses pieds et sa tête ? (elle glissait peut-être)
	poser(f, CFrame.new(r0.Position) * f.debout, 1)
	local b, h = math.huge, -math.huge
	for _, e in ipairs(f.ordre) do
		if not e.suit then b = math.min(b, (e.w * V3(0, -e.S0.Y / 2, 0)).Y) end
		h = math.max(h, (e.w * V3(0, e.S0.Y / 2, 0)).Y)
	end
	f.redresse = math.clamp(f.yPied - b, -1, 3)
	f.stature = h - b + 0.3
	f.leve = math.clamp(f.yPlafond - f.yPied - f.stature - 0.3, 0, mix(LEVEE, 0.8, math.max(0.75 * pres, 1 - seg(f.derive, 0, 1))))
	f.voluteR = math.max(math.min(1.5, (math.min(unpack(autour)) - 0.2) / 1.35), 0.4)
	for _, e in ipairs(f.ordre) do
		local q = e
		while q.suit and q.parent do q = q.parent end
		local cle = sansCote(q.nom)
		e.part, e.fond = ORDRE[cle], FOND[cle]
		if e.suit then -- (cheveux, vêtements : ils s'effacent avec leur membre)
			local o = e.fond or e.part or FOND.Torso
			e.part, e.fond = nil, { math.max(o[2] - 0.24, 0), o[2] - 0.02 }
		elseif not e.part and not e.fond then
			e.fond = FOND.Torso
		end
	end

	-- LA PLACE DE LA GALAXIE : au-dessus des têtes, un peu derrière elle, penchée vers le tueur ; poussée loin des murs, puis réduite
	local R = (GALAXIE.rayon + 0.08 * f.plus) * mix(GALAXIE.pres, 1, seg(ecart, 5, 9))
	if not f.vue then R = CACHEE.rayon end
	local libre = f.yPlafond - 0.4
	local bas = f.yPied + GALAXIE.dessous
	if not f.vue then bas = bas - 1.2 end
	-- un mur juste derrière : elle se redresse devant lui, plus petite et plus basse, comme un tableau (à plat, elle passait au-dessus du tueur)
	local fond = rayon(f, V3(f.coeur.X, math.min(bas + 1, libre - 0.3), f.coeur.Z), f.away, 9)
	local large = seg(fond, 2.5, 7.5)
	local penche, loin = mix(TABLEAU.penche, GALAXIE.penche, large), GALAXIE.recul
	R = mix(math.min(R, TABLEAU.rayon), R, large)
	bas = bas - (1 - seg(fond, 2.2, 4.5)) * (GALAXIE.dessous - TABLEAU.dessous)
	if bas + 2 * R * math.sin(penche) > libre then
		local R2 = math.min(R, 3.6)
		local p2 = math.asin(math.clamp((libre - bas) / (2 * R2), 0, math.sin(penche)))
		if p2 > math.rad(14) then
			R, penche = R2, p2
		else -- (plafond bas : à plat on n'en verrait que la tranche ; petite et de face, à la place où elle flottait)
			R, penche, loin = math.min(R, BASSE.rayon), BASSE.penche, BASSE.recul
			bas = libre - 2 * R * math.sin(penche)
		end
	end
	local y = math.min(bas + R * math.sin(penche), libre - R * math.sin(penche))
	local n = -HAUT * math.cos(penche) - f.away * math.sin(penche)
	local e1 = f.cote
	local recul = math.min(loin, fond - R * math.cos(penche) - 0.4, rayon(f, V3(f.coeur.X, y, f.coeur.Z), f.away, GALAXIE.recul + 0.6) - 0.6)
	local G = V3(f.coeur.X, y, f.coeur.Z) + f.away * math.max(recul, -1.2)
	local r, pousse = rondLibre(f, G, e1, e1:Cross(n), R)
	if r < 2.2 and recul > 0.5 then -- (trop serrée là-bas : juste au-dessus d'elle ?)
		local G2 = V3(f.coeur.X, y, f.coeur.Z)
		local r2, p2 = rondLibre(f, G2, e1, e1:Cross(n), R)
		if r2 > r then G, r, pousse = G2, r2, p2 end
	end
	if r < R - 0.05 and pousse.Magnitude > 0.1 then
		if pousse.Magnitude > 4 then pousse = pousse.Unit * 4 end
		if O.libre(f, G, G + pousse) then
			local r2 = rondLibre(f, G + pousse, e1, e1:Cross(n), R)
			if r2 > r then G, r = G + pousse, r2 end
		end
	end
	f.G, f.R = G, r
	f.echelle = math.clamp(r / 4.4, 0.45, 1)
	f.etire = math.clamp((math.min(f.yPlafond - G.Y, G.Y - f.ySol) - 0.3) / (0.13 * r), 0.5, 5) -- (à la fin, ses étoiles s'étirent en hauteur)
	-- (vue de l'autre côté, on retourne la galaxie : chacun voit sa belle face, et ses bras vont toujours dans le même sens)
	if (f.cam - G):Dot(n) < 0 then n = -n end
	f.n, f.e1 = n, e1
	f.angle0 = 2.3
	f.trait = math.max(math.min(f.vue and TRAIT or CACHEE.trait, rayon(f, G, HAUT, TRAIT + 1) - 0.8), 0)
	f.pointCoupe = f.coeur - f.away * 0.35
	f.opacite, f.voulu = 1, 1

	-- LES OBJETS
	f.volutes = { cloner(f, "Volute_1", BLEU) }
	if f.lod >= 0.7 then table.insert(f.volutes, cloner(f, "Volute_2", NOYAU)) end
	f.zones = { { e = cloner(f, "Etoiles_Coeur", LUEUR), r = 0.05 }, { e = cloner(f, "Etoiles_Bras_2", BRAS), r = 0.70 }, { e = cloner(f, "Etoiles_Bras_1", BLEU), r = 0.30 } }
	if f.lod >= 0.7 then
		table.insert(f.zones, { e = cloner(f, "Etoiles_Nebuleuse", ROSE), r = 0.50 })
		table.insert(f.zones, { e = cloner(f, "Etoiles_Or", NOYAU), r = 0.60 })
	end
	f.galaxie = plaque(f, { { "galaxie", BLANC } })
	f.etoile = etoile(f)
	f.hote = O.hote(CFrame.new(f.coeur), Vector3.one * 0.2, f.dossier)
	local function attache(p)
		local a = Instance.new("Attachment")
		a.CFrame = CFrame.new(f.hote.CFrame:PointToObjectSpace(p))
		a.Parent = f.hote
		return a
	end
	f.bords, f.eBords = {}, {}
	for i = 1, 5 do
		f.bords[i] = attache(f.coeur)
		f.eBords[i] = O.emetteur(f.bords[i], {
			Texture = image("semis"), Color = ColorSequence.new(i % 2 == 0 and OR or BRAS), LightEmission = 0.15, Lifetime = nombre(0.45, 0.65), Speed = nombre(0.6, 1.6), SpreadAngle = Vector2.new(50, 50),
			EmissionDirection = Enum.NormalId.Top, Acceleration = V3(0, 5, 0), Drag = 1, Size = suite(0, 0.7, 0.4, 1.15, 1, 0.5), Transparency = suite(0, 0, 0.6, 0.1, 1, 1),
			Rotation = nombre(0, 360), RotSpeed = nombre(80, 160),
		})
	end
	f.hCiel = O.hote(CFrame.new(f.coeur), V3(1.5, 3.6, 0.6), f.dossier)
	local function semer(hote, props)
		local p = {
			Texture = image("semis"), Color = ColorSequence.new(CREME), LightEmission = 0.3, Lifetime = nombre(0.45, 0.70), Speed = nombre(0, 0), Size = suite(0, 0.2, 0.25, 1.1, 0.7, 1.0, 1, 0.3),
			Transparency = suite(0, 1, 0.2, 0, 0.7, 0, 1, 1), Rotation = nombre(0, 360), RotSpeed = nombre(-20, 20), ZOffset = 1.1,
		}
		for k, v in pairs(props) do p[k] = v end
		return O.emetteur(hote, p)
	end
	f.eCiel = semer(f.hCiel, {})
	f.eEnvol = semer(f.hCiel, { Color = ColorSequence.new(OR), Speed = nombre(1.5, 3.5), SpreadAngle = Vector2.new(40, 40), EmissionDirection = Enum.NormalId.Top, Acceleration = V3(0, 6, 0), ZOffset = 0.2,
		Transparency = suite(0, 0, 0.6, 0.1, 1, 1), Lifetime = nombre(0.35, 0.55) })
	local hG = O.hote(CFrame.new(G), V3(1.6, 1.2, 1.6), f.dossier)
	f.ePluie = semer(hG, { Color = ColorSequence.new(OR), Speed = nombre(0.5, 2), SpreadAngle = Vector2.new(180, 180), Acceleration = V3(0, -5, 0), Drag = 1.5, ZOffset = 0, Lifetime = nombre(0.30, 0.48),
		Transparency = suite(0, 0, 0.5, 0.15, 1, 1), Size = suite(0, 1.3, 1, 0.7) })
	f.eChute = semer(O.hote(CFrame.new(G), V3(0.9, 0.35, 0.9) * math.max(f.R * 0.6, 0.5), f.dossier), {
		Texture = image("etoile"), Color = ColorSequence.new(AMBRE), Speed = nombre(0.5, 2.5), SpreadAngle = Vector2.new(180, 180), Acceleration = V3(0, -5, 0), Drag = 1, ZOffset = 0,
		Lifetime = nombre(0.34, 0.42), Size = suite(0, 0.8 * f.echelle, 0.2, 2.4 * f.echelle, 0.6, 1.7 * f.echelle, 1, 0.1), Transparency = suite(0, 0, 0.8, 0, 1, 0.5), RotSpeed = nombre(-120, 120) })
	-- le trait : un halo de nuit, qui se détache d'un ciel clair, et la lumière dedans
	f.a0, f.a1 = attache(G), attache(G + HAUT)
	f.traits = {}
	for i, c in ipairs({ { BLEU, 1.9, 0.20 }, { CREME, 0.95, 0 } }) do
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = f.a0, f.a1
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = image("trait"), Enum.TextureMode.Stretch, 1, 0
		b.FaceCamera, b.Segments = true, 1
		b.Width0, b.Width1 = c[2] * f.echelle, c[2] * f.echelle * 0.8
		b.Color, b.Transparency = ColorSequence.new(c[1]), suite(0, c[3], 1, c[3])
		b.LightEmission, b.LightInfluence, b.ZOffset = 0, 0, 0.1 * i
		b.Enabled = false
		b.Parent = f.hote
		f.traits[i] = b
	end
	if f.lod >= 0.7 then f.voile = O.voile(f, CIEL, OR) end
	if f.lod >= 0.9 then
		f.hL = O.hote(CFrame.new(f.coeur), Vector3.one * 0.2, f.dossier)
		f.lum = O.lumiereFinisher(f, f.hL, CREME, 11)
	end
end

---------------------------------------------------------------------------
-- LE DÉROULÉ
---------------------------------------------------------------------------
local function jouerSon(f, t)
	if f.son or t > 0.32 or not B.pret(SON[f.C.SON]) then return end
	f.son = B.jouer(SON[f.C.SON], VOLUME[f.C.SON] * f.volume, f.vitesse, f.C.FIN / f.vitesse + 0.5, f.dossier)
	if t > 0.02 then f.son.TimePosition = t end
end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	if t > 0.32 and not f.son and unique(f, "souffle", 1) then
		f.son = B.jouer(O.PSE.WHOOSH, 0.5 * f.volume, 0.7, 3, f.dossier)
	end
	if f.C.special then dessinerGalaxie(f, t, dt) else dessinerTrou(f, t, dt) end
	-- ce qui n'est pas posé à cette image n'est pas là : rien ne traîne au premier appel
	if not f.pret then
		f.pret = true
		for _, e in ipairs(f.objets) do if e.k3 == nil then e.p.Transparency = 1 end end
	end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

local function preparer(f, modele, posTueur)
	f.maj = maj
	f.objets = {}
	f.cam = workspace.CurrentCamera.CFrame.Position
	membres(f)
	f.coeur = f.centre
	for _, e in ipairs(f.membres) do if e.nom == "UpperTorso" or e.nom == "Torso" then f.coeur = e.w0.Position end end
	f.yPlafond = f.centre.Y + O.plafond(f, f.centre, 16)
	f.creux = O.creux(f, V3(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)
	f.vue = O.libre(f, f.cam, f.coeur)                       -- (équité) cet écran voit-il la victime ?
	local ecart = typeof(posTueur) == "Vector3" and aPlat(posTueur - f.centre).Magnitude or 5
	if f.C.special then preparerGalaxie(f, posTueur, ecart) else preparerTrou(f, posTueur, ecart) end
	O.retenir(f)
	-- là où la lame du tueur passe (ArenaJeu cale sa coupe sur cet attribut). Elle ne coupe rien
	pcall(function() modele:SetAttribute("CoupeCouteau", f.pointCoupe) end)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherAndromeda", fiche(serie), modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, err = pcall(preparer, f, modele, posTueur)
	if not ok then -- (rien ne reste derrière ; Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		error(err, 0)
	end
	jouerSon(f, 0)
	return f
end

return M
