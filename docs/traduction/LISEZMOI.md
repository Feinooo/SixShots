# Traduction du jeu + chat des bots (2026-12-11)

## Traduction

- Le jeu est écrit en anglais. `StarterPlayerScripts.ClientTraduction` remplace à l'écran chaque texte anglais
  connu par sa traduction (TextLabel, TextButton, PlaceholderText, dans PlayerGui et dans les SurfaceGui /
  BillboardGui du monde). Les autres scripts n'ont rien à faire : ils écrivent en anglais comme avant.
- Moteur : `ReplicatedStorage.Traduction` (module). Dictionnaires : `ReplicatedStorage.Traductions.<code>`
  (un ModuleScript par langue ; fichiers `src/ReplicatedStorage/Traductions/<code>.lua`).
- Langues : auto (langue du compte Roblox), en, fr, es, pt, de, it, pl, tr, ru, id, vi, th, ja, ko, zh-cn, zh-tw.
- Réglage : SETTINGS > GAMEPLAY > Language (`REG.langue`, sauvegardé avec les autres réglages).
  La langue réelle est publiée dans l'attribut local du joueur `Langue`.
- Liste des textes source : `docs/traduction/textes_source.lua` (texte exact, où on le voit, longueur conseillée).

### Ajouter un texte

1. Écrire le texte anglais dans l'interface comme d'habitude.
2. Ajouter la même clé dans CHAQUE `Traductions/<code>.lua`, table `textes` :
   - texte fixe : `["PLAY"] = "JOUER",`
   - texte avec des parties variables : `["Swapped with {1}"] = "Échangé avec {1}",` — `{1}`, `{2}`... remplacent
     les nombres / pseudos ; ils peuvent changer de place dans la traduction. Le modèle doit couvrir TOUT le texte
     du label. Une partie variable qui est elle-même un texte connu (ex. « Jump ») est traduite aussi.
   - `{#1}` = partie variable qui n'accepte qu'un NOMBRE (ex. `["{#1}x {2}"]`) : à utiliser quand le texte fixe est
     très court, sinon le modèle attraperait aussi des pseudos.
   Ajouter aussi la ligne dans `docs/traduction/textes_source.lua` (696 entrées le 2026-12-12, lobby v4 et vitrine compris) :
   un texte qui n'est dans aucun dictionnaire reste en anglais pour tout le monde.
3. Ne jamais traduire : nom du jeu, noms de skins, de maps, pseudos, noms de touches.
4. Ne pas relire un `.Text` pour le comparer à un texte anglais (il peut être traduit).

Si une traduction est trop longue pour son label, ClientTraduction rétrécit le texte (jamais plus grand qu'avant).

## Chat des bots

- `ServerScriptService.ChatBots` décide qui parle, quand et quoi (réglages en haut : `REGLES`) ;
  `StarterPlayerScripts.ClientChatBots` écrit la phrase dans la langue du joueur, dans le chat (pseudo coloré comme
  un vrai joueur) et dans une bulle au-dessus du bot.
- Phrases source : `Traductions/en.lua`, table `bots` ; chaque langue a sa propre version (table `bots`).
- ArenaServer prévient des kills par `ServerStorage.ArenaEvenements:Fire("Kill", infos)` (dans `surMort`, juste
  après le `R.KillFeed`). Début / fin de partie : attribut `Etat` de ReplicatedStorage.
- Règles : jamais méchant (jeu pour enfants), jamais « je suis un humain », pas de spam (pauses par bot et globales,
  4 messages max par minute, jamais deux fois de suite la même phrase), aucun texte de joueur répété.
- Le serveur tire le numéro de phrase parmi les phrases ANGLAISES : une langue ne doit pas avoir plus de phrases
  que l'anglais pour une réaction (les phrases en trop ne seraient jamais dites).
