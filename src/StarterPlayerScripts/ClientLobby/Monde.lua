--[[
	SIX SHOTS — LOBBY : MONDE (ModuleScript, enfant de ClientLobby) — 2026-12-11, mission LOBBY
	Ce qui vit dans le lobby, vu par chaque joueur :
	  - les CAISSES 3D (ReplicatedStorage.LobbyCaisses.<id>) sur leurs socles, qui tournent doucement, et les piles de
	    caisses de décor ; la caisse de Noël seulement pendant l'événement ;
	  - le PRÉSENTOIR de l'armurerie : TON Sheriff équipé, qui tourne (change dès que tu changes de skin) ;
	  - le grand panneau du PASSE : TON palier, ta barre d'XP et la prochaine récompense.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local joueur = Players.LocalPlayer

local M = {}

-- copie « décor » d'un modèle : ancré, sans collision ni requête
local function copieDecor(source)
	local m = source:Clone()
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		elseif p:IsA("Script") or p:IsA("LocalScript") then
			p:Destroy()
		end
	end
	return m
end

-- pose un modèle : le centre du dessous sur le point, face avant vers le regard (marqueurs du modèle si présents)
local function poser(m, cfSol)
	local dessous = m:FindFirstChild("Marqueur_Dessous", true)
	local cf, taille = m:GetBoundingBox()
	local bas = dessous and dessous.Position or (cf.Position - Vector3.new(0, taille.Y / 2, 0))
	local decal = m:GetPivot().Position - bas
	m:PivotTo(CFrame.new(cfSol.Position + decal) * cfSol.Rotation)
end

function M.init(ctx)
	local C, Et, S = ctx.C, ctx.Et, ctx.S
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if not marqueurs then return end
		local dossier = Instance.new("Folder")
		dossier.Name = "LobbyDecorClient"
		dossier.Parent = workspace
		local tournants = {} -- { modele, base (CFrame), vitesse, phase }

		-----------------------------------------------------------------------
		-- CAISSES
		-----------------------------------------------------------------------
		local caisses = ReplicatedStorage:WaitForChild("LobbyCaisses", 10)
		local noel = {}
		if caisses then
			for _, c in ipairs(C.CAISSES) do
				local socle = marqueurs:FindFirstChild("Socle_Caisse_" .. c.id)
				local src = caisses:FindFirstChild(c.id)
				if socle and src then
					local m = copieDecor(src)
					m.Parent = dossier
					poser(m, socle.CFrame)
					table.insert(tournants, { modele = m, base = m:GetPivot(), vitesse = 0.35, phase = c.ordre })
					if c.evenement == "noel" then table.insert(noel, m) end
				end
			end
			for _, d in ipairs(marqueurs:GetChildren()) do
				if string.match(d.Name, "^Deco_Caisse_%d+$") and d:IsA("BasePart") then
					local src = caisses:FindFirstChild(tostring(d:GetAttribute("Type") or "Starter"))
					if src then
						local m = copieDecor(src)
						-- mise à l'échelle sur la boîte du marqueur
						local _, taille = m:GetBoundingBox()
						local k = d.Size.X / math.max(0.1, taille.X)
						if math.abs(k - 1) > 0.02 then m:ScaleTo(k) end
						m.WorldPivot = (m:GetBoundingBox()) -- pivot = centre de la caisse (comme le marqueur)
						m:PivotTo(d.CFrame)
						m.Parent = dossier
					end
				end
			end
		end
		Et.surChange(function()
			for _, m in ipairs(noel) do m.Parent = Et.noelActif() and dossier or nil end
		end)

		-----------------------------------------------------------------------
		-- PRÉSENTOIR : TON Sheriff équipé
		-----------------------------------------------------------------------
		local presentoir = marqueurs:FindFirstChild("Presentoir_Arme")
		local armeActuelle, idActuel
		local function majArme()
			if not presentoir then return end
			local id = Et.etat.eqS or joueur:GetAttribute("Skin")
			if id == idActuel then return end
			idActuel = id
			if armeActuelle then
				for i, t in ipairs(tournants) do
					if t.modele == armeActuelle then table.remove(tournants, i) break end
				end
				armeActuelle:Destroy()
				armeActuelle = nil
			end
			local src = S.modeleArme("Sheriff", id)
			if not src then return end
			local m = Instance.new("Model")
			for _, p in ipairs(src:GetDescendants()) do
				if p:IsA("BasePart") and p.Transparency < 0.95 then
					local c = p:Clone()
					for _, ch in ipairs(c:GetChildren()) do
						if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal")) then ch:Destroy() end
					end
					c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
					c.Parent = m
				end
			end
			local cf = m:GetBoundingBox()
			m.WorldPivot = cf
			m:ScaleTo(2.2) -- bien visible (le Sheriff fait ~2,3 studs)
			m:PivotTo(presentoir.CFrame)
			m.Parent = dossier
			armeActuelle = m
			table.insert(tournants, { modele = m, base = presentoir.CFrame, vitesse = 0.6, phase = 0, flotte = true })
		end
		Et.surChange(majArme)

		-----------------------------------------------------------------------
		-- PANNEAU DU PASSE (à toi)
		-----------------------------------------------------------------------
		local tableau = marqueurs:FindFirstChild("Tableau_Passe")
		if tableau then
			local g = Instance.new("SurfaceGui")
			g.Face = Enum.NormalId.Front
			g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
			g.PixelsPerStud = 30
			g.LightInfluence = 0
			g.Brightness = 1.6
			g.Adornee = tableau
			g.Parent = joueur:WaitForChild("PlayerGui")
			local fond = S.cadre(g, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = S.THEME.fond })
			S.arrondi(fond, 20)
			local trait = Instance.new("UIStroke")
			trait.Thickness = 10
			trait.Color = S.THEME.premium
			trait.Parent = fond
			local titre = S.texte(fond, { Position = UDim2.fromScale(0.04, 0.05), Size = UDim2.fromScale(0.92, 0.2), Text = "BATTLE PASS  -  " .. C.PASSE.NOM,
				Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.premium })
			S.contourTexte(titre, 3, Color3.new(0, 0, 0), 0)
			local niv = S.texte(fond, { Position = UDim2.fromScale(0.04, 0.28), Size = UDim2.fromScale(0.92, 0.26), Text = "TIER 1 / 50",
				Font = S.F.titre, TextScaled = true })
			S.contourTexte(niv, 3, Color3.new(0, 0, 0), 0)
			local barreFond = S.cadre(fond, { Position = UDim2.fromScale(0.06, 0.6), Size = UDim2.fromScale(0.88, 0.1), BackgroundColor3 = S.THEME.carte2 })
			S.arrondi(barreFond, 12)
			local barre = S.cadre(barreFond, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = S.THEME.accent })
			S.arrondi(barre, 12)
			local suivant = S.texte(fond, { Position = UDim2.fromScale(0.04, 0.76), Size = UDim2.fromScale(0.92, 0.16), Text = "",
				Font = S.F.gras, TextScaled = true, TextColor3 = S.THEME.gris })
			Et.surChange(function(etat)
				local n = tonumber(etat.niv) or 1
				local xp, xpMax = tonumber(etat.xp) or 0, math.max(1, tonumber(etat.xpMax) or 100)
				niv.Text = "TIER " .. n .. " / " .. C.PASSE.PALIERS_MAX
				barre.Size = UDim2.fromScale(math.clamp(xp / xpMax, 0, 1), 1)
				local r = C.PASSE.GRATUIT[n + 1]
				suivant.Text = r and ("NEXT: " .. C.texteRecompense(r)) or "MAX TIER REACHED!"
			end)
		end

		-----------------------------------------------------------------------
		-- ROTATION (seulement quand on est dans le lobby)
		-----------------------------------------------------------------------
		RunService.RenderStepped:Connect(function()
			if not ctx.dansLobby() then return end
			local t = os.clock()
			for _, e in ipairs(tournants) do
				if e.modele.Parent then
					local h = e.flotte and math.sin(t * 1.3) * 0.25 or 0
					e.modele:PivotTo(e.base * CFrame.new(0, h, 0) * CFrame.Angles(0, t * e.vitesse + e.phase, 0))
				end
			end
		end)
	end)
end

return M
