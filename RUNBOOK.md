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

## Adımlar
1. **Depoyu al:** depoyu push erişimiyle oturuma ekle ve klonla. `config.json` dosyasını oku.
2. **Kurulum (arka planda başlat):** `bash engine/setup.sh` (~8-10 dk; Chatterbox modeli Hugging Face'ten iner).
3. **Bugün zaten planlı mı?** Buffer `list_posts` ile bugün 16:00 için planlanmış gönderi varsa yeni video üretme;
   kullanıcıya bugünkü videonun zaten planlı olduğunu kısaca yaz ve bitir. Ayrıca `topics/plan.md`'de durumu
   `onay bekliyor` olan bir bölüm varsa önce onu kullanıcıya hatırlat.
3b. **Günün formatı:** `config.json` → `weekly_formats` (bugünün gününe göre, İstanbul saati):
   - `kural` (pzt, sal, per, cmt, paz): 5 kural + mini soru (`episodes/001-aciortay/spec.py` örnek).
   - `hata` (çarşamba): "Bu hatayı yapma!" — giriş → SORU → YANLIŞ (✗, `badge_color: "red"`) → DOĞRU (✓, `"green"`) → KURAL →
     mini soru → çıkış; `rule_count: 4`, `"format": "hata"`. Örnek: `episodes/_ornek-hata/spec.py`. Konu, plandaki sıradaki
     konunun öğrencilerin en sık yaptığı hatası olur (konu sırası ilerlemez; plandaki konuya "+ hata" notu düş).
   - `zor` (cuma): "Zor soru cuması" — giriş (`hook: "Zor soru cuması!"`, `big: "ÇÖZEBİLİR MİSİN?"`, `accent: "ÇÖZEBİLİR"`,
     `button: "KAYDET"`) → `rule` sahnesi `badge: "ZOR SORU"`, `badge_color: "red"` (soruyu kur) → `rule` sahnesi `badge: "İPUCU"`
     (çözümü vermeden yol göster) → `question` sahnesi (`countdown: true`, `countdown_secs: 5`, `title: "Düşünme süresi!"`) → çıkış.
     `rule_count: 2`, `"format": "zor"`. Soru bu haftanın konularından, TYT/AYT'nin zor sorusu düzeyinde, tek sayısal cevaplı, `assert` ile doğrulanmış.
   Hata ve zor formatında da cevap videoda gösterilmez; `answer` alanına yazılır.
   - **YKS geri sayımı** otomatik: giriş ve çıkış sahnesinde "YKS'ye N gün" (config `yks_date`, TYT günü). `spec.publish_date`
     yayın gününe (bugün) ayarlanır.
4. **Konu seç:** `topics/plan.md` içindeki ilk `bekliyor` konusu. Bölüm klasörü: `episodes/NNN-kisa-ad/`.
5. **Senaryo yaz:** `episodes/001-aciortay/spec.py` örnek alınarak yeni `spec.py` yazılır.
   - Tam olarak 5 kural, 1 mini soru, giriş ve çıkış sahnesi. **Cevap sahnesi YOK** (kullanıcı isteği, 2 Aralık'tan itibaren):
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
    - Instagram: `metadata.instagram = {type: "reel", shouldShareToFeed: true, isAiGenerated: <config>, firstComment: <ilk yorum>}`
      İlk yorum her gün biraz farklı, soruya yönlendiren ve cevabı vermeyen kısa bir cümle; örn. "Cevabın kaç? 👇 Doğru bilenleri
      her akşam tebrik ediyoruz 🎯" / "Sen kaç buldun? Yaz bakalım 👇". Kart serisi gönderisine de benzer bir `firstComment` ekle.
    - YouTube: `metadata.youtube = {type: "short", title: <en fazla 100 karakter, #shorts ile>, categoryId: "27", isAiGenerated: <config>, madeForKids: false}`
    - TikTok: `metadata.tiktok = {title: <kısa başlık>, isAiGenerated: <config>}`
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
