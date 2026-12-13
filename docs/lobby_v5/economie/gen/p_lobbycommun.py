# Patch de ReplicatedStorage/LobbyCommun.lua (agent ÉCONOMIE, LOBBY v5). Indentation Lua : 4 espaces = 1 tabulation
# (convertie par gen_patchs.py). Chaque bloc = (old, new).
BLOCS = []

# 1. pièces rendues par Robux (achats Robux en trop / refusés)
BLOCS.append(("""
    -- game pass 2X COINS : multiplie les pièces gagnées EN JOUANT (pas celles du passe, des récompenses ou des doublons)
    MULT_X2 = 2,
}
""", """
    -- game pass 2X COINS : multiplie les pièces gagnées EN JOUANT (pas celles du passe, des récompenses ou des doublons)
    MULT_X2 = 2,
    -- (2026-12-13, LOBBY v5) un achat Robux qui ne peut pas être livré (luck dans un pays restreint, couleur déjà à lui,
    -- temps de luck au-delà de 30 jours) est rendu en pièces : PIECES_PAR_ROBUX pièces par Robux (les packs : 16 à 20)
    PIECES_PAR_ROBUX = 15,
}
"""))

# 2. la source « couleur » dans la doc des objets
BLOCS.append(("""
-- source : d'où il vient (affiché dans l'inventaire) : "depart", "passe", "caisse", "noel", "offre".
""", """
-- source : d'où il vient (affiché dans l'inventaire) : "depart", "passe", "caisse", "noel", "offre", "couleur".
-- (2026-12-13, LOBBY v5) COULEUR d'un skin (« variante », ex. RGX Crimson, couleur du RGX Cyber) : source = "couleur",
--   base = id du skin de base, produit = clé de son produit Robux à 10 R$ (C.PRODUITS, type "couleur"), même rareté
--   que sa base, teinte = couleur de sa pastille. Ne s'obtient QUE par ce produit (ni caisse, ni passe, ni offre, ni
--   skin shop ; l'admin peut en donner) ; il faut la BASE pour l'acheter et pour l'équiper. Aides : C.estCouleur,
--   C.baseDe, C.couleursDe, C.gammeDe, C.peutAcheterCouleur. Ajouter une couleur : docs/lobby/ECONOMIE.md (v5).
--   teinte (sur une base qui a des couleurs aussi) = pastille ; compteur = clé de ses kills à vie (C.familleKills).
"""))

# 3. les 4 couleurs du RGX deviennent des couleurs (plus des skins de caisse)
BLOCS.append(("""
    -- skins des caisses : Gaia, le RGX (RGX Cyber) et ses 4 couleurs, le Water Gun
    { id = "Gaia",        type = "sheriff", nom = "Gaia",        rarete = "LEGENDARY", source = "caisse" },
    { id = "RGX_Green",   type = "sheriff", nom = "RGX Cyber",   rarete = "MYTHIC", source = "caisse" },
    { id = "RGX_Crimson", type = "sheriff", nom = "RGX Crimson", rarete = "MYTHIC", source = "caisse" },
    { id = "RGX_Cobalt",  type = "sheriff", nom = "RGX Cobalt",  rarete = "MYTHIC", source = "caisse" },
    { id = "RGX_Gold",    type = "sheriff", nom = "RGX Gold",    rarete = "MYTHIC", source = "caisse" },
    { id = "RGX_Violet",  type = "sheriff", nom = "RGX Violet",  rarete = "MYTHIC", source = "caisse" },
""", """
    -- skins des caisses : Gaia, le RGX (RGX Cyber), le Water Gun
    { id = "Gaia",        type = "sheriff", nom = "Gaia",        rarete = "LEGENDARY", source = "caisse" },
    -- compteur = "RGX" : clé historique de ses kills à vie (ses couleurs comptent avec lui ; C.familleKills)
    { id = "RGX_Green",   type = "sheriff", nom = "RGX Cyber",   rarete = "MYTHIC", source = "caisse", teinte = c3(43, 255, 110), compteur = "RGX" },
    -- (2026-12-13, LOBBY v5) les 4 COULEURS du RGX Cyber : 10 Robux chacune, il faut le RGX Cyber (plus dans les caisses)
    { id = "RGX_Crimson", type = "sheriff", nom = "RGX Crimson", rarete = "MYTHIC", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Crimson", teinte = c3(255, 36, 66) },
    { id = "RGX_Cobalt",  type = "sheriff", nom = "RGX Cobalt",  rarete = "MYTHIC", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Cobalt",  teinte = c3(30, 144, 255) },
    { id = "RGX_Gold",    type = "sheriff", nom = "RGX Gold",    rarete = "MYTHIC", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Gold",    teinte = c3(255, 208, 38) },
    { id = "RGX_Violet",  type = "sheriff", nom = "RGX Violet",  rarete = "MYTHIC", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Violet",  teinte = c3(184, 51, 255) },
"""))

# 4. index des couleurs + aides (après l'index C.OBJET)
BLOCS.append(("""
C.OBJET = {}
for i, o in ipairs(C.OBJETS) do
    o.ordre = i
    C.OBJET[o.id] = o
end
""", """
C.OBJET = {}
for i, o in ipairs(C.OBJETS) do
    o.ordre = i
    C.OBJET[o.id] = o
end
-- (2026-12-13, LOBBY v5) COULEURS DE SKIN : [id de base] = { ids de ses couleurs, dans l'ordre de C.OBJETS }
C.COULEURS = {}
for _, o in ipairs(C.OBJETS) do
    if o.base then
        C.COULEURS[o.base] = C.COULEURS[o.base] or {}
        table.insert(C.COULEURS[o.base], o.id)
    end
end
-- est-ce une couleur d'un skin ?
function C.estCouleur(id)
    local o = id ~= nil and C.OBJET[id] or nil
    return o ~= nil and o.base ~= nil
end
-- id du skin de base d'une couleur (nil si ce n'est pas une couleur)
function C.baseDe(id)
    local o = id ~= nil and C.OBJET[id] or nil
    return o and o.base or nil
end
-- couleurs d'un skin de base, dans l'ordre (sans la base ; {} s'il n'en a pas). Copie : on peut la modifier.
function C.couleursDe(baseId)
    return table.clone(C.COULEURS[baseId] or {})
end
-- la gamme d'un skin (pour ses pastilles) : { base, couleur 1, couleur 2... } depuis la base OU une de ses couleurs ;
-- { id } pour un skin sans couleur
function C.gammeDe(id)
    local base = C.baseDe(id) or id
    local t = { base }
    for _, c in ipairs(C.COULEURS[base] or {}) do table.insert(t, c) end
    return t
end
-- peut-il ACHETER cette couleur ? possede(id) -> bool (possession réelle, pas le mode testeur). Vrai seulement si
-- c'est une couleur avec un produit, qu'il a la base et pas déjà la couleur. 2e valeur si faux : "inconnu",
-- "possede" (déjà à lui) ou "base" (il lui manque le skin de base)
function C.peutAcheterCouleur(possede, id)
    local o = id ~= nil and C.OBJET[id] or nil
    if not o or not o.base or not o.produit or not C.PRODUIT[o.produit] then return false, "inconnu" end
    if possede(id) then return false, "possede" end
    if not possede(o.base) then return false, "base" end
    return true
end
-- clé du compteur de KILLS À VIE d'un skin (attribut KillsArmes) : une couleur compte avec son skin de base ; un skin
-- peut garder une clé historique (compteur, ex. "RGX" pour le RGX Cyber et ses couleurs). Avant : préfixe "RGX_" codé
-- en dur (ArenaServer.familleSkin, AnimsSkins.familleSkin) ; même résultat pour tous les skins d'aujourd'hui.
function C.familleKills(id)
    if id == nil then return nil end
    id = tostring(id)
    local base = C.baseDe(id) or id
    local o = C.OBJET[base]
    return (o and o.compteur) or base
end
"""))

# 5. la luck : réglages + aides, juste avant C.chances
BLOCS.append(("""
-- CHANCES d'une caisse pour un joueur. indispo(id) -> true si le SKIN ne peut pas sortir (pas installé, épuisé, unique
""", """
-- (2026-12-13, LOBBY v5) LA LUCK (chance des caisses) : achetée en Robux (produits LUCK_*) ou donnée par l'admin.
-- Données du joueur : d.luck = { perm = x permanent | nil, temp = x temporaire | nil, fin = heure unix de fin du
-- temporaire | nil }. Luck active = la PLUS FORTE des deux (le temporaire seulement s'il court encore) ; jamais
-- d'empilement ; plafond MAX. Effet (C.chances) : la part de chaque rareté de rang >= RANG_MIN (LEGENDARY, MYTHIC,
-- LIMITED, SEASON 1) est multipliée par la luck ; la rareté la PLUS COMMUNE de la caisse paie la différence (puis la
-- suivante si elle ne suffit pas : jamais de part négative) ; total 100 %. MAX = 2 vérifié sur TOUTES les caisses (la
-- plus petite part restante : 9,2 %, 300 COINS de la CHRISTMAS CRATE X2 ; si seule la plus commune payait, le plafond
-- serait 2,45). Le serveur revérifie toutes les caisses au démarrage (Economie). Règle Roblox : une luck achetée est un
-- objet aléatoire payant (« modifie une probabilité ») : effet expliqué en chiffres avant l'achat, chances affichées =
-- chances appliquées pendant qu'elle est active, cachée et refusée dans les pays restreints. Calculs : ECONOMIE.md (v5).
C.LUCK = {
    MAX = 2,                 -- aucune luck au-dessus (achats ou admin)
    RANG_MIN = 5,            -- rang de C.RARETES à partir duquel la luck multiplie : LEGENDARY et au-dessus
    DUREE_MAX = 30 * 86400,  -- temps restant maximal d'une luck temporaire (les achats s'ajoutent jusque-là)
}
-- luck active (1 = aucune). luck = d.luck (serveur) OU la table publiée dans l'attribut Lobby (mêmes champs perm, temp,
-- fin) ; maintenant = os.time() côté serveur, workspace:GetServerTimeNow() côté client
function C.luckActive(luck, maintenant)
    if type(luck) ~= "table" then return 1 end
    local m = tonumber(luck.perm) or 1
    local t, fin = tonumber(luck.temp), tonumber(luck.fin)
    if t and fin and fin > (maintenant or os.time()) then m = math.max(m, t) end
    return math.clamp(m, 1, C.LUCK.MAX)
end
-- « 2X LUCK », « 1.5X LUCK »
function C.texteLuck(m)
    m = tonumber(m) or 1
    if math.abs(m - math.floor(m + 0.5)) < 0.001 then return string.format("%dX LUCK", math.floor(m + 0.5)) end
    return string.format("%.1fX LUCK", m)
end
-- durée restante « 71:59:12 » (heures:minutes:secondes : aucune lettre, rien à traduire)
function C.formaterDuree(s)
    s = math.max(0, math.floor(tonumber(s) or 0))
    return string.format("%d:%02d:%02d", math.floor(s / 3600), math.floor((s % 3600) / 60), s % 60)
end

-- CHANCES d'une caisse pour un joueur. indispo(id) -> true si le SKIN ne peut pas sortir (pas installé, épuisé, unique
"""))

# 6. C.chances : 3e paramètre luck
BLOCS.append(("""
function C.chances(caisseId, indispo)
""", """
-- (2026-12-13, LOBBY v5) luck = la luck du joueur (C.luckActive ; nil ou 1 = aucune) : voir C.LUCK plus haut.
function C.chances(caisseId, indispo, luck)
"""))

BLOCS.append(("""
    for rar, ids in pairs(parRarete) do
        local pct = (caisse.chances[rar] or 0) * 100 / total
        for _, id in ipairs(ids) do
            table.insert(res, { id = id, rarete = rar, pct = pct / #ids, lot = C.LOT[id] ~= nil or nil })
        end
    end
""", """
    -- part de chaque rareté présente (total 100)
    local part = {}
    for rar in pairs(parRarete) do part[rar] = (caisse.chances[rar] or 0) * 100 / total end
    -- (2026-12-13, LOBBY v5) LUCK : raretés de rang >= C.LUCK.RANG_MIN multipliées ; la plus commune paie la différence
    -- (puis la suivante si elle ne suffit pas) ; en tout dernier recours (jamais avec C.LUCK.MAX), on renormalise
    luck = math.clamp(tonumber(luck) or 1, 1, C.LUCK.MAX)
    if luck > 1 then
        local enPlus, autres = 0, {}
        for rar, p in pairs(part) do
            if C.RARETE[rar].rang >= C.LUCK.RANG_MIN then
                part[rar] = p * luck
                enPlus += p * (luck - 1)
            elseif p > 0 then
                table.insert(autres, rar)
            end
        end
        table.sort(autres, function(a, b) return C.RARETE[a].rang < C.RARETE[b].rang end)
        for _, rar in ipairs(autres) do
            if enPlus <= 0 then break end
            local pris = math.min(enPlus, part[rar])
            part[rar] -= pris
            enPlus -= pris
        end
        if enPlus > 1e-9 then
            local s = 0
            for _, p in pairs(part) do s += p end
            for rar, p in pairs(part) do part[rar] = p * 100 / s end
        end
    end
    for rar, ids in pairs(parRarete) do
        for _, id in ipairs(ids) do
            table.insert(res, { id = id, rarete = rar, pct = part[rar] / #ids, lot = C.LOT[id] ~= nil or nil })
        end
    end
"""))

# 7. chances par rareté (fiche DETAILS de la boutique : sans / avec luck)
BLOCS.append(("""
-- affichage d'un pourcentage (0,52 % ; 4,6 % ; 12 %)
""", """
-- (2026-12-13, LOBBY v5) chances PAR RARETÉ d'une caisse : { { rarete, pct, n (nombre d'entrées) }, ... } de la plus
-- rare à la plus commune (ex. fiche « DETAILS » de la luck : sans / avec)
function C.chancesParRarete(caisseId, indispo, luck)
    local par, liste = {}, {}
    for _, e in ipairs(C.chances(caisseId, indispo, luck)) do
        local r = par[e.rarete]
        if not r then
            r = { rarete = e.rarete, pct = 0, n = 0 }
            par[e.rarete] = r
            table.insert(liste, r)
        end
        r.pct += e.pct
        r.n += 1
    end
    return liste
end

-- affichage d'un pourcentage (0,52 % ; 4,6 % ; 12 %)
"""))

# 8. doc des types de produits
BLOCS.append(("""
-- type : "pieces" (n), "premium", "premiumPlus" (+ paliers), "paliers" (n), "caisse" (id), "pack" (lot), "gamepass".
""", """
-- type : "pieces" (n), "premium", "premiumPlus" (+ paliers), "paliers" (n), "caisse" (id), "pack" (lot), "gamepass",
-- (2026-12-13, LOBBY v5) "luck" (mult + duree en secondes, ou perm = true ; aleatoire : règles Roblox), "couleur"
-- (objet = id de la couleur ; 10 R$, jamais aléatoire, il faut le skin de base). description = texte anglais de la
-- page d'achat Roblox (créée par Open Cloud : docs/lobby_v5/economie/PRODUITS.md).
"""))

# 9. nouveaux produits
BLOCS.append(("""
    { cle = "X2_COINS", nom = "2X Coins", type = "gamepass", robux = 299 },
}
""", """
    { cle = "X2_COINS", nom = "2X Coins", type = "gamepass", robux = 299 },
    -- (2026-12-13, LOBBY v5) LUCK des caisses (C.LUCK). Temporaires x2 (temps réel, s'ajoutent jusqu'à 30 jours) et une
    -- permanente x1,5 (une fois : cachée quand on l'a). Pas d'empilement : la plus forte s'applique.
    { cle = "LUCK_3H", nom = "2X Luck - 3 Hours", type = "luck", mult = 2, duree = 3 * 3600, robux = 25, aleatoire = true,
        description = "2X LUCK for 3 hours: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled (the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left (30 days max)." },
    { cle = "LUCK_1D", nom = "2X Luck - 1 Day", type = "luck", mult = 2, duree = 86400, robux = 49, aleatoire = true,
        description = "2X LUCK for 24 hours: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled (the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left (30 days max)." },
    { cle = "LUCK_3D", nom = "2X Luck - 3 Days", type = "luck", mult = 2, duree = 3 * 86400, robux = 99, aleatoire = true,
        description = "2X LUCK for 3 days: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled (the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left (30 days max)." },
    { cle = "LUCK_PERM", nom = "1.5X Luck - Forever", type = "luck", mult = 1.5, perm = true, robux = 299, aleatoire = true,
        description = "1.5X LUCK forever: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is multiplied by 1.5 (the most common prize of the crate gets less). The game shows the new odds. Lucks do not add up: while a 2X LUCK is running, the 2X is used." },
    -- (2026-12-13, LOBBY v5) VIP : game pass, purement visuel (titre au-dessus du pseudo au lobby, tag dans le chat)
    { cle = "VIP", nom = "VIP", type = "gamepass", robux = 199,
        description = "A shiny VIP title above your name in the lobby, seen by everyone, and a VIP tag in the chat. Just for style: it gives no advantage in matches." },
    -- (2026-12-13, LOBBY v5) COULEURS DE SKIN : 10 R$ chacune, il faut le skin de base (C.OBJETS : base, produit)
    { cle = "COULEUR_RGX_Crimson", nom = "RGX Crimson", type = "couleur", objet = "RGX_Crimson", robux = 10, unique = true,
        description = "The Crimson color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
    { cle = "COULEUR_RGX_Cobalt", nom = "RGX Cobalt", type = "couleur", objet = "RGX_Cobalt", robux = 10, unique = true,
        description = "The Cobalt color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
    { cle = "COULEUR_RGX_Gold", nom = "RGX Gold", type = "couleur", objet = "RGX_Gold", robux = 10, unique = true,
        description = "The Gold color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
    { cle = "COULEUR_RGX_Violet", nom = "RGX Violet", type = "couleur", objet = "RGX_Violet", robux = 10, unique = true,
        description = "The Violet color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
}
"""))

# 10. IDs (0 = pas encore créé : le pilote les crée par Open Cloud et les remplit)
BLOCS.append(("""
    X2_COINS = 2118320332, -- game pass
}
""", """
    X2_COINS = 2118320332, -- game pass
    -- (2026-12-13, LOBBY v5) créés par le pilote (Open Cloud) d'après docs/lobby_v5/economie/PRODUITS.md ; VIP = game pass
    LUCK_3H = 0, LUCK_1D = 0, LUCK_3D = 0, LUCK_PERM = 0,
    VIP = 0, -- game pass
    COULEUR_RGX_Crimson = 0, COULEUR_RGX_Cobalt = 0, COULEUR_RGX_Gold = 0, COULEUR_RGX_Violet = 0,
}
"""))

# 11. un reçu (developer product) ne peut jamais être pris pour un game pass (numéros dans deux espaces différents)
BLOCS.append(("""
function C.produitParId(idRoblox)
    for cle, id in pairs(C.ID_PRODUITS) do
        if id ~= 0 and id == idRoblox then return C.PRODUIT[cle] end
""", """
function C.produitParId(idRoblox)
    for cle, id in pairs(C.ID_PRODUITS) do
        -- (2026-12-13, LOBBY v5) les ID de game pass (2X COINS, VIP) ne sont jamais des reçus de produits
        if id ~= 0 and id == idRoblox and C.PRODUIT[cle] and C.PRODUIT[cle].type ~= "gamepass" then return C.PRODUIT[cle] end
"""))

# 12. texte court d'une récompense : luck et VIP (écran THANK YOU)
BLOCS.append(("""
    if r.t == "lot" then
        local morceaux = {}
""", """
    -- (2026-12-13, LOBBY v5) lignes des achats de luck ({ t = "luck", m }) et du VIP ({ t = "vip" })
    if r.t == "luck" then return C.texteLuck(r.m) end
    if r.t == "vip" then return "VIP" end
    if r.t == "lot" then
        local morceaux = {}
"""))
