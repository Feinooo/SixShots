# -*- coding: utf-8 -*-
"""LOBBY v5 (2026-12-13) : la LUCK (boutique : onglet LUCK, fiche DETAILS, accueil FEATURED, formules, durées)."""
from kit_donnees import K

LUCK = "luck"
DUREE = "duree"
ORDRE_GROUPES = [LUCK, DUREE]
TITRES_GROUPES = {
    LUCK: "LUCK : onglet LUCK de la boutique, fiche DETAILS (chances sans / avec), accueil FEATURED, messages",
    DUREE: "durées des formules de luck et noms des produits LUCK (texteDuree, noms de produits en minuscules et en MAJUSCULES)",
}

B = "ClientLobby/BoutiquePages"
NOUVEAUX = [
    # --------------------------------------------------------------- noms de la luck
    K(LUCK, "2X LUCK", "LobbyCommun:316 C.texteLuck ; BoutiquePages:1043 titre de la bannière FEATURED ; carte de formule ; fiche DETAILS ; passe (récompense luck) ; ouverture des caisses",
      16, note="« 2X LUCK » : même mot que l'ancienne clé « X2 LUCK » (badge) ; le texte peut être suivi de « (YOU) », « : FOREVER! »... (voir ces clés)", tr="""
fr=CHANCE X2
es=SUERTE X2
pt=SORTE X2
de=X2 GLÜCK
it=FORTUNA X2
pl=X2 SZCZĘŚCIA
tr=X2 ŞANS
ru=УДАЧА X2
id=X2 HOKI
vi=MAY MẮN X2
th=โชค X2
ja=運2倍
ko=행운 2배
zh-cn=幸运 X2
zh-tw=幸運 X2"""),
    K(LUCK, "1.5X LUCK", "LobbyCommun:316 C.texteLuck ; formule permanente de la boutique (carte large, fiche DETAILS, tableau des chances)",
      16, note="même mot que « 2X LUCK » ; virgule décimale si la langue l'utilise", tr="""
fr=CHANCE X1,5
es=SUERTE X1,5
pt=SORTE X1,5
de=X1,5 GLÜCK
it=FORTUNA X1,5
pl=X1,5 SZCZĘŚCIA
tr=X1,5 ŞANS
ru=УДАЧА X1,5
id=X1,5 HOKI
vi=MAY MẮN X1,5
th=โชค X1.5
ja=運1.5倍
ko=행운 1.5배
zh-cn=幸运 X1.5
zh-tw=幸運 X1.5"""),
    K(LUCK, "{#1}X LUCK", "LobbyCommun:316 C.texteLuck pour un autre multiplicateur (luck donnée par l'admin, ex. 1.7X LUCK)",
      16, note="modèle de secours : {#1} = le nombre ; même mot que « 2X LUCK »", tr="""
fr=CHANCE X{#1}
es=SUERTE X{#1}
pt=SORTE X{#1}
de=X{#1} GLÜCK
it=FORTUNA X{#1}
pl=X{#1} SZCZĘŚCIA
tr=X{#1} ŞANS
ru=УДАЧА X{#1}
id=X{#1} HOKI
vi=MAY MẮN X{#1}
th=โชค X{#1}
ja=運{#1}倍
ko=행운 {#1}배
zh-cn=幸运 X{#1}
zh-tw=幸運 X{#1}"""),
    K(LUCK, "LUCK", "ClientLobby/Boutique:64 onglet LUCK du rail de la boutique (184 px) ; petit bandeau de la fiche des caisses",
      14, note="1 mot : la chance / le bonus de chance (ne pas confondre avec « ODDS » = les pourcentages)", tr="""
fr=CHANCE
es=SUERTE
pt=SORTE
de=GLÜCK
it=FORTUNA
pl=SZCZĘŚCIE
tr=ŞANS
ru=УДАЧА
id=HOKI
vi=MAY MẮN
th=โชค
ja=運
ko=행운
zh-cn=幸运
zh-tw=幸運"""),
    K(LUCK, "YOUR LUCK", B + ":755 titre de la carte « ta luck du moment » en haut de la page LUCK",
      20, note="carte de 28 px de marge ; en dessous : « 2X LUCK » ou « NO LUCK »", tr="""
fr=TA CHANCE
es=TU SUERTE
pt=SUA SORTE
de=DEIN GLÜCK
it=LA TUA FORTUNA
pl=TWOJE SZCZĘŚCIE
tr=ŞANSIN
ru=ТВОЯ УДАЧА
id=HOKIMU
vi=MAY MẮN CỦA BẠN
th=โชคของคุณ
ja=あなたの運
ko=내 행운
zh-cn=你的幸运
zh-tw=你的幸運"""),
    K(LUCK, "NO LUCK", B + ":624,767 titre de la carte « ta luck » quand elle est éteinte ; en-tête de la 1re colonne du tableau des chances (sans luck)",
      16, note="= aucune luck (pas de bonus) ; ne pas dire « pas de chance » (malchance) en français", tr="""
fr=SANS BONUS
es=SIN BONUS
pt=SEM BÔNUS
de=KEIN BONUS
it=NESSUN BONUS
pl=BEZ BONUSU
tr=BONUS YOK
ru=БЕЗ БОНУСА
id=TANPA BONUS
vi=KHÔNG CÓ
th=ไม่มีโบนัส
ja=ボーナスなし
ko=보너스 없음
zh-cn=无加成
zh-tw=無加成"""),
    K(LUCK, "Get a luck below!", B + ":785 sous « YOUR LUCK » quand aucune luck n'est active",
      40, note="invitation à acheter une formule juste en dessous", tr="""
fr=Prends un bonus de chance ci-dessous !
es=¡Consigue suerte aquí abajo!
pt=Pegue uma sorte aqui embaixo!
de=Hol dir unten einen Glücksbonus!
it=Prendi un bonus fortuna qui sotto!
pl=Weź szczęście poniżej!
tr=Aşağıdan bir şans al!
ru=Возьми удачу ниже!
id=Ambil hoki di bawah ini!
vi=Chọn may mắn bên dưới nhé!
th=เลือกโชคด้านล่างเลย!
ja=下から運を選ぼう！
ko=아래에서 행운을 받으세요!
zh-cn=在下方获取幸运！
zh-tw=在下方取得幸運！"""),
    K(LUCK, "SEE LUCK", B + ":1125 bouton de la carte LUCK de l'accueil FEATURED",
      16, note="même vocabulaire que « SEE CRATES » ; LUCK = même mot que l'onglet « LUCK »", tr="""
fr=VOIR LA CHANCE
es=VER SUERTE
pt=VER SORTE
de=GLÜCK ANSEHEN
it=VEDI FORTUNA
pl=ZOBACZ SZCZĘŚCIE
tr=ŞANSI GÖR
ru=К УДАЧЕ
id=LIHAT HOKI
vi=XEM MAY MẮN
th=ดูโชค
ja=運を見る
ko=행운 보기
zh-cn=查看幸运
zh-tw=查看幸運"""),
    K(LUCK, "GET LUCK", B + ":1049 gros bouton de la bannière LUCK de l'accueil FEATURED (à côté de DETAILS)",
      16, note="mène à l'onglet LUCK ; plutôt « avoir plus de chance »", tr="""
fr=PLUS DE CHANCE
es=CONSEGUIR SUERTE
pt=PEGAR SORTE
de=GLÜCK HOLEN
it=PRENDI FORTUNA
pl=WEŹ SZCZĘŚCIE
tr=ŞANS AL
ru=ВЗЯТЬ УДАЧУ
id=AMBIL HOKI
vi=LẤY MAY MẮN
th=รับโชค
ja=運をゲット
ko=행운 받기
zh-cn=获取幸运
zh-tw=取得幸運"""),
    K(LUCK, "LUCK DETAILS", B + ":668 titre de la fiche DETAILS quand on l'ouvre sans formule précise",
      22, note="titre de la fenêtre (une ligne, TextScaled) ; quand une formule est choisie le titre est son nom en MAJUSCULES (voir « 2X LUCK - 3 HOURS »)", tr="""
fr=DÉTAILS DE LA CHANCE
es=DETALLES DE LA SUERTE
pt=DETALHES DA SORTE
de=GLÜCK-DETAILS
it=DETTAGLI FORTUNA
pl=SZCZEGÓŁY SZCZĘŚCIA
tr=ŞANS DETAYLARI
ru=ПОДРОБНОСТИ УДАЧИ
id=DETAIL HOKI
vi=CHI TIẾT MAY MẮN
th=รายละเอียดโชค
ja=運の詳細
ko=행운 상세
zh-cn=幸运详情
zh-tw=幸運詳情"""),
    K(LUCK, "RARITY", B + ":619 en-tête de la colonne des raretés du tableau des chances (fiche DETAILS)",
      12, note="colonne à gauche du tableau ; en dessous : COMMON, RARE, EPIC...", tr="""
fr=RARETÉ
es=RAREZA
pt=RARIDADE
de=SELTENHEIT
it=RARITÀ
pl=RZADKOŚĆ
tr=NADİRLİK
ru=РЕДКОСТЬ
id=KELANGKAAN
vi=ĐỘ HIẾM
th=ความหายาก
ja=レア度
ko=등급
zh-cn=稀有度
zh-tw=稀有度"""),
    K(LUCK, "{1} (YOU)", B + ":625 en-tête de la colonne de ta luck dans le tableau des chances, ex. « 2X LUCK (YOU) »",
      22, note="{1} = « 2X LUCK » ou « 1.5X LUCK » (traduit) ; YOU = même mot que « YOU » (classement)", tr="""
fr={1} (TOI)
es={1} (TÚ)
pt={1} (VOCÊ)
de={1} (DU)
it={1} (TU)
pl={1} (TY)
tr={1} (SEN)
ru={1} (ТЫ)
id={1} (KAMU)
vi={1} (BẠN)
th={1} (คุณ)
ja={1}（自分）
ko={1} (나)
zh-cn={1}（你）
zh-tw={1}（你）"""),
    K(LUCK, "{1}  x{#2}", B + ":643 ligne de rareté du tableau des chances quand plusieurs objets partagent la rareté, ex. « COMMON  x3 »",
      24, note="{1} = nom de la rareté (traduit) ; x3 = trois objets de cette rareté ; garder « x » et les deux espaces", same="{1}  x{#2}"),
    K(LUCK, "LEGENDARY OR BETTER", B + ":609,837,884 petit titre au-dessus des pourcentages « 6% -> 12% » (page LUCK, cartes de formule, carte large)",
      28, note="chances de LEGENDARY, MYTHIC, LIMITED... : « à partir de LEGENDARY » ; 13 à 15 px, une ligne", tr="""
fr=LÉGENDAIRE OU MIEUX
es=LEGENDARIO O MEJOR
pt=LENDÁRIO OU MELHOR
de=LEGENDÄR ODER BESSER
it=LEGGENDARIO O MEGLIO
pl=LEGENDARNY LUB LEPSZY
tr=EFSANEVİ VEYA ÜSTÜ
ru=ЛЕГЕНДАРНЫЙ И ВЫШЕ
id=LEGENDARIS KE ATAS
vi=HUYỀN THOẠI TRỞ LÊN
th=ตำนานขึ้นไป
ja=レジェンド以上
ko=전설 이상
zh-cn=传说及以上
zh-tw=傳說以上"""),
    K(LUCK, "{1}: LEGENDARY OR BETTER {2} -> {3}", B + ":1045 ligne de la bannière LUCK de l'accueil FEATURED, ex. « CHRISTMAS CRATE: LEGENDARY OR BETTER 6% -> 12% »",
      60, note="{1} = nom de la caisse (traduit si connu) ; {2} et {3} = pourcentages (ex. 6%) ; garder la flèche « -> »", tr="""
fr={1} : LÉGENDAIRE OU MIEUX {2} -> {3}
es={1}: LEGENDARIO O MEJOR {2} -> {3}
pt={1}: LENDÁRIO OU MELHOR {2} -> {3}
de={1}: LEGENDÄR ODER BESSER {2} -> {3}
it={1}: LEGGENDARIO O MEGLIO {2} -> {3}
pl={1}: LEGENDARNY LUB LEPSZY {2} -> {3}
tr={1}: EFSANEVİ VEYA ÜSTÜ {2} -> {3}
ru={1}: ЛЕГЕНДАРНЫЙ И ВЫШЕ {2} -> {3}
id={1}: LEGENDARIS KE ATAS {2} -> {3}
vi={1}: HUYỀN THOẠI TRỞ LÊN {2} -> {3}
th={1}: ตำนานขึ้นไป {2} -> {3}
ja={1}：レジェンド以上 {2} -> {3}
ko={1}: 전설 이상 {2} -> {3}
zh-cn={1}：传说及以上 {2} -> {3}
zh-tw={1}：傳說以上 {2} -> {3}"""),
    K(LUCK, "THE ODDS, CRATE BY CRATE", B + ":722 titre de section de la fiche DETAILS (tableaux des chances de chaque caisse)",
      32, note="titre de section (une ligne)", tr="""
fr=LES CHANCES, CAISSE PAR CAISSE
es=LAS PROBABILIDADES, CAJA POR CAJA
pt=AS CHANCES, CAIXA POR CAIXA
de=DIE CHANCEN, KISTE FÜR KISTE
it=LE PROBABILITÀ, CASSA PER CASSA
pl=SZANSE, SKRZYNIA PO SKRZYNI
tr=ORANLAR, SANDIK SANDIK
ru=ШАНСЫ ПО КЕЙСАМ
id=PELUANG, PETI DEMI PETI
vi=TỈ LỆ TỪNG RƯƠNG
th=อัตราแต่ละกล่อง
ja=クレートごとの確率
ko=상자별 확률
zh-cn=逐个箱子的概率
zh-tw=逐個箱子的機率"""),
    # --------------------------------------------------------------- phrases
    K(LUCK, "Luck makes LEGENDARY, MYTHIC and LIMITED prizes more likely in every crate.", B + ":760 texte de la carte « YOUR LUCK » (page LUCK)",
      90, note="paragraphe (retour à la ligne automatique) ; LEGENDARY / MYTHIC / LIMITED = les noms de rareté de la langue (en majuscules)", tr="""
fr=La chance rend les lots LÉGENDAIRES, MYTHIQUES et LIMITÉS plus probables dans chaque caisse.
es=La suerte hace más probables los premios LEGENDARIOS, MÍTICOS y LIMITADOS en cada caja.
pt=A sorte deixa os prêmios LENDÁRIOS, MÍTICOS e LIMITADOS mais prováveis em cada caixa.
de=Glück macht LEGENDÄRE, MYTHISCHE und LIMITIERTE Preise in jeder Kiste wahrscheinlicher.
it=La fortuna rende più probabili i premi LEGGENDARI, MITICI e LIMITATI in ogni cassa.
pl=Szczęście zwiększa szansę na nagrody LEGENDARNE, MITYCZNE i LIMITOWANE w każdej skrzyni.
tr=Şans, her sandıkta EFSANEVİ, MİTİK ve SINIRLI ödüllerin çıkma ihtimalini artırır.
ru=Удача повышает шанс выпадения ЛЕГЕНДАРНЫХ, МИФИЧЕСКИХ и ЛИМИТИРОВАННЫХ призов в каждом кейсе.
id=Hoki membuat hadiah LEGENDARIS, MITIS, dan TERBATAS lebih mudah didapat di setiap peti.
vi=May mắn giúp dễ ra phần thưởng HUYỀN THOẠI, THẦN THOẠI và GIỚI HẠN hơn trong mỗi rương.
th=โชคช่วยให้ได้ของรางวัลระดับตำนาน มิธิค และลิมิเต็ดง่ายขึ้นในทุกกล่อง
ja=運が高いと、どのクレートでもレジェンド・ミシック・限定の景品が出やすくなるよ。
ko=행운은 모든 상자에서 전설, 신화, 한정 보상이 나올 확률을 높여 줘요.
zh-cn=幸运会让每个箱子里的传说、神话和限量奖品更容易出现。
zh-tw=幸運會讓每個箱子裡的傳說、神話和限量獎品更容易出現。"""),
    K(LUCK, "Luck makes LEGENDARY, MYTHIC and LIMITED prizes more likely in every crate. The most common prize of the crate gets less.", B + ":684 texte en haut de la fiche DETAILS",
      140, note="même début que la clé précédente + une phrase ; paragraphe (retour à la ligne automatique)", tr="""
fr=La chance rend les lots LÉGENDAIRES, MYTHIQUES et LIMITÉS plus probables dans chaque caisse. Le lot le plus courant de la caisse devient moins fréquent.
es=La suerte hace más probables los premios LEGENDARIOS, MÍTICOS y LIMITADOS en cada caja. El premio más común de la caja sale menos.
pt=A sorte deixa os prêmios LENDÁRIOS, MÍTICOS e LIMITADOS mais prováveis em cada caixa. O prêmio mais comum da caixa sai menos.
de=Glück macht LEGENDÄRE, MYTHISCHE und LIMITIERTE Preise in jeder Kiste wahrscheinlicher. Der häufigste Preis der Kiste kommt dafür seltener.
it=La fortuna rende più probabili i premi LEGGENDARI, MITICI e LIMITATI in ogni cassa. Il premio più comune della cassa esce meno.
pl=Szczęście zwiększa szansę na nagrody LEGENDARNE, MITYCZNE i LIMITOWANE w każdej skrzyni. Najczęstsza nagroda ze skrzyni wypada rzadziej.
tr=Şans, her sandıkta EFSANEVİ, MİTİK ve SINIRLI ödüllerin çıkma ihtimalini artırır. Sandığın en yaygın ödülü ise daha az çıkar.
ru=Удача повышает шанс выпадения ЛЕГЕНДАРНЫХ, МИФИЧЕСКИХ и ЛИМИТИРОВАННЫХ призов в каждом кейсе. Самый обычный приз кейса выпадает реже.
id=Hoki membuat hadiah LEGENDARIS, MITIS, dan TERBATAS lebih mudah didapat di setiap peti. Hadiah paling umum di peti jadi lebih jarang.
vi=May mắn giúp dễ ra phần thưởng HUYỀN THOẠI, THẦN THOẠI và GIỚI HẠN hơn trong mỗi rương. Phần thưởng phổ biến nhất của rương sẽ ít ra hơn.
th=โชคช่วยให้ได้ของรางวัลระดับตำนาน มิธิค และลิมิเต็ดง่ายขึ้นในทุกกล่อง ส่วนของรางวัลที่พบบ่อยที่สุดในกล่องจะออกน้อยลง
ja=運が高いと、どのクレートでもレジェンド・ミシック・限定の景品が出やすくなるよ。そのかわり、クレートでいちばん出やすい景品は出にくくなるよ。
ko=행운은 모든 상자에서 전설, 신화, 한정 보상이 나올 확률을 높여 줘요. 대신 상자에서 가장 흔한 보상은 덜 나와요.
zh-cn=幸运会让每个箱子里的传说、神话和限量奖品更容易出现。该箱子里最常见的奖品则会变少。
zh-tw=幸運會讓每個箱子裡的傳說、神話和限量獎品更容易出現。該箱子裡最常見的獎品則會變少。"""),
    K(LUCK, "{1}: FOREVER!", B + ":688 ligne verte de la fiche DETAILS de la formule permanente, ex. « 1.5X LUCK: FOREVER! »",
      40, note="{1} = « 1.5X LUCK » (traduit) ; même mot que « FOREVER! »", tr="""
fr={1} : À VIE !
es={1}: ¡PARA SIEMPRE!
pt={1}: PARA SEMPRE!
de={1}: FÜR IMMER!
it={1}: PER SEMPRE!
pl={1}: NA ZAWSZE!
tr={1}: SONSUZA DEK!
ru={1}: НАВСЕГДА!
id={1}: SELAMANYA!
vi={1}: VĨNH VIỄN!
th={1}: ถาวร!
ja={1}：永久！
ko={1}: 영구!
zh-cn={1}：永久！
zh-tw={1}：永久！"""),
    K(LUCK, "{1} for {2}. The timer keeps running when you are offline.", B + ":690 ligne verte de la fiche DETAILS d'une formule temporaire, ex. « 2X LUCK for 3 HOURS. The timer keeps... »",
      80, note="{1} = « 2X LUCK » et {2} = « 3 HOURS » / « 1 DAY » / « 3 DAYS » (traduits) ; on peut changer l'ordre {1}/{2}", tr="""
fr={1} pendant {2}. Le temps continue de défiler quand tu es hors ligne.
es={1} durante {2}. El tiempo sigue corriendo aunque estés desconectado.
pt={1} por {2}. O tempo continua correndo mesmo se você estiver offline.
de={1} für {2}. Die Zeit läuft auch weiter, wenn du offline bist.
it={1} per {2}. Il tempo scorre anche quando sei offline.
pl={1} na {2}. Czas płynie dalej, także gdy jesteś offline.
tr={2} boyunca {1}. Çevrimdışıyken de süre işlemeye devam eder.
ru={1} на {2}. Время идёт, даже когда ты не в игре.
id={1} selama {2}. Waktunya tetap berjalan saat kamu offline.
vi={1} trong {2}. Thời gian vẫn chạy khi bạn offline.
th={1} นาน {2} เวลายังเดินต่อแม้คุณออฟไลน์
ja={2}の間、{1}。オフラインの間も時間は進むよ。
ko={2} 동안 {1}. 오프라인일 때도 시간은 계속 흘러가요.
zh-cn={1}，持续 {2}。离线时计时也不会停止。
zh-tw={1}，持續 {2}。離線時計時也不會停止。"""),
    K(LUCK, "Buying more time adds to the time left (30 days max).", B + ":691 ligne grise de la fiche DETAILS (seulement s'il reste du temps de luck)",
      70, note="paragraphe", tr="""
fr=Acheter plus de temps s'ajoute au temps restant (30 jours max).
es=Comprar más tiempo se suma al tiempo restante (máx. 30 días).
pt=Comprar mais tempo soma ao tempo restante (máx. 30 dias).
de=Weitere Zeit wird zur Restzeit addiert (max. 30 Tage).
it=Comprare altro tempo si somma a quello rimasto (max 30 giorni).
pl=Dokupiony czas dodaje się do pozostałego (maks. 30 dni).
tr=Satın aldığın süre kalan süreye eklenir (en fazla 30 gün).
ru=Купленное время прибавляется к оставшемуся (максимум 30 дней).
id=Waktu tambahan yang dibeli akan ditambahkan ke sisa waktu (maks. 30 hari).
vi=Mua thêm thời gian sẽ được cộng vào thời gian còn lại (tối đa 30 ngày).
th=เวลาที่ซื้อเพิ่มจะบวกเข้ากับเวลาที่เหลือ (สูงสุด 30 วัน)
ja=時間を買い足すと、残り時間に加算されるよ（最大30日）。
ko=시간을 더 구매하면 남은 시간에 더해져요 (최대 30일).
zh-cn=再次购买会累加到剩余时间中（最长 30 天）。
zh-tw=再次購買會累加到剩餘時間中（最長 30 天）。"""),
    K(LUCK, "You already have {1}. Lucks do not add up: the strongest one is used.", B + ":694 ligne dorée de la fiche DETAILS quand on a déjà une luck",
      80, note="{1} = « 2X LUCK » / « 1.5X LUCK » (traduit)", tr="""
fr=Tu as déjà {1}. Les chances ne s'additionnent pas : la plus forte est utilisée.
es=Ya tienes {1}. Las suertes no se suman: se usa la más fuerte.
pt=Você já tem {1}. As sortes não se somam: vale a mais forte.
de=Du hast schon {1}. Glücksboni addieren sich nicht: der stärkste zählt.
it=Hai già {1}. Le fortune non si sommano: vale la più forte.
pl=Masz już {1}. Szczęścia się nie sumują: działa to najsilniejsze.
tr=Zaten {1} sahipsin. Şanslar birleşmez: en güçlüsü kullanılır.
ru=У тебя уже есть {1}. Удачи не суммируются: работает самая сильная.
id=Kamu sudah punya {1}. Hoki tidak menumpuk: yang terkuat yang dipakai.
vi=Bạn đã có {1}. May mắn không cộng dồn: dùng loại mạnh nhất.
th=คุณมี {1} อยู่แล้ว โชคไม่ซ้อนกัน: ระบบใช้อันที่แรงที่สุด
ja=すでに{1}があるよ。運は重ならず、いちばん強いものが使われるよ。
ko=이미 {1}이(가) 있어요. 행운은 중첩되지 않고 가장 강한 것만 적용돼요.
zh-cn=你已拥有 {1}。幸运不会叠加，只会使用最强的一个。
zh-tw=你已擁有 {1}。幸運不會疊加，只會使用最強的一個。"""),
    K(LUCK, "Lucks do not add up: the strongest one is used.", B + ":696 ligne grise de la fiche DETAILS quand on n'a pas de luck",
      60, note="paragraphe", tr="""
fr=Les chances ne s'additionnent pas : la plus forte est utilisée.
es=Las suertes no se suman: se usa la más fuerte.
pt=As sortes não se somam: vale a mais forte.
de=Glücksboni addieren sich nicht: der stärkste zählt.
it=Le fortune non si sommano: vale la più forte.
pl=Szczęścia się nie sumują: działa to najsilniejsze.
tr=Şanslar birleşmez: en güçlüsü kullanılır.
ru=Удачи не суммируются: работает самая сильная.
id=Hoki tidak menumpuk: yang terkuat yang dipakai.
vi=May mắn không cộng dồn: dùng loại mạnh nhất.
th=โชคไม่ซ้อนกัน: ระบบใช้อันที่แรงที่สุด
ja=運は重ならず、いちばん強いものが使われるよ。
ko=행운은 중첩되지 않고 가장 강한 것만 적용돼요.
zh-cn=幸运不会叠加，只会使用最强的一个。
zh-tw=幸運不會疊加，只會使用最強的一個。"""),
    K(LUCK, "Your luck now: {1} (already counted in the crate odds).", B + ":699 ligne verte de la fiche DETAILS (luck active)",
      80, note="{1} = « 2X LUCK » (traduit) ; ODDS = les chances des caisses", tr="""
fr=Ta chance actuelle : {1} (déjà comptée dans les chances des caisses).
es=Tu suerte ahora: {1} (ya incluida en las probabilidades de las cajas).
pt=Sua sorte agora: {1} (já incluída nas chances das caixas).
de=Dein Glück jetzt: {1} (schon in den Kisten-Chancen eingerechnet).
it=La tua fortuna ora: {1} (già inclusa nelle probabilità delle casse).
pl=Twoje szczęście teraz: {1} (już wliczone w szanse skrzyń).
tr=Şu anki şansın: {1} (sandık oranlarına zaten dahil).
ru=Твоя удача сейчас: {1} (уже учтена в шансах кейсов).
id=Hokimu sekarang: {1} (sudah dihitung di peluang peti).
vi=May mắn hiện tại: {1} (đã tính vào tỉ lệ của rương).
th=โชคของคุณตอนนี้: {1} (รวมในอัตราของกล่องแล้ว)
ja=今の運：{1}（クレートの確率にもう反映済み）。
ko=현재 행운: {1} (상자 확률에 이미 반영됨).
zh-cn=你当前的幸运：{1}（已计入箱子概率）。
zh-tw=你目前的幸運：{1}（已計入箱子機率）。"""),
    K(LUCK, "Inside a rarity, every item has the same chance. Odds are rounded: they add up to 100% in every crate.", B + ":726 note en bas de la fiche DETAILS",
      130, note="paragraphe (retour à la ligne automatique)", tr="""
fr=Dans une même rareté, chaque objet a la même chance. Les chances sont arrondies : elles font 100 % dans chaque caisse.
es=Dentro de una rareza, todos los objetos tienen la misma probabilidad. Los porcentajes están redondeados: suman 100 % en cada caja.
pt=Dentro de uma raridade, todos os itens têm a mesma chance. As chances são arredondadas: somam 100% em cada caixa.
de=Innerhalb einer Seltenheit hat jedes Item die gleiche Chance. Die Werte sind gerundet: In jeder Kiste ergeben sie 100 %.
it=All'interno di una rarità ogni oggetto ha la stessa probabilità. Le percentuali sono arrotondate: fanno 100% in ogni cassa.
pl=W obrębie rzadkości każdy przedmiot ma tę samą szansę. Szanse są zaokrąglone: w każdej skrzyni dają razem 100%.
tr=Aynı nadirlikteki her eşyanın çıkma şansı eşittir. Oranlar yuvarlanmıştır: her sandıkta toplam %100 eder.
ru=Внутри одной редкости у всех предметов одинаковый шанс. Шансы округлены: в каждом кейсе они дают 100%.
id=Dalam satu kelangkaan, setiap item punya peluang yang sama. Angka dibulatkan: totalnya 100% di setiap peti.
vi=Trong cùng một độ hiếm, mọi vật phẩm có tỉ lệ như nhau. Tỉ lệ đã được làm tròn: tổng là 100% ở mỗi rương.
th=ไอเท็มในความหายากเดียวกันมีโอกาสเท่ากัน ตัวเลขถูกปัดเศษ รวมกันได้ 100% ในทุกกล่อง
ja=同じレア度の中なら、どのアイテムも確率は同じ。確率は丸めてあり、どのクレートも合計100%になるよ。
ko=같은 등급 안에서는 모든 아이템의 확률이 같아요. 확률은 반올림되어 있고, 상자마다 합이 100%예요.
zh-cn=同一稀有度内，每件物品的概率相同。概率经过四舍五入，每个箱子合计 100%。
zh-tw=同一稀有度內，每件物品的機率相同。機率經過四捨五入，每個箱子合計 100%。"""),
    K(LUCK, "With your {1} (already counted)", "ClientLobby/Boutique:816 ligne verte sous « {caisse}  -  ODDS » dans la fiche d'achat d'une caisse (luck active)",
      40, note="{1} = « 2X LUCK » (traduit) ; ligne de 20 px, la taille rétrécit si trop long", tr="""
fr=Avec ta {1} (déjà comptée)
es=Con tu {1} (ya incluida)
pt=Com a sua {1} (já incluída)
de=Mit deinem {1} (schon eingerechnet)
it=Con la tua {1} (già inclusa)
pl=Z Twoim {1} (już wliczone)
tr={1} ile (zaten dahil)
ru=С твоей {1} (уже учтено)
id=Dengan {1} milikmu (sudah dihitung)
vi=Với {1} của bạn (đã tính)
th=ด้วย {1} ของคุณ (รวมแล้ว)
ja=あなたの{1}（反映済み）
ko=내 {1} (이미 반영됨)
zh-cn=含你的 {1}（已计入）
zh-tw=含你的 {1}（已計入）"""),
    K(LUCK, "In every crate you open, forever!", B + ":879 texte de la carte large de la formule permanente",
      44, note="texte blanc de 16 px dans la carte du milieu (3 lignes max)", tr="""
fr=Dans chaque caisse que tu ouvres, à vie !
es=En cada caja que abras, ¡para siempre!
pt=Em toda caixa que você abrir, para sempre!
de=In jeder Kiste, die du öffnest – für immer!
it=In ogni cassa che apri, per sempre!
pl=W każdej otwieranej skrzyni, na zawsze!
tr=Açtığın her sandıkta, sonsuza dek!
ru=В каждом кейсе, который ты откроешь, навсегда!
id=Di setiap peti yang kamu buka, selamanya!
vi=Ở mọi rương bạn mở, vĩnh viễn!
th=ในทุกกล่องที่คุณเปิด ตลอดไป!
ja=開けるクレートすべてで、ずっと！
ko=여는 모든 상자에서 영원히!
zh-cn=你开的每个箱子都有效，永久！
zh-tw=你開的每個箱子都有效，永久！"""),
    K(LUCK, "No luck for sale right now.", B + ":913 page LUCK quand aucune formule n'est en vente",
      44, note="message centré, une ligne ou deux", tr="""
fr=Aucune chance en vente pour le moment.
es=No hay suerte a la venta ahora mismo.
pt=Nenhuma sorte à venda no momento.
de=Gerade ist kein Glück im Angebot.
it=Nessuna fortuna in vendita al momento.
pl=Teraz nie ma szczęścia w sprzedaży.
tr=Şu anda satışta şans yok.
ru=Сейчас удача не продаётся.
id=Belum ada hoki yang dijual sekarang.
vi=Hiện chưa có may mắn nào được bán.
th=ตอนนี้ยังไม่มีโชควางขาย
ja=いまは運の販売はないよ。
ko=지금은 판매 중인 행운이 없어요.
zh-cn=目前没有出售的幸运。
zh-tw=目前沒有販售的幸運。"""),
    K(LUCK, "Better odds in every crate!", B + ":1125 sous-titre de la carte LUCK de l'accueil FEATURED",
      36, note="sous-titre court", tr="""
fr=De meilleures chances dans chaque caisse !
es=¡Mejores probabilidades en cada caja!
pt=Chances melhores em toda caixa!
de=Bessere Chancen in jeder Kiste!
it=Probabilità migliori in ogni cassa!
pl=Lepsze szanse w każdej skrzyni!
tr=Her sandıkta daha iyi oranlar!
ru=Больше шансов в каждом кейсе!
id=Peluang lebih bagus di setiap peti!
vi=Tỉ lệ tốt hơn ở mọi rương!
th=อัตราดีขึ้นในทุกกล่อง!
ja=どのクレートでも確率アップ！
ko=모든 상자에서 더 좋은 확률!
zh-cn=每个箱子的概率都更高！
zh-tw=每個箱子的機率都更高！"""),
    K(LUCK, "Better odds in every crate, from 3 hours to forever!", B + ":1041 sous-titre de la bannière LUCK de l'accueil FEATURED",
      60, note="sous-titre de la grande bannière (une ou deux lignes)", tr="""
fr=De meilleures chances dans chaque caisse, de 3 heures à vie !
es=¡Mejores probabilidades en cada caja, por 3 horas o para siempre!
pt=Chances melhores em toda caixa, por 3 horas ou para sempre!
de=Bessere Chancen in jeder Kiste, von 3 Stunden bis dauerhaft!
it=Probabilità migliori in ogni cassa, per 3 ore o per sempre!
pl=Lepsze szanse w każdej skrzyni, od 3 godzin po wieczność!
tr=Her sandıkta daha iyi oranlar, 3 saatten sonsuza dek!
ru=Больше шансов в каждом кейсе: от 3 часов и до навсегда!
id=Peluang lebih bagus di setiap peti, dari 3 jam sampai selamanya!
vi=Tỉ lệ tốt hơn ở mọi rương, từ 3 giờ đến vĩnh viễn!
th=อัตราดีขึ้นในทุกกล่อง ตั้งแต่ 3 ชั่วโมงไปจนถึงถาวร!
ja=3時間から永久まで、どのクレートでも確率アップ！
ko=3시간부터 영구까지, 모든 상자에서 더 좋은 확률!
zh-cn=每个箱子概率都更高，从 3 小时到永久！
zh-tw=每個箱子機率都更高，從 3 小時到永久！"""),
    K(LUCK, "Better odds for LEGENDARY and MYTHIC", "ClientLobby/LobbyBoutique3D:210 sous-titre de la vitrine 3D de la luck (écran de la boutique du lobby)",
      44, note="écran 3D de la boutique ; LEGENDARY / MYTHIC = les noms de rareté de la langue", tr="""
fr=Meilleures chances de LÉGENDAIRE et MYTHIQUE
es=Mejores probabilidades de LEGENDARIO y MÍTICO
pt=Mais chances de LENDÁRIO e MÍTICO
de=Bessere Chancen auf LEGENDÄR und MYTHISCH
it=Più probabilità di LEGGENDARIO e MITICO
pl=Większa szansa na LEGENDARNY i MITYCZNY
tr=EFSANEVİ ve MİTİK için daha iyi oranlar
ru=Больше шансов на ЛЕГЕНДАРНЫЙ и МИФИЧЕСКИЙ
id=Peluang lebih besar dapat LEGENDARIS dan MITIS
vi=Dễ ra HUYỀN THOẠI và THẦN THOẠI hơn
th=โอกาสได้ตำนานและมิธิคมากขึ้น
ja=レジェンドとミシックが出やすくなる
ko=전설과 신화가 나올 확률이 높아져요
zh-cn=传说和神话的概率更高
zh-tw=傳說和神話的機率更高"""),
    K(LUCK, "Your luck has ended", "ClientLobby/Boutique:1726 ; ClientLobby/Caisses:1488 message rapide quand la luck temporaire se termine (dans le lobby)",
      36, note="toast (une ligne)", tr="""
fr=Ta chance est terminée
es=Tu suerte ha terminado
pt=Sua sorte acabou
de=Dein Glück ist vorbei
it=La tua fortuna è finita
pl=Twoje szczęście się skończyło
tr=Şansın sona erdi
ru=Твоя удача закончилась
id=Hokimu sudah habis
vi=May mắn của bạn đã hết
th=โชคของคุณหมดแล้ว
ja=運の効果が終わったよ
ko=행운이 끝났어요
zh-cn=你的幸运已结束
zh-tw=你的幸運已結束"""),
    K(LUCK, "You already have the most luck time (30 days)", "ClientLobby/Etat:220 message rapide quand on achète de la luck alors qu'on a déjà 30 jours",
      54, note="toast (une ligne ou deux)", tr="""
fr=Tu as déjà le maximum de temps de chance (30 jours)
es=Ya tienes el máximo de tiempo de suerte (30 días)
pt=Você já tem o máximo de tempo de sorte (30 dias)
de=Du hast schon die maximale Glückszeit (30 Tage)
it=Hai già il massimo del tempo di fortuna (30 giorni)
pl=Masz już maksymalny czas szczęścia (30 dni)
tr=Zaten en fazla şans süresine sahipsin (30 gün)
ru=У тебя уже максимум времени удачи (30 дней)
id=Kamu sudah punya waktu hoki maksimal (30 hari)
vi=Bạn đã có thời gian may mắn tối đa (30 ngày)
th=คุณมีเวลาโชคสูงสุดแล้ว (30 วัน)
ja=運の時間はもう最大だよ（30日）
ko=행운 시간이 이미 최대예요 (30일)
zh-cn=你的幸运时间已达上限（30 天）
zh-tw=你的幸運時間已達上限（30 天）"""),
    K(LUCK, "POPULAR", B + ":811 pastille rouge sur la carte de la formule 3 jours (onglet LUCK)",
      12, note="pastille courte posée sur le bord de la carte", tr="""
fr=POPULAIRE
es=POPULAR
pt=POPULAR
de=BELIEBT
it=POPOLARE
pl=POPULARNE
tr=POPÜLER
ru=ПОПУЛЯРНО
id=POPULER
vi=PHỔ BIẾN
th=ยอดนิยม
ja=人気
ko=인기
zh-cn=热门
zh-tw=熱門"""),
    K(LUCK, "DETAILS", B + ":1049 petit bouton de la bannière LUCK de l'accueil FEATURED (ouvre la fiche des chances)",
      12, note="petit bouton", tr="""
fr=DÉTAILS
es=DETALLES
pt=DETALHES
de=DETAILS
it=DETTAGLI
pl=SZCZEGÓŁY
tr=DETAYLAR
ru=ДЕТАЛИ
id=DETAIL
vi=CHI TIẾT
th=รายละเอียด
ja=詳細
ko=자세히
zh-cn=详情
zh-tw=詳情"""),
    # --------------------------------------------------------------- durées
    K(DUREE, "FOREVER", B + ":843 titre doré de la carte de la formule permanente",
      14, note="même mot que « FOREVER! » sans le point d'exclamation", tr="""
fr=À VIE
es=PARA SIEMPRE
pt=PARA SEMPRE
de=FÜR IMMER
it=PER SEMPRE
pl=NA ZAWSZE
tr=SONSUZA DEK
ru=НАВСЕГДА
id=SELAMANYA
vi=VĨNH VIỄN
th=ถาวร
ja=永久
ko=영구
zh-cn=永久
zh-tw=永久"""),
    K(DUREE, "1 HOUR", "ClientLobby/Boutique:301 texteDuree : durée d'une formule de 1 heure (exacte)",
      12, note="durée ; sert aussi de {2} dans « {1} for {2}. The timer keeps running... »", tr="""
fr=1 HEURE
es=1 HORA
pt=1 HORA
de=1 STUNDE
it=1 ORA
pl=1 GODZINA
tr=1 SAAT
ru=1 ЧАС
id=1 JAM
vi=1 GIỜ
th=1 ชั่วโมง
ja=1時間
ko=1시간
zh-cn=1 小时
zh-tw=1 小時"""),
    K(DUREE, "3 HOURS", "ClientLobby/Boutique:301 texteDuree ; titre de la carte de formule (BoutiquePages:843) ; fiche DETAILS",
      12, note="durée de la formule de 3 heures ; sert aussi de {2} dans « {1} for {2}. The timer keeps running... »", tr="""
fr=3 HEURES
es=3 HORAS
pt=3 HORAS
de=3 STUNDEN
it=3 ORE
pl=3 GODZINY
tr=3 SAAT
ru=3 ЧАСА
id=3 JAM
vi=3 GIỜ
th=3 ชั่วโมง
ja=3時間
ko=3시간
zh-cn=3 小时
zh-tw=3 小時"""),
    K(DUREE, "1 DAY", "ClientLobby/Boutique:301 texteDuree : durée de la formule d'un jour",
      12, note="durée de la formule de 1 jour (24 h)", tr="""
fr=1 JOUR
es=1 DÍA
pt=1 DIA
de=1 TAG
it=1 GIORNO
pl=1 DZIEŃ
tr=1 GÜN
ru=1 ДЕНЬ
id=1 HARI
vi=1 NGÀY
th=1 วัน
ja=1日
ko=1일
zh-cn=1 天
zh-tw=1 天"""),
    K(DUREE, "3 DAYS", "ClientLobby/Boutique:301 texteDuree : durée de la formule de trois jours",
      12, note="durée de la formule de 3 jours", tr="""
fr=3 JOURS
es=3 DÍAS
pt=3 DIAS
de=3 TAGE
it=3 GIORNI
pl=3 DNI
tr=3 GÜN
ru=3 ДНЯ
id=3 HARI
vi=3 NGÀY
th=3 วัน
ja=3日
ko=3일
zh-cn=3 天
zh-tw=3 天"""),
    K(DUREE, "{#1} HOURS", "ClientLobby/Boutique:301 texteDuree : une autre durée en heures",
      14, note="modèle de secours pour un autre nombre d'heures (écrire « h » si le pluriel est compliqué)", tr="""
fr={#1} HEURES
es={#1} HORAS
pt={#1} HORAS
de={#1} STUNDEN
it={#1} ORE
pl={#1} GODZ.
tr={#1} SAAT
ru={#1} Ч
id={#1} JAM
vi={#1} GIỜ
th={#1} ชั่วโมง
ja={#1}時間
ko={#1}시간
zh-cn={#1} 小时
zh-tw={#1} 小時"""),
    K(DUREE, "{#1} DAYS", "ClientLobby/Boutique:301 texteDuree : une autre durée en jours",
      14, note="modèle de secours pour un autre nombre de jours", tr="""
fr={#1} JOURS
es={#1} DÍAS
pt={#1} DIAS
de={#1} TAGE
it={#1} GIORNI
pl={#1} DNI
tr={#1} GÜN
ru={#1} ДН.
id={#1} HARI
vi={#1} NGÀY
th={#1} วัน
ja={#1}日
ko={#1}일
zh-cn={#1} 天
zh-tw={#1} 天"""),
    K(DUREE, "{#1} MIN", "ClientLobby/Boutique:301 texteDuree : une durée en minutes (secours)",
      14, note="modèle de secours : minutes", tr="""
fr={#1} MIN
es={#1} MIN
pt={#1} MIN
de={#1} MIN
it={#1} MIN
pl={#1} MIN
tr={#1} DK
ru={#1} МИН
id={#1} MNT
vi={#1} PHÚT
th={#1} นาที
ja={#1}分
ko={#1}분
zh-cn={#1} 分钟
zh-tw={#1} 分鐘"""),
    # --------------------------------------------------------------- noms des produits (Roblox) : mixtes (« You got: ») puis MAJUSCULES (titre de la fiche)
    K(DUREE, "2X Luck - 3 Hours", "LobbyCommun:507 nom du produit ; « You got: {1} » ; lignes de l'écran 3D de la boutique ; carte d'achat",
      28, note="nom du produit (en minuscules/mixte) : même mots que « 2X LUCK » et « 3 HOURS »", tr="""
fr=Chance X2 - 3 heures
es=Suerte X2 - 3 horas
pt=Sorte X2 - 3 horas
de=X2 Glück - 3 Stunden
it=Fortuna X2 - 3 ore
pl=X2 szczęścia - 3 godziny
tr=X2 Şans - 3 saat
ru=Удача X2 - 3 часа
id=X2 Hoki - 3 jam
vi=May mắn X2 - 3 giờ
th=โชค X2 - 3 ชั่วโมง
ja=運2倍 - 3時間
ko=행운 2배 - 3시간
zh-cn=幸运 X2 - 3 小时
zh-tw=幸運 X2 - 3 小時"""),
    K(DUREE, "2X Luck - 1 Day", "LobbyCommun:509 nom du produit ; « You got: {1} » ; écran 3D de la boutique",
      28, note="nom du produit (mixte)", tr="""
fr=Chance X2 - 1 jour
es=Suerte X2 - 1 día
pt=Sorte X2 - 1 dia
de=X2 Glück - 1 Tag
it=Fortuna X2 - 1 giorno
pl=X2 szczęścia - 1 dzień
tr=X2 Şans - 1 gün
ru=Удача X2 - 1 день
id=X2 Hoki - 1 hari
vi=May mắn X2 - 1 ngày
th=โชค X2 - 1 วัน
ja=運2倍 - 1日
ko=행운 2배 - 1일
zh-cn=幸运 X2 - 1 天
zh-tw=幸運 X2 - 1 天"""),
    K(DUREE, "2X Luck - 3 Days", "LobbyCommun:511 nom du produit ; « You got: {1} » ; écran 3D de la boutique",
      28, note="nom du produit (mixte)", tr="""
fr=Chance X2 - 3 jours
es=Suerte X2 - 3 días
pt=Sorte X2 - 3 dias
de=X2 Glück - 3 Tage
it=Fortuna X2 - 3 giorni
pl=X2 szczęścia - 3 dni
tr=X2 Şans - 3 gün
ru=Удача X2 - 3 дня
id=X2 Hoki - 3 hari
vi=May mắn X2 - 3 ngày
th=โชค X2 - 3 วัน
ja=運2倍 - 3日
ko=행운 2배 - 3일
zh-cn=幸运 X2 - 3 天
zh-tw=幸運 X2 - 3 天"""),
    K(DUREE, "1.5X Luck - Forever", "LobbyCommun:512 nom du produit ; « You got: {1} » ; écran 3D de la boutique",
      28, note="nom du produit (mixte)", tr="""
fr=Chance X1,5 - À vie
es=Suerte X1,5 - Para siempre
pt=Sorte X1,5 - Para sempre
de=X1,5 Glück - Für immer
it=Fortuna X1,5 - Per sempre
pl=X1,5 szczęścia - Na zawsze
tr=X1,5 Şans - Sonsuza dek
ru=Удача X1,5 - Навсегда
id=X1,5 Hoki - Selamanya
vi=May mắn X1,5 - Vĩnh viễn
th=โชค X1.5 - ถาวร
ja=運1.5倍 - 永久
ko=행운 1.5배 - 영구
zh-cn=幸运 X1.5 - 永久
zh-tw=幸運 X1.5 - 永久"""),
    K(DUREE, "2X LUCK - 3 HOURS", B + ":668 titre de la fiche DETAILS (nom du produit en MAJUSCULES) ; texte de bouton",
      28, note="même nom en MAJUSCULES", tr="""
fr=CHANCE X2 - 3 HEURES
es=SUERTE X2 - 3 HORAS
pt=SORTE X2 - 3 HORAS
de=X2 GLÜCK - 3 STUNDEN
it=FORTUNA X2 - 3 ORE
pl=X2 SZCZĘŚCIA - 3 GODZINY
tr=X2 ŞANS - 3 SAAT
ru=УДАЧА X2 - 3 ЧАСА
id=X2 HOKI - 3 JAM
vi=MAY MẮN X2 - 3 GIỜ
th=โชค X2 - 3 ชั่วโมง
ja=運2倍 - 3時間
ko=행운 2배 - 3시간
zh-cn=幸运 X2 - 3 小时
zh-tw=幸運 X2 - 3 小時"""),
    K(DUREE, "2X LUCK - 1 DAY", B + ":668 titre de la fiche DETAILS (nom du produit en MAJUSCULES)",
      28, note="même nom en MAJUSCULES", tr="""
fr=CHANCE X2 - 1 JOUR
es=SUERTE X2 - 1 DÍA
pt=SORTE X2 - 1 DIA
de=X2 GLÜCK - 1 TAG
it=FORTUNA X2 - 1 GIORNO
pl=X2 SZCZĘŚCIA - 1 DZIEŃ
tr=X2 ŞANS - 1 GÜN
ru=УДАЧА X2 - 1 ДЕНЬ
id=X2 HOKI - 1 HARI
vi=MAY MẮN X2 - 1 NGÀY
th=โชค X2 - 1 วัน
ja=運2倍 - 1日
ko=행운 2배 - 1일
zh-cn=幸运 X2 - 1 天
zh-tw=幸運 X2 - 1 天"""),
    K(DUREE, "2X LUCK - 3 DAYS", B + ":668 titre de la fiche DETAILS (nom du produit en MAJUSCULES)",
      28, note="même nom en MAJUSCULES", tr="""
fr=CHANCE X2 - 3 JOURS
es=SUERTE X2 - 3 DÍAS
pt=SORTE X2 - 3 DIAS
de=X2 GLÜCK - 3 TAGE
it=FORTUNA X2 - 3 GIORNI
pl=X2 SZCZĘŚCIA - 3 DNI
tr=X2 ŞANS - 3 GÜN
ru=УДАЧА X2 - 3 ДНЯ
id=X2 HOKI - 3 HARI
vi=MAY MẮN X2 - 3 NGÀY
th=โชค X2 - 3 วัน
ja=運2倍 - 3日
ko=행운 2배 - 3일
zh-cn=幸运 X2 - 3 天
zh-tw=幸運 X2 - 3 天"""),
    K(DUREE, "1.5X LUCK - FOREVER", B + ":668 titre de la fiche DETAILS (nom du produit en MAJUSCULES)",
      28, note="même nom en MAJUSCULES", tr="""
fr=CHANCE X1,5 - À VIE
es=SUERTE X1,5 - PARA SIEMPRE
pt=SORTE X1,5 - PARA SEMPRE
de=X1,5 GLÜCK - FÜR IMMER
it=FORTUNA X1,5 - PER SEMPRE
pl=X1,5 SZCZĘŚCIA - NA ZAWSZE
tr=X1,5 ŞANS - SONSUZA DEK
ru=УДАЧА X1,5 - НАВСЕГДА
id=X1,5 HOKI - SELAMANYA
vi=MAY MẮN X1,5 - VĨNH VIỄN
th=โชค X1.5 - ถาวร
ja=運1.5倍 - 永久
ko=행운 1.5배 - 영구
zh-cn=幸运 X1.5 - 永久
zh-tw=幸運 X1.5 - 永久"""),
]
