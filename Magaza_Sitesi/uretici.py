"""Gemini ile dört dosyalı mağaza sitesi üretir: products.json ve üç HTML sayfası.

Kullanım: python uretici.py "Mağaza tarifi"
Sonuç uretilen_site klasörüne yazılır. Görmek için o klasörde:
python -m http.server 8000, sonra http://localhost:8000
"""
import json
import os
import re
import sys
from pathlib import Path

HEDEF = Path(__file__).with_name("uretilen_site")
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
DOSYALAR = ("products.json", "index.html", "product.html", "contact.html")
ALANLAR = {"id", "ad", "kategori", "fiyat", "eski_fiyat", "stok", "puan", "gorsel", "kisa_aciklama", "ozellikler"}

TALIMAT = """Verilen mağaza tarifine göre statik bir e-ticaret sitesi yaz. Açıklama ekleme.
Her dosyadan önce tek başına bir satırda ayıraç olsun, sırayla:
=== products.json ===, === index.html ===, === product.html ===, === contact.html ===

products.json: en az 8 ürünlük dizi. Alanlar: id, ad, kategori, fiyat, eski_fiyat, stok, puan,
gorsel, kisa_aciklama, ozellikler (metin dizisi). gorsel biçimi:
https://placehold.co/600x400/ARKA/YAZI?text=Urun+Adi. En az iki ürünün stoku 5'ten az olsun.
Bütün sayfalar: Türkçe, mobil uyumlu, CSS ve JavaScript dosyanın içinde, aynı üst menü ve alt bilgi.
Sepet localStorage'da tutulsun, id="sepet-sayac" rozeti güncellensin, sepet bir pencerede açılsın.
index.html: tanıtım alanı, ada göre anlık arama, products.json'dan çıkan kategori düğmeleri,
indirim yüzdesi ve "Son X ürün!" uyarısı olan kartlar, product.html?id=... bağlantısı.
product.html: id'yi adresten okur, stoku aşmayan adet seçici, ürün yoksa "Ürün bulunamadı".
contact.html: üç bilgi kartı, dört soruluk akordeon, boş alan ve e-posta kontrolü yapan form."""


def bol(metin):
    """Yanıtı ayıraçlardan böler. Eksik ya da boş dosya varsa ValueError verir."""
    parcalar = re.split(r"^===\s*(\S+)\s*===\s*$", metin, flags=re.MULTILINE)
    sonuc = {}
    for ad, icerik in zip(parcalar[1::2], parcalar[2::2]):
        # Model bazen içeriği ``` işaretleri arasına koyar.
        icerik = re.sub(r"\A\s*```\w*\n|\n```\s*\Z", "", icerik).strip()
        sonuc[ad.lower()] = icerik
    eksik = [d for d in DOSYALAR if not sonuc.get(d)]
    if eksik:
        raise ValueError("Yanıtta eksik dosya var: " + ", ".join(eksik))
    return {d: sonuc[d] for d in DOSYALAR}


def denetle(dosyalar):
    """Ürün listesini ve sayfaların yarım kalmadığını denetler."""
    urunler = json.loads(dosyalar["products.json"])
    if not isinstance(urunler, list) or len(urunler) < 8:
        raise ValueError("products.json en az 8 ürünlük bir dizi olmalı.")
    for u in urunler:
        if not isinstance(u, dict) or ALANLAR - u.keys():
            raise ValueError("Eksik alanlı ürün var: " + str(u)[:80])
    if len({u["id"] for u in urunler}) != len(urunler):
        raise ValueError("Aynı id iki üründe kullanılmış.")
    for ad in DOSYALAR[1:]:
        if not dosyalar[ad].rstrip().lower().endswith("</html>"):
            raise ValueError(f"{ad} yarım kalmış.")
        if 'id="sepet-sayac"' not in dosyalar[ad]:
            raise ValueError(f"{ad} içinde sepet sayacı yok.")


def gemini_iste(tarif):
    from dotenv import load_dotenv
    from google import genai
    from google.genai import types

    load_dotenv()
    anahtar = os.getenv("GEMINI_API_KEY")
    if not anahtar:
        raise RuntimeError("GEMINI_API_KEY bulunamadı. .env dosyasını oluşturun.")
    yanit = genai.Client(api_key=anahtar).models.generate_content(
        model=MODEL, contents=tarif,
        config=types.GenerateContentConfig(system_instruction=TALIMAT, max_output_tokens=60000),
    )
    return yanit.text or ""


def main(tarif, iste=gemini_iste):
    print("Site üretiliyor, birkaç dakika sürebilir...")
    try:
        dosyalar = bol(iste(tarif))
        denetle(dosyalar)
    except Exception as hata:
        print("Site üretilemedi:", hata)
        return 1
    HEDEF.mkdir(exist_ok=True)
    for ad, icerik in dosyalar.items():
        (HEDEF / ad).write_text(icerik + "\n", encoding="utf-8")
        print("Yazıldı:", HEDEF.name + "/" + ad)
    return 0


if __name__ == "__main__":
    tarif = " ".join(sys.argv[1:]) or input("Mağaza tarifi: ").strip()
    sys.exit(main(tarif or "Ev bitkileri ve saksı satan sade bir dükkân"))
