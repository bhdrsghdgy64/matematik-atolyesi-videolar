"""Bölüm 002 — Hile (çarşamba): İki basamaklı sayıyı 11 ile çarpma.
Çalıştırınca aynı klasöre spec.json yazar ve bütün matematiği doğrular."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../engine"))


def hile11(n):
    """Hileyle n × 11 (n iki basamaklı): rakamları topla, ortaya yaz; toplam ≥ 10 ise 1 elde soldakine."""
    a, b = divmod(n, 10); s = a + b
    return (a + s // 10) * 100 + (s % 10) * 10 + b


# Hile bütün iki basamaklı sayılarda doğru mu?
for n in range(10, 100):
    assert hile11(n) == n * 11, n
# Neden: 11·(10a+b) = 100a + 10(a+b) + b
for a in range(1, 10):
    for b in range(10):
        assert 11 * (10 * a + b) == 100 * a + 10 * (a + b) + b

# Kural 1 örneği: 23 × 11, 2 + 3 = 5 → 253
assert 2 + 3 == 5 and 23 * 11 == 253 and hile11(23) == 253
# Kural 2 örneği: 78 × 11, 7 + 8 = 15 → 5 ortaya, 1 elde: 7 + 1 = 8 → 858
assert 7 + 8 == 15 and 7 + 1 == 8 and 78 * 11 == 858 and hile11(78) == 858
# Kural 3: 23 × 11 = 230 + 23
assert 23 * 10 == 230 and 230 + 23 == 253
# Deneme sorusu: 76 × 11 → 7 + 6 = 13 → 3 ortaya, 7 + 1 = 8 → 836
ANSWER = 76 * 11
assert ANSWER == 836 and hile11(76) == 836 and 7 + 6 == 13

C = 500  # diyagram alanının yatay ortası (genişlik 1000)


def T(x, y, s, size, color="white", **k):
    d = {"type": "text", "at": [x, y], "text": s, "size": size, "color": color}; d.update(k); return d


spec = {
  "topic": "11 ile Çarpma Hilesi", "rule_count": 3, "format": "hile", "publish_date": "2026-12-02",
  "caption": "11 ile çarpmanın 3 saniyelik hilesi 🤯 Bunu okulda öğretmediler!\n\n"
             "Rakamları topla, ortaya yaz; toplam 10 ya da fazlaysa 1'i soldakine ekle. "
             "Kaydet, sınavda işlem süresi kazan 📌\n\nSıra sende: 76 × 11 kaç? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz!",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet",
               "#hızlıhesap", "#matematikhileleri"],
  "cover_big": "3 SANİYEDE", "cover_sub": "hızlı hesap hilesi", "cover_pill": "TYT • KPSS • LGS",
  "scenes": [
    {"kind": "intro", "hook": "Bunu okulda öğretmediler!", "big": "11 İLE ÇARPMA", "accent": "11", "button": "3 SANİYEDE",
     "sub": "TYT • KPSS • LGS", "hook_style": "okul",
     "say": "Bunu okulda öğretmediler! On birle çarpmanın hilesi.",
     "sub_text": "Bunu okulda öğretmediler! 11 ile çarpmanın hilesi."},
    {"kind": "rule", "rule_index": 1, "badge": "HİLE 1/3", "title": "Rakamları topla, ortaya yaz", "points": {},
     "items": [
       T(C, 110, "23 × 11", 96),
       T(C - 150, 340, "2", 150, "cyan"),
       T(C + 150, 340, "3", 150, "cyan", step=1),
       T(C, 500, "2 + 3 = 5", 64, "yellow"),
       T(C, 340, "5", 150, "yellow")],
     "formula": [["23 × 11 = ", "white"], ["2", "cyan"], ["5", "yellow"], ["3", "cyan"]], "formula_size": 90,
     "note": "Uçlar aynı kalır, ortaya toplam gelir",
     "say": "Rakamları topla, ortaya yaz: iki yüz elli üç!",
     "sub_text": "Rakamları topla, ortaya yaz: 253!"},
    {"kind": "rule", "rule_index": 2, "badge": "HİLE 2/3", "title": "Toplam 10 veya fazlaysa", "points": {},
     "items": [
       T(C, 110, "78 × 11", 96),
       T(C - 150, 340, "7", 150, "cyan"),
       T(C + 150, 340, "8", 150, "cyan", step=1),
       T(C, 500, "7 + 8 = 15", 64, "yellow"),
       T(C, 340, "5", 150, "yellow"),
       T(C, 640, "1 elde → 7 + 1 = 8", 56, "magenta"),
       T(C - 150, 190, "+1", 60, "magenta", step=5)],
     "formula": [["78 × 11 = ", "white"], ["8", "magenta"], ["5", "yellow"], ["8", "cyan"]], "formula_size": 90,
     "note": "Elde olan 1'i soldaki rakama ekle",
     "say": "Toplam iki basamaklıysa, biri soldakine ekle: sekiz yüz elli sekiz!",
     "sub_text": "Toplam iki basamaklıysa, 1'i soldakine ekle: 858!"},
    {"kind": "rule", "rule_index": 3, "badge": "NEDEN?", "title": "Çünkü 11 = 10 + 1", "points": {},
     "items": [
       T(C, 130, "23 × 10 = 230", 76, "cyan"),
       T(C, 270, "23 × 1  =   23", 76, "magenta"),
       {"type": "seg", "from": [C - 260, 320], "to": [C + 260, 320], "color": "white", "width": 4},
       T(C, 430, "230 + 23 = 253", 76, "yellow"),
       T(C, 580, "2 | 2+3 | 3", 60, "white")],
     "formula": [["23 × 11 = ", "white"], ["230", "cyan"], [" + ", "white"], ["23", "magenta"]], "formula_size": 80,
     "note": "Bu hile iki basamaklı sayılar içindir",
     "say": "Neden mi? Çünkü on bir, on artı birdir.",
     "sub_text": "Neden mi? Çünkü 11, 10 artı 1'dir."},
    {"kind": "question", "badge": "SEN DENE", "title": "Sıra sende!", "subtitle": "Hileyi kullan, kaç saniyede buldun?",
     "countdown": False, "points": {},
     "items": [T(C, 330, "76 × 11 = ?", 130, "white")],
     "note": "Cevabını yorumlara yaz!",
     "say": "Sıra sende! Yetmiş altı çarpı on bir kaç? Yorumlara yaz!",
     "sub_text": "Sıra sende! 76 × 11 kaç? Yorumlara yaz!"},
    {"kind": "outro", "next": "Sezgiye ters bir gerçek", "say": "Kaydet, paylaş, takip et!"}],
  "answer": {"value": 836, "accept": ["836", "sekiz yüz otuz altı", "sekizyüzotuzaltı"],
             "solution": "7 + 6 = 13 → 3 ortaya, 1 elde: 7 + 1 = 8 → 836 (76 × 11 = 760 + 76 = 836)"}
}
assert spec["answer"]["value"] == 836 and "836" not in spec["caption"] and not any("836" in h for h in spec["hashtags"])
for sc in spec["scenes"]:
    assert "836" not in json.dumps(sc, ensure_ascii=False), "cevap videoda görünmemeli"
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı. Cevap:", ANSWER)
