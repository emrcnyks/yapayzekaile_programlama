# Mağaza sitesi

- `uretici.py`: Mağaza tarifini Gemini'ye gönderir, dönen dört dosyayı denetleyip `uretilen_site` klasörüne yazar.
- `ornek_site`: Aynı kurallara göre hazırlanmış örnek mağaza. Bu klasör `uretici.py` çıktısı değildir.

## Örnek siteyi açma

```
cd ornek_site
python -m http.server 8000
```

Tarayıcıda http://localhost:8000 adresine gidin. Dosyaya çift tıklayınca ürünler yüklenmez, çünkü tarayıcı `products.json` dosyasını yalnızca sunucudan okur.

## Yeni site üretme

```
pip install -r requirements.txt
```

`.env.example` dosyasını `.env` adıyla kopyalayıp Gemini anahtarınızı yazın, sonra `python uretici.py "Mağaza tarifi"` çalıştırın.
