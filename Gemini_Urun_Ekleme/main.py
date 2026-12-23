"""Gemini destekli ürün ekleme programı."""
import json
import os
from pathlib import Path

DOSYA = Path(__file__).with_name("urunler.json")
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
ALANLAR = ("urun_adi", "kategori", "seo_etiketleri", "satis_aciklamasi")
KRITIK_STOK = 5


def urunleri_oku():
    if not DOSYA.exists():
        return []
    return json.loads(DOSYA.read_text(encoding="utf-8"))


def urunleri_yaz(urunler):
    DOSYA.write_text(json.dumps(urunler, ensure_ascii=False, indent=2), encoding="utf-8")


def yanit_coz(metin):
    """Gemini yanıtını sözlüğe çevirir, eksik alan varsa ValueError verir."""
    veri = json.loads(metin)
    if not isinstance(veri, dict):
        raise ValueError("Yanıt bir JSON nesnesi değil.")
    eksik = [a for a in ALANLAR if not str(veri.get(a, "")).strip()]
    if eksik:
        raise ValueError("Yanıtta eksik alan var: " + ", ".join(eksik))
    return {a: veri[a] for a in ALANLAR}


def gemini_ile_uret(aciklama):
    from dotenv import load_dotenv
    from google import genai
    from google.genai import types

    load_dotenv()
    anahtar = os.getenv("GEMINI_API_KEY")
    if not anahtar:
        raise RuntimeError("GEMINI_API_KEY bulunamadı. .env dosyasını oluşturun.")
    yanit = genai.Client(api_key=anahtar).models.generate_content(
        model=MODEL,
        contents=aciklama,
        config=types.GenerateContentConfig(
            system_instruction=(
                "Verilen ürün açıklamasından bir e-ticaret kaydı hazırla. "
                "Türkçe yaz. Şu metin alanlarını içeren tek bir JSON nesnesi döndür: "
                "urun_adi, kategori, seo_etiketleri (virgülle ayrılmış), "
                "satis_aciklamasi (iki cümle)."
            ),
            response_mime_type="application/json",
        ),
    )
    return yanit_coz(yanit.text or "")


def siradaki_kod(urunler):
    en_buyuk = max((int(u["urun_kodu"].split("-")[1]) for u in urunler), default=0)
    return f"URN-{en_buyuk + 1:04d}"


def stok_durumu(stok):
    if stok == 0:
        return "STOKTA YOK"
    if stok < KRITIK_STOK:
        return f"KRİTİK STOK ({stok} adet)"
    return f"{stok} adet"


def sayi_al(soru, tur):
    while True:
        try:
            deger = tur(input(soru).strip().replace(",", "."))
        except ValueError:
            print("Geçerli bir sayı girin.")
            continue
        if 0 <= deger < float("inf"):
            return deger
        print("Değer negatif veya sonsuz olamaz.")


def yazdir(u):
    print(f"{u['urun_kodu']} | {u['urun_adi']} | {u['kategori']} | "
          f"{u['fiyat']:.2f} TL | {stok_durumu(u['stok'])}")


def urun_ekle(uretici=gemini_ile_uret):
    aciklama = input("Ürün açıklaması: ").strip()
    if not aciklama:
        print("Açıklama boş olamaz.")
        return
    fiyat = sayi_al("Fiyat (TL): ", float)
    stok = sayi_al("Stok: ", int)
    try:
        bilgiler = uretici(aciklama)
    except Exception as hata:
        print("Ürün kaydedilmedi:", hata)
        return
    urunler = urunleri_oku()
    yeni = {"urun_kodu": siradaki_kod(urunler), **bilgiler, "fiyat": fiyat, "stok": stok}
    urunler.append(yeni)
    urunleri_yaz(urunler)
    print("Kaydedildi:")
    yazdir(yeni)
    print("SEO:", yeni["seo_etiketleri"])
    print(yeni["satis_aciklamasi"])


def urun_listele():
    urunler = urunleri_oku()
    if not urunler:
        print("Kayıtlı ürün yok.")
    for u in urunler:
        yazdir(u)


def urun_ara():
    aranan = input("Ürün adı veya kodu: ").strip().casefold()
    bulunan = [u for u in urunleri_oku()
               if aranan and aranan in (u["urun_adi"] + " " + u["urun_kodu"]).casefold()]
    if not bulunan:
        print("Eşleşen ürün yok.")
    for u in bulunan:
        yazdir(u)


def main():
    islemler = {"1": urun_ekle, "2": urun_listele, "3": urun_ara}
    while True:
        secim = input("\n1-Ürün ekle  2-Listele  3-Ara  0-Çıkış: ").strip()
        if secim == "0":
            break
        islemler.get(secim, lambda: print("Geçersiz seçim."))()


if __name__ == "__main__":
    main()
