/* Ramazan Umre Turları — ortak davranışlar */
(function () {
  var WA = '905404454443';
  function waUrl(text) { return 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text); }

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
  }

  /* WhatsApp bağlantıları: data-wa="mesaj" */
  document.querySelectorAll('[data-wa]').forEach(function (a) {
    a.href = waUrl(a.getAttribute('data-wa') || 'Merhaba, Ramazan Umresi programları hakkında bilgi almak istiyorum.');
    a.target = '_blank'; a.rel = 'noopener';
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
    lb.innerHTML = '<button class="lb__x" aria-label="Kapat">×</button><button class="lb__p" aria-label="Önceki">‹</button><img alt=""><div class="lb__cap"></div><button class="lb__n" aria-label="Sonraki">›</button>';
    document.body.appendChild(lb);
    var cur = 0;
    function show(i) {
      cur = (i + items.length) % items.length;
      var im = items[cur].querySelector('img');
      lb.querySelector('img').src = im.src; lb.querySelector('img').alt = im.alt;
      lb.querySelector('.lb__cap').innerHTML = '<b>' + (cur + 1) + ' / ' + items.length + '</b>' + im.alt;
      lb.classList.add('open'); document.body.style.overflow = 'hidden';
    }
    function close() { lb.classList.remove('open'); document.body.style.overflow = ''; }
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
        msg.textContent = 'Lütfen adınızı, telefonunuzu ve programı eksiksiz yazın.';
        q(bad[0]).focus(); return;
      }
      if (!q('onay').checked) { msg.textContent = 'Göndermeden önce onay kutusunu işaretleyin.'; return; }
      var program = val('program') || form.getAttribute('data-program');
      var lines = ['Merhaba, 2027 Ramazan Umresi için ön kayıt bırakmak istiyorum.', '',
        'Ad Soyad: ' + val('ad'), 'Telefon: ' + val('tel')];
      if (val('sehir')) lines.push('Şehir: ' + val('sehir'));
      lines.push('Program: ' + program, 'Kişi sayısı: ' + val('kisi'), 'Oda: ' + val('oda'));
      if (val('not')) lines.push('Not: ' + val('not'));
      var url = waUrl(lines.join('\n'));
      ok.querySelector('a').href = url;
      ok.classList.add('show');
      window.open(url, '_blank', 'noopener');
    });
  });
})();
