# Haftalık performans raporu — pazartesi günleri

Amaç: geçen haftanın sonuçlarını kullanıcıya kısa ve anlaşılır biçimde sunmak ve konu sırasını buna göre önermek.

1. Depoyu klonla. `comments/answers.json` (bölümler ve linkler), `topics/plan.md`, `comments/requests.md` oku.
2. Veri topla (son 7 gün, gerekirse son 14 gün karşılaştırma için):
   - Buffer `get_aggregated_post_metrics` (organizasyon `6b0ec1ff2adf254c826fae01`, kanal bazında) ve gerekirse gönderi başına `get_post` (includeMetrics).
   - Windsor.ai (`instagram`, `tiktok_organic`, `youtube`): `get_fields` ile görüntülenme, beğeni, yorum, kaydetme, paylaşım,
     izlenme süresi gibi alanları bul; `get_data` ile video başına oku.
   Rakamları kod ile hesapla (dosyaya kaydet, toplam/ortalama/sıralama), tahmin etme.
   - **Zaman aşımı:** Windsor `get_data` "timed out" hatası verirse 30 sn bekleyip en fazla 3 kez yeniden dene; alan listesini
     küçült (ör. YouTube için önce yalnızca video_title, views, average_view_percentage). Hâlâ okunamazsa raporda o platformu
     "okunamadı" diye belirt, diğerleriyle devam et.
   - **YouTube gecikmesi:** YouTube istatistikleri 2-3 gün gecikmeli gelir. Son 3 günde yayınlanan videolar listede yoksa ya da
     çok düşük görünüyorsa bunu "henüz veri gelmedi" diye işaretle; düşük performans gibi yorumlama. Bir sonraki raporda tekrar bak.
3. Raporu bir doküman olarak hazırla (Docs türü varsa onunla): 
   - Haftanın özeti: toplam görüntülenme, etkileşim, takipçi değişimi (varsa), en iyi ve en zayıf video ve platform.
   - Video başına tablo (konu × platform × görüntülenme/beğeni/yorum/kaydetme).
   - Kart serilerinin (carousel) performansı.
   - **Kanca testi:** `hook_style`'a göre ortalama görüntülenme / izlenme süresi / yorum (stil başına en az 2 video yoksa
     "henüz erken" de). Hangi stil öndeyse sıradaki haftalarda onu daha sık kullanmayı öner.
   - **Süre ve tamamlanma:** video süresi ile ortalama izlenme süresi/oranı arasındaki ilişki (veri varsa).
   - Yorum tebrikleri: kaç doğru cevap, kaç kişi tebrik edildi.
   - **Konu istekleri:** `comments/requests.md`'deki istekleri grupla (kaç kişi hangi konuyu istedi).
   - **Öneriler (en fazla 3):** konu sırası değişikliği (iyi giden konunun devamını öne al, çok istenen konuyu ekle),
     yayın saati veya format önerisi — her biri veriye dayalı ve kısa.
4. Kullanıcıya rapor linkini ve 3-4 cümlelik özeti gönder (SendUserMessage + bildirim). Konu sırası değişikliği öneriyorsan
   "Uygulayayım mı?" diye sor; **kullanıcı onay verirse** `topics/plan.md`'yi güncelle, commit + push. Onaysız sıra değiştirme.
5. Veri okunamazsa (bağlantı hatası vb.) bunu açıkça yaz; eksik veriyi uydurma.
