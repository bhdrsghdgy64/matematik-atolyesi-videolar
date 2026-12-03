# Günlük çalışma talimatı (Matematik Atölyesi)

Bu dosya, her gün zamanlanmış görevle açılan Claude oturumunun izleyeceği adımlardır.
Amaç: günün geometri videosunu üretmek, kullanıcıya onaya göndermek ve onay gelirse
saat 16:00'da (Europe/Istanbul) Instagram Reels, YouTube Shorts ve TikTok'ta yayınlamak.

## Sabitler
- Depo: `bhdrsghdgy64/matematik-atolyesi-videolar` (herkese açık; onaylanan videolar `videos/` klasörüne konur)
- Buffer organizasyonu: `6b0ec1ff2adf254c826fae01` ("My organization")
- Buffer kanalları:
  - YouTube "Matematik Atölyesi": `6b0ec4258541f09ecb08902f`
  - TikTok "matematik.atolyesi_": `6b0ec3ce8541f09ecb088daf`
  - Instagram (işletme) "matematik.atolyesi_": `6b0ec2ed8541f09ecb088730`
- Yayın saati: her gün 16:00 (+03:00)
- Onay: **her video yayından önce kullanıcı onayı gerekir** (kullanıcı aksini söyleyene kadar).
- Ayarlar: `config.json` (ses motoru, yapay zekâ etiketi vb.)

## ⚠️ ÖNCE OKU — 4 Aralık 2026 kararları (aşağıdaki eski kurallarla çelişirse BUNLAR geçerli)
1. **Haftalık toplu plan (4–10 Aralık):** Kullanıcı bu haftanın 7 videosunu ÖNCEDEN ONAYLADI ve "bir hafta benden onay
   istemeden saatinde at" dedi. Videolar Buffer'da her gün 16:00'ya planlandı (`topics/haftalik-plan.md`).
   Bu tarihlerde günlük görev: **yeni video üretme, onay isteme, bildirim (PushNotification) gönderme.** Yalnızca:
   (a) Buffer'da bugünkü 3 gönderinin `scheduled`/`sent` olduğunu kontrol et (hata varsa PushNotification ile bildir);
   (b) dünkü bölümün gönderileri `sent` ise `get_post` ile `externalLink`'leri al, `comments/answers.json`'a `posts` olarak yaz,
   `topics/kullanilan.md` ve `topics/haftalik-plan.md`'de "yayınlandı" yap, commit + push; (c) SendUserMessage ile tek satır özet.
   11 Aralık'tan itibaren normal akışa dön (onay gerekir).
2. **Tarz = HİKÂYE MOTORU** (`engine/story.py`, `"style": "story"`, `"theme": "light"`): kullanıcının referans videosuna göre.
   Bütün formatlar bu motorla üretilir; `engine/build.py` (eski slayt tarzı) KULLANILMAZ. Örnekler: `episodes/004-dogum-gunu`,
   `005`…`009`, `003-sonsuz-toplam`. Kurallar:
   - **Ses tek parça:** metnin tamamı ElevenLabs `with-timestamps` ile tek seferde okunur (kesik cümle yok). `ELEVENLABS_API_KEY`
     ve `ELEVENLABS_VOICE_ID` ortam değişkenleri gerekir; yoksa Chatterbox'a DÜŞME — üretmeyi durdur ve kullanıcıya bildir.
   - **Ekranda tek odak**, beyaz kâğıt zemin + koyu altın vurgu; sol üstte küçük etiket (`label`), isteğe bağlı italik `title`.
     Görseller söylendiği kelimede belirir (`cue: {"at": "kelime", "n": k, "dt": sn}`). Görsel türleri: big, lines, square, graph, geo, end.
   - **Anlatım hikâye gibi:** izleyiciye bir şey yaptıran/soran kanca → örnek → şaşırtıcı sonuç → neden → sınav bağlantısı →
     soru ya da düşündüren kapanış. ~130 kelime/dk, 35–50 sn. Sayıları `text`'te yazıyla, `sub`'da rakamla yaz.
   - Soru varsa `answer` alanı doldurulur (yorum tebrik görevi kullanır); `yt_title`, `tt_title`, `first_comment` alanları da doldurulur.
   - Cue kelimesi başka bir kelimenin başı olmasın ("iki" → "ikilileri" de eşleşir): kontak sayfasında senkronu kontrol et.
3. Kart serisi (19:00 carousel) hikâye tarzında üretilmiyor (kullanıcı ayrıca isterse eklenir).
4. **Buffer ücretsiz planı Instagram `firstComment`'i reddediyor** ("First comment requires a paid plan") → `firstComment` gönderme; soru açıklama metninde zaten var.

## Tarz: ses, hareket, anlatım (3 Aralık — ESKİ, yalnızca build.py için; yukarıdaki 4 Aralık kararları önceliklidir)
- **Ses:** ElevenLabs. `ELEVENLABS_API_KEY` ve `ELEVENLABS_VOICE_ID` ortam değişkenleri tanımlıysa `build.py` otomatik
  ElevenLabs kullanır (anahtar ASLA depoya yazılmaz; depo herkese açık). Tanımlı değilse Chatterbox'a düşer — bu durumda
  kullanıcıya onay mesajında "ElevenLabs anahtarı bulunamadı, eski sesle üretildi" diye açıkça yaz.
  ElevenLabs'e erişim hatası (403/bağlantı) olursa kullanıcıya Ayarlar → Yetenekler'de `api.elevenlabs.io` iznini sor.
- **Hareket:** `config.json` → `"motion": true` (yazılar zıplayarak gelir, kamera yavaş yakınlaşır, formül anında "punch",
  sahneler kayarak geçer, arka planda süzülen semboller, whoosh/pop/ding ses efektleri). Kapatma — yalnızca kullanıcı isterse.
  Diyagramda her 2-3 saniyede bir yeni şey belirmeli; uzun süre sabit duran ekran olmasın (öğeleri `step` veya `t0/t1` ile yay).
- **Anlatım:**
  1. **Kanca = izleyiciye soru ya da yaygın yanlış inanç** ("…sonuç sonsuz olur, değil mi?", "Herkes C diyor ama…"). Konu adıyla başlama.
  2. **İkinci sahne kancayı kırar** ("Hayır!", "Yanlış!") ve **gündelik bir benzetme** kullanır (çikolata, pizza, para, telefon şarjı…).
  3. **"Sen" dili**, kısa cümleler, ünlem; ders anlatır gibi değil arkadaşına anlatır gibi.
  4. **Sonucu ayrı bir "açıklama" anında ver** (badge `SONUÇ`), öncesinde merak bırak ("Peki sende ne birikti?").
  5. Varsa **TYT/AYT bağlantısı** tek sahnede ("Sınavda bu formülle 5 saniyede bulursun").
  6. **Çıkış merak bırakır** ("Takip et, yarın beş saniyelik test var!") — yarının formatına göre.
  7. Emoji başlıklarda/ekran yazısında kullanma (font çizemiyor); yalnızca açıklama metninde.
  8. `say` içinde kısaltmaları harf harf yaz: "A, ye, te" (AYT), "Te, ye, te" (TYT), "ke, pe, se, se" (KPSS); ElevenLabs "AYT"yi "ayet" okuyor.

## Adımlar
1. **Depoyu al:** depoyu push erişimiyle oturuma ekle ve klonla. `config.json` dosyasını oku.
2. **Kurulum (arka planda başlat):** `bash engine/setup.sh` (~8-10 dk; Chatterbox modeli Hugging Face'ten iner).
3. **Bugün zaten planlı mı?** Buffer `list_posts` ile bugün 16:00 için planlanmış gönderi varsa yeni video üretme;
   kullanıcıya bugünkü videonun zaten planlı olduğunu kısaca yaz ve bitir. Ayrıca `topics/plan.md`'de durumu
   `onay bekliyor` olan bir bölüm varsa önce onu kullanıcıya hatırlat.
3b. **Günün formatı:** `config.json` → `weekly_formats` (bugünün gününe göre, İstanbul saati). Fikir bankası:
   `topics/fikirler.md`; kullanılan fikirleri `topics/kullanilan.md`'ye yaz, aynı fikri 60 gün içinde tekrarlama.
   Bütün formatlarda: ilk 1-2 saniyede güçlü kanca, YKS geri sayımı otomatik, cevap videoda GÖSTERİLMEZ (varsa `answer`
   alanına yazılır), hedef süre aşağıda. Her formatta matematik `assert` ile doğrulanır.
   - **Pzt `tuzak` — Tuzak soru (15-20 sn):** giriş (kanca: "Bu soruda herkes yanılıyor!") → `question` sahnesi
     (`badge: "TUZAK SORU"`, `badge_color: "red"`, 5 şık `options`, `countdown_secs: 5`, `note: "Cevabını yorumlara yaz!"`)
     → kısa çıkış. Çeldiricilerden biri öğrencilerin en sık yaptığı hata olmalı. Örnek: `episodes/_ornek-tuzak/spec.py`.
     `answer.value` = doğru şık harfi; `accept`'e harf ve sayısal değer yazılır.
   - **Sal `ispat` — Görsel ispat (18-25 sn, KONUŞMASIZ, müzikli):** bütün sahnelerde `"silent": true` ve `"dur"`.
     Hareketli parçalar (`type: "piece"`, `t0/t1`, `from/to`), `show/hide` ile beliren etiketler. Bir formül/teoremin
     "neden doğru olduğunu" gösterir (Pisagor, üçgenin iç açıları 180°, (a+b)², 1+3+5+…=n², daire alanı, trapez alanı…).
     Çıkış: "Arkadaşına gönder, kaydet!". Örnek: `episodes/_ornek-ispat/spec.py`. Soru/cevap yok.
     Yapay ses olmadığı için `isAiGenerated: false` gönderilir (müzik ve animasyon yapay zekâ ile üretilmiş gerçekçi içerik değil).
   - **Çar `hile` — Hızlı hesap hilesi (20-30 sn):** giriş ("Bunu okulda öğretmediler!") → 2-3 `rule` sahnesi
     (`badge: "HİLE"`, adım adım, formül satırlarıyla örnek) → `question` (`badge: "SEN DENE"`, `countdown: false`, tek
     deneme sorusu, `note: "Cevabını yorumlara yaz!"`) → çıkış. Örnek fikirler: 11 ile çarpma, 5 ile biten sayının karesi,
     %'yi tersine çevirme (%8'i 25 = %25'i 8), 9 ile bölünebilme. `answer` = deneme sorusunun cevabı.
   - **Per `paradoks` — Sezgiye ters gerçek (20-30 sn):** giriş (kanca: "Bu imkânsız gibi ama doğru") → iddia → 1-2 `rule`
     sahnesinde kısa ve doğru açıklama (0,999…=1, doğum günü paradoksu, Monty Hall, sonsuz otel, kâğıdı 42 kez katlamak…)
     → `question` (`badge: "SENCE?"`, `countdown: false`, "Buna inanıyor musun? Yorumlara yaz!") → çıkış. Soru/cevap yok
     (tebrik yapılmaz). Açıklama matematiksel olarak doğru olmalı; olasılıkları kodla hesapla.
   - **Cum `hiz` — Hız testi (20-25 sn):** giriş (`big: "5 SANİYEDE ÇÖZ"`) → 3 `question` sahnesi, her biri tek soru
     (`badge: "1/3"`, `"2/3"`, `"3/3"`, `countdown_secs: 4`, şıksız, işlem/mantık sorusu, kolaydan zora) → çıkış
     ("Kaçını bildin? Yorumlara yaz!"). `answer.value` = üç cevap sırayla (ör. [12, 45, 7]); tebrik, üçünü de doğru yazanlara.
   - **Cmt `gunluk` — Günlük hayat matematiği (20-30 sn):** giriş (kanca: "Günde 1 çay parası 10 yılda ne eder?") → 2-3
     `rule` sahnesi (büyük sayılar formülle, hesap adım adım) → `question` (`badge: "SEN HESAPLA"`, kısa soru) → çıkış.
     Bütün rakamları kodla hesapla, varsayımları ekranda yaz (ör. "faiz yok", "yıllık %40"). Güncel fiyat kullanma, yuvarlak varsayım kullan.
   - **Paz `kural` — 5 kural + mini soru (≤ 45 sn):** `topics/plan.md`'deki sıradaki konu; bu günün kart serisi (19:00) var.
     Örnek: `episodes/001-aciortay/spec.py`.
   - **Kart serisi:** yalnızca `kural`, `hile` ve `gunluk` günlerinde (en az 3 `rule` sahnesi varsa) üretilir ve 19:00'da paylaşılır.
4. **Konu seç:** `topics/plan.md` içindeki ilk `bekliyor` konusu. Bölüm klasörü: `episodes/NNN-kisa-ad/`.
5. **Senaryo yaz:** `episodes/001-aciortay/spec.py` örnek alınarak yeni `spec.py` yazılır.
   - (`kural` formatı için) tam olarak 5 kural, 1 mini soru, giriş ve çıkış sahnesi. **Cevap sahnesi YOK** (kullanıcı isteği, 2 Aralık'tan itibaren):
     cevap videoda, açıklama metninde ve hashtag'lerde asla gösterilmez/söylenmez.
     Mini soru sahnesi: `"countdown": false`, `subtitle: "Cevabını yorumlara yaz!"`, `note: "Cevaplar yorumlarda!"`,
     `say`: "Şimdi sıra sende! iks kaç derece? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz!"
     Doğru cevap spec'te yalnızca `"answer": {"value": ..., "accept": [kabul edilecek yazımlar], "solution": "kısa çözüm"}`
     alanında tutulur (yorum yanıtlamada kullanılır). Açıklama metni "Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz!" ile biter.
   - Kurallar müfredata uygun, doğru ve TYT/AYT'de gerçekten soru çıkan kurallar olmalı.
   - Bütün şekil koordinatları `engine/geo.py` ile hesaplanır; her kuralın ve mini sorunun geometrisi
     `assert` ile doğrulanır (ör. açıortay oranı, çizilen açının gerçekten sorudaki değer olması).
   - Mini soru yalnızca o günün kurallarıyla çözülebilmeli, tek sayısal cevabı olmalı; cevap `assert` ile kontrol edilir.
   - `say` metinleri: kısa (en fazla ~15 kelime), sayılar yazıyla ("yüz on derece"), nokta adları okunuşla
     ("a be bölü a ce", "be de", "e ce"), x harfi "iks" yazılır. Ton: enerjik ama doğal öğretmen.
   - **Kısa ve hızlı (hedef ≤ 45 sn, config `target_max_seconds`):** giriş `say` en fazla 8 kelime; her kural `say` en fazla
     10 kelime (kuralın özü, gerisi ekrandaki formül ve notta); soru `say` en fazla 12 kelime; çıkış en fazla 7 kelime.
     İlk 2 saniyedeki kanca güçlü ve merak uyandırıcı olmalı.
   - **Altyazı:** her sahnenin konuşması ekrana kelime kelime yazılır. `say` içinde okunuş yazımı varsa ("a be bölü a ce",
     "yüz on derece", "iks") ekranda doğru görünmesi için aynı cümlenin yazılı halini `sub_text` alanına koy
     ("AB / AC = BD / DC", "110°", "x"). Kelime sayısı mümkünse `say` ile yakın olsun.
   - **Kanca testi (hook_style):** giriş sahnesine `"hook_style"` yaz ve sırayla dön: `soru` ("Açıortay sorusu mu?"),
     `tuzak` ("Bu soruda herkes yanılıyor!"), `meydan` ("3 saniyede çözebilir misin?"), `vaat` ("Bu 5 kuralla soru kaçmaz!").
     Bir önceki bölümün stilini `comments/answers.json`'dan oku ve sıradakini seç; stil `answers.json`'a da yazılır.
     Haftalık rapor stilleri karşılaştırır.
   - Çıkış sahnesinde `next` = plan listesindeki bir sonraki konu.
   - `caption` ve `hashtags` doldurulur. Hashtag'ler her zaman şunları içerir: #matematik #geometri #yks #tyt #ayt #kpss #lgs
     #reels #keşfet + konuya özel 1-2 etiket (ör. #açıortay). En fazla 12 hashtag.
6. **Önizleme:** `python3 engine/build.py episodes/NNN-... --preview` → `out/preview.png` dosyasını Read ile aç ve bak:
   yazı taşması, üst üste binen etiket, şeklin alan dışına çıkması, yanlış renk/etiket var mı? Düzelt ve tekrarla.
7. **Üret:** `MODELS=~/models python3 engine/build.py episodes/NNN-...` (arka planda; ~15 dk). Bitince `out/report.json`:
   `min_clarity` 0.85'in altındaysa o sahnenin `out/voice/sN_t*` dosyalarını sil, `TAKES=3` ile yeniden çalıştır.
7a. **Süre kontrolü:** `out/report.json` → `duration` 48 sn'yi geçiyorsa en uzun sahnelerin `say`/`sub_text`'ini kısalt,
    yalnızca değişen sahnelerin `out/voice/sN_*` dosyalarını sil ve 7. adımı tekrarla (en fazla 2 tur).
7b. **Kart serisi ve kapak:** `python3 engine/cards.py episodes/NNN-...` → `out/cards/01.jpg...` (Instagram carousel:
    kapak + 5 kural + soru kartı, 1080x1350) ve `out/cover_youtube.jpg`. Kartlara Read ile bak (taşma/çakışma).
    Soru kartında cevap OLMAMALI.
8. **Görsel kontrol:** final.mp4'ten saniyede 1 karelik bir kontak sayfası çıkar ve bak (boş kare, kayma, kesik yazı).
   Ayrıca mini sorunun cevabını bir kez daha elle çöz.
9. **Kaydet:** `spec.py`, `spec.json`, `out/preview.png`, `out/report.json`, `out/timing.json` ve plan güncellemesini
   (`onay bekliyor`) commit'leyip `main`'e gönder.
10. **Onaya gönder:** final.mp4'ü ve kartları (tek bir kontak sayfası resmi yeterli) SendUserFile ile gönder; SendUserMessage ile konu, açıklama metni (caption) ve
    "Onaylıyorsan **onay** yaz; video bugün 16:00'da Instagram, YouTube ve TikTok'ta, kart serisi 19:00'da Instagram'da
    yayınlanacak. Değişiklik istersen yaz." mesajı.
    Telefona bildirim gönder (PushNotification varsa).
11. **Onay gelirse:** önce `bash engine/publish.sh episodes/NNN-...` ile videoyu depoya yükle (herkese açık raw linki; `curl -sIL` ile 200
    döndüğünü doğrula; onaydan önce asla yükleme). Sonra Buffer `create_post` ile 3 kanala `mode: customScheduled`, `dueAt: <bugün>T16:00:00+03:00`,
    `schedulingType: automatic`, video asset = Release linki. Saat 16:00 geçtiyse kullanıcıya sor (hemen mi, yarın mı).
    - Video asset'i: `{video: {url: <raw link>, metadata: {thumbnailOffset: 1800}}}` (Instagram ve TikTok'ta kapak = "BU 5 KURALI KAYDET" karesi;
      YouTube'da thumbnailOffset gönderme).
    - Instagram: `metadata.instagram = {type: "reel", shouldShareToFeed: true, isAiGenerated: <config; ispat formatında false>, firstComment: <ilk yorum>}`
      İlk yorum her gün biraz farklı, soruya yönlendiren ve cevabı vermeyen kısa bir cümle; örn. "Cevabın kaç? 👇 Doğru bilenleri
      her akşam tebrik ediyoruz 🎯" / "Sen kaç buldun? Yaz bakalım 👇". Kart serisi gönderisine de benzer bir `firstComment` ekle.
    - YouTube: `metadata.youtube = {type: "short", title: <en fazla 100 karakter, #shorts ile>, categoryId: "27", isAiGenerated: <config; ispat formatında false>, madeForKids: false}`
    - TikTok: `metadata.tiktok = {title: <kısa başlık>, isAiGenerated: <config; ispat formatında false>}`
    - Metin: caption + hashtag'ler.
    - **Kart serisi (carousel):** kartları `videos/cards/NNN-.../` altına koyup push et (publish.sh ile aynı mantık; raw linkler),
      her linkin 200 döndüğünü doğrula. Buffer Instagram kanalına `customScheduled` `<bugün>T19:00:00+03:00`,
      `metadata.instagram = {type: "post", shouldShareToFeed: true}`, assets = kartlar sırayla
      (`{image: {url, metadata: {altText: "<kart başlığı>"}}}`), metin: "<konu>: 5 kural tek yerde 📌 Kaydet, sınavdan önce bak! ..." + hashtag'ler.
    Gönderiler yayınlanınca (`get_post` ile `externalLink` alınır) bölümü `comments/answers.json`'a ekle (cevap, kabul edilen yazımlar,
    kısa çözüm, 3 platform linki, tarih, kart serisinin Buffer gönderi kimliği `carousel_buffer_post_id`, `hook_style`, video süresi `duration`). Sonra formül arşivini güncelle (`python3 engine/archive.py` → docs/index.html) ve planı `yayınlandı (TARİH)` yap, commit + push. Kullanıcıya hangi kanallara hangi saatte planlandığını yaz.
12. **Değişiklik istenirse:** senaryoyu düzelt, 5-11 arası adımları tekrarla. **Onay gelmezse hiçbir şey paylaşma.**

## Sorun çıkarsa
- Model indirilemezse (Hugging Face erişimi): kullanıcıya Ayarlar → Yetenekler'de `huggingface.co` ve `*.hf.co` izni olduğunu kontrol etmesini söyle.
- Buffer hatası: hatayı kullanıcıya olduğu gibi bildir; aynı gönderiyi iki kez oluşturma (önce `list_posts` ile kontrol et).
- Hiçbir durumda onaysız paylaşım yapma.
