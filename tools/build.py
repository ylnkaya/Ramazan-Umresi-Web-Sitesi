#!/usr/bin/env python3
"""Sitenin tüm HTML sayfalarını tek bir veri kaynağından üretir.

Kullanım (depo kökünden):  python3 tools/build.py

Fiyat, tarih, otel gibi bilgileri değiştirmek için aşağıdaki SITE ve PROGRAMS
verisini düzenleyip betiği tekrar çalıştırın. Üretilen .html dosyalarını
elle düzenlemeyin; bir sonraki çalıştırmada üzerine yazılır.
"""
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITE = {
    "name": "Ramazan Umre Turları",
    "domain": "ramazanumreturlari.com",
    "url": "https://ramazanumreturlari.com/",
    "firma": "Yeşil Turizm",
    "tursab": "12281",
    "wa_show": "+90 540 445 44 43",
    "wa_tel": "+905404454443",
    "ofis_show": "+90 224 220 11 88",
    "ofis_tel": "+902242201188",
    "email": "ramazanumreturlari@hotmail.com",
    "adres": "Aktarhüssam Mah. Fevzi Çakmak Cad. Grup Apt. No:35 D:5, Osmangazi / Bursa",
    "maps": "https://www.google.com/maps/search/?api=1&query=Aktarh%C3%BCssam+Mah.+Fevzi+%C3%87akmak+Cad.+No%3A35+Osmangazi+Bursa",
    "saat": "Hafta içi 09:00 – 18:00",
}

# Ramazan 2027 yaklaşık 8 Şubat – 8 Mart; gece aralıkları tarihler kesinleşince güncellenecek.
INCLUDED = [
    "Tüm Türkiye'den iç hat bağlantılı uçak bileti",
    "Cidde giriş / Medine çıkış",
    "Havalimanı transferleri",
    "Mekke – Medine arası VIP otobüs",
    "Umre vizesi işlemleri",
    "Seyahat sigortası",
    "Diyanet İşleri Başkanlığı kartı",
    "6 umre ibadeti",
    "Bedir ziyareti ve Taif gezisi",
    "Türk aşçılarla yemek hizmeti",
    "Deneyimli din görevlisi rehberliği",
    "7/24 Türkçe destek hattı",
]
EXCLUDED = ["Kişisel harcamalar ve alışveriş", "Pasaport ücreti", "Programda yazmayan ek turlar"]
KIDS = [("0–2 yaş", 550), ("3–5 yaş", 900), ("6–11 yaş", 1050)]

PROGRAMS = [
    {
        "slug": "program-ramazan-basi", "no": "1", "name": "Ramazan Başı", "full": "Ramazan Başı Programı",
        "days": 15, "mekke": 11, "medine": 4, "nights": (1, 15),
        "rooms": [(2, 1450), (3, 1350), (4, 1300)],
        "short": "Ramazan'ın ilk yarısı, teravihler Mescid-i Haram'da.",
        "desc": "Ramazan'ın ilk gecelerini Kâbe'nin yanında karşılamak isteyenler için 15 günlük program. "
                "Mekke'de 11, Medine'de 4 gün kalırsınız; uçak, vize, sigorta ve transferler fiyata dahildir.",
        "who": "İzin süresi kısıtlı olanlar ve Ramazan'ın başını kutsal topraklarda geçirmek isteyenler",
    },
    {
        "slug": "program-ramazan-sonu", "no": "2", "name": "Ramazan Sonu", "full": "Ramazan Sonu Programı",
        "days": 20, "mekke": 16, "medine": 4, "nights": (11, 30),
        "rooms": [(2, 1650), (3, 1550), (4, 1450)],
        "short": "Son 20 gün; Kadir Gecesi Mescid-i Haram'da.",
        "desc": "Ramazan'ın son 20 gününü kapsayan program, Kadir Gecesi'nin arandığı son on geceyi de içine alır. "
                "Mekke'de 16, Medine'de 4 gün kalırsınız.",
        "who": "Kadir Gecesi'ni Harem'de ihya etmek isteyenler",
    },
    {
        "slug": "program-tam-ramazan-a", "no": "3", "name": "Tam Ramazan", "full": "Tam Ramazan — Mekke Ağırlıklı",
        "tag": "Mekke ağırlıklı",
        "days": 42, "mekke": 38, "medine": 4, "nights": (1, 30),
        "rooms": [(2, 1950), (3, 1800), (4, 1650)],
        "short": "Bütün Ramazan, ağırlıklı olarak Mekke'de.",
        "desc": "İlk teravihten bayrama kadar bütün Ramazan'ı kutsal topraklarda geçirirsiniz. "
                "42 günün 38'i Mekke'de, 4'ü Medine'de geçer.",
        "who": "Ramazan'ın her gecesini Harem'de geçirmek isteyenler",
    },
    {
        "slug": "program-tam-ramazan-b", "no": "4", "name": "Tam Ramazan", "full": "Tam Ramazan — Medine Ağırlıklı",
        "tag": "Medine ağırlıklı",
        "days": 42, "mekke": 33, "medine": 9, "nights": (1, 30),
        "rooms": [(2, 2250), (3, 2050), (4, 1850)],
        "short": "Bütün Ramazan, Medine'de daha uzun kalış.",
        "desc": "Bütün Ramazan'ı kapsayan programın Medine'ye daha çok zaman ayıran seçeneği. "
                "42 günün 33'ü Mekke'de, 9'u Medine'de geçer; Mescid-i Nebevî'de daha uzun vakit geçirirsiniz.",
        "who": "Medine'de daha uzun kalmak ve Ravza'yı tekrar tekrar ziyaret etmek isteyenler",
    },
]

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

e = html.escape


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

LOGO = '''<svg viewBox="0 0 380 88" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ramazan Umre Turları">
<g transform="translate(4,4)"><circle cx="40" cy="40" r="37" fill="none" stroke="#C9A860" stroke-width="0.6" opacity="0.4"/>
<defs><mask id="lg-m"><rect width="80" height="80" fill="white"/><circle cx="48" cy="35" r="27" fill="black"/></mask></defs>
<circle cx="37" cy="43" r="30" fill="#C9A860" mask="url(#lg-m)"/>
<g transform="translate(62,24)"><rect x="-4.5" y="-4.5" width="9" height="9" fill="#C9A860"/><rect x="-4.5" y="-4.5" width="9" height="9" fill="#C9A860" transform="rotate(45)"/><circle r="1.5" fill="#0F1A33"/></g></g>
<line x1="95" y1="16" x2="95" y2="72" stroke="#C9A860" stroke-width="0.8" opacity="0.3"/>
<text x="108" y="36" font-family="Georgia,serif" font-size="15" letter-spacing="4" fill="white">RAMAZAN</text>
<line x1="108" y1="44" x2="300" y2="44" stroke="#C9A860" stroke-width="0.5" opacity="0.35"/>
<text x="108" y="60" font-family="Georgia,serif" font-size="15" letter-spacing="4" fill="white">UMRE TURLARI</text>
<text class="logo-tag" x="108" y="75" font-family="Georgia,serif" font-size="6.5" letter-spacing="3.5" fill="#C9A860" opacity="0.85">YEŞİL TURİZM GÜVENCESİYLE</text>
</svg>'''

NAV = [("index.html#programlar", "Programlar", "programlar"), ("konaklama.html", "Konaklama", "konaklama"),
       ("hakkimizda.html", "Hakkımızda", "hakkimizda"), ("sss.html", "Sık Sorulanlar", "sss"),
       ("iletisim.html", "İletişim", "iletisim")]


def head(title, desc, path, og_img="images/genel/og-kapak.jpg", preload=None):
    pre = f'\n<link rel="preload" as="image" href="{preload}" media="(max-width: 700px)">' if preload else ""
    return f'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0F1A33">
<link rel="icon" type="image/svg+xml" href="images/favicon.svg">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:type" content="website">
<meta property="og:locale" content="tr_TR">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE['url']}{path}">
<meta property="og:image" content="{SITE['url']}{og_img}">
<meta name="twitter:card" content="summary_large_image">{pre}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
</head>
<body>
'''


def header(active=""):
    links = "".join(f'<a href="{h}"{" aria-current=page" if k == active else ""}>{t}</a>' for h, t, k in NAV)
    mlinks = '<a href="index.html">Ana Sayfa</a>' + "".join(f'<a href="{h}">{t}</a>' for h, t, k in NAV)
    return f'''<header class="hdr">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="Ana sayfa">{LOGO}</a>
    <nav class="nav" aria-label="Ana menü">{links}</nav>
    <a class="btn btn--gold hdr__cta" href="index.html#on-kayit">Ön Kayıt</a>
    <button class="burger" aria-label="Menü" aria-expanded="false"><span></span></button>
  </div>
</header>
<nav class="mnav" aria-label="Mobil menü">{mlinks}<a class="btn btn--gold" href="index.html#on-kayit">Ön Kayıt Bırak</a></nav>
'''


def footer(wa_text="Merhaba, Ramazan Umresi programları hakkında bilgi almak istiyorum."):
    progs = "".join(f'<li><a href="{p["slug"]}.html">{e(p["full"])} ({p["days"]} gün)</a></li>' for p in PROGRAMS)
    return f'''<footer class="ftr">
  <div class="wrap">
    <div class="ftr__grid">
      <div class="ftr__brand">
        <a class="logo" href="index.html" aria-label="Ana sayfa">{LOGO}</a>
        <p>Ramazan umresi organizasyonları {SITE['firma']} tarafından düzenlenir.</p>
        <span class="badge">TÜRSAB Belge No: {SITE['tursab']}</span>
      </div>
      <div><h4>Programlar</h4><ul>{progs}</ul></div>
      <div><h4>Kurumsal</h4><ul>
        <li><a href="hakkimizda.html">Hakkımızda</a></li><li><a href="konaklama.html">Konaklama</a></li>
        <li><a href="sss.html">Sık Sorulanlar</a></li><li><a href="iletisim.html">İletişim</a></li></ul></div>
      <div><h4>İletişim</h4><ul>
        <li><a href="#" data-wa="{e(wa_text)}">WhatsApp: {SITE['wa_show']}</a></li>
        <li><a href="tel:{SITE['ofis_tel']}">Ofis: {SITE['ofis_show']}</a></li>
        <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
        <li>{e(SITE['adres'])}</li></ul></div>
    </div>
    <div class="ftr__legal">
      <span>© 2026 {SITE['name']} · {SITE['firma']} · TÜRSAB {SITE['tursab']}</span>
      <span>{SITE['domain']} · ramazanumre.com</span>
    </div>
  </div>
</footer>
<div class="dock">
  <a class="btn btn--wa" href="#" data-wa="{e(wa_text)}">{WA_SVG} WhatsApp</a>
  <a class="btn btn--gold" href="tel:{SITE['wa_tel']}">{icon("phone", "ico")} Ara</a>
</div>
<a class="fab" href="#" data-wa="{e(wa_text)}" aria-label="WhatsApp ile yazın"><span style="color:#fff">{WA_SVG}</span></a>
<script src="assets/site.js"></script>
</body>
</html>
'''


def form(program=None, title="Ön kayıt bırakın", sub="Bilgilerinizi bırakın, ekibimiz sizi arayıp programı ve kayıt adımlarını anlatsın."):
    if program:
        prog_field = ""
        attr = f' data-program="{e(program["full"])}"'
    else:
        opts = "".join(f'<option value="{e(p["full"])}" data-slug="{p["slug"]}">{e(p["full"])} · {p["days"]} gün</option>' for p in PROGRAMS)
        prog_field = f'''<div class="f"><label for="f-prog">Program *</label>
        <select id="f-prog" name="program" required><option value="">Seçiniz</option>{opts}<option value="Henüz karar vermedim">Henüz karar vermedim</option></select></div>'''
        attr = ""
    pid = program["slug"] if program else "genel"
    return f'''<form class="form" data-wa-form{attr} novalidate>
  <h3>{title}</h3>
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
  <label class="f-check"><input type="checkbox" name="onay"> <span>Bu bilgilerin yalnızca bana dönüş yapılması için kullanılmasını kabul ediyorum. Bilgilerim WhatsApp mesajıyla birlikte firmanın e-posta adresine de iletilir.</span></label>
  <button class="btn btn--gold" type="submit">{WA_SVG} WhatsApp ile gönder</button>
  <div class="f-msg" role="alert"></div>
  <div class="f-ok">Mesajınız WhatsApp'ta hazırlandı, göndermeniz yeterli. Pencere açılmadıysa <a href="#" target="_blank" rel="noopener"><u>buraya dokunun</u></a>.</div>
  <p class="f-foot">Bu bir ön kayıttır. Kesin kayıt, yazılı sözleşme ve ödeme ile tamamlanır.</p>
</form>'''


def calendar(progs):
    axis = "".join(f"<span>{i}</span>" for i in range(1, 31))
    rows = ""
    for p in progs:
        a, b = p["nights"]
        bars = f'<span class="cal__bar" style="grid-column:{a}/{min(b, 20) + 1}"></span>' if a <= 20 else ""
        if b >= 21:
            bars += f'<span class="cal__bar cal__bar--kadir" style="grid-column:{max(a, 21)}/{b + 1}"></span>'
        rows += (f'<div class="cal__row-name">Program {p["no"]} · {e(p["name"])}<small>Ramazan\'ın {a}–{b}. geceleri</small></div>'
                 f'<div class="cal__track" role="img" aria-label="{e(p["full"])}: Ramazan\'ın {a}. – {b}. geceleri">'
                 f'<span class="cal__kadir"></span>{bars}</div>')
    return f'''<div class="cal">
  <div class="cal__grid">
    <div class="cal__axis-pad"></div><div class="cal__axis" aria-hidden="true">{axis}<em class="cal__kadir-label">Son on gece<span> · Kadir Gecesi</span></em></div>
    {rows}
  </div>
</div>'''


def card(p):
    a, b = p["mekke"], p["medine"]
    pct = round(a * 100 / (a + b))
    return f'''<a class="card" href="{p["slug"]}.html">
  <div class="card__top"><div class="card__no">PROGRAM {p["no"]} · {p["days"]} GÜN</div><h3>{e(p["name"])}</h3></div>
  <div class="card__body">
    <div class="split" aria-hidden="true"><i class="mk" style="width:{pct}%"></i><i class="md" style="width:{100 - pct}%"></i></div>
    <div class="split-l"><span>Mekke {a} gün</span><span>Medine {b} gün</span></div>
    <div class="card__price"><small>Kişi başı başlangıç fiyatı</small><b>{usd(from_price(p))}<small>'dan</small></b></div>
    <span class="card__go">Programı incele →</span>
  </div>
</a>'''


def gallery(items, title_hint=True):
    figs = "".join(f'<button class="gal__item" type="button"><img src="images/otel/{f}" alt="{e(a)}" loading="{"eager" if k < 3 else "lazy"}" decoding="async"><span>{e(a)}</span></button>' for k, (f, a) in enumerate(items))
    hint = '<p class="gal__hint">Yana kaydırarak tüm fotoğrafları görebilir, büyütmek için dokunabilirsiniz.</p>' if title_hint else ""
    return f'''<div class="gal">
  <div class="gal__nav"><button type="button" data-dir="-1" aria-label="Önceki fotoğraflar">←</button><button type="button" data-dir="1" aria-label="Sonraki fotoğraflar">→</button></div>
  <div class="gal__strip">{figs}</div>
  {hint}
</div>'''


def contact_info():
    return f'''<div class="cinfo">
  <a href="#" data-wa="Merhaba, Ramazan Umresi programları hakkında bilgi almak istiyorum.">{icon("wa")}<div><small>WhatsApp</small><b>{SITE['wa_show']}</b><span>Mesajlarınıza en kısa sürede dönüyoruz</span></div></a>
  <a href="tel:{SITE['wa_tel']}">{icon("phone")}<div><small>Telefon</small><b>{SITE['wa_show']}</b><span>{SITE['saat']}</span></div></a>
  <a href="tel:{SITE['ofis_tel']}">{icon("phone")}<div><small>Ofis</small><b>{SITE['ofis_show']}</b><span>{SITE['firma']}, Bursa</span></div></a>
  <a href="mailto:{SITE['email']}">{icon("mail")}<div><small>E-posta</small><b>{SITE['email']}</b></div></a>
  <a href="{SITE['maps']}" target="_blank" rel="noopener">{icon("pin")}<div><small>Ofis adresi</small><b>{e(SITE['adres'])}</b><span>Haritada aç</span></div></a>
</div>'''


# ─── Sayfalar ────────────────────────────────────────────────────
def page_index():
    cards = "".join(card(p) for p in PROGRAMS)
    return (head("2027 Ramazan Umresi | Yeşil Turizm güvencesiyle Ramazan Umre Turları",
                 "15, 20 ve 42 günlük 2027 Ramazan Umresi programları. Fiyatlar, oteller ve tarihler bir arada. TÜRSAB 12281 belgeli Yeşil Turizm güvencesiyle.",
                 "", preload="images/genel/kaaba-night-mobil.jpg")
            + header("programlar") + f'''
<main>
<section class="hero" style="background-image:url('images/genel/kaaba-night.jpg')">
  <style>@media(max-width:700px){{.hero{{background-image:url('images/genel/kaaba-night-mobil.jpg')!important}}}}</style>
  <div class="wrap">
    <div class="hero__body">
      <div class="hero__eyebrow">2027 Ramazan Umresi</div>
      <h1>Bu Ramazan'ı <em>Kâbe'nin yanında</em> geçirin</h1>
      <p>15 günden 42 güne dört program. Uçak, vize, otel ve rehberlik tek fiyatta; kaç gece Mekke'de, kaç gece Medine'de kalacağınız baştan belli.</p>
      <div class="hero__btns">
        <a class="btn btn--gold" href="#programlar">Programları gör</a>
        <a class="btn btn--line" href="#" data-wa="Merhaba, 2027 Ramazan Umresi hakkında bilgi almak istiyorum.">{WA_SVG} WhatsApp'tan sor</a>
      </div>
    </div>
  </div>
</section>
<section class="sec" id="programlar">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Programlar</div><h2>Size uyan süreyi seçin</h2>
      <p>Her kartta programın süresini, Mekke ve Medine'de geçen günleri ve başlangıç fiyatını görürsünüz. Ayrıntılar programın kendi sayfasında.</p></div>
    <div class="cards">{cards}</div>
  </div>
</section>

<div class="trust"><div class="wrap"><ul>
  <li>{icon("shield")}<div><b>TÜRSAB {SITE['tursab']}</b>Belgeli acente: {SITE['firma']}</div></li>
  <li>{icon("years")}<div><b>20 yıla yakın</b>Hac ve umre tecrübesi</div></li>
  <li>{icon("plane")}<div><b>Her şey dahil</b>Uçak, vize, sigorta, transfer</div></li>
  <li>{icon("pin")}<div><b>Bursa ofisi</b>Yüz yüze görüşme imkânı</div></li>
</ul></div></div>

<section class="sec" id="takvim">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Ramazan takvimi</div><h2>Hangi program hangi geceleri kapsıyor?</h2>
      <p>Her çizgi, o programla Ramazan'ın hangi gecelerinde kutsal topraklarda olacağınızı gösterir. Çizginin altın renkli kısmı, Kadir Gecesi'nin arandığı son on geceye denk gelen günlerdir.</p></div>
    {calendar(PROGRAMS)}
  </div>
</section>

<section class="sec sec--cream" id="konaklama">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Konaklama</div><h2>Mekke'de Hidaya Towers</h2>
      <p>Bu fotoğrafları otelde kendimiz çektik; odaları ve ortak alanları gördüğünüz gibi bulacaksınız.</p></div>
    {gallery(HOTEL_PHOTOS)}
    <p style="margin-top:18px"><a class="btn btn--line-dark" href="konaklama.html">Konaklama ayrıntıları</a></p>
  </div>
</section>

<section class="sec sec--navy">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Neden biz</div><h2>Yolculuğun her adımında aynı ekip</h2></div>
    <div class="why">
      <div class="why__item">{icon("shield")}<h3>Belgeli ve adresli</h3><p>{SITE['firma']}, TÜRSAB {SITE['tursab']} numaralı belgeyle çalışır. Bursa'daki ofisimize gelip programı yüz yüze konuşabilirsiniz.</p></div>
      <div class="why__item">{icon("plane")}<h3>Fiyat baştan net</h3><p>Uçak bileti, vize, sigorta, transferler, yemek ve rehberlik fiyata dahil. Neyin dahil olmadığı da her program sayfasında yazılı.</p></div>
      <div class="why__item">{icon("users")}<h3>Rehber yanınızda</h3><p>Deneyimli din görevlisi rehberliğinde umrelerinizi yaparsınız. Yolculuk boyunca 7/24 Türkçe destek hattımız açıktır.</p></div>
    </div>
  </div>
</section>

<section class="sec" id="on-kayit">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Bize ulaşın</div><h2>Yerinizi şimdiden ayırtın</h2>
      <p>Ramazan dönemi otelleri erken doluyor. Ön kayıt bırakmanız sizi bağlamaz; ekibimiz sizi arayıp soruları cevaplar.</p></div>
    <div class="contact">{form()}{contact_info()}</div>
  </div>
</section>
</main>
''' + footer())


def page_program(p, i):
    rows = "".join(f"<tr><td>{n} kişilik oda</td><td>{usd(v)}</td></tr>" for n, v in p["rooms"])
    kids = "".join(f"<li><span>{a}</span><b>{usd(v)}</b></li>" for a, v in KIDS)
    inc = "".join(f"<li>{e(x)}</li>" for x in INCLUDED)
    exc = "".join(f"<li>{e(x)}</li>" for x in EXCLUDED)
    others = "".join(f'<a class="other" href="{o["slug"]}.html"><b>{e(o["full"])}</b><span>{o["days"]} gün · Mekke {o["mekke"]} · Medine {o["medine"]} · {usd(from_price(o))}\'dan</span></a>'
                     for o in PROGRAMS if o is not p)
    a, b = p["nights"]
    wa = f'Merhaba, {p["full"]} ({p["days"]} gün) hakkında bilgi almak istiyorum.'
    steps = [
        ("Kalkış", "Türkiye'deki şehrinizden iç hat bağlantısıyla uçuş"),
        ("Cidde'ye varış", "Havalimanından Mekke'deki otele transfer"),
        (f"Mekke · {p['mekke']} gün", "Umreler, teravihler, Taif gezisi"),
        ("Medine'ye geçiş", "VIP otobüsle yolculuk ve Bedir ziyareti"),
        (f"Medine · {p['medine']} gün", "Mescid-i Nebevî ve Ravza ziyaretleri"),
        ("Dönüş", "Medine'den Türkiye'ye uçuş"),
    ]
    steps_html = "".join(f"<li><b>{e(t)}</b><span>{e(d)}</span></li>" for t, d in steps)
    faq = [
        ("Çocuklar için fiyat nedir?", "Çocuk fiyatları yaşa göre değişir: " + ", ".join(f"{a2} {usd(v)}" for a2, v in KIDS) + ". 12 yaş ve üzeri yetişkin fiyatına dahildir."),
        ("Hangi şehirden uçabilirim?", "Program tüm Türkiye'den iç hat bağlantılıdır. Hangi havalimanından katılacağınızı ön kayıtta yazmanız yeterli."),
        ("Vize ve sigorta için ne yapmam gerekiyor?", "Umre vizesi ve seyahat sigortası fiyata dahildir, işlemleri biz yürütürüz. Sizden geçerli bir pasaport ve istenen belgeleri isteriz."),
        ("Ön kayıt bırakınca ne oluyor?", "Ekibimiz sizi arar, sorularınızı cevaplar ve oda ile tarih seçeneklerini anlatır. Kesin kayıt yazılı sözleşme ve ödemeyle tamamlanır."),
    ]
    faq_html = "".join(f"<details{' open' if k == 0 else ''}><summary>{e(q)}</summary><p>{e(ans)}</p></details>" for k, (q, ans) in enumerate(faq))
    return (head(f"{p['full']} ({p['days']} gün) | 2027 Ramazan Umresi",
                 f"{p['full']}: {p['days']} gün, Mekke {p['mekke']} gün, Medine {p['medine']} gün. Kişi başı {usd(from_price(p))}'dan başlayan fiyatlar. Uçak, vize ve otel dahil.",
                 f"{p['slug']}.html") + header("programlar") + f'''
<main>
<section class="phero">
  <div class="wrap">
    <div class="crumb"><a href="index.html">Ana sayfa</a> / <a href="index.html#programlar">Programlar</a> / {e(p["full"])}</div>
    <h1>{e(p["full"])}</h1>
    <p>{e(p["desc"])}</p>
    <div class="facts">
      <div><small>Süre</small><b>{p["days"]} gün</b></div>
      <div><small>Mekke</small><b>{p["mekke"]} gün</b></div>
      <div><small>Medine</small><b>{p["medine"]} gün</b></div>
      <div><small>Kişi başı</small><b class="gold">{usd(from_price(p))}'dan</b></div>
    </div>
    <div class="hero__btns">
      <a class="btn btn--gold" href="#on-kayit">Ön kayıt bırak</a>
      <a class="btn btn--line" href="#" data-wa="{e(wa)}">{WA_SVG} WhatsApp'tan sor</a>
    </div>
  </div>
</section>
<nav class="subnav" aria-label="Sayfa içi"><div class="wrap">
  <a href="#geceler">Geceler</a><a href="#akis">Akış</a><a href="#oteller">Oteller</a><a href="#fiyatlar">Fiyatlar</a><a href="#dahil">Dahil olanlar</a><a href="#sorular">Sorular</a><a href="#on-kayit">Ön kayıt</a>
</div></nav>

<section class="sec" id="geceler">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Ramazan'ın hangi geceleri</div><h2>{a}. geceden {b}. geceye</h2>
      <p>{e(p["who"])} için hazırlandı.</p></div>
    {calendar([p])}
  </div>
</section>

<section class="sec sec--cream" id="akis">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Yolculuğun akışı</div><h2>Kalkıştan dönüşe</h2></div>
    <ol class="steps">{steps_html}</ol>
  </div>
</section>

<section class="sec" id="oteller">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Oteller</div><h2>Nerede kalacaksınız?</h2></div>
    <div class="hotels">
      <div class="hcard"><img src="images/otel/hidaya-01-dis-cephe.jpg" alt="Hidaya Towers dış cephe" loading="lazy">
        <div class="b"><small>Mekke · {p["mekke"]} gün</small><h3>Hidaya Towers</h3><p>Mescid-i Haram'a yürüme mesafesinde, 5 yıldızlı.</p><a class="more" href="konaklama.html">Otelin fotoğrafları →</a></div></div>
      <div class="hcard"><img src="images/genel/nabawi-night.jpg" alt="Mescid-i Nebevî, Medine" loading="lazy">
        <div class="b"><small>Medine · {p["medine"]} gün</small><h3>5 yıldızlı otel</h3><p>Mescid-i Nebevî'ye yakın konumda. Otelin adı ve fotoğrafları kesinleşince burada yer alacak.</p></div></div>
    </div>
  </div>
</section>

<section class="sec sec--cream" id="fiyatlar">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Fiyatlar</div><h2>Kişi başı fiyatlar (USD)</h2>
      <p>Fiyat odadaki kişi sayısına göre değişir. Uçak, vize, sigorta ve transferler fiyata dahildir.</p></div>
    <div class="prices">
      <table class="ptable"><thead><tr><th>Oda</th><th style="text-align:right">Kişi başı</th></tr></thead><tbody>{rows}</tbody></table>
      <div class="pbox"><h3>Çocuklar</h3><ul>{kids}</ul><p>12 yaş ve üzeri yetişkin fiyatına dahildir. Ödeme takvimi ve iptal koşulları kesin kayıtta yazılı sözleşmeyle paylaşılır.</p></div>
    </div>
  </div>
</section>

<section class="sec" id="dahil">
  <div class="wrap">
    <div class="incl">
      <div><h3>Fiyata dahil olanlar</h3><ul>{inc}</ul></div>
      <div class="no"><h3>Dahil olmayanlar</h3><ul>{exc}</ul></div>
    </div>
  </div>
</section>

<section class="sec sec--cream" id="sorular">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Sorular</div><h2>Bu programla ilgili sorular</h2></div>
    <div class="qa">{faq_html}</div>
    <p style="margin-top:18px"><a href="sss.html" style="color:var(--gold2);font-weight:600">Tüm sık sorulanlar →</a></p>
  </div>
</section>

<section class="sec" id="on-kayit">
  <div class="wrap">
    <div class="contact">{form(p, title=f"{p['name']} için ön kayıt", sub="Bilgilerinizi bırakın; ekibimiz sizi arayıp oda ve tarih seçeneklerini anlatsın.")}
      <div><h3 style="font-size:1.6rem;margin-bottom:14px">Diğer programlar</h3><div class="others" style="grid-template-columns:1fr">{others}</div></div>
    </div>
  </div>
</section>
</main>
''' + footer(wa))


def page_konaklama():
    return (head("Konaklama | Hidaya Towers ve Medine otelimiz", "2027 Ramazan Umresi programlarında Mekke'de Hidaya Towers'ta konaklıyoruz. Otelin kendi çektiğimiz fotoğrafları.", "konaklama.html")
            + header("konaklama") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Konaklama</h1><p>Mekke'de Hidaya Towers'ta, Medine'de Mescid-i Nebevî'ye yakın 5 yıldızlı bir otelde kalıyoruz.</p></div></section>
<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div class="kicker">Mekke</div><h2>Hidaya Towers</h2>
      <p>Mescid-i Haram'a yürüme mesafesinde, 5 yıldızlı. Fotoğrafların hepsini otelde kendimiz çektik.</p></div>
    {gallery(HOTEL_PHOTOS)}
  </div>
</section>
<section class="sec sec--cream">
  <div class="wrap two">
    <div><div class="kicker">Medine</div><h2 style="font-size:2.2rem;margin-bottom:10px">5 yıldızlı otel</h2>
      <p style="color:var(--muted)">Mescid-i Nebevî'ye yakın konumda. Otelin adı ve fotoğrafları kesinleşince bu sayfada yer alacak.</p></div>
    <div class="facts-box"><dl>
      <dt>Oda tipleri</dt><dd>2, 3 ve 4 kişilik</dd>
      <dt>Yemek</dt><dd>Türk aşçılarla yemek hizmeti</dd>
      <dt>Transfer</dt><dd>Havalimanı ve Mekke – Medine arası dahil</dd>
    </dl></div>
  </div>
</section>
</main>
''' + footer())


ABOUT = [
    "20 yıla yaklaşan sektör tecrübemizle, kutsal topraklara uzanan yolculuklarda bilgi, birikim ve organizasyon gücümüzü misafirlerimizin hizmetine sunuyoruz.",
    "Ramazan Umresi organizasyonlarını yalnızca bir seyahat programı olarak değil, büyük bir sorumluluk ve emanet bilinciyle ele alıyoruz. Yolculuğun ilk hazırlık aşamasından kutsal topraklardaki konaklama ve ulaşım hizmetlerine, rehberlikten dönüş sürecine kadar her ayrıntıyı titizlikle planlıyoruz.",
    "Mekke ve Medine’de sunulan hizmetlerin kalitesini, konaklama seçeneklerini ve organizasyon süreçlerini misafirlerimizin beklentilerini dikkate alarak şekillendiriyoruz.",
    "Bizim için başarı yalnızca bir programı tamamlamak değil; misafirlerimizin gönül rahatlığıyla ibadet edebildiği, kendilerini güvende ve değerli hissettiği bir yolculuk sunabilmektir.",
    "Geçmişten gelen tecrübemizi, gelişen turizm anlayışı ve profesyonel hizmet yaklaşımımızla birleştirerek her Ramazan döneminde daha nitelikli organizasyonlar gerçekleştirmeyi hedefliyoruz.",
    "Çünkü kutsal topraklara yapılan yolculuk, sıradan bir seyahat değil; özen, güven ve sorumluluk gerektiren özel bir yolculuktur.",
]


def page_hakkimizda():
    paras = "".join(f"<p>{e(x)}</p>" for x in ABOUT)
    return (head("Hakkımızda | 20 yıllık tecrübe, Yeşil Turizm güvencesi", "Ramazan Umre Turları, TÜRSAB 12281 belgeli Yeşil Turizm'in Ramazan umresi organizasyonudur.", "hakkimizda.html")
            + header("hakkimizda") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Hakkımızda</h1><p>20 yıllık tecrübe, güven ve sorumluluk anlayışıyla.</p></div></section>
<section class="sec">
  <div class="wrap two">
    <div class="prose"><p class="lead">Kutsal yolculuklarda yanınızdayız.</p>{paras}</div>
    <div class="facts-box"><dl>
      <dt>Firma</dt><dd>{SITE['firma']} Seyahat Acentası</dd>
      <dt>TÜRSAB</dt><dd>Belge No: {SITE['tursab']}</dd>
      <dt>Adres</dt><dd>{e(SITE['adres'])}</dd>
      <dt>Ofis</dt><dd><a href="tel:{SITE['ofis_tel']}">{SITE['ofis_show']}</a></dd>
      <dt>WhatsApp</dt><dd><a href="#" data-wa="Merhaba, bilgi almak istiyorum.">{SITE['wa_show']}</a></dd>
    </dl>
    <p style="margin-top:18px"><a class="btn btn--gold" href="index.html#programlar" style="width:100%">Programları gör</a></p></div>
  </div>
</section>
</main>
''' + footer())


SSS = [
    ("Nasıl kayıt olurum?", "Sitedeki ön kayıt formunu doldurun ya da WhatsApp'tan yazın. Sizi arayıp programı, odaları ve gerekli belgeleri anlatırız. Kesin kayıt yazılı sözleşme ve ödemeyle tamamlanır."),
    ("Ön kayıt beni bağlar mı?", "Hayır. Ön kayıt yalnızca sizi aramamız için bir talep. Karar vermeden önce bütün sorularınızı sorabilirsiniz."),
    ("Programlar hangi tarihlerde?", "Ramazan 2027'nin yaklaşık 8 Şubat – 8 Mart arasında olması bekleniyor. Her programın Ramazan'ın hangi gecelerini kapsadığı ana sayfadaki takvimde görünüyor. Kesin uçuş tarihlerini açıklandığında hem sitede hem WhatsApp'tan duyuruyoruz."),
    ("Fiyata neler dahil?", "Tüm Türkiye'den iç hat bağlantılı uçak bileti, vize, seyahat sigortası, otel, havalimanı ve şehirler arası transferler, yemek ve rehberlik. Kişisel harcamalar ve pasaport ücreti dahil değildir."),
    ("Hangi otellerde kalacağız?", "Mekke'de Mescid-i Haram'a yürüme mesafesindeki Hidaya Towers'ta, Medine'de Mescid-i Nebevî'ye yakın 5 yıldızlı bir otelde kalıyoruz."),
    ("Odada kaç kişi kalıyor?", "2, 3 ve 4 kişilik oda seçenekleri var. Odadaki kişi sayısı arttıkça kişi başı fiyat düşer."),
    ("Çocuklar için fiyat nedir?", "Çocuk fiyatları yaşa göre değişir: " + ", ".join(f"{a} {usd(v)}" for a, v in KIDS) + ". 12 yaş ve üzeri yetişkin fiyatına dahildir."),
    ("Bursa dışından katılabilir miyim?", "Evet. Programlar tüm Türkiye'den iç hat bağlantılıdır; hangi havalimanından katılacağınızı bize söylemeniz yeterli."),
    ("Yaşlı veya yürüme güçlüğü olan yakınım katılabilir mi?", "Katılabilir. Ön kayıtta not olarak yazarsanız oda ve transfer planını buna göre yaparız."),
    ("Firmanızın belgesi var mı?", f"Organizasyon, TÜRSAB {SITE['tursab']} numaralı belgeyle çalışan {SITE['firma']} tarafından yapılır. Bursa'daki ofisimize gelip yüz yüze görüşebilirsiniz."),
]


def page_sss():
    items = "".join(f"<details{' open' if k == 0 else ''}><summary>{e(q)}</summary><p>{e(a)}</p></details>" for k, (q, a) in enumerate(SSS))
    return (head("Sık Sorulanlar | 2027 Ramazan Umresi", "Kayıt, tarihler, oteller, fiyata dahil olanlar ve çocuk fiyatları hakkında sık sorulan sorular.", "sss.html")
            + header("sss") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>Sık sorulanlar</h1><p>Ramazan umresi için bize en çok sorulan sorular ve cevapları.</p></div></section>
<section class="sec">
  <div class="wrap two">
    <div class="qa">{items}</div>
    <div class="facts-box"><h3 style="font-size:1.5rem;margin-bottom:8px">Sorunuzu bulamadınız mı?</h3>
      <p style="color:var(--muted);margin-bottom:16px">WhatsApp'tan yazın, ekibimiz size dönüş yapsın.</p>
      <a class="btn btn--wa" style="width:100%" href="#" data-wa="Merhaba, Ramazan Umresi hakkında bir sorum var.">{WA_SVG} WhatsApp'tan sor</a></div>
  </div>
</section>
</main>
''' + footer("Merhaba, Ramazan Umresi hakkında bir sorum var."))


def page_iletisim():
    return (head("İletişim | Ramazan Umre Turları", "WhatsApp, telefon, e-posta ve Bursa ofis adresimiz.", "iletisim.html")
            + header("iletisim") + f'''
<main>
<section class="pagehead"><div class="wrap"><h1>İletişim</h1><p>WhatsApp'tan yazın, arayın ya da Bursa'daki ofisimize gelin.</p></div></section>
<section class="sec">
  <div class="wrap contact">{form()}{contact_info()}</div>
</section>
</main>
''' + footer())


def main():
    pages = {"index.html": page_index(), "konaklama.html": page_konaklama(), "hakkimizda.html": page_hakkimizda(),
             "sss.html": page_sss(), "iletisim.html": page_iletisim()}
    for i, p in enumerate(PROGRAMS):
        pages[p["slug"] + ".html"] = page_program(p, i)
    for name, content in pages.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(content)
        print("yazıldı:", name)


if __name__ == "__main__":
    main()
