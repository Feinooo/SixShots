# -*- coding: utf-8 -*-
"""LOBBY v5 (2026-12-13) : COULEURS de skin (10 R$), VIP, accueil FEATURED, podium, bandeau de luck de l'ouverture."""
from kit_donnees import K

COULEURS = "couleurs"
VIP = "vip"
PODIUM = "podium"
OUVERTURE = "ouverture5"
ORDRE_GROUPES = [COULEURS, VIP, PODIUM, OUVERTURE]
TITRES_GROUPES = {
    COULEURS: "COULEURS de skin à 10 R$ (onglet COLORS, inventaire, vitrine, écran 3D de la boutique)",
    VIP: "VIP, accueil FEATURED, rail de la boutique, pass (Boutique, BoutiquePages)",
    PODIUM: "podium du lobby (enseigne CHAMPIONS : LobbyPodium)",
    OUVERTURE: "bandeau de luck de l'ouverture des caisses (OuvertureOutils : peut encore changer)",
}

B = "ClientLobby/BoutiquePages"
NOUVEAUX = [
    # --------------------------------------------------------------- COULEURS
    K(COULEURS, "COLORS", "ClientLobby/Boutique:66 onglet COLORS du rail ; BoutiquePages:1111 titre de la carte de l'accueil FEATURED",
      12, note="1 mot : les couleurs (des skins)", tr="""
fr=COULEURS
es=COLORES
pt=CORES
de=FARBEN
it=COLORI
pl=KOLORY
tr=RENKLER
ru=ЦВЕТА
id=WARNA
vi=MÀU
th=สี
ja=カラー
ko=색상
zh-cn=颜色
zh-tw=顏色"""),
    K(COULEURS, "NEW COLORS", B + ":1080 titre de la bannière COLORS de l'accueil FEATURED",
      18, note="titre de bannière (une ligne)", tr="""
fr=NOUVELLES COULEURS
es=COLORES NUEVOS
pt=CORES NOVAS
de=NEUE FARBEN
it=NUOVI COLORI
pl=NOWE KOLORY
tr=YENİ RENKLER
ru=НОВЫЕ ЦВЕТА
id=WARNA BARU
vi=MÀU MỚI
th=สีใหม่
ja=新カラー
ko=새 색상
zh-cn=新颜色
zh-tw=新顏色"""),
    K(COULEURS, "SEE COLORS", B + ":1081,1111 bouton de la bannière / de la carte COLORS de l'accueil FEATURED",
      16, note="même vocabulaire que « SEE CRATES »", tr="""
fr=VOIR LES COULEURS
es=VER COLORES
pt=VER CORES
de=FARBEN ANSEHEN
it=VEDI COLORI
pl=ZOBACZ KOLORY
tr=RENKLERE BAK
ru=К ЦВЕТАМ
id=LIHAT WARNA
vi=XEM MÀU
th=ดูสี
ja=カラーを見る
ko=색상 보기
zh-cn=查看颜色
zh-tw=查看顏色"""),
    K(COULEURS, "New colors for your skins!", B + ":1080,1111 sous-titre de la bannière / de la carte COLORS de l'accueil FEATURED",
      40, note="sous-titre court ; skin = même mot que dans le reste du jeu", tr="""
fr=De nouvelles couleurs pour tes skins !
es=¡Nuevos colores para tus skins!
pt=Novas cores para as suas skins!
de=Neue Farben für deine Skins!
it=Nuovi colori per le tue skin!
pl=Nowe kolory dla Twoich skinów!
tr=Skinlerin için yeni renkler!
ru=Новые цвета для твоих скинов!
id=Warna baru untuk skin-mu!
vi=Màu mới cho skin của bạn!
th=สีใหม่สำหรับสกินของคุณ!
ja=スキンの新カラーが登場！
ko=스킨의 새로운 색상!
zh-cn=为你的皮肤带来新颜色！
zh-tw=為你的造型帶來新顏色！"""),
    K(COULEURS, "New colors for your skins! You need the base skin first.", B + ":561 ligne d'introduction en haut de la page COLORS",
      80, note="même début que la clé précédente + une phrase ; ligne de 18 px, une ou deux lignes", tr="""
fr=De nouvelles couleurs pour tes skins ! Il te faut d'abord le skin de base.
es=¡Nuevos colores para tus skins! Primero necesitas el skin base.
pt=Novas cores para as suas skins! Antes você precisa da skin base.
de=Neue Farben für deine Skins! Du brauchst zuerst den Basis-Skin.
it=Nuovi colori per le tue skin! Prima ti serve la skin base.
pl=Nowe kolory dla Twoich skinów! Najpierw potrzebujesz skina bazowego.
tr=Skinlerin için yeni renkler! Önce temel skine ihtiyacın var.
ru=Новые цвета для твоих скинов! Сначала нужен базовый скин.
id=Warna baru untuk skin-mu! Kamu butuh skin dasarnya dulu.
vi=Màu mới cho skin của bạn! Bạn cần có skin gốc trước.
th=สีใหม่สำหรับสกินของคุณ! ต้องมีสกินหลักก่อนนะ
ja=スキンの新カラーが登場！先にベースのスキンが必要だよ。
ko=스킨의 새로운 색상! 먼저 기본 스킨이 필요해요.
zh-cn=为你的皮肤带来新颜色！你需要先拥有基础皮肤。
zh-tw=為你的造型帶來新顏色！你需要先擁有基礎造型。"""),
    K(COULEURS, "BASE SKIN", B + ":532 étiquette sur l'aperçu du skin de base dans une carte COLORS",
      14, note="petite étiquette posée sur l'aperçu du skin de base (celui qu'il faut avoir avant d'acheter la couleur)", tr="""
fr=SKIN DE BASE
es=SKIN BASE
pt=SKIN BASE
de=BASIS-SKIN
it=SKIN BASE
pl=SKIN BAZOWY
tr=TEMEL SKİN
ru=БАЗОВЫЙ СКИН
id=SKIN DASAR
vi=SKIN GỐC
th=สกินหลัก
ja=ベース
ko=기본 스킨
zh-cn=基础皮肤
zh-tw=基礎造型"""),
    K(COULEURS, "GET {1} FIRST", B + ":446,500 bouton bleu d'une carte COLORS quand on n'a pas le skin de base, ex. « GET RGX CYBER FIRST » ; titre de la fenêtre de confirmation",
      28, note="{1} = nom du skin de base (jamais traduit) ; bouton ~200 px, la taille rétrécit si trop long", tr="""
fr=PRENDS D'ABORD {1}
es=CONSIGUE {1} PRIMERO
pt=PEGUE {1} PRIMEIRO
de=HOL DIR ZUERST {1}
it=PRENDI PRIMA {1}
pl=NAJPIERW {1}
tr=ÖNCE {1} AL
ru=СНАЧАЛА ПОЛУЧИ {1}
id=DAPATKAN {1} DULU
vi=LẤY {1} TRƯỚC
th=รับ {1} ก่อน
ja=先に{1}を入手
ko=먼저 {1} 획득
zh-cn=先获得 {1}
zh-tw=先取得 {1}"""),
    K(COULEURS, "GET IT FIRST", B + ":500 secours de « GET {1} FIRST » quand le skin de base est inconnu (très rare)",
      28, note="secours très rare", tr="""
fr=PRENDS-LE D'ABORD
es=CONSÍGUELO PRIMERO
pt=PEGUE PRIMEIRO
de=HOL ES DIR ZUERST
it=PRENDILO PRIMA
pl=NAJPIERW ZDOBĄDŹ
tr=ÖNCE ONU AL
ru=СНАЧАЛА ПОЛУЧИ ЕГО
id=DAPATKAN DULU
vi=LẤY TRƯỚC
th=รับก่อน
ja=先に入手しよう
ko=먼저 획득
zh-cn=先获得
zh-tw=先取得"""),
    K(COULEURS, "Get {1} first", "ServerScriptService/Economie:1105,1228 message du serveur (achat d'une couleur sans le skin de base) ; ClientLobby/LobbyBoutique3D:257 ligne sous la couleur dans l'écran 3D de la boutique",
      44, note="{1} = nom du skin de base (jamais traduit) ou « the base skin » (clé séparée) ; message rapide d'une ligne", tr="""
fr=Prends d'abord {1}
es=Consigue {1} primero
pt=Pegue {1} primeiro
de=Hol dir zuerst {1}
it=Prendi prima {1}
pl=Najpierw zdobądź {1}
tr=Önce {1} al
ru=Сначала получи {1}
id=Dapatkan {1} dulu
vi=Hãy lấy {1} trước
th=รับ {1} ก่อน
ja=先に{1}を手に入れよう
ko=먼저 {1}을(를) 얻으세요
zh-cn=请先获得 {1}
zh-tw=請先取得 {1}"""),
    K(COULEURS, "Get {1} to use it", B + ":508 ligne en bas d'une carte COLORS quand on n'a pas le skin de base",
      44, note="{1} = nom du skin de base (jamais traduit) ou « the base skin » ; « it » = la couleur", tr="""
fr=Prends {1} pour l'utiliser
es=Consigue {1} para usarlo
pt=Pegue {1} para usar
de=Hol dir {1}, um es zu nutzen
it=Prendi {1} per usarlo
pl=Zdobądź {1}, aby użyć
tr=Kullanmak için {1} al
ru=Получи {1}, чтобы использовать
id=Dapatkan {1} untuk memakainya
vi=Lấy {1} để dùng
th=รับ {1} เพื่อใช้งาน
ja={1}を手に入れて使おう
ko={1}을(를) 얻어서 사용하세요
zh-cn=获得 {1} 即可使用
zh-tw=取得 {1} 即可使用"""),
    K(COULEURS, "the base skin", "ServerScriptService/Economie:1105,1228 ; ClientLobby/BoutiquePages:508 : remplace {1} dans « Get {1} first » / « Get {1} to use it » quand le nom du skin de base est inconnu",
      24, note="groupe nominal (« le skin de base ») qui va à la place d'un nom de skin dans « Get {1} first » : écrire la forme qui convient à la phrase (accusatif, etc.)", tr="""
fr=le skin de base
es=el skin base
pt=a skin base
de=den Basis-Skin
it=la skin base
pl=skina bazowego
tr=temel skin
ru=базовый скин
id=skin dasar
vi=skin gốc
th=สกินหลัก
ja=ベーススキン
ko=기본 스킨
zh-cn=基础皮肤
zh-tw=基礎造型"""),
    K(COULEURS, "COMING SOON", B + ":503 bouton gris d'une carte COLORS dont la couleur n'est pas encore en vente",
      18, note="même sens que « Coming soon » (message du serveur)", tr="""
fr=BIENTÔT
es=PRÓXIMAMENTE
pt=EM BREVE
de=KOMMT BALD
it=IN ARRIVO
pl=JUŻ WKRÓTCE
tr=YAKINDA
ru=СКОРО
id=SEGERA HADIR
vi=SẮP RA MẮT
th=เร็ว ๆ นี้
ja=近日公開
ko=곧 출시
zh-cn=敬请期待
zh-tw=敬請期待"""),
    K(COULEURS, "GO", B + ":446 bouton de confirmation de la fenêtre « GET {1} FIRST » (quand le menu à ouvrir n'a pas de texte propre)",
      10, note="bouton court : « vas-y / y aller »", tr="""
fr=Y ALLER
es=IR
pt=IR
de=LOS
it=VAI
pl=IDŹ
tr=GİT
ru=ВПЕРЁД
id=PERGI
vi=ĐI
th=ไปเลย
ja=行く
ko=이동
zh-cn=前往
zh-tw=前往"""),
    K(COULEURS, "Buy this color for R$ {#1}", "ClientLobby/Inventaire:560 ligne « comment l'avoir » d'une couleur (inventaire et vitrine) quand on a le skin de base",
      44, note="{#1} = le prix en Robux ; garder « R$ » tel quel ; une ou deux lignes", tr="""
fr=Achète cette couleur pour R$ {#1}
es=Compra este color por R$ {#1}
pt=Compre esta cor por R$ {#1}
de=Kauf diese Farbe für R$ {#1}
it=Compra questo colore per R$ {#1}
pl=Kup ten kolor za R$ {#1}
tr=Bu rengi R$ {#1} karşılığında al
ru=Купи этот цвет за R$ {#1}
id=Beli warna ini seharga R$ {#1}
vi=Mua màu này với R$ {#1}
th=ซื้อสีนี้ในราคา R$ {#1}
ja=このカラーをR$ {#1}で購入
ko=이 색상을 R$ {#1}에 구매
zh-cn=用 R$ {#1} 购买此颜色
zh-tw=用 R$ {#1} 購買此顏色"""),
    K(COULEURS, "You need {1} first: {2}", "ClientLobby/Inventaire:567 ligne « comment l'avoir » d'une couleur quand on n'a pas le skin de base (inventaire et vitrine)",
      70, note="{1} = nom du skin de base (jamais traduit) ; {2} = où l'obtenir (« Bounty Crate, Legend Vault », « Everyone has it »... traduit s'il est connu) ; on peut changer l'ordre", tr="""
fr=Il te faut d'abord {1} : {2}
es=Primero necesitas {1}: {2}
pt=Antes você precisa de {1}: {2}
de=Du brauchst zuerst {1}: {2}
it=Prima ti serve {1}: {2}
pl=Najpierw potrzebujesz {1}: {2}
tr=Önce {1} gerekli: {2}
ru=Сначала нужен {1}: {2}
id=Kamu butuh {1} dulu: {2}
vi=Bạn cần {1} trước: {2}
th=ต้องมี {1} ก่อน: {2}
ja=先に{1}が必要：{2}
ko=먼저 {1}이(가) 필요해요: {2}
zh-cn=需要先拥有 {1}：{2}
zh-tw=需要先擁有 {1}：{2}"""),
    K(COULEURS, "You need {1} first", "ClientLobby/Inventaire:567 comme la clé précédente quand on ne sait pas où avoir le skin de base",
      44, note="{1} = nom du skin de base (jamais traduit)", tr="""
fr=Il te faut d'abord {1}
es=Primero necesitas {1}
pt=Antes você precisa de {1}
de=Du brauchst zuerst {1}
it=Prima ti serve {1}
pl=Najpierw potrzebujesz {1}
tr=Önce {1} gerekli
ru=Сначала нужен {1}
id=Kamu butuh {1} dulu
vi=Bạn cần {1} trước
th=ต้องมี {1} ก่อน
ja=先に{1}が必要
ko=먼저 {1}이(가) 필요해요
zh-cn=需要先拥有 {1}
zh-tw=需要先擁有 {1}"""),
    K(COULEURS, "A color of {1}", "ClientLobby/Inventaire:559 ligne « comment l'avoir » d'une couleur qu'on peut déjà utiliser (inventaire et vitrine)",
      36, note="{1} = nom du skin de base (jamais traduit), ex. « A color of RGX Cyber »", tr="""
fr=Une couleur de {1}
es=Un color de {1}
pt=Uma cor de {1}
de=Eine Farbe von {1}
it=Un colore di {1}
pl=Kolor skina {1}
tr={1} için bir renk
ru=Цвет для {1}
id=Warna untuk {1}
vi=Một màu của {1}
th=สีของ {1}
ja={1}のカラー
ko={1}의 색상
zh-cn={1} 的颜色
zh-tw={1} 的顏色"""),
    K(COULEURS, "Yours forever", "ClientLobby/LobbyBoutique3D:257 ligne sous une couleur dans l'écran 3D de la boutique du lobby",
      30, note="une couleur achetée est à soi pour toujours", tr="""
fr=À toi à vie
es=Tuyo para siempre
pt=Seu para sempre
de=Gehört dir für immer
it=Tuo per sempre
pl=Twoje na zawsze
tr=Sonsuza dek senin
ru=Твоё навсегда
id=Jadi milikmu selamanya
vi=Của bạn vĩnh viễn
th=เป็นของคุณตลอดไป
ja=ずっとあなたのもの
ko=영원히 내 것
zh-cn=永久属于你
zh-tw=永久屬於你"""),
    # --------------------------------------------------------------- VIP / accueil
    K(VIP, "FEATURED", "ClientLobby/Boutique:63 onglet FEATURED (accueil) du rail de la boutique (184 px)",
      14, note="onglet d'accueil : les offres mises en avant (le plus court possible)", tr="""
fr=À LA UNE
es=DESTACADO
pt=DESTAQUES
de=TOP-ANGEBOTE
it=IN EVIDENZA
pl=POLECANE
tr=ÖNE ÇIKANLAR
ru=ГЛАВНОЕ
id=UNGGULAN
vi=NỔI BẬT
th=แนะนำ
ja=おすすめ
ko=추천
zh-cn=精选
zh-tw=精選"""),
    K(VIP, "NEW", "ClientLobby/Boutique : pastille sur les onglets neufs du rail (LUCK, VIP, COLORS) ; BoutiquePages:1029,1111 pastille des bannières",
      10, note="petite pastille (même sens que « NEW! » mais sans le point d'exclamation)", tr="""
fr=NOUVEAU
es=NUEVO
pt=NOVO
de=NEU
it=NUOVO
pl=NOWE
tr=YENİ
ru=НОВОЕ
id=BARU
vi=MỚI
th=ใหม่
ja=NEW
ko=NEW
zh-cn=新
zh-tw=新"""),
    K(VIP, "GET VIP", B + ":332,1031 texte du bouton d'achat VIP (devant l'icône Robux et le prix)",
      14, note="même forme que « GET PREMIUM » ; VIP reste « VIP »", tr="""
fr=PASSER VIP
es=HAZTE VIP
pt=SEJA VIP
de=VIP HOLEN
it=PRENDI VIP
pl=KUP VIP
tr=VIP AL
ru=КУПИТЬ VIP
id=BELI VIP
vi=MUA VIP
th=รับ VIP
ja=VIP購入
ko=VIP 구매
zh-cn=获取 VIP
zh-tw=取得 VIP"""),
    K(VIP, "GET VIP  R$ {#1}", "ClientLobby/Boutique (boutonPrix, secours sans icône Robux) : « GET VIP  R$ 199 »",
      24, note="garder les deux espaces avant R$ ; même forme que « GET PREMIUM  R$ {#1} »", tr="""
fr=PASSER VIP  R$ {#1}
es=HAZTE VIP  R$ {#1}
pt=SEJA VIP  R$ {#1}
de=VIP HOLEN  R$ {#1}
it=PRENDI VIP  R$ {#1}
pl=KUP VIP  R$ {#1}
tr=VIP AL  R$ {#1}
ru=КУПИТЬ VIP  R$ {#1}
id=BELI VIP  R$ {#1}
vi=MUA VIP  R$ {#1}
th=รับ VIP  R$ {#1}
ja=VIP購入  R$ {#1}
ko=VIP 구매  R$ {#1}
zh-cn=获取 VIP  R$ {#1}
zh-tw=取得 VIP  R$ {#1}"""),
    K(VIP, "SEE MORE", B + ":1031,1066 petit bouton des bannières VIP et PREMIUM PASS de l'accueil FEATURED",
      14, note="petit bouton à côté du gros bouton d'achat", tr="""
fr=EN VOIR PLUS
es=VER MÁS
pt=VER MAIS
de=MEHR ANSEHEN
it=VEDI ALTRO
pl=ZOBACZ WIĘCEJ
tr=DAHA FAZLASI
ru=ПОДРОБНЕЕ
id=LIHAT LAINNYA
vi=XEM THÊM
th=ดูเพิ่มเติม
ja=もっと見る
ko=더 보기
zh-cn=查看更多
zh-tw=查看更多"""),
    K(VIP, "How others see you in the lobby", B + ":288 légende de l'aperçu de la page VIP",
      40, note="légende (une ligne) ; lobby = même mot que « BACK TO LOBBY »", tr="""
fr=Comment les autres te voient dans le lobby
es=Cómo te ven los demás en el lobby
pt=Como os outros veem você no lobby
de=So sehen dich die anderen in der Lobby
it=Come ti vedono gli altri nella lobby
pl=Tak widzą cię inni w lobby
tr=Diğerleri seni lobide böyle görür
ru=Так тебя видят другие в лобби
id=Begini orang lain melihatmu di lobby
vi=Người khác thấy bạn thế này ở sảnh
th=คนอื่นเห็นคุณแบบนี้ในล็อบบี้
ja=ロビーでほかの人にはこう見えるよ
ko=로비에서 다른 사람에게 보이는 모습
zh-cn=其他人在大厅里看到的你
zh-tw=其他人在大廳裡看到的你"""),
    K(VIP, "A golden title over your head in the lobby!", B + ":265,1119 sous-titre de la carte VIP (page VIP, carte de l'accueil)",
      50, note="sous-titre (une ligne) ; VIP = le titre doré au-dessus de la tête", tr="""
fr=Un titre doré au-dessus de ta tête dans le lobby !
es=¡Un título dorado sobre tu cabeza en el lobby!
pt=Um título dourado sobre a sua cabeça no lobby!
de=Ein goldener Titel über deinem Kopf in der Lobby!
it=Un titolo dorato sopra la tua testa nella lobby!
pl=Złoty tytuł nad głową w lobby!
tr=Lobide başının üstünde altın bir unvan!
ru=Золотой титул над головой в лобби!
id=Gelar emas di atas kepalamu di lobby!
vi=Danh hiệu vàng trên đầu bạn ở sảnh!
th=ฉายาสีทองเหนือหัวของคุณในล็อบบี้!
ja=ロビーで頭の上に金色の称号が出るよ！
ko=로비에서 머리 위에 황금 칭호가 떠요!
zh-cn=在大厅里头顶显示金色称号！
zh-tw=在大廳裡頭頂顯示金色稱號！"""),
    K(VIP, "A golden VIP title over your head in the lobby", B + ":320 1re ligne d'avantage de la page VIP",
      50, note="ligne d'avantage (une ligne) ; VIP reste « VIP »", tr="""
fr=Un titre VIP doré au-dessus de ta tête dans le lobby
es=Un título VIP dorado sobre tu cabeza en el lobby
pt=Um título VIP dourado sobre a sua cabeça no lobby
de=Ein goldener VIP-Titel über deinem Kopf in der Lobby
it=Un titolo VIP dorato sopra la tua testa nella lobby
pl=Złoty tytuł VIP nad głową w lobby
tr=Lobide başının üstünde altın VIP unvanı
ru=Золотой VIP-титул над головой в лобби
id=Gelar VIP emas di atas kepalamu di lobby
vi=Danh hiệu VIP vàng trên đầu bạn ở sảnh
th=ฉายา VIP สีทองเหนือหัวของคุณในล็อบบี้
ja=ロビーで頭の上に金色のVIP称号
ko=로비에서 머리 위에 황금 VIP 칭호
zh-cn=在大厅里头顶显示金色 VIP 称号
zh-tw=在大廳裡頭頂顯示金色 VIP 稱號"""),
    K(VIP, "A golden VIP title over your head in the lobby. Everyone sees it!", B + ":1029 sous-titre de la bannière VIP de l'accueil FEATURED",
      70, note="même début que la clé précédente + une phrase ; sous-titre de bannière (une ou deux lignes)", tr="""
fr=Un titre VIP doré au-dessus de ta tête dans le lobby. Tout le monde le voit !
es=Un título VIP dorado sobre tu cabeza en el lobby. ¡Todos lo ven!
pt=Um título VIP dourado sobre a sua cabeça no lobby. Todos veem!
de=Ein goldener VIP-Titel über deinem Kopf in der Lobby. Alle sehen ihn!
it=Un titolo VIP dorato sopra la tua testa nella lobby. Lo vedono tutti!
pl=Złoty tytuł VIP nad głową w lobby. Widzą go wszyscy!
tr=Lobide başının üstünde altın VIP unvanı. Herkes görür!
ru=Золотой VIP-титул над головой в лобби. Его видят все!
id=Gelar VIP emas di atas kepalamu di lobby. Semua orang bisa melihatnya!
vi=Danh hiệu VIP vàng trên đầu bạn ở sảnh. Ai cũng thấy!
th=ฉายา VIP สีทองเหนือหัวของคุณในล็อบบี้ ทุกคนมองเห็น!
ja=ロビーで頭の上に金色のVIP称号。みんなに見えるよ！
ko=로비에서 머리 위에 황금 VIP 칭호가 떠요. 모두가 볼 수 있어요!
zh-cn=在大厅里头顶显示金色 VIP 称号，所有人都能看到！
zh-tw=在大廳裡頭頂顯示金色 VIP 稱號，所有人都能看到！"""),
    K(VIP, "Everyone in the lobby can see it", B + ":321 2e ligne d'avantage de la page VIP",
      44, note="ligne d'avantage (une ligne)", tr="""
fr=Visible par tout le monde dans le lobby
es=Lo ve todo el mundo en el lobby
pt=Todos no lobby conseguem ver
de=Alle in der Lobby können ihn sehen
it=Lo vedono tutti nella lobby
pl=Widoczny dla wszystkich w lobby
tr=Lobideki herkes görebilir
ru=Его видят все в лобби
id=Semua orang di lobby bisa melihatnya
vi=Ai ở sảnh cũng thấy được
th=ทุกคนในล็อบบี้มองเห็น
ja=ロビーにいる全員に見えるよ
ko=로비에 있는 모두에게 보여요
zh-cn=大厅里的所有人都能看到
zh-tw=大廳裡的所有人都能看到"""),
    K(VIP, "A golden [VIP] tag in the chat", B + ":322 3e ligne d'avantage de la page VIP",
      44, note="ligne d'avantage ; garder [VIP] tel quel", tr="""
fr=Une étiquette [VIP] dorée dans le chat
es=Una etiqueta [VIP] dorada en el chat
pt=Uma etiqueta [VIP] dourada no chat
de=Ein goldenes [VIP]-Tag im Chat
it=Un tag [VIP] dorato nella chat
pl=Złota etykieta [VIP] na czacie
tr=Sohbette altın [VIP] etiketi
ru=Золотая метка [VIP] в чате
id=Tag [VIP] emas di chat
vi=Thẻ [VIP] vàng trong chat
th=แท็ก [VIP] สีทองในแชท
ja=チャットに金色の[VIP]タグ
ko=채팅에 황금 [VIP] 태그
zh-cn=聊天中带有金色 [VIP] 标签
zh-tw=聊天中帶有金色 [VIP] 標籤"""),
    K(VIP, "+ a golden [VIP] tag in the chat", B + ":1030 ligne verte de la bannière VIP de l'accueil FEATURED",
      44, note="commence par « + » ; garder [VIP] tel quel", tr="""
fr=+ une étiquette [VIP] dorée dans le chat
es=+ una etiqueta [VIP] dorada en el chat
pt=+ uma etiqueta [VIP] dourada no chat
de=+ ein goldenes [VIP]-Tag im Chat
it=+ un tag [VIP] dorato nella chat
pl=+ złota etykieta [VIP] na czacie
tr=+ sohbette altın [VIP] etiketi
ru=+ золотая метка [VIP] в чате
id=+ tag [VIP] emas di chat
vi=+ thẻ [VIP] vàng trong chat
th=+ แท็ก [VIP] สีทองในแชท
ja=＋チャットに金色の[VIP]タグ
ko=+ 채팅에 황금 [VIP] 태그
zh-cn=+ 聊天中带有金色 [VIP] 标签
zh-tw=+ 聊天中帶有金色 [VIP] 標籤"""),
    K(VIP, "Yours forever, in every server", B + ":323 4e ligne d'avantage de la page VIP",
      44, note="ligne d'avantage ; « FOREVER! » (pastille) = même idée", tr="""
fr=À toi à vie, sur tous les serveurs
es=Tuyo para siempre, en todos los servidores
pt=Seu para sempre, em todos os servidores
de=Gehört dir für immer, auf jedem Server
it=Tuo per sempre, su ogni server
pl=Twoje na zawsze, na każdym serwerze
tr=Sonsuza dek senin, her sunucuda
ru=Твоё навсегда, на любом сервере
id=Milikmu selamanya, di semua server
vi=Của bạn vĩnh viễn, ở mọi máy chủ
th=เป็นของคุณตลอดไป ในทุกเซิร์ฟเวอร์
ja=ずっとあなたのもの。どのサーバーでも
ko=영원히 내 것, 모든 서버에서
zh-cn=永久属于你，所有服务器通用
zh-tw=永久屬於你，所有伺服器通用"""),
    K(VIP, "Just for looks: no advantage in matches.", B + ":324 note grise en bas de la liste d'avantages de la page VIP",
      60, note="une ligne ; dit que le VIP ne donne aucun avantage en match", tr="""
fr=Juste pour le style : aucun avantage en match.
es=Solo estética: sin ventajas en las partidas.
pt=Só visual: sem vantagem nas partidas.
de=Nur fürs Aussehen: kein Vorteil in Matches.
it=Solo estetica: nessun vantaggio nelle partite.
pl=Tylko dla wyglądu: bez przewagi w meczach.
tr=Sadece görünüş için: maçlarda avantaj sağlamaz.
ru=Только для вида: преимуществ в матчах нет.
id=Hanya untuk gaya: tidak ada keuntungan di match.
vi=Chỉ để làm đẹp: không có lợi thế trong trận.
th=แค่ความสวยงาม ไม่ได้เปรียบในแมตช์
ja=見た目だけ。試合で有利にはならないよ。
ko=외형 전용: 경기에서 유리해지지 않아요.
zh-cn=仅为外观，对比赛没有任何优势。
zh-tw=僅為外觀，對比賽沒有任何優勢。"""),
    K(VIP, "Thank you for your support!", B + ":329 ligne au-dessus du bouton, une fois qu'on est VIP",
      36, note="remerciement (une ligne) ; différent de « THANK YOU! »", tr="""
fr=Merci pour ton soutien !
es=¡Gracias por tu apoyo!
pt=Obrigado pelo apoio!
de=Danke für deine Unterstützung!
it=Grazie per il tuo supporto!
pl=Dziękujemy za wsparcie!
tr=Desteğin için teşekkürler!
ru=Спасибо за поддержку!
id=Terima kasih atas dukunganmu!
vi=Cảm ơn bạn đã ủng hộ!
th=ขอบคุณที่สนับสนุนนะ!
ja=応援ありがとう！
ko=응원해 주셔서 감사합니다!
zh-cn=感谢你的支持！
zh-tw=感謝你的支持！"""),
    K(VIP, "Your VIP title, seen by everyone", "ClientLobby/LobbyBoutique3D : sous-titre de la vitrine 3D VIP (écran de la boutique du lobby)",
      44, note="sous-titre de l'écran 3D ; VIP reste « VIP »", tr="""
fr=Ton titre VIP, vu par tout le monde
es=Tu título VIP, visto por todos
pt=Seu título VIP, visto por todos
de=Dein VIP-Titel, für alle sichtbar
it=Il tuo titolo VIP, visibile a tutti
pl=Twój tytuł VIP, widoczny dla wszystkich
tr=VIP unvanın, herkes görür
ru=Твой VIP-титул, виден всем
id=Gelar VIP-mu, terlihat oleh semua
vi=Danh hiệu VIP của bạn, ai cũng thấy
th=ฉายา VIP ของคุณ ทุกคนมองเห็น
ja=みんなに見えるあなたのVIP称号
ko=모두에게 보이는 내 VIP 칭호
zh-cn=你的 VIP 称号，所有人都能看到
zh-tw=你的 VIP 稱號，所有人都能看到"""),
    K(VIP, "A reward on every tier!", B + ":1131 sous-titre de la carte PREMIUM PASS de l'accueil FEATURED",
      36, note="même idée que « {1}  -  a reward on every tier! »", tr="""
fr=Une récompense à chaque palier !
es=¡Un premio en cada nivel!
pt=Uma recompensa em cada nível!
de=Eine Belohnung auf jeder Stufe!
it=Una ricompensa a ogni livello!
pl=Nagroda na każdym stopniu!
tr=Her kademede ödül!
ru=Награда на каждом этапе!
id=Hadiah di setiap tier!
vi=Bậc nào cũng có thưởng!
th=มีรางวัลทุกขั้น!
ja=全ティアに報酬あり！
ko=모든 티어에 보상!
zh-cn=每一阶都有奖励！
zh-tw=每一階都有獎勵！"""),
    # --------------------------------------------------------------- PODIUM
    K(PODIUM, "CHAMPIONS", "ClientLobby/LobbyPodium:379 enseigne du podium du lobby (titre en grosses lettres)",
      14, note="gros titre de l'enseigne (TextScaled, une ligne) ; les meilleurs joueurs du dernier match", tr="""
fr=CHAMPIONS
es=CAMPEONES
pt=CAMPEÕES
de=CHAMPIONS
it=CAMPIONI
pl=MISTRZOWIE
tr=ŞAMPİYONLAR
ru=ЧЕМПИОНЫ
id=JUARA
vi=NHÀ VÔ ĐỊCH
th=แชมเปี้ยน
ja=チャンピオン
ko=챔피언
zh-cn=冠军
zh-tw=冠軍"""),
    K(PODIUM, "LAST MATCH", "ClientLobby/LobbyPodium:414 sous-titre de l'enseigne du podium, à gauche d'un point puis du nom de la map (« LAST MATCH • MAP »)",
      16, note="texte calé à droite d'une moitié d'enseigne : le plus court possible (le nom de la map n'est pas traduit)", tr="""
fr=DERNIER MATCH
es=ÚLTIMA PARTIDA
pt=ÚLTIMA PARTIDA
de=LETZTES MATCH
it=ULTIMA PARTITA
pl=OSTATNI MECZ
tr=SON MAÇ
ru=ПОСЛЕДНИЙ МАТЧ
id=MATCH TERAKHIR
vi=TRẬN GẦN NHẤT
th=แมตช์ล่าสุด
ja=前の試合
ko=지난 경기
zh-cn=上一场
zh-tw=上一場"""),
    K(PODIUM, "TOP KILLS", "ClientLobby/LobbyPodium:416 sous-titre de l'enseigne du podium (classement des kills quand on n'a pas de dernier match)",
      16, note="sous-titre centré ; même mot « kills » que « KILLS »", tr="""
fr=TOP KILLS
es=MÁS BAJAS
pt=TOP ABATES
de=TOP KILLS
it=TOP KILL
pl=TOP ZABÓJSTW
tr=EN ÇOK LEŞ
ru=ТОП УБИЙСТВ
id=KILL TERBANYAK
vi=HẠ GỤC NHIỀU NHẤT
th=คิลสูงสุด
ja=キル数トップ
ko=최다 킬
zh-cn=击杀榜
zh-tw=擊殺榜"""),
    K(PODIUM, "PLAY A MATCH TO BE HERE", "ClientLobby/LobbyPodium:418 sous-titre de l'enseigne du podium quand les classements sont vides",
      40, note="sous-titre centré (une ligne ou deux) ; invite à jouer pour apparaître sur le podium", tr="""
fr=JOUE UN MATCH POUR ÊTRE ICI
es=JUEGA UNA PARTIDA PARA ESTAR AQUÍ
pt=JOGUE UMA PARTIDA PARA ESTAR AQUI
de=SPIEL EIN MATCH, UM HIER ZU STEHEN
it=GIOCA UNA PARTITA PER ESSERE QUI
pl=ZAGRAJ MECZ, BY TU BYĆ
tr=BURADA OLMAK İÇİN BİR MAÇ OYNA
ru=СЫГРАЙ МАТЧ, ЧТОБЫ ПОПАСТЬ СЮДА
id=MAIN SATU MATCH UNTUK TAMPIL DI SINI
vi=CHƠI MỘT TRẬN ĐỂ CÓ MẶT Ở ĐÂY
th=เล่นแมตช์เพื่อมาอยู่ตรงนี้
ja=試合をプレイしてここに立とう
ko=경기를 해서 여기에 서 보세요
zh-cn=打一场比赛，站上这里
zh-tw=打一場比賽，站上這裡"""),
    # --------------------------------------------------------------- OUVERTURE (bandeau de luck)
    K(OUVERTURE, "LUCK x{#1} ACTIVE", "ClientLobby/OuvertureOutils:158 bandeau sous le nom du lot pendant l'ouverture d'une caisse (« LUCK x2 ACTIVE »), puis le temps restant",
      30, note="{#1} = le multiplicateur (2 ou 1.5) ; « ACTIVE » = en cours (féminin/singulier : la luck) ; ce texte peut encore changer côté Ouverture", tr="""
fr=CHANCE x{#1} ACTIVE
es=SUERTE x{#1} ACTIVA
pt=SORTE x{#1} ATIVA
de=GLÜCK x{#1} AKTIV
it=FORTUNA x{#1} ATTIVA
pl=SZCZĘŚCIE x{#1} AKTYWNE
tr=ŞANS x{#1} AKTİF
ru=УДАЧА x{#1} АКТИВНА
id=HOKI x{#1} AKTIF
vi=MAY MẮN x{#1} ĐANG BẬT
th=โชค x{#1} ทำงานอยู่
ja=運 x{#1} 発動中
ko=행운 x{#1} 적용 중
zh-cn=幸运 x{#1} 生效中
zh-tw=幸運 x{#1} 生效中"""),
    K(OUVERTURE, "PERMANENT", "ClientLobby/OuvertureOutils:158 à la place du temps restant quand la luck est permanente",
      14, note="un mot : « pour toujours » (pas de minuteur)", tr="""
fr=PERMANENT
es=PERMANENTE
pt=PERMANENTE
de=DAUERHAFT
it=PERMANENTE
pl=STAŁE
tr=KALICI
ru=ПОСТОЯННО
id=PERMANEN
vi=VĨNH VIỄN
th=ถาวร
ja=永続
ko=영구
zh-cn=永久
zh-tw=永久"""),
]
