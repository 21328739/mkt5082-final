# İki amaçlı tam kapsama yol planlaması (memetik NSGA-III)

MKT5082 Mobil Robotlar ve Uygulamaları dersi final ödevi. Mobil robot, başlangıç ve bitişi sabit bir yolla haritadaki bütün serbest hücreleri gezer. Yol uzunluğu (L) ve dönüş sayısı (T) birlikte minimize edilir.

![Örnek haritada bulunan iki yol](ornek_sonuc.png)

## Çalıştırma

```bash
pip install -r requirements.txt
python ornek.py     # yöntemi örnek haritada çalıştırır, yukarıdaki şekli çizer (birkaç saniye)
python analiz.py    # rapordaki Tablo II ve III, istatistik testleri
python sekil.py     # rapordaki Şekil 2 -> sonuclar.pdf
```

## Dosyalar

| Dosya | İçerik |
|---|---|
| `ornek.py` | Raporda anlatılan yöntem: ızgara modeli, L ve T hesabı, yerel maliyete göre konum seçimi, hamleler, ana döngü |
| `nsga3_secimi.py` | Seçim adımı (NSGA-III, Deb ve Jain 2014) |
| `sonuclar/sonuclar.json` | 5 harita x 100 koşu x 4 ayar: baskın olmayan (L, T) noktaları |
| `analiz.py` | Ortalama, standart sapma, Mann-Whitney + Holm, A12, baskınlık sayımı |
| `sekil.py` | Sonuç şekli |

`LPC6x`, LPC'nin altı kat iterasyonla çalıştırılmış halidir.

