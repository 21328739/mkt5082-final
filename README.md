# İki amaçlı tam kapsama yol planlaması (memetik NSGA-III)

MKT5082 Mobil Robotlar ve Uygulamaları dersi final ödevi. Mobil robot, başlangıç ve bitişi sabit bir yolla haritadaki bütün serbest hücreleri gezer. Yol uzunluğu (L) ve dönüş sayısı (T) birlikte en küçüklenir.

![Örnek haritada bulunan iki yol](ornek_sonuc.png)

## Çalıştırma

```bash
pip install -r requirements.txt
python ornek.py     # sade sürümü örnek haritada çalıştırır, yukarıdaki şekli çizer (birkaç saniye)
python analiz.py    # rapordaki Tablo II ve III, istatistik testleri
python sekil.py     # rapordaki Şekil 2 -> sonuclar.pdf
```

## Dosyalar

| Dosya | İçerik |
|---|---|
| `ornek.py` | Yöntemin sade sürümü: ızgara modeli, L ve T hesabı, yerel arama, ana döngü |
| `nsga3_secimi.py` | Seçim adımı (NSGA-III, Deb ve Jain 2014) |
| `sonuclar/sonuclar.json` | 5 harita x 100 koşu x 4 ayar: baskın olmayan (L, T) noktaları |
| `analiz.py` | Ortalama, standart sapma, Mann-Whitney + Holm, A12, baskınlık sayımı |
| `sekil.py` | Sonuç şekli |

`LPC6x`, LPC'nin altı kat iterasyonla çalıştırılmış halidir.

Rapordaki sonuçlar yöntemin tam sürümüyle alınmıştır. Çalışmanın makalesi hazırlandığı için tam sürüm, karşılaştırma yöntemlerinin kodu ve deney haritaları bu depoda yer almaz.
