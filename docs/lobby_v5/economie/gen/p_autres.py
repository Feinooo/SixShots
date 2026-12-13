# Patchs de ArenaServer, Etat, ClientChatBots, ClientLobby (chargeur), AnimsSkins (agent ÉCONOMIE, LOBBY v5).
# 4 espaces = 1 tabulation.

ARENA = []
# kills à vie : règle générique (une couleur compte avec sa base) ; AUCUNE variable locale ajoutée au niveau du script
ARENA.append(("""
local function familleSkin(id)
    id = tostring(id or CONFIG.SKIN_DEPART)
    return (string.sub(id, 1, 4) == "RGX_") and "RGX" or id
end
""", """
-- (2026-12-13, LOBBY v5) règle générique de LobbyCommun (familleKills) : une COULEUR de skin compte avec son skin de
-- base, le RGX garde sa clé « RGX » ; même résultat qu'avant pour tous les skins d'aujourd'hui (plus de « RGX_ » en dur)
local function familleSkin(id)
    return LOBBY.C.familleKills(tostring(id or CONFIG.SKIN_DEPART))
end
"""))
# les bots n'ont jamais une couleur de skin
ARENA.append(("""
        if s.profil == "Basique" and not s.camo then table.insert(basiques, s.id) end
""", """
        -- (2026-12-13, LOBBY v5) ni une couleur de skin (une future couleur d'un skin de base garderait son profil « Basique »)
        if s.profil == "Basique" and not s.camo and not LOBBY.C.estCouleur(s.id) then table.insert(basiques, s.id) end
"""))

ETAT = []
ETAT.append(("""
-- peut-il l'équiper ? (possédé, ou mode testeur / admin « tout débloqué »)
function Et.equipable(id)
    return Et.possede(id) or Et.etat.tout == true
end
""", """
-- peut-il l'équiper ? (possédé, ou mode testeur / admin « tout débloqué »)
-- (2026-12-13, LOBBY v5) une COULEUR de skin exige aussi son skin de base (sauf couleur gardée d'avant la v5 : Lobby.ca)
function Et.equipable(id)
    if Et.etat.tout == true then return true end
    if not Et.possede(id) then return false end
    local base = C.baseDe and C.baseDe(id) or nil
    if base and not Et.possede(base) and not table.find(type(Et.etat.ca) == "table" and Et.etat.ca or {}, id) then return false end
    return true
end
"""))
ETAT.append(("""
function Et.noelActif() return type(Et.global.noel) == "table" and Et.global.noel.actif == true end
""", """
function Et.noelActif() return type(Et.global.noel) == "table" and Et.global.noel.actif == true end

---------------------------------------------------------------------------
-- (2026-12-13, LOBBY v5) LUCK, VIP, COULEURS DE SKIN (format : docs/lobby_v5/economie/API.md)
---------------------------------------------------------------------------
-- la luck publiée par le serveur : { m, perm, temp, fin, bloque } (m = 1 si aucune ; jamais nil)
function Et.luck()
    local l = type(Et.etat.luck) == "table" and Et.etat.luck or {}
    return { m = tonumber(l.m) or 1, perm = tonumber(l.perm), temp = tonumber(l.temp), fin = tonumber(l.fin), bloque = l.bloque == true }
end
-- luck active MAINTENANT (heure du serveur) : passe à la suivante pile à la fin du minuteur, sans attendre le serveur
function Et.luckActive()
    local l = Et.luck()
    if l.bloque then return 1 end
    return C.luckActive(l, workspace:GetServerTimeNow())
end
-- secondes restantes de la luck temporaire (0 s'il n'y en a pas)
function Et.luckRestante()
    local l = Et.luck()
    if not l.temp or not l.fin then return 0 end
    return math.max(0, l.fin - workspace:GetServerTimeNow())
end
-- VIP : le joueur local / n'importe quel joueur (attribut « VIP » posé par le serveur)
function Et.vip() return Et.etat.vip == true end
function Et.estVIP(pl) return pl ~= nil and pl:GetAttribute("VIP") == true end
-- ce qui ne peut pas sortir d'une caisse pour lui (même règle que le serveur : pas installé, HOLLYQUILL épuisé ou à lui)
function Et.indispo()
    return function(id)
        if not Et.installe(id) then return true end
        local o = C.OBJET[id]
        if o and o.limite then
            local n = Et.global.noel
            if type(n) == "table" and (tonumber(n.restants) or 1) <= 0 then return true end
            if Et.possede(id) then return true end
        end
        return false
    end
end
-- chances d'une caisse calculées ici (fiche « DETAILS » de la luck : sans / avec) ; luck par défaut = la sienne.
-- Les chances du menu des caisses restent celles du serveur (action « Cotes »).
function Et.chances(caisseId, luck)
    return C.chances(caisseId, Et.indispo(), luck or Et.luckActive())
end
-- état d'une couleur de skin : "equipable", "sansBase" (à lui sans la base : cadeau de l'admin), "achetable",
-- "base" (il lui faut d'abord le skin de base), "indispo" (pas installée, pas de produit)
function Et.etatCouleur(id)
    local o = C.OBJET[id]
    if not o or not o.base or not o.produit or not C.PRODUIT[o.produit] or not Et.installe(id) then return "indispo" end
    if Et.possede(id) then return Et.equipable(id) and "equipable" or "sansBase" end
    return Et.possede(o.base) and "achetable" or "base"
end
function Et.peutAcheterCouleur(id)
    return C.peutAcheterCouleur(Et.possede, id)
end
"""))
ETAT.append(("""
    if p.type == "gamepass" and Et.etat.x2 then return false end
""", """
    -- (2026-12-13, LOBBY v5) chaque game pass n'est caché que s'il l'a déjà (avant : avoir 2X COINS cachait TOUS les game pass)
    if p.type == "gamepass" and ((p.cle == "X2_COINS" and Et.etat.x2) or (p.cle == "VIP" and Et.etat.vip)) then return false end
    -- (LOBBY v5) luck permanente : cachée s'il en a déjà une au moins aussi forte
    if p.type == "luck" and p.perm and (Et.luck().perm or 1) >= (tonumber(p.mult) or 1) then return false end
    -- (LOBBY v5) couleur : proposée tant qu'elle est installée et pas à lui (même sans la base : le menu dit alors
    -- « GET <BASE> FIRST »)
    if p.type == "couleur" and (not Et.installe(p.objet) or Et.possede(p.objet)) then return false end
"""))
ETAT.append(("""
    if not Et.produitVisible(cle) then return false, "Not available" end
""", """
    if not Et.produitVisible(cle) then return false, "Not available" end
    -- (2026-12-13, LOBBY v5) couleur de skin : le SERVEUR vérifie la base et ouvre lui-même la fenêtre d'achat
    if p.type == "couleur" then
        return Et.action("AcheterCouleur", p.objet)
    end
    -- (LOBBY v5) luck temporaire : pas au-delà de 30 jours de temps restant
    if p.type == "luck" and not p.perm and Et.luckRestante() + (tonumber(p.duree) or 0) > C.LUCK.DUREE_MAX then
        return false, "You already have the most luck time (30 days)"
    end
"""))

CHAT = []
CHAT.append(("""
        p.PrefixText = string.format('<font color="#%s">%s:</font>', couleurNom(nom):ToHex(), echapper(nom))
        return p
    end
    return nil
end
""", """
        p.PrefixText = string.format('<font color="#%s">%s:</font>', couleurNom(nom):ToHex(), echapper(nom))
        return p
    end
    -- (2026-12-13, LOBBY v5, agent ÉCONOMIE) TAG VIP : un joueur qui a le game pass VIP (attribut « VIP » posé par le
    -- serveur) a « [VIP] » doré devant son pseudo dans le chat (une seule fonction OnIncomingMessage possible : fusionnée
    -- ici avec celle des bots). Purement visuel.
    local source = message.TextSource
    local auteur = source and Players:GetPlayerByUserId(source.UserId)
    if auteur and auteur:GetAttribute("VIP") == true then
        local p = Instance.new("TextChatMessageProperties")
        p.PrefixText = '<font color="#F2CF7E"><b>[VIP]</b></font> ' .. message.PrefixText
        return p
    end
    return nil
end
"""))

CHARGEUR = []
CHARGEUR.append(("""
    "SonsBoutons", "Admin", "Glisse" }
""", """
    "SonsBoutons", "Admin", "Glisse", "TitreVIP" } -- (2026-12-13, LOBBY v5) TitreVIP : plaque VIP au-dessus des pseudos
"""))

ANIMS = []
ANIMS.append(("""
function M.familleSkin(id)
    id = tostring(id or game:GetService("ReplicatedStorage"):GetAttribute("SkinDepart") or "Service")
    return (string.sub(id, 1, 4) == "RGX_") and "RGX" or id
end
""", """
function M.familleSkin(id)
    id = tostring(id or game:GetService("ReplicatedStorage"):GetAttribute("SkinDepart") or "Service")
    -- (2026-12-13, LOBBY v5) même règle que le serveur : LobbyCommun.familleKills (une couleur de skin compte avec son
    -- skin de base ; le RGX garde « RGX »). Chargé à la 1re demande (champ du module : aucune variable locale de plus).
    if M._lobbyCommun == nil then
        local m = game:GetService("ReplicatedStorage"):FindFirstChild("LobbyCommun")
        local ok, C = pcall(function() return m and require(m) end)
        M._lobbyCommun = (ok and type(C) == "table" and type(C.familleKills) == "function") and C or false
    end
    if M._lobbyCommun then return M._lobbyCommun.familleKills(id) end
    return (string.sub(id, 1, 4) == "RGX_") and "RGX" or id
end
"""))

PATCHS = {
    "ArenaServer.server.lua": ("src/ServerScriptService/ArenaServer.server.lua", ARENA),
    "Etat.lua": ("src/StarterPlayerScripts/ClientLobby/Etat.lua", ETAT),
    "ClientChatBots.client.lua": ("src/StarterPlayerScripts/ClientChatBots.client.lua", CHAT),
    "ClientLobby.client.lua": ("src/StarterPlayerScripts/ClientLobby.client.lua", CHARGEUR),
    "AnimsSkins.lua": ("src/ReplicatedStorage/AnimsSkins.lua", ANIMS),
}
