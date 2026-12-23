--[[
	SIXSHOT REVOLVERS — ÉCRAN DE CHARGEMENT (LocalScript : ReplicatedFirst.ChargementLangue)
	2026-12-13 (LOBBY v5, agent LANGUE) ; 2026-12-16 (refonte complète thème SixShot Revolvers).
	Couvre le lancement dès la première image (remplace l'écran par défaut de Roblox) avec un visuel dédié :
	  - barillet de revolver 6 coups animé (les 6 balles en laiton s'insèrent une par une avec l'avancement) ;
	  - réticule de duel discret, braises dorées, branding SIXSHOT REVOLVERS (+ badge événement d'hiver actif) ;
	  - barre de progression brillante synchronisée avec les vraies étapes (jeu, modèles d'armes, profil, langue, préchargement) ;
	  - astuces de combat rotatives dans la langue du compte (16 langues prises en charge) ;
	    (2026-12-18) les 16 langues ont les mêmes 6 astuces, toutes vérifiées dans le code (voir le bloc TEXTES) ;
	    l'astuce d'hiver (n° 6) n'est montrée que pendant l'événement.
	Pose l'attribut local « ChargementFini » = true sur le joueur au moment de la transition de sortie pour que
	l'écran de choix du Sheriff de départ et Daily Rewards s'enchaînent juste après, sans chevauchement.
	(2026-12-23) Étape 5 : TOUTES les textures d'armes arrivent ici (ReplicatedStorage.PretChargement), les siennes d'abord ;
	la barre compte de vraies armes. Bouton SKIP après ARMES.PASSER s.
	Filet de sécurité : ne retient jamais le joueur plus de DUREE_MAX secondes, ARMES.MAX avec les armes.
	Attribut SansTraduction + AutoLocalize = false : ClientTraduction et Roblox n'y touchent pas.
]]

local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local LocalizationService = game:GetService("LocalizationService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer
if not joueur then return end

local DUREE_MIN = 2.35 -- durée minimale pour apprécier l'animation des 6 balles sans flash brusque
local DUREE_MAX = 11   -- filet de sécurité des étapes 1 à 4 (jeu, modèles, profil, langue)
-- (2026-12-23, textures_v7) étape des ARMES : elle peut durer plus longtemps, parce que la barre avance pour de vrai (une arme
-- prête = un cran). Jamais plus que MAX s au total depuis le lancement, ni plus que FIGEE s sans qu'une arme arrive ; le bouton
-- SKIP apparaît après PASSER s.
local ARMES = { MAX = 24, FIGEE = 8, PASSER = 7 }
local debut = os.clock()

---------------------------------------------------------------------------
-- LANGUE DU COMPTE (ReplicatedFirst démarre avant ReplicatedStorage.Traduction)
---------------------------------------------------------------------------
local MOTS = {
	en = "LOADING...", fr = "CHARGEMENT...", es = "CARGANDO...", pt = "CARREGANDO...", de = "LÄDT...",
	it = "CARICAMENTO...", pl = "ŁADOWANIE...", tr = "YÜKLENİYOR...", ru = "ЗАГРУЗКА...", id = "MEMUAT...",
	vi = "ĐANG TẢI...", th = "กำลังโหลด...", ja = "読み込み中...", ko = "로딩 중...", ["zh-cn"] = "加载中...", ["zh-tw"] = "載入中...",
}

local TEXTES = {
	-- (2026-12-18, LOBBY v5, agent TRADUCTIONS) 16 langues, toujours 6 astuces dans le MÊME ORDRE dans chaque langue (même
	-- numéro = même astuce) ; l'astuce n° 6 est celle de l'événement d'hiver : elle n'est montrée que pendant l'événement.
	-- Chaque astuce a été vérifiée dans le code (une seule chose vraie par phrase) :
	--   1. un tir de Sheriff = kill : ArenaServer CONFIG.SHERIFF (CORPS 100 / MEMBRE 100 / TETE 667) pour PV = 100 ;
	--   2. un kill au COUTEAU = petit boost de vitesse : ArenaJeu BOOST_COUTEAU (+12 % pendant 1,5 s) ;
	--   3. glisser puis sauter garde l'élan : ArenaJeu ELAN (le saut garde au moins 85 % de la vitesse de la glissade, +12 %) ;
	--   4. 6 balles au barillet, recharge de 2 s : ArenaServer CONFIG.SHERIFF (BALLES 6, RECHARGE 2.0) ;
	--   5. un kill à la tête rapporte des pièces ET de l'XP du Passe de Combat en plus : LobbyCommun.ECO (PIECES_TETE 2, XP_TETE 5),
	--      Economie.recompenseKill ;
	--   6. 100 Hollyquill numérotés dans tout le jeu : LobbyCommun.NOEL.LIMITE = 100.
	fr = {
		badgeNoel = "★  ÉVÉNEMENT D'HIVER 2026  ★",
		badgeBase = "6 BALLES  •  1 TIR  •  DUEL INSTANTANÉ",
		labelAstuce = "ASTUCE",
		passer = "PASSER",
		etapes = {
			"INITIALISATION DE L'ARÈNE...",
			"CHARGEMENT DES REVOLVERS...",
			"CONNEXION AU PROFIL...",
			"PRÉPARATION DE LA LANGUE...",
			"MISE EN PLACE DU LOBBY...",
			"BARILLET CHARGÉ — PRÊT !",
		},
		astuces = {
			"Un seul tir au Sheriff suffit pour éliminer — vise juste et garde ton sang-froid.",
			"Élimine un rival au couteau et gagne un petit boost de vitesse pendant un instant.",
			"Glisse puis saute pour conserver tout ton élan à travers les maps.",
			"6 balles dans le barillet : recharge à couvert avant d'engager le duel suivant.",
			"Un tir à la tête rapporte des pièces et de l'XP de Passe de Combat en bonus.",
			"Événement d'Hiver : seulement 100 Hollyquill numérotés dans tout le jeu !",
		},
	},
	en = {
		badgeNoel = "★  WINTER EVENT 2026  ★",
		badgeBase = "6 BULLETS  •  1 SHOT  •  INSTANT DUEL",
		labelAstuce = "TIP",
		passer = "SKIP",
		etapes = {
			"INITIALIZING ARENA...",
			"LOADING REVOLVERS...",
			"SYNCING PLAYER PROFILE...",
			"PREPARING LANGUAGE...",
			"SETTING UP LOBBY...",
			"CYLINDER LOADED — READY!",
		},
		astuces = {
			"One Sheriff shot is all it takes — stay sharp and aim true.",
			"Take down a rival with your knife and get a short speed boost!",
			"Slide and jump together to keep your momentum across the arena.",
			"Six bullets in the cylinder: reload behind cover before your next duel.",
			"Headshots earn bonus coins and Battle Pass XP.",
			"Winter Event: only 100 numbered Hollyquill exist in the whole game!",
		},
	},
	es = {
		badgeNoel = "★  EVENTO DE INVIERNO 2026  ★",
		badgeBase = "6 BALAS  •  1 DISPARO  •  DUELO INSTANTÁNEO",
		labelAstuce = "CONSEJO",
		passer = "SALTAR",
		etapes = { "INICIALIZANDO ARENA...", "CARGANDO REVÓLVERES...", "SINCRONIZANDO PERFIL...", "PREPARANDO IDIOMA...", "PREPARANDO EL LOBBY...", "¡TAMBOR CARGADO — LISTO!" },
		astuces = {
			"Un solo disparo del Sheriff basta para eliminar: apunta con calma y con precisión.",
			"Elimina a un rival con tu cuchillo y consigue un pequeño impulso de velocidad.",
			"Deslízate y salta para mantener el impulso por toda la arena.",
			"Seis balas en el tambor: recarga a cubierto antes de tu próximo duelo.",
			"Los disparos a la cabeza dan monedas y XP del Pase de Batalla extra.",
			"Evento de Invierno: ¡solo existen 100 Hollyquill numerados en todo el juego!",
		},
	},
	pt = {
		badgeNoel = "★  EVENTO DE INVERNO 2026  ★",
		badgeBase = "6 BALAS  •  1 TIRO  •  DUELO INSTANTÂNEO",
		labelAstuce = "DICA",
		passer = "PULAR",
		etapes = { "INICIALIZANDO ARENA...", "CARREGANDO REVÓLVERES...", "SINCRONIZANDO PERFIL...", "PREPARANDO IDIOMA...", "PREPARANDO O LOBBY...", "TAMBOR CARREGADO — PRONTO!" },
		astuces = {
			"Um único tiro de Sheriff elimina o alvo — mire com calma e precisão.",
			"Elimine um rival com a faca e ganhe um pequeno impulso de velocidade.",
			"Deslize e pule para manter o embalo pela arena.",
			"Seis balas no tambor: recarregue protegido antes do próximo duelo.",
			"Tiros na cabeça dão moedas e XP do Passe de Batalha extras.",
			"Evento de Inverno: só existem 100 Hollyquill numerados em todo o jogo!",
		},
	},
	de = {
		badgeNoel = "★  WINTER-EVENT 2026  ★",
		badgeBase = "6 SCHUSS  •  1 TREFFER  •  DUELL",
		labelAstuce = "TIPP",
		passer = "WEITER",
		etapes = { "ARENA WIRD GESTARTET...", "REVOLVER WERDEN GELADEN...", "PROFIL WIRD GELADEN...", "SPRACHE WIRD VORBEREITET...", "LOBBY WIRD GELADEN...", "BEREIT ZUM DUELL!" },
		astuces = {
			"Ein einziger Treffer mit dem Sheriff genügt — ziele ruhig und präzise.",
			"Besiege einen Gegner mit dem Messer und erhalte kurz einen Tempo-Schub.",
			"Rutsche und springe, um deinen Schwung durch die Arena zu behalten.",
			"Sechs Kugeln in der Trommel: Lade in Deckung nach, bevor das nächste Duell beginnt.",
			"Kopftreffer bringen Bonus-Münzen und Battle-Pass-XP.",
			"Winter-Event: Nur 100 nummerierte Hollyquill gibt es im ganzen Spiel!",
		},
	},
	it = {
		badgeNoel = "★  EVENTO INVERNALE 2026  ★",
		badgeBase = "6 COLPI  •  1 TIRO  •  DUELLO ISTANTANEO",
		labelAstuce = "CONSIGLIO",
		passer = "SALTA",
		etapes = { "AVVIO DELL'ARENA...", "CARICAMENTO REVOLVER...", "SINCRONIZZAZIONE PROFILO...", "PREPARAZIONE LINGUA...", "PREPARAZIONE LOBBY...", "TAMBURO CARICO — PRONTO!" },
		astuces = {
			"Basta un solo colpo di Sheriff per eliminare: mira con calma e precisione.",
			"Elimina un rivale con il coltello e ottieni un piccolo scatto di velocità.",
			"Scivola e salta insieme per mantenere lo slancio in tutta l'arena.",
			"Sei proiettili nel tamburo: ricarica al riparo prima del prossimo duello.",
			"I colpi alla testa danno monete e XP del Pass Battaglia extra.",
			"Evento Invernale: esistono solo 100 Hollyquill numerati in tutto il gioco!",
		},
	},
	pl = {
		badgeNoel = "★  ZIMOWE WYDARZENIE 2026  ★",
		badgeBase = "6 POCISKÓW  •  1 STRZAŁ  •  BŁYSKAWICZNY POJEDYNEK",
		labelAstuce = "PORADA",
		passer = "POMIŃ",
		etapes = { "URUCHAMIANIE ARENY...", "ŁADOWANIE REWOLWERÓW...", "SYNCHRONIZACJA PROFILU...", "PRZYGOTOWANIE JĘZYKA...", "PRZYGOTOWANIE LOBBY...", "BĘBENEK ZAŁADOWANY — GOTOWE!" },
		astuces = {
			"Jeden strzał z Sheriffa wystarczy, by wyeliminować rywala — celuj spokojnie i celnie.",
			"Wyeliminuj rywala nożem, a zyskasz krótki zastrzyk prędkości.",
			"Ślizg i skok razem pozwalają zachować rozpęd na całej arenie.",
			"Sześć kul w bębenku: przeładuj w osłonie przed następnym pojedynkiem.",
			"Strzały w głowę dają dodatkowe monety i XP karnetu bojowego.",
			"Wydarzenie zimowe: w całej grze istnieje tylko 100 numerowanych Hollyquill!",
		},
	},
	tr = {
		badgeNoel = "★  KIŞ ETKİNLİĞİ 2026  ★",
		badgeBase = "6 MERMİ  •  1 ATIŞ  •  ANİ DÜELLO",
		labelAstuce = "İPUCU",
		passer = "ATLA",
		etapes = { "ARENA BAŞLATILIYOR...", "REVOLVERLAR YÜKLENİYOR...", "PROFİL EŞİTLENİYOR...", "DİL HAZIRLANIYOR...", "LOBİ HAZIRLANIYOR...", "TAMBUR DOLU — HAZIR!" },
		astuces = {
			"Sheriff'ten tek atış yeter — sakin kal ve iyi nişan al.",
			"Bir rakibi bıçakla alt et ve kısa süreli hız artışı kazan.",
			"Arenada hızını korumak için kay ve zıpla.",
			"Tamburda altı mermi var: sonraki düelloya girmeden önce siper arkasında mermi doldur.",
			"Kafadan atışlar ekstra altın ve Savaş Bileti XP'si kazandırır.",
			"Kış Etkinliği: tüm oyunda yalnızca 100 numaralı Hollyquill var!",
		},
	},
	ru = {
		badgeNoel = "★  ЗИМНЕЕ СОБЫТИЕ 2026  ★",
		badgeBase = "6 ПУЛЬ  •  1 ВЫСТРЕЛ  •  МГНОВЕННАЯ ДУЭЛЬ",
		labelAstuce = "СОВЕТ",
		passer = "ПРОПУСТИТЬ",
		etapes = { "ЗАПУСК АРЕНЫ...", "ЗАГРУЗКА РЕВОЛЬВЕРОВ...", "СИНХРОНИЗАЦИЯ ПРОФИЛЯ...", "ПОДГОТОВКА ЯЗЫКА...", "ПОДГОТОВКА ЛОББИ...", "БАРАБАН ЗАРЯЖЕН — ГОТОВО!" },
		astuces = {
			"Одного выстрела из Sheriff хватает, чтобы выбить врага — целься точно и не спеши.",
			"Победи соперника ножом и получи короткое ускорение.",
			"Делай подкат и прыгай, чтобы сохранять разгон по всей арене.",
			"В барабане шесть пуль: перезаряжайся в укрытии перед следующей дуэлью.",
			"Попадания в голову дают дополнительные монеты и опыт боевого пропуска.",
			"Зимнее событие: во всей игре существует только 100 пронумерованных Hollyquill!",
		},
	},
	id = {
		badgeNoel = "★  EVENT MUSIM DINGIN 2026  ★",
		badgeBase = "6 PELURU  •  1 TEMBAKAN  •  DUEL INSTAN",
		labelAstuce = "TIPS",
		passer = "LEWATI",
		etapes = { "MENYIAPKAN ARENA...", "MEMUAT REVOLVER...", "MENYINKRONKAN PROFIL...", "MENYIAPKAN BAHASA...", "MENYIAPKAN LOBBY...", "SILINDER TERISI — SIAP!" },
		astuces = {
			"Satu tembakan Sheriff sudah cukup untuk menang — bidik dengan tenang dan tepat.",
			"Kalahkan lawan dengan pisau untuk mendapat dorongan kecepatan singkat.",
			"Luncur lalu lompat untuk menjaga momentum di seluruh arena.",
			"Ada enam peluru di silinder: isi ulang di tempat berlindung sebelum duel berikutnya.",
			"Tembakan ke kepala memberi koin dan XP Battle Pass ekstra.",
			"Event Musim Dingin: hanya ada 100 Hollyquill bernomor di seluruh game!",
		},
	},
	vi = {
		badgeNoel = "★  SỰ KIỆN MÙA ĐÔNG 2026  ★",
		badgeBase = "6 VIÊN ĐẠN  •  1 PHÁT  •  ĐỐI ĐẦU TỨC THÌ",
		labelAstuce = "MẸO",
		passer = "BỎ QUA",
		etapes = { "ĐANG KHỞI TẠO ĐẤU TRƯỜNG...", "ĐANG TẢI REVOLVER...", "ĐANG ĐỒNG BỘ HỒ SƠ...", "ĐANG CHUẨN BỊ NGÔN NGỮ...", "ĐANG CHUẨN BỊ SẢNH...", "ĐÃ NẠP ĐẠN — SẴN SÀNG!" },
		astuces = {
			"Chỉ một phát bắn của Sheriff là hạ được đối thủ — hãy bình tĩnh và ngắm thật chuẩn.",
			"Hạ đối thủ bằng dao để nhận một chút tăng tốc ngắn.",
			"Trượt rồi nhảy để giữ đà di chuyển khắp đấu trường.",
			"Ổ đạn có sáu viên: hãy nạp đạn sau chỗ nấp trước trận đấu tiếp theo.",
			"Bắn trúng đầu sẽ được thêm xu và XP Thẻ Chiến Đấu.",
			"Sự kiện mùa đông: cả game chỉ có 100 Hollyquill được đánh số!",
		},
	},
	th = {
		badgeNoel = "★  อีเวนต์ฤดูหนาว 2026  ★",
		badgeBase = "กระสุน 6 นัด  •  ยิงนัดเดียว  •  ดวลทันที",
		labelAstuce = "เคล็ดลับ",
		passer = "ข้าม",
		etapes = { "กำลังเตรียมสนามประลอง...", "กำลังโหลดปืนลูกโม่...", "กำลังซิงค์โปรไฟล์...", "กำลังเตรียมภาษา...", "กำลังเตรียมล็อบบี้...", "บรรจุกระสุนแล้ว — พร้อม!" },
		astuces = {
			"Sheriff ยิงนัดเดียวก็พอ เล็งให้แม่นและใจเย็น ๆ",
			"โค่นคู่ต่อสู้ด้วยมีดเพื่อรับบูสต์ความเร็วช่วงสั้น ๆ",
			"สไลด์แล้วกระโดดเพื่อรักษาโมเมนตัมไปทั่วสนาม",
			"กระสุนในลูกโม่มี 6 นัด รีโหลดหลังที่กำบังก่อนเริ่มดวลครั้งต่อไป",
			"ยิงเข้าหัวรับเหรียญและ XP แบทเทิลพาสเพิ่ม",
			"อีเวนต์ฤดูหนาว: ทั้งเกมมี Hollyquill ที่มีหมายเลขเพียง 100 ชิ้นเท่านั้น!",
		},
	},
	ja = {
		badgeNoel = "★  ウィンターイベント 2026  ★",
		badgeBase = "6発  •  1撃  •  即決デュエル",
		labelAstuce = "ヒント",
		passer = "スキップ",
		etapes = { "アリーナを初期化中...", "リボルバーを読み込み中...", "プロフィールを同期中...", "言語を準備中...", "ロビーを準備中...", "装填完了 — 準備OK！" },
		astuces = {
			"Sheriffは1発で倒せる。落ち着いてしっかり狙おう。",
			"ナイフで相手を倒すと、短い間スピードアップするよ。",
			"スライディングしてジャンプすると、勢いを保ったまま動けるよ。",
			"シリンダーは6発。次の決闘の前に、物陰でリロードしよう。",
			"ヘッドショットでコインとバトルパスXPがボーナスでもらえるよ。",
			"ウィンターイベント：Hollyquillは番号付きで全体100個だけ！",
		},
	},
	ko = {
		badgeNoel = "★  윈터 이벤트 2026  ★",
		badgeBase = "6발  •  한 방  •  즉석 결투",
		labelAstuce = "팁",
		passer = "건너뛰기",
		etapes = { "아레나 초기화 중...", "리볼버 불러오는 중...", "프로필 동기화 중...", "언어 준비 중...", "로비 준비 중...", "장전 완료 — 준비!" },
		astuces = {
			"Sheriff는 한 발이면 충분해요. 침착하게 정확히 조준하세요.",
			"칼로 상대를 쓰러뜨리면 잠깐 이동 속도가 빨라져요.",
			"슬라이딩 후 점프하면 속도를 유지한 채 달릴 수 있어요.",
			"탄창엔 6발! 다음 대결 전에 엄폐물 뒤에서 재장전하세요.",
			"헤드샷을 맞히면 코인과 배틀패스 XP를 보너스로 받아요.",
			"윈터 이벤트: 번호가 붙은 Hollyquill은 게임 전체에서 단 100개!",
		},
	},
	["zh-cn"] = {
		badgeNoel = "★  冬季活动 2026  ★",
		badgeBase = "6发子弹  •  1枪致命  •  极速对决",
		labelAstuce = "提示",
		passer = "跳过",
		etapes = { "正在初始化竞技场...", "正在加载左轮手枪...", "正在同步玩家资料...", "正在准备语言...", "正在布置大厅...", "弹巢已装满 — 准备就绪！" },
		astuces = {
			"Sheriff 一枪就能淘汰对手，保持冷静，瞄准再开枪。",
			"用刀淘汰对手，可以获得短暂的加速。",
			"滑铲后立刻跳跃，就能在整个竞技场保持冲劲。",
			"弹巢里有 6 发子弹：下一场对决前，先躲到掩体后装填。",
			"爆头击杀可额外获得金币和战斗通行证经验。",
			"冬季活动：整个游戏中只有 100 把编号的 Hollyquill！",
		},
	},
	["zh-tw"] = {
		badgeNoel = "★  冬季活動 2026  ★",
		badgeBase = "6發子彈  •  1槍致命  •  極速對決",
		labelAstuce = "提示",
		passer = "跳過",
		etapes = { "正在初始化競技場...", "正在載入左輪手槍...", "正在同步玩家資料...", "正在準備語言...", "正在佈置大廳...", "彈巢已裝滿 — 準備就緒！" },
		astuces = {
			"Sheriff 一槍就能淘汰對手，保持冷靜，瞄準再開槍。",
			"用刀淘汰對手，可以獲得短暫的加速。",
			"滑鏟後立刻跳躍，就能在整個競技場保持衝勁。",
			"彈巢裡有 6 發子彈：下一場對決前，先躲到掩體後裝填。",
			"爆頭擊殺可額外獲得金幣和戰鬥通行證經驗。",
			"冬季活動：整個遊戲中只有 100 把編號的 Hollyquill！",
		},
	},
}

local function langueDuCompte()
	local locale = nil
	if RunService:IsStudio() then
		local t = joueur:GetAttribute("TestLocale")
		if type(t) ~= "string" or t == "" then t = ReplicatedStorage:GetAttribute("TestLocale") end
		if type(t) == "string" and t ~= "" then locale = t end
	end
	if not locale then
		local ok, l = pcall(function() return joueur.LocaleId end)
		if ok and type(l) == "string" and l ~= "" then locale = l end
	end
	if not locale then
		local ok, r = pcall(function() return LocalizationService.RobloxLocaleId end)
		if ok and type(r) == "string" and r ~= "" then locale = r end
	end
	locale = string.lower(locale or "en-us")
	if string.sub(locale, 1, 2) == "zh" then
		if string.find(locale, "tw") or string.find(locale, "hk") or string.find(locale, "hant") or string.find(locale, "mo") then
			return "zh-tw"
		end
		return "zh-cn"
	end
	local base = string.match(locale, "^(%a+)") or "en"
	if base == "in" then base = "id" end
	return MOTS[base] and base or "en"
end

local codeLangue = langueDuCompte()
local pack = TEXTES[codeLangue] or TEXTES.en
local motChargement = MOTS[codeLangue] or MOTS.en

-- événement d'hiver actif jusqu'au 6 janvier 2027 00:00 UTC (même date que LobbyCommun.NOEL.FIN)
local noelActif = false
pcall(function()
	noelActif = os.time() < DateTime.fromUniversalTime(2027, 1, 6, 0, 0, 0).UnixTimestamp
end)

---------------------------------------------------------------------------
-- PALETTE SIXSHOT REVOLVERS (DA Arène / Salon d'hiver)
---------------------------------------------------------------------------
local c3 = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local ENCRE = c3(14, 17, 28)
local FOND_HAUT = c3(13, 17, 30)
local FOND_MILIEU = c3(23, 30, 52)
local FOND_BAS = c3(10, 12, 22)
local OR = c3(255, 202, 44)
local OR_VIF = c3(255, 228, 120)
local AMBRE = c3(255, 146, 36)
local CHAMPAGNE = c3(232, 208, 162)
local ACIER = c3(34, 42, 64)
local ACIER_CLAIR = c3(58, 68, 98)
local GRIS = c3(168, 180, 208)
local ROUGE_NOEL = c3(224, 48, 76)
local VERT_SAPIN = c3(42, 188, 108)
local POLICE = Enum.Font.FredokaOne

local function coin(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = r or UDim.new(0, 12)
	c.Parent = o
	return c
end

local function bord(o, ep, couleur, trans)
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Thickness = ep or 2
	s.Color = couleur or ENCRE
	s.Transparency = trans or 0
	s.Parent = o
	return s
end

local function contourTexte(o, ep, couleur, trans)
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Thickness = ep or 2
	s.Color = couleur or ENCRE
	s.Transparency = trans or 0
	s.Parent = o
	return s
end

local function filet(parent, yScale, yOff)
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.new(0.5, 0, yScale, yOff or 0)
	f.Size = UDim2.new(0.76, 0, 0, 2)
	f.BackgroundColor3 = CHAMPAGNE
	f.BorderSizePixel = 0
	f.ZIndex = 4
	f.Parent = parent
	local g = Instance.new("UIGradient")
	g.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.18, 0.35),
		NumberSequenceKeypoint.new(0.5, 0.05),
		NumberSequenceKeypoint.new(0.82, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	g.Parent = f
	return f
end

---------------------------------------------------------------------------
-- CONSTRUCTION DE L'ÉCRAN
---------------------------------------------------------------------------
local gui, contenu, echelleContenu
local barilletPivot, anneauMire, halos = nil, nil, {}
local chambres, ballesEch, ballesFlash = {}, {}, {}
local barrePlein, refletBarre, lblEtape, lblPct, lblAstuce, lblCompteur, boutonPasser
local passer = false -- (2026-12-23) SKIP : le joueur entre tout de suite, ses armes finissent d'arriver au lobby
local braises = {}
local connAnim = nil
local connViewport = nil

local okUI, errUI = pcall(function()
	local g = Instance.new("ScreenGui")
	g.Name = "CouvertureLangue"
	g.DisplayOrder = 1000000
	g.IgnoreGuiInset = true
	g.ResetOnSpawn = false
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.AutoLocalize = false
	g:SetAttribute("SansTraduction", true)

	-- Fond dégradé profond plein écran
	local fond = Instance.new("Frame")
	fond.Name = "Fond"
	fond.Size = UDim2.fromScale(1, 1)
	fond.BackgroundColor3 = BLANC
	fond.BorderSizePixel = 0
	fond.Active = true -- bloque les clics sous l'écran de chargement
	fond.ZIndex = 1
	fond.Parent = g

	local gFond = Instance.new("UIGradient")
	gFond.Rotation = 90
	gFond.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, FOND_HAUT),
		ColorSequenceKeypoint.new(0.46, FOND_MILIEU),
		ColorSequenceKeypoint.new(1, FOND_BAS),
	})
	gFond.Parent = fond

	-- Lueur radiale très douce centrée derrière le barillet
	for i, cfg in ipairs({
		{ taille = 640, col = noelActif and ROUGE_NOEL or AMBRE, trans = 0.96 },
		{ taille = 400, col = OR, trans = 0.945 },
		{ taille = 230, col = OR_VIF, trans = 0.93 },
	}) do
		local h = Instance.new("Frame")
		h.Name = "Halo" .. i
		h.AnchorPoint = Vector2.new(0.5, 0.5)
		h.Position = UDim2.fromScale(0.5, 0.34)
		h.Size = UDim2.fromOffset(cfg.taille, cfg.taille)
		h.BackgroundColor3 = cfg.col
		h.BackgroundTransparency = cfg.trans
		h.BorderSizePixel = 0
		h.ZIndex = 2
		h.Parent = fond
		coin(h, UDim.new(1, 0))
		table.insert(halos, { frame = h, baseTrans = cfg.trans, phase = i * 1.4 })
	end

	-- Braises / étincelles dorées qui montent lentement
	local coucheBraises = Instance.new("Frame")
	coucheBraises.Name = "Braises"
	coucheBraises.Size = UDim2.fromScale(1, 1)
	coucheBraises.BackgroundTransparency = 1
	coucheBraises.ClipsDescendants = true
	coucheBraises.ZIndex = 3
	coucheBraises.Parent = fond

	local rng = Random.new(20261216)
	for i = 1, 20 do
		local sz = rng:NextInteger(3, 7)
		local p = Instance.new("Frame")
		p.AnchorPoint = Vector2.new(0.5, 0.5)
		p.Size = UDim2.fromOffset(sz, sz)
		p.BackgroundColor3 = (i % 4 == 0) and CHAMPAGNE or ((i % 3 == 0) and AMBRE or OR)
		p.BackgroundTransparency = 0.35
		p.BorderSizePixel = 0
		p.ZIndex = 3
		p.Parent = coucheBraises
		coin(p, UDim.new(1, 0))
		table.insert(braises, {
			frame = p,
			x0 = rng:NextNumber(0.06, 0.94),
			y = rng:NextNumber(0.05, 1.05),
			vit = rng:NextNumber(0.032, 0.085),
			amp = rng:NextNumber(0.008, 0.024),
			freq = rng:NextNumber(0.8, 1.9),
			phase = rng:NextNumber(0, math.pi * 2),
		})
	end

	-- Filets cinéma champagne haut & bas + 4 coins de viseur tactique
	filet(fond, 0, 28)
	filet(fond, 1, -28)
	for _, c in ipairs({
		{ ax = 0, ay = 0, px = 0, ox = 24, py = 0, oy = 40, sx = 28, sy = 3, vx = 3, vy = 28 },
		{ ax = 1, ay = 0, px = 1, ox = -24, py = 0, oy = 40, sx = 28, sy = 3, vx = 3, vy = 28 },
		{ ax = 0, ay = 1, px = 0, ox = 24, py = 1, oy = -40, sx = 28, sy = 3, vx = 3, vy = 28 },
		{ ax = 1, ay = 1, px = 1, ox = -24, py = 1, oy = -40, sx = 28, sy = 3, vx = 3, vy = 28 },
	}) do
		local h = Instance.new("Frame")
		h.AnchorPoint = Vector2.new(c.ax, c.ay)
		h.Position = UDim2.new(c.px, c.ox, c.py, c.oy)
		h.Size = UDim2.fromOffset(c.sx, c.sy)
		h.BackgroundColor3 = CHAMPAGNE
		h.BackgroundTransparency = 0.55
		h.BorderSizePixel = 0
		h.ZIndex = 4
		h.Parent = fond
		local v = Instance.new("Frame")
		v.AnchorPoint = Vector2.new(c.ax, c.ay)
		v.Position = UDim2.new(c.px, c.ox, c.py, c.oy)
		v.Size = UDim2.fromOffset(c.vx, c.vy)
		v.BackgroundColor3 = CHAMPAGNE
		v.BackgroundTransparency = 0.55
		v.BorderSizePixel = 0
		v.ZIndex = 4
		v.Parent = fond
	end

	-- Conteneur central mis à l'échelle (propre sur PC, tablette et téléphone)
	local cont = Instance.new("Frame")
	cont.Name = "Contenu"
	cont.AnchorPoint = Vector2.new(0.5, 0.5)
	cont.Position = UDim2.fromScale(0.5, 0.5)
	cont.Size = UDim2.fromOffset(820, 620)
	cont.BackgroundTransparency = 1
	cont.ZIndex = 6
	cont.Parent = fond
	local ech = Instance.new("UIScale")
	ech.Parent = cont
	contenu, echelleContenu = cont, ech

	local function majEchelle()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		ech.Scale = math.clamp(math.min(vs.X / 960, vs.Y / 680), 0.52, 1.12)
	end
	majEchelle()
	if workspace.CurrentCamera then
		connViewport = workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle)
	end

	-- 1) BADGE SUPÉRIEUR (Événement d'hiver ou signature SixShot)
	local badge = Instance.new("Frame")
	badge.Name = "Badge"
	badge.AnchorPoint = Vector2.new(0.5, 0)
	badge.Position = UDim2.new(0.5, 0, 0, 12)
	badge.Size = UDim2.fromOffset(0, 32)
	badge.AutomaticSize = Enum.AutomaticSize.X
	badge.BackgroundColor3 = noelActif and c3(58, 20, 34) or c3(28, 34, 56)
	badge.BackgroundTransparency = 0.15
	badge.BorderSizePixel = 0
	badge.ZIndex = 7
	badge.Parent = cont
	coin(badge, UDim.new(1, 0))
	bord(badge, 1.8, noelActif and OR or CHAMPAGNE, 0.2)
	local padB = Instance.new("UIPadding")
	padB.PaddingLeft = UDim.new(0, 18)
	padB.PaddingRight = UDim.new(0, 18)
	padB.Parent = badge
	local lblBadge = Instance.new("TextLabel")
	lblBadge.Size = UDim2.new(0, 0, 1, 0)
	lblBadge.AutomaticSize = Enum.AutomaticSize.X
	lblBadge.BackgroundTransparency = 1
	lblBadge.Font = POLICE
	lblBadge.Text = noelActif and pack.badgeNoel or pack.badgeBase
	lblBadge.TextColor3 = noelActif and OR_VIF or CHAMPAGNE
	lblBadge.TextSize = 15
	lblBadge.ZIndex = 8
	lblBadge.Parent = badge
	contourTexte(lblBadge, 1.4, ENCRE, 0.1)

	-- 2) PIÈCE MAÎTRESSE : LE BARILLET SIXSHOT (6 CHAMBRES)
	local zoneBarillet = Instance.new("Frame")
	zoneBarillet.Name = "ZoneBarillet"
	zoneBarillet.AnchorPoint = Vector2.new(0.5, 0)
	zoneBarillet.Position = UDim2.new(0.5, 0, 0, 62)
	zoneBarillet.Size = UDim2.fromOffset(204, 204)
	zoneBarillet.BackgroundTransparency = 1
	zoneBarillet.ZIndex = 7
	zoneBarillet.Parent = cont

	-- Anneau de mire extérieur qui tourne lentement
	local mire = Instance.new("Frame")
	mire.Name = "Mire"
	mire.AnchorPoint = Vector2.new(0.5, 0.5)
	mire.Position = UDim2.fromScale(0.5, 0.5)
	mire.Size = UDim2.fromOffset(198, 198)
	mire.BackgroundTransparency = 1
	mire.ZIndex = 7
	mire.Parent = zoneBarillet
	coin(mire, UDim.new(1, 0))
	bord(mire, 1.6, CHAMPAGNE, 0.55)
	for _, ang in ipairs({ 0, 90, 180, 270 }) do
		local rad = math.rad(ang)
		local enc = Instance.new("Frame")
		enc.AnchorPoint = Vector2.new(0.5, 0.5)
		enc.Position = UDim2.new(0.5, math.cos(rad) * 99, 0.5, math.sin(rad) * 99)
		enc.Size = UDim2.fromOffset(ang % 180 == 0 and 14 or 3, ang % 180 == 0 and 3 or 14)
		enc.BackgroundColor3 = OR
		enc.BorderSizePixel = 0
		enc.ZIndex = 8
		enc.Parent = mire
		coin(enc, UDim.new(1, 0))
	end
	anneauMire = mire

	-- Pivot du barillet (tourne de 60° à chaque balle chambrée)
	local pivot = Instance.new("Frame")
	pivot.Name = "Barillet"
	pivot.AnchorPoint = Vector2.new(0.5, 0.5)
	pivot.Position = UDim2.fromScale(0.5, 0.5)
	pivot.Size = UDim2.fromOffset(156, 156)
	pivot.BackgroundColor3 = ACIER
	pivot.BorderSizePixel = 0
	pivot.ZIndex = 8
	pivot.Parent = zoneBarillet
	coin(pivot, UDim.new(1, 0))
	bord(pivot, 3.5, CHAMPAGNE, 0.08)
	local gBar = Instance.new("UIGradient")
	gBar.Rotation = 135
	gBar.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, ACIER_CLAIR),
		ColorSequenceKeypoint.new(0.5, ACIER),
		ColorSequenceKeypoint.new(1, c3(20, 24, 38)),
	})
	gBar.Parent = pivot
	barilletPivot = pivot

	-- Cannelures décoratives entre les chambres (6 encoches subtiles sur le pourtour)
	for i = 1, 6 do
		local rad = math.rad((i - 1) * 60 - 60)
		local can = Instance.new("Frame")
		can.AnchorPoint = Vector2.new(0.5, 0.5)
		can.Position = UDim2.new(0.5, math.cos(rad) * 74, 0.5, math.sin(rad) * 74)
		can.Size = UDim2.fromOffset(14, 14)
		can.BackgroundColor3 = FOND_MILIEU
		can.BorderSizePixel = 0
		can.ZIndex = 9
		can.Parent = pivot
		coin(can, UDim.new(1, 0))
	end

	-- Axe central du barillet en laiton
	local axe = Instance.new("Frame")
	axe.AnchorPoint = Vector2.new(0.5, 0.5)
	axe.Position = UDim2.fromScale(0.5, 0.5)
	axe.Size = UDim2.fromOffset(30, 30)
	axe.BackgroundColor3 = c3(24, 28, 44)
	axe.BorderSizePixel = 0
	axe.ZIndex = 10
	axe.Parent = pivot
	coin(axe, UDim.new(1, 0))
	bord(axe, 2.5, OR, 0.15)
	local centre = Instance.new("Frame")
	centre.AnchorPoint = Vector2.new(0.5, 0.5)
	centre.Position = UDim2.fromScale(0.5, 0.5)
	centre.Size = UDim2.fromOffset(10, 10)
	centre.BackgroundColor3 = OR
	centre.BorderSizePixel = 0
	centre.ZIndex = 11
	centre.Parent = axe
	coin(centre, UDim.new(1, 0))

	-- Les 6 chambres + balles en laiton
	local RAYON_CH = 46
	for i = 1, 6 do
		local rad = math.rad((i - 1) * 60 - 90)
		local ch = Instance.new("Frame")
		ch.Name = "Chambre" .. i
		ch.AnchorPoint = Vector2.new(0.5, 0.5)
		ch.Position = UDim2.new(0.5, math.cos(rad) * RAYON_CH, 0.5, math.sin(rad) * RAYON_CH)
		ch.Size = UDim2.fromOffset(38, 38)
		ch.BackgroundColor3 = c3(12, 15, 25)
		ch.BorderSizePixel = 0
		ch.ZIndex = 10
		ch.Parent = pivot
		coin(ch, UDim.new(1, 0))
		bord(ch, 2, c3(74, 86, 118), 0.25)

		-- Culot de balle (invisible jusqu'à ce qu'il s'enclenche)
		local balle = Instance.new("Frame")
		balle.Name = "Balle"
		balle.AnchorPoint = Vector2.new(0.5, 0.5)
		balle.Position = UDim2.fromScale(0.5, 0.5)
		balle.Size = UDim2.fromOffset(30, 30)
		balle.BackgroundColor3 = OR
		balle.BorderSizePixel = 0
		balle.Visible = false
		balle.ZIndex = 11
		balle.Parent = ch
		coin(balle, UDim.new(1, 0))
		bord(balle, 1.5, c3(140, 82, 16), 0)
		local gBalle = Instance.new("UIGradient")
		gBalle.Rotation = 135
		gBalle.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, OR_VIF),
			ColorSequenceKeypoint.new(0.55, OR),
			ColorSequenceKeypoint.new(1, AMBRE),
		})
		gBalle.Parent = balle

		-- Amorce centrale cuivrée
		local amorce = Instance.new("Frame")
		amorce.AnchorPoint = Vector2.new(0.5, 0.5)
		amorce.Position = UDim2.fromScale(0.5, 0.5)
		amorce.Size = UDim2.fromOffset(12, 12)
		amorce.BackgroundColor3 = c3(230, 146, 78)
		amorce.BorderSizePixel = 0
		amorce.ZIndex = 12
		amorce.Parent = balle
		coin(amorce, UDim.new(1, 0))
		bord(amorce, 1.2, c3(110, 58, 18), 0.1)

		local bEch = Instance.new("UIScale")
		bEch.Scale = 0
		bEch.Parent = balle

		-- Anneau flash lors de l'insertion de la balle
		local flash = Instance.new("Frame")
		flash.AnchorPoint = Vector2.new(0.5, 0.5)
		flash.Position = UDim2.fromScale(0.5, 0.5)
		flash.Size = UDim2.fromOffset(36, 36)
		flash.BackgroundTransparency = 1
		flash.BorderSizePixel = 0
		flash.Visible = false
		flash.ZIndex = 13
		flash.Parent = ch
		coin(flash, UDim.new(1, 0))
		local fStroke = bord(flash, 3, OR_VIF, 0)

		chambres[i] = balle
		ballesEch[i] = bEch
		ballesFlash[i] = { frame = flash, stroke = fStroke }
	end

	-- 3) LOGO TITRE « SIXSHOT REVOLVERS »
	local titre = Instance.new("TextLabel")
	titre.Name = "Titre"
	titre.AnchorPoint = Vector2.new(0.5, 0)
	titre.Position = UDim2.new(0.5, 0, 0, 282)
	titre.Size = UDim2.fromOffset(720, 78)
	titre.BackgroundTransparency = 1
	titre.Font = POLICE
	titre.Text = "SIXSHOT"
	titre.TextColor3 = BLANC
	titre.TextSize = 72
	titre.ZIndex = 8
	titre.Parent = cont
	contourTexte(titre, 3.5, ENCRE, 0)
	local gTitre = Instance.new("UIGradient")
	gTitre.Rotation = 90
	gTitre.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, BLANC),
		ColorSequenceKeypoint.new(0.45, OR_VIF),
		ColorSequenceKeypoint.new(1, OR),
	})
	gTitre.Parent = titre

	local sousTitre = Instance.new("TextLabel")
	sousTitre.Name = "SousTitre"
	sousTitre.AnchorPoint = Vector2.new(0.5, 0)
	sousTitre.Position = UDim2.new(0.5, 0, 0, 356)
	sousTitre.Size = UDim2.fromOffset(620, 32)
	sousTitre.BackgroundTransparency = 1
	sousTitre.Font = POLICE
	sousTitre.Text = "R  E  V  O  L  V  E  R  S"
	sousTitre.TextColor3 = CHAMPAGNE
	sousTitre.TextSize = 24
	sousTitre.ZIndex = 8
	sousTitre.Parent = cont
	contourTexte(sousTitre, 2, ENCRE, 0)

	-- 4) BARRE DE PROGRESSION + ÉTAPE + COMPTEUR DE BALLES
	local blocProg = Instance.new("Frame")
	blocProg.Name = "Progression"
	blocProg.AnchorPoint = Vector2.new(0.5, 0)
	blocProg.Position = UDim2.new(0.5, 0, 0, 418)
	blocProg.Size = UDim2.fromOffset(580, 62)
	blocProg.BackgroundTransparency = 1
	blocProg.ZIndex = 8
	blocProg.Parent = cont

	lblEtape = Instance.new("TextLabel")
	lblEtape.Position = UDim2.fromOffset(4, 0)
	lblEtape.Size = UDim2.new(0.72, 0, 0, 24)
	lblEtape.BackgroundTransparency = 1
	lblEtape.Font = POLICE
	lblEtape.Text = (pack.etapes and pack.etapes[1]) or motChargement
	lblEtape.TextColor3 = GRIS
	lblEtape.TextSize = 16
	lblEtape.TextXAlignment = Enum.TextXAlignment.Left
	lblEtape.ZIndex = 8
	lblEtape.Parent = blocProg
	contourTexte(lblEtape, 1.3, ENCRE, 0.1)

	lblCompteur = Instance.new("TextLabel")
	lblCompteur.AnchorPoint = Vector2.new(1, 0)
	lblCompteur.Position = UDim2.new(1, -54, 0, 0)
	lblCompteur.Size = UDim2.fromOffset(72, 24)
	lblCompteur.BackgroundTransparency = 1
	lblCompteur.Font = POLICE
	lblCompteur.Text = "0 / 6"
	lblCompteur.TextColor3 = CHAMPAGNE
	lblCompteur.TextSize = 16
	lblCompteur.TextXAlignment = Enum.TextXAlignment.Right
	lblCompteur.ZIndex = 8
	lblCompteur.Parent = blocProg
	contourTexte(lblCompteur, 1.3, ENCRE, 0.1)

	lblPct = Instance.new("TextLabel")
	lblPct.AnchorPoint = Vector2.new(1, 0)
	lblPct.Position = UDim2.new(1, -2, 0, 0)
	lblPct.Size = UDim2.fromOffset(52, 24)
	lblPct.BackgroundTransparency = 1
	lblPct.Font = POLICE
	lblPct.Text = "0%"
	lblPct.TextColor3 = OR
	lblPct.TextSize = 17
	lblPct.TextXAlignment = Enum.TextXAlignment.Right
	lblPct.ZIndex = 8
	lblPct.Parent = blocProg
	contourTexte(lblPct, 1.4, ENCRE, 0.1)

	local fondBarre = Instance.new("Frame")
	fondBarre.Position = UDim2.fromOffset(0, 32)
	fondBarre.Size = UDim2.new(1, 0, 0, 18)
	fondBarre.BackgroundColor3 = c3(16, 20, 34)
	fondBarre.BorderSizePixel = 0
	fondBarre.ClipsDescendants = true
	fondBarre.ZIndex = 8
	fondBarre.Parent = blocProg
	coin(fondBarre, UDim.new(1, 0))
	bord(fondBarre, 2, CHAMPAGNE, 0.5)

	barrePlein = Instance.new("Frame")
	barrePlein.Size = UDim2.fromScale(0.02, 1)
	barrePlein.BackgroundColor3 = OR
	barrePlein.BorderSizePixel = 0
	barrePlein.ClipsDescendants = true
	barrePlein.ZIndex = 9
	barrePlein.Parent = fondBarre
	coin(barrePlein, UDim.new(1, 0))
	local gPlein = Instance.new("UIGradient")
	gPlein.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, AMBRE),
		ColorSequenceKeypoint.new(0.65, OR),
		ColorSequenceKeypoint.new(1, OR_VIF),
	})
	gPlein.Parent = barrePlein

	-- Reflet brillant glissant sur la barre
	refletBarre = Instance.new("Frame")
	refletBarre.AnchorPoint = Vector2.new(0.5, 0.5)
	refletBarre.Position = UDim2.fromScale(-0.2, 0.5)
	refletBarre.Size = UDim2.new(0.28, 0, 1.4, 0)
	refletBarre.BackgroundColor3 = BLANC
	refletBarre.BackgroundTransparency = 0.55
	refletBarre.BorderSizePixel = 0
	refletBarre.ZIndex = 10
	refletBarre.Parent = barrePlein
	local gRef = Instance.new("UIGradient")
	gRef.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	gRef.Parent = refletBarre

	-- 5) CARTOUCHE D'ASTUCE EN BAS
	local carteAstuce = Instance.new("Frame")
	carteAstuce.Name = "Astuce"
	carteAstuce.AnchorPoint = Vector2.new(0.5, 0)
	carteAstuce.Position = UDim2.new(0.5, 0, 0, 506)
	carteAstuce.Size = UDim2.fromOffset(660, 74)
	carteAstuce.BackgroundColor3 = c3(20, 25, 42)
	carteAstuce.BackgroundTransparency = 0.25
	carteAstuce.BorderSizePixel = 0
	carteAstuce.ZIndex = 8
	carteAstuce.Parent = cont
	coin(carteAstuce, UDim.new(0, 14))
	bord(carteAstuce, 1.5, CHAMPAGNE, 0.65)

	local tagAstuce = Instance.new("Frame")
	tagAstuce.AnchorPoint = Vector2.new(0, 0.5)
	tagAstuce.Position = UDim2.new(0, 14, 0.5, 0)
	tagAstuce.Size = UDim2.fromOffset(78, 28)
	tagAstuce.BackgroundColor3 = noelActif and VERT_SAPIN or OR
	tagAstuce.BorderSizePixel = 0
	tagAstuce.ZIndex = 9
	tagAstuce.Parent = carteAstuce
	coin(tagAstuce, UDim.new(1, 0))
	local lblTag = Instance.new("TextLabel")
	lblTag.Size = UDim2.fromScale(1, 1)
	lblTag.BackgroundTransparency = 1
	lblTag.Font = POLICE
	lblTag.Text = pack.labelAstuce or "TIP"
	lblTag.TextColor3 = noelActif and BLANC or ENCRE
	lblTag.TextSize = 14
	lblTag.TextScaled = true -- (2026-12-18) mot long (CONSIGLIO, WSKAZÓWKA...) : il rétrécit pour tenir dans la pastille
	local limTag = Instance.new("UITextSizeConstraint")
	limTag.MaxTextSize = 14
	limTag.MinTextSize = 8
	limTag.Parent = lblTag
	lblTag.ZIndex = 10
	lblTag.Parent = tagAstuce

	-- (2026-12-18) l'astuce n° 6 (événement d'hiver, Hollyquill) n'a de sens que pendant l'événement : on la retire ensuite
	local listeAstuces = table.clone(pack.astuces or TEXTES.en.astuces)
	if not noelActif and #listeAstuces >= 6 then table.remove(listeAstuces, 6) end
	local idxAstuce = math.random(1, #listeAstuces)
	lblAstuce = Instance.new("TextLabel")
	lblAstuce.Position = UDim2.fromOffset(104, 8)
	lblAstuce.Size = UDim2.new(1, -118, 1, -16)
	lblAstuce.BackgroundTransparency = 1
	lblAstuce.Font = POLICE
	lblAstuce.Text = listeAstuces[idxAstuce]
	lblAstuce.TextColor3 = c3(222, 228, 244)
	lblAstuce.TextSize = 16
	lblAstuce.TextWrapped = true
	lblAstuce.TextXAlignment = Enum.TextXAlignment.Left
	lblAstuce.ZIndex = 9
	lblAstuce.Parent = carteAstuce
	contourTexte(lblAstuce, 1.1, ENCRE, 0.25)

	-- (2026-12-23, textures_v7) SKIP, en bas à droite, hors du contenu réduit sur téléphone (assez gros pour le pouce)
	boutonPasser = Instance.new("TextButton")
	boutonPasser.Name = "Passer"
	boutonPasser.AnchorPoint = Vector2.new(1, 1)
	boutonPasser.Position = UDim2.new(1, -44, 1, -56)
	boutonPasser.Size = UDim2.fromOffset(136, 46)
	boutonPasser.BackgroundColor3 = c3(28, 34, 56)
	boutonPasser.BackgroundTransparency = 0.15
	boutonPasser.BorderSizePixel = 0
	boutonPasser.Font = POLICE
	boutonPasser.Text = pack.passer or TEXTES.en.passer
	boutonPasser.TextColor3 = CHAMPAGNE
	boutonPasser.TextSize = 18
	boutonPasser.ZIndex = 12
	boutonPasser.Visible = false
	boutonPasser.Parent = fond
	coin(boutonPasser, UDim.new(1, 0))
	bord(boutonPasser, 1.8, CHAMPAGNE, 0.4)
	boutonPasser.Activated:Connect(function() passer = true end)

	-- Rotation douce des astuces si le chargement dure
	task.spawn(function()
		while g.Parent and #listeAstuces > 1 do
			task.wait(3.2)
			if not g.Parent then break end
			idxAstuce = (idxAstuce % #listeAstuces) + 1
			TweenService:Create(lblAstuce, TweenInfo.new(0.22), { TextTransparency = 1 }):Play()
			task.wait(0.24)
			if not g.Parent then break end
			lblAstuce.Text = listeAstuces[idxAstuce]
			TweenService:Create(lblAstuce, TweenInfo.new(0.28), { TextTransparency = 0 }):Play()
		end
	end)

	g.Parent = joueur:WaitForChild("PlayerGui")
	gui = g

	-- Remplace l'écran gris par défaut de Roblox dès que notre écran est en place
	pcall(function() ReplicatedFirst:RemoveDefaultLoadingScreen() end)
end)

if not okUI then
	warn("[CHARGEMENT] écran de chargement impossible : " .. tostring(errUI))
	joueur:SetAttribute("ChargementFini", true)
	return
end

---------------------------------------------------------------------------
-- ANIMATION CONTINUE (braises, halo, mire, reflet de barre, progression fluide)
---------------------------------------------------------------------------
local progCible = 0.08
local progAffichee = 0.02
local ballesChargees = 0
local rotBarillet = 0

local function insererBalle(i)
	local b = chambres[i]
	local e = ballesEch[i]
	local fl = ballesFlash[i]
	if not b or not e then return end
	b.Visible = true
	e.Scale = 0
	TweenService:Create(e, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	if fl then
		fl.frame.Visible = true
		fl.frame.Size = UDim2.fromOffset(30, 30)
		fl.stroke.Transparency = 0
		TweenService:Create(fl.frame, TweenInfo.new(0.36, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(58, 58) }):Play()
		TweenService:Create(fl.stroke, TweenInfo.new(0.36, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Transparency = 1 }):Play()
	end
	rotBarillet += 60
	if barilletPivot then
		TweenService:Create(barilletPivot, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = rotBarillet }):Play()
	end
end

local function definirEtape(num, cible)
	progCible = math.max(progCible, math.clamp(cible, 0, 1))
	if lblEtape and pack.etapes and pack.etapes[num] then
		lblEtape.Text = pack.etapes[num]
	end
end

connAnim = RunService.RenderStepped:Connect(function(dt)
	dt = math.min(dt, 0.05)
	local t = os.clock() - debut

	-- Progression lissée
	progAffichee += (progCible - progAffichee) * (1 - math.exp(-dt * 7))
	if progCible >= 0.999 and progAffichee > 0.985 then progAffichee = 1 end

	if barrePlein then
		barrePlein.Size = UDim2.fromScale(math.clamp(progAffichee, 0.02, 1), 1)
	end
	if refletBarre then
		refletBarre.Position = UDim2.fromScale(((t * 0.95) % 1.6) - 0.3, 0.5)
	end
	if lblPct then
		lblPct.Text = tostring(math.floor(progAffichee * 100 + 0.5)) .. "%"
	end

	-- Enclenchement des 6 balles au fur et à mesure de la progression
	local voulu = math.min(6, math.floor(progAffichee * 6 + 0.08))
	if voulu > ballesChargees then
		for k = ballesChargees + 1, voulu do
			insererBalle(k)
		end
		ballesChargees = voulu
		if lblCompteur then lblCompteur.Text = tostring(ballesChargees) .. " / 6" end
	end

	-- Mire lente + respiration des halos + braises
	if anneauMire then anneauMire.Rotation = (t * 14) % 360 end
	for _, h in ipairs(halos) do
		h.frame.BackgroundTransparency = math.clamp(h.baseTrans + math.sin(t * 1.8 + h.phase) * 0.018, 0.89, 0.98)
	end
	for _, b in ipairs(braises) do
		b.y -= b.vit * dt
		if b.y < -0.05 then b.y = 1.05 end
		local x = b.x0 + math.sin(t * b.freq + b.phase) * b.amp
		b.frame.Position = UDim2.fromScale(x, b.y)
		local bordAlpha = math.min(b.y / 0.18, (1 - b.y) / 0.18, 1)
		b.frame.BackgroundTransparency = 1 - math.clamp(bordAlpha, 0, 1) * (0.55 + 0.25 * math.sin(t * 3 + b.phase))
	end
end)

---------------------------------------------------------------------------
-- ÉTAPES RÉELLES DE CHARGEMENT (toujours bornées par DUREE_MAX)
---------------------------------------------------------------------------
local function reste() return DUREE_MAX - (os.clock() - debut) end

-- 1) Jeu chargé
definirEtape(1, 0.10)
if not game:IsLoaded() then
	local fait = false
	task.spawn(function()
		game.Loaded:Wait()
		fait = true
	end)
	while not fait and joueur.Parent and reste() > 4 do task.wait(0.05) end
end

-- 2) Modèles d'armes & remotes serveur
definirEtape(2, 0.16)
while joueur.Parent and reste() > 3 do
	if ReplicatedStorage:FindFirstChild("ArenaModeles") and ReplicatedStorage:FindFirstChild("ArenaRemotes") then break end
	task.wait(0.08)
end
-- (2026-12-23, textures_v7) la file des armes démarre tout de suite, sans retarder les étapes suivantes
local Pret = nil
task.spawn(function()
	local m = ReplicatedStorage:WaitForChild("PretChargement", 8)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		r.couvrir(true)
		r.demarrer()
		Pret = r
	else
		warn("[CHARGEMENT] PretChargement : " .. tostring(r or "module absent"))
	end
end)
-- les images clés de l'interface, en même temps que le reste
task.spawn(function()
	local assets = {}
	for _, id in ipairs({ "rbxassetid://98898174432560", "rbxassetid://86081016959862", "rbxassetid://138506160660989",
		"rbxassetid://78761315215422", "rbxassetid://122615505532161", "rbxassetid://87040500288405" }) do
		local i = Instance.new("ImageLabel")
		i.Image = id
		table.insert(assets, i)
	end
	pcall(function() ContentProvider:PreloadAsync(assets) end)
end)

-- 3) Profil joueur (attribut Lobby publié par Economie) : il dit quelle arme il a en main et lesquelles il possède
definirEtape(3, 0.22)
while joueur.Parent and reste() > 2 do
	if type(joueur:GetAttribute("Lobby")) == "string" then break end
	task.wait(0.08)
end
local total = 0
if Pret then
	local ok, n = pcall(Pret.preparerEcran)
	if ok then total = n end
end

-- 4) Langue prête (ClientTraduction)
definirEtape(4, 0.28)
while joueur.Parent and reste() > 1 do
	if joueur:GetAttribute("LangueOk") == true then break end
	task.wait(0.08)
end

-- 5) SES ARMES : une par une, celle qu'il a en main d'abord (PretChargement). La barre suit le vrai compte.
if Pret and total == 0 then
	local ok, n = pcall(Pret.preparerEcran) -- (module arrivé après le profil)
	if ok then total = n end
end
local faitAvant, bougeA = 0, os.clock()
while joueur.Parent and total > 0 and not passer do
	local ok, fait, attendues = pcall(Pret.progression)
	if not ok then break end
	if attendues == 0 then break end
	total = attendues or total -- (mémoire pleine : PretChargement retire des armes de la liste, la barre doit pouvoir finir)
	if fait > faitAvant then faitAvant, bougeA = fait, os.clock() end
	definirEtape(2, 0.28 + 0.68 * fait / total)
	if lblEtape then lblEtape.Text = lblEtape.Text .. "  " .. fait .. " / " .. total end
	local t = os.clock()
	if fait >= total or t - debut > ARMES.MAX or t - bougeA > ARMES.FIGEE then break end
	if boutonPasser and t - debut > ARMES.PASSER then boutonPasser.Visible = true end
	task.wait(0.1)
end
if boutonPasser then boutonPasser.Visible = false end

-- Attente douce pour atteindre DUREE_MIN (permet de voir les 6 balles s'enclencher proprement)
while joueur.Parent and (os.clock() - debut) < DUREE_MIN - 0.4 do
	task.wait(0.05)
end

-- 6) Barillet plein (6/6) + petit spin final satisfaisant
definirEtape(6, 1)
local finBalles = os.clock() + 1.5
while joueur.Parent and ballesChargees < 6 and os.clock() < finBalles do
	task.wait(0.04)
end
if barilletPivot then
	rotBarillet += 180
	TweenService:Create(barilletPivot, TweenInfo.new(0.45, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { Rotation = rotBarillet }):Play()
end
task.wait(0.32)

if Pret then pcall(Pret.couvrir, false) end

-- Annonce aux scripts du lobby que l'écran de chargement s'efface (permet au choix du starter de s'afficher juste dessous)
joueur:SetAttribute("ChargementFini", true)
task.wait(0.08)

-- Fondu cinématique de sortie (zoom subtil + transparence sur tous les éléments vectoriels)
pcall(function()
	local info = TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	if echelleContenu then
		TweenService:Create(echelleContenu, info, { Scale = echelleContenu.Scale * 1.06 }):Play()
	end
	for _, d in ipairs(gui:GetDescendants()) do
		if d:IsA("TextLabel") or d:IsA("TextButton") then
			TweenService:Create(d, info, { TextTransparency = 1, BackgroundTransparency = 1 }):Play()
		elseif d:IsA("ImageLabel") then
			TweenService:Create(d, info, { ImageTransparency = 1, BackgroundTransparency = 1 }):Play()
		elseif d:IsA("Frame") then
			TweenService:Create(d, info, { BackgroundTransparency = 1 }):Play()
		elseif d:IsA("UIStroke") then
			TweenService:Create(d, info, { Transparency = 1 }):Play()
		end
	end
end)

task.wait(0.48)
if connAnim then connAnim:Disconnect() end
if connViewport then connViewport:Disconnect() end
if gui then gui:Destroy() end
