--[[
	SIXSHOT REVOLVERS — TRADUCTION (ModuleScript : ReplicatedStorage.Traduction)
	2026-12-11, demande du user : « une option pour que les gens puissent voir le jeu dans la langue qu'ils souhaitent ».

	Le jeu est écrit en anglais. Ce module traduit un texte AFFICHÉ (le texte anglais exact) dans la langue choisie,
	avec les dictionnaires de ReplicatedStorage.Traductions (un ModuleScript par langue, nommé par son code : fr, es...).
	Format d'un dictionnaire :
		return {
			textes = {
				["PLAY"] = "JOUER",                       -- texte exact
				["Swapped with {1}"] = "Échangé avec {1}", -- modèle : {1}, {2}... = parties variables (nombres, pseudos...)
				["{#1}x {2}"] = "{#1}x {2}",              -- {#1} = un NOMBRE seulement (modèle plus strict)
			},
			bots = { gg = { "gg", "bien joué" }, ... },  -- phrases du chat des bots (clés de Traductions.en)
		}
	- Un modèle doit couvrir le texte ENTIER du label ; ses {n} peuvent changer de place dans la traduction.
	- Une partie variable qui est elle-même un texte exact du dictionnaire est traduite aussi (« Swapped with Jump ») ;
	  « LAST TRAIN KNIFE » et « LAST TRAIN SHERIFF » aussi (modèles « {1} KNIFE », « {1} SHERIFF » : LobbyCommun.nomPrecis).
	- RichText : on essaie le texte entier, sinon chaque morceau entre les balises séparément ; texte sur plusieurs
	  lignes : sinon chaque ligne séparément.
	- Pas de traduction trouvée : le texte reste en anglais.
	Le réglage « Language » (SETTINGS > GAMEPLAY) vaut "auto" (= langue du compte Roblox) ou un code ci-dessous.
	Voir StarterPlayerScripts.ClientTraduction (applique tout ça à l'interface) et docs/traduction/LISEZMOI.md.
	(2026-12-13, LOBBY v5, « langue dès l'entrée »)
	- T.localeDuCompte(joueur) / T.langueDuCompte(joueur) : LA façon de connaître la langue du compte (menu, traduction,
	  écran de chargement). Dans Studio seulement, l'attribut « TestLocale » (sur le joueur ou sur ReplicatedStorage, ex.
	  "es-es", "ja-jp", "nl-nl") remplace la langue du compte : tester plusieurs langues sans changer celle de Studio.
	- Un dictionnaire qui n'est pas encore arrivé (réseau lent) n'est plus « absent pour toute la session » : on réessaie
	  (T.dico, T.attendre). Plus d'attente bloquante de 10 s à la lecture du module.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local LocalizationService = game:GetService("LocalizationService")

local T = {}

-- ordre de la liste du réglage ; nom = nom de la langue DANS cette langue (jamais traduit)
T.LANGUES = {
	{ code = "auto", nom = "AUTO" },
	{ code = "en", nom = "ENGLISH" },
	{ code = "fr", nom = "FRANÇAIS" },
	{ code = "es", nom = "ESPAÑOL" },
	{ code = "pt", nom = "PORTUGUÊS" },
	{ code = "de", nom = "DEUTSCH" },
	{ code = "it", nom = "ITALIANO" },
	{ code = "pl", nom = "POLSKI" },
	{ code = "tr", nom = "TÜRKÇE" },
	{ code = "ru", nom = "РУССКИЙ" },
	{ code = "id", nom = "INDONESIA" },
	{ code = "vi", nom = "TIẾNG VIỆT" },
	{ code = "th", nom = "ภาษาไทย" },
	{ code = "ja", nom = "日本語" },
	{ code = "ko", nom = "한국어" },
	{ code = "zh-cn", nom = "简体中文" },
	{ code = "zh-tw", nom = "繁體中文" },
}
T.CODES = {}
T.NOMS = {}
for _, l in ipairs(T.LANGUES) do
	table.insert(T.CODES, l.code)
	T.NOMS[l.code] = l.nom
end

-- code d'une langue du jeu à partir d'un LocaleId Roblox ("fr-fr" -> "fr", "pt-br" -> "pt", "zh-hant" -> "zh-tw")
function T.depuisLocale(locale)
	locale = string.lower(tostring(locale or "en"))
	if string.sub(locale, 1, 2) == "zh" then
		if string.find(locale, "tw") or string.find(locale, "hk") or string.find(locale, "hant") or string.find(locale, "mo") then
			return "zh-tw"
		end
		return "zh-cn"
	end
	local base = string.match(locale, "^(%a+)") or "en"
	if base == "in" then base = "id" end -- ancien code ISO de l'indonésien
	if base ~= "auto" and T.NOMS[base] then return base end
	return "en"
end

-- langue réelle d'un réglage ("auto" -> langue du compte Roblox)
function T.resoudre(reglage, locale)
	if type(reglage) == "string" and reglage ~= "auto" and T.NOMS[reglage] then return reglage end
	return T.depuisLocale(locale)
end

-- (LOBBY v5) locale du compte Roblox du joueur (ex. "es-es", "pt-br"), jamais vide.
-- Ordre : attribut de test (Studio SEULEMENT) > Player.LocaleId (langue choisie dans le compte, c'est elle qui sert
-- à localiser le contenu des jeux) > LocalizationService.RobloxLocaleId > "en-us".
-- Le test « TestLocale » est ignoré hors de Studio : impossible de s'en servir en ligne.
function T.localeDuCompte(joueur)
	if RunService:IsStudio() then
		local test = joueur and joueur:GetAttribute("TestLocale")
		if type(test) ~= "string" or test == "" then test = ReplicatedStorage:GetAttribute("TestLocale") end
		if type(test) == "string" and test ~= "" then return test end
	end
	local ok, l = pcall(function() return joueur and joueur.LocaleId end)
	if ok and type(l) == "string" and l ~= "" then return l end
	local ok2, r = pcall(function() return LocalizationService.RobloxLocaleId end)
	if ok2 and type(r) == "string" and r ~= "" then return r end
	return "en-us"
end

-- (LOBBY v5) code de langue du jeu du compte du joueur ("es", "zh-tw"... ; "en" si la langue n'est pas dans la liste)
function T.langueDuCompte(joueur)
	return T.depuisLocale(T.localeDuCompte(joueur))
end

---------------------------------------------------------------------------
-- DICTIONNAIRES (chargés à la première utilisation, puis gardés)
---------------------------------------------------------------------------
-- (LOBBY v5) plus de WaitForChild(..., 10) bloquant ici : si le dossier arrivait après 10 s (réseau lent), « dossier »
-- restait vide et plus rien n'était traduit de toute la session. On le cherche à chaque besoin (voir dico).
local dossier = nil
local dicos = {}
local echecs = {} -- code -> { n = nombre d'échecs, t = heure du dernier, definitif = true si le module est cassé }

local function echapperMotif(s)
	return (string.gsub(s, "[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0"))
end

local function compiler(brut)
	local d = { exact = {}, modeles = {}, bots = {}, cache = {}, nbCache = 0, armes = {} }
	if type(brut) ~= "table" then return d end
	for _, genre in ipairs({ "KNIFE", "SHERIFF", "BUNDLE" }) do d.armes[genre] = (brut.textes or {})["{1} " .. genre] end
	for source, cible in pairs(brut.textes or {}) do
		if type(source) == "string" and type(cible) == "string" and cible ~= "" then
			if string.find(source, "{#?%d+}") then
				local ordre = {}
				for n in string.gmatch(source, "{#?(%d+)}") do table.insert(ordre, tonumber(n)) end
				-- texte fixe du modèle (un modèle sans texte fixe, ex. « {1} », attraperait tout : ignoré)
				local fixe = string.gsub(source, "{#?%d+}", "")
				if string.find(fixe, "%a") then
					local motif = echapperMotif(source)
					motif = string.gsub(motif, "{#%d+}", "([%%d%%.,]+)") -- {#1} = un nombre seulement
					motif = string.gsub(motif, "{%d+}", "(.-)")
					table.insert(d.modeles, { motif = "^" .. motif .. "$", ordre = ordre, cible = cible, poids = #fixe })
				end
			else
				d.exact[source] = cible
			end
		end
	end
	-- le modèle au plus long texte fixe passe en premier (le plus précis)
	table.sort(d.modeles, function(a, b) return a.poids > b.poids end)
	if type(brut.bots) == "table" then d.bots = brut.bots end
	return d
end

-- (LOBBY v5) dictionnaire compilé de la langue `code`, ou nil s'il n'est pas (encore) là. Un échec n'est plus définitif :
-- le dossier ou le module peut arriver tard (réseau lent) ; on réessaie au plus une fois toutes les 0,5 s. Seul un
-- module qui plante à la lecture 3 fois de suite est abandonné.
local function dico(code)
	local d = dicos[code]
	if d then return d end
	local e = echecs[code]
	if e and (e.definitif or os.clock() - e.t < 0.5) then return nil end
	if not dossier or not dossier.Parent then dossier = ReplicatedStorage:FindFirstChild("Traductions") end
	local mod = dossier and dossier:FindFirstChild(code)
	if not mod or not mod:IsA("ModuleScript") then
		echecs[code] = { n = (e and e.n or 0) + 1, t = os.clock() }
		return nil
	end
	local ok, brut = pcall(require, mod)
	if not ok then
		local n = (e and e.n or 0) + 1
		echecs[code] = { n = n, t = os.clock(), definitif = n >= 3 }
		if n == 1 or n >= 3 then warn("[TRADUCTION] dictionnaire " .. code .. " illisible : " .. tostring(brut)) end
		return nil
	end
	echecs[code] = nil
	dicos[code] = compiler(brut)
	return dicos[code]
end
T.dico = dico

-- (LOBBY v5) vrai si la langue est prête à traduire (l'anglais n'a pas besoin de dictionnaire)
function T.pret(code)
	return code == nil or code == "en" or dicos[code] ~= nil
end

-- (LOBBY v5) attend (yield) que le dictionnaire de `code` soit chargé, au plus `delai` secondes (10 par défaut) ;
-- renvoie vrai s'il est prêt. À appeler depuis un thread (task.spawn), jamais depuis un gestionnaire d'image.
function T.attendre(code, delai)
	if T.pret(code) or not T.NOMS[code] then return true end
	local fin = os.clock() + (tonumber(delai) or 10)
	while true do
		if dico(code) then return true end
		if os.clock() >= fin then return false end
		task.wait(0.25)
	end
end

---------------------------------------------------------------------------
-- TRADUIRE UN TEXTE
---------------------------------------------------------------------------
-- une partie variable : un texte connu, ou (2027-01-01, bundles) le nom précis d'une arme (« LAST TRAIN KNIFE » -> « COUTEAU LAST TRAIN »)
local function partie(d, v)
	if d.exact[v] then return d.exact[v] end
	local nom, genre = string.match(v, "^(.+) (%u+)$")
	local modele = genre and d.armes[genre]
	return modele and (string.gsub(modele, "{1}", function() return nom end)) or v
end

local function morceau(d, s)
	-- garde les espaces autour (ex. "  PLAY ")
	local avant, coeur, apres = string.match(s, "^(%s*)(.-)(%s*)$")
	if not coeur or coeur == "" or not string.find(coeur, "%a") then return nil end
	local direct = d.exact[coeur]
	if direct then return avant .. direct .. apres end
	for _, m in ipairs(d.modeles) do
		local caps = { string.match(coeur, m.motif) }
		if #caps > 0 then
			local valeurs = {}
			for i, n in ipairs(m.ordre) do
				valeurs[n] = partie(d, caps[i] or "")
			end
			local res = string.gsub(m.cible, "{#?(%d+)}", function(n) return valeurs[tonumber(n)] or "" end)
			return avant .. res .. apres
		end
	end
	return nil
end

-- un bout de texte, sinon ligne par ligne s'il en a plusieurs
local function bout(d, s)
	local r = morceau(d, s)
	if r or not string.find(s, "\n") then return r end
	local change = false
	local lignes = string.split(s, "\n")
	for i, l in ipairs(lignes) do
		local t = morceau(d, l)
		if t then
			lignes[i] = t
			change = true
		end
	end
	return change and table.concat(lignes, "\n") or nil
end

local function traduireAvec(d, texte)
	local r = bout(d, texte)
	if r then return r end
	-- RichText : chaque morceau de texte entre les balises (les balises restent telles quelles)
	if string.find(texte, "<[^<>]*>") then
		local parts, pos, change = {}, 1, false
		while pos <= #texte do
			local a, b = string.find(texte, "<[^<>]*>", pos)
			local fin = a and a - 1 or #texte
			if fin >= pos then
				local s = string.sub(texte, pos, fin)
				local t = bout(d, s)
				if t then change = true end
				table.insert(parts, t or s)
			end
			if not a then break end
			table.insert(parts, string.sub(texte, a, b))
			pos = b + 1
		end
		if change then return table.concat(parts) end
	end
	return nil
end

-- texte traduit dans la langue `code` (ou le texte d'origine si rien ne correspond)
function T.traduire(texte, code)
	if type(texte) ~= "string" or texte == "" or code == "en" or code == nil then return texte end
	if not string.find(texte, "%a") then return texte end
	local d = dico(code)
	if not d then return texte end
	local c = d.cache[texte]
	if c ~= nil then return c end
	local r = traduireAvec(d, texte) or texte
	d.nbCache += 1
	if d.nbCache > 4000 then
		d.cache = {}
		d.nbCache = 0
	end
	d.cache[texte] = r
	return r
end

-- vrai si le texte a une traduction dans cette langue
function T.connu(texte, code)
	return T.traduire(texte, code) ~= texte
end

-- (LOBBY v5) vrai si le dictionnaire de `code` a une entrée pour ce texte, même quand la traduction est identique à
-- l'anglais (« OK », « XP »...). Sert à l'audit des textes sans traduction (ClientTraduction, Studio).
function T.aEntree(texte, code)
	local d = dico(code)
	return d ~= nil and type(texte) == "string" and traduireAvec(d, texte) ~= nil
end

---------------------------------------------------------------------------
-- PHRASES DU CHAT DES BOTS
---------------------------------------------------------------------------
-- phrase n° `variante` de la réaction `cle` dans la langue `code` (anglais si la langue ne l'a pas)
function T.phraseBot(cle, variante, code)
	local liste
	local d = code and dico(code)
	if d and type(d.bots[cle]) == "table" and #d.bots[cle] > 0 then liste = d.bots[cle] end
	if not liste then
		local en = dico("en")
		liste = en and en.bots[cle]
	end
	if type(liste) ~= "table" or #liste == 0 then return nil end
	variante = math.max(1, math.floor(tonumber(variante) or 1))
	return liste[(variante - 1) % #liste + 1]
end

-- nombre de phrases anglaises d'une réaction (le serveur tire la variante)
function T.nbPhrases(cle)
	local en = dico("en")
	local liste = en and en.bots[cle]
	return type(liste) == "table" and #liste or 0
end

return T
