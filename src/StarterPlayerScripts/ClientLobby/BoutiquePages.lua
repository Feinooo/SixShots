--[[
	SIX SHOTS — LOBBY : BOUTIQUE PAGES (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-13, LOBBY v5
	Agent BOUTIQUE (contrat : docs/lobby_v5/CONTRAT_BOUTIQUE.md ; compte rendu : docs/lobby_v5/boutique/COMPTE_RENDU.md).
	Les rubriques NEUVES du menu SHOP (le module Boutique garde le reste et lui prête sa boîte à outils B) :
	  - FEATURED (accueil) : la bannière qui tourne entre les offres phares (CHRISTMAS CRATE tant que Noël dure, VIP,
	    LUCK ; sinon PREMIUM PASS, COLORS) + 3 cartes rapides (STARTER PACK, COLORS, PREMIUM, le meilleur pack de pièces...) ;
	  - LUCK : la luck active et son minuteur, les formules (heures, jours, pour toujours) ; chaque formule dit EN CHIFFRES
	    ce qu'elle change, et l'achat passe par la fiche « DETAILS » (Pg.ficheLuck) : pour CHAQUE caisse, les chances de
	    chaque rareté sans luck / avec (règle Roblox des objets aléatoires payants : un objet qui change une probabilité
	    dit son effet en chiffres avant l'achat) ;
	  - VIP : (2026-12-23) le VIP de la SAISON (luck, pièces et XP x2, titre et tag, badge à la fin), le temps qui reste, un
	    aperçu avec la tête et le pseudo du joueur, ses badges de saison (mettre / enlever) ; l'achat passe par la fiche des
	    chances (il contient une luck) ;
	  - COLORS : les couleurs de skin à 10 R$ (aperçu 3D, clic = vitrine), « GET <SKIN> FIRST » s'il n'a pas le skin de
	    base (le bouton dit comment l'avoir), « OWNED » ;
	  - BUNDLES : (2027-01-02) un Sheriff et son couteau d'un seul achat (Et.bundles ; l'achat et l'écran complet : module Bundles).
	Produits, prix et règles : agent ÉCONOMIE (docs/lobby_v5/economie/API.md). Tout est protégé : une fonction de
	l'ÉCONOMIE absente (patch pas encore appliqué) = la rubrique se cache ou montre des chiffres sans luck, rien ne casse.
]]

local Players = game:GetService("Players")

local Pg = {}

local B, C, S, Et, P, D, ctx
local OR, BLEU, VERT, ROUGE, GRIS, CARTE, PIECE, BLANC

function Pg.init(boite)
	B = boite
	C, S, Et, P, D, ctx = B.C, B.S, B.Et, B.P, B.D, B.ctx
	OR, BLEU, VERT, ROUGE, GRIS, CARTE, PIECE, BLANC = B.OR, B.BLEU, B.VERT, B.ROUGE, B.GRIS, B.CARTE, B.PIECE, B.BLANC
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function rangMin()
	return (type(C.LUCK) == "table" and tonumber(C.LUCK.RANG_MIN)) or 5
end

-- chances d'une caisse avec une luck donnée (Et.chances de l'ÉCONOMIE ; secours : C.chances sans luck)
local function chancesAvec(caisseId, luck)
	if type(Et.chances) == "function" then
		local ok, res = pcall(Et.chances, caisseId, luck)
		if ok and type(res) == "table" then return res end
	end
	local indispo = type(Et.indispo) == "function" and Et.indispo() or nil
	local ok, res = pcall(C.chances, caisseId, indispo, luck)
	return (ok and type(res) == "table") and res or {}
end

-- part (en %) des raretés LEGENDARY et plus dans une caisse
local function partHaute(caisseId, luck)
	local t = 0
	for _, e in ipairs(chancesAvec(caisseId, luck)) do
		local r = C.RARETE[e.rarete]
		if r and r.rang >= rangMin() then t += tonumber(e.pct) or 0 end
	end
	return t
end

-- chances PAR RARETÉ : { { rarete, pct, n }, ... } de la plus rare à la plus commune
local function parRarete(caisseId, luck)
	local par, liste = {}, {}
	for _, e in ipairs(chancesAvec(caisseId, luck)) do
		local r = par[e.rarete]
		if not r then
			r = { rarete = e.rarete, pct = 0, n = 0 }
			par[e.rarete] = r
			table.insert(liste, r)
		end
		r.pct += tonumber(e.pct) or 0
		r.n += 1
	end
	table.sort(liste, function(a, b)
		return (C.RARETE[a.rarete] and C.RARETE[a.rarete].rang or 0) > (C.RARETE[b.rarete] and C.RARETE[b.rarete].rang or 0)
	end)
	return liste
end

-- les caisses à montrer dans la fiche de la luck (pas les copies « X2 » ; la CHRISTMAS pendant Noël, et après pour qui a le passe
-- premium ou en garde une). Ni la première caisse : la luck n'y change rien et ses pourcentages ne se montrent pas (sansPourcent)
local function caissesLuck()
	local res = {}
	for _, cai in ipairs(C.CAISSES) do
		if not cai.x2 and not cai.sansPourcent and (cai.evenement ~= "noel" or Et.noelActif() or Et.etat.prem == true or Et.caisses(cai.id) > 0) and #chancesAvec(cai.id, 1) > 0 then table.insert(res, cai) end
	end
	return res
end

-- la caisse qui sert d'exemple sur les cartes (la LEGEND VAULT ; sinon la caisse payante la plus haute)
local function caisseExemple()
	if C.CAISSE.Vault then return C.CAISSE.Vault end
	local best, rang = nil, -1
	for _, cai in ipairs(C.CAISSES) do
		if cai.produit and not cai.x2 and cai.evenement ~= "noel" then
			local top = B.meilleureRarete(cai)
			local r = top and C.RARETE[top] and C.RARETE[top].rang or 0
			if r > rang then best, rang = cai, r end
		end
	end
	return best
end

-- les formules de luck à montrer (temporaires par durée, puis la permanente ; la permanente déjà à lui reste : OWNED)
local function formulesLuck()
	local res = {}
	local lt = B.luckTable()
	for _, p in ipairs(C.PRODUITS) do
		if p.type == "luck" then
			local aLui = p.perm and (tonumber(lt.perm) or 1) >= (tonumber(p.mult) or 1)
			if Et.produitVisible(p.cle) or aLui then table.insert(res, p) end
		end
	end
	table.sort(res, function(a, b)
		if (a.perm == true) ~= (b.perm == true) then return not a.perm end
		return (tonumber(a.duree) or 0) < (tonumber(b.duree) or 0)
	end)
	return res
end

-- un pourcentage « 6.4% »
local function pct(x) return C.formaterPct(tonumber(x) or 0) end

-- petit trait de texte (une ligne qui rétrécit)
local function ligne(parent, txt, props, max, couleur)
	local t = D.ligne(parent, txt, props, max or 16, 8)
	if couleur then t.TextColor3 = couleur end
	return t
end

-- texte sur plusieurs lignes (rétrécit si besoin)
local function paragraphe(parent, txt, props, max, couleur)
	local t = B.texte(parent, { Text = txt or "", TextScaled = true, TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top, TextColor3 = couleur or BLANC }, 1.2)
	S.appliquer(t, props)
	B.tailleMax(t, max or 16, 8)
	return t
end

-- coche verte + texte (liste des avantages)
local function avantage(parent, ordre, txt, couleur, h, maxT)
	h = h or 30
	local f = S.cadre(parent, { LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, h), BackgroundTransparency = 1 })
	local cote = math.min(h, 34) - 4
	local ic = S.cadre(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 0, 0.5, 0), Size = UDim2.fromOffset(cote, cote), BackgroundColor3 = couleur or VERT })
	B.rond(ic)
	S.contour(ic, 1.5, S.ENCRE, 0)
	S.dessin(ic, "coche", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.7) }, BLANC)
	ligne(f, txt, { Position = UDim2.fromOffset(cote + 10, 0), Size = UDim2.new(1, -(cote + 10), 1, 0), TextXAlignment = Enum.TextXAlignment.Left }, maxT or math.min(19, h - 8))
	return f
end

-- comment avoir un skin (texte + bouton du module INVENTAIRE ; secours : « Crates »)
local function commentAvoir(id, genre)
	local I = ctx.modules and ctx.modules.Inventaire
	if type(I) == "table" and type(I.commentObtenir) == "function" then
		local o = C.OBJET[id]
		local ok, txt, action = pcall(I.commentObtenir, id, genre or (o and o.type) or "sheriff")
		if ok and type(txt) == "string" then return txt, action end
	end
	return "HOW TO GET: Crates", { texte = "SEE CRATES", nom = "caisses" }
end

---------------------------------------------------------------------------
-- APERÇU VIP : la plaque « VIP » au-dessus de la tête et du pseudo du joueur (comme au lobby)
---------------------------------------------------------------------------
-- (2026-12-23) badge = n : hors saison, son badge de saison à la place de la plaque
local function apercuVIP(zone, groupe, compact, badge)
	local lp = Players.LocalPlayer
	local scene = S.cadre(zone, { Name = "ApercuVIP", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	D.rayons(scene, D.CHAMPAGNE, { Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.25, 1.25), ZIndex = 1 }, groupe, 6, 0.32)
	D.halo(scene, D.CHAMPAGNE, { Position = UDim2.fromScale(0.5, 0.56), Size = UDim2.fromScale(0.9, 0.9), ZIndex = 1 }, groupe, 0.5)
	-- la tête du joueur (miniature Roblox, sans attente)
	local tete = Instance.new("ImageLabel")
	tete.Name = "Tete"
	tete.AnchorPoint = Vector2.new(0.5, 0.5)
	tete.Position = UDim2.fromScale(0.5, compact and 0.62 or 0.56)
	tete.Size = UDim2.fromScale(compact and 0.5 or 0.42, compact and 0.5 or 0.42)
	tete.SizeConstraint = Enum.SizeConstraint.RelativeYY
	tete.BackgroundColor3 = Color3.fromRGB(46, 52, 74)
	tete.Image = "rbxthumb://type=AvatarHeadShot&id=" .. tostring(math.max(1, lp.UserId)) .. "&w=150&h=150"
	tete.ZIndex = 3
	tete.Parent = scene
	B.rond(tete)
	local s = S.contour(tete, 3, D.CHAMPAGNE, 0)
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	-- la plaque au-dessus
	if badge then
		D.badgeVIP(scene, badge, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.33), Size = UDim2.fromScale(0.3, 0.3),
			SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 4 })
	else
		D.plaqueVIP(scene, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, compact and 0.34 or 0.32), Size = UDim2.fromScale(compact and 0.62 or 0.4, compact and 0.24 or 0.15),
			ZIndex = 4 }, groupe)
	end
	-- le pseudo dessous (jamais traduit)
	if not compact then
		local nom = ligne(scene, lp.DisplayName, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.79), Size = UDim2.new(0.8, 0, 0, 30), ZIndex = 4 }, 26,
			Color3.fromRGB(255, 246, 226))
		nom.AutoLocalize = false
	end
	return scene
end

---------------------------------------------------------------------------
-- PETITE CARTE (accueil, OFFERS) : visuel à gauche, titre + texte à droite, un bouton en bas sur toute la largeur
-- o = { nom, titre, sous, couleur, degrade, visuel = function(zone), cle (prix Robux), prefixe, sorte,
--       texte + action (bouton simple), possede (texte grisé à la place du bouton), etincelles, rayons }
---------------------------------------------------------------------------
local function petiteCarte(parent, groupe, ordre, largeur, o)
	local hB = B.hBouton()
	local k = D.carte(parent, { Name = o.nom or "Carte", LayoutOrder = ordre, Size = UDim2.new(largeur, -10, 1, 0), couleur = o.couleur, degrade = o.degrade, reflet = true,
		etincelles = o.etincelles or 0, groupe = groupe, teinte = 0.24 })
	local f = k.corps
	if o.puce then D.puce(k.cadre, o.puce, o.couleurPuce or ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 }) end
	local bas = hB + 6
	-- le bouton
	local sup = UDim2.new(1, -20, 0, bas)
	if o.possede then
		local b = B.boutonDans("Gris", f, o.possede, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -10), Size = sup, ZIndex = 3 }, 20)
		B.desactiver(b, true, o.possede)
	elseif o.cle then
		local b = B.boutonPrixDans(f, o.cle, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -10), Size = sup, ZIndex = 3 }, o.sorte or "Vert", o.prefixe, 22)
		b.Activated:Connect(function()
			if o.action then o.action() else B.acheter(o.cle) end
		end)
	elseif o.texte then
		local b = B.boutonDans(o.sorte or "Bleu", f, o.texte, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -10), Size = sup, ZIndex = 3 }, 20)
		b.Activated:Connect(function()
			if o.action then o.action() end
		end)
	end
	-- haut : visuel carré à gauche, textes à droite
	local haut = S.cadre(f, { Position = UDim2.fromOffset(10, 10), Size = UDim2.new(1, -20, 1, -(bas + 28)), BackgroundTransparency = 1, ZIndex = 2 })
	local vz = S.cadre(haut, { Size = UDim2.fromScale(1, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, ZIndex = 2 })
	if o.rayons then D.rayons(vz, o.couleur or OR, { ZIndex = 1, Size = UDim2.fromScale(1.3, 1.3) }, groupe, 8, 0.35) end
	D.halo(vz, o.couleur or OR, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, 0.42)
	if o.visuel then
		local ok, err = pcall(o.visuel, vz)
		if not ok then warn("[LOBBY] boutique (visuel " .. tostring(o.nom) .. ") : " .. tostring(err)) end
	end
	local tz = S.cadre(haut, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2 })
	-- (la zone de texte commence après le visuel carré : sa largeur dépend de la hauteur)
	local function caler()
		local l = math.max(40, haut.AbsoluteSize.X - haut.AbsoluteSize.Y - 10)
		local ech = 1
		local ui = haut:FindFirstAncestorWhichIsA("ScreenGui")
		local sc = ui and ui:FindFirstChildWhichIsA("UIScale")
		if sc and sc.Scale > 0 then ech = sc.Scale end
		tz.Size = UDim2.new(0, l / ech, 1, 0)
	end
	haut:GetPropertyChangedSignal("AbsoluteSize"):Connect(caler)
	task.defer(caler)
	local t = B.titre(tz, o.titre or "", { Position = UDim2.fromScale(0, 0.08), Size = UDim2.new(1, 0, 0.4, 0), TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = o.couleurTitre or BLANC, ZIndex = 3 })
	B.tailleMax(t, 30, 10)
	paragraphe(tz, o.sous or "", { Position = UDim2.fromScale(0, 0.52), Size = UDim2.new(1, 0, 0.46, 0), ZIndex = 3 }, 16, GRIS)
	D.apparaitre(k.cadre, 0.05 * ordre)
	return k
end

---------------------------------------------------------------------------
-- VIP : carte (OFFERS) et page
---------------------------------------------------------------------------
function Pg.carteVIP(page, groupe, largeur, ordre)
	local p = C.PRODUIT.VIP
	if not p then return end
	local hB = B.hBouton()
	local vip = B.estVIP()
	local saison = Et.saison()
	local k = D.carte(page, { Name = "VIP", LayoutOrder = ordre or 3, Size = UDim2.new(largeur, -12, 1, -20), couleur = D.CHAMPAGNE, degrade = not vip and D.VIP or nil,
		reflet = true, etincelles = vip and 0 or 3, groupe = groupe, teinte = 0.26 })
	local f = k.corps
	if saison then D.puce(k.cadre, "SEASON " .. saison.n, ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 }) end
	local t = B.titre(f, "VIP", { Position = UDim2.fromOffset(18, 18), Size = UDim2.new(1, -36, 0, 40), TextScaled = true, TextColor3 = D.CHAMPAGNE, ZIndex = 3 })
	B.tailleMax(t, 38, 14)
	local st = ligne(f, "2X luck, 2X coins, 2X XP and a golden title!", { Position = UDim2.fromOffset(18, 60), Size = UDim2.new(1, -36, 0, 20), ZIndex = 3 }, 18)
	st.TextXAlignment = Enum.TextXAlignment.Center
	local z = S.cadre(f, { Position = UDim2.fromOffset(14, 88), Size = UDim2.new(1, -28, 1, -(88 + hB + 30)), BackgroundTransparency = 1, ZIndex = 2 })
	apercuVIP(z, groupe, true)
	if vip then
		local b = B.boutonDans("Gris", f, "ACTIVE", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 }, 20)
		B.desactiver(b, true, "ACTIVE")
	else
		local b = B.boutonPrixDans(f, "VIP", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 }, "Or", "BUY", 22)
		b.Activated:Connect(function() B.acheter("VIP") end)
	end
	D.apparaitre(k.cadre, 0.12)
end

-- (2026-12-23) mes badges « VIP SEASON n » : un clic = le mettre (vu par tous au lobby), un autre = l'enlever
local function mesBadges(parent, ordre, h)
	local f = S.cadre(parent, { Name = "MesBadges", LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, h), BackgroundTransparency = 1 })
	local l = S.liste(f, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local porte = Et.badgePorte()
	for i, n in ipairs(Et.badges()) do
		D.badgeVIP(f, n, { LayoutOrder = i * 10, Size = UDim2.fromOffset(h, h), ZIndex = 3 })
		local zb = S.cadre(f, { LayoutOrder = i * 10 + 1, Size = UDim2.fromOffset(190, h), BackgroundTransparency = 1 })
		ligne(zb, C.nomBadge(n), { Size = UDim2.new(1, 0, 0.36, 0), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 18, D.CHAMPAGNE)
		local b = B.boutonDans(porte == n and "Gris" or "Vert", zb, porte == n and "TAKE OFF" or "WEAR IT", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1),
			Size = UDim2.new(0.86, 0, 0.6, 0), ZIndex = 3 }, 18)
		b.Activated:Connect(function()
			task.spawn(function()
				local ok, msg = Et.action("Badge", porte ~= n and n)
				if not ok then P.toast(tostring(msg or "Error"), false) end
			end)
		end)
	end
	return f
end

function Pg.pageVip(page, groupe)
	local p = C.PRODUIT.VIP
	if not p then return end
	local hB = B.hBouton()
	local vip = B.estVIP()
	local saison = Et.saison()
	-- (2026-12-23, le user : « je le vois plus dans la boutique ») avant le début de la saison, la page reste là : tout ce que le VIP
	-- donne, et « SEASON n STARTS SOON » à la place du prix (rien n'est vendu tant que la saison n'a pas commencé)
	local bientot = not saison and C.saisonProchaine(workspace:GetServerTimeNow()) or nil
	local vue = saison or bientot
	local badges = Et.badges()
	-- téléphone (page basse) : aperçu plus étroit, lignes serrées, et la liste défile si elle dépasse
	local ui = page:FindFirstAncestorWhichIsA("ScreenGui")
	local ue = ui and ui:FindFirstChildWhichIsA("UIScale")
	local compact = S.tactile() and page.AbsoluteSize.Y / math.max(0.1, ue and ue.Scale or 1) < 440
	local partG = compact and 0.34 or 0.46
	-- gauche : l'aperçu (comme les autres te voient au lobby)
	local k = D.carte(page, { Name = "Apercu", Size = UDim2.new(partG, -8, 1, 0), couleur = D.CHAMPAGNE, degrade = D.VIP, reflet = 6, etincelles = 4, groupe = groupe, teinte = 0.3,
		fond = Color3.fromRGB(28, 30, 44), survol = false })
	local f = k.corps
	local legende = ligne(f, "How others see you in the lobby", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 14), Size = UDim2.new(1, -28, 0, 22), ZIndex = 3 }, 17,
		GRIS)
	legende.TextXAlignment = Enum.TextXAlignment.Center
	-- le tag du chat, en bas
	local chat = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, 40), BackgroundColor3 = Color3.fromRGB(12, 14, 22),
		BackgroundTransparency = 0.25, ZIndex = 3 })
	S.arrondi(chat, 10)
	S.marge(chat, 0, 12, 0, 12)
	local lc = S.liste(chat, 6, true)
	lc.VerticalAlignment = Enum.VerticalAlignment.Center
	local tag = B.texte(chat, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = "[VIP]", TextSize = 18, TextColor3 = Color3.fromRGB(255, 208, 90),
		ZIndex = 4 }, 1.5)
	tag.AutoLocalize = false
	local qui = B.texte(chat, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = Players.LocalPlayer.DisplayName .. ":", TextSize = 18,
		ZIndex = 4 }, 1.5)
	qui.AutoLocalize = false
	B.texte(chat, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = "gg!", TextSize = 18, TextColor3 = Color3.fromRGB(220, 226, 240),
		ZIndex = 4 }, 1.2)
	local scene = S.cadre(f, { Position = UDim2.fromOffset(14, 40), Size = UDim2.new(1, -28, 1, -(40 + 40 + 24)), BackgroundTransparency = 1, ZIndex = 2 })
	chat.Visible = vue ~= nil or vip
	apercuVIP(scene, groupe, false, not vue and not vip and (Et.badgePorte() or badges[#badges]) or nil)
	D.apparaitre(k.cadre, 0)
	-- droite : le titre, ce que ça donne, le prix
	local dr = S.cadre(page, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(1 - partG, -8, 1, 0), BackgroundTransparency = 1 })
	local hE = compact and 46 or 64
	local entete = S.cadre(dr, { Size = UDim2.new(1, 0, 0, hE), BackgroundTransparency = 1 })
	local le = S.liste(entete, 12, true)
	le.VerticalAlignment = Enum.VerticalAlignment.Center
	D.plaqueVIP(entete, { LayoutOrder = 1, Size = compact and UDim2.fromOffset(92, 42) or UDim2.fromOffset(118, 54) }, groupe)
	if saison then
		D.puce(entete, "SEASON " .. saison.n, ROUGE, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 30) }, 18)
		-- le temps qui reste (vrai : la date de fin de la saison)
		local cpt = D.puce(entete, "ENDS IN " .. S.compteARebours(Et.saisonRestante()), CARTE, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 30) }, 18)
		local tx, der = cpt:FindFirstChild("Texte"), nil
		D.animer(groupe, cpt, function()
			local s = "ENDS IN " .. S.compteARebours(Et.saisonRestante())
			if s ~= der and tx then
				der = s
				tx.Text = s
			end
		end)
	elseif bientot then
		D.puce(entete, "SEASON " .. bientot.n, ROUGE, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 30) }, 18)
		D.puce(entete, bientot.debut and ("STARTS IN " .. S.compteARebours(bientot.debut - workspace:GetServerTimeNow())) or "SOON", CARTE,
			{ LayoutOrder = 3, Size = UDim2.fromOffset(0, 30) }, 18)
	end
	local tactile = S.tactile()
	local hA = compact and 25 or tactile and 32 or 34
	local hL, maxL = compact and 34 or hA, compact and 15 or nil -- lignes longues : sur deux lignes au téléphone
	local yL = hE + (compact and 6 or 12)
	local liste = S.defilante(dr, { Name = "Liste", Position = UDim2.fromOffset(0, yL), Size = UDim2.new(1, 0, 1, -(yL + hB + (compact and 22 or 30))) })
	S.liste(liste, compact and 4 or tactile and 5 or 7)
	local accent = D.CHAMPAGNE:Lerp(OR, 0.4)
	if vue then
		if Et.restreint() then
			ligne(liste, "2X LUCK is not part of the VIP in your country", { LayoutOrder = 1, Size = UDim2.new(1, 0, 0, hA), TextXAlignment = Enum.TextXAlignment.Left }, 18, GRIS)
		else
			avantage(liste, 1, "2X LUCK in every crate", D.VERT_LUCK, hA)
		end
		avantage(liste, 2, "2X COINS from every match", PIECE, hA)
		avantage(liste, 3, "2X XP from every match (3X on your first 3 of the day)", BLEU, hL, maxL)
		avantage(liste, 4, "A golden title in the lobby and a [VIP] tag in the chat", accent, hL, maxL)
		-- le badge de fin de saison, en vrai
		local hBa = compact and 48 or tactile and 58 or 66
		local rb = S.cadre(liste, { Name = "Badge", LayoutOrder = 5, Size = UDim2.new(1, 0, 0, hBa), BackgroundTransparency = 1 })
		D.badgeVIP(rb, vue.n, { Size = UDim2.fromOffset(hBa, hBa), ZIndex = 3 })
		ligne(rb, C.nomBadge(vue.n), { Position = UDim2.new(0, hBa + 10, 0.06, 0), Size = UDim2.new(1, -(hBa + 10), 0.42, 0), TextXAlignment = Enum.TextXAlignment.Left }, 22, D.CHAMPAGNE)
		ligne(rb, "A badge you get when the season ends. Yours forever!", { Position = UDim2.new(0, hBa + 10, 0.5, 0), Size = UDim2.new(1, -(hBa + 10), 0.38, 0),
			TextXAlignment = Enum.TextXAlignment.Left }, 17)
		-- ce qu'il faut savoir : la durée, ce qu'il a déjà, les mêmes boosts pour toujours
		local function note(ordre, txt, couleur)
			ligne(liste, txt, { Name = "Note", LayoutOrder = ordre, Size = UDim2.new(1, -8, 0, tactile and 30 or 20), TextXAlignment = Enum.TextXAlignment.Left }, tactile and 14 or 16,
				couleur or GRIS)
		end
		note(6, "It ends with the season and never renews by itself. No advantage in fights.")
		local aLuck = not Et.restreint() and (Et.luck().perm or 1) >= C.LUCK.MULT_VIP
		local aX2 = Et.etat.x2 == true
		if aLuck and aX2 then
			note(7, "You already have 2X LUCK and 2X COINS forever: they do not add up.", OR)
		elseif aLuck then
			note(7, "You already have 2X LUCK forever: it does not add up.", OR)
		elseif aX2 then
			note(7, "You already have 2X COINS forever: it does not add up.", OR)
		elseif not Et.restreint() then
			note(7, "2X LUCK and 2X COINS also exist forever: " .. Et.prixRobux("LUCK_PERM") .. " and " .. Et.prixRobux("X2_COINS") .. " Robux.")
		end
	else
		ligne(liste, "No VIP on sale right now.", { LayoutOrder = 1, Size = UDim2.new(1, 0, 0, 30), TextXAlignment = Enum.TextXAlignment.Left }, 22, GRIS)
	end
	if #badges > 0 then
		ligne(liste, "YOUR SEASON BADGES", { LayoutOrder = 8, Size = UDim2.new(1, 0, 0, 24), TextXAlignment = Enum.TextXAlignment.Left }, 19, BLANC)
		mesBadges(liste, 9, tactile and 64 or 72)
	end
	if not saison then
		if bientot then
			local txt = "SEASON " .. bientot.n .. " STARTS SOON"
			local b = B.boutonDans("Gris", dr, txt, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -4), Size = UDim2.new(1, 0, 0, hB + 14) }, 22)
			B.desactiver(b, true, txt)
		end
		return
	elseif vip then
		local b = B.boutonDans("Gris", dr, "ACTIVE UNTIL THE SEASON ENDS", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -4), Size = UDim2.new(1, 0, 0, hB + 14) }, 22)
		B.desactiver(b, true, "ACTIVE UNTIL THE SEASON ENDS")
		if compact then return end
		ligne(dr, "Thank you for your support!", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -(hB + 22)), Size = UDim2.new(1, 0, 0, 22),
			TextXAlignment = Enum.TextXAlignment.Center }, 17, D.CHAMPAGNE)
	else
		local b = B.boutonPrixDans(dr, "VIP", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -4), Size = UDim2.new(1, 0, 0, hB + 14) }, "Or", "GET VIP", 26)
		b.Activated:Connect(function() B.acheter("VIP") end)
	end
end

---------------------------------------------------------------------------
-- COULEURS DE SKIN (10 R$) : la RÈGLE vient du module INVENTAIRE (ctx.modules.Inventaire : M.famille, M.couleur,
-- M.acheterCouleur, M.achatEnCours, M.couleurPastille, M.baseDe, M.commentObtenir), la même que l'inventaire et la
-- vitrine ; secours (module absent) : les aides de l'ÉCONOMIE (C.couleursDe, Et.etatCouleur, Et.acheter).
---------------------------------------------------------------------------
local function inv()
	local I = ctx.modules and ctx.modules.Inventaire
	if type(I) == "table" and type(I.couleur) == "function" and type(I.famille) == "function" then return I end
	return nil
end

-- id du skin de base d'une couleur (ou nil)
local function baseDe(id)
	local I = inv()
	if I and type(I.baseDe) == "function" then
		local ok, b = pcall(I.baseDe, id)
		if ok then return b end
	end
	local o = C.OBJET[id]
	return o and o.base or nil
end

-- les skins de base qui ont des couleurs : { { base = id, couleurs = { id... }, cle, genre }, ... } (couleurs installées). (2026-12-31)
-- cle = C.cleFamille : le couteau Classic (camouflages) et le Sheriff Service ont le même id de base
local function familles()
	local res = {}
	local vus = {}
	local I = inv()
	for _, o in ipairs(C.OBJETS) do
		local base = baseDe(o.id)
		local cle = base and C.cleFamille(o.type, base)
		if base and not vus[cle] then
			vus[cle] = true
			local liste = {}
			if I then
				local ok, fam = pcall(I.famille, base, o.type)
				if ok and type(fam) == "table" then
					for _, id in ipairs(fam) do
						if id ~= base then table.insert(liste, id) end
					end
				end
			elseif type(C.couleursDe) == "function" then
				for _, id in ipairs(C.couleursDe(base, o.type)) do
					if Et.installe(id) then table.insert(liste, id) end
				end
			end
			if #liste > 0 then table.insert(res, { base = base, couleurs = liste, cle = cle, genre = o.type }) end
		end
	end
	return res
end
-- nom et possession du skin de base d'une famille (le Classic : tout le monde l'a)
local function nomBase(fam)
	local o = C.OBJET[fam.base]
	return string.upper((fam.genre == "couteau" and C.nomCouteau(fam.base) .. " knife") or (o and C.nomPrecis(fam.base)) or fam.base)
end
local function aLaBase(fam)
	return (fam.genre == "couteau" and fam.base == C.COUTEAU_CLASSIC) or Et.possede(fam.base) == true
end

-- couleur de la pastille d'un skin
local function pastille(id, genre)
	local I = inv()
	local o = C.OBJET[id]
	if I and type(I.couleurPastille) == "function" then
		local ok, c = pcall(I.couleurPastille, id, genre or (o and o.type) or "sheriff")
		if ok and typeof(c) == "Color3" then return c end
	end
	return (o and typeof(o.teinte) == "Color3") and o.teinte or S.couleurRarete(o and o.rarete)
end

function Pg.aDesCouleurs() return #familles() > 0 end

function Pg.teintesCouleurs()
	local t = {}
	for _, fam in ipairs(familles()) do
		for _, id in ipairs(fam.couleurs) do
			if #t < 3 then table.insert(t, pastille(id)) end
		end
	end
	if #t == 0 then t = { Color3.fromRGB(255, 36, 66), Color3.fromRGB(30, 144, 255), Color3.fromRGB(255, 208, 38) } end
	return t
end

-- état d'une couleur pour le bouton : "aMoi" (ok = équipable), "achetable", "base" (il lui faut le skin de base),
-- "indispo" (pas de produit) ; + la clé du produit
local function etatCouleur(id)
	local I = inv()
	if I then
		local ok, info = pcall(I.couleur, id)
		if ok and type(info) == "table" then
			local p = C.PRODUIT[info.produit or ""]
			if info.aMoi then return "aMoi", info.produit, info.ok ~= false end
			if not info.aBase then return "base", info.produit end
			if p and info.peutAcheter then return "achetable", info.produit end
			return "indispo", info.produit
		end
	end
	local o = C.OBJET[id]
	local cle = o and o.produit
	if type(Et.etatCouleur) == "function" then
		local ok, e = pcall(Et.etatCouleur, id)
		if ok and type(e) == "string" then
			if e == "equipable" then return "aMoi", cle, true end
			if e == "sansBase" then return "aMoi", cle, false end
			return e, cle
		end
	end
	if Et.possede(id) then return "aMoi", cle, true end
	if not (o and o.base and C.possedeBase(Et.possede, o)) then return "base", cle end
	return (cle and C.PRODUIT[cle]) and "achetable" or "indispo", cle
end

-- « GET RGX CYBER FIRST » : dit comment avoir le skin de base (et ouvre le bon menu)
local function montrerCommentAvoir(baseId)
	local o = C.OBJET[baseId]
	local nom = o and string.upper(o.nom) or tostring(baseId)
	local txt, action = commentAvoir(baseId)
	if type(action) == "table" and action.nom then
		P.confirmer("GET " .. nom .. " FIRST", txt, action.texte or "GO", function() ctx.ouvrir(action.nom, action.args) end)
	else
		P.toast(txt, false)
	end
end

-- BUY d'une couleur : la fenêtre d'achat Roblox (jamais sans la base) ; le bouton montre « ... » 1,5 s
local function acheterCouleur(id, bouton)
	local I = inv()
	if I and type(I.achatEnCours) == "function" and I.achatEnCours() then return end
	if bouton then D.etatPrix(bouton, "...") end
	task.delay(1.5, function()
		if bouton and bouton.Parent then D.etatPrix(bouton, nil) end
	end)
	task.spawn(function()
		local ok, msg
		if I and type(I.acheterCouleur) == "function" then
			ok, msg = I.acheterCouleur(id)
		else
			local o = C.OBJET[id]
			ok, msg = Et.acheter(o and o.produit or "")
		end
		if not ok and msg then P.toast(tostring(msg), false) end
	end)
end

-- une carte de couleur : pastille + nom, l'arme en 3D (clic = vitrine), le bouton d'état
local function carteCouleur(parent, groupe, ordre, largeur, id, baseId)
	local hB = B.hBouton()
	local o = C.OBJET[id]
	local teinte = pastille(id)
	local etat, cle, equipable = etatCouleur(id)
	local aLui = etat == "aMoi"
	local k = D.carte(parent, { Name = "Couleur_" .. id, LayoutOrder = ordre, Size = UDim2.new(largeur, -10, 1, 0), couleur = teinte, reflet = not aLui, groupe = groupe,
		teinte = 0.3, etincelles = etat == "achetable" and 2 or 0 })
	local f = k.corps
	-- haut : pastille + nom
	local haut = S.cadre(f, { Position = UDim2.fromOffset(10, 10), Size = UDim2.new(1, -20, 0, 26), BackgroundTransparency = 1, ZIndex = 3 })
	local pas = S.cadre(haut, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromOffset(20, 20), BackgroundColor3 = teinte, ZIndex = 3 })
	B.rond(pas)
	S.contour(pas, 2, S.ENCRE, 0)
	local nom = ligne(haut, o and string.upper(o.court or o.nom) or id, { Position = UDim2.fromOffset(26, 0), Size = UDim2.new(1, -26, 1, 0), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 20)
	nom.TextColor3 = teinte:Lerp(BLANC, 0.45)
	if S.tactile() then -- (téléphone : cartes étroites, le nom prend toute la largeur ; la carte a déjà sa couleur)
		pas.Visible = false
		haut.Position, haut.Size = UDim2.fromOffset(4, 8), UDim2.new(1, -8, 0, 22)
		nom.Position, nom.Size, nom.TextXAlignment = UDim2.new(), UDim2.fromScale(1, 1), Enum.TextXAlignment.Center
		S.uneLigne(nom, 16, 6)
	end
	-- bas : le bouton (et une ligne au-dessus si besoin)
	local y = 10
	local sup = { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, hB + 4), ZIndex = 3 }
	local bo = C.OBJET[baseId]
	if aLui then
		local b = B.boutonDans("Gris", f, "OWNED", sup, 20)
		B.desactiver(b, true, "OWNED")
	elseif etat == "achetable" and cle then
		local b = B.boutonPrixDans(f, cle, sup, "Vert", nil, 22)
		b.Activated:Connect(function() acheterCouleur(id, b) end)
	elseif etat == "base" then
		local b = B.boutonDans("Bleu", f, "GET " .. (bo and string.upper(bo.nom) or "IT") .. " FIRST", sup, 17)
		b.Activated:Connect(function() montrerCommentAvoir(baseId) end)
	else
		local b = B.boutonDans("Gris", f, "COMING SOON", sup, 18)
		B.desactiver(b, true, "COMING SOON")
	end
	y += hB + 4 + 4
	if aLui and equipable == false then
		ligne(f, "Get " .. (bo and bo.nom or "the base skin") .. " to use it", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, 18),
			TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 3 }, 14, GRIS)
		y += 20
	end
	-- milieu : l'arme en 3D sur un halo de sa couleur (clic : la vitrine, « PREVIEW »)
	local zone = S.cadre(f, { Position = UDim2.fromOffset(8, 40), Size = UDim2.new(1, -16, 1, -(40 + y + 4)), BackgroundTransparency = 1, ZIndex = 2 })
	D.halo(zone, teinte, { Size = UDim2.fromScale(0.95, 0.95), ZIndex = 1 }, groupe, 0.55)
	D.arme3D(zone, id, groupe, { angle = 20, amplitude = 18, recul = 1.0 })
	if B.clicVitrine(zone, id) then
		B.etiquette(zone, "PREVIEW", BLEU, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), ZIndex = 6 })
	end
	if bo and bo.bundle then B.etiquette(zone, "+ KNIFE", CARTE:Lerp(BLANC, 0.2), { Position = UDim2.fromOffset(0, 0), ZIndex = 6 }) end -- (sa couleur habille aussi son couteau)
	D.apparaitre(k.cadre, 0.05 * ordre)
	return k
end

-- la carte du skin de base (à gauche de ses couleurs) : à lui, ou comment l'avoir
local function carteBase(parent, groupe, largeur, fam)
	local hB = B.hBouton()
	local baseId = fam.base
	local o = C.OBJET[baseId]
	local teinte = pastille(baseId, fam.genre)
	local aLui = aLaBase(fam)
	local genreModele = fam.genre == "couteau" and "Knife" or "Sheriff"
	local k = D.carte(parent, { Name = "Base", LayoutOrder = 0, Size = UDim2.new(largeur, -10, 1, 0), couleur = S.couleurRarete(o and o.rarete), groupe = groupe, teinte = 0.18,
		fond = Color3.fromRGB(26, 30, 46), survol = false })
	local f = k.corps
	B.etiquette(f, "BASE SKIN", CARTE:Lerp(BLANC, 0.2), { Position = UDim2.fromOffset(10, 10), ZIndex = 3 })
	local nom = ligne(f, nomBase(fam), { Position = UDim2.fromOffset(10, 40), Size = UDim2.new(1, -20, 0, 26), ZIndex = 3 }, 22)
	nom.TextXAlignment = Enum.TextXAlignment.Center
	local y = 10
	if aLui then
		local b = B.boutonDans("Gris", f, "OWNED", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, hB + 4), ZIndex = 3 }, 20)
		B.desactiver(b, true, "OWNED")
		y += hB + 8
	else
		local txt, action = commentAvoir(baseId, fam.genre)
		if type(action) == "table" and action.nom then
			local b = B.boutonDans("Bleu", f, action.texte or "GO", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, hB + 4), ZIndex = 3 }, 18)
			b.Activated:Connect(function() ctx.ouvrir(action.nom, action.args) end)
			y += hB + 8
		end
		paragraphe(f, txt, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, 40), TextXAlignment = Enum.TextXAlignment.Center,
			ZIndex = 3 }, 15, GRIS)
		y += 44
	end
	local zone = S.cadre(f, { Position = UDim2.fromOffset(8, 70), Size = UDim2.new(1, -16, 1, -(70 + y + 4)), BackgroundTransparency = 1, ZIndex = 2 })
	D.halo(zone, teinte, { Size = UDim2.fromScale(0.95, 0.95), ZIndex = 1 }, groupe, 0.45)
	D.arme3D(zone, baseId, groupe, { angle = 20, amplitude = 18, recul = 1.0, genre = genreModele })
	B.clicVitrine(zone, baseId, nil, genreModele)
	D.apparaitre(k.cadre, 0)
end

-- (2026-12-23, 19 skins à couleurs) les familles à montrer : d'abord celles des skins du joueur, les plus rares en premier
local function famillesTriees()
	local t = {}
	for i, fam in ipairs(familles()) do
		local o = C.OBJET[fam.base]
		local r = o and C.RARETE[o.rarete]
		table.insert(t, { base = fam.base, couleurs = fam.couleurs, cle = fam.cle, genre = fam.genre, aLui = aLaBase(fam), rang = r and r.rang or 0, ordre = i })
	end
	table.sort(t, function(a, b)
		if a.aLui ~= b.aLui then return a.aLui end
		if a.rang ~= b.rang then return a.rang > b.rang end
		return a.ordre < b.ordre
	end)
	return t
end

-- un skin dans la liste : sa rareté, son nom, ses couleurs en pastilles (cerclées de blanc = à lui)
local function ligneFamille(parent, ordre, fam, taille, choisir)
	local o = C.OBJET[fam.base]
	local b = S.boutonAction(parent, "", S.THEME.carte, { Name = "Skin_" .. fam.cle, LayoutOrder = ordre, Size = taille })
	local trait = S.cadre(b, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 7, 0.5, 0), Size = UDim2.new(0, 5, 1, -16), ZIndex = 3 })
	S.arrondi(trait, 3)
	S.peindreRarete(trait, o and o.rarete)
	local nom = ligne(b, nomBase(fam), { Position = UDim2.new(0, 20, 0, 5), Size = UDim2.new(1, -28, 0.5, -5), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 17)
	nom.TextColor3 = fam.aLui and BLANC or GRIS
	local rangee = S.cadre(b, { Position = UDim2.new(0, 20, 0.5, 2), Size = UDim2.new(1, -28, 0.5, -7), BackgroundTransparency = 1, ZIndex = 3 })
	local l = S.liste(rangee, 6, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for j, id in ipairs(fam.couleurs) do
		local p = S.cadre(rangee, { LayoutOrder = j, Size = UDim2.fromOffset(14, 14), BackgroundColor3 = pastille(id), ZIndex = 3 })
		B.rond(p)
		local aLui = Et.possede(id)
		S.contour(p, aLui and 2 or 1.5, aLui and BLANC or S.ENCRE, 0)
	end
	b.Activated:Connect(function() choisir(fam.cle) end)
	return b
end

local familleChoisie -- le skin montré, par sa clé de famille (gardé quand la page est refaite, après un achat par exemple)
function Pg.choisirFamille(id)
	local o = id ~= nil and C.OBJET[id] or nil
	if id ~= nil then familleChoisie = C.cleFamille(o and o.base and o.type, C.baseDe(id) or id) end
end

-- la page : la liste des skins, et SEULEMENT les couleurs du skin choisi (5 armes en 3D au plus, jamais 95)
function Pg.pageCouleurs(page, groupe)
	local fams = famillesTriees()
	if #fams == 0 then return end
	local tactile = S.tactile()
	local parBase = {}
	for _, fam in ipairs(fams) do parBase[fam.cle] = fam end
	if not parBase[familleChoisie or ""] then
		-- d'abord le skin en main, sinon son plus rare
		local eq = Et.etat.eqS
		eq = eq and (C.baseDe(eq) or eq)
		familleChoisie = parBase[eq or ""] and eq or fams[1].cle
	end
	local boutons, zone = {}, nil
	local function montrer()
		for base, b in pairs(boutons) do b.BackgroundColor3 = base == familleChoisie and S.THEME.bleu or S.THEME.carte end
		for _, ch in ipairs(zone:GetChildren()) do ch:Destroy() end
		local fam = parBase[familleChoisie]
		if tactile then
			-- téléphone : le skin de base et ses couleurs sur une ligne
			local l = S.liste(zone, 8, true, Enum.HorizontalAlignment.Center)
			l.VerticalAlignment = Enum.VerticalAlignment.Center
			local n = math.max(#fam.couleurs, 3)
			carteBase(zone, groupe, 1 / (n + 1), fam)
			for j, id in ipairs(fam.couleurs) do carteCouleur(zone, groupe, j, 1 / (n + 1), id, fam.base) end
			return
		end
		-- ordinateur : le skin de base à gauche, ses couleurs deux par deux
		local gauche = S.cadre(zone, { Size = UDim2.new(0.3, 0, 1, 0), BackgroundTransparency = 1 })
		carteBase(gauche, groupe, 1, fam)
		local droite = S.cadre(zone, { Position = UDim2.new(0.3, 0, 0, 0), Size = UDim2.new(0.7, 0, 1, 0), BackgroundTransparency = 1 })
		local rangees = math.max(1, math.ceil(#fam.couleurs / 2))
		for r = 1, rangees do
			local bande = S.cadre(droite, { Position = UDim2.new(0, 0, (r - 1) / rangees, r > 1 and 5 or 0), Size = UDim2.new(1, 0, 1 / rangees, -5), BackgroundTransparency = 1 })
			S.liste(bande, 10, true)
			for k = 1, 2 do
				local j = (r - 1) * 2 + k
				if fam.couleurs[j] then carteCouleur(bande, groupe, j, 0.5, fam.couleurs[j], fam.base) end
			end
		end
	end
	local function choisir(base)
		if familleChoisie == base then return end
		familleChoisie = base
		montrer()
	end
	local liste
	if tactile then
		liste = S.defilante(page, { Name = "Skins", Size = UDim2.new(1, 0, 0, 52), ScrollBarThickness = 0 }, true)
		S.marge(liste, 2, 4, 2, 2)
		S.liste(liste, 6, true)
		zone = S.cadre(page, { Name = "Couleurs", Position = UDim2.fromOffset(0, 58), Size = UDim2.new(1, 0, 1, -58), BackgroundTransparency = 1 })
	else
		liste = S.defilante(page, { Name = "Skins", Size = UDim2.new(0, 214, 1, 0) })
		S.marge(liste, 2, 10, 6, 2)
		S.liste(liste, 6)
		zone = S.cadre(page, { Name = "Couleurs", Position = UDim2.fromOffset(222, 0), Size = UDim2.new(1, -222, 1, 0), BackgroundTransparency = 1 })
	end
	local ordre, titreFait = 0, {}
	for _, fam in ipairs(fams) do
		ordre += 1
		if not tactile and titreFait[fam.aLui] == nil then
			titreFait[fam.aLui] = true
			ligne(liste, fam.aLui and "YOUR SKINS" or "OTHER SKINS", { LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, 22), TextXAlignment = Enum.TextXAlignment.Left }, 15, GRIS)
			ordre += 1
		end
		boutons[fam.cle] = ligneFamille(liste, ordre, fam, tactile and UDim2.fromOffset(138, 46) or UDim2.new(1, 0, 0, 52), choisir)
	end
	montrer()
	-- la liste s'ouvre sur le skin choisi (il peut être loin dans la liste)
	task.defer(function()
		task.wait()
		local b = boutons[familleChoisie or ""]
		if not (b and b.Parent and liste.Parent) then return end
		if tactile then
			liste.CanvasPosition = Vector2.new(math.max(0, b.AbsolutePosition.X - liste.AbsolutePosition.X - 60), 0)
		else
			liste.CanvasPosition = Vector2.new(0, math.max(0, b.AbsolutePosition.Y - liste.AbsolutePosition.Y - 80))
		end
	end)
end

---------------------------------------------------------------------------
-- LUCK : page + fiche « DETAILS » (chances de chaque caisse sans / avec, AVANT le bouton BUY)
---------------------------------------------------------------------------
-- tableau d'une caisse : une ligne par rareté, une colonne par luck (lucks = { 1, 1.5, 2 }) ; colonne mise en avant
local function tableauCaisse(parent, ordre, cai, lucks, enAvant, actuelle)
	local tactile = S.tactile()
	local hL = tactile and 30 or 28
	local bloc = S.cadre(parent, { Name = "Caisse_" .. cai.id, LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundColor3 = CARTE,
		BackgroundTransparency = 0.2 })
	S.arrondi(bloc, 12)
	S.marge(bloc, 8, 10, 10, 10)
	S.liste(bloc, 4)
	-- titre : la caisse + « LEGENDARY OR BETTER : a -> b »
	local tete = S.cadre(bloc, { LayoutOrder = 1, Size = UDim2.new(1, 0, 0, 30), BackgroundTransparency = 1 })
	local nom = B.titre(tete, cai.nom, { Size = UDim2.new(0.42, 0, 1, 0), TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = (cai.couleur or BLANC):Lerp(BLANC, 0.35) })
	B.tailleMax(nom, 22, 10)
	local a, b = partHaute(cai.id, 1), partHaute(cai.id, enAvant)
	if a > 0 then
		local res = S.cadre(tete, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromScale(1, 0.5), Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X,
			BackgroundTransparency = 1 })
		local lr = S.liste(res, 6, true)
		lr.VerticalAlignment = Enum.VerticalAlignment.Center
		ligne(res, "LEGENDARY OR BETTER", { LayoutOrder = 1, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X }, 15, GRIS).TextScaled = false
		local fl = B.texte(res, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = pct(a) .. "  ->  " .. pct(b), TextSize = 18,
			TextColor3 = enAvant > 1 and Color3.fromRGB(150, 255, 160) or BLANC }, 1.5)
		fl.AutoLocalize = false
	end
	-- en-têtes des colonnes
	local nC = #lucks
	local wNom = 0.34
	local wCol = (1 - wNom) / nC
	local entete = S.cadre(bloc, { LayoutOrder = 2, Size = UDim2.new(1, 0, 0, hL + 4), BackgroundTransparency = 1 })
	ligne(entete, "RARITY", { Size = UDim2.new(wNom, -6, 1, 0), TextXAlignment = Enum.TextXAlignment.Left }, 14, GRIS)
	for i, m in ipairs(lucks) do
		local x = wNom + wCol * (i - 1)
		local cel = S.cadre(entete, { Position = UDim2.new(x, 2, 0, 0), Size = UDim2.new(wCol, -4, 1, 0), BackgroundColor3 = D.VERT_LUCK, BackgroundTransparency = (m == enAvant and m > 1) and 0.55 or 1 })
		S.arrondi(cel, 8)
		local txt = m <= 1 and "NO LUCK" or B.texteLuck(m)
		if actuelle and math.abs(m - actuelle) < 0.001 and m > 1 then txt = txt .. " (YOU)" end
		ligne(cel, txt, { Size = UDim2.fromScale(1, 1), TextXAlignment = Enum.TextXAlignment.Center }, 15, m > 1 and Color3.fromRGB(170, 255, 170) or GRIS)
	end
	-- lignes (une par rareté) ; les chances de chaque luck
	local colonnes = {}
	for i, m in ipairs(lucks) do
		local par = {}
		for _, r in ipairs(parRarete(cai.id, m)) do par[r.rarete] = r end
		colonnes[i] = par
	end
	for j, r in ipairs(parRarete(cai.id, 1)) do
		local row = S.cadre(bloc, { LayoutOrder = 2 + j, Size = UDim2.new(1, 0, 0, hL), BackgroundColor3 = BLANC, BackgroundTransparency = j % 2 == 0 and 0.96 or 1 })
		S.arrondi(row, 6)
		local rr = C.RARETE[r.rarete]
		local haute = rr and rr.rang >= rangMin()
		local pastille = S.cadre(row, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 2, 0.5, 0), Size = UDim2.fromOffset(6, hL - 8) })
		S.arrondi(pastille, 3)
		S.peindreRarete(pastille, r.rarete)
		local nomR = (rr and rr.nom or r.rarete) .. (r.n > 1 and ("  x" .. r.n) or "")
		ligne(row, nomR, { Position = UDim2.fromOffset(14, 0), Size = UDim2.new(wNom, -16, 1, 0), TextXAlignment = Enum.TextXAlignment.Left }, 15, S.couleurRarete(r.rarete):Lerp(BLANC, 0.3))
		for i, m in ipairs(lucks) do
			local e = colonnes[i][r.rarete]
			local x = wNom + wCol * (i - 1)
			local v = B.texte(row, { Position = UDim2.new(x, 2, 0, 0), Size = UDim2.new(wCol, -4, 1, 0), Text = pct(e and e.pct or 0), TextSize = 16,
				TextColor3 = (haute and m > 1) and Color3.fromRGB(150, 255, 160) or BLANC }, 1.2)
			v.AutoLocalize = false
		end
	end
	return bloc
end

function Pg.ficheLuck(cle)
	local p = cle and C.PRODUIT[cle] or nil
	if p and not Et.produitVisible(cle) then
		P.toast("Not available", false)
		return
	end
	local hB = B.hBouton()
	local fond = B.voile(84, 0.35)
	B.ouvrirFiche(fond)
	local bx = B.boite(fond, 900, 660)
	local actuelle = B.luckActive()
	-- titre + prix
	local t = B.titre(bx, p and string.upper(p.nom) or "LUCK DETAILS", { Position = UDim2.fromOffset(20, 14), Size = UDim2.new(1, -220, 0, 38), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(170, 255, 170), ZIndex = 3 })
	B.tailleMax(t, 32, 12)
	if p then D.prix(bx, Et.prixRobux(cle), { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -22, 0, 16), ZIndex = 3 }, 28, VERT) end
	-- (2026-12-23) le VIP de la saison contient une luck : même fiche (chances sans / avec), avec le reste de ce qu'il donne. Pays
	-- où l'aléatoire payant est interdit : vendu sans la luck, donc sans tableau.
	local estVip = p ~= nil and p.type == "vip"
	local sansLuck = estVip and Et.restreint()
	-- ce que fait la luck (en mots simples), puis ce qu'il faut savoir sur CETTE formule
	local zone = S.defilante(bx, { Position = UDim2.fromOffset(14, 58), Size = UDim2.new(1, -28, 1, -(58 + hB + 30)), ZIndex = 3 })
	S.liste(zone, 8)
	S.marge(zone, 4, 10, 6, 6)
	local ordre = 0
	local function suivant()
		ordre += 1
		return ordre
	end
	local function phrase(txt, couleur, h)
		paragraphe(zone, txt, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, h or 22) }, 16, couleur or BLANC)
	end
	if estVip then
		local s = Et.saison()
		phrase("2X COINS and 2X XP from your matches, a golden title in the lobby and a [VIP] tag in the chat.", BLANC, 22)
		phrase("It works until the season ends: " .. S.compteARebours(Et.saisonRestante()) .. " left. It never renews by itself.", Color3.fromRGB(170, 255, 170))
		phrase("When the season ends you keep the badge forever: " .. C.nomBadge(s and s.n or 1), D.CHAMPAGNE)
		if Et.etat.x2 == true then phrase("You already have 2X COINS forever: it does not add up.", OR) end
	end
	if sansLuck then
		phrase("2X LUCK is not part of the VIP in your country", GRIS)
	else
		phrase("Luck makes LEGENDARY, MYTHIC and LIMITED prizes more likely in every crate. The most common prizes of the crate get less.", BLANC, 42)
	end
	if sansLuck then
		-- (rien de plus : aucune luck dans ce qu'il achète)
	elseif p then
		local mult = estVip and C.LUCK.MULT_VIP or tonumber(p.mult) or 1
		local deja = Et.achatInutile(cle)
		if estVip then
			phrase(B.texteLuck(mult) .. " until the season ends.", Color3.fromRGB(170, 255, 170))
		elseif p.perm then
			phrase(B.texteLuck(mult) .. ": FOREVER!", Color3.fromRGB(170, 255, 170))
		else
			phrase(B.texteLuck(mult) .. " for " .. B.texteDuree(p.duree) .. ". The timer keeps running when you are offline.", Color3.fromRGB(170, 255, 170))
			if B.luckRestante() > 0 then phrase("Buying more time adds to the time left (30 days max).", GRIS) end
		end
		if deja == "vip" then
			phrase("Your VIP already gives you 2X LUCK until the season ends. This one only helps you after that.", OR, 42)
		elseif actuelle >= mult and actuelle > 1 then
			phrase("You already have " .. B.texteLuck(actuelle) .. ". Lucks do not add up: the strongest one is used.", OR, 42)
		else
			phrase("Lucks do not add up: the strongest one is used.", GRIS)
		end
	elseif actuelle > 1 then
		phrase("Your luck now: " .. B.texteLuck(actuelle) .. " (already counted in the crate odds).", Color3.fromRGB(170, 255, 170))
	end
	-- les colonnes : sans luck, chaque luck en vente, et la sienne
	local lucks, vus = { 1 }, { [1] = true }
	local function ajouter(m)
		m = tonumber(m)
		if not m or m <= 1 then return end
		local k = math.floor(m * 100 + 0.5)
		if vus[k] then return end
		vus[k] = true
		table.insert(lucks, m)
	end
	if p then
		ajouter(estVip and C.LUCK.MULT_VIP or p.mult)
		ajouter(actuelle)
	else
		for _, q in ipairs(C.PRODUITS) do
			if q.type == "luck" then ajouter(q.mult) end
		end
		ajouter(actuelle)
	end
	table.sort(lucks)
	local enAvant = estVip and C.LUCK.MULT_VIP or p and (tonumber(p.mult) or 1) or (actuelle > 1 and actuelle or lucks[#lucks])
	if not sansLuck then
		B.titreSection(zone, "THE ODDS, CRATE BY CRATE", suivant())
		for _, cai in ipairs(caissesLuck()) do
			tableauCaisse(zone, suivant(), cai, lucks, enAvant, actuelle)
		end
		phrase("Inside a rarity, items share the chance equally. Only RGX Cyber keeps its own fixed chance. Odds are rounded: they add up to 100% in every crate.", GRIS, 42)
	end
	-- boutons
	local bas = S.cadre(bx, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), BackgroundTransparency = 1, ZIndex = 3 })
	if p then
		local annuler = B.boutonDans("Gris", bas, "CANCEL", { Size = UDim2.new(0.4, -6, 1, 0) }, 20)
		annuler:SetAttribute("SonBouton", "Retour")
		annuler.Activated:Connect(B.fermerFiche)
		local achat = B.boutonPrixDans(bas, cle, { Position = UDim2.new(0.4, 6, 0, 0), Size = UDim2.new(0.6, -6, 1, 0) }, "Vert", "BUY", 22)
		achat.Activated:Connect(function()
			local ok, msg = Et.acheter(cle)
			B.fermerFiche()
			if not ok then P.toast(tostring(msg or "Error"), false) end
		end)
	else
		local fermer = B.boutonDans("Gris", bas, "CLOSE", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.new(0.5, 0, 1, 0) }, 20)
		fermer:SetAttribute("SonBouton", "Retour")
		fermer.Activated:Connect(B.fermerFiche)
	end
	S.clicDehors(fond, bx, B.fermerFiche)
end

-- la carte d'état (gauche) : la luck active, son minuteur, ce que c'est
local function carteEtatLuck(page, groupe)
	local hB = B.hBouton()
	local m = B.luckActive()
	local actif = m > 1
	local k = D.carte(page, { Name = "MaLuck", Size = UDim2.new(0.36, -8, 1, 0), couleur = D.VERT_LUCK, degrade = actif and { Color3.fromRGB(170, 255, 170), D.VERT_LUCK, Color3.fromRGB(20, 130, 70) } or nil,
		reflet = actif, etincelles = actif and 4 or 0, groupe = groupe, teinte = actif and 0.35 or 0.2, survol = false })
	local f = k.corps
	local t = ligne(f, "YOUR LUCK", { Position = UDim2.fromOffset(14, 12), Size = UDim2.new(1, -28, 0, 24) }, 20, GRIS)
	t.TextXAlignment = Enum.TextXAlignment.Center
	-- bas : DETAILS, l'explication
	local det = B.boutonDans("Bleu", f, "DETAILS", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = UDim2.new(1, -24, 0, hB) }, 18)
	det.Activated:Connect(function() Pg.ficheLuck(nil) end)
	local expl = paragraphe(f, "Luck makes LEGENDARY, MYTHIC and LIMITED prizes more likely in every crate.", { AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -(hB + 20)), Size = UDim2.new(1, -24, 0, 44), TextXAlignment = Enum.TextXAlignment.Center }, 15, GRIS)
	expl.Name = "Explication"
	-- milieu : le trèfle (qui brille s'il y a une luck), le multiplicateur, le minuteur
	local yb = hB + 20 + 44 + 6
	local statut = ligne(f, "", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -yb), Size = UDim2.new(1, -24, 0, 28) }, 24, BLANC)
	statut.TextXAlignment = Enum.TextXAlignment.Center
	local grand = B.titre(f, actif and B.texteLuck(m) or "NO LUCK", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -(yb + 30)), Size = UDim2.new(1, -24, 0, 44),
		TextScaled = true, TextColor3 = actif and Color3.fromRGB(150, 255, 160) or GRIS })
	B.tailleMax(grand, 40, 14)
	local zone = S.cadre(f, { Position = UDim2.fromOffset(12, 40), Size = UDim2.new(1, -24, 1, -(40 + yb + 78)), BackgroundTransparency = 1, ZIndex = 2 })
	if actif then D.rayons(zone, D.VERT_LUCK, { ZIndex = 1, Size = UDim2.fromScale(1.35, 1.35) }, groupe, 9, 0.4) end
	D.halo(zone, D.VERT_LUCK, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, actif and 0.6 or 0.25)
	local tr = D.trefle(zone, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.78, 0.78), ZIndex = 2 })
	if not actif then
		if tr:IsA("ImageLabel") then tr.ImageTransparency = 0.45 end
	end
	-- le statut se met à jour tout seul (minuteur)
	local dernier = nil
	D.animer(groupe, statut, function()
		local mm = B.luckActive()
		local reste = B.luckRestante()
		local lt = B.luckTable()
		local txt
		-- (2026-12-23) le x2 dure jusqu'au plus tard des deux : la luck à durée, le VIP de la saison
		if (tonumber(lt.temp) or 0) < mm then reste = 0 end
		if lt.vip then reste = math.max(reste, lt.vip - workspace:GetServerTimeNow()) end
		if mm <= 1 then
			txt = "Get a luck below!"
		elseif reste > 0 and (tonumber(lt.perm) or 1) < mm then
			txt = "ENDS IN " .. (reste >= 86400 and S.compteARebours(reste) or B.formaterDuree(reste))
		else
			txt = "FOREVER!"
		end
		if txt ~= dernier then
			dernier = txt
			statut.Text = txt
			statut.TextColor3 = mm > 1 and BLANC or GRIS
		end
	end)
	D.apparaitre(k.cadre, 0)
end

-- une formule : durée, x2, ce que ça change (un exemple chiffré), le prix (l'achat ouvre la fiche DETAILS)
local function carteFormule(parent, groupe, ordre, largeur, hauteur, p, exemple)
	local hB = B.hBouton()
	local mult = tonumber(p.mult) or 1
	local lt = B.luckTable()
	local aLui = p.perm and (tonumber(lt.perm) or 1) >= mult
	local vedette = p.cle == "LUCK_1D" or (p.perm and not aLui)
	local k = D.carte(parent, { Name = p.cle, LayoutOrder = ordre, Size = UDim2.new(largeur, -10, hauteur, -10), couleur = p.perm and OR or D.VERT_LUCK,
		degrade = (p.perm and not aLui) and B.DEG_OR or nil, reflet = not aLui, etincelles = vedette and 2 or 0, groupe = groupe, teinte = 0.28 })
	local f = k.corps
	if p.cle == "LUCK_1D" then
		D.puce(k.cadre, "POPULAR", ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	elseif p.perm then
		D.puce(k.cadre, "FOREVER!", OR, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	end
	-- bas : le bouton
	local sup = { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -10), Size = UDim2.new(1, -16, 0, hB + 4), ZIndex = 3 }
	-- (2026-12-23) elle finirait avant son VIP, qui donne déjà la même : achat perdu, on le dit et on ne la vend pas
	local deja, perdu = Et.achatInutile(p.cle)
	if aLui then
		local b = B.boutonDans("Gris", f, "OWNED", sup, 20)
		B.desactiver(b, true, "OWNED")
	elseif deja == "vip" and perdu then
		local b = B.boutonDans("Gris", f, "IN YOUR VIP", sup, 20)
		B.desactiver(b, true, "IN YOUR VIP")
	else
		local b = B.boutonPrixDans(f, p.cle, sup, p.perm and "Or" or "Vert", nil, 22)
		b.Activated:Connect(function() B.acheter(p.cle) end)
	end
	local y = 10 + hB + 4 + 6
	-- l'exemple chiffré : « LEGEND VAULT · LEGENDARY OR BETTER · 6% -> 12% »
	if exemple then
		local a, b2 = partHaute(exemple.id, 1), partHaute(exemple.id, mult)
		if a > 0 then
			local v = B.texte(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, 22), Text = pct(a) .. "  ->  " .. pct(b2),
				TextScaled = true, TextColor3 = Color3.fromRGB(150, 255, 160), ZIndex = 3 }, 1.5)
			B.tailleMax(v, 20, 9)
			v.AutoLocalize = false
			y += 22
			ligne(f, exemple.nom, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, 16),
				TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 3 }, 13, GRIS)
			y += 16
			ligne(f, "LEGENDARY OR BETTER", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -16, 0, 16),
				TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 3 }, 13, GRIS)
			y += 18
		end
	end
	-- haut : la durée ; milieu : trèfle + « 2X »
	local duree = p.perm and "FOREVER" or B.texteDuree(p.duree)
	local d = B.titre(f, duree, { Position = UDim2.fromOffset(8, 16), Size = UDim2.new(1, -16, 0, 30), TextScaled = true, TextColor3 = p.perm and OR or BLANC, ZIndex = 3 })
	B.tailleMax(d, 28, 10)
	local zone = S.cadre(f, { Position = UDim2.fromOffset(8, 48), Size = UDim2.new(1, -16, 1, -(48 + y + 4)), BackgroundTransparency = 1, ZIndex = 2 })
	D.halo(zone, p.perm and OR or D.VERT_LUCK, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, 0.45)
	D.trefle(zone, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.fromScale(0.62, 0.62), ZIndex = 2 })
	local mx = B.titre(zone, B.fmtMult(mult) .. "X", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(1, 0.36), TextScaled = true,
		TextColor3 = p.perm and Color3.fromRGB(255, 226, 120) or Color3.fromRGB(170, 255, 170), ZIndex = 3 })
	B.tailleMax(mx, 48, 12)
	mx.AutoLocalize = false
	D.apparaitre(k.cadre, 0.05 * ordre)
end

-- la formule permanente en grande carte couchée : visuel à gauche, textes au milieu, le bouton à droite
local function carteFormuleLarge(parent, groupe, ordre, largeur, p, exemple)
	local hB = B.hBouton()
	local mult = tonumber(p.mult) or 1
	local lt = B.luckTable()
	local aLui = (tonumber(lt.perm) or 1) >= mult
	local k = D.carte(parent, { Name = p.cle, LayoutOrder = ordre, Size = UDim2.new(largeur, -10, 1, -10), couleur = OR, degrade = not aLui and B.DEG_OR or nil, reflet = not aLui,
		etincelles = aLui and 0 or 3, groupe = groupe, teinte = 0.3 })
	local f = k.corps
	D.puce(k.cadre, "FOREVER!", OR, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	-- gauche : trèfle doré + « 2X »
	local vz = S.cadre(f, { Position = UDim2.new(0, 10, 0, 14), Size = UDim2.new(0.28, -10, 1, -24), BackgroundTransparency = 1, ZIndex = 2 })
	if not aLui then D.rayons(vz, OR, { ZIndex = 1, Size = UDim2.fromScale(1.3, 1.3) }, groupe, 8, 0.35) end
	D.halo(vz, OR, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, 0.5)
	D.trefle(vz, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.4), Size = UDim2.fromScale(0.7, 0.7), ZIndex = 2 })
	local mx = B.titre(vz, B.fmtMult(mult) .. "X", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(1, 0.34), TextScaled = true,
		TextColor3 = Color3.fromRGB(255, 226, 120), ZIndex = 3 })
	B.tailleMax(mx, 48, 12)
	mx.AutoLocalize = false
	-- milieu : le nom, ce que ça fait, l'exemple chiffré
	local mz = S.cadre(f, { Position = UDim2.new(0.28, 10, 0, 18), Size = UDim2.new(0.38, -14, 1, -30), BackgroundTransparency = 1, ZIndex = 3 })
	local t = B.titre(mz, B.texteLuck(mult), { Size = UDim2.new(1, 0, 0.3, 0), TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = OR, ZIndex = 3 })
	B.tailleMax(t, 34, 12)
	paragraphe(mz, "In every crate you open, forever!", { Position = UDim2.fromScale(0, 0.32), Size = UDim2.new(1, 0, 0.22, 0), ZIndex = 3 }, 16, BLANC)
	if exemple then
		local a, b2 = partHaute(exemple.id, 1), partHaute(exemple.id, mult)
		if a > 0 then
			ligne(mz, exemple.nom, { Position = UDim2.fromScale(0, 0.56), Size = UDim2.new(1, 0, 0.13, 0), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 14, GRIS)
			ligne(mz, "LEGENDARY OR BETTER", { Position = UDim2.fromScale(0, 0.69), Size = UDim2.new(1, 0, 0.13, 0), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 14, GRIS)
			local v = B.texte(mz, { Position = UDim2.fromScale(0, 0.82), Size = UDim2.new(1, 0, 0.18, 0), Text = pct(a) .. "  ->  " .. pct(b2), TextScaled = true,
				TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(255, 226, 120), ZIndex = 3 }, 1.5)
			B.tailleMax(v, 24, 9)
			v.AutoLocalize = false
		end
	end
	-- droite : le bouton (l'achat ouvre la fiche DETAILS)
	local sup = { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 6), Size = UDim2.new(0.34, -14, 0, hB + 8), ZIndex = 3 }
	if aLui then
		local b = B.boutonDans("Gris", f, "OWNED", sup, 20)
		B.desactiver(b, true, "OWNED")
	else
		local b = B.boutonPrixDans(f, p.cle, sup, "Or", nil, 24)
		b.Activated:Connect(function() B.acheter(p.cle) end)
	end
	D.apparaitre(k.cadre, 0.05 * ordre)
end

function Pg.pageLuck(page, groupe)
	carteEtatLuck(page, groupe)
	local dr = S.cadre(page, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.64, -8, 1, 0), BackgroundTransparency = 1 })
	local formules = formulesLuck()
	local temp, perm = {}, {}
	for _, p in ipairs(formules) do
		if p.perm then table.insert(perm, p) else table.insert(temp, p) end
	end
	local exemple = caisseExemple()
	if #formules == 0 then
		ligne(dr, "No luck for sale right now.", { Size = UDim2.fromScale(1, 1), TextXAlignment = Enum.TextXAlignment.Center }, 22, GRIS)
		return
	end
	-- les temporaires en haut (une rangée), la permanente en bas (une grande carte)
	local hTemp = (#perm > 0 and #temp > 0) and 0.58 or 1
	if #temp > 0 then
		local rang = S.cadre(dr, { Size = UDim2.new(1, 0, hTemp, 0), BackgroundTransparency = 1 })
		S.marge(rang, 12, 0, 0, 0)
		local l = S.liste(rang, 10, true, Enum.HorizontalAlignment.Center)
		l.VerticalAlignment = Enum.VerticalAlignment.Bottom
		for i, p in ipairs(temp) do carteFormule(rang, groupe, i, 1 / #temp, 1, p, exemple) end
	end
	if #perm > 0 then
		local h = 1 - ((#temp > 0) and hTemp or 0)
		local rang = S.cadre(dr, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, h, 0), BackgroundTransparency = 1 })
		S.marge(rang, 14, 0, 0, 0)
		local l = S.liste(rang, 10, true, Enum.HorizontalAlignment.Center)
		l.VerticalAlignment = Enum.VerticalAlignment.Bottom
		for i, p in ipairs(perm) do carteFormuleLarge(rang, groupe, 10 + i, 1 / #perm, p, exemple) end
	end
end

---------------------------------------------------------------------------
-- (2027-01-02, demande du user) BUNDLES : un Sheriff ET son couteau, d'un seul achat (C.BUNDLES, module Bundles). Une carte chacun :
-- les deux armes, la rareté, le prix (ou OWNED), DETAILS = l'écran BUNDLE. Une moitié déjà à lui : écrit sur la carte, avant le prix.
---------------------------------------------------------------------------
local function bundleEnVente(b)
	local id = C.ID_PRODUITS[b.cle]
	return id ~= nil and id ~= 0
end
-- les deux armes d'un bundle dans un cadre : le Sheriff en haut, son couteau dessous
local function armesBundle(z, b, groupe)
	local s = S.cadre(z, { Name = "Sheriff", Size = UDim2.fromScale(1, 0.57), BackgroundTransparency = 1, ZIndex = 2 })
	D.arme3D(s, b.sheriff, groupe, { genre = "Sheriff", angle = 16, amplitude = 20, recul = 1.0 })
	local c = S.cadre(z, { Name = "Couteau", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(0.9, 0.45), BackgroundTransparency = 1, ZIndex = 2 })
	D.arme3D(c, b.couteau, groupe, { genre = "Knife", angle = 16, amplitude = 20, recul = 1.0 })
end

local function carteBundle(parent, groupe, ordre, taille, b)
	local hB = B.hBouton()
	local coul = S.couleurRarete(b.rarete)
	local aSheriff, aCouteau = Et.moities(b)
	local aLui = aSheriff and aCouteau
	local function details() ctx.ouvrir("bundles", { id = b.id }) end
	local k = D.carte(parent, { Name = "Bundle_" .. b.id, LayoutOrder = ordre, Size = taille, couleur = coul, teinte = 0.3, reflet = not aLui, etincelles = aLui and 0 or 3, groupe = groupe })
	local f = k.corps
	ligne(f, b.nom, { Position = UDim2.fromOffset(10, 10), Size = UDim2.new(1, -20, 0, 32), ZIndex = 3 }, 28)
	S.pastilleRarete(f, b.rarete, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 44), ZIndex = 3 })
	-- bas : le prix, les détails, ce qu'on reçoit
	local y = 10
	local hA = S.tactile() and 74 or 48 -- (74 = ~44 vrais pixels au téléphone)
	local function sup(h) return { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -20, 0, h), ZIndex = 3 } end
	if aLui or not bundleEnVente(b) then
		local mot = aLui and "OWNED" or "COMING SOON"
		B.desactiver(B.boutonDans("Gris", f, mot, sup(hA), 20), true, mot)
	else
		local achat = B.boutonPrixDans(f, b.cle, sup(hA), "Vert", "BUY", 24)
		achat.Activated:Connect(function() B.acheter(b.cle) end)
	end
	y += hA + 6
	B.boutonDans("Bleu", f, "DETAILS", sup(hB), 18).Activated:Connect(details)
	y += hB + 6
	local M = ctx.modules.Bundles
	local note = M and M.note and M.note(b) or nil
	if note then
		local p = sup(40)
		p.TextXAlignment = Enum.TextXAlignment.Center
		paragraphe(f, note, p, 14, Color3.fromRGB(255, 214, 120))
		y += 44
	else
		ligne(f, "SHERIFF + KNIFE", sup(22), 18)
		y += 26
	end
	-- milieu : les deux armes (un clic : l'écran BUNDLE)
	local zone = S.cadre(f, { Name = "Armes", Position = UDim2.fromOffset(8, 70), Size = UDim2.new(1, -16, 1, -(70 + y + 2)), BackgroundTransparency = 1, ZIndex = 2 })
	D.halo(zone, coul, { Size = UDim2.fromScale(0.95, 0.95), ZIndex = 1 }, groupe, 0.55)
	armesBundle(zone, b, groupe)
	local clic = S.bouton(zone, { Name = "Details", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Selectable = false, ZIndex = 5 })
	clic.Activated:Connect(details)
	D.apparaitre(k.cadre, 0.05 * ordre)
	return k
end

function Pg.pageBundles(page, groupe)
	local liste = Et.bundles()
	local n = #liste
	if n == 0 then return end
	ligne(page, "You get both, right away. Nothing random.", { Name = "Promesse", Size = UDim2.new(1, 0, 0, 26) }, 18, GRIS)
	local props = { Name = "Bundles", Position = UDim2.fromOffset(0, 34), Size = UDim2.new(1, 0, 1, -34), BackgroundTransparency = 1 }
	local rang = n <= 3 and S.cadre(page, props) or S.defilante(page, props, true) -- (plus de trois : la rangée défile)
	S.marge(rang, 2, 2, 2, 2)
	S.liste(rang, 10, true, n <= 3 and Enum.HorizontalAlignment.Center or nil)
	for i, b in ipairs(liste) do
		carteBundle(rang, groupe, i, n <= 3 and UDim2.new(math.min(1 / n, 0.5), -10, 1, 0) or UDim2.new(0, 300, 1, 0), b)
	end
end

-- celui de l'accueil : le premier en vente qu'il n'a pas en entier
local function bundleVedette()
	for _, b in ipairs(Et.bundles()) do
		if bundleEnVente(b) and Et.produitVisible(b.cle) then return b end
	end
	return nil
end

---------------------------------------------------------------------------
-- FEATURED (accueil) : bannière qui tourne + 3 cartes rapides
---------------------------------------------------------------------------
-- textes et visuels d'une diapo : puce, titre, sous-titre, ligne en plus, boutons (à gauche) ; visuel (à droite)
local function diapo(f, o)
	local hB = B.hBouton()
	local g = S.cadre(f, { Name = "Texte", Position = UDim2.fromOffset(26, 18), Size = UDim2.new(0.52, -26, 1, -36), BackgroundTransparency = 1, ZIndex = 3 })
	local y = 0
	if o.puce then
		D.puce(g, o.puce, o.couleurPuce or ROUGE, { Position = UDim2.fromOffset(0, 0), ZIndex = 4 })
		y += 32
	end
	local t = B.titre(g, o.titre, { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 0.24, 0), TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = o.couleurTitre or OR, ZIndex = 4 })
	B.tailleMax(t, 60, 18)
	local sous = paragraphe(g, o.sous or "", { Position = UDim2.new(0, 0, 0.24, y + 6), Size = UDim2.new(1, 0, 0.2, 0), ZIndex = 4 }, 20, BLANC)
	sous.Name = "Sous"
	if o.plus then
		local pl = ligne(g, o.plus, { Position = UDim2.new(0, 0, 0.44, y + 10), Size = UDim2.new(1, 0, 0, 24), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 19, o.couleurPlus or OR)
		pl.Name = "Plus"
		if o.majPlus then D.animer(o.groupe, pl, function() o.majPlus(pl) end) end
	end
	-- boutons (en bas à gauche : les points de la bannière sont au centre)
	local bas = S.cadre(g, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, hB + 8), BackgroundTransparency = 1, ZIndex = 4 })
	local lb = S.liste(bas, 10, true)
	lb.VerticalAlignment = Enum.VerticalAlignment.Center
	if o.cle then
		local b = B.boutonPrixDans(bas, o.cle, { LayoutOrder = 1, Size = UDim2.new(0.6, -5, 1, 0), ZIndex = 4 }, o.sorte or "Vert", o.prefixe, 24)
		b.Activated:Connect(function()
			if o.action then o.action() else B.acheter(o.cle) end
		end)
	elseif o.texte then
		local b = B.boutonDans(o.sorte or "Vert", bas, o.texte, { LayoutOrder = 1, Size = UDim2.new(0.6, -5, 1, 0), ZIndex = 4 }, 22)
		b.Activated:Connect(function()
			if o.action then o.action() end
		end)
	end
	if o.texte2 then
		local b = B.boutonDans("Gris", bas, o.texte2, { LayoutOrder = 2, Size = UDim2.new(0.4, -5, 1, 0), ZIndex = 4 }, 18)
		b.Activated:Connect(function()
			if o.action2 then o.action2() end
		end)
	end
	-- visuel à droite
	-- (sous la rangée flèches + points de la bannière, en haut à droite : 10 + 40 + 8)
	local v = S.cadre(f, { Name = "Visuel", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -20, 1, -14), Size = UDim2.new(0.46, -20, 1, -(14 + 58)), BackgroundTransparency = 1,
		ZIndex = 2 })
	if o.visuel then
		local ok, err = pcall(o.visuel, v)
		if not ok then warn("[LOBBY] boutique (diapo " .. tostring(o.titre) .. ") : " .. tostring(err)) end
	end
end

-- les diapos possibles, dans l'ordre (on en garde 3)
local function diapos(groupe)
	local res = {}
	local pris = {}
	-- 1. la CHRISTMAS CRATE (tant que Noël dure)
	for _, cai in ipairs(C.CAISSES) do
		if cai.evenement == "noel" and not cai.x2 and cai.produit and Et.produitVisible(cai.produit) and #res < 3 then
			pris.noel = true
			table.insert(res, { fond = { Color3.fromRGB(110, 22, 40), Color3.fromRGB(18, 58, 42) }, accent = OR, construire = function(f)
				local g = type(Et.global.noel) == "table" and Et.global.noel or {}
				local reste, lim = tonumber(g.restants), tonumber(g.limite) or C.NOEL.LIMITE
				local fin = tonumber(g.fin)
				diapo(f, { groupe = groupe, puce = C.NOEL.MARQUE or "WINTER 2026", titre = cai.nom, sous = "Only 100 HOLLYQUILL in the whole game",
					plus = (reste and reste <= 0) and "HOLLYQUILL: SOLD OUT" or ("HOLLYQUILL LEFT: " .. (reste and tostring(reste) or "?") .. " / " .. tostring(lim)),
					couleurPlus = OR,
					cle = cai.produit, prefixe = "BUY", texte2 = "ODDS", action2 = function() ctx.ouvrir("caisses", { caisse = cai.id, cotes = true }) end,
					visuel = function(v)
						D.rayons(v, OR, { ZIndex = 1, Size = UDim2.fromScale(1.5, 1.5) }, groupe, 7, 0.45)
						D.halo(v, Color3.fromRGB(255, 70, 100), { Size = UDim2.fromScale(1.05, 1.05), ZIndex = 1 }, groupe, 0.5)
						D.caisse3D(B.carre(v, 1), cai.id, groupe, { recul = 0.9 })
						if fin then
							local cpt = D.puce(v, "ENDS IN " .. S.compteARebours(fin - workspace:GetServerTimeNow()), CARTE, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), ZIndex = 6 })
							local tx = cpt:FindFirstChild("Texte")
							local der = nil
							D.animer(groupe, cpt, function()
								local s = "ENDS IN " .. S.compteARebours(fin - workspace:GetServerTimeNow())
								if s ~= der and tx then
									der = s
									tx.Text = s
								end
							end)
						end
					end })
			end })
			break
		end
	end
	-- (2027-01-02, demande du user) un BUNDLE qu'il n'a pas en entier (Sheriff + couteau, rien d'aléatoire)
	local bun = #res < 3 and bundleVedette() or nil
	if bun then
		pris.bundle = true
		local coul = S.couleurRarete(bun.rarete)
		table.insert(res, { fond = { coul:Lerp(Color3.fromRGB(20, 22, 34), 0.62), Color3.fromRGB(20, 22, 34) }, accent = coul, construire = function(f)
			diapo(f, { groupe = groupe, puce = C.RARETE[bun.rarete] and C.RARETE[bun.rarete].nom or bun.rarete, couleurPuce = coul, titre = bun.nom .. " BUNDLE",
				couleurTitre = coul:Lerp(BLANC, 0.55), sous = "SHERIFF + KNIFE", plus = "You get both, right away. Nothing random.", couleurPlus = Color3.fromRGB(226, 230, 244),
				cle = bun.cle, prefixe = "BUY", texte2 = "DETAILS", action2 = function() ctx.ouvrir("bundles", { id = bun.id }) end,
				visuel = function(v)
					D.rayons(v, coul, { ZIndex = 1, Size = UDim2.fromScale(1.45, 1.45) }, groupe, 7, 0.4)
					D.halo(v, coul, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, 0.55)
					armesBundle(v, bun, groupe)
				end })
		end })
	end
	-- 2. le VIP (s'il ne l'a pas)
	if Et.produitVisible("VIP") and #res < 3 then
		pris.vip = true
		local s = Et.saison()
		table.insert(res, { fond = { Color3.fromRGB(78, 58, 26), Color3.fromRGB(22, 22, 32) }, accent = D.CHAMPAGNE, construire = function(f)
			diapo(f, { groupe = groupe, puce = "SEASON " .. (s and s.n or 1), titre = "VIP", couleurTitre = D.CHAMPAGNE,
				sous = Et.restreint() and "2X coins, 2X XP and a golden title!" or "2X luck, 2X coins, 2X XP and a golden title!",
				plus = "ENDS IN " .. S.compteARebours(Et.saisonRestante()), couleurPlus = Color3.fromRGB(255, 208, 90),
				cle = "VIP", prefixe = "GET VIP", sorte = "Or", texte2 = "SEE MORE", action2 = function() B.changerOnglet("vip") end,
				visuel = function(v) apercuVIP(v, groupe, false) end })
		end })
	end
	-- 3. la LUCK
	if B.rubriqueVisible("luck") and #res < 3 then
		pris.luck = true
		local exemple = caisseExemple()
		table.insert(res, { fond = { Color3.fromRGB(18, 84, 46), Color3.fromRGB(14, 28, 26) }, accent = D.VERT_LUCK, construire = function(f)
			local m = B.luckActive()
			local sous = "Better odds in every crate, from 3 hours to forever!"
			local plus = nil
			if exemple then
				local a, b = partHaute(exemple.id, 1), partHaute(exemple.id, 2)
				if a > 0 then plus = exemple.nom .. ": LEGENDARY OR BETTER " .. pct(a) .. " -> " .. pct(b) end
			end
			diapo(f, { groupe = groupe, puce = m > 1 and "ACTIVE" or "NEW", couleurPuce = m > 1 and VERT or ROUGE, titre = "2X LUCK", couleurTitre = Color3.fromRGB(150, 255, 160),
				sous = sous, plus = plus, couleurPlus = Color3.fromRGB(170, 255, 170),
				texte = "GET LUCK", action = function() B.changerOnglet("luck") end, texte2 = "DETAILS", action2 = function() Pg.ficheLuck(nil) end,
				visuel = function(v)
					D.rayons(v, D.VERT_LUCK, { ZIndex = 1, Size = UDim2.fromScale(1.45, 1.45) }, groupe, 8, 0.45)
					D.halo(v, D.VERT_LUCK, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, 0.55)
					D.trefle(v, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.78, 0.78), ZIndex = 2 })
					local x = B.titre(v, "2X", { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(0.92, 0.98), Size = UDim2.fromScale(0.42, 0.3), TextScaled = true,
						TextColor3 = Color3.fromRGB(190, 255, 190), Rotation = -8, ZIndex = 3 })
					x.AutoLocalize = false
				end })
		end })
	end
	-- secours : PREMIUM PASS, puis COLORS
	if #res < 3 and Et.produitVisible("PASS_PREMIUM") and Et.etat.prem ~= true then
		pris.premium = true
		local obj = (type(C.PASSE.OBJECTIF) == "table" and C.PASSE.OBJECTIF.id) or "Wyrmfire"
		table.insert(res, { fond = { Color3.fromRGB(96, 60, 14), Color3.fromRGB(26, 22, 34) }, accent = OR, construire = function(f)
			diapo(f, { groupe = groupe, titre = "PREMIUM PASS", sous = C.PASSE.NOM .. "  -  a reward on every tier!", cle = "PASS_PREMIUM", prefixe = "GET PREMIUM", sorte = "Or",
				texte2 = "SEE MORE", action2 = function() B.changerOnglet("passe") end,
				visuel = function(v)
					local o = C.OBJET[obj]
					local coul = S.couleurRarete(o and o.rarete)
					D.rayons(v, coul, { ZIndex = 1, Size = UDim2.fromScale(1.4, 1.4) }, groupe, 8, 0.4)
					D.halo(v, coul, { Size = UDim2.fromScale(0.95, 0.95), ZIndex = 1 }, groupe, 0.5)
					D.arme3D(v, obj, groupe, { angle = 16, amplitude = 26, recul = 1.0 })
				end })
		end })
	end
	if #res < 3 and Pg.aDesCouleurs() then
		pris.couleurs = true
		local fam = famillesTriees()[1]
		table.insert(res, { fond = { Color3.fromRGB(60, 30, 90), Color3.fromRGB(20, 24, 40) }, accent = Color3.fromRGB(184, 51, 255), construire = function(f)
			diapo(f, { groupe = groupe, puce = "NEW", titre = "NEW COLORS", couleurTitre = Color3.fromRGB(230, 190, 255), sous = "New colors for your skins!",
				texte = "SEE COLORS", action = function() B.changerOnglet("couleurs") end,
				visuel = function(v)
					local id = fam.couleurs[1]
					local o = C.OBJET[id]
					local te = (o and typeof(o.teinte) == "Color3") and o.teinte or OR
					D.halo(v, te, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, 0.55)
					D.arme3D(v, id, groupe, { angle = 18, amplitude = 24, recul = 1.0 })
				end })
		end })
	end
	return res, pris
end

-- les cartes rapides possibles (dans l'ordre ; on garde les 3 premières qui ne sont pas déjà dans la bannière)
local function cartesRapides(pris)
	local res = {}
	local sp = C.PRODUIT.STARTER_PACK
	if sp and Et.produitVisible("STARTER_PACK") then
		table.insert(res, { nom = "Starter", titre = "STARTER PACK", sous = "One time only!", couleur = BLEU, degrade = B.DEG_BLEU, puce = "ONE TIME ONLY", cle = "STARTER_PACK",
			prefixe = "BUY", visuel = function(z)
				local img = S.img("starter_pack")
				if img then
					S.image(B.carre(z, 0.9), { Image = img, Size = UDim2.fromScale(1, 1), ZIndex = 2 })
				else
					B.tasPieces(B.carre(z, 0.9), 0, 3)
				end
			end })
	end
	if not pris.couleurs and Pg.aDesCouleurs() then
		local fam = famillesTriees()[1]
		table.insert(res, { nom = "Couleurs", titre = "COLORS", sous = "New colors for your skins!", couleur = Color3.fromRGB(184, 51, 255), puce = "NEW", texte = "SEE COLORS", sorte = "Bleu",
			action = function() B.changerOnglet("couleurs") end, visuel = function(z, groupe)
				local id = fam.couleurs[1]
				D.arme3D(z, id, nil, { angle = 22, recul = 1.0, fixe = true })
				D.pastilleCouleurs(z, Pg.teintesCouleurs(), { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1), Size = UDim2.fromScale(0.36, 0.36), ZIndex = 4 })
			end })
	end
	if not pris.vip and Et.produitVisible("VIP") then
		table.insert(res, { nom = "VIP", titre = "VIP", sous = Et.restreint() and "2X coins, 2X XP and a golden title!" or "2X luck, 2X coins, 2X XP and a golden title!", couleur = D.CHAMPAGNE, couleurTitre = D.CHAMPAGNE, cle = "VIP", sorte = "Or",
			visuel = function(z)
				D.plaqueVIP(z, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.44), ZIndex = 2 })
			end })
	end
	if not pris.luck and B.rubriqueVisible("luck") then
		table.insert(res, { nom = "Luck", titre = "LUCK", sous = "Better odds in every crate!", couleur = D.VERT_LUCK, texte = "SEE LUCK", sorte = "Vert",
			action = function() B.changerOnglet("luck") end, visuel = function(z)
				D.trefle(z, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.86, 0.86), ZIndex = 2 })
			end })
	end
	if not pris.premium and Et.produitVisible("PASS_PREMIUM") and Et.etat.prem ~= true then
		table.insert(res, { nom = "Premium", titre = "PREMIUM PASS", sous = "A reward on every tier!", couleur = OR, couleurTitre = OR, cle = "PASS_PREMIUM", sorte = "Or",
			visuel = function(z)
				local img = S.img("passe_premium")
				if img then S.image(B.carre(z, 0.9), { Image = img, Size = UDim2.fromScale(1, 1), ZIndex = 2 }) else D.arme3D(z, "Wyrmfire", nil, { fixe = true }) end
			end })
	elseif Et.produitVisible("PALIER_10") then
		table.insert(res, { nom = "Paliers", titre = "+10 TIERS", sous = "Jump 10 tiers right away!", couleur = Color3.fromRGB(150, 90, 255), cle = "PALIER_10",
			visuel = function(z) B.iconeRecompense(B.carre(z, 0.9), { t = "paliers", n = 10 }) end })
	end
	-- le meilleur pack de pièces
	local meilleur, ratio = nil, 0
	for _, p in ipairs(C.PRODUITS) do
		if p.type == "pieces" and Et.produitVisible(p.cle) then
			local r = p.n / math.max(1, p.robux)
			if r > ratio then meilleur, ratio = p, r end
		end
	end
	if meilleur then
		table.insert(res, { nom = "Pieces", titre = C.formater(meilleur.n) .. " COINS", sous = "BEST VALUE", couleur = PIECE, couleurTitre = PIECE, cle = meilleur.cle, rayons = true,
			visuel = function(z) B.tasPieces(B.carre(z, 0.95), meilleur.n, 5) end })
	end
	if C.PRODUIT.X2_COINS and Et.etat.x2 ~= true and Et.produitVisible("X2_COINS") then
		table.insert(res, { nom = "X2", titre = "2X COINS", sous = "Win double coins in every match. Forever!", couleur = OR, couleurTitre = OR, cle = "X2_COINS",
			visuel = function(z) B.dessinX2(z) end })
	end
	return res
end

function Pg.pageVedette(page, groupe)
	local liste, pris = diapos(groupe)
	local nbCartes = 0
	local rapides = cartesRapides(pris)
	nbCartes = math.min(3, #rapides)
	local hBan = nbCartes > 0 and 0.58 or 1
	if #liste > 0 then
		D.banniere(page, { Size = UDim2.new(1, 0, hBan, -8) }, liste, groupe)
	else
		hBan = 0
	end
	if nbCartes > 0 then
		local rang = S.cadre(page, { Name = "Rapides", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 10, 1 - hBan, hBan > 0 and -14 or 0),
			BackgroundTransparency = 1 })
		S.marge(rang, 12, 0, 0, 0)
		local l = S.liste(rang, 10, true)
		l.VerticalAlignment = Enum.VerticalAlignment.Bottom
		for i = 1, nbCartes do
			local o = rapides[i]
			local vis = o.visuel
			o.visuel = vis and function(z) vis(z, groupe) end or nil
			petiteCarte(rang, groupe, i, 1 / nbCartes, o)
		end
	end
end

return Pg
