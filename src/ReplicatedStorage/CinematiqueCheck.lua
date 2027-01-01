--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : LE CHECK SIGNATURE (ModuleScript ReplicatedStorage.« CinematiqueCheck », lu par
	CinematiqueChoregraphie). 2027-01-01, demande du user : « pas un simple check parfait mais un check beaucoup plus stylé et
	+ d'aura, qui dure + longtemps, hyper satisfaisant, avec des plans zoomés, et à la fin : le check parfait ».

	La PARTITION du long check des deux premiers, juste AVANT le check parfait (qui reste dans CinematiqueChoregraphie).
	Tout est posé sur la musique de fin (« +100k AURA PHONK », 128 BPM mesurés à l'AudioAnalyzer) : le check parfait tombe
	sur le DROP, et chaque contact tombe sur un kick ou un clap du morceau. L'instant 0 = le drop ; on compte en TEMPS
	(0,46875 s) : -16 = premier kick (les deux premiers se touchent la main), -2,5 = la basse se coupe (ils chargent).

	  -16 / -15,5   claque main droite, puis revers          -9      les mains glissent et se lâchent
	  -15 / -14,5   claque main gauche, puis revers          -8,5/-8 poing sur poing (le 1er dessus, puis le 2e)
	  -14           les deux mains                           -7      POING CONTRE POING : explosion
	  -13,5 / -13   par-dessus, par-dessous                  -6      un tour complet sur soi-même
	  -12           LA PRISE DE MAIN                         -5/-4,5 avant-bras contre avant-bras, droit puis gauche
	  -11           épaule contre épaule                     -4/-3   main tout en haut, main tout en bas
	  -10,5 / -10   deux tapes dans le dos                   -2,5    ils reculent et chargent (plus de basse)
	                                                          0      saut, CHECK PARFAIT sur le drop

	Données et calculs PURS (aucune instance). Repère d'un rôle : X = vers l'autre, Y = haut, Z = à SA droite ; origine =
	au milieu des deux, à hauteur d'épaule ; unité = la longueur du plus petit des deux bras. Comme les deux sont
	face à face (demi-tour autour de la verticale), la même clé donnée aux deux les fait se toucher au centre EXACTEMENT.
]]

local Check = {}

Check.TEMPS = 0.46875 -- s : un temps de la musique (128 BPM)
Check.PREMIER = -16   -- le premier contact

-- LES CONTACTS : b = instant (temps) ; sorte (effets et sons) ; force 0..1 ; h = hauteur du contact ; z = décalage
-- vers la droite du 1er ; n = axe de l'anneau de lumière (repère du 1er) ; arret = durée (temps) pendant laquelle le
-- geste reste « collé » à l'impact avant de rattraper la musique (coupe de vitesse, comme dans les edits)
local V = Vector3.new
Check.COUPS = {
	{ b = -16.0, sorte = "claque", force = 0.45, h = -0.28, n = V(0, 0, 1), arret = 0.25 },
	{ b = -15.5, sorte = "revers", force = 0.40, h = -0.26, n = V(0, 0, 1), arret = 0.25 },
	{ b = -15.0, sorte = "claque", force = 0.50, h = -0.28, n = V(0, 0, 1), arret = 0.25 },
	{ b = -14.5, sorte = "revers", force = 0.45, h = -0.26, n = V(0, 0, 1), arret = 0.25 },
	{ b = -14.0, sorte = "double", force = 0.60, h = 0.02, n = V(1, 0, 0), arret = 0.25 },
	{ b = -13.5, sorte = "claque", force = 0.50, h = -0.50, n = V(0, 1, 0), arret = 0.25 },
	{ b = -13.0, sorte = "claque", force = 0.55, h = -0.50, n = V(0, 1, 0), arret = 0.3 },
	{ b = -12.0, sorte = "prise", force = 0.85, h = -0.02, n = V(0, 0, 1), arret = 0.75 },
	{ b = -11.0, sorte = "epaule", force = 0.75, h = -0.05, n = V(1, 0, 0), arret = 0.45 },
	{ b = -10.5, sorte = "tape", force = 0.30, h = 0.05, n = V(1, 0, 0) },
	{ b = -10.0, sorte = "tape", force = 0.35, h = 0.05, n = V(1, 0, 0) },
	{ b = -9.0, sorte = "glisse", force = 0.35, h = -0.15, n = V(0, 0, 1) },
	{ b = -8.5, sorte = "poing", force = 0.50, h = -0.28, n = V(0, 1, 0), arret = 0.25 },
	{ b = -8.0, sorte = "poing", force = 0.55, h = -0.28, n = V(0, 1, 0), arret = 0.25 },
	{ b = -7.0, sorte = "explosion", force = 1.00, h = -0.06, n = V(1, 0, 0), arret = 0.8 },
	{ b = -5.0, sorte = "bras", force = 0.70, h = 0.10, n = V(0, 0, 1), arret = 0.25 },
	{ b = -4.5, sorte = "bras", force = 0.70, h = 0.10, n = V(0, 0, 1), arret = 0.25 },
	{ b = -4.0, sorte = "claque", force = 0.65, h = 0.60, n = V(1, 0, 0), arret = 0.3 },
	{ b = -3.0, sorte = "claque", force = 0.80, h = -0.55, n = V(1, 0, 0), arret = 0.3 },
}

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function clamp01(x) return math.clamp(x, 0, 1) end
local function seg(x, a, b) return clamp01((x - a) / (b - a)) end
local function lisse(u) return u * u * (3 - 2 * u) end
local function A(x, y, z) return CFrame.Angles(x or 0, y or 0, z or 0) end

-- indice i tel que liste[i].b <= b < liste[i + 1].b
local function intervalle(liste, b)
	local i = 1
	while i < #liste - 1 and b >= liste[i + 1].b do i += 1 end
	return i
end

-- courbe de Hermite entre deux clés (pentes m0, m1 en valeur par temps)
local function hermite(v0, v1, m0, m1, d, u)
	local u2, u3 = u * u, u * u * u
	return v0 * (2 * u3 - 3 * u2 + 1) + m0 * (d * (u3 - 2 * u2 + u)) + v1 * (3 * u2 - 2 * u3) + m1 * (d * (u3 - u2))
end

-- piste de nombres { { b, v }, ... } : passe par toutes les clés, jamais au-delà d'une extrémité (pas de rebond parasite)
local function piste(liste, b)
	local n = #liste
	if b <= liste[1][1] then return liste[1][2] end
	if b >= liste[n][1] then return liste[n][2] end
	local i = 1
	while i < n - 1 and b >= liste[i + 1][1] do i += 1 end
	local function pente(k)
		if k <= 1 or k >= n then return 0 end
		local g = (liste[k][2] - liste[k - 1][2]) / (liste[k][1] - liste[k - 1][1])
		local d = (liste[k + 1][2] - liste[k][2]) / (liste[k + 1][1] - liste[k][1])
		if g * d <= 0 then return 0 end
		return 2 * g * d / (g + d) -- moyenne harmonique : monotone
	end
	local d = liste[i + 1][1] - liste[i][1]
	return hermite(liste[i][2], liste[i + 1][2], pente(i), pente(i + 1), d, (b - liste[i][1]) / d)
end

-- le geste « colle » à l'impact puis rattrape la musique avant le contact suivant
function Check.colle(b)
	for _, c in ipairs(Check.COUPS) do
		if c.arret and b >= c.b and b < c.b + c.arret then
			local u = (b - c.b) / c.arret
			local s0, s1 = 0.12, 1.25
			return c.b + c.arret * (((s0 + s1 - 2) * u + (3 - 2 * s0 - s1)) * u + s0) * u
		end
	end
	return b
end

---------------------------------------------------------------------------
-- LE CORPS (pistes communes aux deux ; I = l'instant du check parfait)
---------------------------------------------------------------------------
local I = 1e3 -- remplacé par plan.check.I
local CORPS = {
	-- distance au centre, en plus de la place normale (unité : longueur du bras ; négatif = plus près)
	loin = { { -16.4, 0.04 }, { -16, 0 }, { -14.4, 0.02 }, { -14, -0.06 }, { -13.5, 0 }, { -13, 0 }, { -12.45, 0.16 }, { -12, 0.02 }, { -11.45, 0.08 },
		{ -9.5, -0.10 }, { -9, 0.06 }, { -8.5, 0 }, { -8, 0 }, { -7.4, 0.20 }, { -7, 0 }, { -6.5, 0.24 }, { -5.5, 0.16 }, { -5, -0.16 },
		{ -4.5, -0.16 }, { -4.2, 0 }, { -4, -0.24 }, { -3.5, 0 }, { -3, -0.16 } },
	-- buste penché vers l'avant (rad)
	penche = { { -17, 0 }, { -16, 0.09 }, { -15, 0.09 }, { -14.4, -0.03 }, { -14, 0.10 }, { -13.5, 0.20 }, { -13, 0.22 }, { -12.45, -0.12 }, { -12, 0.10 },
		{ -11.45, -0.08 }, { -11, 0.20 }, { -10, 0.17 }, { -9.4, -0.10 }, { -8.5, 0.10 }, { -8, 0.12 }, { -7.4, -0.10 }, { -7, 0.16 }, { -6.5, -0.26 },
		{ -6, 0.05 }, { -5.5, 0 }, { -5, 0.10 }, { -4.5, 0.10 }, { -4.2, -0.05 }, { -4, 0.04 }, { -3.5, -0.06 }, { -3, 0.16 }, { -2.5, 0.08 },
		{ -2.1, 0.30 }, { -0.95, 0.40 } },
	-- buste tourné : positif = vers sa gauche (épaule droite en avant)
	torsion = { { -17, 0 }, { -16.5, -0.40 }, { -16, 0.28 }, { -15.75, 0.42 }, { -15.5, 0.20 }, { -15, -0.28 }, { -14.75, -0.42 }, { -14.5, -0.20 }, { -14, 0 },
		{ -13.5, 0.32 }, { -13, -0.32 }, { -12.45, -0.50 }, { -12, 0.30 }, { -11.45, 0.10 }, { -11, 0.42 }, { -10, 0.38 }, { -9.4, 0 }, { -9, -0.22 },
		{ -8.5, 0.22 }, { -8, 0.22 }, { -7.4, -0.60 }, { -7, 0.46 }, { -6.5, -0.15 }, { -6, 0 }, { -5.3, -0.35 }, { -5, 0.35 }, { -4.5, -0.35 },
		{ -4.2, -0.20 }, { -4, 0.34 }, { -3.5, -0.42 }, { -3, 0.38 }, { -2.5, -0.1 }, { -2.1, -0.55 }, { -0.95, -0.68 } },
	-- tout le corps pivote avec le bras qui frappe (rad, vers sa gauche)
	pivot = { { -17, 0 }, { -16.5, -0.20 }, { -16, 0.30 }, { -15.5, 0.38 }, { -15, -0.30 }, { -14.5, -0.38 }, { -14, 0 }, { -13.5, 0.22 }, { -13, -0.22 },
		{ -12.45, -0.25 }, { -12, 0.20 }, { -11.45, 0 }, { -9, 0 }, { -8.5, 0.15 }, { -8, 0.15 }, { -7.4, -0.30 }, { -7, 0.25 }, { -6.5, 0 }, { -5.2, 0 }, { -5, 0.25 },
		{ -4.5, -0.25 }, { -4, 0.25 }, { -3.5, -0.25 }, { -3, 0.25 }, { -2.5, 0 }, { -2.1, -0.15 }, { -0.95, -0.20 }, { I, 0 } },
	-- genoux pliés
	flex = { { -17, 0.1 }, { -16, 0.45 }, { -14.4, 0.25 }, { -14, 0.5 }, { -13.5, 0.85 }, { -13, 0.95 }, { -12.45, 0.2 }, { -12, 0.6 }, { -11.45, 0.25 },
		{ -11, 0.55 }, { -10, 0.45 }, { -9.4, 0.2 }, { -8.5, 0.55 }, { -8, 0.65 }, { -7.4, 0.55 }, { -7, 0.7 }, { -6.5, 0.15 }, { -6.2, 0.9 }, { -5.9, 0.2 },
		{ -5.5, 0.5 }, { -5, 0.7 }, { -4.5, 0.7 }, { -4.25, 0.8 }, { -4, 0 }, { -3.6, 0.4 }, { -3, 1.3 }, { -2.6, 0.4 }, { -2.1, 1.5 }, { -0.95, 2.0 } },
	-- jambe droite devant (positif) ou derrière (négatif)
	fente = { { -17, 0 }, { -16.2, 0.25 }, { -12.5, 0.15 }, { -12, 0.5 }, { -11, 0.6 }, { -9.4, 0.3 }, { -7.4, 0.1 }, { -7, 0.65 }, { -6.3, 0.1 }, { -5.5, 0 },
		{ -5, 0.45 }, { -4.5, 0.2 }, { -4, 0.3 }, { -3, 0.6 }, { -2.5, 0 }, { -2.1, -0.75 }, { -0.95, -0.95 } },
	-- petits sauts (studs) : le tour sur soi-même, la main tout en haut
	saut = { { -6.15, 0 }, { -5.85, 0.55 }, { -5.5, 0 }, { -4.25, 0 }, { -4, 0.35 }, { -3.75, 0 } },
	-- pas de côté (vers sa droite) : les deux bras qui frappent se retrouvent face à face, bien tendus (et à l'épaule, les
	-- deux têtes ne se touchent pas)
	cote = { { -17, 0 }, { -16.3, -0.36 }, { -15.5, -0.36 }, { -15, 0.36 }, { -14.5, 0.36 }, { -14, 0 }, { -13.5, -0.34 }, { -13, 0.34 }, { -12.2, -0.34 },
		{ -11.5, -0.34 }, { -11, -0.36 }, { -10, -0.36 }, { -9.4, -0.30 }, { -7, -0.42 }, { -6.4, -0.1 }, { -5.5, 0 }, { -5, -0.30 }, { -4.5, 0.30 }, { -4, -0.30 },
		{ -3, -0.30 } },
	-- le tour sur soi-même (rad, vers sa gauche)
	tour = { { -6.15, 0 }, { -5.2, 2 * math.pi } },
	-- tête : hochement (positif = menton levé) et inclinaison (positif = vers sa gauche)
	tete = { { -17, 0 }, { -16.6, 0.16 }, { -16, -0.14 }, { -14, 0 }, { -13.5, -0.25 }, { -13, -0.25 }, { -12.4, 0.15 }, { -12, -0.10 }, { -11, 0.05 }, { -9.4, 0.12 },
		{ -8.5, -0.20 }, { -8, -0.20 }, { -7, -0.05 }, { -6.5, 0.28 }, { -6, 0 }, { -4.2, 0.1 }, { -4, 0.35 }, { -3, -0.30 }, { -2.1, -0.06 }, { -0.95, -0.10 } },
	penchee = { { -11.5, 0 }, { -11, 0.26 }, { -10, 0.22 }, { -9.5, 0 } },
}

-- renvoie les valeurs du corps à l'instant b
local function valeurs(b)
	local v = {}
	for nom, liste in pairs(CORPS) do v[nom] = piste(liste, b) end
	-- ils bougent sur la musique : un petit rebond des genoux à chaque temps
	local groove = seg(b, -17, -16) * (1 - seg(b, -2.9, -2.5))
	v.flex += 0.16 * groove * (0.5 + 0.5 * math.cos(2 * math.pi * b))
	-- pendant la charge, tout le corps tremble de plus en plus
	v.tremble = seg(b, -2.1, -0.95) * (1 - seg(b, -0.9, -0.75))
	return v
end

---------------------------------------------------------------------------
-- LES MAINS
--   rep "axe"   : p dans le repère du rôle (origine au centre, à hauteur d'épaule) ;
--   rep "corps" : p à partir de SON épaule, axes de son buste (Z = vers l'extérieur) ;
--   rep "autre" : p dans le buste de l'AUTRE (studs, en demi-tailles) : les tapes dans le dos
--   n = la paume regarde vers n ; f = les doigts pointent vers f ; c = ce qui touche ; mode "coup" (arrive vite, s'arrête net)
--   ou "tenu" (ne bouge plus)
---------------------------------------------------------------------------
local function axe(b, p, n, f, c, mode, pole) return { b = b, rep = "axe", p = p, n = n, f = f, c = c, mode = mode, pole = pole } end
local function corps(b, p, n, f, mode, pole) return { b = b, rep = "corps", p = p, n = n, f = f, mode = mode, pole = pole } end
local function autre(b, p, n, f, mode) return { b = b, rep = "autre", p = p, n = n, f = f, mode = mode } end

local GAUCHE, DROITE, AVANT, HAUT, BAS = V(0, 0, -1), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), V(0, -1, 0)
local ECARTE = V(-0.25, -0.60, 0.75) -- coude vers le bas ET vers l'extérieur

-- bras bas, coudes un peu pliés : le bras qui attend ne cache rien (Z = vers l'extérieur ; la paume regarde vers l'intérieur)
local function garde(b, mode) return corps(b, V(0.16, -0.84, 0.10), V(0, 0, -1), V(0.7, -0.7, -0.1), mode) end
local function serre(b) return corps(b, V(0.40, -0.34, -0.30), V(-0.5, 0, -0.8), V(0.3, 0.8, -0.5)) end

local function mainDroite(role)
	local un = role == 1
	local t = {
		garde(-17.2),
		axe(-16.5, V(-0.50, -0.10, 0.62), V(0.3, 0, -1), V(0.9, 0.3, 0.4)),
		axe(-16, V(0, -0.28, 0), GAUCHE, V(0.95, 0.3, 0), "paume", "coup"),
		axe(-15.76, V(-0.50, -0.30, -0.20), GAUCHE, V(0.95, 0.3, 0)),
		axe(-15.5, V(0, -0.26, 0), GAUCHE, V(0.95, 0.3, 0), "dos", "coup"),
		axe(-15.2, V(-0.48, -0.20, 0.34), GAUCHE, V(0.9, 0.4, 0)),
		garde(-14.85),
		axe(-14.35, V(-0.58, -0.02, 0.42), AVANT, V(0.1, 1, 0)),
		axe(-14, V(0, 0.02, 0.42), AVANT, HAUT, "paume", "coup"),
		axe(-13.75, V(-0.36, un and 0.10 or -0.45, 0.25), un and BAS or HAUT, AVANT),
		axe(-13.5, V(0, -0.50, 0), un and BAS or HAUT, V(1, un and -0.1 or 0.1, 0), "paume", "coup"),
		axe(-13.25, V(-0.42, -0.50, 0.28), un and BAS or HAUT, AVANT),
		axe(-12.45, V(-0.62, 0.34, 0.66), V(0.4, 0, -1), V(0.1, 1, 0.2)),
		axe(-12, V(0, -0.02, 0), GAUCHE, V(0.62, 0.78, 0), "paume", "coup"),
		axe(-11.5, V(0, 0.02, 0), GAUCHE, V(0.5, 0.86, 0), "paume", "tenu"),
		axe(-11, V(0, -0.40, 0), GAUCHE, V(0.3, 0.95, 0), "paume", "tenu"),
		axe(-10, V(0, -0.40, 0), GAUCHE, V(0.3, 0.95, 0), "paume", "tenu"),
		axe(-9.5, V(0, -0.18, 0), GAUCHE, V(0.8, 0.5, 0), "paume", "tenu"),
		axe(-9.1, V(0, -0.15, 0), GAUCHE, V(1, 0.15, 0), "paume"),
		axe(-8.9, V(-0.34, -0.15, 0.04), GAUCHE, AVANT),
		-- poing sur poing : le 1er tape dessus, puis le 2e (coude écarté : le plus petit frappe par-dessus sans que son bras se retourne)
		axe(-8.72, V(-0.10, un and 0.16 or -0.46, 0.02), GAUCHE, AVANT, nil, nil, ECARTE),
		axe(-8.5, V(0, -0.28, 0), GAUCHE, AVANT, un and "dessus" or "dessous", "coup", ECARTE),
		axe(-8.25, V(-0.34, un and -0.46 or 0.14, 0.06), GAUCHE, AVANT, nil, nil, ECARTE),
		axe(-8, V(0, -0.28, 0), GAUCHE, AVANT, un and "dessous" or "dessus", "coup", ECARTE),
		axe(-7.78, V(-0.32, -0.22, 0.10), GAUCHE, AVANT, nil, nil, ECARTE),
		axe(-7.38, V(-0.95, -0.12, 0.42), GAUCHE, V(1, 0, -0.15), nil, nil, V(-0.9, 0.1, 0.5)),
		axe(-7, V(0, -0.06, 0), GAUCHE, AVANT, "poing", "coup"),
		axe(-6.5, V(-0.62, 0.52, 0.62), AVANT, V(0, 1, 0.3)),
		serre(-6.1), serre(-5.5),
		corps(-5.22, V(0.10, 0.02, 0.62), V(0, 0, -1), V(0.3, 0.9, 0.2)),
		axe(-5, V(0, 0.10, 0), GAUCHE, V(0.12, 1, 0), "bras", "coup", V(0.1, -1, 0.15)),
		axe(-4.72, V(-0.46, 0.20, 0.22), GAUCHE, V(0.1, 1, 0)),
		axe(-4.3, V(-0.58, 0.10, 0.52), AVANT, HAUT),
		axe(-4, V(0, 0.60, 0), AVANT, HAUT, "paume", "coup"),
		axe(-3.72, V(-0.52, 0.62, 0.40), AVANT, V(-0.2, 1, 0)),
		axe(-3.4, V(-0.90, -0.15, 0.62), V(0.8, -0.5, 0), V(-0.3, -0.9, 0)),
		axe(-3, V(0, -0.55, 0), AVANT, V(0.1, -1, 0), "paume", "coup"),
		axe(-2.75, V(-0.48, -0.52, 0.28), AVANT, V(0.3, -1, 0)),
		-- la charge : le bras armé loin derrière
		corps(-2.1, V(-0.55, 0.16, 0.50), V(0.9, 0, -0.3), V(-0.2, 1, 0.1), nil, V(-0.5, -0.5, 0.9)),
		corps(-0.95, V(-0.64, 0.20, 0.52), V(0.9, 0, -0.3), V(-0.25, 1, 0.1), nil, V(-0.5, -0.5, 0.9)),
		{ b = I, rep = "final", c = "paume", n = AVANT, f = HAUT, mode = "coup" }, -- LE CHECK PARFAIT (place exacte : CinematiqueChoregraphie)
	}
	return t
end

local function mainGauche(role)
	local un = role == 1
	return {
		garde(-17.2), garde(-15.95),
		axe(-15.45, V(-0.50, -0.10, -0.62), V(0.3, 0, 1), V(0.9, 0.3, -0.4)),
		axe(-15, V(0, -0.28, 0), DROITE, V(0.95, 0.3, 0), "paume", "coup"),
		axe(-14.76, V(-0.50, -0.30, 0.20), DROITE, V(0.95, 0.3, 0)),
		axe(-14.5, V(0, -0.26, 0), DROITE, V(0.95, 0.3, 0), "dos", "coup"),
		axe(-14.25, V(-0.50, -0.06, -0.42), V(0.9, 0, 0.3), V(0.3, 1, 0)),
		axe(-14, V(0, 0.02, -0.42), AVANT, HAUT, "paume", "coup"),
		axe(-13.7, V(-0.42, -0.10, -0.42), AVANT, V(0.5, 0.8, 0)),
		axe(-13.28, V(-0.36, un and -0.45 or 0.10, -0.25), un and HAUT or BAS, AVANT),
		axe(-13, V(0, -0.50, 0), un and HAUT or BAS, V(1, un and 0.1 or -0.1, 0), "paume", "coup"),
		axe(-12.72, V(-0.44, -0.45, -0.30), un and HAUT or BAS, AVANT),
		garde(-12.3), garde(-11.5),
		corps(-11.2, V(0.55, 0.02, 0.45), V(0.3, 0, -1), V(0.9, 0.2, 0.3)),
		-- deux tapes dans le dos de l'autre (sur son épaule droite)
		autre(-10.95, V(0.62, 1.05, 0.9), V(-1, -0.3, 0), V(0.6, -0.5, 0.3)),
		autre(-10.72, V(0.58, 0.95, 1.55), V(-1, -0.2, 0), V(0.5, -0.7, 0.3)),
		autre(-10.5, V(0.55, 0.80, 1.08), V(-1, -0.2, 0), V(0.5, -0.7, 0.3), "coup"),
		autre(-10.25, V(0.58, 0.95, 1.60), V(-1, -0.2, 0), V(0.5, -0.7, 0.3)),
		autre(-10, V(0.55, 0.80, 1.08), V(-1, -0.2, 0), V(0.5, -0.7, 0.3), "coup"),
		corps(-9.5, V(0.45, 0.05, 0.40), V(0.3, 0, -1), V(0.9, 0.3, 0.2)),
		garde(-9), garde(-7.8),
		corps(-7.38, V(0.40, -0.62, 0.05), V(0, 0, -1), V(0.9, 0, 0)),
		corps(-7, V(-0.20, -0.72, 0.22), V(0, 0, -1), V(0.6, -0.5, 0)),
		axe(-6.5, V(-0.62, 0.52, -0.62), AVANT, V(0, 1, -0.3)),
		serre(-6.1), serre(-5.5),
		corps(-5, V(-0.05, -0.50, 0.25), V(0, 0, -1), V(0.7, 0.5, 0)),
		corps(-4.76, V(0.05, 0.02, 0.62), V(0, 0, -1), V(0.3, 0.9, 0.2)),
		axe(-4.5, V(0, 0.10, 0), DROITE, V(0.12, 1, 0), "bras", "coup", V(0.1, -1, 0.15)),
		axe(-4.22, V(-0.50, 0.05, -0.34), DROITE, V(0.5, 0.9, 0)),
		garde(-3.8), corps(-3, V(-0.35, -0.60, 0.30), V(0, 0, -1), V(-0.2, -0.9, 0)),
		-- la charge : la main gauche vise l'autre
		corps(-2.1, V(0.84, 0.02, -0.06), V(0, -0.6, -0.6), V(1, 0.1, 0)),
		corps(-0.95, V(0.88, 0.06, -0.08), V(0, -0.6, -0.6), V(1, 0.1, 0)),
		corps(I, V(0.05, -0.92, 0.15), V(0, 0, -1), V(0.1, -1, 0)),
	}
end

---------------------------------------------------------------------------
-- PRÉPARER (une fois par scène) : places, clés en monde, points de contact
--   o = { fk, piedBas, ikBras, corpsFinal(role) -> Ts, pos du check parfait } fournis par CinematiqueChoregraphie
---------------------------------------------------------------------------
local RECUL_ELAN = 1.35  -- studs : le pas en arrière avant le saut
local DEPART = 2.9       -- studs : d'où ils arrivent
local MARCHE0 = 0.25     -- s : ils se mettent en marche

-- angles du corps (sans les bras) ; renvoie Ts
local function articulations(v, role, b, o)
	local Ts = {}
	local trem = v.tremble * 0.012 * math.sin(b * 61 + role * 2)
	Ts.Root = A(-v.penche * 0.55 + trem, 0, 0)
	Ts.Waist = A(-v.penche * 0.45 - trem, v.torsion, 0)
	Ts.Neck = A(v.penche * 0.85 + v.tete, -v.torsion * 0.85, v.penchee)
	local fx, fe = v.flex, v.fente
	local avD, avG = math.max(0, fe), math.max(0, -fe)
	Ts.RightHip = A(0.42 * fe + 0.28 * fx + 0.1 * avD, 0, 0.07)
	Ts.LeftHip = A(-0.42 * fe + 0.28 * fx + 0.1 * avG, 0, -0.07)
	Ts.RightKnee = A(-0.52 * fx - 0.25 * avD - 0.45 * avG, 0, 0)
	Ts.LeftKnee = A(-0.52 * fx - 0.25 * avG - 0.45 * avD, 0, 0)
	Ts.RightAnkle = A(0.24 * fx - 0.30 * fe + 0.25 * avG, 0, -0.07)
	Ts.LeftAnkle = A(0.24 * fx + 0.30 * fe + 0.25 * avD, 0, 0.07)
	return Ts
end

local function depuisRole(s, p) return V(-s * p.X, p.Y, -s * p.Z) end -- repère du rôle -> repère du lieu

-- orientation de la main (repère de la pièce) : paume vers n, doigts vers f
local function orienter(cote, n, f)
	n = n.Unit
	local fp = f - n * f:Dot(n)
	if fp.Magnitude < 1e-3 then fp = V(0, 1, 0) - n * n.Y end
	if fp.Magnitude < 1e-3 then fp = V(1, 0, 0) - n * n.X end
	fp = fp.Unit
	local X, Y = n * (-cote), -fp
	return CFrame.fromMatrix(Vector3.zero, X, Y, X:Cross(Y))
end

-- le point de la main (ou de l'avant-bras) qui touche, dans le repère de la main
local function pointContact(rig, cote, c)
	local nom = cote == 1 and "Right" or "Left"
	local m = rig.tailles[nom .. "Hand"]
	if c == "paume" then return V(-cote * m.X / 2, -m.Y * 0.1, 0)
	elseif c == "dos" then return V(cote * m.X / 2, -m.Y * 0.1, 0)
	elseif c == "poing" then return V(0, -m.Y / 2, 0)
	elseif c == "dessus" then return V(0, 0, m.Z / 2)
	elseif c == "dessous" then return V(0, 0, -m.Z / 2)
	elseif c == "bras" then
		local av = rig.tailles[nom .. "LowerArm"]
		local b = cote == 1 and rig.brasD or rig.brasG
		return V(-cote * av.X / 2, b.w_h.Y + av.Y * 0.45, 0)
	end
	return Vector3.zero
end

function Check.preparer(plan, o)
	local C = { o = o, mains = {}, I = -o.avanceImpact / Check.TEMPS }
	plan.check = C
	-- hauteur d'épaule et longueur de bras communes
	local yE, L = math.huge, math.huge
	local debout = {}
	for role = 1, 2 do
		local rig = plan.acteurs[role].rig
		local w = o.fk(rig, CFrame.identity, articulations(valeurs(-16), role, -16, o))
		local S = (w.UpperTorso * rig.brasD.js.C0).Position
		debout[role] = { S = S, y0 = -o.piedBas(rig, w) }
		yE = math.min(yE, debout[role].y0 + S.Y)
		L = math.min(L, rig.brasD.max)
	end
	C.yE, C.L = yE, L
	local centre = V(0, yE, 0)
	-- épaule contre épaule : on mesure jusqu'où le buste et la tête avancent dans cette pose
	local avance = 0
	for role = 1, 2 do
		local rig = plan.acteurs[role].rig
		local w = o.fk(rig, CFrame.identity, articulations(valeurs(-11), role, -11, o))
		for _, nom in ipairs({ "UpperTorso", "RightUpperArm" }) do
			local h = rig.tailles[nom] / 2
			for _, cx in ipairs({ -1, 1 }) do
				for _, cy in ipairs({ -1, 1 }) do
					avance = math.max(avance, -(w[nom] * V(cx * h.X * 0.8, cy * h.Y * 0.8, -h.Z)).Z)
				end
			end
		end
	end
	C.epaule = avance * 0.94
	for role = 1, 2 do
		C.mains[role] = { D = mainDroite(role), G = mainGauche(role) }
		for _, liste in pairs(C.mains[role]) do liste[#liste].b = C.I end
	end
	-- CHAQUE CONTACT À LA PORTÉE DES DEUX, quelle que soit leur taille : on mesure l'épaule dans la pose du contact, on
	-- choisit une hauteur que les deux atteignent, et la distance des pieds qui va avec
	local parInstant, instants = {}, {}
	for role = 1, 2 do
		for main, liste in pairs(C.mains[role]) do
			for _, k in ipairs(liste) do
				if k.rep == "axe" and k.c then
					if not parInstant[k.b] then parInstant[k.b] = {} table.insert(instants, k.b) end
					table.insert(parInstant[k.b], { role = role, cote = main == "D" and 1 or -1, k = k })
				end
			end
		end
	end
	C.xContact = { {}, {} }
	for _, b in ipairs(instants) do
		local bas, hautMax, milieu, nb = -math.huge, math.huge, 0, 0
		for _, e in ipairs(parInstant[b]) do
			local rig, s = plan.acteurs[e.role].rig, e.role == 1 and 1 or -1
			local v = valeurs(b)
			local w = o.fk(rig, A(0, s * math.pi / 2 + v.pivot, 0), articulations(v, e.role, b, o))
			local bras = e.cote == 1 and rig.brasD or rig.brasG
			local R = orienter(e.cote, depuisRole(s, e.k.n), depuisRole(s, e.k.f))
			e.S = (w.UpperTorso * bras.js.C0).Position
			e.y = e.S.Y - o.piedBas(rig, w) + v.saut -- hauteur de l'épaule
			e.dec = R:VectorToWorldSpace(bras.w_h) - R:VectorToWorldSpace(pointContact(rig, e.cote, e.k.c)) -- contact -> poignet
			e.max = bras.max * 0.97
			e.s = s
			e.dz = depuisRole(s, e.k.p).Z * L + e.dec.Z - e.S.Z + s * v.cote * L
			local reste = math.sqrt(math.max(0.01, e.max * e.max - e.dz * e.dz - 0.30 * 0.30))
			bas, hautMax = math.max(bas, e.y - reste - e.dec.Y), math.min(hautMax, e.y + reste - e.dec.Y)
			milieu += (e.y - e.dec.Y)
			nb += 1
		end
		local y = yE + parInstant[b][1].k.p.Y * L
		if bas <= hautMax then y = math.clamp(y, bas, hautMax) else y = milieu / nb end
		for _, e in ipairs(parInstant[b]) do
			e.k.p = V(e.k.p.X, (y - yE) / L, e.k.p.Z)
			local dy = y + e.dec.Y - e.y
			local dx = math.sqrt(math.max(0.09, e.max * e.max - dy * dy - e.dz * e.dz))
			local x = e.s * (depuisRole(e.s, e.k.p).X * L + e.dec.X - e.S.X) + dx -- distance au centre, au plus
			local t = C.xContact[e.role]
			t[b] = math.min(t[b] or math.huge, x)
		end
		C.yContact = C.yContact or {}
		C.yContact[b] = y
	end
	-- le chemin des pieds (repère du lieu)
	for role = 1, 2 do
		local P = plan.acteurs[role]
		local s = role == 1 and 1 or -1
		local place = V(s * C.xContact[role][-16], 0, 0) -- le premier contact, bras bien tendu
		local pos = {}
		for _, k in ipairs(CORPS.loin) do
			table.insert(pos, { k[1], place.X + s * k[2] * L })
		end
		for b, x in pairs(C.xContact[role]) do
			if b < -11.2 or b > -9.8 then
				local cle
				for _, k in ipairs(pos) do if math.abs(k[1] - b) < 0.12 then cle = k end end -- (jamais deux clés presque au même instant)
				if not cle then
					cle = { b, piste(pos, b) }
					table.insert(pos, cle)
					table.sort(pos, function(m, n) return m[1] < n[1] end)
				end
				cle[2] = s * math.min(x, place.X * s * 1.12)
			end
		end
		-- collés épaule contre épaule de -11 à -10
		for k = #pos, 1, -1 do
			if pos[k][1] == -9.5 then
				table.insert(pos, k, { -10, s * C.epaule })
				table.insert(pos, k, { -11, s * C.epaule })
			end
		end
		P.check = {
			s = s, place = place, depart = place + V(s * DEPART, 0, 0), x = pos,
			elan = P.contact + V(s * RECUL_ELAN, 0, 0), final = P.contact,
		}
	end
	-- les contacts, en monde (effets, caméra)
	C.coups = {}
	for k, c in ipairs(Check.COUPS) do
		local pts = { V(0, C.yContact[c.b] or yE + c.h * L, 0) }
		if c.sorte == "double" then pts = { pts[1] + V(0, 0, 0.42 * L), pts[1] - V(0, 0, 0.42 * L) } end
		if c.sorte == "tape" then
			pts = {}
			for role = 1, 2 do
				local P = plan.acteurs[role]
				local s = P.check.s
				table.insert(pts, V(s * (C.epaule + 0.3), yE + 0.1 * L, 0))
			end
		end
		local monde = {}
		for _, p in ipairs(pts) do table.insert(monde, plan.lieu * p) end
		C.coups[k] = {
			k = k, b = c.b, sorte = c.sorte, force = c.force, points = monde, normale = plan.lieu:VectorToWorldSpace(depuisRole(1, c.n)),
			reel = o.impactReel + c.b * Check.TEMPS, -- secondes réelles depuis le début de la scène
		}
	end
end

---------------------------------------------------------------------------
-- LE CORPS d'un rôle à l'instant b (avant le check parfait) : Ts, pos, lacet, saut
---------------------------------------------------------------------------
local SAUT0 = -0.90 -- ils quittent le sol
Check.SAUT = 1.55   -- studs, au sommet (les pieds, genoux repliés)

-- jambes en l'air : u = 0 (au sol) .. 1 (sommet) ; la jambe gauche monte, la droite reste pliée derrière
function Check.jambesSaut(Ts, u)
	if u <= 0 then return end
	local function vers(nom, x) Ts[nom] = Ts[nom]:Lerp(A(x, 0, 0), u) end
	vers("RightHip", -0.35) vers("RightKnee", -1.25) vers("RightAnkle", -0.45)
	vers("LeftHip", 0.95) vers("LeftKnee", -1.45) vers("LeftAnkle", -0.25)
end

function Check.corps(plan, role, b0, reel)
	local C = plan.check
	local o = C.o
	local P = plan.acteurs[role]
	local K = P.check
	local b = Check.colle(b0)
	local v = valeurs(b)
	local Ts = articulations(v, role, b, o)
	local s = K.s
	local lacet = P.lacet0 + v.tour + v.pivot
	local saut = v.saut
	local pos
	if b < -16.4 then
		-- l'approche, d'un pas tranquille
		local tArrivee = o.impactReel - 16.4 * Check.TEMPS
		local u = lisse(seg(reel, MARCHE0, tArrivee))
		local arrivee = V(piste(K.x, -16.4), 0, 0)
		pos = K.depart:Lerp(arrivee, u) + V(0, 0, -s * v.cote * C.L)
		local phase = (K.depart - arrivee).Magnitude * u / 2.4 * 2 * math.pi
		local enMarche = math.min(1, math.sin(math.pi * seg(reel, MARCHE0 - 0.05, tArrivee + 0.1)) * 1.8)
		local m = {}
		o.jambes(m, phase, 0.36 * enMarche, 0.1)
		for _, nom in ipairs({ "RightHip", "LeftHip", "RightKnee", "LeftKnee", "RightAnkle", "LeftAnkle" }) do
			Ts[nom] = m[nom]:Lerp(Ts[nom], lisse(seg(b, -17, -16.4)))
		end
		Ts.Waist = Ts.Waist * A(0, 0.10 * math.sin(phase) * enMarche, 0)
	elseif b < -3 then
		pos = V(piste(K.x, b), 0, -s * v.cote * C.L)
	else
		-- le pas en arrière, puis l'élan vers le check parfait
		local arriere = lisse(seg(b, -3, -2.15))
		local avant = seg(b, -0.95, C.I)
		pos = V(piste(K.x, -3), 0, -s * v.cote * C.L):Lerp(K.elan, arriere):Lerp(K.final, lisse(avant) * 0.4 + avant * 0.6)
		if b > -3 and b < -2.15 then saut += 0.22 * math.sin(math.pi * seg(b, -2.9, -2.2)) end
	end
	if b > -0.95 then
		-- vers la pose du check parfait (celle de CinematiqueChoregraphie), en sautant
		local u = seg(b, -0.95, C.I)
		local fin = o.corpsFinal(role)
		for nom, cf in pairs(fin) do
			if Ts[nom] then Ts[nom] = Ts[nom]:Lerp(cf, lisse(u)) end
		end
		local a = seg(b, SAUT0, C.I)
		saut = Check.SAUT * (1 - (1 - a) * (1 - a))
		Check.jambesSaut(Ts, lisse(a))
	end
	return Ts, pos, lacet, saut
end

---------------------------------------------------------------------------
-- LES MAINS d'un rôle à l'instant b : écrit les bras dans Ts (w = pièces du corps, wAutre = celles de l'autre)
---------------------------------------------------------------------------
local function poserBras(plan, role, cote, liste, b, w, wAutre, Ts, poids)
	if poids <= 0 then return end
	local C = plan.check
	local o = C.o
	local P = plan.acteurs[role]
	local rig, s, lieu = P.rig, P.check.s, plan.lieu
	local bras = cote == 1 and rig.brasD or rig.brasG
	local ut = w.UpperTorso
	local epaule = (ut * bras.js.C0).Position
	local avant, haut, dehors = ut.LookVector, ut.UpVector, ut.RightVector * cote
	local L = C.L
	-- une clé -> centre de la main et orientation, en monde
	local function resoudre(k)
		local n, f, centre
		if k.rep == "final" then
			local R = orienter(cote, P.normale, lieu.UpVector)
			return plan.contactMonde - R:VectorToWorldSpace(pointContact(rig, cote, "paume")), R
		elseif k.rep == "axe" then
			n, f = lieu:VectorToWorldSpace(depuisRole(s, k.n)), lieu:VectorToWorldSpace(depuisRole(s, k.f))
			centre = lieu * (V(0, C.yE, 0) + depuisRole(s, k.p * L))
		elseif k.rep == "corps" then
			local function m(p) return avant * p.X + haut * p.Y + dehors * p.Z end
			n, f = m(k.n), m(k.f)
			centre = epaule + m(k.p) * bras.max
		else -- "autre" : le dos de l'autre (X = vers sa droite, Y = haut, Z = derrière lui, en demi-tailles de son buste)
			local u2 = wAutre.UpperTorso
			local h = plan.acteurs[3 - role].rig.tailles.UpperTorso / 2
			centre = u2 * V(k.p.X * h.X, k.p.Y * h.Y, k.p.Z * h.Z)
			n = avant * k.n.X + haut * k.n.Y + dehors * k.n.Z
			f = avant * k.f.X + haut * k.f.Y - dehors * k.f.Z
		end
		local R = orienter(cote, n, f)
		if k.c then centre = centre - R:VectorToWorldSpace(pointContact(rig, cote, k.c)) end
		return centre, R
	end
	local n = #liste
	local i = intervalle(liste, b)
	local k0, k1 = liste[i], liste[i + 1]
	local p0, R0 = resoudre(k0)
	local p1, R1 = resoudre(k1)
	local d = k1.b - k0.b
	local u = clamp01((b - k0.b) / d)
	local pente = (p1 - p0) / d
	local m0, m1
	if k0.mode == "tenu" then m0 = Vector3.zero
	elseif k0.mode == "coup" then m0 = pente * (k1.mode == "tenu" and 0 or 1.9) -- repart vite
	elseif i > 1 then m0 = (p1 - resoudre(liste[i - 1])) / (k1.b - liste[i - 1].b)
	else m0 = Vector3.zero end
	if k1.mode == "tenu" then m1 = Vector3.zero
	elseif k1.mode == "coup" then m1 = pente * 2.3 -- arrive vite
	elseif i + 1 < n then m1 = (resoudre(liste[i + 2]) - p0) / (liste[i + 2].b - k0.b)
	else m1 = Vector3.zero end
	local centre = hermite(p0, p1, m0, m1, d, u)
	local ur = k1.mode == "coup" and 1 - (1 - u) * (1 - u) or lisse(u) -- la main est déjà tournée en arrivant
	local R = R0:Lerp(R1, ur)
	-- coude : vers le bas et l'extérieur
	local function versPole(k)
		local p = k.pole
		if p then return avant * p.X + haut * p.Y + dehors * p.Z end
		return dehors * 0.28 - haut * 0.92 - avant * 0.25 -- (coude bas : un avant-bras levé vers la caméra cache les mains)
	end
	local pole = versPole(k0):Lerp(versPole(k1), lisse(u))
	local ts, te, tw = o.ikMain(bras, ut, centre, R, pole)
	-- poignet naturel : les doigts suivent l'avant-bras autant que possible (la paume garde sa direction et touche toujours au même point)
	local souple = (k0.raide or 0) + ((k1.raide or 0) - (k0.raide or 0)) * u
	souple = 0.7 * (1 - souple)
	if souple > 0.01 then
		local function contact(k) return k.c and pointContact(rig, cote, k.c) or Vector3.zero end
		local pc = contact(k0):Lerp(contact(k1), ur)
		local G = centre + R:VectorToWorldSpace(pc)
		for _ = 1, 2 do
			local avb = ut.Rotation * bras.js.C0.Rotation * ts * bras.js.C1.Rotation:Inverse() * bras.je.C0.Rotation * te * bras.je.C1.Rotation:Inverse()
			local paume = R.RightVector * -cote
			local f = (-R.UpVector):Lerp(-avb.UpVector, souple)
			local R2 = orienter(cote, paume, f)
			ts, te, tw = o.ikMain(bras, ut, G - R2:VectorToWorldSpace(pc), R2, pole)
			-- (2e passage : l'avant-bras a un peu bougé)
		end
	end
	local nom = cote == 1 and "Right" or "Left"
	local function ecrire(art, cf) Ts[nom .. art] = poids >= 1 and cf or (Ts[nom .. art] or CFrame.identity):Lerp(cf, poids) end
	ecrire("Shoulder", ts)
	ecrire("Elbow", te)
	ecrire("Wrist", tw)
end

function Check.bras(plan, role, b0, w, wAutre, Ts)
	local C = plan.check
	local b = Check.colle(b0)
	local entree = lisse(seg(b, -17.9, -17.0))
	local M = C.mains[role]
	poserBras(plan, role, 1, M.D, b, w, wAutre, Ts, entree)
	poserBras(plan, role, -1, M.G, b, w, wAutre, Ts, entree * (1 - lisse(seg(b, -0.80, C.I))))
end

---------------------------------------------------------------------------
-- LA CAMÉRA : des plans courts, coupés sur la musique (repère du lieu ; -Z = côté caméra)
--   chaque clé : { b, position, visée, focale (degrés) } ; hauteurs comptées depuis les épaules, en longueurs de bras,
--   x et z en studs ; net = rayon de netteté (studs) : les gros plans ont un fond flou
---------------------------------------------------------------------------
-- (téléobjectif : loin et serré, le bras du plus proche ne cache pas les mains ; du côté du 2e pour les mains droites,
-- du côté du 1er pour les mains gauches)
local PLANS = {
	-- ils arrivent l'un vers l'autre
	{ net = 9, cles = {
		{ -19.7, V(-5.2, -0.25, -12.5), V(0, -0.55, 0), 44 }, { -17.6, V(-4.4, -0.05, -10.0), V(0, -0.45, 0), 38 }, { -16.35, V(-3.8, 0.45, -7.6), V(0, -0.20, 0), 32 } } },
	-- claques et revers, main droite puis main gauche : la caméra glisse d'un côté à l'autre
	{ net = 2.2, cles = {
		{ -16.35, V(-3.4, 1.15, -6.2), V(0, -0.22, 0), 30 }, { -15.45, V(-2.8, 1.10, -6.2), V(0, -0.22, 0), 27 }, { -15.05, V(2.4, 1.10, -6.2), V(0, -0.22, 0), 27 },
		{ -14.25, V(3.0, 1.15, -6.0), V(0, -0.20, 0), 30 } } },
	-- les deux mains, par-dessus, par-dessous : vu de haut
	{ net = 2.6, cles = {
		{ -14.25, V(-2.2, 2.00, -5.4), V(0, -0.05, 0), 36 }, { -13.3, V(-1.2, 1.85, -5.4), V(0, -0.35, 0), 34 }, { -12.4, V(1.4, 1.75, -5.4), V(0, -0.35, 0), 34 } } },
	-- LA PRISE DE MAIN : très gros plan
	{ net = 1.3, cles = {
		{ -12.4, V(-3.4, 0.95, -6.0), V(0, 0.02, 0), 33 }, { -12, V(-2.8, 0.75, -5.8), V(0, 0, 0), 21 }, { -11.35, V(-2.0, 0.60, -5.9), V(0, 0, 0), 18 } } },
	-- épaule contre épaule
	{ net = 2.6, cles = {
		{ -11.35, V(-3.6, 0.35, -6.4), V(0, 0.05, 0), 38 }, { -11, V(-3.0, 0.40, -6.0), V(0, 0.05, 0), 32 }, { -9.35, V(0.6, 0.50, -6.0), V(0, 0.02, 0), 32 } } },
	-- poing sur poing
	{ net = 1.9, cles = {
		{ -9.35, V(-3.0, 0.75, -6.2), V(0, -0.20, 0), 32 }, { -7.45, V(-1.4, 0.45, -6.2), V(0, -0.20, 0), 24 } } },
	-- L'EXPLOSION : très gros plan, puis la caméra est soufflée en arrière
	{ net = 1.6, cles = {
		{ -7.45, V(-1.6, 0.55, -6.8), V(0, -0.06, 0), 38 }, { -7, V(-0.5, 0.35, -6.0), V(0, -0.06, 0), 19 }, { -6.72, V(-0.4, 0.35, -6.0), V(0, -0.06, 0), 21 },
		{ -6.3, V(0.2, -0.35, -8.4), V(0, -0.20, 0), 46 } } },
	-- le tour sur soi-même : en pied, au ras du sol
	{ net = 8, cles = {
		{ -6.3, V(2.8, -1.90, -8.6), V(0, -0.55, 0), 50 }, { -5.12, V(0.4, -1.75, -7.2), V(0, -0.35, 0), 46 } } },
	-- avant-bras contre avant-bras, droit puis gauche, puis la main tout en haut
	{ net = 2.8, cles = {
		{ -5.12, V(-3.4, 0.90, -6.4), V(0, 0.10, 0), 36 }, { -4.85, V(-3.0, 0.85, -6.2), V(0, 0.10, 0), 30 }, { -4.55, V(2.6, 0.80, -6.2), V(0, 0.10, 0), 30 }, { -4.2, V(1.0, 0.1, -6.6), V(0, 0.28, 0), 38 },
		{ -3.45, V(-2.6, -0.45, -6.6), V(0, 0.45, 0), 36 } } },
	-- la main tout en bas
	{ net = 2.4, cles = {
		{ -3.45, V(-3.2, 0.95, -6.4), V(0, -0.35, 0), 40 }, { -3, V(-2.6, 0.80, -6.0), V(0, -0.42, 0), 27 }, { -2.5, V(-2.0, 0.55, -7.2), V(0, -0.30, 0), 42 } } },
	-- la charge : le regard du 1er, puis celui du 2e
	{ net = 1.6, tete = 1, cles = {
		{ -2.5, V(-4.2, -0.15, -2.9), V(0, 0, 0), 32 }, { -1.6, V(-3.7, -0.12, -2.5), V(0, 0, 0), 23 } } },
	{ net = 1.6, tete = 2, cles = {
		{ -1.6, V(4.2, -0.15, -2.9), V(0, 0, 0), 32 }, { -0.95, V(3.7, -0.12, -2.5), V(0, 0, 0), 23 } } },
	-- (le saut et le check parfait : CAM_DUO de CinematiqueChoregraphie)
}
Check.PLANS = PLANS

-- position, visée, focale, netteté (repère du lieu) ; nil après le début du saut
function Check.camera(plan, b)
	local C = plan.check
	if b >= -0.95 then return nil end
	local q = PLANS[1]
	for _, p in ipairs(PLANS) do
		if b >= p.cles[1][1] then q = p end
	end
	local liste = q.cles
	local function composante(j, champ)
		local t = {}
		for k, c in ipairs(liste) do t[k] = { c[1], champ and c[j][champ] or c[j] } end
		return piste(t, b)
	end
	local pos = V(composante(2, "X"), composante(2, "Y"), composante(2, "Z"))
	local vise = V(composante(3, "X"), composante(3, "Y"), composante(3, "Z"))
	local fov = composante(4)
	if q.tete then
		-- gros plan sur un visage : position comptée depuis la tête
		local t = C.tetes[q.tete]
		return t + V(pos.X, pos.Y * C.L, pos.Z), t, fov, q.net
	end
	return V(pos.X, C.yE + pos.Y * C.L, pos.Z), V(vise.X, C.yE + vise.Y * C.L, vise.Z), fov, q.net
end

return Check
