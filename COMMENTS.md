# Yorum tebrikleri — günlük çalışma talimatı

Amaç: sistemin yayınladığı videolardaki mini soruya **doğru cevap yazan** kişilere kısa, samimi bir tebrik yanıtı vermek.
Kullanıcı kararı: yanıtlar **onay beklemeden doğrudan** gönderilir.

## Veri
- `comments/answers.json`: bölüm → doğru cevap (`value`, kabul edilen yazımlar `accept`, kısa çözüm `solution`),
  yayın linkleri (`posts`) ve yayın tarihi. Yeni bölüm yayınlanınca RUNBOOK adım 11'de buraya eklenir.
- `comments/replied.json`: yanıt verilen yorum kimlikleri (platform:comment_id). Aynı yoruma asla iki kez yanıt verme.

## Bağlantı (Windsor.ai for Social Media)
- Instagram: connector `instagram`, hesap `17841477361585882`
- TikTok: connector `tiktok_organic`, hesap `_000PeJo1WFQ3dzMZXH-Z87k6CxhqnShdnJo`
- YouTube: connector `youtube`, hesap `142045`
- Okuma: `get_fields` ile yorum alanlarını doğrula (Instagram: media_permalink, comment_id, comment_text, comment_username,
  comment_timestamp), `get_data` ile son 7 günü oku. Yazma: `execute_action` → `reply_to_comment`.

## Adımlar
1. Depoyu klonla; `comments/answers.json` ve `comments/replied.json` oku. Son 7 gün içinde yayınlanmış bölümleri al.
2. **`posts` boşsa** (4 Aralık sonrası toplu planlanan bölümler): `buffer_post_ids` içindeki her kimlik için Buffer `get_post`
   ile `status == sent` ise `externalLink`'i al, `posts.<platform>` olarak `answers.json`'a yaz (commit + push). Henüz yayınlanmadıysa atla.
   Bölümün Instagram kart serisi gönderisi de kapsama dahildir: `carousel_buffer_post_id` varsa Buffer `get_post` ile
   `externalLink`'i al (ilk seferde `posts.instagram_carousel` olarak kaydet).
   Her platform için yorumları oku; yalnızca bu bölümlerin linklerine (permalink / video kimliği) ait yorumlara bak.
   Hesabın kendi yorumlarını ve hesabın zaten @kullanıcıadı ile yanıt verdiği kişileri atla (başka bir sistem de yanıt veriyor olabilir).
3. `answer` alanı olmayan bölümleri (ispat, paradoks) atla. Şıklı sorularda (`value` bir harfse) yorumdaki şık harfi
   ya da `accept`'teki sayısal değer doğru sayılır. Hız testinde (`value` liste) üç cevabın hepsi doğru sırayla verilmişse doğrudur.
   Doğruluk kararı: yorumdaki sayıyı/ifadeyi çıkar (rakam, yazıyla sayı, "derece", "°" vb.). Yorumun verdiği nihai cevap
   `value` ile eşleşiyorsa doğru. Birden fazla farklı cevap yazan, emin olmayan ("110 mu?") ya da yalnızca başkasını etiketleyen
   yorumlar → yanıt verme. Yanlış cevaplara hiçbir şey yazma.
4. Doğru cevaplara yanıt: kısa, Türkçe, enerjik ve her seferinde biraz farklı; kullanıcı adını an (Instagram'da @kullanıcıadı).
   Örnek tonlar: "@ali Tam isabet! 110° 🎯 Tebrikler!", "Süpersin! Doğru cevap 110° 👏". Cevabı yazmak serbesttir (yorum zaten doğru).
   Hakaret/spam/uygunsuz yorumlara yanıt verme.
5. **Konu istekleri:** "şunu da anlatır mısınız", "X konusu gelsin" gibi bir konu isteyen yorumları `comments/requests.md`
   dosyasına ekle (tarih | platform | kullanıcı | istenen konu | yorum kimliği). Bunlara yanıt verme; haftalık rapor değerlendirir.
6. Her başarılı yanıttan sonra kimliği `replied.json`'a ekle. Sonunda commit + push.
7. Kullanıcıya kısa özet (SendUserMessage): platform başına kaç doğru cevap tebrik edildi; hata varsa açıkça yaz.
