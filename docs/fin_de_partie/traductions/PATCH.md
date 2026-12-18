# PATCH — 10 textes « FIN DE PARTIE » à coller dans les 15 dictionnaires (Roblox Studio)

Date : 2026-12-18. Les 15 fichiers `src/ReplicatedStorage/Traductions/<code>.lua` du dépôt sont DÉJÀ modifiés ; ce document
sert à refaire exactement la même modification dans Studio (`ReplicatedStorage > Traductions > <code>`).
`en.lua` : rien à faire (sa table `textes` est vide : l'anglais est la clé elle-même).

## Comment appliquer (même geste pour les 15 langues)

1. Ouvrir le ModuleScript `ReplicatedStorage.Traductions.<code>`.
2. Chercher la ligne d'ancrage (identique et UNIQUE dans les 15 fichiers, 2 tabulations d'indentation) :

```
		-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)
```

3. Coller le bloc de la langue **juste au-dessus** de cette ligne (le bloc finit donc juste avant l'ancre, dans la table `textes`,
   avant la ligne `["VIP"] = "VIP",`). Chaque ligne du bloc commence par 2 tabulations ; la 1re ligne est un commentaire.
4. Ne rien changer d'autre. Après collage, chaque fichier a 11 lignes de plus (1 commentaire + 10 entrées).

Numéro de la ligne d'ancrage dans les fichiers du dépôt AVANT la modification (indicatif, chercher par le texte) :
954 pour de, es, fr, it, pt ; 903 pour id, pl, ru, tr, vi ; 905 pour ja, ko, th, zh-cn, zh-tw.

Les 10 clés (texte anglais exact) : `PLAY NOW`, `READY`, `Next match in {1}`, `Waiting for players...`,
`The match starts when you're done!`, `Match started! You'll join when you're done.`, `MATCH STARTS IN`, `NEXT MATCH`,
`SKIP`, `SKIP {#1}/{#2}`.

---

## de.lua (allemand)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 954 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "LOS GEHT'S!",
		["READY"] = "BEREIT",
		["Next match in {1}"] = "Nächstes Match in {1}",
		["Waiting for players..."] = "Warte auf Spieler...",
		["The match starts when you're done!"] = "Das Match startet, wenn du fertig bist!",
		["Match started! You'll join when you're done."] = "Match läuft! Du bist dabei, sobald du fertig bist.",
		["MATCH STARTS IN"] = "MATCH STARTET IN",
		["NEXT MATCH"] = "NÄCHSTES MATCH",
		["SKIP"] = "SKIP",
		["SKIP {#1}/{#2}"] = "SKIP {#1}/{#2}",
```

## es.lua (espagnol)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 954 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "¡A JUGAR!",
		["READY"] = "LISTO",
		["Next match in {1}"] = "Próxima partida en {1}",
		["Waiting for players..."] = "Esperando jugadores...",
		["The match starts when you're done!"] = "¡La partida empieza cuando termines!",
		["Match started! You'll join when you're done."] = "¡Partida iniciada! Entrarás en cuanto termines.",
		["MATCH STARTS IN"] = "LA PARTIDA EMPIEZA EN",
		["NEXT MATCH"] = "PRÓXIMA PARTIDA",
		["SKIP"] = "SALTAR",
		["SKIP {#1}/{#2}"] = "SALTAR {#1}/{#2}",
```

## fr.lua (français)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 954 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "J'Y VAIS !",
		["READY"] = "PRÊT",
		["Next match in {1}"] = "Prochain match dans {1}",
		["Waiting for players..."] = "En attente des joueurs...",
		["The match starts when you're done!"] = "Le match part quand tu as fini !",
		["Match started! You'll join when you're done."] = "Match lancé ! Tu le rejoins dès que tu as fini.",
		["MATCH STARTS IN"] = "LE MATCH COMMENCE DANS",
		["NEXT MATCH"] = "PROCHAIN MATCH",
		["SKIP"] = "PASSER",
		["SKIP {#1}/{#2}"] = "PASSER {#1}/{#2}",
```

## id.lua (indonésien)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 903 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "AYO MAIN!",
		["READY"] = "SIAP",
		["Next match in {1}"] = "Match berikutnya dalam {1}",
		["Waiting for players..."] = "Menunggu pemain...",
		["The match starts when you're done!"] = "Match dimulai saat kamu selesai!",
		["Match started! You'll join when you're done."] = "Match sudah mulai! Kamu ikut begitu selesai.",
		["MATCH STARTS IN"] = "MATCH DIMULAI DALAM",
		["NEXT MATCH"] = "MATCH BERIKUTNYA",
		["SKIP"] = "LEWATI",
		["SKIP {#1}/{#2}"] = "LEWATI {#1}/{#2}",
```

## it.lua (italien)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 954 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "GIOCA ORA",
		["READY"] = "PRONTO",
		["Next match in {1}"] = "Prossima partita tra {1}",
		["Waiting for players..."] = "In attesa dei giocatori...",
		["The match starts when you're done!"] = "La partita inizia quando hai finito!",
		["Match started! You'll join when you're done."] = "Partita iniziata! Entrerai appena hai finito.",
		["MATCH STARTS IN"] = "LA PARTITA INIZIA TRA",
		["NEXT MATCH"] = "PROSSIMA PARTITA",
		["SKIP"] = "SALTA",
		["SKIP {#1}/{#2}"] = "SALTA {#1}/{#2}",
```

## ja.lua (japonais)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 905 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "今すぐプレイ",
		["READY"] = "準備OK",
		["Next match in {1}"] = "次の試合まで {1}",
		["Waiting for players..."] = "プレイヤーを待っています...",
		["The match starts when you're done!"] = "あなたが終わったら試合が始まるよ！",
		["Match started! You'll join when you're done."] = "試合が始まったよ！終わり次第すぐ参加できるよ。",
		["MATCH STARTS IN"] = "試合開始まで",
		["NEXT MATCH"] = "次の試合",
		["SKIP"] = "スキップ",
		["SKIP {#1}/{#2}"] = "スキップ {#1}/{#2}",
```

## ko.lua (coréen)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 905 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "지금 플레이",
		["READY"] = "준비 완료",
		["Next match in {1}"] = "다음 경기까지 {1}",
		["Waiting for players..."] = "플레이어를 기다리는 중...",
		["The match starts when you're done!"] = "다 끝나면 경기가 시작돼요!",
		["Match started! You'll join when you're done."] = "경기가 시작됐어요! 다 끝나면 바로 들어가요.",
		["MATCH STARTS IN"] = "경기 시작까지",
		["NEXT MATCH"] = "다음 경기",
		["SKIP"] = "건너뛰기",
		["SKIP {#1}/{#2}"] = "건너뛰기 {#1}/{#2}",
```

## pl.lua (polonais)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 903 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "GRAJ TERAZ",
		["READY"] = "GOTOWY",
		["Next match in {1}"] = "Następny mecz za {1}",
		["Waiting for players..."] = "Czekamy na graczy...",
		["The match starts when you're done!"] = "Mecz ruszy, gdy skończysz!",
		["Match started! You'll join when you're done."] = "Mecz się zaczął! Dołączysz, gdy skończysz.",
		["MATCH STARTS IN"] = "MECZ ZACZYNA SIĘ ZA",
		["NEXT MATCH"] = "NASTĘPNY MECZ",
		["SKIP"] = "POMIŃ",
		["SKIP {#1}/{#2}"] = "POMIŃ {#1}/{#2}",
```

## pt.lua (portugais)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 954 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "JOGAR AGORA",
		["READY"] = "PRONTO",
		["Next match in {1}"] = "Próxima partida em {1}",
		["Waiting for players..."] = "Aguardando jogadores...",
		["The match starts when you're done!"] = "A partida começa quando você terminar!",
		["Match started! You'll join when you're done."] = "A partida começou! Você entra assim que terminar.",
		["MATCH STARTS IN"] = "A PARTIDA COMEÇA EM",
		["NEXT MATCH"] = "PRÓXIMA PARTIDA",
		["SKIP"] = "PULAR",
		["SKIP {#1}/{#2}"] = "PULAR {#1}/{#2}",
```

## ru.lua (russe)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 903 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "В БОЙ!",
		["READY"] = "ГОТОВ",
		["Next match in {1}"] = "Следующий матч через {1}",
		["Waiting for players..."] = "Ожидание игроков...",
		["The match starts when you're done!"] = "Матч начнётся, когда ты закончишь!",
		["Match started! You'll join when you're done."] = "Матч начался! Ты войдёшь, как только закончишь.",
		["MATCH STARTS IN"] = "МАТЧ НАЧНЁТСЯ ЧЕРЕЗ",
		["NEXT MATCH"] = "СЛЕДУЮЩИЙ МАТЧ",
		["SKIP"] = "ПРОПУСК",
		["SKIP {#1}/{#2}"] = "ПРОПУСК {#1}/{#2}",
```

## th.lua (thaï)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 905 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "เล่นเลย",
		["READY"] = "พร้อมแล้ว",
		["Next match in {1}"] = "แมตช์ถัดไปในอีก {1}",
		["Waiting for players..."] = "กำลังรอผู้เล่น...",
		["The match starts when you're done!"] = "แมตช์จะเริ่มเมื่อคุณทำเสร็จ!",
		["Match started! You'll join when you're done."] = "แมตช์เริ่มแล้ว! คุณจะเข้าร่วมเมื่อทำเสร็จ",
		["MATCH STARTS IN"] = "แมตช์จะเริ่มในอีก",
		["NEXT MATCH"] = "แมตช์ถัดไป",
		["SKIP"] = "ข้าม",
		["SKIP {#1}/{#2}"] = "ข้าม {#1}/{#2}",
```

## tr.lua (turc)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 903 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "HEMEN OYNA",
		["READY"] = "HAZIR",
		["Next match in {1}"] = "Sonraki maça {1} kaldı",
		["Waiting for players..."] = "Oyuncular bekleniyor...",
		["The match starts when you're done!"] = "İşin bitince maç başlayacak!",
		["Match started! You'll join when you're done."] = "Maç başladı! İşin bitince katılacaksın.",
		["MATCH STARTS IN"] = "MAÇ BAŞLIYOR",
		["NEXT MATCH"] = "SONRAKİ MAÇ",
		["SKIP"] = "ATLA",
		["SKIP {#1}/{#2}"] = "ATLA {#1}/{#2}",
```

## vi.lua (vietnamien)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 903 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "CHƠI NGAY",
		["READY"] = "SẴN SÀNG",
		["Next match in {1}"] = "Trận tiếp theo sau {1}",
		["Waiting for players..."] = "Đang chờ người chơi...",
		["The match starts when you're done!"] = "Trận đấu bắt đầu khi bạn xong!",
		["Match started! You'll join when you're done."] = "Trận đã bắt đầu! Bạn sẽ vào ngay khi xong.",
		["MATCH STARTS IN"] = "TRẬN ĐẤU BẮT ĐẦU SAU",
		["NEXT MATCH"] = "TRẬN TIẾP THEO",
		["SKIP"] = "BỎ QUA",
		["SKIP {#1}/{#2}"] = "BỎ QUA {#1}/{#2}",
```

## zh-cn.lua (chinois simplifié)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 905 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "立即开始",
		["READY"] = "已准备",
		["Next match in {1}"] = "下一场比赛还有 {1}",
		["Waiting for players..."] = "正在等待玩家...",
		["The match starts when you're done!"] = "你忙完后比赛就会开始！",
		["Match started! You'll join when you're done."] = "比赛已开始！你忙完就能加入。",
		["MATCH STARTS IN"] = "距离比赛开始",
		["NEXT MATCH"] = "下一场比赛",
		["SKIP"] = "跳过",
		["SKIP {#1}/{#2}"] = "跳过 {#1}/{#2}",
```

## zh-tw.lua (chinois traditionnel)

Ancre : la ligne `-- divers lobby v5 (mot VIP seul, ligne « en plus » de la carte PREMIUM PASS)` (ligne 905 avant modification). Bloc à coller juste au-dessus :

```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique + cinématique de fin
		["PLAY NOW"] = "立即開始",
		["READY"] = "已準備",
		["Next match in {1}"] = "下一場比賽還有 {1}",
		["Waiting for players..."] = "正在等待玩家...",
		["The match starts when you're done!"] = "你忙完後比賽就會開始！",
		["Match started! You'll join when you're done."] = "比賽已開始！你忙完就能加入。",
		["MATCH STARTS IN"] = "距離比賽開始",
		["NEXT MATCH"] = "下一場比賽",
		["SKIP"] = "跳過",
		["SKIP {#1}/{#2}"] = "跳過 {#1}/{#2}",
```

