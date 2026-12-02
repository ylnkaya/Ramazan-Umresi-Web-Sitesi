/* Ramazan Umre Turları — ortak davranışlar */
(function () {
  var WA = '905404454443';
  /* Ön kayıtların e-posta kopyası (FormSubmit, ücretsiz). İlk gönderimde bu adrese bir onay e-postası gelir; onaylandıktan sonra kayıtlar e-postaya da düşer. */
  var MAIL = 'https://formsubmit.co/ajax/ramazanumreturlari@hotmail.com';
  function waUrl(text) { return 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text); }

  /* Şehir alanı: yazdıkça 81 il önerilir */
  var ILLER = ['Adana','Adıyaman','Afyonkarahisar','Ağrı','Aksaray','Amasya','Ankara','Antalya','Ardahan','Artvin','Aydın','Balıkesir','Bartın','Batman','Bayburt','Bilecik','Bingöl','Bitlis','Bolu','Burdur','Bursa','Çanakkale','Çankırı','Çorum','Denizli','Diyarbakır','Düzce','Edirne','Elazığ','Erzincan','Erzurum','Eskişehir','Gaziantep','Giresun','Gümüşhane','Hakkari','Hatay','Iğdır','Isparta','İstanbul','İzmir','Kahramanmaraş','Karabük','Karaman','Kars','Kastamonu','Kayseri','Kilis','Kırıkkale','Kırklareli','Kırşehir','Kocaeli','Konya','Kütahya','Malatya','Manisa','Mardin','Mersin','Muğla','Muş','Nevşehir','Niğde','Ordu','Osmaniye','Rize','Sakarya','Samsun','Siirt','Sinop','Sivas','Şanlıurfa','Şırnak','Tekirdağ','Tokat','Trabzon','Tunceli','Uşak','Van','Yalova','Yozgat','Zonguldak','Yurt dışı'];
  var low = function (t) { return t.toLocaleLowerCase('tr-TR').trim(); };
  document.querySelectorAll('.city').forEach(function (box) {
    var inp = box.querySelector('input'), list = box.querySelector('ul'), hits = [], at = -1;
    function close() { list.hidden = true; inp.setAttribute('aria-expanded', 'false'); at = -1; }
    function pick(name) { inp.value = name; close(); }
    function mark() { list.querySelectorAll('li').forEach(function (li, i) { li.setAttribute('aria-selected', i === at); if (i === at) li.scrollIntoView({ block: 'nearest' }); }); }
    function render() {
      var q = low(inp.value);
      if (!q) { close(); return; }
      var starts = ILLER.filter(function (c) { return low(c).indexOf(q) === 0; });
      var inside = ILLER.filter(function (c) { return low(c).indexOf(q) > 0; });
      hits = starts.concat(inside).slice(0, 8);
      if (!hits.length || (hits.length === 1 && low(hits[0]) === q)) { close(); return; }
      list.innerHTML = '';
      hits.forEach(function (c) {
        var li = document.createElement('li'), k = low(c).indexOf(q);
        li.setAttribute('role', 'option');
        li.innerHTML = c.slice(0, k) + '<mark>' + c.slice(k, k + q.length) + '</mark>' + c.slice(k + q.length);
        li.addEventListener('mousedown', function (ev) { ev.preventDefault(); pick(c); });
        list.appendChild(li);
      });
      at = -1; list.hidden = false; inp.setAttribute('aria-expanded', 'true');
    }
    inp.addEventListener('input', render);
    inp.addEventListener('focus', render);
    inp.addEventListener('blur', function () {
      var exact = ILLER.filter(function (c) { return low(c) === low(inp.value); })[0];
      if (exact) inp.value = exact;
      close();
    });
    inp.addEventListener('keydown', function (ev) {
      if (list.hidden) return;
      if (ev.key === 'ArrowDown') { at = Math.min(at + 1, hits.length - 1); mark(); ev.preventDefault(); }
      else if (ev.key === 'ArrowUp') { at = Math.max(at - 1, 0); mark(); ev.preventDefault(); }
      else if (ev.key === 'Enter') { ev.preventDefault(); pick(hits[at < 0 ? 0 : at]); }
      else if (ev.key === 'Escape') close();
    });
  });

  /* Mobil menü */
  var burger = document.querySelector('.burger'), mnav = document.querySelector('.mnav');
  function setMenu(open) {
    if (!burger) return;
    burger.setAttribute('aria-expanded', open);
    mnav.classList.toggle('open', open);
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (burger) {
    burger.addEventListener('click', function () { setMenu(burger.getAttribute('aria-expanded') !== 'true'); });
    mnav.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && burger.getAttribute('aria-expanded') === 'true') { setMenu(false); burger.focus(); }
    });
  }

  /* WhatsApp bağlantıları: data-wa="mesaj" */
  document.querySelectorAll('[data-wa]').forEach(function (a) {
    a.href = waUrl(a.getAttribute('data-wa') || 'Merhaba, Ramazan umresi programları hakkında bilgi almak istiyorum.');
    a.target = '_blank'; a.rel = 'noopener';
  });

  /* Giriş ekranı: görseller ve sloganlar sırayla değişir. Süreyi noktalardaki dolum çizgisi belirler;
     yazının üstüne gelince durur, hareket azaltma tercihinde kendiliğinden değişmez. */
  var hero = document.querySelector('[data-hero]');
  if (hero) {
    var hs = hero.querySelectorAll('.hero__slide'), hb = hero.querySelectorAll('.hero__bg'), hd = hero.querySelectorAll('.hero__dots button'), hc = 0;
    var heroGo = function (i) {
      hc = (i + hs.length) % hs.length;
      [hs, hb, hd].forEach(function (list) { list.forEach(function (el, k) { el.classList.toggle('is-on', k === hc); }); });
      hs.forEach(function (el, k) { if (k === hc) el.removeAttribute('aria-hidden'); else el.setAttribute('aria-hidden', 'true'); });
      hd.forEach(function (el, k) { el.setAttribute('aria-current', k === hc ? 'true' : 'false'); });
    };
    hero.querySelectorAll('.hero__arrow').forEach(function (b) {
      b.addEventListener('click', function () { heroGo(hc + (+b.dataset.dir)); });
    });
    hd.forEach(function (b, k) {
      b.addEventListener('click', function () { heroGo(k); });
      b.querySelector('i').addEventListener('animationend', function () { if (k === hc) heroGo(hc + 1); });
    });
    var loadBgs = function () {
      /* İlk görselde tarayıcı .webp'yi seçtiyse diğerleri de .webp gelsin */
      var first = hero.querySelector('.hero__bg img'), webp = !!first && /\.webp$/.test(first.currentSrc || '');
      var u = function (src) { return 'url(' + (webp ? src.replace(/\.jpg$/, '.webp') : src) + ')'; };
      hb.forEach(function (b) {
        if (!b.dataset.bg) return;
        b.style.setProperty('--bg', u(b.dataset.bg));
        b.style.setProperty('--bgm', u(b.dataset.bgm));
      });
    };
    if (document.readyState === 'complete') loadBgs(); else window.addEventListener('load', loadBgs);
    var x0 = null;
    hero.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    hero.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) heroGo(hc + (dx < 0 ? 1 : -1));
    });
  }

  /* Yüzen WhatsApp / Ara: giriş ekranı geçilince belirir, ilk seferde etiketi kısa süre gösterir */
  var fabs = document.querySelector('.fabs');
  if (fabs) {
    /* Ana sayfada büyük görsel, program sayfalarında üst bölüm geçilince görünür */
    var topSec = document.querySelector('.hero, .phero'), teased = false;
    var showFabs = function (on) {
      fabs.classList.toggle('show', on);
      if (on && !teased) {
        teased = true; fabs.classList.add('tease');
        setTimeout(function () { fabs.classList.remove('tease'); }, 3500);
      }
    };
    if (topSec && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (en) { showFabs(en[0].intersectionRatio < 0.35); }, { threshold: [0, 0.35, 1] }).observe(topSec);
    } else { showFabs(true); }
  }

  /* Yorumlar: oklar */
  document.querySelectorAll('.rv__nav [data-dir]').forEach(function (b) {
    var strip = document.querySelector('.rv__strip');
    b.addEventListener('click', function () { strip.scrollBy({ left: (+b.dataset.dir) * strip.clientWidth * 0.8, behavior: 'smooth' }); });
  });

  /* Galeri: oklar + büyütme */
  document.querySelectorAll('.gal').forEach(function (g) {
    var strip = g.querySelector('.gal__strip');
    var items = Array.prototype.slice.call(g.querySelectorAll('.gal__item'));
    g.querySelectorAll('[data-dir]').forEach(function (b) {
      b.addEventListener('click', function () { strip.scrollBy({ left: (+b.dataset.dir) * strip.clientWidth * 0.8, behavior: 'smooth' }); });
    });
    var lb = document.createElement('div');
    lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-label', 'Fotoğraf görüntüleyici');
    lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<button type="button" class="lb__x" aria-label="Kapat">×</button><button type="button" class="lb__p" aria-label="Önceki fotoğraf">‹</button><img alt=""><div class="lb__cap"></div><button type="button" class="lb__n" aria-label="Sonraki fotoğraf">›</button>';
    document.body.appendChild(lb);
    var cur = 0, opener = null;
    function show(i) {
      cur = (i + items.length) % items.length;
      var im = items[cur].querySelector('img');
      lb.querySelector('img').src = im.currentSrc || im.src; lb.querySelector('img').alt = im.alt;
      var cap = lb.querySelector('.lb__cap');
      cap.innerHTML = '<b></b>'; cap.firstChild.textContent = (cur + 1) + ' / ' + items.length;
      cap.appendChild(document.createTextNode(im.getAttribute('data-cap') || im.alt));
      if (!lb.classList.contains('open')) {
        opener = document.activeElement;
        lb.classList.add('open'); document.body.style.overflow = 'hidden';
        lb.querySelector('.lb__x').focus();
      }
    }
    function close() {
      lb.classList.remove('open'); document.body.style.overflow = '';
      if (opener && opener.focus) opener.focus();
    }
    items.forEach(function (it, i) { it.addEventListener('click', function () { show(i); }); });
    lb.querySelector('.lb__x').onclick = close;
    lb.querySelector('.lb__p').onclick = function (e) { e.stopPropagation(); show(cur - 1); };
    lb.querySelector('.lb__n').onclick = function (e) { e.stopPropagation(); show(cur + 1); };
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1);
    });
  });

  /* Ön kayıt formları: bilgileri hazır WhatsApp mesajına çevirir */
  document.querySelectorAll('form[data-wa-form]').forEach(function (form) {
    var q = function (n) { return form.querySelector('[name="' + n + '"]'); };
    var want = new URLSearchParams(location.search).get('program');
    if (want && q('program')) {
      Array.prototype.forEach.call(q('program').options, function (o) { if (o.dataset.slug === want) q('program').value = o.value; });
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var msg = form.querySelector('.f-msg'), ok = form.querySelector('.f-ok');
      msg.textContent = '';
      form.querySelectorAll('.err').forEach(function (x) { x.classList.remove('err'); });
      var val = function (n) { var el = q(n); return el ? el.value.trim() : ''; };
      var bad = [];
      if (val('ad').length < 3) bad.push('ad');
      if (val('tel').replace(/\D/g, '').length < 10) bad.push('tel');
      if (q('program') && !val('program')) bad.push('program');
      if (bad.length) {
        bad.forEach(function (n) { q(n).closest('.f').classList.add('err'); });
        msg.textContent = q('program') ? 'Lütfen adınızı, telefonunuzu ve programı eksiksiz yazın.' : 'Lütfen adınızı ve telefonunuzu eksiksiz yazın.';
        q(bad[0]).focus(); return;
      }
      if (!q('onay').checked) { msg.textContent = 'Göndermeden önce onay kutusunu işaretleyin.'; return; }
      var program = val('program') || form.getAttribute('data-program');
      var lines = ['Merhaba, 2027 Ramazan umresi için ön kayıt bırakmak istiyorum.', '',
        'Ad Soyad: ' + val('ad'), 'Telefon: ' + val('tel')];
      if (val('sehir')) lines.push('Şehir: ' + val('sehir'));
      lines.push('Program: ' + program, 'Kişi sayısı: ' + val('kisi'), 'Oda: ' + val('oda'));
      if (val('not')) lines.push('Not: ' + val('not'));
      var url = waUrl(lines.join('\n'));
      ok.querySelector('a').href = url;
      ok.classList.add('show');
      window.open(url, '_blank', 'noopener');
      /* Aynı bilgiler arka planda e-postaya da gider; başarısız olursa WhatsApp akışı etkilenmez */
      try {
        fetch(MAIL, {
          method: 'POST', keepalive: true,
          headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
          body: JSON.stringify({
            _subject: 'Yeni ön kayıt: ' + val('ad') + ' · ' + program,
            _template: 'table', _captcha: 'false',
            'Ad Soyad': val('ad'), 'Telefon': val('tel'), 'Şehir': val('sehir') || '-',
            'Program': program, 'Kişi sayısı': val('kisi'), 'Oda': val('oda'), 'Not': val('not') || '-',
            'Sayfa': location.href
          })
        }).catch(function () {});
      } catch (err) {}
    });
  });
})();
