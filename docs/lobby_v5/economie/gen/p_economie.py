# Patch de ServerScriptService/Economie.lua (agent ÉCONOMIE, LOBBY v5). 4 espaces = 1 tabulation.
BLOCS = []
TIRETS = "-" * 75

# 1. état du serveur : VIP, politique connue
BLOCS.append(("""
E.limiteTest = nil -- (Studio seulement) limite abaissée pour tester l'épuisement
""", """
E.limiteTest = nil -- (Studio seulement) limite abaissée pour tester l'épuisement
E.vip = {}         -- (2026-12-13, LOBBY v5) [joueur] = true : game pass VIP (vérifié à l'arrivée et à l'achat)
E.vipTest = {}     -- (LOBBY v5) [joueur] = true / false : VIP forcé par l'admin pour tester ; nil = le vrai game pass
E.politiqueVue = {} -- (LOBBY v5) [joueur] = true : PolicyService a répondu (ou abandon après 3 essais)
"""))

# 2. équiper une couleur exige sa base
BLOCS.append(("""
local function peutEquiperSheriff(joueur, d, id)
    local o = C.OBJET[id]
    if not o or o.type ~= "sheriff" or not E.installe(id) then return false end
    return E.possede(d, id) or E.estTesteur(joueur)
end
""", """
-- (2026-12-13, LOBBY v5) une COULEUR de skin (LobbyCommun : base) exige aussi son skin de BASE, sauf mode testeur /
-- admin tout débloqué (comme avant : tout est équipable), et sauf une couleur gardée d'avant la v5 (possédée sans la
-- base au moment de la migration : d.couleursAnciennes ; avant la migration, toute couleur possédée compte comme
-- ancienne). 2e valeur si le refus vient de la base : "base".
local function couleurAncienne(d, id)
    if (tonumber(d.versionCouleurs) or 0) < 1 then return true end
    return type(d.couleursAnciennes) == "table" and d.couleursAnciennes[id] == true
end
local function peutEquiperSheriff(joueur, d, id)
    local o = C.OBJET[id]
    if not o or o.type ~= "sheriff" or not E.installe(id) then return false end
    if E.estTesteur(joueur) then return true end
    if not E.possede(d, id) then return false end
    if o.base and not E.possede(d, o.base) and not couleurAncienne(d, id) then return false, "base" end
    return true
end
"""))

# 3. remise en ordre de l'équipement (après un retrait d'objet par l'admin, par ex.)
BLOCS.append(("""
E.peutEquiperSheriff = peutEquiperSheriff
""", """
E.peutEquiperSheriff = peutEquiperSheriff
-- (2026-12-13, LOBBY v5) l'arme équipée n'est plus équipable (ex. l'admin a retiré la BASE d'une couleur équipée) :
-- retour à Service / au Classic. Renvoie true si ça a changé (publier ensuite).
function E.verifierEquipement(joueur, d)
    local change = false
    if not peutEquiperSheriff(joueur, d, d.skin or "") then
        d.skin = ctx.CONFIG.SKIN_DEPART
        change = true
    end
    if not peutEquiperCouteau(joueur, d, d.couteau or "") then
        d.couteau = C.COUTEAU_CLASSIC
        change = true
    end
    return change
end
"""))

# 4. migration : couleurs gardées d'avant la v5 + luck
BLOCS.append(("""
    -- le HOLLYQUILL n'est plus offert : on ne le garde équipé que s'il est possédé (ou en mode testeur)
""", """
    -- (2026-12-13, LOBBY v5) COULEURS DE SKIN (une seule fois : versionCouleurs 1) : une couleur possédée SANS son skin de
    -- base (gagnée avant la v5 dans une caisse, comme un skin entier) reste équipable (d.couleursAnciennes) ; les
    -- couleurs achetées ensuite (10 Robux) exigent la base. Rien n'est retiré à personne.
    if (tonumber(d.versionCouleurs) or 0) < 1 then
        local anciennes = {}
        for id in pairs(d.skins) do
            local o = C.OBJET[id]
            if o and o.base and not E.possede(d, o.base) then anciennes[id] = true end
        end
        d.couleursAnciennes = next(anciennes) and anciennes or nil
        d.versionCouleurs = 1
    end
    if type(d.couleursAnciennes) ~= "table" then d.couleursAnciennes = nil end
    -- (LOBBY v5) LUCK : d.luck = { perm, temp, fin } (nombres valides) ; une luck temporaire finie est effacée
    E.nettoyerLuck(d)
    -- le HOLLYQUILL n'est plus offert : on ne le garde équipé que s'il est possédé (ou en mode testeur)
"""))

# 5. état publié : luck, VIP, couleurs gardées
BLOCS.append(("""
        adm = ctx.estAdmin(joueur) or nil, -- admin : peut entrer dans le classé avant son ouverture (tests)
    }
""", """
        adm = ctx.estAdmin(joueur) or nil, -- admin : peut entrer dans le classé avant son ouverture (tests)
        -- (2026-12-13, LOBBY v5) luck { m, perm, temp, fin, bloque }, VIP, couleurs gardées d'avant la v5 (liste d'ids)
        -- (format : docs/lobby_v5/economie/API.md)
        luck = E.luckPubliee(joueur, d), vip = E.estVIP(joueur) or nil,
        ca = d.couleursAnciennes and liste(d.couleursAnciennes) or nil,
    }
"""))

# 6. cotes avec la luck du joueur
BLOCS.append(("""
function E.cotes(joueur, caisseId)
    local d = donnees(joueur)
    local res = {}
    for _, e in ipairs(C.chances(caisseId, E.indispo(joueur, d))) do
        table.insert(res, { id = e.id, rarete = e.rarete, pct = e.pct, possede = d and E.possede(d, e.id) or false, lot = e.lot })
    end
    return res
end
""", """
function E.cotes(joueur, caisseId)
    local d = donnees(joueur)
    local res = {}
    -- (2026-12-13, LOBBY v5) chances AVEC la luck du joueur (règle Roblox : les chances affichées sont celles qui
    -- s'appliquent quand elle est active) ; base = le % sans luck (seulement si une luck est active : « 0.71% -> 1.43% »)
    local luck = d and E.luckDe(joueur, d) or 1
    local indispo = E.indispo(joueur, d)
    local sans = {}
    if luck > 1 then
        for _, e in ipairs(C.chances(caisseId, indispo)) do sans[e.id] = e.pct end
    end
    for _, e in ipairs(C.chances(caisseId, indispo, luck)) do
        table.insert(res, { id = e.id, rarete = e.rarete, pct = e.pct, possede = d and E.possede(d, e.id) or false, lot = e.lot,
            base = sans[e.id] })
    end
    return res
end
"""))

# 7. tirage avec la luck
BLOCS.append(("""
    local base = E.indispo(joueur, d)
""", """
    local base = E.indispo(joueur, d)
    local luck = E.luckDe(joueur, d) -- (2026-12-13, LOBBY v5) la luck du joueur, pour TOUTES les ouvertures
"""))
BLOCS.append(("""
    local liste = C.chances(caisseId, function(id) return base(id) or (exclure and exclure[id]) end)
""", """
    local liste = C.chances(caisseId, function(id) return base(id) or (exclure and exclure[id]) end, luck)
"""))

# 8. le résultat d'une ouverture dit la luck appliquée
BLOCS.append(("""
        res = { caisse = caisseId, id = id, rarete = o.rarete, doublon = ligne.doublon, pieces = ligne.pieces, numero = numero }
    end
""", """
        res = { caisse = caisseId, id = id, rarete = o.rarete, doublon = ligne.doublon, pieces = ligne.pieces, numero = numero }
    end
    -- (2026-12-13, LOBBY v5) luck appliquée à ce tirage (l'écran peut afficher « 2X LUCK »)
    local luckTirage = E.luckDe(joueur, d)
    if luckTirage > 1 then res.luck = luckTirage end
"""))

# 9. section LUCK + VIP (avant la CONNEXION)
BLOCS.append(("""
""" + TIRETS + """
-- CONNEXION (10 jours)
""", """
""" + TIRETS + """
-- (2026-12-13, LOBBY v5) LUCK DES CAISSES (LobbyCommun.LUCK ; format : docs/lobby_v5/economie/API.md)
-- d.luck = { perm = x permanent | nil, temp = x temporaire | nil, fin = heure unix de fin du temporaire | nil }.
-- La plus forte s'applique (pas d'empilement) ; jamais dans un pays où les objets aléatoires payants sont interdits.
""" + TIRETS + """
-- remet d.luck en ordre (nombres valides, plafonnés) ; une luck temporaire finie est effacée. Renvoie true si une
-- temporaire vient d'être effacée.
function E.nettoyerLuck(d)
    if type(d.luck) ~= "table" then d.luck = {} end
    local L = d.luck
    local perm, temp, fin = tonumber(L.perm), tonumber(L.temp), tonumber(L.fin)
    L.perm = (perm and perm > 1) and math.min(perm, C.LUCK.MAX) or nil
    if temp and temp > 1 and fin and fin > os.time() then
        L.temp, L.fin = math.min(temp, C.LUCK.MAX), math.floor(fin)
        return false
    end
    local finie = L.temp ~= nil or L.fin ~= nil
    L.temp, L.fin = nil, nil
    return finie
end
-- luck appliquée aux caisses de ce joueur (1 = aucune)
function E.luckDe(joueur, d)
    if not d or E.restreint[joueur] then return 1 end
    return C.luckActive(d.luck, os.time())
end
-- ce que voit le client (attribut Lobby) : { m, perm, temp, fin, bloque }
function E.luckPubliee(joueur, d)
    local L = type(d.luck) == "table" and d.luck or {}
    local temp, fin = tonumber(L.temp), tonumber(L.fin)
    local enCours = temp ~= nil and fin ~= nil and fin > os.time()
    local aUne = tonumber(L.perm) ~= nil or enCours
    return {
        m = E.luckDe(joueur, d), perm = tonumber(L.perm),
        temp = enCours and temp or nil, fin = enCours and fin or nil,
        -- pays restreint (PolicyService a répondu) : sa luck ne s'applique pas (chances de base affichées et tirées)
        bloque = (aUne and E.restreint[joueur] == true and E.politiqueVue[joueur] == true) or nil,
    }
end
local function prevenirLuck(joueur, d, raison)
    local L = E.luckPubliee(joueur, d)
    evt(joueur, { t = "luck", raison = raison, m = L.m, perm = L.perm, temp = L.temp, fin = L.fin })
end
-- ACHAT d'un produit « luck » (produit.mult + produit.duree, ou produit.perm) : ajoute ou prolonge, remplit les lignes
-- de l'écran d'achat ({ t = "luck", m, duree, fin } ou { t = "luck", m, perm = true } ; + pièces si une part est rendue)
function E.ajouterLuck(joueur, d, produit, lignes)
    E.nettoyerLuck(d)
    local L = d.luck
    local mult = math.clamp(tonumber(produit.mult) or 1, 1, C.LUCK.MAX)
    local valeur = (tonumber(produit.robux) or 0) * C.ECO.PIECES_PAR_ROBUX
    if produit.perm then
        if (tonumber(L.perm) or 1) >= mult then
            -- déjà une permanente au moins aussi forte (ne devrait pas arriver : le produit est caché) : rendue en pièces
            E.donner(joueur, d, { t = "pieces", n = valeur }, lignes)
        else
            L.perm = mult
            table.insert(lignes, { t = "luck", m = mult, perm = true })
        end
    else
        local maintenant = os.time()
        local duree = math.max(0, math.floor(tonumber(produit.duree) or 0))
        local enCours = L.temp ~= nil -- (nettoyée juste au-dessus : si elle est là, elle court encore)
        local fin = (enCours and L.fin or maintenant) + duree
        -- au plus 30 jours de temps restant (C.LUCK.DUREE_MAX) : ce qui dépasse est rendu en pièces au prorata
        local trop = math.clamp((fin - maintenant) - C.LUCK.DUREE_MAX, 0, duree)
        fin -= trop
        -- deux multiplicateurs différents (pas aujourd'hui : tous les temporaires sont x2) : le plus fort, sur tout le temps
        L.temp = enCours and math.max(L.temp, mult) or mult
        L.fin = fin
        if duree - trop > 0 then table.insert(lignes, { t = "luck", m = L.temp, duree = duree - trop, fin = fin }) end
        if trop > 0 and duree > 0 then
            E.donner(joueur, d, { t = "pieces", n = math.floor(valeur * trop / duree) }, lignes)
        end
    end
    task.defer(prevenirLuck, joueur, d, "achat")
end
-- (admin, tests) donne une luck : duree en secondes = temporaire qui REMPLACE la temporaire en cours (commence
-- maintenant) ; duree = "perm" = permanente (remplace). Textes en français (panneau admin).
function E.donnerLuck(joueur, d, mult, duree)
    if not d then return false, "Données du joueur absentes" end
    mult = tonumber(mult)
    if not mult or mult <= 1 then return false, "La luck doit être plus grande que 1" end
    mult = math.min(mult, C.LUCK.MAX)
    E.nettoyerLuck(d)
    local texte
    if duree == "perm" then
        d.luck.perm = mult
        texte = "luck x" .. mult .. " permanente donnée"
    else
        duree = math.floor(tonumber(duree) or 0)
        if duree <= 0 then return false, "La durée doit être plus grande que 0" end
        duree = math.min(duree, C.LUCK.DUREE_MAX)
        d.luck.temp, d.luck.fin = mult, os.time() + duree
        texte = "luck x" .. mult .. " donnée pour " .. C.formaterDuree(duree)
    end
    ctx.publier(joueur)
    ctx.sauvegarderAsync(joueur)
    prevenirLuck(joueur, d, "admin")
    return true, texte
end
-- (admin, tests) retire la luck : quoi = nil (tout), "perm" ou "temp"
function E.retirerLuck(joueur, d, quoi)
    if not d then return false, "Données du joueur absentes" end
    E.nettoyerLuck(d)
    local L = d.luck
    local avait = (quoi ~= "temp" and L.perm ~= nil) or (quoi ~= "perm" and L.temp ~= nil)
    if not avait then return false, "Aucune luck à retirer" end
    if quoi ~= "temp" then L.perm = nil end
    if quoi ~= "perm" then L.temp, L.fin = nil, nil end
    ctx.publier(joueur)
    ctx.sauvegarderAsync(joueur)
    prevenirLuck(joueur, d, "admin")
    return true, "luck retirée"
end

""" + TIRETS + """
-- (2026-12-13, LOBBY v5) VIP (game pass C.ID_PRODUITS.VIP) : attribut joueur « VIP » (lu par TOUS les clients : titre
-- au-dessus du pseudo au lobby, tag du chat) + vip dans l'attribut Lobby. Purement visuel : rien qui aide à gagner.
""" + TIRETS + """
function E.estVIP(joueur)
    if E.vipTest[joueur] ~= nil then return E.vipTest[joueur] == true end
    return E.vip[joueur] == true
end
function E.majVIP(joueur)
    if not joueur or not joueur.Parent then return end
    joueur:SetAttribute("VIP", E.estVIP(joueur))
    E.publier(joueur)
end
-- (admin, tests) true = VIP forcé, false = non-VIP forcé, nil = le vrai game pass (jamais touché). Texte en français.
function E.basculerVIPTest(joueur, oui)
    if oui ~= nil and type(oui) ~= "boolean" then return false, "?" end
    E.vipTest[joueur] = oui
    E.majVIP(joueur)
    if oui == nil then return true, "VIP : retour au vrai game pass" end
    return true, oui and "VIP de test activé" or "VIP de test coupé"
end
-- possession du game pass à l'arrivée. Studio : attribut ServerStorage « TestVIP » = true (tout le monde VIP), false
-- (personne), ou un UserId (lui seul, ex. -1 = Player1 dans un test à 2 joueurs) ; le créateur possède d'office ses
-- game pass, d'où ce réglage.
local function verifierVIP(joueur)
    local test = STUDIO and game:GetService("ServerStorage"):GetAttribute("TestVIP")
    if STUDIO and test ~= nil then
        E.vip[joueur] = test == true or (tonumber(test) ~= nil and tonumber(test) == joueur.UserId)
        E.majVIP(joueur)
        return
    end
    local id = C.ID_PRODUITS.VIP
    if not id or id == 0 then
        E.majVIP(joueur)
        return
    end
    for essai = 1, 3 do
        local ok, a = pcall(function() return MarketplaceService:UserOwnsGamePassAsync(joueur.UserId, id) end)
        if ok then
            E.vip[joueur] = a == true
            E.majVIP(joueur)
            return
        end
        task.wait(2 * essai)
    end
    E.majVIP(joueur)
end

""" + TIRETS + """
-- CONNEXION (10 jours)
"""))

# 10. reçus : luck et couleurs
BLOCS.append(("""
    elseif produit.type == "pack" then
        d.offres[produit.cle] = true
        for _, r in ipairs(produit.liste) do E.donner(joueur, d, r, lignes) end
    end
    if produit.unique then d.offres[produit.cle] = true end
""", """
    elseif produit.type == "pack" then
        d.offres[produit.cle] = true
        for _, r in ipairs(produit.liste) do E.donner(joueur, d, r, lignes) end
    elseif produit.type == "luck" then
        -- (2026-12-13, LOBBY v5) une luck achetée est un objet aléatoire payant (elle modifie une probabilité) : refusée
        -- dans les pays où c'est interdit (ne devrait pas arriver : le produit y est caché) -> rendue en pièces. Un reçu
        -- qui arrive juste à la connexion attend la réponse de PolicyService (10 s au plus).
        for _ = 1, 20 do
            if E.politiqueVue[joueur] or not joueur.Parent then break end
            task.wait(0.5)
        end
        if E.restreint[joueur] then
            E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
        else
            E.ajouterLuck(joueur, d, produit, lignes)
        end
    elseif produit.type == "couleur" then
        -- (2026-12-13, LOBBY v5) couleur de skin (10 R$, achat direct, tous pays) : livrée même sans la base (on ne vole
        -- jamais un achat ; le menu et le serveur ne lancent l'achat qu'avec la base) ; déjà à lui -> rendue en pièces
        local id = produit.objet
        if C.OBJET[id] and not E.possede(d, id) then
            d.skins[id] = true
            table.insert(lignes, { t = "objet", id = id })
        else
            E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
        end
    end
    -- (LOBBY v5) une couleur n'est pas notée dans d.offres : c'est la possession (d.skins) qui fait foi
    if produit.unique and produit.type ~= "couleur" then d.offres[produit.cle] = true end
"""))

# 11. PolicyService a répondu (ou abandon) : noté
BLOCS.append(("""
            E.restreint[joueur] = info.ArePaidRandomItemsRestricted == true
            E.publier(joueur)
""", """
            E.restreint[joueur] = info.ArePaidRandomItemsRestricted == true
            E.politiqueVue[joueur] = true -- (2026-12-13, LOBBY v5)
            E.publier(joueur)
"""))
BLOCS.append(("""
    -- politique inconnue : on reste prudent (objets aléatoires payants cachés)
    E.restreint[joueur] = true
""", """
    -- politique inconnue : on reste prudent (objets aléatoires payants cachés)
    E.restreint[joueur] = true
    E.politiqueVue[joueur] = true -- (2026-12-13, LOBBY v5)
"""))

# 12. équiper : dire quel skin de base il faut
BLOCS.append(("""
        if not peutEquiperSheriff(joueur, d, id) then return false, "Not owned" end
        d.skin = id
""", """
        local ok, pourquoi = peutEquiperSheriff(joueur, d, id)
        if not ok then
            -- (2026-12-13, LOBBY v5) une couleur sans son skin de base : on dit lequel il faut
            if pourquoi == "base" then
                local b = C.OBJET[C.baseDe(id) or ""]
                return false, "Get " .. (b and b.nom or "the base skin") .. " first"
            end
            return false, "Not owned"
        end
        d.skin = id
"""))

# 13. achat d'une couleur : le serveur vérifie et lance la fenêtre d'achat
BLOCS.append(("""
A.Classe = function(joueur, d, quoi)
""", """
-- (2026-12-13, LOBBY v5) COULEUR DE SKIN (10 Robux) : le serveur vérifie qu'il a le skin de BASE et pas déjà la couleur,
-- puis ouvre lui-même la fenêtre d'achat Roblox (le reçu passe ensuite par ProcessReceipt comme tous les achats).
-- Achat direct, rien d'aléatoire : permis dans tous les pays.
A.AcheterCouleur = function(joueur, d, id)
    local o = type(id) == "string" and C.OBJET[id] or nil
    if not o or not C.estCouleur(id) or not o.produit then return false, "?" end
    if not E.installe(id) then return false, "Not available" end
    local ok, pourquoi = C.peutAcheterCouleur(function(x) return E.possede(d, x) end, id)
    if not ok then
        if pourquoi == "possede" then return false, "Already owned" end
        if pourquoi == "base" then
            local b = C.OBJET[o.base]
            return false, "Get " .. (b and b.nom or "the base skin") .. " first"
        end
        return false, "?"
    end
    local pid = C.ID_PRODUITS[o.produit]
    if not pid or pid == 0 then return false, "Coming soon" end
    local okP = pcall(function() MarketplaceService:PromptProductPurchase(joueur, pid) end)
    if not okP then return false, "Connection problem" end
    return true, "Prompt"
end
A.Classe = function(joueur, d, quoi)
"""))

# 14. outils de test (Studio) : luck et VIP
BLOCS.append(("""
    elseif quoi == "ouvertureClasse" then
""", """
    elseif quoi == "luck" then
        -- (2026-12-13, LOBBY v5) valeur = "2|60" (x2 pendant 60 s), "1.5|perm" (permanente) ou autre chose (tout retirer)
        local m, du = string.match(tostring(valeur), "^([%d%.]+)|(%w+)$")
        if m then
            local okL, msg = E.donnerLuck(joueur, d, tonumber(m), du == "perm" and "perm" or tonumber(du))
            if not okL then return false, msg end
        else
            E.retirerLuck(joueur, d)
        end
    elseif quoi == "vip" then
        -- (2026-12-13, LOBBY v5) VIP de test : valeur = true / false / nil (nil = le vrai game pass)
        E.basculerVIPTest(joueur, valeur)
    elseif quoi == "ouvertureClasse" then
"""))

# 15. départ d'un joueur : on oublie ses tables
BLOCS.append(("""
        E.x2[j] = nil
        E.match[j] = nil
""", """
        E.x2[j] = nil
        E.match[j] = nil
        E.vip[j], E.vipTest[j], E.politiqueVue[j] = nil, nil, nil -- (2026-12-13, LOBBY v5)
"""))

# 16. game pass VIP acheté
BLOCS.append(("""
        if achete and id == C.ID_PRODUITS.X2_COINS then
            E.x2[joueur] = true
            E.publier(joueur)
        end
""", """
        if achete and id == C.ID_PRODUITS.X2_COINS then
            E.x2[joueur] = true
            E.publier(joueur)
        end
        -- (2026-12-13, LOBBY v5) game pass VIP acheté : titre et tag tout de suite, écran THANK YOU
        if achete and C.ID_PRODUITS.VIP ~= 0 and id == C.ID_PRODUITS.VIP then
            E.vip[joueur] = true
            E.majVIP(joueur)
            evt(joueur, { t = "achat", cle = "VIP", lignes = { { t = "vip" } } })
        end
"""))

# 17. fin des lucks temporaires + contrôle des caisses avec la luck MAX
BLOCS.append(("""
    -- fin de l'événement de Noël : le global change tout seul à l'heure dite
""", """
    -- (2026-12-13, LOBBY v5) fin des lucks temporaires : republiée dans la seconde (chances affichées = chances tirées)
    task.spawn(function()
        while true do
            task.wait(1)
            local maintenant = os.time()
            for _, j in ipairs(Players:GetPlayers()) do
                local dj = ctx.donnees[j]
                local L = dj and dj.luck
                if type(L) == "table" and L.fin ~= nil and (tonumber(L.fin) or 0) <= maintenant then
                    E.nettoyerLuck(dj)
                    ctx.publier(j)
                    prevenirLuck(j, dj, "fin")
                    ctx.sauvegarderAsync(j)
                end
            end
        end
    end)
    -- (LOBBY v5) contrôle au démarrage : avec la luck MAX, chaque caisse fait 100 %, aucune part négative, et les
    -- raretés LEGENDARY et plus sont bien multipliées (sinon : une caisse a été changée sans revoir C.LUCK.MAX)
    for _, c in ipairs(C.CAISSES) do
        local avant, apres, somme, negatif = 0, 0, 0, false
        for _, r in ipairs(C.chancesParRarete(c.id, nil, 1)) do
            if C.RARETE[r.rarete].rang >= C.LUCK.RANG_MIN then avant += r.pct end
        end
        for _, r in ipairs(C.chancesParRarete(c.id, nil, C.LUCK.MAX)) do
            somme += r.pct
            if r.pct < 0 then negatif = true end
            if C.RARETE[r.rarete].rang >= C.LUCK.RANG_MIN then apres += r.pct end
        end
        if negatif or math.abs(somme - 100) > 0.001 or math.abs(apres - avant * C.LUCK.MAX) > 0.001 then
            warn("[LOBBY] luck x" .. C.LUCK.MAX .. " : chances à revoir pour la caisse " .. c.id .. " (docs/lobby/ECONOMIE.md, v5)")
        end
    end
    -- fin de l'événement de Noël : le global change tout seul à l'heure dite
"""))

# 18. à l'arrivée : VIP
BLOCS.append(("""
    task.spawn(verifierX2, joueur)
end
""", """
    task.spawn(verifierX2, joueur)
    task.spawn(verifierVIP, joueur) -- (2026-12-13, LOBBY v5) game pass VIP
end
"""))
