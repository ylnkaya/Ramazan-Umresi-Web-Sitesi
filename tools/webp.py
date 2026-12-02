"""images/ altındaki .jpg dosyalarının yanına daha hafif .webp kopyalarını üretir.

Kullanım:  python3 tools/webp.py
Yeni bir fotoğraf eklediğinizde bu betiği bir kez çalıştırın, sonra tools/build.py'yi çalıştırın.
build.py, yanında .webp bulunan her görseli <picture> ile sunar; .webp desteklemeyen eski
tarayıcılar .jpg'yi görmeye devam eder. og-kapak.jpg sosyal medya önizlemesi içindir, olduğu gibi kalır.
"""
import pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
QUALITY = 75

before = after = 0
for jpg in sorted((ROOT / "images").rglob("*.jpg")):
    if jpg.name == "og-kapak.jpg":
        continue
    webp = jpg.with_suffix(".webp")
    if not webp.exists() or webp.stat().st_mtime < jpg.stat().st_mtime:
        with Image.open(jpg) as im:
            im.save(webp, "WEBP", quality=QUALITY, method=6)
    before += jpg.stat().st_size
    after += webp.stat().st_size
print(f"jpg toplam {before // 1024} KB, webp toplam {after // 1024} KB")
