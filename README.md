# Matematik Atölyesi — günlük geometri videoları

TYT/AYT geometri konularında her gün "5 kural + mini soru" formatında dikey video üreten sistem.

- `engine/render.py` — senaryodan animasyonlu video çizer (1080x1920, 30 fps)
- `engine/geo.py` — şekil koordinatlarını gerçek geometriyle hesaplayan yardımcılar
- `engine/voice.py` — seslendirme (Chatterbox, referans sesle) + Whisper ile anlaşılırlık kontrolü
- `engine/build.py` — ses + video + müzik + kontrol raporu
- `engine/publish.sh` — onaydan sonra videoyu `videos/` klasörüne koyar; Buffer herkese açık raw linkten çeker
- `episodes/` — her günün senaryosu, önizlemesi ve raporu
- `topics/plan.md` — konu sırası
- `RUNBOOK.md` — günlük otomatik çalışmanın adımları
- `engine/cards.py` — Instagram kart serisi (carousel) ve YouTube kapak görseli
- `engine/weekly.py` — haftalık tekrar videosu
- `COMMENTS.md` — her akşam: doğru cevaplara tebrik, konu isteklerini toplama
- `WEEKLY.md` — pazar: haftalık tekrar videosu · `REPORT.md` — pazartesi: performans raporu
