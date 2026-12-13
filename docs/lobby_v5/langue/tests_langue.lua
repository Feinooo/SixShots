--[[
	TESTS DE LA LANGUE DÈS L'ENTRÉE (LOBBY v5, agent LANGUE) — extraits à lancer par le pilote (execute_luau), un bloc à la fois.
	Rien ici n'est à installer dans le jeu. « TestLocale » n'a d'effet que dans Studio (RunService:IsStudio()).
	Rappel : les attributs posés par un LocalScript (Langue, LangueOk, LangueReglage) sont LOCAUX au client : le serveur ne les
	voit pas. On les lit par l'audit (bloc 5), qui écrit dans la sortie. Ce que fait le serveur (attributs « TestLocale »,
	« AuditerLangue » sur le joueur) arrive bien au client.
]]

---------------------------------------------------------------------------
-- 1) EN MODE ÉDITION : les codes de langue (locale du compte -> langue du jeu). Doit afficher « tous les codes OK ».
---------------------------------------------------------------------------
do
	local T = require(game:GetService("ReplicatedStorage").Traduction)
	local attendu = {
		["en-us"] = "en", ["en-gb"] = "en", ["es-es"] = "es", ["es-mx"] = "es", ["es-419"] = "es", ["es_mx"] = "es",
		["pt-br"] = "pt", ["pt-pt"] = "pt", ["fr-fr"] = "fr", ["fr-ca"] = "fr", ["de-de"] = "de", ["it-it"] = "it",
		["pl-pl"] = "pl", ["tr-tr"] = "tr", ["ru-ru"] = "ru", ["id-id"] = "id", ["in-id"] = "id", ["vi-vn"] = "vi",
		["th-th"] = "th", ["ja-jp"] = "ja", ["ko-kr"] = "ko", ["zh-cn"] = "zh-cn", ["zh-hans"] = "zh-cn", ["zh-sg"] = "zh-cn",
		["zh-tw"] = "zh-tw", ["zh-hk"] = "zh-tw", ["zh-hant"] = "zh-tw", ["zh-mo"] = "zh-tw", ["zh_tw"] = "zh-tw",
		-- hors liste -> anglais
		["nl-nl"] = "en", ["ar-001"] = "en", ["fil-ph"] = "en", ["uk-ua"] = "en", ["hi-in"] = "en", ["sv-se"] = "en",
		[""] = "en", ["xx"] = "en", ["EN-US"] = "en", ["ES-ES"] = "es",
	}
	local mauvais = 0
	for locale, code in pairs(attendu) do
		local r = T.depuisLocale(locale)
		if r ~= code then
			mauvais += 1
			warn(("MAUVAIS : %q -> %s (attendu %s)"):format(locale, r, code))
		end
	end
	print(mauvais == 0 and "tous les codes OK" or (mauvais .. " code(s) faux"))
	-- les 15 dictionnaires se chargent ?
	for _, code in ipairs(T.CODES) do
		if code ~= "auto" and code ~= "en" then
			print(code, T.dico(code) and "dictionnaire OK" or "DICTIONNAIRE ABSENT")
		end
	end
end

---------------------------------------------------------------------------
-- 2) EN MODE ÉDITION, AVANT DE LANCER PLAY : choisir la langue du « compte » de test (une seule à la fois)
--    Espagnol puis japonais puis une langue hors liste (anglais attendu) :
---------------------------------------------------------------------------
-- game:GetService("ReplicatedStorage"):SetAttribute("TestLocale", "es-es")
-- game:GetService("ReplicatedStorage"):SetAttribute("TestLocale", "ja-jp")
-- game:GetService("ReplicatedStorage"):SetAttribute("TestLocale", "nl-nl")
-- Après les tests (important : sinon l'attribut reste dans la place ; il est inoffensif en ligne mais autant le retirer) :
-- game:GetService("ReplicatedStorage"):SetAttribute("TestLocale", nil)

---------------------------------------------------------------------------
-- 3) PENDANT PLAY (contexte serveur) : changer la langue du compte de test en direct
---------------------------------------------------------------------------
-- local p = game:GetService("Players"):GetPlayers()[1]
-- p:SetAttribute("TestLocale", "ja-jp")     -- le jeu doit passer en japonais sans rien recharger
-- p:SetAttribute("TestLocale", "xx-xx")     -- langue inconnue : anglais
-- p:SetAttribute("TestLocale", nil)         -- retour à ReplicatedStorage.TestLocale, sinon à la vraie langue de Studio

---------------------------------------------------------------------------
-- 4) PENDANT PLAY : simuler « le joueur a choisi sa langue à la main » sans passer par le menu (test de priorité)
--    (le vrai test passe par SETTINGS > GAMEPLAY > Language, voir COMPTE_RENDU.md)
---------------------------------------------------------------------------
-- local p = game:GetService("Players"):GetPlayers()[1]
-- p:SetAttribute("LangueReglage", "fr")     -- doit passer en français, quelle que soit la langue du compte
-- p:SetAttribute("LangueReglage", "auto")   -- doit revenir à la langue du compte

---------------------------------------------------------------------------
-- 5) PENDANT PLAY (contexte serveur) : AUDIT. Écrit dans la sortie du CLIENT : la langue, l'état du dictionnaire, LangueOk,
--    LangueReglage, la locale du compte, puis chaque texte de l'interface sans entrée dans le dictionnaire.
--    Ouvrir d'abord les menus (INVENTORY, SHOP, PASS, CRATES, RANKED, LEADERBOARDS, DAILY, SETTINGS) : leurs textes n'existent qu'une
--    fois construits. Normal dans la liste : pseudos, noms de skins / maps, chiffres, noms de touches.
---------------------------------------------------------------------------
-- local p = game:GetService("Players"):GetPlayers()[1]
-- p:SetAttribute("AuditerLangue", nil)
-- task.wait(0.5)
-- p:SetAttribute("AuditerLangue", true)
