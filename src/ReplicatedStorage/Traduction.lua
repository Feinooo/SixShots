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
	- Une partie variable qui est elle-même un texte exact du dictionnaire est traduite aussi (« Swapped with Jump »).
	- RichText : on essaie le texte entier, sinon chaque morceau entre les balises séparément ; texte sur plusieurs
	  lignes : sinon chaque ligne séparément.
	- Pas de traduction trouvée : le texte reste en anglais.
	Le réglage « Language » (SETTINGS > GAMEPLAY) vaut "auto" (= langue du compte Roblox) ou un code ci-dessous.
	Voir StarterPlayerScripts.ClientTraduction (applique tout ça à l'interface) et docs/traduction/LISEZMOI.md.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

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
	if T.NOMS[base] then return base end
	return "en"
end

-- langue réelle d'un réglage ("auto" -> langue du compte Roblox)
function T.resoudre(reglage, locale)
	if type(reglage) == "string" and reglage ~= "auto" and T.NOMS[reglage] then return reglage end
	return T.depuisLocale(locale)
end

---------------------------------------------------------------------------
-- DICTIONNAIRES (chargés à la première utilisation, puis gardés)
---------------------------------------------------------------------------
local dossier = ReplicatedStorage:WaitForChild("Traductions", 10)
local dicos = {}

local function echapperMotif(s)
	return (string.gsub(s, "[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0"))
end

local function compiler(brut)
	local d = { exact = {}, modeles = {}, bots = {}, cache = {}, nbCache = 0 }
	if type(brut) ~= "table" then return d end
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

local function dico(code)
	if dicos[code] ~= nil then return dicos[code] or nil end
	local mod = dossier and dossier:FindFirstChild(code)
	if not mod or not mod:IsA("ModuleScript") then
		dicos[code] = false
		return nil
	end
	local ok, brut = pcall(require, mod)
	if not ok then
		warn("[TRADUCTION] dictionnaire " .. code .. " illisible : " .. tostring(brut))
		dicos[code] = false
		return nil
	end
	dicos[code] = compiler(brut)
	return dicos[code]
end
T.dico = dico

---------------------------------------------------------------------------
-- TRADUIRE UN TEXTE
---------------------------------------------------------------------------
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
				local v = caps[i] or ""
				valeurs[n] = d.exact[v] or v -- une partie variable qui est un texte connu est traduite aussi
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
