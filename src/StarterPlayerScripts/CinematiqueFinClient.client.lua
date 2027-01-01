--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : LE CLIENT (LocalScript StarterPlayerScripts.« CinematiqueFinClient »).
	2026-12-18, mission FIN DE PARTIE (docs/fin_de_partie/cinematique/). Enfants : ModuleScripts « Ecran » et « Effets ».
	Lit ReplicatedStorage.CinematiqueChoregraphie (poses, IK, caméra) et ReplicatedStorage.CinematiqueFin (remotes,
	créés par ServerScriptService.CinematiqueFinServeur).

	Déroulé chez un joueur qui était dans la partie :
	  « intro »  : fondu au noir (0,3 s), bandes cinéma ; l'interface du match est éteinte (HUD, menus, joystick...,
	               rallumée à la fin) ; une fois noir : persos, bots, corps, armes figées, effets de finisher cachés
	               (LocalTransparencyModifier, Enabled = false ; tout est remis à la fin) ; bulles de chat coupées.
	  « debut »  : copie locale des deux premiers (modèles propres du serveur) sur le lieu choisi ; à l'heure serveur
	               t0 le noir s'ouvre ; la chorégraphie tourne sur l'horloge du serveur (tout le monde voit le check au
	               même moment) : poses écrites dans les Transform (PreSimulation), caméra en BindToRenderStep (Last).
	               Interface : Ecran ; effets et sons : Effets.
	  fin        : fondu au noir, on reste dans le noir jusqu'au nouveau perso (retour au lobby, géré par le serveur),
	               puis tout est rangé et le noir s'ouvre sur le lobby (3,5 s de noir au plus).
	SKIP : bouton (souris, doigt, manette) ; le serveur arrête la scène quand tous les spectateurs ont passé.
	Récompenses : ArenaRemotes.Fin (pièces, XP, place, série) et ArenaRemotes.Niveau (LEVEL UP) montrés dans la scène
	(l'écran de fin d'ArenaJeu s'efface devant la cinématique : PATCH.md).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TextChatService = game:GetService("TextChatService")

local joueur = Players.LocalPlayer
local Choreo = require(ReplicatedStorage:WaitForChild("CinematiqueChoregraphie"))
local Ecran = require(script:WaitForChild("Ecran"))
local Effets = require(script:WaitForChild("Effets"))

local FONDU_ENTREE = 0.3   -- s : fondu au noir à l'annonce
local FONDU_DEBUT = 0.45   -- s : le noir s'ouvre sur la scène
local FONDU_FIN = 0.45     -- s : fondu au noir de la fin (le serveur compte le même)
local FONDU_PASSE = 0.3    -- s : fondu au noir quand tout le monde a passé
local NOIR_MAX = 3.5       -- s : noir au plus après la fin, en attendant le retour au lobby
local PRIORITE = Enum.RenderPriority.Last.Value + 20 -- après ArenaJeu (Camera + 1) et ArenaCouteauTouche (Last + 10)

-- ScreenGui laissés allumés pendant la scène (le reste est éteint puis rallumé)
local GARDER = {
	CinematiqueFin = true, ArenaTransition = true, BarrePasseZoneSure = true, ChargementLangue = true,
	ArenaAdminPanneau = true, ArenaAdminAnnonce = true,
	CaissePremierMatch = true, -- (2026-12-28) « FREE CRATE UNLOCKED! » : un nouveau vient de gagner sa première caisse
}
-- ce qui s'éteint (Enabled = false) dans les persos et effets cachés
local ACTIFS = { "ParticleEmitter", "Beam", "Trail", "Light", "Highlight", "BillboardGui", "SurfaceGui", "Fire", "Smoke", "Sparkles" }

Effets.init()

local session = nil
local derniereFin, dernierNiveau = nil, nil

---------------------------------------------------------------------------
-- CACHER LE MATCH (et tout remettre après)
---------------------------------------------------------------------------
local function masquerUn(S, o)
	local M = S.M
	if o:IsA("BasePart") then
		if M.ltm[o] == nil then M.ltm[o] = o.LocalTransparencyModifier end
		M.parts[o] = true
		o.LocalTransparencyModifier = 1
	elseif o:IsA("Humanoid") then
		if M.sauves[o] == nil then M.sauves[o] = { "DisplayDistanceType", o.DisplayDistanceType } end
		o.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	else
		for _, c in ipairs(ACTIFS) do
			if o:IsA(c) then
				if M.sauves[o] == nil then M.sauves[o] = { "Enabled", o.Enabled } end
				o.Enabled = false
				if o:IsA("ParticleEmitter") then pcall(function() o:Clear() end) end
				break
			end
		end
	end
end

local function masquerRacine(S, r)
	if not r or S.M.racines[r] or r == S.dossier then return end
	S.M.racines[r] = true
	masquerUn(S, r)
	for _, d in ipairs(r:GetDescendants()) do masquerUn(S, d) end
	table.insert(S.M.conns, r.DescendantAdded:Connect(function(d)
		if session == S then masquerUn(S, d) end
	end))
end

local function aCacher(enfant)
	if enfant.Name == "ArmeFigee" or enfant.Name == "ArenaBots" or enfant.Name == "ArenaFinishers"
		or enfant.Name == "ArenaEffetsLocaux" then
		return true
	end
	return enfant:IsA("Model") and enfant:FindFirstChildOfClass("Humanoid") ~= nil
end

local function masquerMonde(S)
	for _, j in ipairs(Players:GetPlayers()) do
		if j.Character then masquerRacine(S, j.Character) end
	end
	for _, enfant in ipairs(workspace:GetChildren()) do
		if enfant ~= S.dossier and aCacher(enfant) then masquerRacine(S, enfant) end
	end
	-- arme en main (vue à la 1re personne) et autres objets accrochés à la caméra
	local cam = workspace.CurrentCamera
	for _, enfant in ipairs(cam:GetChildren()) do
		if enfant ~= S.dof and enfant ~= S.cc and not enfant:IsA("PostEffect") then masquerRacine(S, enfant) end
	end
	-- effets des skins accrochés au terrain
	for _, a in ipairs(workspace.Terrain:GetChildren()) do
		if a:IsA("Attachment") then
			for _, d in ipairs(a:GetDescendants()) do masquerUn(S, d) end
		end
	end
	table.insert(S.M.conns, workspace.ChildAdded:Connect(function(enfant)
		if session == S and enfant ~= S.dossier then
			task.defer(function()
				if session == S and enfant.Parent and aCacher(enfant) then masquerRacine(S, enfant) end
			end)
		end
	end))
end

local function eteindreGuis(S)
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	if not pg then return end
	local function gerer(gui)
		if not gui:IsA("ScreenGui") or GARDER[gui.Name] or S.G.guis[gui] ~= nil then return end
		S.G.guis[gui] = gui.Enabled
		gui.Enabled = false
		table.insert(S.G.conns, gui:GetPropertyChangedSignal("Enabled"):Connect(function()
			if session == S and S.G.actif and gui.Enabled then
				S.G.guis[gui] = true -- quelqu'un veut l'allumer : ce sera fait à la fin
				gui.Enabled = false
			end
		end))
	end
	for _, g in ipairs(pg:GetChildren()) do gerer(g) end
	table.insert(S.G.conns, pg.ChildAdded:Connect(gerer))
	local bulle = TextChatService:FindFirstChildOfClass("BubbleChatConfiguration")
	if bulle then
		S.G.bulle = { bulle, bulle.Enabled }
		bulle.Enabled = false
	end
end

local function toutRemettre(S)
	S.G.actif = false
	for _, c in ipairs(S.G.conns) do c:Disconnect() end
	for _, c in ipairs(S.M.conns) do c:Disconnect() end
	for gui, voulu in pairs(S.G.guis) do
		if gui.Parent then gui.Enabled = voulu end
	end
	if S.G.bulle and S.G.bulle[1].Parent then S.G.bulle[1].Enabled = S.G.bulle[2] end
	for p, v in pairs(S.M.ltm) do
		if p.Parent then p.LocalTransparencyModifier = v end
	end
	for o, sauve in pairs(S.M.sauves) do
		if o.Parent then pcall(function() o[sauve[1]] = sauve[2] end) end
	end
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function montrerCaisse(oui)
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	local g = pg and pg:FindFirstChild("CaissePremierMatch")
	if g and g.Enabled ~= oui then g.Enabled = oui end
end

local function une(S, cle, x, fenetre, f)
	if S.fait[cle] or x < 0 then return end
	S.fait[cle] = true
	if x <= fenetre then f() end -- arrivé en retard : on ne rejoue pas un moment passé depuis longtemps
end

local function commencerSortie(S, duree)
	if S.sortie then return end
	S.sortie = true
	Effets.couperMusique(duree + 0.9)
	S.ecran:fermer()
	S.ecran:noir(1, duree)
	S.noirA = os.clock() + duree
	task.spawn(function()
		local t0 = os.clock()
		while session == S do
			local maintenant = os.clock()
			if maintenant >= S.noirA then
				if S.nouveauPerso and maintenant - S.nouveauPerso > 0.3 then break end
				local limite = (S.finServeur or t0) + NOIR_MAX
				if maintenant > limite then break end
			end
			task.wait()
		end
		if session == S then
			-- appelé plus bas (défini après)
			S.nettoyer()
		end
	end)
end

local function image(S)
	if session ~= S then return end
	for p in pairs(S.M.parts) do
		if p.Parent then p.LocalTransparencyModifier = 1 end
	end
	UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	UserInputService.MouseIconEnabled = true
	if not S.plan then return end
	local cam = workspace.CurrentCamera
	local r = workspace:GetServerTimeNow() - S.t0
	local plan = S.plan
	local tau = Choreo.tempsScene(math.max(0, r), plan.decal)
	local cf, fov, focus, net = Choreo.camera(plan, tau)
	local I = plan.IMPACT_REEL
	-- (2026-12-19) musique de fin, calée pour que son drop tombe sur le check
	une(S, "musique", r, 1e9, function() Effets.musique(I, r) end)
	-- (2027-01-01) à chaque contact du long check, l'image encaisse : coup de zoom et tremblement (proportionnels à la focale)
	local zoom, secousse, eclat = 0, 0, 0
	if plan.check then
		for _, c in ipairs(plan.check.coups) do
			local d = r - c.reel
			if d >= 0 and d < 0.5 then
				zoom = math.max(zoom, c.force * math.exp(-d / 0.11))
				secousse = math.max(secousse, c.force * math.max(0, 1 - d / 0.26) ^ 2)
				if c.sorte == "explosion" then eclat = math.exp(-d / 0.16) end
			end
		end
	end
	if r >= I and r < I + 0.7 then
		zoom = math.max(zoom, 1.3 * math.exp(-(r - I) / 0.16))
		secousse = math.max(secousse, 2.2 * math.max(0, 1 - (r - I) / 0.6) ^ 2)
		eclat = math.max(eclat, 1.6 * math.exp(-(r - I) / 0.2))
	end
	fov *= 1 - 0.085 * zoom
	if secousse > 0 then
		local n, a = os.clock() * 34, math.rad(fov) * 0.05 * secousse
		cf = cf * CFrame.Angles(math.noise(n, 1.3) * a, math.noise(n, 7.1) * a, math.noise(n, 3.7) * 0.035 * secousse)
	end
	-- la charge, avant le drop : les couleurs s'éteignent et l'image se resserre ; tout se rallume d'un coup au check parfait
	local charge = 0
	if plan.check and r < I then charge = math.clamp((r - (I - 2.45 * 0.46875)) / 0.75, 0, 1) end
	if S.cc then
		S.cc.Brightness = -0.09 * charge + 0.10 * eclat
		S.cc.Saturation = 0.12 - 0.50 * charge + 0.22 * eclat
		S.cc.Contrast = 0.06 + 0.16 * charge
	end
	if S.eclairage then
		-- plein pendant le check, puis il s'efface avant les cartes
		local u = math.clamp((r - 0.4) / 0.8, 0, 1) * (1 - math.clamp((r - I - 1.2) / 1.2, 0, 1) * 0.6)
		S.eclairage(cf.Position, cf.Position + cf.LookVector * focus, 0.45 * u) -- (à 1,5, les peaux claires devenaient toutes blanches)
	end
	S.ecran:serrer(math.floor(charge * 100 + 0.5) / 100)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = cf
	cam.FieldOfView = fov
	if S.dof then
		S.dof.FocusDistance = focus
		S.dof.InFocusRadius = net or 8
		S.dof.FarIntensity = (net and net < 4) and 0.7 or 0.28
	end
	-- interface : haut des têtes à l'écran
	local positions = {}
	for i, A in pairs(S.acteurs) do
		local tete = A.tete
		if tete and tete.Parent then
			local v, devant = cam:WorldToViewportPoint(tete.CFrame * Vector3.new(0, tete.Size.Y / 2 + 0.25, 0))
			if devant then positions[i] = Vector2.new(v.X, v.Y) end
		end
	end
	-- l'interface compte en temps de l'ancienne scène : les étiquettes pendant l'approche, les cartes après le check parfait
	local tauI = tau
	if plan.decal > 0 then tauI = tau < 1.5 and tau or math.max(1.5, tau - plan.decal) end
	-- (2027-01-01) « FREE CRATE UNLOCKED! » attend la fin du check : elle tombait juste entre les deux visages
	if plan.check then montrerCaisse(tau - plan.decal > 2.6) end
	if not S.sortie then S.ecran:maj(tauI, positions, cam.ViewportSize) end
	-- moments
	une(S, "ouverture", r, 1e9, function() S.ecran:noir(0, FONDU_DEBUT) end)
	if plan.check then
		local coups = plan.check.coups
		for k, c in ipairs(coups) do
			-- le souffle du bras, avant les contacts qui comptent
			if c.force >= 0.5 and c.sorte ~= "tape" then
				une(S, "souffle" .. k, r - (c.reel - Effets.avanceSouffle(1.7)), 0.12, function() Effets.souffle(0.30 + 0.30 * c.force, 1.7) end)
			end
			une(S, "coup" .. k, r - c.reel, 0.2, function()
				Effets.sonCoup(c.sorte, c.force, k)
				for _, p in ipairs(c.points) do Effets.coup(S.dossier, c.sorte, p, c.normale, c.force, (k - 1) / #coups) end
				if c.sorte == "explosion" or c.sorte == "prise" then
					S.ecran:impact(c.sorte == "explosion" and 0.6 or 0.3)
					local v = cam:WorldToViewportPoint(c.points[1])
					S.ecran:jaillir(Vector2.new(v.X, v.Y), cam.ViewportSize, c.force * 0.7)
				end
			end)
		end
		-- la montée de la charge : un long souffle dont le sommet tombe sur le drop
		une(S, "montee", r - (I - Effets.avanceSouffle(0.36)), 0.3, function() Effets.souffle(0.9, 0.36) end)
		for _, A in pairs(S.acteurs) do
			if A.trainees then
				for _, regler in ipairs(A.trainees) do regler(r > I - 17 * 0.46875 and r < I + 0.25) end
				A.charge(r < I + 0.1 and charge or 0)
			end
		end
	end
	une(S, "elan", r - (I - Effets.avance("FIN_Elan")), 0.3, function() Effets.son("FIN_Elan") end)
	une(S, "check", r - I, 0.4, function()
		-- (2026-12-19) le vrai high five en 3 couches (corps, claquement, coup sourd)... et l'éclat qui brille par-dessus
		Effets.son("FIN_Clap")
		Effets.son("FIN_ClapCrack")
		Effets.son("FIN_ClapCoup")
		Effets.son("FIN_Eclat")
		Effets.check(S.dossier, S.plan.contactMonde, S.plan.solo and S.lieu.LookVector or S.lieu.RightVector, 1.8, plan.check ~= nil)
		if plan.check then
			-- (2027-01-01) sur le drop : le coup sourd, l'onde au sol et les lignes de vitesse en plus
			Effets.son("FIN_Choc", 0.9, 0.62)
			Effets.final(S.dossier, plan.contactMonde, S.lieu.Position)
			local v = cam:WorldToViewportPoint(plan.contactMonde)
			S.ecran:jaillir(Vector2.new(v.X, v.Y), cam.ViewportSize, 1)
		end
		S.ecran:impact()
	end)
	une(S, "cartes", tauI - Ecran.MOMENTS.CARTES, 0.6, function()
		Effets.son("FIN_Cartes")
		Effets.confettis(S.dossier, S.lieu * Vector3.new(0, 0.3, 2.6))
	end)
	une(S, "classement", tauI - Ecran.MOMENTS.CLASSEMENT - 0.15, 0.6, function()
		if S.ecran.panneau then Effets.son("FIN_Pop") end
	end)
	if r >= plan.DUREE_REELLE then commencerSortie(S, FONDU_FIN) end
end

-- poses (PreSimulation : après l'Animator, avant le moteur ; recommandation « Avatar Joint Upgrade »)
local function poser(S)
	if session ~= S or not S.plan then return end
	local r = workspace:GetServerTimeNow() - S.t0
	local tau = Choreo.tempsScene(math.max(0, r), S.plan.decal)
	local poses = Choreo.poses(S.plan, tau)
	for role, pose in pairs(poses) do
		local A = S.parRole[role]
		if A and A.rig then
			if A.mode == "pieces" then
				-- secours : toutes les pièces ancrées, placées par la cinématique directe
				local w = Choreo.monde(A.rig, pose)
				local liste, cfs = {}, {}
				for nom, cf in pairs(w) do
					local p = A.rig.parts[nom]
					if p then
						table.insert(liste, p)
						table.insert(cfs, cf)
					end
				end
				workspace:BulkMoveTo(liste, cfs, Enum.BulkMoveMode.FireCFrameChanged)
			else
				-- contrôle : la main droite est-elle bien là où la pose précédente l'a mise ? (sinon : secours)
				if A.attendu then
					local ecart = (A.rig.parts.RightHand.Position - A.attendu).Magnitude
					A.ecarts = ecart > 0.35 and (A.ecarts or 0) + 1 or 0
					if A.ecarts >= 8 then
						A.mode = "pieces"
						for _, p in pairs(A.rig.parts) do p.Anchored = true end
						warn("[CinematiqueFin] articulations non suivies : pièces placées directement")
					end
				end
				Choreo.appliquer(A.rig, pose)
				if r < 3 then A.attendu = Choreo.monde(A.rig, pose).RightHand.Position else A.attendu = nil end
			end
		end
	end
end

---------------------------------------------------------------------------
-- MESSAGES DU SERVEUR
---------------------------------------------------------------------------
local function nettoyer(S)
	if session == S then session = nil end
	pcall(function() RunService:UnbindFromRenderStep("CinematiqueFin") end)
	for _, c in ipairs(S.conns) do c:Disconnect() end
	toutRemettre(S)
	montrerCaisse(true)
	if S.dossier then S.dossier:Destroy() end
	if S.dof then S.dof:Destroy() end
	if S.cc then S.cc:Destroy() end
	if S.fovAvant then workspace.CurrentCamera.FieldOfView = S.fovAvant end
	Effets.detruire()
	local ecran = S.ecran
	ecran:noir(0, 0.4)
	task.delay(0.45, function() ecran:detruire() end)
end

local function commencer()
	if session then nettoyer(session) end
	local S = {
		fait = {}, conns = {}, acteurs = {}, parRole = {},
		M = { parts = {}, ltm = {}, sauves = {}, racines = {}, conns = {} },
		G = { guis = {}, conns = {}, actif = true },
	}
	S.nettoyer = function() nettoyer(S) end
	session = S
	local cam = workspace.CurrentCamera
	S.fovAvant = cam.FieldOfView
	S.ecran = Ecran.nouveau(joueur, cam)
	S.ecran:noir(1, FONDU_ENTREE)
	S.ecran:bandes(true)
	eteindreGuis(S)
	RunService:BindToRenderStep("CinematiqueFin", PRIORITE, function() image(S) end)
	table.insert(S.conns, RunService.PreSimulation:Connect(function() poser(S) end))
	table.insert(S.conns, joueur.CharacterAdded:Connect(function() S.nouveauPerso = os.clock() end))
	task.delay(FONDU_ENTREE, function()
		if session == S then masquerMonde(S) end
	end)
	return S
end

local function estMoi(l)
	if type(l) ~= "table" or l.bot then return false end
	if l.userId then return l.userId == joueur.UserId end
	return l.nom == joueur.DisplayName
end

local function lancer(d)
	local S = session or commencer()
	if S.plan or type(d) ~= "table" or typeof(d.lieu) ~= "CFrame" then return end
	S.t0 = tonumber(d.t0) or workspace:GetServerTimeNow()
	S.lieu = d.lieu
	local dossier = Instance.new("Folder")
	dossier.Name = "CinematiqueFinScene"
	dossier.Parent = workspace
	S.dossier = dossier
	-- les deux premiers : copies locales des modèles propres du serveur
	local acteursRS = ReplicatedStorage:FindFirstChild("CinematiqueFin") and ReplicatedStorage.CinematiqueFin:FindFirstChild("Acteurs")
	local rigs = {}
	for i, a in ipairs(d.acteurs or {}) do
		local src = typeof(a.modele) == "Instance" and a.modele or nil
		if not src and acteursRS and a.nomModele then src = acteursRS:WaitForChild(a.nomModele, 2) end
		local ok, m = pcall(function() return src and src:Clone() end)
		if ok and m then
			for _, p in ipairs(m:GetDescendants()) do
				if p:IsA("BasePart") then
					p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
					p.LocalTransparencyModifier = 0
				end
			end
			local hum = m:FindFirstChildOfClass("Humanoid")
			if hum then pcall(function() hum.EvaluateStateMachine = false end) end
			m:PivotTo(S.lieu * CFrame.new(0, -60, 0)) -- sous le sol jusqu'à la première pose
			m.Parent = dossier
			local rig = Choreo.rig(m)
			S.acteurs[i] = { modele = m, rig = rig, tete = m:FindFirstChild("Head"), ligne = a }
			rigs[i] = rig or false
		end
	end
	local r1 = rigs[1] or nil
	local r2 = rigs[2] or nil
	S.plan = Choreo.plan(S.lieu, r1, r2, { egalite = d.egalite ~= nil, cam = tonumber(d.cam) or 15 })
	if S.plan.solo then
		local i = r1 and 1 or 2
		S.parRole.solo = S.acteurs[i]
	else
		S.parRole[1], S.parRole[2] = S.acteurs[1], S.acteurs[2]
		if S.plan.check then S.eclairage = Effets.eclairage(S.dossier) end
		for role = 1, 2 do
			local A = S.acteurs[role]
			if A and A.rig and S.plan.check then
				local P = A.rig.parts
				A.trainees = { Effets.trainees(P.RightHand, role), Effets.trainees(P.LeftHand, role) }
				A.charge = Effets.charge(P.RightHand, role)
			end
		end
	end
	-- un acteur sans rig R15 complet (rare) : debout, immobile, à sa place
	for i, A in pairs(S.acteurs) do
		if not A.rig then
			local x = (i == 1) and 2 or -2
			A.modele:PivotTo(S.lieu * CFrame.new(x, 3, 0.6) * CFrame.Angles(0, (i == 1) and math.pi / 2 or -math.pi / 2, 0))
			for _, p in ipairs(A.modele:GetDescendants()) do
				if p:IsA("BasePart") then p.Anchored = true end
			end
		end
	end
	-- image : mise au point sur les deux premiers, couleurs un peu plus vives
	local cam = workspace.CurrentCamera
	S.dof = Instance.new("DepthOfFieldEffect")
	S.dof.Name = "CinematiqueFinFlou"
	S.dof.FarIntensity = 0.28
	S.dof.NearIntensity = 0
	S.dof.InFocusRadius = 8
	S.dof.FocusDistance = 12
	S.dof.Parent = cam
	S.cc = Instance.new("ColorCorrectionEffect")
	S.cc.Name = "CinematiqueFinCouleurs"
	S.cc.Contrast = 0.06
	S.cc.Saturation = 0.12
	S.cc.Parent = cam
	-- interface
	S.ecran:configurer(d, estMoi)
	S.ecran.surPasser = function()
		local ev = ReplicatedStorage:FindFirstChild("CinematiqueFin") and ReplicatedStorage.CinematiqueFin:FindFirstChild("Evenement")
		if ev then ev:FireServer("passer") end
	end
	if derniereFin and os.clock() - derniereFin.t < 30 then S.ecran:recompenses(derniereFin.data) end
	if dernierNiveau and os.clock() - dernierNiveau.t < 30 then S.ecran:niveau(dernierNiveau.niveau) end
end

local function finir()
	local S = session
	if not S then return end
	S.finServeur = os.clock()
	commencerSortie(S, S.plan and FONDU_PASSE or 0.2)
end

---------------------------------------------------------------------------
-- BRANCHEMENTS
---------------------------------------------------------------------------
task.spawn(function()
	local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes", 1e9)
	local fin = remotes:WaitForChild("Fin", 1e9)
	fin.OnClientEvent:Connect(function(data)
		derniereFin = { data = data, t = os.clock() }
		if session and session.plan then session.ecran:recompenses(data) end
	end)
	local niveau = remotes:WaitForChild("Niveau", 1e9)
	niveau.OnClientEvent:Connect(function(n)
		dernierNiveau = { niveau = n, t = os.clock() }
		if session and session.plan then session.ecran:niveau(n) end
	end)
end)

task.spawn(function()
	local dossier = ReplicatedStorage:WaitForChild("CinematiqueFin", 1e9)
	local ev = dossier:WaitForChild("Evenement", 1e9)
	ev.OnClientEvent:Connect(function(quoi, d)
		if quoi == "intro" then
			commencer()
		elseif quoi == "debut" then
			lancer(d)
		elseif quoi == "passes" then
			if session and session.plan and type(d) == "table" then session.ecran:passes(tonumber(d.n) or 0, tonumber(d.total) or 1) end
		elseif quoi == "fin" then
			finir()
		end
	end)
end)
