--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : OÙ POSER LA SCÈNE (ModuleScript « CinematiqueLieu », enfant du ModuleScript
	ServerScriptService.CinematiqueFinServeur). 2026-12-18, mission FIN DE PARTIE (docs/fin_de_partie/cinematique/).

	Trouve, sur la map de la partie, un endroit BEAU et DÉGAGÉ pour la scène des deux premiers :
	  - sol plat (dalle à moins de 0,35 stud près, pente < 16°) dans un rayon de 5,5 studs, pas un jump pad ;
	  - volume des acteurs vide : 12 x 9 x 4,8 studs (marche d'approche + bras levés d'un grand avatar) ;
	  - couloir de la caméra vide devant eux (8 studs au moins, 15 au plus) ;
	  - et des points pour : vue dégagée derrière eux, centre de la map derrière eux, ciel ouvert, près du centre, au sol.
	Calcul 100 % GÉOMÉTRIQUE (boîtes orientées des pièces de la map, pas de workspace:Raycast) : les maps faites dans
	Blender (GRIDLOCK, SANDBAR, VERTEX, SNOWGLOBE) ont leurs vraies formes en MeshParts NON interrogeables (CanQuery =
	false) et des boîtes de collision invisibles exactes ; ce calcul lit les deux. C'est AUSSI ce qui permet de vérifier
	le résultat dans Studio en mode Edit (lecture seule) : la même fonction tourne sur une copie de la map hors du jeu.

	Repère d'un lieu (CFrame « lieu ») : position = sol au milieu des deux acteurs ; X = ligne entre les acteurs ;
	LookVector (-Z local) = côté CAMÉRA ; +Z local = fond (derrière les acteurs).

	API :
	  local idx = Lieu.indexer(dossierOuListe)          -- liste des pièces (BasePart) -> index spatial
	  local zone = Lieu.zone(dossier, origine?, demi?)  -- carré jouable (murs invisibles « MurInvisible » sinon origine/demi)
	  local liste = Lieu.chercher(idx, zone, pause?)    -- lieux valides triés (meilleur d'abord), pause() appelée souvent
	  local choix = Lieu.choisir(liste, rnd?)            -- un des meilleurs (un peu de variété d'une partie à l'autre)
	  Lieu.SCENE (dimensions), Lieu.verifier(idx, cf) -> ok, détails (contrôle d'un lieu précis)
]]

local CollectionService = game:GetService("CollectionService")

local Lieu = {}

-- dimensions de la scène (studs). Les acteurs bougent dans x ∈ [-5, 5], z ∈ [-1.6, 1.6] ; bras levés jusqu'à ~7,5.
Lieu.SCENE = {
	DEMI_X = 6, DEMI_Z = 2.4, HAUT = 9, PIED = 0.3,   -- volume des acteurs (au-dessus du sol + PIED)
	RAYON_PLAT = 5.5, TOL_PLAT = 0.35, NORMALE_MIN = 0.96,
	CAM_MIN = 8, CAM_MAX = 15,                        -- distance caméra -> ligne des acteurs
	COULOIR_X = 3.6, COULOIR_Y0 = 1.3, COULOIR_Y1 = 6.6, -- couloir de la caméra (repère du lieu)
	PAS = 6, MARGE_BORD = 7, HAUT_RECHERCHE = 80,
}
local S = Lieu.SCENE

-- une pièce « visible » (gêne la vue) : solide (les boîtes de collision invisibles représentent les vraies formes),
-- ou visible et pas immense (les maps Blender ont des MeshParts fusionnées de 200+ studs : inutilisables, on les ignore)
local VISIBLE_MAX = 60
local TRANSPARENCE_MAX = 0.6
local CELLULE = 8

---------------------------------------------------------------------------
-- INDEX SPATIAL
---------------------------------------------------------------------------
local function estPad(p)
	if CollectionService:HasTag(p, "ArenaPad") then return true end
	local n = string.lower(p.Name)
	return string.find(n, "pad", 1, true) ~= nil or string.find(n, "trampo", 1, true) ~= nil or string.find(n, "bumper", 1, true) ~= nil
end

local function forme(p)
	if p:IsA("Part") then
		if p.Shape == Enum.PartType.Ball then return "boule" end
		return "boite"
	elseif p:IsA("WedgePart") then
		return "coin"
	end
	return "boite" -- MeshPart, CornerWedge, Truss, Union : boîte englobante (prudent)
end

-- p : BasePart, ou table { CFrame, Size, CanCollide, CanQuery, Transparency, Name, forme, pad } (tests)
local function fiche(p)
	local cf, taille = p.CFrame, p.Size
	local solide = p.CanCollide and p.CanQuery and p.Name ~= "MurInvisible"
	local visible = solide or (p.Transparency < TRANSPARENCE_MAX and taille.Magnitude <= VISIBLE_MAX and p.Name ~= "MurInvisible")
	if not solide and not visible then return nil end
	local instance = typeof(p) == "Instance"
	local f = {
		cf = cf, inv = cf:Inverse(), demi = taille / 2, solide = solide, visible = visible, nom = p.Name,
	}
	if instance then
		f.forme, f.pad = forme(p), estPad(p)
	else
		f.forme, f.pad = p.forme or "boite", p.pad == true
	end
	-- boîte englobante alignée sur les axes du monde
	local d = f.demi
	local r = cf.RightVector * d.X
	local u = cf.UpVector * d.Y
	local l = cf.LookVector * d.Z
	local ext = Vector3.new(
		math.abs(r.X) + math.abs(u.X) + math.abs(l.X),
		math.abs(r.Y) + math.abs(u.Y) + math.abs(l.Y),
		math.abs(r.Z) + math.abs(u.Z) + math.abs(l.Z))
	f.min = cf.Position - ext
	f.max = cf.Position + ext
	return f
end

function Lieu.indexer(source)
	local parts = {}
	if typeof(source) == "Instance" then
		for _, d in ipairs(source:GetDescendants()) do
			if d:IsA("BasePart") then table.insert(parts, d) end
		end
	else
		parts = source
	end
	local idx = { cellules = {}, fiches = {} }
	for _, p in ipairs(parts) do
		local f = fiche(p)
		if f then
			table.insert(idx.fiches, f)
			local n = #idx.fiches
			for cx = math.floor(f.min.X / CELLULE), math.floor(f.max.X / CELLULE) do
				local col = idx.cellules[cx]
				if not col then col = {} idx.cellules[cx] = col end
				for cz = math.floor(f.min.Z / CELLULE), math.floor(f.max.Z / CELLULE) do
					local c = col[cz]
					if not c then c = {} col[cz] = c end
					table.insert(c, n)
				end
			end
		end
	end
	return idx
end

-- fiches dont la cellule touche le rectangle XZ [x0, x1] x [z0, z1]
local marque, tour = {}, 0
local function candidats(idx, x0, z0, x1, z1)
	tour += 1
	local res = {}
	for cx = math.floor(math.min(x0, x1) / CELLULE), math.floor(math.max(x0, x1) / CELLULE) do
		local col = idx.cellules[cx]
		if col then
			for cz = math.floor(math.min(z0, z1) / CELLULE), math.floor(math.max(z0, z1) / CELLULE) do
				local c = col[cz]
				if c then
					for _, n in ipairs(c) do
						if marque[n] ~= tour then
							marque[n] = tour
							table.insert(res, idx.fiches[n])
						end
					end
				end
			end
		end
	end
	return res
end

---------------------------------------------------------------------------
-- RAYONS (contre boîtes orientées, coins et boules)
---------------------------------------------------------------------------
-- rayon dans le repère local de la pièce, découpé par des plans (n, d) : n·x <= d
local function decoupe(o, v, plans)
	local t0, t1, nEntree = 0, 1, nil
	for _, pl in ipairs(plans) do
		local n, d = pl[1], pl[2]
		local denom = n:Dot(v)
		local num = d - n:Dot(o)
		if math.abs(denom) < 1e-9 then
			if num < 0 then return nil end
		else
			local t = num / denom
			if denom < 0 then -- on entre
				if t > t0 then t0, nEntree = t, n end
			else
				if t < t1 then t1 = t end
			end
			if t0 > t1 then return nil end
		end
	end
	return t0, nEntree
end

local function plansBoite(h)
	return {
		{ Vector3.xAxis, h.X }, { -Vector3.xAxis, h.X },
		{ Vector3.yAxis, h.Y }, { -Vector3.yAxis, h.Y },
		{ Vector3.zAxis, h.Z }, { -Vector3.zAxis, h.Z },
	}
end

-- t (0..1) et normale (monde) du premier contact, ou nil ; un rayon qui PART DE L'INTÉRIEUR ne touche pas la pièce
-- (comme workspace:Raycast)
local function rayonFiche(f, o, v)
	local ol = f.inv * o
	local vl = f.inv:VectorToWorldSpace(v)
	if f.forme == "boule" then
		local r = math.min(f.demi.X, f.demi.Y, f.demi.Z)
		local b = ol:Dot(vl)
		local c = ol:Dot(ol) - r * r
		if c <= 0 then return nil end
		local a = vl:Dot(vl)
		local disc = b * b - a * c
		if disc < 0 then return nil end
		local t = (-b - math.sqrt(disc)) / a
		if t < 0 or t > 1 then return nil end
		return t, f.cf:VectorToWorldSpace((ol + vl * t).Unit)
	end
	local plans = f.plans
	if not plans then
		plans = plansBoite(f.demi)
		if f.forme == "coin" then
			-- WedgePart : pente du haut-arrière (+Y, +Z) au bas-avant (-Y, -Z) ; solide = y/h - z/p <= 0
			local n = Vector3.new(0, 1 / (2 * f.demi.Y), -1 / (2 * f.demi.Z))
			local m = n.Magnitude
			table.insert(plans, { n / m, 0 })
		end
		f.plans = plans
	end
	-- départ dedans ?
	local dedans = true
	for _, pl in ipairs(plans) do
		if pl[1]:Dot(ol) > pl[2] then dedans = false break end
	end
	if dedans then return nil end
	local t, n = decoupe(ol, vl, plans)
	if not t or not n then return nil end
	return t, f.cf:VectorToWorldSpace(n)
end

-- mode "sol" : pièces solides ; mode "vue" : pièces visibles. Renvoie position, normale, fiche (ou nil).
local function rayon(idx, o, v, mode)
	local fin = o + v
	local liste = candidats(idx, math.min(o.X, fin.X), math.min(o.Z, fin.Z), math.max(o.X, fin.X), math.max(o.Z, fin.Z))
	local meilleurT, meilleurN, meilleureF = math.huge, nil, nil
	local ymin, ymax = math.min(o.Y, fin.Y), math.max(o.Y, fin.Y)
	for _, f in ipairs(liste) do
		if (mode == "sol" and f.solide) or (mode == "vue" and f.visible) then
			if f.max.Y >= ymin and f.min.Y <= ymax then
				local t, n = rayonFiche(f, o, v)
				if t and t < meilleurT then meilleurT, meilleurN, meilleureF = t, n, f end
			end
		end
	end
	if not meilleureF then return nil end
	return o + v * meilleurT, meilleurN, meilleureF
end
Lieu.rayon = rayon

---------------------------------------------------------------------------
-- BOÎTE OCCUPÉE ? (séparation des axes entre deux boîtes orientées)
---------------------------------------------------------------------------
local function chevauche(cfA, hA, f)
	local cfB, hB = f.cf, f.demi
	local axesA = { cfA.RightVector, cfA.UpVector, cfA.LookVector }
	local axesB = { cfB.RightVector, cfB.UpVector, cfB.LookVector }
	local ha = { hA.X, hA.Y, hA.Z }
	local hb = { hB.X, hB.Y, hB.Z }
	local d = cfB.Position - cfA.Position
	local function separe(axe)
		if axe.Magnitude < 1e-6 then return false end
		axe = axe.Unit
		local ra = ha[1] * math.abs(axesA[1]:Dot(axe)) + ha[2] * math.abs(axesA[2]:Dot(axe)) + ha[3] * math.abs(axesA[3]:Dot(axe))
		local rb = hb[1] * math.abs(axesB[1]:Dot(axe)) + hb[2] * math.abs(axesB[2]:Dot(axe)) + hb[3] * math.abs(axesB[3]:Dot(axe))
		return math.abs(d:Dot(axe)) > ra + rb
	end
	for i = 1, 3 do
		if separe(axesA[i]) or separe(axesB[i]) then return false end
	end
	for i = 1, 3 do
		for j = 1, 3 do
			if separe(axesA[i]:Cross(axesB[j])) then return false end
		end
	end
	return true
end

local function occupe(idx, cf, taille, mode)
	local h = taille / 2
	local r = cf.RightVector * h.X
	local u = cf.UpVector * h.Y
	local l = cf.LookVector * h.Z
	local ext = Vector3.new(
		math.abs(r.X) + math.abs(u.X) + math.abs(l.X),
		math.abs(r.Y) + math.abs(u.Y) + math.abs(l.Y),
		math.abs(r.Z) + math.abs(u.Z) + math.abs(l.Z))
	local mn, mx = cf.Position - ext, cf.Position + ext
	for _, f in ipairs(candidats(idx, mn.X, mn.Z, mx.X, mx.Z)) do
		if (mode == "sol" and f.solide) or (mode == "vue" and f.visible) then
			if f.max.X >= mn.X and f.min.X <= mx.X and f.max.Y >= mn.Y and f.min.Y <= mx.Y and f.max.Z >= mn.Z and f.min.Z <= mx.Z then
				if chevauche(cf, h, f) then return f end
			end
		end
	end
	return nil
end
Lieu.occupe = occupe

---------------------------------------------------------------------------
-- ZONE JOUABLE
---------------------------------------------------------------------------
-- carré jouable : d'après les 4 murs invisibles de l'enceinte, sinon origine / demi fournis, sinon la boîte des pièces
function Lieu.zone(dossier, origine, demi)
	if typeof(origine) == "Vector3" and type(demi) == "number" then
		return { centre = origine, demi = demi }
	end
	local murs = {}
	for _, d in ipairs(dossier:GetDescendants()) do
		if d:IsA("BasePart") and d.Name == "MurInvisible" then table.insert(murs, d) end
	end
	if #murs >= 4 then
		local mn, mx = Vector3.new(math.huge, 0, math.huge), Vector3.new(-math.huge, 0, -math.huge)
		for _, m in ipairs(murs) do
			mn = Vector3.new(math.min(mn.X, m.Position.X), 0, math.min(mn.Z, m.Position.Z))
			mx = Vector3.new(math.max(mx.X, m.Position.X), 0, math.max(mx.Z, m.Position.Z))
		end
		local c = (mn + mx) / 2
		local base = typeof(origine) == "Vector3" and origine.Y or 0
		return { centre = Vector3.new(c.X, base, c.Z), demi = math.min(mx.X - mn.X, mx.Z - mn.Z) / 2 - 3 }
	end
	-- dernier recours : la boîte des centres des pièces solides (au plus 130 studs autour)
	local mn, mx = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, d in ipairs(dossier:GetDescendants()) do
		if d:IsA("BasePart") and d.CanCollide then
			mn = mn:Min(d.Position)
			mx = mx:Max(d.Position)
		end
	end
	if mn.X == math.huge then return nil end
	local c, taille = (mn + mx) / 2, mx - mn
	local base = typeof(origine) == "Vector3" and origine.Y or 0
	return { centre = Vector3.new(c.X, base, c.Z), demi = math.min(130, math.min(taille.X, taille.Z) / 2) }
end

---------------------------------------------------------------------------
-- ÉVALUATION D'UN LIEU
---------------------------------------------------------------------------
local function lisse(a, b, x) return math.clamp((x - a) / (b - a), 0, 1) end

-- sol plat autour de p (disque de RAYON_PLAT) ; renvoie true ou false + raison
local ANGLES8 = {}
for i = 0, 7 do
	local a = i * math.pi / 4
	table.insert(ANGLES8, Vector3.new(math.cos(a), 0, math.sin(a)))
end
local function solPlat(idx, p)
	local pts = { Vector3.zero }
	for _, d in ipairs(ANGLES8) do
		table.insert(pts, d * (S.RAYON_PLAT * 0.5))
		table.insert(pts, d * S.RAYON_PLAT)
	end
	for _, off in ipairs(pts) do
		local pos, n, f = rayon(idx, p + off + Vector3.new(0, 3, 0), Vector3.new(0, -6, 0), "sol")
		if not pos then return false, "trou" end
		if math.abs(pos.Y - p.Y) > S.TOL_PLAT then return false, "pas plat" end
		if n.Y < S.NORMALE_MIN then return false, "pente" end
		if f.pad then return false, "pad" end
	end
	-- rien de visible juste au-dessus du sol (eau, vitre, déco basse au centre)
	local pv = rayon(idx, p + Vector3.new(0, 3, 0), Vector3.new(0, -3.2, 0), "vue")
	if pv and pv.Y > p.Y + 0.25 then return false, "objet au sol" end
	return true
end

-- évalue un lieu (cf = repère du lieu) ; renvoie score ou nil + raison, et les mesures
local function evaluer(idx, zone, cf)
	local look = cf.LookVector
	-- volume des acteurs
	local cActeurs = cf * CFrame.new(0, S.PIED + S.HAUT / 2, 0)
	local gene = occupe(idx, cActeurs, Vector3.new(S.DEMI_X * 2, S.HAUT, S.DEMI_Z * 2), "vue")
	if gene then return nil, "acteurs gênés par " .. gene.nom end
	-- place de la caméra devant eux (côté LookVector)
	local dcam = S.CAM_MAX
	for _, xy in ipairs({ { -3, 2.6 }, { 0, 4.6 }, { 3, 2.6 }, { 0, 1.6 }, { -2, 5.8 }, { 2, 5.8 } }) do
		local o = cf * Vector3.new(xy[1], xy[2], -S.DEMI_Z)
		local pos = rayon(idx, o, look * (S.CAM_MAX - S.DEMI_Z), "vue")
		local d = pos and ((pos - o).Magnitude + S.DEMI_Z) or S.CAM_MAX
		if d < dcam then dcam = d end
	end
	if dcam < S.CAM_MIN then return nil, "caméra à l'étroit" end
	local long = dcam - S.DEMI_Z - 0.6
	local cCouloir = cf * CFrame.new(0, (S.COULOIR_Y0 + S.COULOIR_Y1) / 2, -(S.DEMI_Z + long / 2))
	gene = occupe(idx, cCouloir, Vector3.new(S.COULOIR_X * 2, S.COULOIR_Y1 - S.COULOIR_Y0, long), "vue")
	if gene then return nil, "couloir caméra gêné par " .. gene.nom end
	-- fond derrière les acteurs
	local fond = 0
	for _, x in ipairs({ -3, 0, 3 }) do
		local o = cf * Vector3.new(x, 3.5, S.DEMI_Z)
		local pos = rayon(idx, o, -look * 60, "vue")
		fond += pos and (pos - o).Magnitude or 60
	end
	fond /= 3
	-- ciel
	local hautCiel = rayon(idx, cf * Vector3.new(0, S.PIED + S.HAUT + 0.2, 0), Vector3.new(0, 40, 0), "vue")
	-- notes
	local p = cf.Position
	local versCentre = Vector3.new(zone.centre.X - p.X, 0, zone.centre.Z - p.Z)
	local dist = versCentre.Magnitude
	local face = dist > 1 and math.max(0, (-look):Dot(versCentre.Unit)) or 1
	local nCam = lisse(S.CAM_MIN, S.CAM_MAX, dcam)
	local nFond = (fond < 2.5 and 0) or (fond > 45 and 0.8) or lisse(2.5, 10, fond)
	local nCentre = 1 - math.clamp(dist / zone.demi, 0, 1)
	local nCiel = hautCiel and 0 or 1
	local nHaut = lisse(2, 20, p.Y - zone.centre.Y)
	local score = 0.35 * nCam + 0.20 * nFond + 0.15 * face + 0.20 * nCentre + 0.10 * nCiel - 0.10 * nHaut
	return score, { cam = dcam, fond = fond, face = face, centre = dist, ciel = hautCiel == nil, haut = p.Y - zone.centre.Y }
end

-- contrôle complet d'un lieu précis (sol + volume + caméra)
function Lieu.verifier(idx, zone, cf)
	local ok, raison = solPlat(idx, cf.Position)
	if not ok then return nil, raison end
	return evaluer(idx, zone, cf)
end

---------------------------------------------------------------------------
-- RECHERCHE SUR TOUTE LA MAP
---------------------------------------------------------------------------
-- surfaces où l'on peut se tenir le long d'une verticale (du haut vers le bas, 3 au plus)
local function surfaces(idx, x, z, zone)
	local res = {}
	local y = zone.centre.Y + S.HAUT_RECHERCHE
	local yBas = zone.centre.Y - 6
	for _ = 1, 3 do
		if y <= yBas then break end
		local pos, n, f = rayon(idx, Vector3.new(x, y, z), Vector3.new(0, yBas - y, 0), "sol")
		if not pos then break end
		if n.Y >= S.NORMALE_MIN and not f.pad and pos.Y <= zone.centre.Y + 40 then table.insert(res, pos) end
		y = pos.Y - 0.05
	end
	return res
end

local YAWS = {}
for i = 0, 7 do table.insert(YAWS, i * math.pi / 4) end

-- pause : fonction appelée régulièrement (task.wait côté serveur) ; renvoie la liste triée des lieux valides :
-- { cf = CFrame, score = number, mesures = {...} }, au plus un lieu par point de la grille (sa meilleure orientation)
function Lieu.chercher(idx, zone, pause)
	local res = {}
	local m = zone.demi - S.MARGE_BORD
	local n = 0
	for x = -m, m, S.PAS do
		for z = -m, m, S.PAS do
			n += 1
			if pause and n % 12 == 0 then pause() end
			for _, p in ipairs(surfaces(idx, zone.centre.X + x, zone.centre.Z + z, zone)) do
				-- tête dégagée au centre (tôt : élimine vite les dessous de toits)
				if not occupe(idx, CFrame.new(p + Vector3.new(0, S.PIED + S.HAUT / 2, 0)), Vector3.new(3, S.HAUT, 3), "vue") and solPlat(idx, p) then
					local meilleur, mesures, cfM = nil, nil, nil
					for _, a in ipairs(YAWS) do
						local cf = CFrame.new(p) * CFrame.Angles(0, a, 0)
						local s, mes = evaluer(idx, zone, cf)
						if s and (not meilleur or s > meilleur) then meilleur, mesures, cfM = s, mes, cf end
					end
					if meilleur then table.insert(res, { cf = cfM, score = meilleur, mesures = mesures }) end
				end
			end
		end
	end
	table.sort(res, function(a, b) return a.score > b.score end)
	return res
end

-- un des meilleurs lieux : au hasard parmi ceux à 92 % du meilleur et à 25 studs les uns des autres (3 au plus)
function Lieu.choisir(liste, rnd)
	if not liste or #liste == 0 then return nil end
	local pris = { liste[1] }
	for i = 2, #liste do
		local e = liste[i]
		if e.score < liste[1].score * 0.92 or #pris >= 3 then break end
		local loin = true
		for _, q in ipairs(pris) do
			if (q.cf.Position - e.cf.Position).Magnitude < 25 then loin = false break end
		end
		if loin then table.insert(pris, e) end
	end
	rnd = rnd or Random.new()
	return pris[rnd:NextInteger(1, #pris)]
end

return Lieu
