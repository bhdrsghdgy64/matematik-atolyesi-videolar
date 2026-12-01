# Haftalık tekrar videosu — pazar günleri

Amaç: o hafta (son 7 gün) yayınlanan bölümleri tek bir YouTube videosunda toplamak.

1. Depoyu klonla. `comments/answers.json` içinden son 7 günde yayınlanan bölümleri tarih sırasıyla al. 2'den az bölüm varsa
   kullanıcıya kısa bilgi ver ve bitir.
2. `python3 engine/weekly.py <bugünün tarihi> <bölüm-id> <bölüm-id> ...` → `weekly/<tarih>/weekly.mp4` ve `cover_youtube.jpg`.
   Videodan saniyede bir kare kontak sayfası çıkarıp bak; giriş kartının doğru göründüğünü kontrol et.
3. Kullanıcıya onaya gönder: weekly.mp4 + cover_youtube.jpg (SendUserFile) ve mesaj:
   "Haftanın tekrar videosu hazır (N konu, süre). Onaylarsan bugün 18:00'de YouTube'a yüklenecek. **onay** yazman yeterli."
   Telefona bildirim gönder.
4. Onay gelirse: videoyu `videos/weekly-<tarih>.mp4` olarak depoya koy, push et, raw linkin 200 döndüğünü doğrula.
   Buffer YouTube kanalına (`6b0ec4258541f09ecb08902f`) `customScheduled` `<tarih>T18:00:00+03:00`,
   `metadata.youtube = {type: "regularVideo", title: "Haftanın Tekrarı: <konular> | TYT AYT Geometri", categoryId: "27",
   isAiGenerated: <config.json ai_label>, madeForKids: false}`, açıklamada konuların listesi ve hashtag'ler.
   Kullanıcıya şunu da söyle: kapak görseli API ile yüklenemiyor; istersen cover_youtube.jpg'yi YouTube Studio → video → Küçük resim
   bölümünden yükleyebilirsin.
5. Onay gelmezse hiçbir şey paylaşma. Commit + push (weekly/<tarih>/ altında yalnızca cover_youtube.jpg; mp4 depoya sadece videos/ altında girer).
