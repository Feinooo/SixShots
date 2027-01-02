-- Outils d'essai du pilote (Edit, par execute_luau) : crée deux modules PROVISOIRES, à retirer avant toute sauvegarde par _G.SANS_ESSAI().
--   client : T = require(ReplicatedStorage.ZZ_TestOutils)  -> T.entrer("Switchback", "K_Switchback", "Gridlock"), T.textes, T.boutons, T.A
--   serveur : S = require(ServerStorage.ZZ_TestServeur)    -> S.place(), S.kills(n, ecart, distance), S.renaitre()
-- Les six objets des bundles sont visibles pendant l'essai : « Test », « sorties », 0 (Studio seulement).
local RS, SS = game:GetService("ReplicatedStorage"), game:GetService("ServerStorage")
function _G.SANS_ESSAI()
	for _, x in ipairs({ { RS, "ZZ_TestOutils" }, { SS, "ZZ_TestServeur" } }) do
		local o = x[1]:FindFirstChild(x[2])
		if o then o:Destroy() end
	end
	SS:SetAttribute("TestPasAdmin", nil)
	RS:SetAttribute("SortiesTest", nil)
	local r = {}
	for _, o in ipairs(game:GetDescendants()) do
		local ok, v = pcall(function() return o:GetAttribute("PROVISOIRE") end)
		if ok and v then table.insert(r, o:GetFullName()) end
	end
	return r
end
_G.SANS_ESSAI()

local m = Instance.new("ModuleScript")
m.Name = "ZZ_TestOutils"
m:SetAttribute("PROVISOIRE", true)
m.Source = [==[
-- PROVISOIRE (tests du pilote, retiré avant toute sauvegarde)
local M = {}
local RS = game:GetService("ReplicatedStorage")
local H = game:GetService("HttpService")
local moi = game:GetService("Players").LocalPlayer
function M.demarrer(pieces, starter, parties)
	local t0 = os.clock()
	while not moi:GetAttribute("Lobby") and os.clock() - t0 < 50 do task.wait(0.5) end
	task.spawn(function() while true do pcall(function() RS.ArenaRemotes.Actif:FireServer() end) task.wait(10) end end)
	task.wait(4)
	M.A("Test", "sorties", 0)
	if pieces then M.A("Test", "pieces", pieces) end
	if starter then M.A("ChoisirStarter", starter) end
	if parties then M.A("Test", "parties", parties) end
	return "pret"
end
function M.A(...) local r = { RS.ArenaRemotes.Lobby:InvokeServer(...) } task.wait(0.2) return r end
function M.etat() return H:JSONDecode(moi:GetAttribute("Lobby")) end
function M.glob() return H:JSONDecode(RS:GetAttribute("LobbyGlobal")) end
local function vis(l)
	local v, p = l.Visible, l.Parent
	while p and p ~= moi.PlayerGui do
		if (p:IsA("GuiObject") and not p.Visible) or (p:IsA("ScreenGui") and not p.Enabled) then return false end
		p = p.Parent
	end
	return v
end
function M.textes(motif)
	local res = {}
	for _, l in ipairs(moi.PlayerGui:GetDescendants()) do
		if (l:IsA("TextLabel") or l:IsA("TextButton")) and l.Text ~= "" and (not motif or string.find(l.Text, motif)) and vis(l) then
			table.insert(res, string.format("%s | %d,%d", l.Text, l.AbsolutePosition.X + l.AbsoluteSize.X / 2, l.AbsolutePosition.Y + l.AbsoluteSize.Y / 2))
		end
	end
	return res
end
function M.boutons(filtre)
	local res = {}
	for _, b in ipairs(moi.PlayerGui:GetDescendants()) do
		if b:IsA("GuiButton") and b.AbsoluteSize.X > 20 and vis(b) then
			local t = b:IsA("TextButton") and b.Text or ""
			if t == "" then for _, l in ipairs(b:GetDescendants()) do if l:IsA("TextLabel") and l.Text ~= "" and l.Visible then t = t .. l.Text .. " / " end end end
			if not filtre or string.find(b.Name .. t, filtre) then
				table.insert(res, string.format("%s | %s | %d,%d", b.Name, string.sub(t, 1, 60), b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2))
			end
		end
	end
	return res
end
-- le bouton (chemin complet) dont le texte est exactement t
function M.chemin(t)
	for _, l in ipairs(moi.PlayerGui:GetDescendants()) do
		if (l:IsA("TextLabel") or l:IsA("TextButton")) and l.Text == t and vis(l) then
			local b = l
			while b and not b:IsA("GuiButton") do b = b.Parent if b == moi.PlayerGui then b = nil end end
			if b then return b:GetFullName() end
		end
	end
end
-- donner sans passer par une caisse : Sheriff = « S:<id> », couteau = « K:<id> »
function M.donner(id)
	return M.A("Test", "doublon", (string.sub(id, 1, 2) == "K_" and "K:" or "S:") .. id)
end
function M.equiper(sheriff, couteau)
	local r = {}
	if sheriff then M.donner(sheriff) r.s = M.A("Equiper", "sheriff", sheriff) end
	if couteau then M.donner(couteau) r.k = M.A("Equiper", "couteau", couteau) end
	return r
end
local function dans() return moi:GetAttribute("EnArene") and moi.Character and moi.Character:FindFirstChildOfClass("Tool") end
M.dans = dans
function M.entrer(sheriff, couteau, carte, pieces)
	local r = { M.demarrer(pieces or 20000, "Frontier", 5) }
	r.e = M.equiper(sheriff, couteau)
	task.wait(1)
	local t0 = os.clock()
	local adm = RS:FindFirstChild("AdminTest", true)
	repeat
		if RS:GetAttribute("Etat") ~= "Match" then
			RS.ArenaRemotes.Jouer:FireServer(true)
			adm:FireServer("choisirCarte", carte or "Gridlock")
		end
		task.wait(1)
	until dans() or os.clock() - t0 > 60
	adm:FireServer("pause")
	r.t, r.carte = os.clock() - t0, RS:GetAttribute("CarteId")
	return r
end
function M.regard(v)
	local h = moi.Character.HumanoidRootPart
	moi:SetAttribute("EntreeArene", true)
	task.wait(0.15)
	h.CFrame = CFrame.lookAt(h.Position, h.Position + (v or Vector3.new(-0.1988501399755478, 0, 0.980029821395874)))
	moi:SetAttribute("EntreeArene", false)
	task.wait(0.4)
	return tostring(workspace.CurrentCamera.CFrame.LookVector)
end
function M.reste()
	local n = 0
	for _, f in ipairs(workspace:GetDescendants()) do if f.Name == "ArenaFinishers" then n += #f:GetDescendants() end end
	return n
end
-- durée des images pendant « duree » secondes : moyenne, pire, nombre au-dessus de 25 ms
function M.images(duree)
	local t, fin = {}, os.clock() + duree
	local c = game:GetService("RunService").RenderStepped:Connect(function(dt) table.insert(t, dt * 1000) end)
	repeat task.wait() until os.clock() > fin
	c:Disconnect()
	local s, pire, n = 0, 0, 0
	for _, x in ipairs(t) do s += x pire = math.max(pire, x) if x > 25 then n += 1 end end
	return { images = #t, moyenne = s / #t, pire = pire, lentes = n }
end
return M
]==]
m.Parent = RS

local s = Instance.new("ModuleScript")
s.Name = "ZZ_TestServeur"
s:SetAttribute("PROVISOIRE", true)
s.Source = [==[
-- PROVISOIRE (tests du pilote, retiré avant toute sauvegarde)
local S = {}
local V = Vector3.new
S.SOLEIL = CFrame.lookAt(V(2308, 2.6953, 62), V(2308, 2.6953, 62) + V(-0.1988501399755478, 0, 0.980029821395874))
S.OUVERT = S.SOLEIL
S.morts = 0
local function j() return game.Players:GetPlayers()[1] end
function S.place(cf) S.OUVERT = cf or S.SOLEIL j().Character:PivotTo(S.OUVERT) return tostring(S.OUVERT) end
function S.ici() S.OUVERT = j().Character:GetPivot() return tostring(S.OUVERT) end
function S.soin() local h = j().Character:FindFirstChildOfClass("Humanoid") h.MaxHealth = 1e6 h.Health = 1e6 end
-- pose n bots devant le joueur ; chacun reste là jusqu'à ce que le joueur le tue (ou 3 s)
function S.kills(n, dt, dist, haut, cote, vie)
	local rep, l = S.OUVERT, {}
	for _, b in ipairs(workspace.ArenaBots:GetChildren()) do
		if b:FindFirstChild("Humanoid") and b.Humanoid.Health > 0 and #l < n then table.insert(l, b) end
	end
	S.morts = 0
	task.spawn(function()
		for i, b in ipairs(l) do
			b.HumanoidRootPart.Anchored = true
			b.Humanoid.Health = vie or 10
			b:PivotTo(rep * CFrame.new((cote or 0) + (i % 2 == 0 and 1.5 or -1.5) * (n > 1 and 1 or 0), haut or 0, -(dist or 6)) * CFrame.Angles(0, math.pi, 0))
			local t0 = os.clock()
			repeat task.wait() until b.Humanoid.Health <= 0 or os.clock() - t0 > 4
			if b.Humanoid.Health <= 0 then S.morts += 1 end
			task.wait(math.max(0, (dt or 0.5) - (os.clock() - t0)))
		end
	end)
	return #l
end
function S.renaitre()
	local p = j()
	p.Character.Humanoid.Health = 0
	local t0 = os.clock()
	task.wait(2)
	repeat task.wait(0.25) until (p.Character and p.Character:FindFirstChild("Humanoid") and p.Character.Humanoid.Health > 0 and p.Backpack:FindFirstChild("Knife")) or os.clock() - t0 > 20
	task.wait(0.8)
	p.Character:PivotTo(S.OUVERT)
	return os.clock() - t0
end
return S
]==]
s.Parent = SS
return "modules d'essai posés (PROVISOIRES)"
