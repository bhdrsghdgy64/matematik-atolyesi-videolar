# Gece Bekçisi — ikinci kanal (kurallı korku, etkileşimli)

"Sen" diye anlatılan, kurallı bir gerilim dizisi. Her bölüm sonunda A/B sorulur; **en çok yorum alan seçenek bir sonraki
nöbetin başlangıcı olur.** 7 nöbet = 1 sezon.

- Motor: `engine/korku.py` (ses ve zamanlama `engine/story.py` ile ortak: ElevenLabs tek parça + kelime zamanları)
- Bölüm: `dizi/gece-bekcisi/NN/spec.py` → `spec.json`
- Kanal adı / kullanıcı adı şimdilik yer tutucu: `GECE DOSYASI` / `@gecedosyasi` (spec'te `brand`, `handle`)

## Üretim
```
python3 engine/korku.py dizi/gece-bekcisi/01 --preview   # bölüm başına bir kare -> out/preview.png
python3 engine/korku.py dizi/gece-bekcisi/01 --draft     # SESSİZ taslak (tahmini zamanlama) -> out/draft.mp4
python3 engine/korku.py dizi/gece-bekcisi/01             # ElevenLabs sesiyle -> out/final.mp4
```
Gerekenler: `pip install pycairo librosa soundfile`, yazı tipleri **Oswald** ve **Special Elite** (Türkçe karakterli),
seslendirme için `ELEVENLABS_API_KEY` ve `ELEVENLABS_VOICE_ID` (anahtar asla depoya yazılmaz). Korku dizisi için
matematik kanalından farklı, alçak ve sakin bir anlatıcı sesi seçilmeli.

## Kurallar (özgünlük)
- Başka bir dizinin mekânını, kurallarını, karakterlerini kopyalama; tür ve format serbest, hikâye bizim.
- Her bölüm tek bir yeni kural ihlali / gerilim anı + sonda gerçek bir ikilem (iki seçenek de makul olmalı).
- Açıklamada: "Bu bir kurgudur. Seslendirme yapay zekâ ile üretilmiştir." ve YouTube'da sentetik içerik etiketi.

## Sezon 1 durumu
| Nöbet | Konu | Durum |
|---|---|---|
| 1 | İlk nöbet: 3 kural, 7. kat belirir, kapıdaki ses | taslak (ses bekliyor) |
| 2 | Seçime göre: A) kapıyı açtın / B) kurala uydun | yorumları bekliyor |
