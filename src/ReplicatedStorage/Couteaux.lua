--[[
	SIX SHOTS — REGISTRE DES COUTEAUX À EUX (2026-12-31, mission COUTEAUX). ModuleScript « Couteaux » dans ReplicatedStorage.
	Un couteau qui a ses propres pièces mobiles et ses propres gestes = UNE ligne dans M.FICHES + ses modules. ClientJeu,
	AnimsSkins, Finishers, la vitrine et le serveur passent tous par ici (mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md).
	Le Classic, ses camouflages et le couteau du Hollyquill n'ont PAS de fiche : ils gardent leur code, inchangé.

	RÈGLE D'OR : un couteau est cosmétique. Il touche EXACTEMENT comme le Classic :
	  * le touché se calcule avec la « lame fantôme » (ClientJeu : S.fantome) : la lame du Classic, jouant les gestes du
	    Classic aux mêmes instants. La lame affichée n'y change rien ;
	  * M.preparer impose les temps qui comptent (délai avant de frapper, coups interruptibles) et retire ce qui
	    toucherait à la visée (caméra) ou bloquerait (lancer en l'air).

	La clé d'une fiche = le « profil » du couteau (attribut « Profil » de l'outil, champ `profil` du catalogue).
	  anims    : module d'animations (interface ci-dessous)
	  finisher : module du finisher à lui (nil : la coupe de tous les couteaux). Il s'appelle « Couteau<Profil> » partout.
	  cache    : moment où le corps disparaît si l'effet ne peut pas se jouer

	Interface d'un module d'animations (tout est facultatif sauf SORTIE, INSPECTIONS, ATTENTES, COUPS, GESTES) :
	  SORTIE = nom ; INSPECTIONS = { noms, joués à tour de rôle } ; ATTENTES = { noms }
	  COUPS = { coup 1, coup 2, coupe du finisher } (noms de GESTES) : ce qu'un coup n'écrit pas (trajet des mains, son)
	           vient du Classic ; en plus, `flip` et `roule` = { { secondes, degrés }, ... } (voir M.figureCoup)
	  GESTES = { [nom] = geste au format de ClientJeu, + `pieces` = { [articulation] = { { moment, valeur [, courbe] }, ... } } }
	           moment : 0..1 pour un geste, secondes depuis le clic pour un coup ; valeur : degrés (pivot) ou studs (glisse)
	           courbe du segment qui PART de la clé : "doux" (par défaut), "lin", "vif", "lent"
	  SONS = { [nom] = fiche de son au format SONS de ClientJeu } ; SWISH = { son du coup 1, son du coup 2 }
	  sonKill(rang) -> nom du son de signature, volume, hauteur (par-dessus le son de kill commun des couteaux)
	  ARTICULATIONS = { { nom, parent, type = "pivot" | "glisse", direction = Vector3 (repère de l'outil : -Z la pointe,
	                    Y le haut, X la droite), axe = nom du repère (sinon nom), pieces = { noms } }, ... } parents d'abord
	  offsets(info, vue, etat, t, valeurs) -> { [pièce] = CFrame } en plus ; peut changer `valeurs` (roue qui tourne...)
	  kill(info, rang) ; nettoyer(info)
]]
local M = {}

local ReplicatedStorage = game:GetService("ReplicatedStorage")

M.CLASSIC = "Service" -- (= LobbyCommun.COUTEAU_CLASSIC : l'id du couteau de base)

M.FICHES = {
	-- SWITCHBACK, le couteau papillon en acier (2027-01-02, finisher FOLDED : la victime se fait plier entre deux manches géants)
	Switchback = { anims = "AnimsSwitchback", finisher = "FinisherSwitchback", cache = 0.42 },
	-- QUICKDRAW, le couteau automatique (la coupe de tous les couteaux)
	Quickdraw = { anims = "AnimsQuickdraw" },
	-- ANDROMEDA, le karambit galaxie (2027-01-02, EVENT HORIZON ; MILKY WAY à 5 kills d'affilée et plus)
	Andromeda = { anims = "AnimsAndromeda", finisher = "FinisherAndromeda", cache = 0.70 },
	-- LAST TRAIN, le Bowie en pièces de locomotive ; son finisher dit lui-même quand la victime a disparu (0,85 s ALL
	-- ABOARD ; 1,55 s END OF THE LINE, à 5 kills d'affilée et plus)
	LastTrain = { anims = "AnimsLastTrain", finisher = "FinisherLastTrain", cache = 0.85 },
}

---------------------------------------------------------------------------
-- MODULES (chargés à la demande ; en erreur : le couteau garde les gestes du Classic)
---------------------------------------------------------------------------
local modules = {}
local function charger(nom)
	if not nom then return nil end
	if modules[nom] == nil then
		local m = ReplicatedStorage:FindFirstChild(nom) or ReplicatedStorage:WaitForChild(nom, 5)
		local ok, r = pcall(function() return m and require(m) end)
		if not (ok and type(r) == "table") then
			warn("[SIX SHOTS] " .. nom .. " : " .. tostring(r or "module absent"))
			r = false
		end
		modules[nom] = r
	end
	return modules[nom] or nil
end
-- (couleurs à 10 Robux : le même module aux teintes de la couleur, voir CouleursSkins)
local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins"))

function M.anims(profil, skinId)
	local f = profil ~= nil and M.FICHES[profil]
	return f and Couleurs.choisir(charger(f.anims), f.anims, skinId) or nil
end

---------------------------------------------------------------------------
-- FINISHERS
---------------------------------------------------------------------------
local PREFIXE = "Couteau"
local function ficheFinisher(nom)
	local base, couleur = Couleurs.decoupe(nom)
	if type(base) ~= "string" or string.sub(base, 1, #PREFIXE) ~= PREFIXE then return nil end
	local f = M.FICHES[string.sub(base, #PREFIXE + 1)]
	return f and f.finisher and f or nil, couleur
end
-- le finisher d'un outil « Knife » : la même règle pour le serveur, la mort prédite chez le tireur et la vitrine
function M.nomFinisher(outil)
	local profil = outil and outil:GetAttribute("Profil")
	local f = profil ~= nil and M.FICHES[profil]
	if profil ~= "Hollyquill" and not (f and f.finisher) then return PREFIXE end
	local v = outil:GetAttribute("Variante")
	return PREFIXE .. profil .. (type(v) == "string" and "@" .. v or "")
end
function M.finisher(nom)
	local f, couleur = ficheFinisher(nom)
	return f and Couleurs.choisir(charger(f.finisher), f.finisher, couleur) or nil
end
function M.estFinisher(nom) return ficheFinisher(nom) ~= nil end
-- ses gestes et son finisher se chargent dès qu'on voit ce couteau en main (chez n'importe qui), avant son premier kill
function M.prechauffer(outil)
	local nom = M.nomFinisher(outil)
	if not ficheFinisher(nom) then return end
	task.defer(function()
		M.finisher(nom)
		task.wait(0.1)
		M.anims(outil:GetAttribute("Profil"), outil:GetAttribute("Skin"))
	end)
end
function M.cache(nom, serie)
	local mod = M.finisher(nom)
	local ok, s = pcall(function() return mod and mod.eclat(serie) end)
	return (ok and tonumber(s)) or (ficheFinisher(nom) or {}).cache or 1
end

---------------------------------------------------------------------------
-- GESTES : versés dans la table GESTES de ClientJeu, avec les temps du Classic
---------------------------------------------------------------------------
local function liste(...)
	local t = {}
	for _, l in ipairs({ ... }) do
		for _, nom in ipairs(type(l) == "table" and l or { l }) do table.insert(t, nom) end
	end
	return t
end
-- GESTES, SONS : les tables de ClientJeu ; coupsClassic = { coup 1, coup 2, coupe } du Classic
function M.preparer(GESTES, coupsClassic)
	for profil in pairs(M.FICHES) do
		local a = M.anims(profil)
		if a then
			for nom, def in pairs(a.GESTES or {}) do
				def.camera, def.lacher, def.attrape, def.cale = nil, nil, nil, nil
				def.bloque = 0
				GESTES[nom] = def
			end
			local function regler(noms, equivalent, props)
				for _, nom in ipairs(noms) do
					local def = GESTES[nom]
					if def then
						def.equivalent = equivalent
						for k, v in pairs(props) do def[k] = v end
					else
						warn("[SIX SHOTS] couteau " .. profil .. " : geste « " .. tostring(nom) .. " » introuvable.")
					end
				end
			end
			local sortie = GESTES.sortieCouteau
			regler(liste(a.SORTIE), "sortieCouteau", { bloque = sortie.bloque, inspectApres = sortie.inspectApres, coupable = true, sortie = true })
			regler(liste(a.INSPECTIONS), "inspectionCouteau", { coupable = true })
			regler(liste(a.ATTENTES), "attenteCouteauRoule", { annulable = true })
			for i, nom in ipairs(a.COUPS or {}) do
				local def, classic = GESTES[nom], coupsClassic[i]
				if def and classic then
					-- ce que le module n'écrit pas vient du Classic (trajet des mains, son, fondus) ; la durée, toujours
					for k, v in pairs(classic) do
						if def[k] == nil then def[k] = v end
					end
					def.duree = classic.duree
				end
			end
		end
	end
	M.GESTES = GESTES
end
-- les sons des couteaux dans la table SONS de ClientJeu (`demande` : chargés quand on a le couteau, pas à l'entrée du jeu)
function M.verserSons(SONS)
	for profil in pairs(M.FICHES) do
		local a = M.anims(profil)
		for nom, s in pairs(a and a.SONS or {}) do
			s.demande = true
			SONS[nom] = s
		end
	end
end
local sonsCharges = {}
function M.prechargerSons(profil)
	local a = M.anims(profil)
	if not a or sonsCharges[profil] then return end
	sonsCharges[profil] = true
	task.spawn(function()
		local sons = {}
		for _, s in pairs(a.SONS or {}) do
			for _, id in ipairs(s.ids or { s.id }) do
				local son = Instance.new("Sound")
				son.SoundId = type(id) == "table" and id.id or id
				table.insert(sons, son)
			end
		end
		pcall(function() game:GetService("ContentProvider"):PreloadAsync(sons) end)
		for _, son in ipairs(sons) do son:Destroy() end
	end)
end
-- le son long d'un geste s'arrête avec lui (coup, changement d'arme, inspection relancée, mort) : fondu de 0,07 s. Un son
-- presque fini (moins de 0,25 s) se termine tout seul, comme la fin d'un geste joué jusqu'au bout.
function M.suivreSon(S, son, g)
	task.spawn(function()
		local fin = os.clock() + 6
		while son.Parent and os.clock() < fin do
			local coupe = g.annuleA or (S.coupDebut or 0) > g.debut or (S.geste ~= g and os.clock() < g.debut + g.def.duree - 0.05)
			if coupe then
				local reste = son.TimeLength > 0 and (son.TimeLength - son.TimePosition) / math.max(0.01, son.PlaybackSpeed) or 1
				if reste > 0.25 then
					game:GetService("TweenService"):Create(son, TweenInfo.new(0.07), { Volume = 0 }):Play()
					game:GetService("Debris"):AddItem(son, 0.1)
				end
				return
			end
			if S.geste ~= g then return end -- geste fini tout seul
			task.wait()
		end
	end)
end
-- le coup n° num de cette vue (nil : ceux du Classic)
function M.coup(vue, num)
	local a = vue and vue.couteau
	return a and M.GESTES and M.GESTES[(a.COUPS or {})[num or 1] or ""] or nil
end
-- pendant un coup, le couteau peut aussi pivoter dans la paume (`flip`) ou rouler autour de sa lame (`roule`) : clés
-- { secondes depuis le clic, degrés [, courbe] }. Rend flip (rad), roule (rad) ; d'un coup à l'autre, fondu sans saut
function M.figureCoup(vue, def, ref, tc)
	local f = vue._figure
	if not f then
		f = { flip = 0, roule = 0 }
		vue._figure = f
	end
	if f.ref ~= ref then
		f.ref = ref
		f.flip0, f.roule0 = (f.flip + 180) % 360 - 180, (f.roule + 180) % 360 - 180
	end
	local reste = 1 - math.clamp(tc / 0.08, 0, 1)
	reste = reste * reste * (3 - 2 * reste)
	f.flip = (def.flip and M.valeur(def.flip, tc) or 0) + f.flip0 * reste
	f.roule = (def.roule and M.valeur(def.roule, tc) or 0) + f.roule0 * reste
	return math.rad(f.flip), math.rad(f.roule)
end
-- la figure d'inspection suivante : à tour de rôle, la première d'abord
local tour = {}
function M.inspection(vue)
	local a = vue.couteau
	local n = #a.INSPECTIONS
	local i = (tour[vue.profil] or 0) % n + 1
	tour[vue.profil] = i
	return a.INSPECTIONS[i]
end

---------------------------------------------------------------------------
-- PIÈCES MOBILES
---------------------------------------------------------------------------
local FONDU = 0.08 -- (s) d'un geste coupé au suivant : les pièces rejoignent leur nouvelle place, jamais d'un coup
local function courbe(nom, u)
	if nom == "lin" then return u end
	if nom == "vif" then return 1 - (1 - u) * (1 - u) end
	if nom == "lent" then return u * u end
	return u * u * (3 - 2 * u)
end
function M.valeur(cles, p)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then return a[2] + (b[2] - a[2]) * courbe(a[3], (p - a[1]) / math.max(1e-4, b[1] - a[1])) end
	end
	return cles[#cles][2]
end

-- place de chaque pièce mobile, dans le repère de la vue (rotModele = rotation du couteau dans la main)
function M.cadres(a, attributs, rotModele, valeurs)
	local ex, cumul = {}, {}
	local inverse = rotModele:Inverse()
	for _, art in ipairs(a.ARTICULATIONS or {}) do
		local v = valeurs[art.nom] or 0
		local cf
		if art.type == "glisse" then
			cf = CFrame.new(art.direction.Unit * v)
		else
			local axe = attributs["Axe" .. (art.axe or art.nom)] or Vector3.zero
			cf = CFrame.new(axe) * CFrame.fromAxisAngle(art.direction.Unit, math.rad(v)) * CFrame.new(-axe)
		end
		if art.parent and cumul[art.parent] then cf = cumul[art.parent] * cf end
		cumul[art.nom] = cf
		local place = rotModele * cf * inverse
		for _, nom in ipairs(art.pieces) do
			ex[nom] = place
			if nom == "Teinte_Lame" then ex.Eclat_Lame = place end -- (la lueur posée sur la lame la suit)
		end
	end
	return ex
end

-- appelé à chaque image par AnimsSkins.offsets. etat.gesteRef = S.geste ; etat.coupRef = l'identité du coup en cours (nil :
-- pas de coup), etat.coupNum, etat.coupTemps (s depuis le clic)
function M.offsets(vue, etat, t)
	local a = vue.couteau
	local info = vue._couteau
	if not info then
		info = { pieces = {}, valeurs = {} }
		for _, piece in ipairs(vue.parts) do info.pieces[piece.nom] = piece end
		vue._couteau = info
	end
	-- la source du mouvement : le coup, sinon le geste en cours, sinon le repos (tout à 0 : couteau ouvert)
	local g = etat.gesteRef
	local source, pistes, p
	if etat.coupRef then
		local def = M.coup(vue, etat.coupNum)
		source, pistes, p = etat.coupRef, def and def.pieces, etat.coupTemps
	elseif g and not g.annuleA then
		source, pistes = g, g.def.pieces
		p = math.clamp((t - g.debut) / g.def.duree, 0, 1)
		local fige = workspace:GetAttribute("GesteFige") -- (test : voir ClientJeu)
		if type(fige) == "number" then p = math.clamp(fige, 0, 0.999) end
	end
	local nouvelle = info.lu and info.source ~= source
	info.source, info.lu = source, true
	if nouvelle then info.fondu = t end
	local u = info.fondu and (t - info.fondu) / FONDU or 1
	if u >= 1 then info.fondu = nil end
	u = courbe("doux", math.clamp(u, 0, 1))
	local valeurs = {}
	for _, art in ipairs(a.ARTICULATIONS or {}) do
		local nom = art.nom
		local cles = pistes and pistes[nom]
		local but = cles and M.valeur(cles, p) or 0
		if nouvelle then
			-- on part de la place affichée, par le plus court chemin (un tour complet de plus ou de moins ne se voit pas)
			local v0 = info.valeurs[nom] or 0
			if art.type ~= "glisse" then v0 += 360 * math.round((but - v0) / 360) end
			info.depart = info.depart or {}
			info.depart[nom] = v0
		end
		valeurs[nom] = info.fondu and info.depart[nom] + (but - info.depart[nom]) * u or but
	end
	local plus = a.offsets and a.offsets(info, vue, etat, t, valeurs)
	info.valeurs = valeurs
	local ex = M.cadres(a, vue.attributs, vue.rotModele, valeurs)
	for nom, cf in pairs(plus or {}) do ex[nom] = ex[nom] and ex[nom] * cf or cf end
	return ex
end

function M.kill(vue, rang)
	local a = vue.couteau
	if a.kill and vue._couteau then pcall(a.kill, vue._couteau, rang) end
	if a.sonKill then return a.sonKill(rang) end
	return nil
end
function M.nettoyer(vue)
	local a = vue.couteau
	if a.nettoyer and vue._couteau then pcall(a.nettoyer, vue._couteau) end
end

return M
