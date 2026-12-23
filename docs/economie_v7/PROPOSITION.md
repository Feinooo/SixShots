# Économie v7 : proposition à recopier (2026-12-23)

Tous les chiffres sortent de `calculs.py` (`resultats.txt`). Les extraits Luau n'ont **pas** été exécutés (pas de Luau ici) : à tester en Studio.
Liste des endroits à changer : `ENDROITS_EN_DUR.md`. Passe palier par palier : `tableau_passe.md`. Aucun prix en Robux ne change.

## 1. Raretés et caisses (`LobbyCommun.lua`)

**Choix : les parts par rareté ne bougent pas**, les skins se les partagent autrement. Rien ne devient plus généreux.

```lua
{ id = "Mosquito", type = "sheriff", nom = "Mosquito",        rarete = "MYTHIC",    source = "caisse" },
{ id = "WaterGun", type = "sheriff", nom = "Water Gun",       rarete = "LEGENDARY", source = "caisse" },
{ id = "Pirate",   type = "sheriff", nom = "CURSED TREASURE", rarete = "LEGENDARY", source = "caisse" },

local MYTHIQUES = { "Mosquito", "Requiem", "Dawnlotus", "Reckoning" }
local LEGENDAIRES = { "Gaia", "WaterGun", "Pirate" } -- le RGX est à part : sa chance est fixe
-- « chances » et « fixe » : inchangés dans les 4 caisses. Seules les listes changent :
-- Bounty : objets = entrees(MYTHIQUES, "L_CRATE_Vault", "RGX_Green", LEGENDAIRES, EPIQUES, RARES)
-- Vault  : objets = entrees(MYTHIQUES, "RGX_Green", LEGENDAIRES, EPIQUES)
-- Noel   : objets = entrees("Hollyquill", MYTHIQUES, "L_CRATE_Vault", LEGENDAIRES, "L_CRATE_Bounty", EPIQUES)
-- NoelX2 : objets = entrees("Hollyquill", MYTHIQUES, "L_CRATE_Vault", LEGENDAIRES, "L_CRATE_Bounty", EPIQUES, RARES)
```

Chance de chaque entrée, en % (luck x2 entre parenthèses) :

| Caisse | HOLLYQUILL | Chaque MYTHIC (dont Mosquito) | RGX | Gaia, Water Gun, Pirate (chacun) | Chaque EPIC | Chaque RARE |
|---|---|---|---|---|---|---|
| BOUNTY | | 0,5 (1) | **4,5** (9) | 3 (6) | 4 (4) | 6 (4) |
| LEGEND VAULT | | 2 (4) | **10** (20) | 6,6667 (13,3333) | 6,8889 (2,6667) | |
| CHRISTMAS | **0,2** (0,4) | 1,4 (2,8) | | 7,5 (15) | 6,9778 (2,8444) | |
| CHRISTMAS X2 | **0,4** (0,8) | 0,5 (1) | | 3 (6) | 4 (4) | 6,1375 (4,275) |

La LEGEND VAULT dans une caisse compte comme un MYTHIC ; la BOUNTY dans une caisse de Noël, comme un LEGENDARY. STARTER, OUTLAW et FIRST SHOT ne
changent pas. **Avant -> après** : Mosquito 4,5 -> 0,5 (BOUNTY) et 10 -> 2 (VAULT) ; Water Gun 0,5 -> 3 et 2 -> 6,6667 ; **Gaia baisse** :
4,5 -> 3 et 10 -> 6,6667, parce que le Pirate prend sa part. Tant que le Pirate n'est pas installé, Gaia et le Water Gun ont 4,5 et 10.

Vérifié : 100 % partout (luck 1 / 1,5 / 2, sans Pirate, sans HOLLYQUILL), un MYTHIC toujours plus rare qu'un LEGENDARY, 2 millions
d'ouvertures par caisse et par luck. **Revente**, joueur qui possède déjà tout, sans luck / x2 : OUTLAW 28 / 31 % du prix, BOUNTY 31 / 43 %,
VAULT 22 / 32 %, CHRISTMAS 13 / 18 %. Jamais 100 %.

*Variante A (Gaia garde 4,5 et 10)* : LEGENDARY 18 / 40 / 40 / 16 et la rareté la plus commune paie (RARE 43,5 ; EPIC 52 ; EPIC 52,8 ; RARE
45,1). Tout reste bon aussi (revente au pire 49 %), mais la VAULT avec luck x2 n'a plus que 4 % d'EPIC : plus aucune marge.

**Conséquences automatiques** : vendre un doublon de Mosquito 2 500 -> 5 000 pièces, de Water Gun 5 000 -> 2 500 ; skin shop 25 000 et 12 000.

## 2. Finisher « 5 kills et plus »

| Rareté | Skins | Finisher spécial aujourd'hui | Règle |
|---|---|---|---|
| COMMON, UNCOMMON, RARE | 25 | aucun | respectée |
| EPIC | 10 | aucun | respectée |
| LEGENDARY | Gaia, RGX et ses 4 couleurs | aucun | respectée |
| LEGENDARY | **Water Gun et ses 4 couleurs** | **GEYSER** | **à retirer** |
| LEGENDARY | Pirate | aucun prévu | ne pas en mettre |
| MYTHIC | Mosquito, Requiem, Dawnlotus, Reckoning | oui | respectée |
| Saison / événement | Wyrmfire / Hollyquill (et son couteau) | oui | respectée |

```lua
-- FinisherEau.lua
M.SERIE_SPECIAL = nil                            -- (2026-12-23) GEYSER retiré : réservé aux MYTHIC, événement et saison
function M.estSpecial() return false end
```
Les sons de la série restent (ils ne passent pas par là). Enlever aussi `Eau` de `MODULE_SPECIAL` (`Vitrine.lua:80`).

## 3. Passe : recopier `passe_propose.lua`

| | Gratuit avant | Gratuit après | Premium avant | Premium après |
|---|---|---|---|---|
| Paliers de pièces seules | 25 | **16** | 46 | **20** |
| Pièces | 5 950 | 4 600 | 12 000 | 8 950 |
| Caisses | 21 | **32** : 17 STARTER, 10 OUTLAW, 4 BOUNTY, 1 VAULT | 0 | **26** : 15 OUTLAW, 5 BOUNTY, 1 VAULT, 5 CHRISTMAS |
| Valeur en pièces | 31 716 | 40 601 | 12 000 | 114 450 |
| Valeur en R$ (prix boutique) | 753 | 987 | 266 | 2 592 |

- Valeurs : caisses à leur prix boutique, pièces au meilleur pack (45,1 par R$) ; la STARTER, plus vendue, compte 147 pièces et 0 R$.
- CHRISTMAS CRATE aux paliers **5, 15, 25, 35, 45**. Le palier 1 premium est offert à tous : jamais de caisse dessus.
- Moins de paliers de pièces, mais plus gros (200 à 1 200 en premium). Jamais plus de 2 paliers de suite du même genre (avant : 18).
- Aucun palier ne vaut moins qu'avant, sauf le 50 gratuit (demandé). Aucune caisse d'avant ne part, aucun skin ne bouge.
- Avec les deux pistes, un joueur a en moyenne 29,4 skins différents sur 40 (avant 18,0) et 48 % de chances d'avoir un MYTHIC (avant 14 %).
  Les 5 CHRISTMAS seules feraient déjà 24,3 et 38 %. **Si c'est trop**, enlever d'abord des OUTLAW du premium.
- `Passe.lua:202` : ajouter `n = r.n` à la carte d'une caisse, sinon « x2 » ne se voit pas sur les paliers à 2 STARTER.

## 4. Règles Roblox (page du 2026-12-18, lue en entier)

« If a sequence of paid purchases ends in a random item, the entire sequence is a paid random item » : le premium entier en devient un. Déjà bon : `Cotes`,
fiche des chances, `E.restreint`, échanges coupés si `IsPaidItemTradingAllowed` est faux (`Echanges.lua:74`, donc **rien à changer** pour les
skins sortis du premium). À faire :

**a. Remplacement fixe : chaque caisse premium devient son prix en pièces** (OUTLAW 1 250, BOUNTY 3 250, VAULT 8 000, CHRISTMAS 12 500), écrit
sur la case. C'est la règle déjà utilisée quand une caisse payée ne peut pas être livrée. Le premium entier y donne 114 450 pièces ; ailleurs, les
mêmes caisses donnent en moyenne 97 911 pièces de skins (prix du skin shop) : le remplacement vaut 108 %, personne n'est lésé.

```lua
-- LobbyCommun : 4e argument. Le reste de la fonction ne change pas.
function C.recompensePasse(piste, n, starter, restreint)
	local liste = (piste == "P") and C.PASSE.PREMIUM or C.PASSE.GRATUIT
	local r = liste[n]
	if piste == "P" and restreint and type(r) == "table" and r.t == "caisse" then
		return P(C.CAISSE[r.id].prix * (r.n or 1))
	end
	-- ... suite inchangée (Sheriff de départ)

-- Economie : pour A.Reclamer et A.ReclamerTout. nil = pays pas encore connu : on ne donne rien, on ne marque rien.
local function recompensePremium(joueur, d, n)
	local r = C.recompensePasse("P", n, d.starter)
	if r and r.t == "caisse" then
		if not E.politiqueSure[joueur] then return nil end
		if E.restreint[joueur] then return C.recompensePasse("P", n, d.starter, true) end
	end
	return r
end
```
`A.Reclamer` : si nil, répondre « Try again in a moment » **avant** `fait[...] = true`. `A.ReclamerTout` : sauter ce palier. Côté menus, passer
`Et.restreint()` à `recompensePasse` : `Passe.lua:458, 484`, `BarrePasse.client.lua:351`.

**b. Chances visibles avant l'achat.** `PASS_PREMIUM` part aujourd'hui sans fiche. Lui mettre `fiche = true` (**pas** `aleatoire = true`, qui le
cacherait dans les pays interdits), puis :
- `Boutique.lua:882` : `if p.aleatoire or p.fiche then` ; `Passe.lua:793` : `acheterAvecFiche("PASS_PREMIUM")` ;
- `contenuProduit` : pour `premium` **et** `premiumPlus`, ajouter **toute** la piste premium (`recompensePasse("P", k, nil, Et.restreint())`,
  k = 1 à 50). Aujourd'hui « + 10 » ne montre que les paliers sautés : la CHRISTMAS du palier 45 serait achetée sans ses chances ;
- écrire dans la fiche : « In some countries, crates are replaced by coins. » ;
- le bouton attend que le pays soit connu : publier `pol = E.politiqueSure[joueur] or nil` dans `E.publier`.

**c. Caisse payée, ouverte plus tard dans un pays interdit** (voyage) : aujourd'hui `E.ouvrir` ne regarde pas. Ajouter `d.caissesPay[id]` (combien de
`d.caisses[id]` ont été payées : palier premium, produit, pack, achat en pièces, caisse sortie d'une caisse payée). Dans `E.ouvrir` : pays
interdit -> n'ouvrir que les gratuites, sinon « This crate can't be opened in your country » et la caisse reste ; ailleurs, ouvrir d'abord les
payées. Remettre les deux compteurs si le tirage échoue (`Economie:1146`).

**d. Affichage des chances** (déjà en défaut aujourd'hui) : la page demande au moins 4 décimales après le premier chiffre non nul, et une phrase. Avec
l'arrondi actuel, les chances affichées s'écartent de 100 % jusqu'à 0,60 point ; avec celui-ci, 0,0005.
```lua
function C.formaterPct(p)
	p = tonumber(p) or 0
	if p <= 0 then return "0%" end
	local dec = p >= 1 and 4 or math.min(8, 4 + math.ceil(-math.log10(p)))
	local t = string.gsub(string.format("%." .. dec .. "f", p), "0+$", "")
	t = string.gsub(t, "%.$", "")
	return t .. "%"
end
```
Phrase sous la liste (`Caisses.lua`, `ficheAchat`) : « Probabilities are rounded and may not add up to exactly 100%. » Le texte devient plus long
(« 13.3333% ») : élargir la colonne de 66 px (`Boutique.lua:744`) et regarder `Caisses.lua:622`.

**e. Paliers achetés** : `PALIER_1`, `PALIER_10`, `PREMIUM + 10` restent `aleatoire` (cachés dans ces pays). Si un reçu arrive quand même là-bas,
rendre `robux x 45` pièces, comme pour la luck (`appliquerProduit`). Même chose pour la caisse du STARTER PACK.

## 5. CHRISTMAS CRATE toute la saison

Le serveur ne bloque **rien** : `E.donner`, `C.chances` et `E.ouvrir` ne regardent pas la date. `E.caisseDisponible` ne ferme que la vente (à garder) ;
le cadeau du 10e jour s'arrête aussi (à garder). HOLLYQUILL épuisé : `E.indispo` rend déjà sa part aux autres (CHRISTMAS : MYTHIC 7,014,
LEGENDARY 30,0601, EPIC 62,9259), tirage et affichage compris. Ce qui manque est dans les menus :

| Endroit | Changement |
|---|---|
| `Caisses.lua:865` | `U.restants.Visible = noel` : « HOLLYQUILL LEFT » ou « SOLD OUT » aussi après le 6 janvier |
| `Caisses.lua:965` | sans caisse à ouvrir : « Get it in the Premium Pass! » |
| `BoutiquePages.lua:84` | garder la CHRISTMAS dans la fiche de la luck si `Et.etat.prem` ou s'il en possède |
| `Inventaire.lua:614`, `Vitrine.lua:237` | HOLLYQUILL après Noël, s'il en reste : « Premium Pass (Christmas Crate) », plus « event over » |

Les chances s'ouvrent déjà depuis le passe après Noël (lien ODDS, `Caisses.lua:222`).

## 6. Joueurs déjà avancés (`E.migrer`, versionPasse 4)

`d.passe.rf` / `rp` notent seulement « réclamé », pas ce qui a été donné. Règle : un palier passé de pièces à caisse **redevient à réclamer** et les
pièces déjà reçues restent ; un palier de pièces augmenté verse la différence. La caisse passe ainsi par la réclamation normale (règle du pays comprise).

```lua
-- 1) bloc « versionPasse == 2 » : il lit les tables ACTUELLES et donnerait de faux montants. Remplacer
--    (piste[n].t == "pieces" and piste[n].n or 0)  par  V3[champ][n]
local V3 = {
	rf = { [4] = 100, [5] = 100, [7] = 150, [9] = 150, [11] = 150, [13] = 0, [14] = 300, [16] = 150, [18] = 200, [19] = 200, [21] = 225,
		[23] = 0, [26] = 225, [27] = 0, [30] = 0 },
	rp = { [4] = 100, [6] = 100, [7] = 125, [8] = 0, [14] = 150, [16] = 175, [17] = 175, [18] = 0, [32] = 225, [33] = 225, [34] = 225,
		[36] = 250, [37] = 0 },
}
-- 2) après le bloc « < 3 »
if (tonumber(d.versionPasse) or 0) < 4 then
	local AVANT = { -- pièces que donnait chaque palier changé
		rf = { [1] = 50, [4] = 100, [5] = 100, [7] = 150, [9] = 150, [11] = 150, [16] = 150, [18] = 200, [19] = 200, [21] = 225, [26] = 225,
			[29] = 200, [31] = 200, [32] = 225, [34] = 225, [36] = 250, [38] = 250, [39] = 250, [41] = 275, [43] = 275, [45] = 300, [46] = 300,
			[48] = 350, [49] = 350 },
		rp = { [2] = 50, [3] = 50, [4] = 100, [5] = 300, [6] = 100, [7] = 125, [9] = 100, [11] = 100, [12] = 100, [13] = 100, [14] = 150,
			[15] = 400, [16] = 175, [17] = 175, [19] = 150, [21] = 150, [22] = 150, [23] = 150, [24] = 150, [25] = 400, [26] = 150, [27] = 150,
			[28] = 175, [29] = 175, [31] = 175, [32] = 225, [33] = 225, [34] = 225, [35] = 500, [36] = 250, [38] = 200, [39] = 200, [41] = 200,
			[42] = 200, [43] = 225, [44] = 225, [45] = 600, [46] = 225, [47] = 250, [48] = 250, [49] = 250 },
	}
	-- palier 50 déjà atteint mais pas réclamé : ses 500 pièces étaient gagnées
	if d.niveau >= 50 and pa.rf["50"] ~= true then d.pieces = (tonumber(d.pieces) or 0) + 500 end
	for champ, t in pairs(AVANT) do
		local piste = champ == "rp" and C.PASSE.PREMIUM or C.PASSE.GRATUIT
		for n, avant in pairs(t) do
			if pa[champ][tostring(n)] == true then
				if piste[n].t == "pieces" then
					d.pieces = (tonumber(d.pieces) or 0) + piste[n].n - avant
				else
					pa[champ][tostring(n)] = nil
				end
			end
		end
	end
	d.versionPasse = 4
end
```
20 000 profils simulés : personne n'a moins qu'avant ; mêmes caisses et mêmes skins qu'un joueur neuf ; migrer ou réclamer deux fois ne donne rien
de plus. Seul « bonus » : les pièces déjà touchées sur ces paliers, 7 650 au maximum, une seule fois. Pour un échange strict, retirer `avant` à
`d.pieces` (sans passer sous 0) quand le palier est rendu : déconseillé, le joueur verrait ses pièces baisser. Une prochaine modification du
passe devra figer ces valeurs à son tour.

## 7. Textes Roblox proposés (relire l'actuel d'abord)

- PASS_PREMIUM : « Unlock the Premium track of Season 1: 26 crates (5 Christmas Crates), coins, 3 skins and the WYRMFIRE revolver at tier 50. Crate
  odds are shown in the game before you buy. In some countries, crates are replaced by coins. » (+ 10 paliers : même texte, « plus 10 tiers right away ».)
- CAISSE_BOUNTY : « Open a Bounty Crate: Rare, Epic, Legendary (RGX Cyber, Gaia, Water Gun, Cursed Treasure) or Mythic revolvers. Odds are shown in the
  game before you buy. » CAISSE_VAULT : « Open a Legend Vault: an Epic, Legendary or Mythic revolver every time. Odds are shown in the game before you buy. »
- Carte premium (`Boutique.lua:990`) : « + 26 crates and 8,800 coins! » (compter `PREMIUM.caisses` ; les 150 pièces du palier 1 sont offertes à tous).

## 8. Abus

| Piste | Résultat | À faire |
|---|---|---|
| Premium pour les 5 CHRISTMAS | 1 245 R$ de CHRISTMAS et 1 149 R$ d'autres caisses pour 149 R$, **une fois par compte**. La 1re arrive au palier 5, après 2 parties ; les 5 en ~15 h | voulu ; la CHRISTMAS à 249 R$ se vendra moins |
| Acheter les paliers | tout le passe sans jouer : 625 R$ au moins cher, pour 3 579 R$ de contenu (avant 1 019) | borné : une fois par compte |
| Revendre tout le premium | joueur qui a déjà tout : 28 767 pièces, 35 335 avec luck x2 (avant 12 000) | borné : une fois par compte |
| Luck juste avant d'ouvrir | 5 CHRISTMAS : 0,996 % d'avoir un HOLLYQUILL, 1,984 % avec luck x2 | normal, chances affichées |
| Stock HOLLYQUILL | environ 10 000 premium entiers sortent les 100 (5 000 avec luck x2) | rien |
| Comptes multiples | 149 R$ et ~2 h par compte pour 2 CHRISTMAS, puis échange (10 parties) | rien à bas prix ; surveiller |
| Premium acheté tard, racheté | tout se réclame d'un coup, une fois ; racheté : 6 000 pièces, 40 par R$ | rien |
| Paliers au-delà du 50 | 500 pièces par palier : 50,5 par R$, plus que le meilleur pack (45,1). Bouton caché, mais achat possible en trichant | faible ; option : 445 |
| VPN d'un pays interdit | le premium y devient des pièces, assez pour **choisir** les 4 MYTHIC au skin shop (100 000) puis les échanger ailleurs | lier ces skins : dans `A.AcheterDirect`, `d.lies[id] = entier(d.lies[id]) + 1` |
| Réclamer deux fois | palier noté avant le don, sans attente entre les deux | rien |
| Stand et invitations | une OUTLAW par compte (chantier F) : 35 R$ au plus ; compter `d.invites > 0` comme déjà reçue | chantier F |

**Contrôle au démarrage** à ajouter (`Economie:2103`) : 5 `Noel` dans le premium, un par palier ; aucune `Noel` dans le gratuit ; pas de caisse au palier 1
premium ; chaque caisse du premium a un `prix`.

## 9. À décider par le user

1. Gaia baisse (4,5 -> 3 et 10 -> 6,6667) : d'accord, ou variante A ?
2. **Le passe n'a pas de fin dans le code.** Après la saison, le premium resterait en vente et donnerait encore des CHRISTMAS CRATE. Proposition : ne
   plus vendre PASS_PREMIUM, PREMIUM + 10 et les paliers une fois la saison finie ; ce qui est déjà acheté reste réclamable.
