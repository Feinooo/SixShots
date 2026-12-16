# -*- coding: utf-8 -*-
# textes COMPOSÉS par concaténation dans le code (exemples réalistes) : le dictionnaire fr les couvre-t-il ?
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
d = compiler(dico(sys.argv[1] if len(sys.argv) > 1 else "fr"))
E = [
 # Boutique
 "DUPLICATE: +250 COINS", "+1 TIER", "+10 TIERS", "TO TIER 12", "NOW TIER 12",
 "Tier 3 -> 8. Then claim these rewards in the Battle Pass.",
 "Tier 3 -> 8. Then claim these rewards in the Battle Pass. Premium rewards of your old tiers too!",
 "GAIA  (OWNED)", "OUTLAW CRATE  -  ODDS", "+20% MORE", "SEASON 1  -  a reward on every tier!",
 "HOLLYQUILL LEFT: 62 / 100", "HOLLYQUILL: SOLD OUT", "Buy GAIA for 1,000 coins?", "NEED 500", "You got: Gaia",
 "Need 300 more coins", "Coins, XP and crates. Here is the chance of each item:",
 # Caisses
 "OWNED - duplicate gives 250 coins", "YOU HAVE 3", "OPEN ALL (3)", "OPEN 5", "You got Gaia!", "You got 100 COINS!",
 "Spend 1,500 coins to open the OUTLAW CRATE?\nYou have 700 coins.",
 "Spend 1,500 coins to open another OUTLAW CRATE?",
 "Couldn't load the odds (x).",
 # Classé
 "3 players in queue", "1 player in queue", "Reach tier 5 to unlock Ranked", "Get ready: reach tier 5!",
 "First to 5 kills wins.", "First to 5 kills wins. Good luck!", "Reach tier 5 to unlock Ranked (you are tier 3)",
 "3 players are looking for a duel right now", "1 player is looking for a duel right now",
 "Placement duels: 2 / 5  (your RP moves faster)", "12 duels played",
 "3 players in queue  -  You can keep playing, we'll pull you in", "3 players in queue  -  keep playing!",
 "RANKED DUEL  -  first to 5 kills", "Joining the duel in 3...", "1 vs 1  -  first to 5 kills wins",
 "from 1,000 RP", "start", "GOLD II",
 # Connexion
 "DAY 3", "DAY 10", "Day 3 is ready! Join the game again to get it.", "DAY 3 OF 10", "YOUR FIRST GIFT",
 # Inventaire
 "Comes with the Hollyquill Sheriff. Battle Pass tier 5", "Comes with the Hollyquill Sheriff. Christmas Crate", "Comes with the Hollyquill Sheriff. Battle Pass",
 # Monde
 "BATTLE PASS  -  SEASON 1", "ONLY 100 HOLLYQUILL",
 # Ouverture
 "Only 100 in the whole game!", "OPEN ANOTHER  -  FREE (3)", "OPEN ANOTHER  -  1,500 COINS", "OPEN ANOTHER  -  FREE (1)",
 # Passe
 "(duplicate: +250 COINS)", "YOU GOT: 100 COINS", "TIER 5 UNLOCKED - claim your reward!", "TIER 5 REWARD",
 "Reach tier 5 to unlock this reward", "BONUS  300 / 500 XP  ->  +250 COINS", "1 match left today with DOUBLE XP",
 "3 matches left today with DOUBLE XP", "CLAIM ALL (3)", "MAX TIER BONUS: +250 COINS",
 # Zones
 "Match live on GRIDLOCK", "STEP IN TO PLAY!",
 # serveur
 "Reach tier 5 first", "Ranked unlocks at tier 5", "RANKED DUEL - first to 5 kills",
]
manque = [e for e in E if not couvert(d, e)]
print("non couverts :", len(manque), "/", len(E))
for e in manque: print("  ", repr(e))
