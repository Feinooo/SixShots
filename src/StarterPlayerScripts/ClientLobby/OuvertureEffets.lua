--[[
	SIX SHOTS — OUVERTURE DES CAISSES v6 : LES EFFETS (ModuleScript, enfant du LocalScript ClientLobby, frère d'Ouverture ;
	chargé par Ouverture, utilisé par OuvertureScene et Ouverture). 2026-12-30, demande du user : « les animations
	beaucoup plus satisfaisantes, belles au visuel et full dopamine ».

	Des TEXTURES de lumière douces (images_ui/ouverture_v6, blanches, teintées ici) à la place des bandes et des ronds à
	bords durs, et les effets qui vont avec :
	  - anneaux qui s'ouvrent à plat sur le sol, éclairs ronds, étoiles, éclats de néon qui volent ;
	  - la lumière ASPIRÉE dans la caisse juste avant qu'elle s'ouvre ;
	  - le SOLEIL qui tourne derrière l'objet gagné, et les scintillements autour de lui ;
	  - la lueur au pied du fond (plus de ligne noire entre le mur et le sol).
	Tout est créé avec la scène (réserves), rien pendant le spectacle ; détruit avec elle (tout est dans st.dossier).
	Un seul éclair fort par ouverture, jamais de clignotement rapide (yeux sensibles).
]]

local ContentProvider = game:GetService("ContentProvider")

local Fx = {}
local Out, H -- outils de l'ouverture ; petits outils de la scène (piece, attache, placerAttache, emetteur)

Fx.TEX = {
	soleil = "rbxassetid://113913723182540",
	halo = "rbxassetid://86892669159324",
	onde = "rbxassetid://130570679101571",
	vitesse = "rbxassetid://119231198941275",
	etoile = "rbxassetid://115442477769044",
}

local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
local NB_ANNEAUX, NB_ECLAIRS, NB_DEBRIS = 5, 7, 18
local TAILLE_SOLEIL = 25                                            -- studs
local FORCE_SOLEIL = { 0.2, 0.32, 0.45, 0.6, 0.75, 0.85, 0.85, 0.85 } -- par rang de rareté
local DEBRIS = { 0, 5, 8, 11, 14, 18, 18, 18 }

local function outCubic(k) return 1 - (1 - k) ^ 3 end
local function parRang(t, rang) return t[math.clamp(math.floor(tonumber(rang) or 1), 1, #t)] end

function Fx.init(outils, outilsScene)
	Out, H = outils, outilsScene
	task.spawn(function()
		local l = {}
		for _, id in pairs(Fx.TEX) do
			local i = Instance.new("ImageLabel")
			i.Image = id
			table.insert(l, i)
		end
		pcall(function() ContentProvider:PreloadAsync(l) end)
	end)
end

-- une image de lumière carrée, centrée sur le point (0, 0) de son cadre (cote en px) ou sur tout le cadre (cote = nil)
function Fx.image(parent, tex, cote, z)
	local i = Instance.new("ImageLabel")
	i.Name = "Lumiere_" .. tex
	i.BackgroundTransparency = 1
	i.BorderSizePixel = 0
	i.Image = Fx.TEX[tex]
	i.AnchorPoint = Vector2.new(0.5, 0.5)
	i.Position = cote and UDim2.fromOffset(0, 0) or UDim2.fromScale(0.5, 0.5)
	i.Size = cote and UDim2.fromOffset(cote, cote) or UDim2.fromScale(1, 1)
	i.ZIndex = z or 1
	i.Parent = parent
	return i
end

local function panneau(st, X, taille)
	local a = H.attache(st, X.parc)
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromScale(taille or 1, taille or 1)
	bb.LightInfluence = 0
	bb.Brightness = 1.4
	bb.Enabled = false
	bb.Parent = a
	return a, bb
end

-- origine = point du sol au centre de la salle ; zFond = profondeur du fond ; parc = là où attend ce qui est caché
function Fx.creer(st, origine, zFond, parc)
	local X = { parc = parc, origine = origine, anneaux = {}, eclairs = {}, debris = {}, libres = {} }
	st.x6 = X
	-- la lueur du sol au pied du fond : le mur et le sol se fondent
	local plaque = H.piece(st.dossier, { Name = "LueurFond", Size = Vector3.new(124, 0.05, 34), Transparency = 1,
		CFrame = CFrame.new(origine + Vector3.new(0, 0.02, zFond + 17)) })
	local sg = Instance.new("SurfaceGui")
	sg.Face = Enum.NormalId.Top
	sg.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	sg.CanvasSize = Vector2.new(512, 512)
	sg.LightInfluence = 0
	sg.Parent = plaque
	X.sol = Instance.new("Frame")
	X.sol.Size = UDim2.fromScale(1, 1)
	X.sol.BorderSizePixel = 0
	X.sol.BackgroundTransparency = 1
	X.sol.Parent = sg
	local degrade = Instance.new("UIGradient")
	degrade.Rotation = 180 -- (sur la face du dessus, la droite de l'image est du côté du mur)
	degrade.Transparency = Out.nsq(0, 0, 0.3, 0.25, 0.65, 0.65, 1, 1)
	degrade.Parent = X.sol
	X.reflet = Fx.image(sg, "halo", nil, 2) -- le halo du mur, reflété par le sol
	X.reflet.Position = UDim2.fromScale(1, 0.5)
	X.reflet.Size = UDim2.fromScale(1.9, 0.9)
	X.reflet.ImageTransparency = 1
	sg.ClipsDescendants = true
	-- anneaux à plat
	for i = 1, NB_ANNEAUX do
		local p = H.piece(st.dossier, { Name = "Anneau", Size = Vector3.new(1, 0.05, 1), Transparency = 1, CFrame = CFrame.new(parc) })
		local g = Instance.new("SurfaceGui")
		g.Face = Enum.NormalId.Top
		g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
		g.CanvasSize = Vector2.new(512, 512)
		g.LightInfluence = 0
		g.Brightness = 2
		g.Enabled = false
		g.Parent = p
		X.anneaux[i] = { part = p, gui = g, img = Fx.image(g, "onde", nil, 1), actif = false }
	end
	-- éclairs ronds (face caméra)
	for i = 1, NB_ECLAIRS do
		local a, bb = panneau(st, X)
		X.eclairs[i] = { a = a, bb = bb, img = Fx.image(bb, "halo", nil, 1), actif = false }
	end
	-- éclats de néon
	for _ = 1, NB_DEBRIS do
		local c = 0.16 + math.random() * 0.3
		table.insert(X.libres, H.piece(st.dossier, { Name = "Eclat", Size = Vector3.new(c, c * (0.5 + math.random()), c), Material = Enum.Material.Neon,
			CFrame = CFrame.new(parc) }))
	end
	-- par caisse : étoiles qui giclent
	for _, slot in ipairs(st.slots) do
		slot.etoiles6 = H.emetteur(slot.aJail, { Texture = Fx.TEX.etoile, EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(0.45, 0.95),
			Speed = NumberRange.new(9, 24), SpreadAngle = Vector2.new(100, 100), Drag = 3.5, Acceleration = Vector3.new(0, -5, 0),
			Size = Out.nsq(0, 0.3, 0.15, st.n > 1 and 1 or 1.5, 1, 0), Transparency = Out.nsq(0, 0, 0.7, 0.1, 1, 1), Rotation = NumberRange.new(-20, 20),
			RotSpeed = NumberRange.new(-60, 60), ZOffset = 1.5, Brightness = 2 })
	end
	-- la lumière aspirée dans la caisse (une seule caisse à la fois)
	X.boule = H.piece(st.dossier, { Name = "Aspiration", Size = Vector3.new(13, 13, 13), Transparency = 1, CFrame = CFrame.new(parc) })
	X.aspire = H.emetteur(X.boule, { Texture = Fx.TEX.halo, Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, Lifetime = NumberRange.new(0.42, 0.6), Speed = NumberRange.new(10, 13),
		Size = Out.nsq(0, 0, 0.3, 0.85, 1, 0.2), Transparency = Out.nsq(0, 1, 0.3, 0.15, 1, 0), Brightness = 2, ZOffset = 0.5 })
	-- le soleil derrière l'objet, et ses scintillements
	local a, bb = panneau(st, X, TAILLE_SOLEIL)
	X.soleil = { a = a, bb = bb, halo = Fx.image(bb, "halo", nil, 1), r1 = Fx.image(bb, "soleil", nil, 2), r2 = Fx.image(bb, "soleil", nil, 3), slot = nil }
	X.soleil.r2.Size = UDim2.fromScale(0.72, 0.72)
	X.boite = H.piece(st.dossier, { Name = "Scintille", Size = Vector3.new(6.5, 3.6, 1.6), Transparency = 1, CFrame = CFrame.new(parc) })
	X.scintille = H.emetteur(X.boite, { Texture = Fx.TEX.etoile, Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Lifetime = NumberRange.new(0.4, 0.85), Speed = NumberRange.new(0, 0.3), Size = Out.nsq(0, 0, 0.4, 0.85, 1, 0), Transparency = Out.nsq(0, 0, 1, 0),
		RotSpeed = NumberRange.new(-50, 50), ZOffset = 1.5, Brightness = 2 })
end

---------------------------------------------------------------------------
-- LES EFFETS
---------------------------------------------------------------------------
-- la lueur au pied du fond (couleur du mur à cette hauteur ; force 0..1)
function Fx.lueurSol(st, mur, couleur, force)
	local X = st.x6
	if not X then return end
	X.sol.BackgroundColor3 = mur
	X.sol.BackgroundTransparency = 0
	X.reflet.ImageColor3 = couleur
	X.reflet.ImageTransparency = 1 - (0.1 + 0.3 * force)
end

-- un anneau de lumière qui s'ouvre à plat (temps de scène)
function Fx.anneau(st, pos, couleur, taille, duree, retard)
	local X = st.x6
	for _, o in ipairs(X.anneaux) do
		if not o.actif then
			o.actif = true
			o.t0, o.taille, o.duree = st.t + (retard or 0), taille, duree or 0.5
			o.part.CFrame = CFrame.new(pos)
			o.img.ImageColor3 = couleur
			return
		end
	end
end

-- un éclair rond, face caméra
function Fx.eclair(st, pos, couleur, taille, duree)
	local X = st.x6
	for _, o in ipairs(X.eclairs) do
		if not o.actif then
			o.actif = true
			o.t0, o.taille, o.duree = st.t, taille, duree or 0.35
			H.placerAttache(st, o.a, pos)
			o.img.ImageColor3 = couleur
			return
		end
	end
end

function Fx.eclater(st, pos, n, couleurs, force)
	local X = st.x6
	for i = 1, n do
		local p = table.remove(X.libres)
		if not p then return end
		local az, el = math.random() * math.pi * 2, math.rad(15 + math.random() * 60)
		local v = (11 + math.random() * 13) * (force or 1)
		p.Color = couleurs[(i % #couleurs) + 1]
		p.Transparency = 0
		table.insert(X.debris, { part = p, p = pos, v = Vector3.new(math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)) * v,
			rot = CFrame.Angles(math.random() * 6, math.random() * 6, 0), axe = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5).Unit,
			vr = 8 + math.random() * 12, vie = 0.9 + math.random() * 0.6 })
	end
end

-- LA MONTÉE : la caisse vient de passer à une rareté (k = 0, 1, 2... marches déjà montées) : de plus en plus fort
function Fx.palier(st, slot, pos, couleur, k, gros)
	if not st.x6 then return end
	local g = gros and 1 or 0.6
	Fx.anneau(st, slot.x + Vector3.new(0, 0.1, 0), couleur:Lerp(BLANC, 0.2), (11 + 2.6 * k) * g, 0.5)
	Fx.eclair(st, pos, couleur, (8 + 1.6 * k) * g, 0.32)
	slot.etoiles6.Color = ColorSequence.new(couleur:Lerp(BLANC, 0.6), couleur)
	slot.etoiles6:Emit(math.floor((7 + 5 * k) * g))
end

-- la lumière est aspirée dans la caisse (rang : combien) ; Fx.aspirerFin au moment du saut
function Fx.aspirer(st, pos, couleur, rang)
	local X = st.x6
	if not X then return end
	X.boule.CFrame = CFrame.new(pos)
	X.aspire.Color = ColorSequence.new(couleur, couleur:Lerp(BLANC, 0.7))
	X.aspire.Rate = 14 + 13 * rang
end

function Fx.aspirerFin(st)
	if st.x6 then st.x6.aspire.Rate = 0 end
end

-- le couvercle saute
function Fx.exploser(st, slot, pos, couleurs, rang, gros)
	if not st.x6 then return end
	Fx.aspirerFin(st)
	local c = couleurs[1]
	local sol = slot.x + Vector3.new(0, 0.1, 0)
	slot.etoiles6.Color = ColorSequence.new(BLANC, c)
	if not gros then
		Fx.anneau(st, sol, c:Lerp(BLANC, 0.25), 7 + rang, 0.45)
		Fx.eclair(st, pos, c, 6 + 0.8 * rang, 0.35)
		slot.etoiles6:Emit(6 + 2 * rang)
		return
	end
	Fx.anneau(st, sol, c:Lerp(BLANC, 0.4), 15 + 3 * rang, 0.6)
	if rang >= 3 then Fx.anneau(st, sol, c, 24 + 4 * rang, 0.85, 0.1) end
	Fx.eclair(st, pos, c:Lerp(BLANC, 0.5), 12 + 2 * rang, 0.5)
	slot.etoiles6:Emit(10 + 7 * rang)
	Fx.eclater(st, pos, parRang(DEBRIS, rang), couleurs, 0.9 + 0.05 * rang)
end

-- le soleil tourne derrière l'objet de cette case (slot = nil : il s'éteint)
function Fx.soleil(st, slot, couleurs, rang)
	local X = st.x6
	if not X then return end
	local s = X.soleil
	s.slot = slot
	if not slot then
		s.fin = st.t
		X.scintille.Rate = 0
		return
	end
	s.t0, s.fin = st.t, nil
	s.force = parRang(FORCE_SOLEIL, rang)
	local c = couleurs[1]
	s.halo.ImageColor3 = c
	s.r1.ImageColor3 = c:Lerp(BLANC, 0.25)
	s.r2.ImageColor3 = (couleurs[2] or c):Lerp(BLANC, 0.35)
	s.bb.Enabled = true
	X.scintille.Color = ColorSequence.new(BLANC, c:Lerp(BLANC, 0.35))
	X.scintille.Rate = 3 + 2.2 * rang
end

---------------------------------------------------------------------------
-- UNE IMAGE (dt = temps de scène, dtr = temps réel)
---------------------------------------------------------------------------
function Fx.etape(st, dt, dtr)
	local X = st.x6
	if not X then return end
	local t = st.t
	for _, o in ipairs(X.anneaux) do
		if o.actif and t >= o.t0 then
			local k = math.clamp((t - o.t0) / o.duree, 0, 1)
			local s = 2 + (o.taille - 2) * outCubic(k)
			o.gui.Enabled = k < 1
			o.part.Size = Vector3.new(s, 0.05, s)
			o.img.ImageTransparency = k ^ 1.6
			if k >= 1 then o.actif = false end
		end
	end
	for _, o in ipairs(X.eclairs) do
		if o.actif then
			local k = math.clamp((t - o.t0) / o.duree, 0, 1)
			local s = o.taille * (0.45 + 0.55 * outCubic(k))
			o.bb.Size = UDim2.fromScale(s, s)
			o.img.ImageTransparency = k ^ 1.3
			o.bb.Enabled = k < 1
			if k >= 1 then o.actif = false end
		end
	end
	if #X.debris > 0 then
		local parts, cfs = {}, {}
		local sol = X.origine.Y + 0.15
		for i = #X.debris, 1, -1 do
			local d = X.debris[i]
			d.vie -= dt
			d.v = Vector3.new(d.v.X, d.v.Y - 34 * dt, d.v.Z)
			d.p += d.v * dt
			if d.p.Y < sol and d.v.Y < 0 then
				d.p = Vector3.new(d.p.X, sol, d.p.Z)
				d.v = Vector3.new(d.v.X * 0.6, -d.v.Y * 0.4, d.v.Z * 0.6)
			end
			d.rot = d.rot * CFrame.fromAxisAngle(d.axe, d.vr * dt)
			table.insert(parts, d.part)
			if d.vie <= 0 then
				table.insert(cfs, CFrame.new(X.parc))
				table.insert(X.libres, d.part)
				table.remove(X.debris, i)
			else
				if d.vie < 0.35 then d.part.Transparency = 1 - d.vie / 0.35 end
				table.insert(cfs, CFrame.new(d.p) * d.rot)
			end
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	local s = X.soleil
	if s.bb.Enabled then
		local obj = s.slot and s.slot.obj
		local cam = workspace.CurrentCamera
		if obj and obj.pos and cam then
			local v = obj.pos - cam.CFrame.Position
			H.placerAttache(st, s.a, obj.pos + (v.Magnitude > 0.1 and v.Unit or Vector3.new(0, 0, -1)) * 3)
			X.boite.CFrame = CFrame.new(obj.pos + Vector3.new(0, 0, 0.8))
		end
		local k = s.fin and (1 - math.clamp((t - s.fin) / 0.3, 0, 1)) or math.clamp((t - s.t0) / 0.55, 0, 1)
		local taille = TAILLE_SOLEIL * (s.fin and 1 or math.max(0.05, Out.outBack(k)))
		s.bb.Size = UDim2.fromScale(taille, taille)
		local f = s.force * math.min(1, k * 1.5)
		local bat = 0.93 + 0.07 * math.sin(st.tr * 2.6)
		s.halo.ImageTransparency = 1 - 0.7 * f * bat
		s.r1.ImageTransparency = 1 - 0.75 * f * bat
		s.r2.ImageTransparency = 1 - 0.6 * f
		s.r1.Rotation = (st.tr * 13) % 360
		s.r2.Rotation = (-st.tr * 20) % 360
		if s.fin and k <= 0 then s.bb.Enabled = false end
	end
end

---------------------------------------------------------------------------
-- À L'ÉCRAN (2D, dans l'interface de l'ouverture)
---------------------------------------------------------------------------
-- lignes de vitesse qui filent du centre vers les bords (au moment du saut)
function Fx.vitesse(parent, S, couleur, force)
	local i = Fx.image(parent, "vitesse", nil, 8)
	i.Name = "Vitesse"
	i.SizeConstraint = Enum.SizeConstraint.RelativeXX
	i.Size = UDim2.fromScale(1.05, 1.05)
	i.ImageColor3 = couleur:Lerp(BLANC, 0.55)
	i.ImageTransparency = 1 - force
	S.tween(i, 0.55, { Size = UDim2.fromScale(1.9, 1.9), ImageTransparency = 1 }, Enum.EasingStyle.Quad)
	task.delay(0.6, function() i:Destroy() end)
end

-- un reflet blanc qui passe sur un texte, encore et encore (il garde sa couleur)
function Fx.reflet(texte, S)
	local c = texte.TextColor3
	local clair = c:Lerp(BLANC, 0.9)
	texte.TextColor3 = BLANC
	local g = Instance.new("UIGradient")
	g.Rotation = 18
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, c), ColorSequenceKeypoint.new(0.4, c), ColorSequenceKeypoint.new(0.5, clair),
		ColorSequenceKeypoint.new(0.6, c), ColorSequenceKeypoint.new(1, c) })
	g.Offset = Vector2.new(-1, 0)
	g.Parent = texte
	task.spawn(function()
		while texte.Parent do
			g.Offset = Vector2.new(-1, 0)
			S.tween(g, 0.8, { Offset = Vector2.new(1, 0) }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
			task.wait(2)
		end
	end)
end

-- un bouton qui respire (celui qu'on attend) ; il se tait sous la souris ou le doigt (l'échelle est celle du survol)
function Fx.respirer(b, S)
	local e = b:FindFirstChildOfClass("UIScale")
	if not e then
		e = Instance.new("UIScale")
		e.Parent = b
	end
	task.spawn(function()
		local gros = false
		while b.Parent do
			if b.GuiState == Enum.GuiState.Idle and not b:GetAttribute("Desactive") then
				gros = not gros
				S.tween(e, 0.48, { Scale = gros and 1.05 or 1 }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
			end
			task.wait(0.5)
		end
	end)
end

return Fx
