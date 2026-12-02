#!/usr/bin/env python3
"""Sitenin tüm HTML sayfalarını tek bir veri kaynağından üretir.

Kullanım (depo kökünden):  python3 tools/build.py

Fiyat, tarih, otel gibi bilgileri değiştirmek için aşağıdaki SITE ve PROGRAMS
verisini düzenleyip betiği tekrar çalıştırın. Üretilen .html dosyalarını
elle düzenlemeyin; bir sonraki çalıştırmada üzerine yazılır.

Yeni bir .jpg fotoğraf eklediyseniz önce  python3 tools/webp.py  çalıştırın:
hafif .webp kopyasını üretir, bu betik de görseli <picture> ile sunar.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITE = {
    "name": "Ramazan Umre Turları",
    "domain": "ramazanumreturlari.com",
    "url": "https://ramazanumreturlari.com/",
    "firma": "Yeşil Turizm",
    "tursab": "12281",
    "unvan": "16 YT Yeşil Turizm",  # TÜRSAB kaydındaki adı (tursab.org.tr/acenta-arama, belge no 12281)
    "tursab_url": "https://www.tursab.org.tr/acenta-arama",  # TÜRSAB'ın üye acenta sorgulama sayfası
    "iata": "88224964",
    "wa_show": "+90 540 445 44 43",
    "wa_tel": "+905404454443",
    "ofis_show": "+90 224 220 11 88",
    "ofis_tel": "+902242201188",
    "email": "ramazanumreturlari@hotmail.com",
    "adres": "Aktarhüssam Mah. Fevzi Çakmak Cad. Grup Apt. No:35 D:5, Osmangazi / Bursa",
    "google": "https://www.google.com/maps?cid=3019149046090877909",
    "maps": "https://www.google.com/maps/search/?api=1&query=Aktarh%C3%BCssam+Mah.+Fevzi+%C3%87akmak+Cad.+No%3A35+Osmangazi+Bursa",
    "saat": "Hafta içi 09:00 – 18:00",
}

# Bilgiler Yeşil Turizm'in 2027 Ramazan umresi broşürlerinden alınmıştır.
D = dt.date
# Ramazan 2027 yaklaşık tarihleri (takvimde arka plan olarak gösterilir)
RAMAZAN = {"start": D(2027, 2, 8), "last10": D(2027, 2, 27), "bayram": D(2027, 3, 9)}
TL = (D(2027, 2, 5), D(2027, 3, 18))  # takvim ekseninin başı ve sonu

INCLUDED = [
    "Ekonomik sınıf gidiş – dönüş uçak bileti",
    "Suudi Arabistan umre vizesi işlemleri ve ücretleri",
    "Havalimanında karşılama ve uğurlama",
    "Diyanet kimlik kartı ve umre seyahat sigortası",
    "Mekke ve Medine'de belirtilen ekonomik otellerde konaklama",
    "Havalimanı – otel ve Mekke – Medine arası transferler",
    "Mekke ve Medine'deki tüm ziyaretler",
    "Tenim, Hudeybiye, Cirane ve Arafat umreleri",
    "Sabah kahvaltısı ve akşam yemeği",
    "Yeşil Turizm rehberlik hizmetleri",
    "Umre rehberi kitabı",
    "Seyahat çantası, omuz çantası ve terlik çantası",
    "5 litre zemzem",
]
INC_TOP = [0, 1, 4, 5, 7, 8]  # program sayfasında ilk görünen dahil hizmetler
EXCLUDED = ["Her türlü kişisel harcama ve otel ekstraları", "Yurt dışı çıkış harcı", "Tur programında olmayan ekstra geziler"]
NOTES = [
    "Vize alındıktan sonraki iptallerde 300 USD masraf bedeli alınır.",
    "Uçak bileti kesildikten sonraki iptallerde 250 USD bilet ceza bedeli alınır.",
    "Vize ücretlerinde ve havayolu şirketinin tarih ya da fiyatlarında olabilecek değişiklikler programa yansıtılır.",
    "Vize ve bilet işlemleri için ödemenin tamamlanmış olması gerekir. Ödemesini tamamlayan misafirlerimiz sonradan gelen zamlardan etkilenmez.",
    "Tur dönüş tarihinden önce dönmek isteyen yolcularımızın bilet ve transfer ücretleri kendilerine aittir.",
]
KIDS = [("0–2 yaş", 550), ("3–5 yaş", 900), ("6–11 yaş", 1050)]
KIDS_NOTE = "Çocuğunuz için ayrı yatak isterseniz programın kişi başı fiyatı 100 USD indirimle uygulanır. 12 yaş ve üzeri için yetişkin fiyatı geçerlidir."
KID_BED = 100  # ayrı yatakta kalan çocuk: programın kişi başı fiyatından indirim (USD), KIDS_NOTE ile aynı olmalı
HOTEL_MEKKE = {"name": "Hidaya Towers", "line": "Servisli otel · Maskuta durağı, Zemzem Tower arkası"}
HOTEL_MEDINE = {"name": "Merkeziye bölgesi", "line": "Mescid-i Nebevî'ye yaklaşık 350 m, yürüme mesafesinde"}
COMMON = ["6 umre", "Bedir ziyareti", "Taif gezisi"]
HOTEL_FACTS = ('<ul class="hfacts"><li>Harem\'e servis</li><li>Maskuta durağı, Zemzem Tower arkası</li>'
               '<li>2, 3 ve 4 kişilik odalar</li><li>Kahvaltı ve akşam yemeği dahil</li></ul>')

PROGRAMS = [
    {
        "slug": "program-ramazan-basi", "no": "1", "name": "Ramazan Başı", "full": "Ramazan Başı Programı",
        "days": 14, "mekke": 10, "medine": 4,
        "dep": D(2027, 2, 5), "move": D(2027, 2, 14), "ret": D(2027, 2, 18),
        "rooms": [(2, 1450), (3, 1350), (4, 1300)],
        "extra": [],
        "desc": "Ramazan'ı Kâbe'nin yanında karşılamak isteyenler için 14 günlük program. "
                "Mekke'de 10, Medine'de 4 gün kalırsınız; uçak, vize, sigorta, transferler ve konaklama fiyata dahildir.",
        "who": "İzin süresi kısıtlı olanlar ve Ramazan'ın başını kutsal topraklarda geçirmek isteyenler",
        "img": "ramazan-basi", "hl": "Ramazan'ın ilk haftası Mekke'de",
    },
    {
        "slug": "program-ramazan-sonu", "no": "2", "name": "Ramazan Sonu", "full": "Ramazan Sonu Programı",
        "days": 20, "mekke": 16, "medine": 4,
        "dep": D(2027, 2, 24), "move": D(2027, 3, 11), "ret": D(2027, 3, 15),
        "rooms": [(2, 1650), (3, 1550), (4, 1450)],
        "extra": ["Kadir Gecesi ve bayram Mekke'de"],
        "desc": "Ramazan'ın son günlerini, Kadir Gecesi'ni ve bayramı Mekke'de geçirdiğiniz 20 günlük program. "
                "Mekke'de 16, Medine'de 4 gün kalırsınız.",
        "who": "Kadir Gecesi'ni ve bayramı Harem'de geçirmek isteyenler",
        "img": "ramazan-sonu", "hl": "Kadir Gecesi ve bayram Mekke'de",
    },
    {
        "slug": "program-tam-ramazan-a", "no": "3", "name": "Tam Ramazan", "full": "Tam Ramazan · 38 gün Mekke",
        "days": 42, "mekke": 38, "medine": 4,
        "dep": D(2027, 2, 5), "move": D(2027, 3, 14), "ret": D(2027, 3, 18),
        "rooms": [(2, 1950), (3, 1800), (4, 1650)],
        "extra": ["Kadir Gecesi ve bayram Mekke'de"],
        "desc": "Ramazan başlamadan yola çıkar, bütün ayı ve bayramı Mekke'de geçirir, ardından Medine'ye geçersiniz. "
                "42 günün 38'i Mekke'de, 4'ü Medine'de geçer.",
        "who": "Ramazan'ın her gününü Harem'de geçirmek isteyenler",
        "img": "tam-ramazan-mekke", "hl": "Ramazan'ın tamamı ve bayram Mekke'de",
    },
    {
        "slug": "program-tam-ramazan-b", "no": "4", "name": "Tam Ramazan", "full": "Tam Ramazan · 9 gün Medine",
        "days": 42, "mekke": 33, "medine": 9,
        "dep": D(2027, 2, 5), "move": D(2027, 3, 9), "ret": D(2027, 3, 18),
        "rooms": [(2, 2250), (3, 2050), (4, 1850)],
        "extra": ["Kadir Gecesi ve bayram Mekke'de", "Medine'de 40 vakit namaz imkânı"],
        "desc": "Bütün Ramazan'ı ve bayramı Mekke'de geçirip Medine'de daha uzun kaldığınız 42 günlük program. "
                "33 gün Mekke'de, 9 gün Medine'de kalırsınız; Mescid-i Nebevî'de 40 vakit namaz kılma imkânı bulursunuz.",
        "who": "Medine'de daha uzun kalmak isteyenler",
        "img": "tam-ramazan-medine", "hl": "Medine'de 9 gün, 40 vakit namaz imkânı",
    },
]

AYLAR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
AY_KISA = ["", "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def tarih(d, yil=False):
    return f"{d.day} {AYLAR[d.month]}" + (f" {d.year}" if yil else "")


def pos(d):
    """Takvim ekseninde günün yüzde konumu (gün başı)."""
    span = (TL[1] - TL[0]).days + 1
    return round((d - TL[0]).days * 100 / span, 3)


def pos_end(d):
    span = (TL[1] - TL[0]).days + 1
    return round(((d - TL[0]).days + 1) * 100 / span, 3)


HOTEL_PHOTOS = [
    ("hidaya-01-dis-cephe.jpg", "Hidaya Towers dış cephe"),
    ("hidaya-02-atrium.jpg", "Cam tavanlı atrium"),
    ("hidaya-03-lobi.jpg", "Lobi"),
    ("hidaya-04-salon.jpg", "Lobi oturma salonu"),
    ("hidaya-05-oda-1.jpg", "Dört yataklı oda"),
    ("hidaya-06-oda-2.jpg", "Üç yataklı oda"),
    ("hidaya-07-oda-3.jpg", "Oda genel görünüm"),
    ("hidaya-08-oda-4.jpg", "Oda ve şehir manzarası"),
    ("hidaya-09-oda-detay.jpg", "Çalışma masası ve minibar"),
    ("hidaya-10-koridor.jpg", "Kat koridoru"),
    ("hidaya-11-banyo-dus.jpg", "Banyo, duşakabin"),
    ("hidaya-12-banyo-lavabo.jpg", "Banyo, lavabo"),
]

# Önceki kafilelerden fotoğraflar (images/grup). Izgarada 800x600 kesim (-k.jpg) görünür, dokununca tam boy açılır.
# Yer adı yalnızca fotoğraftan kesin anlaşılanlarda yazılı. Ana sayfada ilk beşi görünür.
KAFILE = [
    ("kafile-kabe-gece", "Mescid-i Haram"),
    ("kafile-kabe-gunduz", "Mescid-i Haram"),
    ("kafile-medine", "Medine"),
    ("kafile-arafat", "Arafat, Cebel-i Rahme"),
    ("kafile-ziyaret-1", "Ziyaretler"),
    ("kafile-kabe-gece-2", "Mescid-i Haram"),
    ("kafile-ihram", "İhramda"),
    ("kafile-harem-avlusu", "Harem avlusu"),
    ("kafile-ziyaret-2", "Ziyaretler"),
    ("kafile-kabe-ihram", "Mescid-i Haram"),
    ("kafile-ziyaret-3", "Ziyaretler"),
    ("kafile-yola-cikis", "Yola çıkış"),
]

# Bilgi sayfaları (alt bilgideki Rehber sütunu)
REHBER_LINKS = [("ramazan-umresi-rehberi.html", "2027 Ramazan Umresi Rehberi"),
                ("40-gunluk-ramazan-umresi.html", "40 Günlük Ramazan Umresi"),
                ("kadir-gecesi-mekke.html", "Kadir Gecesi'ni Mekke'de Geçirmek"),
                ("bursa-ramazan-umresi.html", "Bursa'dan Ramazan Umresi")]

e = html.escape


def ver(path):
    """Dosya içeriğinden kısa sürüm kodu; dosya değişince tarayıcı eski kopyayı kullanmaz."""
    with open(os.path.join(ROOT, path), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def email_wbr():
    """E-posta dar ekranda '@' işaretinden sonra alt satıra geçsin, kelimenin ortasından bölünmesin."""
    return SITE["email"].replace("@", "@<wbr>")


def wa_tag(text):
    """Hazır WhatsApp mesajının başına sitenin adını ekler; mesajın siteden geldiği konuşmada anlaşılır.
    site.js'teki waTag ile aynı sonucu verir."""
    rest = text[len("Merhaba,"):].strip() if text.startswith("Merhaba,") else text.strip()
    if rest:
        rest = {"i": "İ", "ı": "I"}.get(rest[0], rest[0].upper()) + rest[1:]
    return f"Merhaba, {SITE['domain']}'dan yazıyorum. {rest}".strip()


def wa_links(page):
    """data-wa taşıyan bağlantılara WhatsApp adresini doğrudan yazar; JavaScript yüklenmeden de çalışırlar."""
    def fix(m):
        text = wa_tag(html.unescape(m.group(1)))
        url = f"https://wa.me/{SITE['wa_tel'].lstrip('+')}?text=" + urllib.parse.quote(text)
        return f'href="{e(url)}" target="_blank" rel="noopener" data-wa="{m.group(1)}"'
    return re.sub(r'href="#" data-wa="([^"]*)"', fix, page)


def webp_pictures(page):
    """Yanında .webp kopyası olan .jpg görselleri <picture> içine alır (kopyaları tools/webp.py üretir).
    WebP destekleyen tarayıcı daha hafif kopyayı, eski tarayıcılar .jpg'yi indirir."""
    def fix(m):
        src = m.group(1)
        if not os.path.exists(os.path.join(ROOT, src[:-4] + ".webp")):
            return m.group(0)
        return f'<picture><source srcset="{src[:-4]}.webp" type="image/webp">{m.group(0)}</picture>'
    return re.sub(r'<img [^>]*?src="(images/[^"]+\.jpg)"[^>]*>', fix, page)


def usd(n):
    return "$" + f"{n:,}".replace(",", ".")


def from_price(p):
    return min(r[1] for r in p["rooms"])


# ─── Simgeler (altın çizgi) ───────────────────────────────────────
def icon(name, cls="ico"):
    paths = {
        "shield": '<path d="M16 3l11 4v8c0 7-5 12-11 14C10 27 5 22 5 15V7z"/><path d="M11 16l4 4 7-8"/>',
        "years": '<circle cx="16" cy="16" r="12"/><path d="M16 9v7l5 3"/>',
        "plane": '<path d="M4 18l24-9-6 16-5-6-6 4 1-7z"/>',
        "bed": '<path d="M4 24V9M4 18h24v6M28 18v-3a4 4 0 00-4-4H14v7"/><circle cx="9" cy="14" r="2.5"/>',
        "users": '<circle cx="12" cy="11" r="4"/><path d="M4 26c0-5 4-8 8-8s8 3 8 8"/><circle cx="22" cy="12" r="3"/><path d="M21 18c4 0 7 3 7 7"/>',
        "phone": '<path d="M8 4h5l2 6-3 2a15 15 0 007 7l2-3 6 2v5a2 2 0 01-2 2C14 25 7 18 6 6a2 2 0 012-2z"/>',
        "mail": '<rect x="4" y="7" width="24" height="18" rx="2"/><path d="M4 9l12 8 12-8"/>',
        "pin": '<path d="M16 29s9-8 9-15a9 9 0 00-18 0c0 7 9 15 9 15z"/><circle cx="16" cy="14" r="3"/>',
        "wa": '<path d="M6 26l1.6-5A11 11 0 1111 24.4z"/><path d="M12 11c0 5 4 9 9 9l1.5-2.5-3-1.5-1.5 1.5c-1.5-.5-3-2-3.5-3.5l1.5-1.5-1.5-3z"/>',
        "moon": '<path d="M21 5a11 11 0 1 0 6 18A9 9 0 0 1 21 5z"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>')


WA_SVG = ('<svg width="22" height="22" viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><path d="M16 3C8.8 3 3 8.7 3 15.8c0 2.5.7 4.9 2 7L3 29l6.4-2c2 1.1 4.3 1.7 6.6 1.7 7.2 0 13-5.7 13-12.8S23.2 3 16 3zm0 23.4c-2.1 0-4.1-.6-5.9-1.7l-.4-.3-3.8 1.2 1.2-3.7-.3-.4c-1.2-1.8-1.8-3.8-1.8-5.9C5 9.9 9.9 5.1 16 5.1s11 4.8 11 10.7-4.9 10.6-11 10.6zm6-7.9c-.3-.2-2-1-2.3-1.1-.3-.1-.5-.2-.8.2-.2.3-.9 1.1-1.1 1.3-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.7-1.7-1-.9-1.7-2-1.9-2.3-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6l-1-2.5c-.3-.7-.5-.6-.8-.6h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8s1.2 3.3 1.4 3.5c.2.2 2.4 3.7 5.9 5.1 2.9 1.1 3.5.9 4.1.8.6-.1 2-.8 2.3-1.6.3-.8.3-1.5.2-1.6-.1-.2-.3-.3-.6-.4z"/></svg>')

LOGO_SVG = '''<svg viewBox="0 0 380 88" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ramazan Umre Turları">
<g transform="translate(4,4)"><circle cx="40" cy="40" r="37" fill="none" stroke="#C9A860" stroke-width="0.6" opacity="0.4"/>
<defs><mask id="{uid}"><rect width="80" height="80" fill="white"/><circle cx="48" cy="35" r="27" fill="black"/></mask></defs>
<circle cx="37" cy="43" r="30" fill="#C9A860" mask="url(#{uid})"/>
<g transform="translate(62,24)"><rect x="-4.5" y="-4.5" width="9" height="9" fill="#C9A860"/><rect x="-4.5" y="-4.5" width="9" height="9" fill="#C9A860" transform="rotate(45)"/><circle r="1.5" fill="#0F1A33"/></g></g>
<line x1="95" y1="16" x2="95" y2="72" stroke="#C9A860" stroke-width="0.8" opacity="0.3"/>
<text x="108" y="36" font-family="Georgia,serif" font-size="15" letter-spacing="4" fill="white">RAMAZAN</text>
<line x1="108" y1="44" x2="300" y2="44" stroke="#C9A860" stroke-width="0.5" opacity="0.35"/>
<text x="108" y="60" font-family="Georgia,serif" font-size="15" letter-spacing="4" fill="white">UMRE TURLARI</text>
<text class="logo-tag" x="108" y="75" font-family="Georgia,serif" font-size="6.5" letter-spacing="3.5" fill="#C9A860" opacity="0.85">YEŞİL TURİZM GÜVENCESİYLE</text>
</svg>'''


def logo(uid):
    return LOGO_SVG.replace("{uid}", uid)

NAV = [("index.html#programlar", "Programlar", "programlar"), ("konaklama.html", "Konaklama", "konaklama"),
       ("hakkimizda.html", "Hakkımızda", "hakkimizda"), ("sss.html", "Sık Sorulanlar", "sss"),
       ("iletisim.html", "İletişim", "iletisim")]


def head(title, desc, path, og_img="images/genel/og-kapak.jpg", preload=None, ld=None, robots="index, follow, max-image-preview:large"):
    lds = "".join(f'\n<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    # preload: [(görsel, media), ...] — ilk ekranda görünen büyük görsel erken yüklensin
    pre = "".join(f'\n<link rel="preload" as="image" href="{h}" media="{m}" fetchpriority="high">' for h, m in (preload or []))
    return f'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#0F1A33">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" type="image/svg+xml" href="images/favicon.svg">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:type" content="website">
<meta property="og:locale" content="tr_TR">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE['url']}{path}">
<meta property="og:image" content="{SITE['url']}{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="2027 Ramazan Umresi, Kâbe">
<meta name="twitter:card" content="summary_large_image">{pre}
<link rel="stylesheet" href="assets/site.css?v={ver("assets/site.css")}">{lds}
</head>
<body>
'''


def header(active="", cta="index.html#on-kayit"):
    # cta: sayfanın kendi ön kayıt formu varsa oraya gider
    links = "".join(f'<a href="{h}"{" aria-current=page" if k == active else ""}>{t}</a>' for h, t, k in NAV)
    mlinks = '<a href="index.html">Ana Sayfa</a>' + "".join(f'<a href="{h}">{t}</a>' for h, t, k in NAV)
    return f'''<header class="hdr">
  <div class="wrap">
    <a class="logo" href="index.html">{logo("lg-h")}</a>
    <nav class="nav" aria-label="Ana menü">{links}</nav>
    <a class="btn btn--gold hdr__cta" href="{cta}">Ön kayıt</a>
    <button class="burger" type="button" aria-label="Menü" aria-expanded="false" aria-controls="mnav"><span></span></button>
  </div>
</header>
<nav class="mnav" id="mnav" aria-label="Mobil menü">{mlinks}<a class="btn btn--gold" href="{cta}">Ön kayıt bırak</a></nav>
'''


def footer(wa_text="Merhaba, Ramazan umresi programları hakkında bilgi almak istiyorum."):
    progs = "".join(f'<li><a href="{p["slug"]}.html">{e(p["full"])} ({p["days"]} gün)</a></li>' for p in PROGRAMS)
    rehber = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for u, t in REHBER_LINKS)
    return f'''<footer class="ftr">
  <div class="wrap">
    <div class="ftr__grid">
      <div class="ftr__brand">
        <a class="logo" href="index.html">{logo("lg-f")}</a>
        <p>Ramazan umresi organizasyonları {SITE['firma']} tarafından düzenlenir.</p>
        <a class="badge" href="{SITE['tursab_url']}" target="_blank" rel="noopener" title="Belge numaramızı TÜRSAB'ın sitesinde sorgulayın">TÜRSAB Belge No: {SITE['tursab']} ↗</a> <span class="badge">IATA {SITE['iata']}</span>
      </div>
      <div><h2>Programlar</h2><ul>{progs}<li><a href="ramazan-umresi-fiyatlari.html">Fiyat Karşılaştırma</a></li><li><a href="ramazan-umresi-fiyatlari.html#hesapla">Fiyat Hesaplama</a></li></ul></div>
      <div><h2>Rehber</h2><ul>{rehber}</ul></div>
      <div><h2>Kurumsal</h2><ul>
        <li><a href="hakkimizda.html">Hakkımızda</a></li><li><a href="konaklama.html">Konaklama</a></li>
        <li><a href="sss.html">Sık Sorulanlar</a></li><li><a href="iletisim.html">İletişim</a></li><li><a href="kvkk.html">KVKK Aydınlatma Metni</a></li></ul></div>
      <div><h2>İletişim</h2><ul>
        <li><a href="#" data-wa="{e(wa_text)}">WhatsApp: {SITE['wa_show']}</a></li>
        <li><a href="mailto:{SITE['email']}">{email_wbr()}</a></li>
        <li>{e(SITE['adres'])}</li></ul></div>
    </div>
    <div class="ftr__legal">
      <span>© 2026 {SITE['name']} · {SITE['unvan']} Seyahat Acentası · TÜRSAB {SITE['tursab']} · IATA {SITE['iata']}</span>
      <span>{SITE['domain']} · ramazanumre.com</span>
    </div>
  </div>
</footer>
<div class="fabs">
  <a class="fab fab--call" href="tel:{SITE['wa_tel']}" aria-label="Bizi arayın">{icon("phone", "ico")}</a>
  <a class="fab fab--wa" href="#" data-wa="{e(wa_text)}" aria-label="WhatsApp'tan bize yazın"><span class="fab__label">Bize yazın</span><span class="fab__ic">{WA_SVG}</span></a>
</div>
<script src="assets/site.js?v={ver("assets/site.js")}"></script>
</body>
</html>
'''


def plabel(p):
    return f'Program {p["no"]} · {p["name"]} · {p["days"]} gün (Mekke {p["mekke"]} + Medine {p["medine"]})'


def form(program=None, title="Ön kayıt bırakın", hl="h3", sub="Bilgilerinizi bırakın, ekibimiz sizi arayıp programı ve kayıt adımlarını anlatsın."):
    if program:
        prog_field = ""
        attr = f' data-program="{e(plabel(program))}"'
    else:
        opts = "".join(f'<option value="{e(plabel(p))}" data-slug="{p["slug"]}">{e(plabel(p))}</option>' for p in PROGRAMS)
        prog_field = f'''<div class="f"><label for="f-prog">Program *</label>
        <select id="f-prog" name="program" required><option value="">Seçiniz</option>{opts}<option value="Henüz karar vermedim">Henüz karar vermedim</option></select></div>'''
        attr = ""
    pid = program["slug"] if program else "genel"
    return f'''<form class="form" data-wa-form{attr} novalidate>
  <{hl}>{title}</{hl}>
  <p>{sub}</p>
  <div class="f-row">
    <div class="f"><label for="ad-{pid}">Ad Soyad *</label><input id="ad-{pid}" name="ad" autocomplete="name" required></div>
    <div class="f"><label for="tel-{pid}">Telefon *</label><input id="tel-{pid}" name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="05__ ___ __ __" required></div>
  </div>
  {prog_field}
  <div class="f-row">
    <div class="f"><label for="kisi-{pid}">Kaç kişisiniz?</label><select id="kisi-{pid}" name="kisi">
      <option>1 kişi</option><option selected>2 kişi</option><option>3 kişi</option><option>4 kişi</option><option>5 kişi ve üzeri</option></select></div>
    <div class="f"><label for="oda-{pid}">Oda</label><select id="oda-{pid}" name="oda">
      <option>2 kişilik oda</option><option>3 kişilik oda</option><option>4 kişilik oda</option><option>Henüz karar vermedim</option></select></div>
  </div>
  <div class="f"><label for="sehir-{pid}">Şehriniz</label><div class="city"><input id="sehir-{pid}" name="sehir" autocomplete="off" placeholder="İlk harfleri yazın, listeden seçin" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="sehir-{pid}-list"><ul class="city__list" id="sehir-{pid}-list" role="listbox" hidden></ul></div></div>
  <div class="f"><label for="not-{pid}">Notunuz</label><textarea id="not-{pid}" name="not" placeholder="Çocuk, tekerlekli sandalye, özel istek gibi bilmemiz gerekenler"></textarea></div>
  <label class="f-check"><input type="checkbox" name="onay"> <span><a href="kvkk.html" target="_blank" rel="noopener"><u>KVKK Aydınlatma Metni</u></a>'ni okudum. Bilgilerimin bana dönüş yapılması için kullanılmasını ve WhatsApp ile e-posta hizmetleri üzerinden iletilmesini kabul ediyorum.</span></label>
  <button class="btn btn--gold" type="submit">{WA_SVG} WhatsApp ile gönder</button>
  <div class="f-msg" role="alert"></div>
  <div class="f-ok">Mesajınız WhatsApp'ta hazırlandı, göndermeniz yeterli. Pencere açılmadıysa <a href="#" target="_blank" rel="noopener"><u>buraya dokunun</u></a>.</div>
  <p class="f-foot">Bu bir ön kayıttır. Kesin kayıt, yazılı sözleşme ve ödeme ile tamamlanır.</p>
</form>'''


def coverage(p):
    kadir = RAMAZAN["start"] + dt.timedelta(days=25)  # 27. gece (yaklaşık)
    items = [("Ramazan'ın ilk günü", p["dep"] <= RAMAZAN["start"]),
             ("Kadir Gecesi Mekke'de", p["dep"] <= kadir < p["move"]),
             ("Bayram Mekke'de", p["dep"] <= RAMAZAN["bayram"] <= p["move"])]
    return "".join(f'<li class="{"y" if ok else "n"}">{e(t)}</li>' for t, ok in items)


def calendar(progs, legend=True):
    r0, r10, bay = pos(RAMAZAN["start"]), pos(RAMAZAN["last10"]), pos(RAMAZAN["bayram"])
    zones = (f'<span class="tl__ram" style="left:{r0}%;width:{bay - r0}%"></span>'
             f'<span class="tl__ten" style="left:{r10}%;width:{bay - r10}%"></span>'
             f'<span class="tl__bay" style="left:{bay}%"></span>')
    ticks = [(TL[0], ""), (D(2027, 2, 15), ""), (D(2027, 2, 25), ""), (D(2027, 3, 5), ""), (TL[1], "")]
    axis = "".join(f'<span style="left:{(pos(d) + pos_end(d)) / 2}%">{d.day} {AY_KISA[d.month]}</span>' for d, _ in ticks)
    top = (f'<span style="left:{r0}%;width:{r10 - r0}%">Ramazan</span>'
           f'<span class="t" style="left:{r10}%;width:{bay - r10}%">Son on gece</span>'
           f'<span class="b" style="left:{bay}%">Bayram</span>')
    rows = ""
    for p in progs:
        a, m, z = pos(p["dep"]), pos(p["move"]), pos_end(p["ret"])
        label = f'Program {p["no"]} · {e(p["name"])}' if len(progs) > 1 else e(p["full"])
        rows += (f'<div class="tl__name">{label}<small>{tarih(p["dep"])} – {tarih(p["ret"])} · {p["days"]} gün</small></div>'
                 f'<div class="tl__track" role="img" aria-label="{e(p["full"])}: {tarih(p["dep"])} gidiş, {tarih(p["move"])} Medine\'ye geçiş, {tarih(p["ret"])} dönüş">{zones}'
                 f'<span class="tl__mk" style="left:{a}%;width:{m - a}%"><i>Mekke {p["mekke"]}</i></span>'
                 f'<span class="tl__md" style="left:{m}%;width:{z - m}%"><i>Medine {p["medine"]}</i></span></div>'
                 f'<div class="tl__pad"></div><ul class="tl__has">{coverage(p)}</ul>')
    leg = ('<div class="tl__legend"><span><i class="mk"></i>Mekke</span><span><i class="md"></i>Medine</span>'
           '<span><i class="ram"></i>Ramazan</span><span><i class="ten"></i>Son on gece</span></div>') if legend else ""
    return f'''<div class="tl">
  {leg}
  <div class="tl__grid">
    <div class="tl__pad"></div><div class="tl__top" aria-hidden="true">{top}</div>
    {rows}
    <div class="tl__pad"></div><div class="tl__axis" aria-hidden="true">{axis}</div>
  </div>
</div>'''


def date_range(a, b):
    """5 – 18 Şubat ya da 24 Şubat – 15 Mart"""
    if a.month == b.month:
        return f"{a.day} – {b.day} {AYLAR[a.month]}"
    return f"{tarih(a)} – {tarih(b)}"


def card(p):
    """Ana sayfa program kartı: görsel, süre ve tarih, öne çıkan bilgi, Mekke/Medine dağılımı, üç oda fiyatı."""
    a, b = p["mekke"], p["medine"]
    pct = round(a * 100 / (a + b))
    sub = p["full"].split("·")[1].strip() if "·" in p["full"] else ""
    low = from_price(p)
    prices = "".join(f'<li{" class=low" if v == low else ""}><span>{n} kişilik</span><b>{usd(v)}</b></li>' for n, v in p["rooms"])
    wa = f'Merhaba, {p["full"]} ({p["days"]} gün) hakkında bilgi almak istiyorum.'
    return f'''<article class="pcard">
  <div class="pcard__media"><img src="images/program/{p["img"]}.jpg" alt="" width="640" height="400" loading="lazy" decoding="async">
    <span class="pcard__no">Program {p["no"]}</span>
    <div class="pcard__when"><b>{p["days"]} gün</b><span>{date_range(p["dep"], p["ret"])}</span></div></div>
  <div class="pcard__body">
    <h3><a href="{p["slug"]}.html">{e(p["name"])}{f' <small>{e(sub)}</small>' if sub else ''}</a></h3>
    <p class="pcard__hl">{icon("moon")}{e(p["hl"])}</p>
    <div class="split" aria-hidden="true"><i class="mk" style="width:{pct}%"></i><i class="md" style="width:{100 - pct}%"></i></div>
    <div class="split-l"><span>Mekke {a} gün</span><span>Medine {b} gün</span></div>
    <div class="pcard__price"><small>Kişi başı fiyat</small><ul>{prices}</ul></div>
    <div class="pcard__cta"><span class="pcard__go">Programı incele <i aria-hidden="true">→</i></span>
      <a class="pcard__wa" href="#" data-wa="{e(wa)}" aria-label="{e(p["full"])} için WhatsApp'tan sorun">{WA_SVG}</a></div>
  </div>
</article>'''


def gallery(items, title_hint=True, eager=3):
    figs = "".join(f'<button class="gal__item" type="button"><img src="images/otel/{f}" alt="{e(a if a.startswith("Hidaya") else "Hidaya Towers, Mekke: " + a[0].lower() + a[1:])}" data-cap="{e(a)}" loading="{"eager" if k < eager else "lazy"}" decoding="async"><span>{e(a)}</span></button>' for k, (f, a) in enumerate(items))
    hint = '<p class="gal__hint">Yana kaydırarak tüm fotoğrafları görebilir, büyütmek için dokunabilirsiniz.</p>' if title_hint else ""
    return f'''<div class="gal">
  <div class="gal__nav"><button type="button" data-dir="-1" aria-label="Önceki fotoğraflar">←</button><button type="button" data-dir="1" aria-label="Sonraki fotoğraflar">→</button></div>
  <div class="gal__strip">{figs}</div>
  {hint}
</div>'''


def kafile_grid(items, bento=False):
    """Kafile fotoğrafları ızgarası; bento=True ise ilk fotoğraf büyük. Büyütme site.js'teki galeri görüntüleyicisiyle."""
    figs = ""
    for k, (f, cap) in enumerate(items):
        src = f"images/grup/{f}.jpg" if bento and k == 0 else f"images/grup/{f}-k.jpg"
        figs += (f'<button class="gal__item" type="button"><img src="{src}" alt="Yeşil Turizm umre kafilesi, {e(cap)}" '
                 f'data-cap="{e(cap)}" data-full="images/grup/{f}.jpg" loading="lazy" decoding="async"><span>{e(cap)}</span></button>')
    return f'<div class="gal kaf{" kaf--bento" if bento else ""}">{figs}</div>'


def price_table(progs):
    """Programlar ve oda tiplerine göre kişi başı fiyat tablosu."""
    rooms = sorted({n for x in progs for n, _ in x["rooms"]})
    ths = "".join(f'<th>{n} kişilik</th>' for n in rooms)
    rows = "".join(f'<tr><td><a href="{x["slug"]}.html" style="font-weight:600;color:var(--navy2)">{e(x["full"])}</a>'
                   f'<br><small style="color:var(--muted)">{x["days"]} gün · {tarih(x["dep"])} – {tarih(x["ret"])}</small></td>'
                   + "".join(f'<td>{usd(dict(x["rooms"])[n])}</td>' for n in rooms)
                   + "</tr>" for x in progs)
    return f'<table class="ptable ctable"><thead><tr><th>Program</th>{ths}</tr></thead><tbody>{rows}</tbody></table>'


def prog_links(progs):
    """Program kartı bağlantıları: kimler için, tarih ve başlangıç fiyatı."""
    return "".join(f'<a class="other" href="{x["slug"]}.html"><b>{e(x["full"])} ({x["days"]} gün)</b><span>{e(x["who"])}. '
                   f'{tarih(x["dep"])} – {tarih(x["ret"])}, {usd(from_price(x))}\'dan.</span></a>' for x in progs)


def org_ref():
    # ana sayfadaki TravelAgency kaydına bağlanan kısa kayıt (Google eksik alan uyarısı vermesin diye Organization)
    return {"@type": "Organization", "@id": SITE["url"] + "#acente", "name": SITE["name"], "url": SITE["url"]}


def gun_saat(gun=None):
    # Google makale tarihlerinde saat ve saat dilimi de istiyor; gün Türkiye saatine göre
    gun = gun or dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date().isoformat()
    return f"{gun}T00:00:00+03:00"


def yazar():
    # makaleyi yazan firma; url Google'ın "eksik alan" uyarısı için (Hakkımızda sayfası firmayı tanıtıyor)
    return {"@type": "Organization", "name": SITE["firma"], "url": SITE["url"] + "hakkimizda.html"}


def ld_article(headline, path, published="2026-12-02"):
    return {"@context": "https://schema.org", "@type": "Article", "headline": headline, "inLanguage": "tr-TR",
            "datePublished": gun_saat(published), "dateModified": gun_saat(),
            "image": SITE["url"] + "images/genel/og-kapak.jpg",
            "author": yazar(),
            "publisher": org_ref(),
            "mainEntityOfPage": SITE["url"] + path}


def contact_info():
    return f'''<div class="cinfo">
  <a href="#" data-wa="Merhaba, Ramazan umresi programları hakkında bilgi almak istiyorum.">{icon("wa")}<div><small>WhatsApp</small><b>{SITE['wa_show']}</b><span>Mesajlarınıza en kısa sürede dönüyoruz</span></div></a>
  <a href="tel:{SITE['wa_tel']}">{icon("phone")}<div><small>Telefon</small><b>{SITE['wa_show']}</b><span>{SITE['saat']}</span></div></a>
  <a href="mailto:{SITE['email']}">{icon("mail")}<div><small>E-posta</small><b>{email_wbr()}</b></div></a>
  <a href="{SITE['maps']}" target="_blank" rel="noopener">{icon("pin")}<div><small>Ofis adresi</small><b>{e(SITE['adres'])}</b><span>Haritada aç</span></div></a>
</div>'''


def ld_agency():
    return {
        "@context": "https://schema.org", "@type": "TravelAgency", "@id": SITE["url"] + "#acente",
        "name": SITE["name"], "url": SITE["url"], "image": SITE["url"] + "images/genel/og-kapak.jpg",
        "logo": SITE["url"] + "images/favicon.svg",
        "description": "Yeşil Turizm güvencesiyle 2027 Ramazan umresi turları: 14, 20 ve 42 günlük programlar.",
        "telephone": SITE["wa_tel"], "email": SITE["email"], "priceRange": "$$",
        "areaServed": {"@type": "Country", "name": "Türkiye"},
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification",
                                      "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"},
        "contactPoint": {"@type": "ContactPoint", "telephone": SITE["wa_tel"], "contactType": "customer service", "availableLanguage": "Turkish"},
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "TouristTrip", "name": p["full"], "url": SITE["url"] + p["slug"] + ".html"},
                        "price": from_price(p), "priceCurrency": "USD"} for p in PROGRAMS],
        "parentOrganization": {"@type": "Organization", "name": SITE["firma"], "sameAs": [SITE["google"]]},
        "address": {"@type": "PostalAddress", "streetAddress": "Aktarhüssam Mah. Fevzi Çakmak Cad. Grup Apt. No:35 D:5",
                    "addressLocality": "Osmangazi", "addressRegion": "Bursa", "addressCountry": "TR"},
        "identifier": [{"@type": "PropertyValue", "propertyID": "TÜRSAB", "value": SITE["tursab"]},
                       {"@type": "PropertyValue", "propertyID": "IATA", "value": SITE["iata"]}],
    }


def ld_website():
    return {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "alternateName": "Ramazan Umresi",
            "url": SITE["url"], "inLanguage": "tr-TR", "publisher": org_ref()}


def ld_programs():
    return {"@context": "https://schema.org", "@type": "ItemList", "name": "2027 Ramazan Umresi programları",
            "itemListElement": [{"@type": "ListItem", "position": k + 1, "url": SITE["url"] + p["slug"] + ".html", "name": p["full"]}
                                for k, p in enumerate(PROGRAMS)]}


def ld_crumbs(items):
    trail = [("Ana Sayfa", "")] + items
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "name": n, "item": SITE["url"] + u} for k, (n, u) in enumerate(trail)]}


def ld_faq(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}


def ld_trip(p):
    return {
        "@context": "https://schema.org", "@type": "TouristTrip",
        "name": p["full"], "description": p["desc"], "url": SITE["url"] + p["slug"] + ".html",
        "touristType": "Umre", "provider": org_ref(),
        "itinerary": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "item": {"@type": "City", "name": "Mekke"}},
            {"@type": "ListItem", "position": 2, "item": {"@type": "City", "name": "Medine"}}]},
        "offers": [{"@type": "Offer", "name": f"{n} kişilik oda, kişi başı", "price": v, "priceCurrency": "USD",
                    "availabilityStarts": "2026-11-01", "validFrom": "2026-11-01", "url": SITE["url"] + p["slug"] + ".html"} for n, v in p["rooms"]],
        "subjectOf": {"@type": "Event", "name": p["full"], "startDate": p["dep"].isoformat(), "endDate": p["ret"].isoformat(),
                      "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                      "location": {"@type": "Place", "name": "Mekke ve Medine", "address": {"@type": "PostalAddress", "addressCountry": "SA"}}},
    }


# ─── Sayfalar ────────────────────────────────────────────────────
# Google yorumları: Emre'nin Google Haritalar'dan seçtiği gerçek yorumlar.
# Her biri: (isim, yıldız, tarih, metin). Liste boşsa bölüm yerine sade bir bağlantı görünür.
REVIEWS = [
    ("Yeliz Y.", 5, "Ramazan umresi 2026", "Ramazan umremizi ailece bu tur şirketiyle gerçekleştirdik ve çok memnun kaldık. Seminerde de anlatıldığı gibi bir rutin oluşturduğumuz için ulaşım ve servislerde hiçbir sıkıntı yaşamadık. Elhamdülillah bizler için huzurlu ve sorunsuz bir umre oldu."),
    ("Ragib Ç.", 5, "2026", "Yeşil Turizm ile çıktığımız ilk umre yolculuğundan çok memnunuz. Yolculuğumuzun başından itibaren her şeyimizle yakından ilgilendi. Medine'deki Ravza randevularımızı da kendisi takip etti. Otellerimiz çok temiz ve güzel."),
    ("Selin O.", 5, "Ramazan umresi 2026", "Çok kalabalık bir dönem olmasına rağmen organizasyon oldukça düzenliydi. Oluşturulan rutin ve program sayesinde gidip gelme ve servislerde hiçbir sıkıntı yaşamadık. Her şey planlı ve rahattı."),
    ("Ayşenur Ş.", 5, "2026", "Mekke'de mükemmel bir 16 gün geçirdik ve şu anda Medine yolundayız. Her günümüz ayrı güzel, ayrı bereketli geçti. Her şey çok güzeldi; kaldığımız otel, bize özel yapılan Türk yemekleri güzel düşünülmüş."),
    ("Engin V.", 5, "2026", "Medine'deki otel konaklamalarından transferlere, ibadet rehberliğindeki bilgilendirmelere kadar her şey çok düzenli ve huzurlu bir şekilde ilerledi. Gönül rahatlığıyla tercih edebilirsiniz."),
    ("Hülya Ü.", 5, "2026", "Babam ve annemi 45 günlük umreye gönderdik. Yemekler güzeldi, ayrıca Zehra hocamıza ilgisinden dolayı teşekkür ediyoruz. Yeşil Turizm farkı, herkese tavsiye ederiz."),
    ("Irmak V.", 5, "2026", "İzmir'den ailece katıldığımız 45 günlük umre yolculuğunda kutsal topraklarda attığımız her adımda bizlere sağladığınız huzur, güven ve düzen için minnettarız."),
    ("Metin M.", 5, "2026", "Umremizi yaptık, çok şükür. Medine ve Mekke'deki otelleri ve yemekleri çok güzel, tavsiye ediyorum. Yeşil Turizm'e çok teşekkürler."),
]
REVIEWS_SUMMARY = ("4,3", 72)


def reviews_section():
    g = SITE["google"]
    if not REVIEWS:
        return f'''<div class="wrap"><div class="reviews">
  <span class="reviews__g" aria-hidden="true">G</span>
  <p><b>Misafirlerimiz ne diyor?</b> Yeşil Turizm ile umreye gidenlerin yorumlarını Google'da okuyabilirsiniz.</p>
  <a href="{g}" target="_blank" rel="noopener">Yorumları Google'da okuyun →</a>
</div></div>'''
    star = lambda n: "★" * n + "☆" * (5 - n)
    cards = "".join(f'<figure class="rv__card"><div class="rv__stars" aria-label="{n} yıldız">{star(n)}</div><blockquote>{e(t)}</blockquote><figcaption><b>{e(who)}</b><span>{e(d)} · Google</span></figcaption></figure>' for who, n, d, t in REVIEWS)
    summ = ""
    if REVIEWS_SUMMARY:
        summ = f'''<p class="rv__sum"><span class="reviews__g" aria-hidden="true">G</span><b>{REVIEWS_SUMMARY[0]}</b> <span class="rv__stars">★★★★☆</span> Google'da {REVIEWS_SUMMARY[1]} yorum</p>'''
    return f'''<section class="sec sec--cream" id="yorumlar">
  <div class="wrap">
    <div class="rv__head"><div class="sec-head"><div class="kicker">Yorumlar</div><h2>Misafirlerimiz ne diyor?</h2>{summ}</div>
      <div class="gal__nav rv__nav"><button type="button" data-dir="-1" aria-label="Önceki yorumlar">←</button><button type="button" data-dir="1" aria-label="Sonraki yorumlar">→</button></div></div>
    <div class="rv__strip">{cards}<a class="rv__card rv__more" href="{g}" target="_blank" rel="noopener"><span class="reviews__g" aria-hidden="true">G</span><b>Daha fazla yorum</b><span>Tüm yorumları Google'da okuyun →</span></a></div>
  </div>
</section>'''



# Ana sayfa giriş ekranı: sırayla değişen görsel ve sloganlar. İlki h1, diğerleri aynı görünümde paragraf.
HERO_SLIDES = [
    {"bg": "kaaba-night", "eyebrow": "2027 Ramazan Umresi",
     "title": "Bu Ramazan'ı <em>Kâbe'nin yanında</em> geçirin",
     "text": "14 günden 42 güne dört program. Uçak, vize, konaklama ve rehberlik tek fiyatta; gidiş, Medine'ye geçiş ve dönüş tarihleri baştan belli."},
    # dar telefonda fiyat ayrı satıra iner, araya nokta koymadan (site.css: .eb-sep, .eb-price)
    {"bg": "kaaba-gunduz", "eyebrow": f"Tam Ramazan · 42 gün<span class='eb-sep'> · </span><span class='eb-price'>{usd(min(from_price(x) for x in PROGRAMS if x['days'] == 42))}'dan</span>",
     "title": "İlk teravihten <em>bayram sabahına</em> Harem'de",
     "text": "Ramazan başlamadan yola çıkın; orucu, teravihi, Kadir Gecesi'ni ve bayramı Mekke'de yaşayın, ardından Medine'ye geçin."},
    {"bg": "medine-gece", "eyebrow": "Medine · Mescid-i Nebevî",
     "title": "Medine'de <em>40 vakit</em> namaz imkânı",
     "text": "9 gün Medine programında Ramazan'ı Mekke'de geçirir, bayramdan sonra Mescid-i Nebevî'ye yürüme mesafesindeki otelimizde kalırsınız."},
]


def hero_slides():
    bgs, slides, dots = "", "", ""
    for k, h in enumerate(HERO_SLIDES):
        on = " is-on" if k == 0 else ""
        d, m = f"/images/genel/{h['bg']}.jpg", f"/images/genel/{h['bg']}-mobil.jpg"
        # ilk görsel <picture> ile hemen gelir (telefonda dikey kesim, WebP destekleyene .webp);
        # diğerleri sayfa yüklendikten sonra arka plan olarak yüklenir (site.js)
        if k == 0:
            bgs += (f'<div class="hero__bg{on}"><picture>'
                    f'<source media="(max-width: 700px)" srcset="{m[:-4]}.webp" type="image/webp">'
                    f'<source media="(max-width: 700px)" srcset="{m}">'
                    f'<source srcset="{d[:-4]}.webp" type="image/webp">'
                    f'<img src="{d}" alt="" fetchpriority="high" decoding="async"></picture></div>')
        else:
            bgs += f'<div class="hero__bg" data-bg="{d}" data-bgm="{m}"></div>'
        tag = "h1" if k == 0 else "p"
        hid = "" if k == 0 else ' aria-hidden="true"'
        slides += (f'<div class="hero__slide{on}"{hid}><{tag} class="hero__title"><span class="hero__eyebrow">{h["eyebrow"]}</span> {h["title"]}</{tag}>'
                   f'<p>{e(h["text"])}</p></div>')
        dots += f'<button type="button" class="{on.strip()}" aria-label="{k + 1}. görsel"><i></i></button>'
    return f'''<section class="hero" data-hero>
  <div class="hero__bgs" aria-hidden="true">{bgs}</div>
  <button type="button" class="hero__arrow hero__arrow--prev" data-dir="-1" aria-label="Önceki görsel"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>
  <button type="button" class="hero__arrow hero__arrow--next" data-dir="1" aria-label="Sonraki görsel"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button>
  <div class="wrap">
    <div class="hero__body">
      <div class="hero__slides">{slides}</div>
      <div class="hero__btns">
        <a class="btn btn--gold" href="#programlar">Programları gör</a>
        <a class="btn btn--line" href="#" data-wa="Merhaba, 2027 Ramazan umresi hakkında bilgi almak istiyorum.">{WA_SVG} WhatsApp'tan sor</a>
      </div>
      <div class="hero__nav">
        <div class="hero__dots" role="group" aria-label="Giriş görselleri">{dots}</div>
      </div>
    </div>
  </div>
</section>'''


def page_index():
    cards = "".join(card(p) for p in PROGRAMS)
    tam_lo = min(from_price(p) for p in PROGRAMS if p["days"] == 42)
    assert tam_lo / 42 < 40, "Programlar bölümündeki 'günde $40'ın altında' cümlesini güncelleyin"
    return (head("2027 Ramazan Umresi Turları ve Fiyatları | Ramazan Umre Turları",
                 f"2027 Ramazan umresi turları: 14, 20 ve 42 günlük programlar, 5 Şubat'tan itibaren gidiş. Kişi başı {usd(min(from_price(p) for p in PROGRAMS))}'dan başlayan fiyatlar; uçak, vize ve otel dahil.",
                 "",
                 ld=[ld_agency(), ld_website(), ld_programs()])
            + header() + f'''
<main>
{hero_slides()}
<div class="trust"><div class="wrap"><ul>
  <li>{icon("shield")}<div><b><a href="{SITE['tursab_url']}" target="_blank" rel="noopener" title="Belge numaramızı TÜRSAB'ın sitesinde sorgulayın">TÜRSAB {SITE['tursab']}</a></b>IATA {SITE['iata']} · {SITE['firma']}</div></li>
  <li>{icon("years")}<div><b>20 yıla yakın</b>Hac ve umre tecrübesi</div></li>
  <li>{icon("plane")}<div><b>Tek fiyat</b>Uçak, vize, sigorta, konaklama</div></li>
  <li>{icon("pin")}<div><b>Bursa ofisi</b>Yüz yüze görüşme imkânı</div></li>
</ul></div></div>

<section class="sec" id="programlar">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Programlar</div><h2>Size uyan süreyi seçin</h2>
      <p>Uçak bileti, vize, otel, transferler, kahvaltı ve akşam yemeği tek fiyata dahil. Kişi başı <b>{usd(min(from_price(p) for p in PROGRAMS))}'dan</b> başlayan fiyatlarla, Ramazan umresinin en uygun seçenekleri arasında. Ramazan'ın tamamını kapsayan 42 günlük programlarda fiyat kişi başı <b>{usd(tam_lo)}'dan</b> başlıyor; bu, günde $40'ın altında demek.</p></div>
    <div class="cards">{cards}</div>
    <p style="margin-top:22px"><a href="ramazan-umresi-fiyatlari.html#hesapla" style="color:var(--gold2);font-weight:600">Aileniz için toplam fiyatı hesaplayın →</a></p>
  </div>
</section>

<section class="sec" id="takvim">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Ramazan takvimi</div><h2>Hangi program Ramazan'ın hangi günlerinde?</h2>
      <p>Her çizgi, bir programın gidişten dönüşe kadarki günlerini gösterir. Lacivert kısım Mekke'de, altın rengi kısım Medine'de geçen günlerdir. Arkadaki açık alan Ramazan ayını, koyu alan son on geceyi gösterir.</p></div>
    {calendar(PROGRAMS)}
  </div>
</section>

<section class="sec sec--cream" id="konaklama">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Konaklama</div><h2>Mekke'de Hidaya Towers</h2>
      <p>Bütün programlarımızda Mekke'de Hidaya Towers'ta konaklıyoruz.</p>{HOTEL_FACTS}</div>
    {gallery(HOTEL_PHOTOS, eager=0)}
    <p style="margin-top:18px"><a class="btn btn--line-dark" href="konaklama.html">Konaklama ayrıntıları</a></p>
  </div>
</section>

<section class="sec sec--navy">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Neden biz</div><h2>Yolculuğun her adımında aynı ekip</h2></div>
    <div class="why">
      <div class="why__item">{icon("shield")}<h3>Belgeli ve adresli</h3><p>{SITE['firma']}, TÜRSAB {SITE['tursab']} numaralı belgeyle çalışan, IATA ({SITE['iata']}) üyesi bir acentedir. Bursa'daki ofisimize gelip programı yüz yüze konuşabilirsiniz. Belge numaramızı <a href="{SITE['tursab_url']}" target="_blank" rel="noopener">TÜRSAB'ın sitesinde</a> sorgulayabilirsiniz.</p></div>
      <div class="why__item">{icon("plane")}<h3>Fiyat baştan net</h3><p>Uçak bileti, vize, sigorta, konaklama, transferler, kahvaltı ve akşam yemeği fiyata dahil. Dahil olmayanlar ve iptal koşulları da her program sayfasında yazılı.</p></div>
      <div class="why__item">{icon("users")}<h3>Rehber yanınızda</h3><p>Deneyimli rehberlerimiz eşliğinde 6 umre yapar, Bedir ve Taif'i ziyaret edersiniz. Umre rehberi kitabı ve yol çantalarınız bizden.</p></div>
    </div>
  </div>
</section>

<section class="sec" id="kafileler">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Kafilelerimiz</div><h2>Önceki kafilelerimizden kareler</h2>
      <p>Mekke'de, Medine'de ve ziyaretlerde misafirlerimizle.</p></div>
    {kafile_grid(KAFILE[:5], bento=True)}
    <p style="margin-top:18px"><a class="btn btn--line-dark" href="hakkimizda.html#kafileler">Tüm fotoğraflar</a></p>
  </div>
</section>

{reviews_section()}

<section class="sec" id="on-kayit">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Bize ulaşın</div><h2>Yerinizi şimdiden ayırtın</h2>
      <p>Ramazan dönemi otelleri erken doluyor. Ön kayıt bırakmanız sizi bağlamaz; ekibimiz sizi arayıp sorularınızı yanıtlar.</p></div>
    <div class="contact">{form()}{contact_info()}</div>
  </div>
</section>
</main>
''' + footer())


def page_program(p, i):
    rows = "".join(f"<tr><td>{n} kişilik oda</td><td>{usd(v)}</td></tr>" for n, v in p["rooms"])
    kids = "".join(f"<li><span>{a}</span><b>{usd(v)}</b></li>" for a, v in KIDS)
    inc_top = "".join(f"<li>{e(INCLUDED[k])}</li>" for k in INC_TOP)
    inc_rest = "".join(f"<li>{e(x)}</li>" for k, x in enumerate(INCLUDED) if k not in INC_TOP)
    exc = "".join(f"<li>{e(x)}</li>" for x in EXCLUDED)
    others = "".join(f'<a class="other" href="{o["slug"]}.html"><b>{e(o["full"])}</b><span>{o["days"]} gün · Mekke {o["mekke"]} · Medine {o["medine"]} · {usd(from_price(o))}\'dan</span></a>'
                     for o in PROGRAMS if o is not p)
    wa = f'Merhaba, {p["full"]} ({p["days"]} gün) hakkında bilgi almak istiyorum.'
    steps = [
        (f"Gidiş · {tarih(p['dep'])}", "İstanbul Sabiha Gökçen'den Cidde'ye uçuş. Tüm Türkiye'den iç hat bağlantı imkânı var."),
        (f"Mekke · {p['mekke']} gün", "Havalimanından otele transfer. Umreler, Mekke ziyaretleri ve Taif gezisi."),
        (f"Medine'ye geçiş · {tarih(p['move'])}", "Mekke'den Medine'ye transfer, yolda Bedir ziyareti."),
        (f"Medine · {p['medine']} gün", "Mescid-i Nebevî ve Medine ziyaretleri."),
        (f"Dönüş · {tarih(p['ret'])}", "Medine'den İstanbul Sabiha Gökçen'e uçuş."),
    ]
    chips = "".join(f"<li>{e(c)}</li>" for c in p["extra"] + COMMON)
    notes = "".join(f"<li>{e(x)}</li>" for x in NOTES)
    steps_html = "".join(f"<li><b>{e(t)}</b><span>{e(d)}</span></li>" for t, d in steps)
    faq = [
        ("Çocuklar için fiyat nedir?", "Yataksız çocuk fiyatları: " + ", ".join(f"{a2} {usd(v)}" for a2, v in KIDS) + ". " + KIDS_NOTE),
        ("Hangi şehirden uçabilirim?", "Gidiş İstanbul Sabiha Gökçen'den Cidde'ye, dönüş Medine'den İstanbul'a. Tüm Türkiye'den iç hat bağlantı imkânı var; şehrinizi ön kayıtta yazmanız yeterli."),
        ("Vize ve sigorta için ne yapmam gerekiyor?", "Umre vizesi ve seyahat sigortası fiyata dahildir, işlemleri biz yürütürüz. Sizden dönüş tarihinden sonra en az 6 ay geçerli bir pasaport ve vize için gereken birkaç belge isteriz; listeyi kayıt sırasında iletiriz."),
        ("İptal etmek istersem ne olur?", "Vize alındıktan sonraki iptallerde 300 USD, uçak bileti kesildikten sonraki iptallerde 250 USD bilet ceza bedeli alınır. Tüm koşullar bu sayfadaki \"Önemli notlar ve iptal koşulları\" bölümünde yazılı."),
    ]
    faq_html = "".join(f"<details{' open' if k == 0 else ''}><summary>{e(q)}</summary><p>{e(ans)}</p></details>" for k, (q, ans) in enumerate(faq))
    return (head(f"{p['full']} ({p['days']} gün) | 2027 Ramazan Umresi Fiyatı",
                 f"2027 Ramazan umresi {p['full']}: {p['days']} gün, Mekke {p['mekke']} gün, Medine {p['medine']} gün. {tarih(p['dep'])} – {tarih(p['ret'])} arası, kişi başı {usd(from_price(p))}'dan başlayan fiyatlar. Uçak, vize ve otel dahil.",
                 f"{p['slug']}.html", ld=[ld_trip(p), ld_crumbs([("Programlar", "index.html#programlar"), (p["full"], p["slug"] + ".html")]), ld_faq(faq)]) + header("programlar", cta="#on-kayit") + f'''
<main>
<section class="phero">
  <div class="wrap">
    <div class="crumb"><a href="index.html">Ana Sayfa</a> / <a href="index.html#programlar">Programlar</a> / {e(p["full"])}</div>
    <h1>{e(p["full"])}</h1>
    <p>{e(p["desc"])}</p>
    <div class="facts">
      <div><small>Tarih</small><b>{p["dep"].day} {AY_KISA[p["dep"].month]} – {p["ret"].day} {AY_KISA[p["ret"].month]}</b></div>
      <div><small>Süre</small><b>{p["days"]} gün</b></div>
      <div><small>Mekke</small><b>{p["mekke"]} gün</b></div>
      <div><small>Medine</small><b>{p["medine"]} gün</b></div>
      <div><small>Kişi başı</small><b class="gold">{usd(from_price(p))}'dan</b></div>
    </div>
    <ul class="chips">{chips}</ul>
    <div class="hero__btns">
      <a class="btn btn--gold" href="#on-kayit">Ön kayıt bırak</a>
      <a class="btn btn--line" href="#" data-wa="{e(wa)}">{WA_SVG} WhatsApp'tan sor</a>
    </div>
  </div>
</section>
<nav class="subnav" aria-label="Sayfa içi"><div class="wrap">
  <a href="#fiyatlar">Fiyatlar</a><a href="#dahil">Neler dahil</a><a href="#oteller">Oteller</a><a href="#akis">Program akışı</a><a href="#sorular">Sorular</a><a href="#on-kayit">Ön kayıt</a>
</div></nav>

<section class="sec" id="fiyatlar">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Fiyatlar</div><h2>Kişi başı fiyatlar (USD)</h2>
      <p>Odadaki kişi sayısı arttıkça kişi başı fiyat düşer. Uçak, vize, sigorta, konaklama ve transferler fiyata dahildir.</p></div>
    <div class="prices">
      <table class="ptable"><thead><tr><th>Oda</th><th style="text-align:right">Kişi başı</th></tr></thead><tbody>{rows}</tbody></table>
      <div class="pbox"><h3>Çocuklar (yataksız)</h3><ul>{kids}</ul><p>{e(KIDS_NOTE)}</p></div>
    </div>
    <p class="paynote"><a href="ramazan-umresi-fiyatlari.html?program={p['slug']}#hesapla">Aileniz için toplam fiyatı hesaplayın →</a><br>Ödeme ve taksit seçenekleri için <a href="#" data-wa="Merhaba, {e(p['full'])} için ödeme ve taksit seçeneklerini öğrenmek istiyorum.">WhatsApp'tan bize yazın</a>.</p>
  </div>
</section>

<section class="sec sec--cream" id="dahil">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Neler dahil</div><h2>Fiyata dahil olanlar</h2></div>
    <div class="incl">
      <div><ul>{inc_top}</ul>
        <details class="more-list"><summary>Diğer {len(INCLUDED) - len(INC_TOP)} hizmeti göster</summary><ul>{inc_rest}</ul></details></div>
      <div class="no"><h3>Dahil olmayanlar</h3><ul>{exc}</ul></div>
    </div>
    <details class="notes-box"><summary>Önemli notlar ve iptal koşulları</summary><ul class="notes">{notes}</ul></details>
  </div>
</section>

<section class="sec" id="oteller">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Oteller</div><h2>Nerede kalacaksınız?</h2></div>
    <div class="hotels">
      <div class="hcard"><img src="images/otel/hidaya-01-dis-cephe.jpg" alt="Mekke'de konakladığımız Hidaya Towers otelinin dış cephesi" loading="lazy">
        <div class="b"><small>Mekke · {p["mekke"]} gün</small><h3>{HOTEL_MEKKE["name"]}</h3><p>{e(HOTEL_MEKKE["line"])}.</p><a class="more" href="konaklama.html">Otelin fotoğrafları →</a></div></div>
      <div class="hcard"><img src="images/genel/nabawi-night.jpg" alt="Gece Mescid-i Nebevî, Medine" loading="lazy">
        <div class="b"><small>Medine · {p["medine"]} gün</small><h3>{HOTEL_MEDINE["name"]}</h3><p>{e(HOTEL_MEDINE["line"])}.</p></div></div>
    </div>
  </div>
</section>

<section class="sec sec--cream" id="akis">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Program akışı</div><h2>{tarih(p["dep"])} – {tarih(p["ret"], True)}</h2>
      <p>{e(p["who"])} için hazırlandı.</p></div>
    {calendar([p])}
    <ol class="steps" style="margin-top:36px">{steps_html}</ol>
  </div>
</section>

<section class="sec" id="sorular">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Sorular</div><h2>Bu programla ilgili sorular</h2></div>
    <div class="qa">{faq_html}</div>
    <p style="margin-top:18px"><a href="sss.html" style="color:var(--gold2);font-weight:600">Tüm sık sorulanlar →</a></p>
  </div>
</section>

<section class="sec sec--line" id="on-kayit">
  <div class="wrap">
    <div class="contact">{form(p, title=f"{p['name']} için ön kayıt", sub="Bilgilerinizi bırakın; ekibimiz sizi arayıp oda ve tarih seçeneklerini anlatsın.")}
      <div><h3 style="font-size:1.6rem;margin-bottom:14px">Diğer programlar</h3><div class="others" style="grid-template-columns:1fr">{others}</div></div>
    </div>
  </div>
</section>
</main>
''' + footer(wa))


def page_konaklama():
    return (head("Ramazan Umresi Otelleri | Mekke Hidaya Towers ve Medine", "2027 Ramazan umresinde Mekke'de servisli Hidaya Towers'ta, Medine'de Mescid-i Nebevî'ye yaklaşık 350 m mesafede konaklıyoruz. Otel ve oda fotoğraflarını inceleyin.", "konaklama.html", ld=[ld_crumbs([("Konaklama", "konaklama.html")])])
            + header("konaklama") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Konaklama</h1><p>Mekke'de servisli Hidaya Towers'ta, Medine'de Mescid-i Nebevî'ye yürüme mesafesindeki Merkeziye bölgesinde kalıyoruz.</p></div></section>
<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Mekke</div><h2>Hidaya Towers</h2>
      <p>Maskuta durağında, Zemzem Tower'ın arkasında; Harem'e servisle ulaşılan otelimiz.</p>{HOTEL_FACTS}</div>
    {gallery(HOTEL_PHOTOS)}
  </div>
</section>
<section class="sec sec--cream">
  <div class="wrap two">
    <div><div class="kicker">Medine</div><h2 style="font-size:2.2rem;margin-bottom:10px">Merkeziye bölgesi</h2>
      <p style="color:var(--muted);margin-bottom:20px">Medine otelimiz Mescid-i Nebevî'nin hemen yakınındaki Merkeziye bölgesinde; Mescid'e yaklaşık 350 metre yürüme mesafesinde.</p>
      <img class="medphoto" src="images/genel/nabawi-night.jpg" alt="Gece Mescid-i Nebevî, Medine" loading="lazy" decoding="async"></div>
    <div class="facts-box"><dl>
      <dt>Oda tipleri</dt><dd>2, 3 ve 4 kişilik</dd>
      <dt>Yemek</dt><dd>Sabah kahvaltısı ve akşam yemeği</dd>
      <dt>Transfer</dt><dd>Havalimanı – otel ve Mekke – Medine arası dahil</dd>
      <dt>Harem servisi</dt><dd>Otelden Harem'e servis, Maskuta durağı</dd>
    </dl></div>
  </div>
</section>
</main>
''' + footer())


ABOUT = [
    "20 yıla yaklaşan sektör tecrübemizle, kutsal topraklara uzanan yolculuklarda bilgi, birikim ve organizasyon gücümüzü misafirlerimizin hizmetine sunuyoruz.",
    "Ramazan umresi organizasyonlarını yalnızca bir seyahat programı olarak değil, büyük bir sorumluluk ve emanet bilinciyle ele alıyoruz. Yolculuğun ilk hazırlık aşamasından kutsal topraklardaki konaklama ve ulaşım hizmetlerine, rehberlikten dönüş sürecine kadar her ayrıntıyı titizlikle planlıyoruz.",
    "Mekke ve Medine'de sunulan hizmetlerin kalitesini, konaklama seçeneklerini ve organizasyon süreçlerini misafirlerimizin beklentilerini dikkate alarak şekillendiriyoruz.",
    "Bizim için başarı yalnızca bir programı tamamlamak değil; misafirlerimizin gönül rahatlığıyla ibadet edebildiği, kendilerini güvende ve değerli hissettiği bir yolculuk sunabilmektir.",
    "Geçmişten gelen tecrübemizi, gelişen turizm anlayışı ve profesyonel hizmet yaklaşımımızla birleştirerek her Ramazan döneminde daha nitelikli organizasyonlar gerçekleştirmeyi hedefliyoruz.",
    "Çünkü kutsal topraklara yapılan yolculuk, sıradan bir seyahat değil; özen, güven ve sorumluluk gerektiren özel bir yolculuktur.",
]


def page_hakkimizda():
    paras = "".join(f"<p>{e(x)}</p>" for x in ABOUT)
    return (head("Hakkımızda | 20 Yıla Yakın Tecrübe, Yeşil Turizm Güvencesi", "Ramazan Umre Turları, TÜRSAB 12281 belgeli, IATA üyesi Bursa merkezli Yeşil Turizm'in Ramazan umresi organizasyonudur. 20 yıla yakın hac ve umre tecrübesi.", "hakkimizda.html", ld=[ld_crumbs([("Hakkımızda", "hakkimizda.html")])])
            + header("hakkimizda") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Hakkımızda</h1><p>20 yıla yaklaşan tecrübe, güven ve sorumluluk anlayışıyla.</p></div></section>
<section class="sec">
  <div class="wrap two">
    <div class="prose"><p class="lead">Kutsal yolculuklarda yanınızdayız.</p>{paras}</div>
    <div class="facts-box"><dl>
      <dt>Firma</dt><dd>{SITE['firma']} Seyahat Acentası</dd>
      <dt>TÜRSAB</dt><dd>Belge No: {SITE['tursab']}<br><small>TÜRSAB'daki adı: {SITE['unvan']}</small><br><a class="vlink" href="{SITE['tursab_url']}" target="_blank" rel="noopener">TÜRSAB'da sorgulayın ↗</a></dd>
      <dt>IATA</dt><dd>{SITE['iata']}</dd>
      <dt>Adres</dt><dd>{e(SITE['adres'])}</dd>
      <dt>WhatsApp</dt><dd><a href="#" data-wa="Merhaba, bilgi almak istiyorum.">{SITE['wa_show']}</a></dd>
    </dl>
    <p class="note" style="margin-top:12px">TÜRSAB'ın sayfasında "Belge No" alanına {SITE['tursab']} yazarak acentamızı görebilirsiniz.</p>
    <p style="margin-top:18px"><a class="btn btn--gold" href="index.html#programlar" style="width:100%">Programları gör</a></p></div>
  </div>
</section>
<section class="sec sec--cream" id="kafileler">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Kafilelerimiz</div><h2>Önceki kafilelerimizden kareler</h2>
      <p>Mekke'de, Medine'de ve ziyaretlerde misafirlerimizle. Büyütmek için fotoğrafa dokunun.</p></div>
    {kafile_grid(KAFILE)}
  </div>
</section>
</main>
''' + footer())


SSS = [
    ("Nasıl kayıt olurum?", "Sitedeki ön kayıt formunu doldurun ya da WhatsApp'tan yazın. Sizi arayıp programı, odaları ve gerekli belgeleri anlatırız. Kesin kayıt yazılı sözleşme ve ödemeyle tamamlanır."),
    ("Ön kayıt beni bağlar mı?", "Hayır. Ön kayıt yalnızca sizi aramamız için bir talep. Karar vermeden önce bütün sorularınızı sorabilirsiniz."),
    ("Programlar hangi tarihlerde?", "Ramazan Başı 5 – 18 Şubat, Ramazan Sonu 24 Şubat – 15 Mart, iki Tam Ramazan programı 5 Şubat – 18 Mart 2027 tarihleri arasında. Gidişler İstanbul Sabiha Gökçen'den Cidde'ye, dönüşler Medine'den İstanbul'a."),
    ("Fiyata neler dahil?", "Uçak bileti, umre vizesi, Diyanet kartı ve seyahat sigortası, konaklama, transferler, Mekke ve Medine ziyaretleri, 6 umre, kahvaltı ve akşam yemeği, rehberlik, umre rehberi kitabı, yol çantaları ve 5 litre zemzem. Kişisel harcamalar, otel ekstraları ve yurt dışı çıkış harcı dahil değildir."),
    ("Hangi otellerde kalacağız?", "Mekke'de servisli Hidaya Towers'ta (Maskuta durağı, Zemzem Tower arkası), Medine'de Mescid-i Nebevî'ye yaklaşık 350 metre mesafedeki Merkeziye bölgesinde kalıyoruz."),
    ("Ödeme ve taksit seçenekleri neler?", "Ödeme planı ve taksit seçeneklerini kayıt görüşmesinde sizinle birlikte belirliyoruz. WhatsApp'tan yazmanız ya da ön kayıt bırakmanız yeterli."),
    ("Odada kaç kişi kalıyor?", "2, 3 ve 4 kişilik oda seçenekleri var. Odadaki kişi sayısı arttıkça kişi başı fiyat düşer."),
    ("Çocuklar için fiyat nedir?", "Yataksız çocuk fiyatları: " + ", ".join(f"{a} {usd(v)}" for a, v in KIDS) + ". " + KIDS_NOTE),
    ("İptal etmek istersem ne olur?", "Vize alındıktan sonraki iptallerde 300 USD masraf bedeli, uçak bileti kesildikten sonraki iptallerde 250 USD bilet ceza bedeli alınır. Dönüş tarihinden önce dönmek isteyen yolcularımızın bilet ve transfer ücretleri kendilerine aittir."),
    ("Bursa dışından katılabilir miyim?", "Evet. Uçuşlar İstanbul'dan; tüm Türkiye'den iç hat bağlantı imkânı var. Hangi şehirden katılacağınızı bize söylemeniz yeterli."),
    ("Yaşlı veya yürüme güçlüğü olan yakınım katılabilir mi?", "Katılabilir. Ön kayıtta not olarak yazarsanız oda ve transfer planını buna göre yaparız."),
    ("Firmanızın belgesi var mı?", f"Organizasyon, TÜRSAB {SITE['tursab']} numaralı belgeyle çalışan {SITE['firma']} tarafından yapılır. Bursa'daki ofisimize gelip yüz yüze görüşebilirsiniz."),
]


def page_sss():
    items = "".join(f"<details{' open' if k == 0 else ''}><summary>{e(q)}</summary><p>{e(a)}</p></details>" for k, (q, a) in enumerate(SSS))
    return (head("Ramazan Umresi Sık Sorulan Sorular | 2027 Ramazan Umresi", "2027 Ramazan umresi hakkında sık sorulanlar: kayıt, tarihler, oteller, fiyata dahil olanlar, çocuk fiyatları ve iptal koşulları.", "sss.html",
                 ld=[ld_faq(SSS), ld_crumbs([("Sık Sorulanlar", "sss.html")])])
            + header("sss") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Sık Sorulan Sorular</h1><p>Ramazan umresi için bize en çok sorulan sorular ve cevapları.</p></div></section>
<section class="sec">
  <div class="wrap two">
    <div class="qa">{items}</div>
    <div class="facts-box"><h2 style="font-size:1.5rem;margin-bottom:8px">Sorunuzu bulamadınız mı?</h2>
      <p style="color:var(--muted);margin-bottom:16px">Aşı, gerekli belgeler, mahrem durumu ve Ravza ziyareti gibi konuları kayıt görüşmesinde tek tek anlatıyoruz. WhatsApp'tan yazın, ekibimiz size dönüş yapsın.</p>
      <a class="btn btn--wa" style="width:100%" href="#" data-wa="Merhaba, Ramazan umresi hakkında bir sorum var.">{WA_SVG} WhatsApp'tan sor</a></div>
  </div>
</section>
</main>
''' + footer("Merhaba, Ramazan umresi hakkında bir sorum var."))


def page_iletisim():
    return (head("İletişim | Ramazan Umre Turları", f"Ramazan umresi kaydı ve bilgi için WhatsApp ve telefon: {SITE['wa_show']}. E-posta ve Bursa Osmangazi ofis adresimiz.", "iletisim.html", ld=[ld_crumbs([("İletişim", "iletisim.html")])])
            + header("iletisim", cta="#on-kayit") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>İletişim</h1><p>WhatsApp'tan yazın, arayın ya da Bursa'daki ofisimize gelin.</p></div></section>
<section class="sec" id="on-kayit">
  <div class="wrap contact">{form(hl="h2")}{contact_info()}</div>
</section>
</main>
''' + footer())


# KVKK aydınlatma metni: genel bir TASLAKTIR. Yayından önce acente ya da bir hukukçu tarafından gözden geçirilmelidir.
KVKK = [
    ("Veri sorumlusu", f"6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) uyarınca kişisel verileriniz, veri sorumlusu sıfatıyla {SITE['firma']} (TÜRSAB Belge No: {SITE['tursab']}, adres: {SITE['adres']}) tarafından aşağıda açıklanan kapsamda işlenmektedir."),
    ("İşlenen kişisel veriler", "Ön kayıt formu veya WhatsApp üzerinden bize ilettiğiniz ad soyad, telefon numarası, şehir, ilgilendiğiniz program, kişi sayısı, oda tercihi ve not alanına yazdığınız bilgiler."),
    ("İşleme amaçları", "Ön kayıt ve bilgi taleplerinize dönüş yapmak, programlar, fiyatlar ve kayıt süreci hakkında bilgi vermek, talep etmeniz hâlinde kayıt ve sözleşme sürecini başlatmak."),
    ("Hukuki sebepler", "Verileriniz KVKK'nın 5. maddesinde yer alan, bir sözleşmenin kurulmasıyla doğrudan ilgili olması ve ilgili kişinin temel hak ve özgürlüklerine zarar vermemek kaydıyla veri sorumlusunun meşru menfaati hukuki sebeplerine ve gerekli hâllerde açık rızanıza dayanılarak işlenir."),
    ("Aktarım", "Form gönderildiğinde bilgileriniz WhatsApp (Meta Platforms) uygulaması ve bilgilerin firmamızın e-posta adresine iletilmesini sağlayan e-posta hizmeti aracılığıyla bize ulaşır. Bu hizmetlerin sunucuları yurt dışında bulunabilir; formdaki onay kutusunu işaretleyerek bu aktarıma açık rıza vermiş olursunuz. Verileriniz bunun dışında, yalnızca kayıt olmanız hâlinde vize, uçuş ve konaklama işlemleri için ilgili kurum ve iş ortaklarıyla ve yasal yükümlülükler kapsamında yetkili kamu kurumlarıyla paylaşılır."),
    ("Saklama süresi", "Ön kayıt bilgileriniz talebiniz sonuçlanana kadar ve sonrasında en fazla 1 yıl saklanır. Kayıt olmanız hâlinde ilgili mevzuatta öngörülen süreler uygulanır."),
    ("Haklarınız", "KVKK'nın 11. maddesi uyarınca verilerinizin işlenip işlenmediğini öğrenme, işlenmişse bilgi talep etme, işleme amacını ve amacına uygun kullanılıp kullanılmadığını öğrenme, aktarıldığı üçüncü kişileri bilme, eksik veya yanlış işlenmişse düzeltilmesini, şartları oluştuğunda silinmesini veya yok edilmesini isteme, bu işlemlerin aktarılan üçüncü kişilere bildirilmesini isteme, otomatik sistemlerle analiz sonucu aleyhinize bir sonuç çıkmasına itiraz etme ve kanuna aykırı işleme nedeniyle zarara uğramanız hâlinde zararın giderilmesini talep etme haklarına sahipsiniz."),
    ("Başvuru", f"Haklarınıza ilişkin taleplerinizi {SITE['email']} adresine e-posta göndererek ya da {SITE['adres']} adresine yazılı olarak iletebilirsiniz. Başvurunuz en geç 30 gün içinde ücretsiz olarak sonuçlandırılır."),
]


def page_kvkk():
    body = "".join(f"<h2 style=\"font-size:1.6rem;margin:28px 0 8px\">{e(t)}</h2><p>{e(x)}</p>" for t, x in KVKK)
    return (head("KVKK Aydınlatma Metni | Ramazan Umre Turları", "Ön kayıt formu ve WhatsApp üzerinden ilettiğiniz kişisel verilerin işlenmesine ilişkin aydınlatma metni.", "kvkk.html")
            + header() + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>KVKK Aydınlatma Metni</h1><p>Kişisel verilerinizin nasıl işlendiğini açıklıyoruz.</p></div></section>
<section class="sec">
  <div class="wrap"><div class="prose">{body}<p style="margin-top:28px;color:var(--muted);font-size:.95rem">Son güncelleme: Aralık 2026</p></div></div>
</section>
</main>
''' + footer())


def page_404():
    links = "".join(f'<a class="other" href="{p["slug"]}.html"><b>{e(p["full"])}</b><span>{p["days"]} gün · {usd(from_price(p))}\'dan</span></a>' for p in PROGRAMS)
    return (head("Sayfa bulunamadı | Ramazan Umre Turları", "Aradığınız sayfa bulunamadı.", "404.html", robots="noindex")
            + header() + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Sayfa bulunamadı</h1><p>Aradığınız sayfa taşınmış ya da kaldırılmış olabilir.</p></div></section>
<section class="sec">
  <div class="wrap two">
    <div><h2 style="font-size:2rem;margin-bottom:14px">Programlarımız</h2><div class="others" style="grid-template-columns:1fr">{links}</div></div>
    <div class="facts-box"><h3 style="font-size:1.5rem;margin-bottom:8px">Yardım ister misiniz?</h3>
      <p style="color:var(--muted);margin-bottom:16px">WhatsApp'tan yazın, size hemen yardımcı olalım.</p>
      <a class="btn btn--wa" style="width:100%" href="#" data-wa="Merhaba, sitenizde bir sayfayı bulamadım.">{WA_SVG} WhatsApp'tan yaz</a>
      <p style="margin-top:14px"><a class="btn btn--line-dark" href="index.html" style="width:100%">Ana sayfaya dön</a></p></div>
  </div>
</section>
</main>
''' + footer())

# ─── Rehber ve fiyat sayfaları ───────────────────────────────────
# Tarihler Diyanet 2027 dini günler takvimine göredir.
RAMAZAN_TAKVIM = [
    ("İlk teravih", "7 Şubat 2027 Pazar akşamı"),
    ("İlk oruç", "8 Şubat 2027 Pazartesi"),
    ("Kadir Gecesi", "5 Mart 2027 Cuma'yı Cumartesi'ye bağlayan gece"),
    ("Arefe", "8 Mart 2027 Pazartesi"),
    ("Ramazan Bayramı", "9 – 11 Mart 2027"),
]

REHBER_SSS = [
    ("2027 Ramazan ayı ne zaman başlıyor?", "Diyanet takvimine göre ilk oruç 8 Şubat 2027 Pazartesi günü tutulacak, ilk teravih 7 Şubat Pazar akşamı kılınacak. Suudi Arabistan'da Ramazan hilal gözlemine göre ilan edildiği için Mekke'de başlangıç bir gün farklı olabilir."),
    ("2027 Kadir Gecesi hangi gün?", "Diyanet takvimine göre Kadir Gecesi 5 Mart 2027 Cuma'yı Cumartesi'ye bağlayan gecedir. Ramazan Sonu ve iki Tam Ramazan programımızda bu geceyi Mekke'de geçirirsiniz."),
    ("Ramazan umresi kaç gün sürer?", "Programlarımız 14, 20 ve 42 gün sürer. 14 günlük program Ramazan'ın başını, 20 günlük program son günlerini ve bayramı, 42 günlük programlar ise Ramazan'ın tamamını kapsar."),
    ("2027 Ramazan umresi fiyatları ne kadar?", f"Kişi başı fiyatlar programa ve odadaki kişi sayısına göre {usd(min(from_price(x) for x in PROGRAMS))} ile {usd(max(max(r[1] for r in x['rooms']) for x in PROGRAMS))} arasındadır. Uçak, vize, sigorta, konaklama, transferler, kahvaltı ve akşam yemeği fiyata dahildir."),
    ("Ne zaman kayıt olmalıyım?", "Ramazan, Mekke'de otel ve uçuş talebinin en yüksek olduğu dönemdir. Erken kayıt, istediğiniz tarih ve oda seçeneğini ayırmanızı sağlar. Ödemesini tamamlayan misafirlerimiz sonradan gelen vize ve bilet zamlarından etkilenmez."),
]

HAZIRLIK = [
    ("Pasaport", "Dönüş tarihinden sonra en az 6 ay geçerli olmalı. Vize için gereken diğer belgelerin listesini kayıt sırasında iletiyoruz."),
    ("İhram ve kıyafet", "Erkekler için iki takım ihram. Şubat ve Mart'ta Mekke'de gündüzler ılık ya da sıcak, geceler serin olabilir; ince ve bol kıyafetlerin yanına ince bir hırka ekleyin."),
    ("Rahat ayakkabı", "Tavaf ve sa'y için çok yürüyeceksiniz. Daha önce giyip alıştığınız, kolay çıkarılan ayakkabı ya da terlik seçin."),
    ("İlaçlar", "Düzenli kullandığınız ilaçları yolculuk boyunca yetecek kadar, reçetesiyle birlikte el çantanızda taşıyın."),
    ("Küçük çanta ve şarj", "Harem'e giderken pasaport fotokopisi, telefon, şarj aleti ve su için küçük bir omuz çantası işinizi kolaylaştırır. Omuz çantası bizden."),
]


def page_rehber():
    takvim = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in RAMAZAN_TAKVIM)
    secim = prog_links(PROGRAMS)
    hazirlik = "".join(f"<details><summary>{e(a)}</summary><p>{e(b)}</p></details>" for a, b in HAZIRLIK)
    sss = "".join(f"<details{' open' if k == 0 else ''}><summary>{e(q)}</summary><p>{e(a)}</p></details>" for k, (q, a) in enumerate(REHBER_SSS))
    url = SITE["url"] + "ramazan-umresi-rehberi.html"
    article = {"@context": "https://schema.org", "@type": "Article", "headline": "2027 Ramazan Umresi Rehberi",
               "inLanguage": "tr-TR", "datePublished": gun_saat("2026-12-01"), "dateModified": gun_saat(),
               "image": SITE["url"] + "images/genel/og-kapak.jpg",
               "author": yazar(),
               "publisher": org_ref(),
               "mainEntityOfPage": url}
    return (head("2027 Ramazan Umresi Rehberi | Tarihler, Kadir Gecesi, Program Seçimi",
                 "2027 Ramazan umresi rehberi: Ramazan ne zaman başlıyor, Kadir Gecesi hangi gün, hangi program size uygun, fiyatı ne belirler, yanınıza neler almalısınız.",
                 "ramazan-umresi-rehberi.html",
                 ld=[article, ld_faq(REHBER_SSS), ld_crumbs([("2027 Ramazan Umresi Rehberi", "ramazan-umresi-rehberi.html")])])
            + header(cta="#on-kayit") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>2027 Ramazan Umresi Rehberi</h1><p>Tarihler, Kadir Gecesi, hangi programın size uygun olduğu ve yolculuk hazırlığı. Karar vermeden önce bilmeniz gerekenler tek sayfada.</p></div></section>

<section class="sec">
  <div class="wrap two">
    <div class="prose">
      <h2 style="font-size:2rem;margin-bottom:14px">2027'de Ramazan ne zaman?</h2>
      <p>Diyanet takvimine göre 2027 Ramazan ayı 8 Şubat Pazartesi günü başlıyor ve 29 gün sürüyor. Ramazan Bayramı 9 Mart Salı günü başlıyor. Kadir Gecesi, 5 Mart Cuma'yı Cumartesi'ye bağlayan gece.</p>
      <p>Suudi Arabistan'da Ramazan'ın başlangıcı hilal gözlemine göre ilan edilir, bu yüzden Mekke'deki ilk oruç Türkiye'den bir gün farklı olabilir.</p>
      <p><a href="kadir-gecesi-mekke.html" style="color:var(--gold2);font-weight:600">Kadir Gecesi'ni Mekke'de geçirmek →</a></p>
      <h2 style="font-size:2rem;margin:30px 0 14px">Ramazan'da umrenin önemi</h2>
      <p>Peygamber Efendimiz (s.a.v.), Ramazan ayında yapılan umrenin sevap bakımından hacca denk olduğunu bildirmiştir (Buhârî ve Müslim). Bu yüzden Ramazan, umre için yılın en çok tercih edilen dönemidir. Orucu, teravihi ve iftarı Harem'de yaşamak bu yolculuğu ayrı kılar.</p>
    </div>
    <div class="facts-box"><h3 style="font-size:1.4rem;margin-bottom:12px">2027 Ramazan takvimi</h3><dl>{takvim}</dl>
      <p style="margin-top:14px;font-size:.88rem;color:var(--muted)">Kaynak: Diyanet İşleri Başkanlığı 2027 dini günler takvimi.</p></div>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Program seçimi</div><h2>Hangi program size uygun?</h2>
      <p>Programlar süreye, Ramazan'ın hangi günlerini kapsadığına ve Mekke ile Medine'de kaç gün kaldığınıza göre ayrılıyor.</p></div>
    <div class="others" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">{secim}</div>
    <p style="margin-top:18px"><a href="index.html#takvim" style="color:var(--gold2);font-weight:600">Programları Ramazan takviminde karşılaştırın →</a></p>
    <p style="margin-top:8px"><a href="40-gunluk-ramazan-umresi.html" style="color:var(--gold2);font-weight:600">Ramazan'ın tamamı: 40 günlük Ramazan umresi →</a></p>
  </div>
</section>

<section class="sec">
  <div class="wrap two">
    <div class="prose">
      <h2 style="font-size:2rem;margin-bottom:14px">Ramazan umresi fiyatını ne belirler?</h2>
      <p><b>Süre:</b> 14 günlük program en uygun fiyatlı, 42 günlük programlar en kapsamlı olanlar.</p>
      <p><b>Oda:</b> Odadaki kişi sayısı arttıkça kişi başı fiyat düşer.</p>
      <p><b>Medine'de kalınan gün:</b> Medine'de 9 gün kalınan programın fiyatı, 4 gün kalınana göre daha yüksektir.</p>
      <p><b>Kayıt zamanı:</b> Vize ücretleri ve uçak fiyatları değişebilir. Ödemesini tamamlayan misafirlerimiz sonradan gelen zamlardan etkilenmez.</p>
      <p><a class="btn btn--gold" href="ramazan-umresi-fiyatlari.html">Tüm fiyatları karşılaştırın</a></p>
    </div>
    <div>
      <h2 style="font-size:2rem;margin-bottom:14px">Yanınıza neler almalısınız?</h2>
      <div class="qa">{hazirlik}</div>
    </div>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Sorular</div><h2>Ramazan umresi hakkında kısa cevaplar</h2></div>
    <div class="qa">{sss}</div>
    <p style="margin-top:18px"><a href="sss.html" style="color:var(--gold2);font-weight:600">Tüm sık sorulanlar →</a></p>
  </div>
</section>

<section class="sec sec--line" id="on-kayit">
  <div class="wrap">
    <div class="contact">{form()}
      <div><h3 style="font-size:1.6rem;margin-bottom:14px">Karar veremediniz mi?</h3>
        <p style="color:var(--muted);margin-bottom:16px">Hangi programın size uyduğunu WhatsApp'tan yazın, birlikte bakalım.</p>
        <a class="btn btn--wa" href="#" data-wa="Merhaba, 2027 Ramazan umresi için hangi programın bana uygun olduğunu öğrenmek istiyorum.">{WA_SVG} WhatsApp'tan sor</a></div>
    </div>
  </div>
</section>
</main>
''' + footer())


def calc_msg(p, room, people, bed, total):
    """Fiyat hesaplayıcının WhatsApp mesajı; site.js'teki hesaplayıcı aynı metni üretir."""
    return ("Merhaba, fiyat hesaplayıcıda şu seçimi yaptım:\n"
            f"Program: {p['full']} ({p['days']} gün)\nOda: {room} kişilik\nKişiler: {', '.join(people)}\n"
            + ("Çocuklar ayrı yatakta\n" if bed else "")
            + f"Hesaplanan toplam: {usd(total)}\nBu seçenek için bilgi almak istiyorum.")


def calculator():
    """Fiyat hesaplayıcı: program, oda ve kişi sayısına göre toplam tutar. Hesabı site.js yapar; burada sayfa
    ilk açıldığında görünen seçim (Tam Ramazan · 38 gün Mekke, 2 kişilik oda, 2 yetişkin) hazırlanır."""
    d_p, d_room, d_adult = 2, 2, 2
    p0 = PROGRAMS[d_p]
    price0 = dict(p0["rooms"])[d_room]
    total0 = d_adult * price0
    data = {"programs": [{"slug": x["slug"], "name": x["full"], "days": x["days"],
                          "rooms": {str(n): v for n, v in x["rooms"]}} for x in PROGRAMS],
            "kids": KIDS, "bed": KID_BED}
    # kısa adlar telefonda seçim kutusuna sığsın: "Ramazan Başı · 14 gün", "Tam Ramazan · 38 gün Mekke"
    short = lambda x: x["full"] if "·" in x["full"] else f'{x["name"]} · {x["days"]} gün'
    opts = "".join(f'<option value="{k}"{" selected" if k == d_p else ""}>{e(short(x))}</option>' for k, x in enumerate(PROGRAMS))
    rooms = "".join(f'<label><input type="radio" name="oda" value="{n}"{" checked" if n == d_room else ""}>'
                    f'<span>{n} kişilik<small data-r="{n}">{usd(v)}</small></span></label>' for n, v in p0["rooms"])

    def counter(name, label, sub, val, lo, hi):
        return (f'<div class="cnt"><div><b>{label}</b><small>{sub}</small></div>'
                f'<div class="cnt__c" role="group" aria-label="{label}, {sub}">'
                f'<button type="button" data-d="-1" aria-label="Azalt"{" disabled" if val <= lo else ""}>−</button>'
                f'<output data-n="{name}" data-min="{lo}" data-max="{hi}">{val}</output>'
                f'<button type="button" data-d="1" aria-label="Artır">+</button></div></div>')
    people = counter("a", "Yetişkin", "12 yaş ve üzeri", d_adult, 1, 10)
    people += "".join(counter(f"k{k}", "Çocuk", a, 0, 0, 6) for k, (a, _) in enumerate(KIDS))
    msg0 = calc_msg(p0, d_room, [f"{d_adult} yetişkin"], False, total0)
    return f'''<section class="sec sec--cream" id="hesapla">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Fiyat hesaplama</div><h2>Toplam fiyatı hesaplayın</h2>
      <p>Programı, odayı ve kaç kişi olduğunuzu seçin; toplam tutar hemen görünsün. Hesabı tek dokunuşla WhatsApp'tan bize gönderebilirsiniz.</p></div>
    <form class="calc" data-calc onsubmit="return false">
      <div class="calc__in">
        <div class="f"><label for="calc-p">Program</label><select id="calc-p" name="p">{opts}</select></div>
        <fieldset class="calc__rooms"><legend>Oda</legend><div class="seg">{rooms}</div>
          <p class="note">Kişi başı fiyat, odayı kaç kişinin paylaştığına göre değişir.</p></fieldset>
        <div class="calc__ppl">{people}</div>
        <label class="calc__bed" hidden><input type="checkbox" name="yatak"><span>Çocuklar ayrı yatakta kalsın (kişi başı fiyattan {KID_BED} USD indirimli)</span></label>
      </div>
      <div class="calc__out" aria-live="polite">
        <small>Toplam</small>
        <b class="calc__total">{usd(total0)}</b>
        <ul class="calc__lines"><li><span>{d_adult} yetişkin × {usd(price0)}</span><b>{usd(total0)}</b></li></ul>
        <p class="calc__note">Uçak, vize, sigorta, konaklama, transferler, kahvaltı ve akşam yemeği dahil. Kesin tutarı ve ödeme seçeneklerini görüşmemizde netleştiriyoruz.</p>
        <a class="btn btn--wa" href="#" data-wa="{e(msg0)}" data-calc-wa>{WA_SVG} WhatsApp'tan gönder</a>
      </div>
    </form>
    <script type="application/json" id="calc-data">{json.dumps(data, ensure_ascii=False)}</script>
  </div>
</section>'''


def page_fiyatlar():
    kids = "".join(f"<dt>{a}</dt><dd>{usd(v)}</dd>" for a, v in KIDS)
    inc = "".join(f"<li>{e(x)}</li>" for x in INCLUDED)
    exc = "".join(f"<li>{e(x)}</li>" for x in EXCLUDED)
    lo = min(from_price(x) for x in PROGRAMS)
    offers = {"@context": "https://schema.org", "@type": "ItemList", "name": "2027 Ramazan Umresi fiyatları",
              "itemListElement": [{"@type": "ListItem", "position": k + 1, "item": {
                  "@type": "TouristTrip", "name": x["full"], "url": SITE["url"] + x["slug"] + ".html",
                  "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": from_price(x),
                             "highPrice": max(r[1] for r in x["rooms"]), "offerCount": len(x["rooms"])}}} for k, x in enumerate(PROGRAMS)]}
    return (head("2027 Ramazan Umresi Fiyatları | 4 Program Karşılaştırma",
                 f"2027 Ramazan umresi fiyatları: dört programın 2, 3 ve 4 kişilik oda fiyatları tek tabloda. Kişi başı {usd(lo)}'dan başlayan fiyatlar, çocuk fiyatları ve fiyata dahil olanlar.",
                 "ramazan-umresi-fiyatlari.html",
                 ld=[offers, ld_crumbs([("2027 Ramazan Umresi Fiyatları", "ramazan-umresi-fiyatlari.html")])])
            + header(cta="#on-kayit") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>2027 Ramazan Umresi Fiyatları</h1><p>Dört programın kişi başı fiyatları tek tabloda. Uçak, vize, sigorta, konaklama, transferler, kahvaltı ve akşam yemeği fiyata dahildir.</p></div></section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Kişi başı, USD</div><h2>Programa ve odaya göre fiyatlar</h2>
      <p>Odadaki kişi sayısı arttıkça kişi başı fiyat düşer. Program adına dokunarak ayrıntıları görebilirsiniz.</p></div>
    <div>
      {price_table(PROGRAMS)}
    </div>
    <p style="margin-top:14px;color:var(--muted);font-size:.95rem">Ödeme ve taksit seçeneklerini görüşmemizde anlatıyoruz. Vize ücretlerinde ve havayolu fiyatlarında olabilecek değişiklikler programa yansıtılır; ödemesini tamamlayan misafirlerimiz bu değişikliklerden etkilenmez.</p>
  </div>
</section>

{calculator()}

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Neler dahil</div><h2>Fiyata dahil olanlar</h2></div>
    <div class="incl">
      <div><ul>{inc}</ul></div>
      <div><div class="no"><h3>Dahil olmayanlar</h3><ul>{exc}</ul></div>
        <div class="facts-box" style="margin-top:24px"><h3 style="font-size:1.4rem;margin-bottom:12px">Çocuk fiyatları (yataksız)</h3><dl>{kids}</dl>
          <p style="margin-top:14px;font-size:.92rem;color:var(--muted)">{e(KIDS_NOTE)}</p></div></div>
    </div>
  </div>
</section>

<section class="sec sec--line" id="on-kayit">
  <div class="wrap">
    <div class="contact">{form(title="Fiyat ve kayıt için ön kayıt bırakın")}
      <div><h3 style="font-size:1.6rem;margin-bottom:14px">Karar vermek için</h3>
        <div class="others" style="grid-template-columns:1fr">
          <a class="other" href="ramazan-umresi-rehberi.html"><b>2027 Ramazan Umresi Rehberi</b><span>Tarihler, Kadir Gecesi ve hangi programın size uygun olduğu</span></a>
          <a class="other" href="konaklama.html"><b>Konaklama</b><span>Hidaya Towers ve Medine otelimizin fotoğrafları</span></a>
          <a class="other" href="sss.html"><b>Sık Sorulan Sorular</b><span>Kayıt, iptal koşulları ve belgeler</span></a>
        </div></div>
    </div>
  </div>
</section>
</main>
''' + footer())


# ─── Bilgi sayfaları ──────────────────────────────────────────────
def guide_cta(title, wa_text, sub):
    """Bilgi sayfalarının sonundaki ön kayıt formu ve WhatsApp kutusu."""
    return f'''<section class="sec sec--line" id="on-kayit">
  <div class="wrap">
    <div class="contact">{form(title=title)}
      <div><h3 style="font-size:1.6rem;margin-bottom:14px">Sorunuz mu var?</h3>
        <p style="color:var(--muted);margin-bottom:16px">{e(sub)}</p>
        <a class="btn btn--wa" href="#" data-wa="{e(wa_text)}">{WA_SVG} WhatsApp'tan sor</a></div>
    </div>
  </div>
</section>'''


def faq_list(qa):
    return "".join(f"<details{' open' if k == 0 else ''}><summary>{e(q)}</summary><p>{e(a)}</p></details>" for k, (q, a) in enumerate(qa))


def page_kirk_gun():
    tam = [x for x in PROGRAMS if x["days"] == 42]
    mk = next(x for x in tam if x["slug"] == "program-tam-ramazan-a")  # Mekke'de 38 gün
    md = next(x for x in tam if x["slug"] == "program-tam-ramazan-b")  # Medine'de 9 gün
    lo = min(from_price(x) for x in tam)
    hi = max(v for x in tam for _, v in x["rooms"])
    assert lo / 42 < 40, "'günde $40'ın altında' cümlesini güncelleyin"
    dep, ret = mk["dep"], mk["ret"]
    once = (RAMAZAN["start"] - dep).days
    kids = ", ".join(f"{a} {usd(v)}" for a, v in KIDS)
    sss = [
        ("40 günlük Ramazan umresi ne kadar?", f"2027 Tam Ramazan programlarımızda kişi başı fiyat, programa ve odadaki kişi sayısına göre {usd(lo)} ile {usd(hi)} arasında. Uçak bileti, vize, sigorta, konaklama, transferler, kahvaltı ve akşam yemeği fiyata dahil."),
        ("Neden 40 değil 42 gün?", f"Gidiş {tarih(dep)}'ta, Ramazan başlamadan {once} gün önce; dönüş {tarih(ret)}'ta, bayramdan sonra. Böylece Ramazan'ın hiçbir gününü kaçırmaz, bayramdan sonra Medine'de de vakit geçirirsiniz."),
        ("Kadir Gecesi'ni Mekke'de geçirebilir miyim?", "Evet. Diyanet takvimine göre 2027 Kadir Gecesi 5 Mart Cuma'yı Cumartesi'ye bağlayan gece; iki Tam Ramazan programında da bu tarihte Mekke'desiniz."),
        ("Medine'de kaç gün kalınıyor?", f"Program {mk['no']}'te {mk['medine']} gün, Program {md['no']}'te {md['medine']} gün. Medine otelimiz {HOTEL_MEDINE['name']}nde; {HOTEL_MEDINE['line']}."),
        ("Çocuğumla katılabilir miyim?", f"Evet. Yataksız çocuk fiyatları: {kids}. {KIDS_NOTE}"),
    ]
    path = "40-gunluk-ramazan-umresi.html"
    wa = "Merhaba, 42 günlük Tam Ramazan programları hakkında bilgi almak istiyorum."
    return (head("40 Günlük Ramazan Umresi 2027 | Tam Ramazan Programları ve Fiyatları",
                 f"40 günlük Ramazan umresi 2027: Ramazan'ın tamamını kapsayan 42 günlük iki program, {tarih(dep)} – {tarih(ret)}. Kişi başı {usd(lo)}'dan; uçak, vize, otel, kahvaltı ve akşam yemeği dahil.",
                 path, ld=[ld_article("40 Günlük Ramazan Umresi 2027", path), ld_faq(sss), ld_crumbs([("40 Günlük Ramazan Umresi", path)])])
            + header(cta="#on-kayit") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>40 Günlük Ramazan Umresi</h1><p>Ramazan başlamadan yola çıkıp bayramdan sonra dönen, ayın tamamını kapsayan programlar. 2027'de Tam Ramazan programlarımız {tarih(dep)} – {tarih(ret)} arasında, 42 gün sürüyor.</p></div></section>

<section class="sec">
  <div class="wrap two">
    <div class="prose">
      <h2 style="font-size:2rem;margin-bottom:14px">Ramazan'ın tamamı neden 42 gün?</h2>
      <p>“40 günlük Ramazan umresi” denince Ramazan'ın ilk gününden bayrama kadar bütün ayı kutsal topraklarda geçiren programlar kastedilir. 2027'de Ramazan 8 Şubat Pazartesi günü başlıyor, Ramazan Bayramı 9 Mart Salı günü.</p>
      <p>Tam Ramazan programlarımız {tarih(dep)}'ta yola çıkıyor ve {tarih(ret)}'ta dönüyor. Ramazan'dan {once} gün önce varıp yol yorgunluğunu oruç başlamadan atarsınız; Ramazan'ın tamamını Mekke'de geçirir, ardından Medine'ye geçersiniz.</p>
      <h2 style="font-size:2rem;margin:30px 0 14px">Kimler için uygun?</h2>
      <p>İlk teravihten son teravihe her günü Harem'de geçirmek, son on geceyi ve Kadir Gecesi'ni Mekke'de yaşamak isteyenler için. Uzun süre izin alabilenler ve emekliler için de uygun bir seçenek.</p>
    </div>
    <div class="facts-box"><h3 style="font-size:1.4rem;margin-bottom:12px">Tam Ramazan programları</h3><dl>
      <dt>Gidiş</dt><dd>{tarih(dep, True)}, İstanbul Sabiha Gökçen – Cidde</dd>
      <dt>Dönüş</dt><dd>{tarih(ret, True)}, Medine – İstanbul</dd>
      <dt>Süre</dt><dd>42 gün</dd>
      <dt>Mekke</dt><dd>{mk['mekke']} ya da {md['mekke']} gün</dd>
      <dt>Medine</dt><dd>{mk['medine']} ya da {md['medine']} gün</dd>
      <dt>Kişi başı</dt><dd>{usd(lo)}'dan</dd>
    </dl></div>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">İki seçenek</div><h2>Mekke'de mi daha uzun, Medine'de mi?</h2>
      <p>İki programda da Ramazan'ın tamamı Mekke'de geçer. Fark, Medine'ye ne zaman geçtiğiniz ve orada kaç gün kaldığınızda.</p></div>
    <div class="others" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
      <a class="other" href="{mk['slug']}.html"><b>{e(mk['full'])}</b><span>Ramazan'ın tamamını ve bayramı Mekke'de geçirir, {tarih(mk['move'])}'ta Medine'ye geçersiniz. Mekke'de {mk['mekke']}, Medine'de {mk['medine']} gün. Kişi başı {usd(from_price(mk))}'dan.</span></a>
      <a class="other" href="{md['slug']}.html"><b>{e(md['full'])}</b><span>Ramazan'ın tamamını Mekke'de geçirir, {tarih(md['move'])}'ta Medine'ye geçip {md['medine']} gün kalırsınız; Mescid-i Nebevî'de 40 vakit namaz imkânı. Kişi başı {usd(from_price(md))}'dan.</span></a>
    </div>
    <div style="margin-top:24px">{price_table(tam)}</div>
    <p style="margin-top:14px;color:var(--muted);font-size:.95rem">Kişi başı fiyatlar, USD. Ramazan'ın tamamını kapsayan programlarda fiyat {usd(lo)}'dan başlıyor; bu, günde $40'ın altında demek.</p>
    <p style="margin-top:8px"><a href="ramazan-umresi-fiyatlari.html?program={mk['slug']}#hesapla" style="color:var(--gold2);font-weight:600">Aileniz için toplam fiyatı hesaplayın →</a></p>
  </div>
</section>

<section class="sec">
  <div class="wrap two">
    <div class="prose">
      <h2 style="font-size:2rem;margin-bottom:14px">42 günü verimli geçirmek için</h2>
      <p><b>Kendinize bir düzen kurun.</b> Ramazan'da Harem'in en kalabalık olduğu saatler iftar ve teravih vakitleridir; son on gecede buna gece yarısından sonra kılınan teheccüd namazı eklenir. Gündüz dinlenip ibadet vakitlerine dinç çıkmak, 42 günü yorulmadan geçirmenizi sağlar.</p>
      <p><b>İlaçlarınızı bütün süreye yetecek kadar alın.</b> Düzenli kullandığınız ilaçları reçetesiyle birlikte, yolculuğun tamamına yetecek kadar el çantanızda taşıyın.</p>
      <p><b>İki mevsime göre hazırlanın.</b> Şubat başında Mekke'de ve Medine'de geceler serin olabilir, Mart ortasına doğru gündüzler ısınır. İnce ve bol kıyafetlerin yanına ince bir hırka ekleyin.</p>
      <p><a href="ramazan-umresi-rehberi.html" style="color:var(--gold2);font-weight:600">2027 Ramazan Umresi Rehberi →</a></p>
    </div>
    <div>
      <h2 style="font-size:2rem;margin-bottom:14px">Sık sorulanlar</h2>
      <div class="qa">{faq_list(sss)}</div>
    </div>
  </div>
</section>

{guide_cta("Tam Ramazan için ön kayıt", wa, "Hangi Tam Ramazan programının size uyduğunu WhatsApp'tan yazın, birlikte bakalım.")}
</main>
''' + footer(wa))


def page_kadir():
    kadir = D(2027, 3, 5)  # Diyanet: 5 Mart Cuma'yı Cumartesi'ye bağlayan gece (RAMAZAN_TAKVIM ile aynı)
    kap = [x for x in PROGRAMS if x["dep"] <= kadir < x["move"]]
    yok = [x for x in PROGRAMS if x not in kap]
    assert [x["no"] for x in kap] == ["2", "3", "4"] and len(yok) == 1, "Kadir Gecesi sayfasındaki program cümlelerini güncelleyin"
    y = yok[0]
    takvim = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in RAMAZAN_TAKVIM)
    sss = [
        ("2027 Kadir Gecesi hangi gün?", "Diyanet İşleri Başkanlığı takvimine göre 2027 Kadir Gecesi, 5 Mart Cuma'yı Cumartesi'ye bağlayan gecedir."),
        ("Mekke'de Kadir Gecesi Türkiye ile aynı gece mi?", "Her zaman değil. Suudi Arabistan'da Ramazan'ın başlangıcı hilal gözlemine göre ilan edilir ve Türkiye'den bir gün farklı olabilir. Ramazan'ın son on gecesini Mekke'de geçirdiğiniz programlarda bu farktan etkilenmezsiniz."),
        ("Hangi programlarda Kadir Gecesi Mekke'de geçiyor?", "Ramazan Sonu (20 gün) ve iki Tam Ramazan programında (42 gün). Üçünde de Ramazan'ın son on gecesini Mekke'de geçirirsiniz."),
        ("Kadir Gecesi'nde Harem'e girmek zor mu?", "Harem bu gecelerde çok kalabalık olur; iç kısım dolduğunda ziyaretçiler avlulara ve çevredeki meydanlara yönlendirilir. Erken gitmek ve grubunuzla bir buluşma yeri belirlemek işinizi kolaylaştırır."),
    ]
    tips = [("Erken gidin", "İftardan önce Harem'e gidip yerinizi alırsanız akşam, yatsı ve teravihi aynı yerde kılabilirsiniz. Orucunuzu Harem'de hurma ve zemzemle açabilirsiniz."),
            ("Az eşya taşıyın", "Küçük bir çanta, su, seccade ve şarjlı bir telefon yeterli. Kalabalıkta büyük çantalar hem sizi hem çevrenizdekileri yorar."),
            ("Buluşma yeri belirleyin", "Kalabalıkta grubunuzdan ayrılabilirsiniz. Harem'e girmeden önce kapı numarası gibi belirgin bir buluşma yeri kararlaştırın."),
            ("Gücünüzü bölüştürün", "Son on gecenin her birini sabaha kadar ayakta geçirmek yorucu olabilir. Gündüz dinlenerek gecelere güç ayırın.")]
    tips_html = "".join(f'<div class="other other--static"><b>{e(t)}</b><span>{e(d)}</span></div>' for t, d in tips)
    path = "kadir-gecesi-mekke.html"
    wa = "Merhaba, Kadir Gecesi'ni Mekke'de geçirebileceğim programlar hakkında bilgi almak istiyorum."
    return (head("2027 Kadir Gecesi Mekke'de | Tarih, Harem'de Son On Gece ve Programlar",
                 "2027 Kadir Gecesi 5 Mart Cuma'yı Cumartesi'ye bağlayan gece. Kadir Gecesi'ni Mekke'de, Harem'de geçirmek için bilmeniz gerekenler ve bu geceyi kapsayan Ramazan umresi programları.",
                 path, ld=[ld_article("Kadir Gecesi'ni Mekke'de Geçirmek", path), ld_faq(sss), ld_crumbs([("Kadir Gecesi'ni Mekke'de Geçirmek", path)])])
            + header(cta="#on-kayit") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Kadir Gecesi'ni Mekke'de Geçirmek</h1><p>2027 Kadir Gecesi'nin tarihi, Harem'de son on gecenin nasıl geçtiği ve bu geceyi Mekke'de geçirdiğiniz Ramazan umresi programları.</p></div></section>

<section class="sec">
  <div class="wrap two">
    <div class="prose">
      <h2 style="font-size:2rem;margin-bottom:14px">2027 Kadir Gecesi ne zaman?</h2>
      <p>Diyanet İşleri Başkanlığı takvimine göre 2027 Kadir Gecesi, 5 Mart Cuma'yı Cumartesi'ye bağlayan gece. Türkiye'de Kadir Gecesi, Ramazan'ın 27. gecesinde idrak edilir.</p>
      <p>Kadir Gecesi'nin Ramazan'ın son on gecesi içinde arandığı bilinir. Bu yüzden Mekke'de son on gecenin tamamı, özellikle tek geceler çok kalabalık geçer. Suudi Arabistan'da Ramazan'ın başlangıcı hilal gözlemine göre ilan edildiği için Mekke'deki takvim Türkiye'den bir gün farklı olabilir.</p>
      <h2 style="font-size:2rem;margin:30px 0 14px">Bin aydan hayırlı gece</h2>
      <p>Kur'an-ı Kerim'de Kadir Gecesi'nin bin aydan daha hayırlı olduğu bildirilir (Kadir Suresi, 3. ayet). Peygamber Efendimiz (s.a.v.), bu geceyi inanarak ve karşılığını Allah'tan bekleyerek ihya edenin geçmiş günahlarının bağışlanacağını haber vermiştir (Buhârî, Müslim).</p>
    </div>
    <div class="facts-box"><h3 style="font-size:1.4rem;margin-bottom:12px">2027 Ramazan takvimi</h3><dl>{takvim}</dl>
      <p style="margin-top:14px;font-size:.88rem;color:var(--muted)">Kaynak: Diyanet İşleri Başkanlığı 2027 dini günler takvimi.</p></div>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Harem'de son on gece</div><h2>Kadir Gecesi Harem'de nasıl geçer?</h2>
      <p>Ramazan boyunca yatsıdan sonra teravih kılınır; son on gecede buna gece yarısından sonra kılınan teheccüd namazı eklenir. Kadir Gecesi'ne yakın gecelerde Harem'in içi, avluları ve çevresindeki meydanlar dolar, pek çok kişi yatsıdan saatler önce yerini alır.</p></div>
    <div class="others" style="grid-template-columns:repeat(auto-fit,minmax(230px,1fr))">{tips_html}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Programlar</div><h2>Kadir Gecesi'ni Mekke'de geçirdiğiniz programlar</h2>
      <p>Üç programımızda Ramazan'ın son on gecesi Mekke'de geçer. {e(y['full'])} ({y['days']} gün) ise {tarih(y['ret'])}'ta döndüğü için Kadir Gecesi'ni kapsamaz.</p></div>
    <div class="others" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">{prog_links(kap)}</div>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Sorular</div><h2>Kadir Gecesi hakkında kısa cevaplar</h2></div>
    <div class="qa">{faq_list(sss)}</div>
  </div>
</section>

{guide_cta("Kadir Gecesi için ön kayıt", wa, "Kadir Gecesi'ni kapsayan programlar hakkında WhatsApp'tan yazın, birlikte bakalım.")}
</main>
''' + footer(wa))


def page_bursa():
    lo = min(from_price(x) for x in PROGRAMS)
    hi = max(v for x in PROGRAMS for _, v in x["rooms"])
    wa = "Merhaba, Bursa ofisinize gelmek istiyorum. Uygun bir zaman öğrenebilir miyim?"
    sss = [
        ("Bursa'daki ofisiniz nerede?", f"Ofisimiz {SITE['adres']} adresinde. Çalışma saatlerimiz: {SITE['saat']}."),
        ("Kayıt için ofise gelmem gerekiyor mu?", "Gerekmiyor. Programları ve kayıt adımlarını WhatsApp ya da telefonla da anlatıyoruz. Dilerseniz ofisimize gelip yüz yüze de görüşebilirsiniz."),
        ("Uçuşlar Bursa'dan mı kalkıyor?", "Hayır. Gidiş uçuşlarımız İstanbul Sabiha Gökçen Havalimanı'ndan Cidde'ye, dönüş uçuşları Medine'den İstanbul'a."),
        ("Ramazan umresi fiyatları ne kadar?", f"Kişi başı fiyatlar programa ve odadaki kişi sayısına göre {usd(lo)} ile {usd(hi)} arasında. Uçak bileti, vize, sigorta, konaklama, transferler, kahvaltı ve akşam yemeği fiyata dahil."),
    ]
    path = "bursa-ramazan-umresi.html"
    return (head("Bursa Ramazan Umresi 2027 | Bursa Ofisli Yeşil Turizm",
                 f"Bursa'dan 2027 Ramazan umresi: Osmangazi'deki ofisimizde programları yüz yüze konuşun. 14, 20 ve 42 günlük programlar, kişi başı {usd(lo)}'dan; uçak, vize ve otel dahil. TÜRSAB {SITE['tursab']}.",
                 path, ld=[ld_agency(), ld_faq(sss), ld_crumbs([("Bursa'dan Ramazan Umresi", path)])])
            + header(cta="#on-kayit") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Bursa'dan Ramazan Umresi</h1><p>{SITE['firma']}, Bursa Osmangazi'de ofisi olan, 20 yıla yakın hac ve umre tecrübesine sahip bir seyahat acentası. 2027 Ramazan umresi programlarını ofisimizde yüz yüze konuşabilirsiniz.</p></div></section>

<section class="sec">
  <div class="wrap two">
    <div class="prose">
      <h2 style="font-size:2rem;margin-bottom:14px">Bursa'daki ofisimiz</h2>
      <p>Ofisimiz Osmangazi'de, Aktarhüssam Mahallesi'nde, Fevzi Çakmak Caddesi üzerinde. Programları, oda seçeneklerini ve kayıt adımlarını burada birlikte konuşabiliriz. Gelmeden önce WhatsApp'tan haber verirseniz sizi bekleriz.</p>
      <p>Ofise gelemiyorsanız programları WhatsApp ve telefonla da anlatıyoruz.</p>
      <h2 style="font-size:2rem;margin:30px 0 14px">Yolculuk nasıl başlıyor?</h2>
      <p>Gidiş uçuşlarımız İstanbul Sabiha Gökçen Havalimanı'ndan Cidde'ye, dönüş uçuşları Medine'den İstanbul'a. Bursa'dan havalimanına ulaşımla ilgili sorularınızı ekibimize iletebilirsiniz.</p>
      <h2 style="font-size:2rem;margin:30px 0 14px">Yüz yüze görüşebileceğiniz bir acente</h2>
      <p>Umre, aylar öncesinden planlanan ve güven isteyen bir yolculuk. Bursa'da adresi belli, TÜRSAB belgeli bir acenteyle çalışmak, soru sormak ya da yolculuk öncesi bilgi almak istediğinizde kapısını çalabileceğiniz bir muhatap demek.</p>
    </div>
    <div class="facts-box"><h3 style="font-size:1.4rem;margin-bottom:12px">Ofis bilgileri</h3><dl>
      <dt>Adres</dt><dd>{e(SITE['adres'])}<br><a class="vlink" href="{SITE['maps']}" target="_blank" rel="noopener">Haritada açın ↗</a></dd>
      <dt>Saatler</dt><dd>{SITE['saat']}</dd>
      <dt>WhatsApp</dt><dd><a href="#" data-wa="{e(wa)}">{SITE['wa_show']}</a></dd>
      <dt>TÜRSAB</dt><dd>Belge No: {SITE['tursab']}<br><a class="vlink" href="{SITE['tursab_url']}" target="_blank" rel="noopener">TÜRSAB'da sorgulayın ↗</a></dd>
    </dl></div>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Programlar</div><h2>2027 Ramazan umresi programlarımız</h2>
      <p>Uçak bileti, vize, sigorta, konaklama, transferler, kahvaltı ve akşam yemeği tek fiyata dahil. Kişi başı {usd(lo)}'dan başlayan fiyatlar.</p></div>
    <div class="others" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">{prog_links(PROGRAMS)}</div>
    <p style="margin-top:18px"><a href="ramazan-umresi-fiyatlari.html#hesapla" style="color:var(--gold2);font-weight:600">Aileniz için toplam fiyatı hesaplayın →</a></p>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Kafilelerimiz</div><h2>Önceki kafilelerimizden kareler</h2></div>
    {kafile_grid(KAFILE[:4])}
    <p style="margin-top:18px"><a class="btn btn--line-dark" href="hakkimizda.html#kafileler">Tüm fotoğraflar</a></p>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Sorular</div><h2>Bursa'dan katılım hakkında</h2></div>
    <div class="qa">{faq_list(sss)}</div>
  </div>
</section>

{guide_cta("Ön kayıt bırakın", wa, "Ofisimize gelmeden önce WhatsApp'tan yazın, uygun bir saat ayarlayalım.")}
</main>
''' + footer(wa))


def main():
    pages = {"index.html": page_index(), "konaklama.html": page_konaklama(), "hakkimizda.html": page_hakkimizda(),
             "sss.html": page_sss(), "iletisim.html": page_iletisim(), "kvkk.html": page_kvkk(),
             "ramazan-umresi-rehberi.html": page_rehber(), "ramazan-umresi-fiyatlari.html": page_fiyatlar(),
             "40-gunluk-ramazan-umresi.html": page_kirk_gun(), "kadir-gecesi-mekke.html": page_kadir(),
             "bursa-ramazan-umresi.html": page_bursa()}
    for i, p in enumerate(PROGRAMS):
        pages[p["slug"] + ".html"] = page_program(p, i)
    pages["404.html"] = page_404()
    for name, content in pages.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(webp_pictures(wa_links(content)))
        print("yazıldı:", name)
    urls = [k for k in pages if k != "404.html"]
    today = dt.date.today().isoformat()
    sm = "".join(f"  <url><loc>{SITE['url']}{'' if k == 'index.html' else k}</loc><lastmod>{today}</lastmod></url>\n" for k in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n')
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /S%C4%B0TE/\n\nSitemap: {SITE['url']}sitemap.xml\n")
    print("yazıldı: sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
