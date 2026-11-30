# Ramazan Umre Turları web sitesi

2027 Ramazan Umresi programlarının tanıtım ve ön kayıt sitesi. Organizasyon Yeşil Turizm'e (TÜRSAB 12281) aittir. Site statik olarak GitHub Pages'te yayınlanır.

## Yapı

- `index.html`: Ana sayfa. Program kartları, Ramazan takvimi, otel galerisi ve ön kayıt formu burada.
- `program-*.html`: Her programın satış sayfası.
- `konaklama.html`, `hakkimizda.html`, `sss.html`, `iletisim.html`: İç sayfalar.
- `assets/site.css`, `assets/site.js`: Bütün sayfaların ortak stili ve davranışları (menü, galeri, WhatsApp formu).
- `images/otel/`: Hidaya Towers'ta kendi çektiğimiz fotoğraflar. `images/genel/`: Kâbe ve Medine görselleri.

## Bilgileri güncellemek

Fiyatlar, gün sayıları, iletişim bilgileri ve metinler `tools/build.py` dosyasının en üstünde tutulur. Değişiklik yaptıktan sonra sayfaları yeniden üretmek için depo kökünde şu komutu çalıştırın:

```
python3 tools/build.py
```

Üretilen `.html` dosyalarını elle düzenlemeyin. Betik bir sonraki çalıştırmada bu dosyaların üzerine yazar.

## Ön kayıt

Form doldurulduğunda bilgiler hazır bir WhatsApp mesajına dönüşür ve +90 540 445 44 43 numarasına gönderilir. Sunucu ya da veritabanı yoktur.
