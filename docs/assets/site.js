/* Foreman-Knowledge web guide: builds the frame around each page's <article id="doc">.
   The pages hold only their content; this file draws the top bar, the table of contents on
   the left, "On this page" on the right, the breadcrumbs and the previous / next links, so the
   navigation lives in one place. Order of NAV = reading order = previous / next. */
(function () {
  var NAV = [
    { vi: 'Giới thiệu', en: 'Introduction', items: [
      { href: 'index.html', vi: 'Tổng quan', en: 'Overview' },
      { href: 'get-started.html', vi: 'Bắt đầu', en: 'Get started' } ] },
    { vi: 'Hướng dẫn', en: 'Guides', items: [
      { href: 'run-dreaming.html', vi: 'Chạy Dreaming', en: 'Run Dreaming' },
      { href: 'add-a-rule.html', vi: 'Tự thêm một quy tắc', en: 'Add a rule by hand' } ] },
    { vi: 'Khái niệm', en: 'Concepts', items: [
      { href: 'principles.html', vi: 'Các nguyên tắc', en: 'The principles' },
      { href: 'how-it-works.html', vi: 'Dreaming hoạt động thế nào', en: 'How Dreaming works' } ] },
    { vi: 'Tham chiếu', en: 'Reference', items: [
      { href: 'entry-format.html', vi: 'Định dạng Knowledge Entry', en: 'Knowledge Entry format' },
      { href: 'delivery.html', vi: 'Knowledge đến Worker thế nào', en: 'How Knowledge reaches a Worker' },
      { href: 'confidence.html', vi: 'Độ tin cậy và chỉ số', en: 'Confidence and the metric' },
      { href: 'repository.html', vi: 'Repo này', en: 'The repository' } ] }
  ];
  var LANG_KEY = 'fk-lang', THEME_KEY = 'fk-theme';
  var root = document.documentElement;
  var doc = document.getElementById('doc');
  if (!doc) return;

  function bi(o) { return '<span data-lang="vi">' + o.vi + '</span><span data-lang="en">' + o.en + '</span>'; }
  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  var here = location.pathname.split('/').pop() || 'index.html';
  var flat = [], group = null;
  NAV.forEach(function (g) { g.items.forEach(function (it) { flat.push(it); if (it.href === here) group = g; }); });
  var at = flat.map(function (i) { return i.href; }).indexOf(here);
  if (at < 0) { at = 0; group = NAV[0]; }

  var ICON = {
    menu: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    sun: '<svg class="theme-light-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    moon: '<svg class="theme-dark-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>',
    gh: '<svg viewBox="0 0 16 16" width="18" height="18" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8a8 8 0 0 0 5.47 7.59c.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8 8 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>',
    left: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 18l-6-6 6-6"/></svg>',
    right: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18l6-6-6-6"/></svg>',
    logo: '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="1" y="1" width="22" height="22" rx="6" fill="#7B1FA2" fill-opacity=".14" stroke="#7B1FA2" stroke-opacity=".55"/><path d="M15.5 6.5a6 6 0 1 0 2 9 5 5 0 0 1-2-9z" fill="#7B1FA2"/></svg>',
    copy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>'
  };

  /* ---------- top bar ---------- */
  var top = document.createElement('header');
  top.className = 'topbar';
  top.innerHTML =
    '<div class="topbar-in">' +
      '<button class="iconbtn menu-btn" id="menu-btn" aria-label="Menu">' + ICON.menu + '</button>' +
      '<a class="brand" href="index.html">' + ICON.logo + '<span>Foreman-Knowledge</span><span class="sub">' + bi({ vi: 'Hướng dẫn', en: 'Guide' }) + '</span></a>' +
      '<div class="actions">' +
        '<select class="langsel" id="lang-select" aria-label="Ngôn ngữ / Language"><option value="vi">Tiếng Việt</option><option value="en">English</option></select>' +
        '<button class="iconbtn" id="theme-btn" aria-label="Light or dark theme">' + ICON.sun + ICON.moon + '</button>' +
        '<a class="ghlink" href="https://github.com/Phong-Kaster/Foreman-Knowledge" target="_blank" rel="noopener">' + ICON.gh + '<span class="txt">GitHub</span></a>' +
      '</div>' +
    '</div>';

  /* ---------- left: the whole table of contents ---------- */
  var side = document.createElement('aside');
  side.className = 'sidenav';
  side.id = 'sidenav';
  side.setAttribute('aria-label', 'Contents');
  side.innerHTML = NAV.map(function (g) {
    return '<div class="navgroup"><span class="navgroup-title">' + bi(g) + '</span><ul>' +
      g.items.map(function (it) {
        return '<li><a href="' + it.href + '"' + (it.href === flat[at].href ? ' aria-current="page"' : '') + '>' + bi(it) + '</a></li>';
      }).join('') + '</ul></div>';
  }).join('');

  /* ---------- middle: breadcrumbs, the article, previous / next ---------- */
  var main = document.createElement('main');
  main.className = 'main';
  var paper = document.createElement('div');
  paper.className = 'paper';
  var crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Foreman-Knowledge</a><span class="sep">›</span><span>' + bi(group) + '</span></nav>';
  paper.insertAdjacentHTML('beforeend', crumbs);
  doc.parentNode.insertBefore(main, doc);
  main.appendChild(paper);
  paper.appendChild(doc);

  var prev = flat[at - 1], next = flat[at + 1];
  var pager = '<nav class="pager" aria-label="Previous and next pages">' +
    (prev ? '<a class="prev" href="' + prev.href + '"><span class="dir">' + ICON.left + bi({ vi: 'Trước', en: 'Previous' }) + '</span><span class="ttl">' + bi(prev) + '</span></a>' : '') +
    (next ? '<a class="next" href="' + next.href + '"><span class="dir">' + bi({ vi: 'Tiếp theo', en: 'Next' }) + ICON.right + '</span><span class="ttl">' + bi(next) + '</span></a>' : '') +
    '</nav>';
  var foot = '<footer class="pagefoot">' +
    '<p data-lang="vi">Trang này trình bày lại <a href="https://github.com/Phong-Kaster/Foreman-Knowledge/blob/main/README.md" target="_blank" rel="noopener">README.md</a>, vẫn là nguồn sự thật. Mỗi khi README đổi, các trang này được cập nhật trong cùng commit.</p>' +
    '<p data-lang="en">These pages present <a href="https://github.com/Phong-Kaster/Foreman-Knowledge/blob/main/README.md" target="_blank" rel="noopener">README.md</a>, which stays the source of truth. Whenever the README changes, these pages change in the same commit.</p>' +
    '<p>' + bi({ vi: 'Cập nhật lần cuối 2026-12-02', en: 'Last updated 2026-12-02' }) + '</p></footer>';
  paper.insertAdjacentHTML('beforeend', pager + foot);

  /* ---------- right: on this page ---------- */
  var heads = Array.prototype.slice.call(doc.querySelectorAll('h2[id], h3[id]'));
  var toc = document.createElement('aside');
  toc.className = 'toc' + (heads.length ? '' : ' empty');
  toc.setAttribute('aria-label', 'On this page');
  toc.innerHTML = '<div class="toc-in"><p class="toc-title">' + bi({ vi: 'Trên trang này', en: 'On this page' }) + '</p><ul>' +
    heads.map(function (h) {
      return '<li class="' + (h.tagName === 'H3' ? 'l3' : 'l2') + '"><a href="#' + h.id + '">' + h.innerHTML + '</a></li>';
    }).join('') + '</ul></div>';

  var shell = document.createElement('div');
  shell.className = 'shell';
  main.parentNode.insertBefore(shell, main);
  shell.appendChild(side);
  shell.appendChild(main);
  shell.appendChild(toc);
  document.body.insertBefore(top, shell);
  var backdrop = document.createElement('div');
  backdrop.className = 'backdrop';
  document.body.appendChild(backdrop);

  /* ---------- language ---------- */
  var sel = document.getElementById('lang-select');
  function setLang(l) { root.setAttribute('data-ui-lang', l); root.setAttribute('lang', l); sel.value = l; store(LANG_KEY, l); }
  setLang(root.getAttribute('data-ui-lang') === 'en' ? 'en' : 'vi');
  sel.addEventListener('change', function () { setLang(sel.value); });

  /* ---------- theme ---------- */
  document.getElementById('theme-btn').addEventListener('click', function () {
    var t = root.getAttribute('data-theme');
    var dark = t ? t === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
    var nt = dark ? 'light' : 'dark';
    root.setAttribute('data-theme', nt);
    store(THEME_KEY, nt);
  });

  /* ---------- menu on narrow screens ---------- */
  function closeMenu() { side.classList.remove('open'); backdrop.classList.remove('open'); }
  document.getElementById('menu-btn').addEventListener('click', function () { side.classList.toggle('open'); backdrop.classList.toggle('open'); });
  backdrop.addEventListener('click', closeMenu);

  /* ---------- copy buttons ---------- */
  doc.querySelectorAll('.codewrap').forEach(function (w) {
    var b = w.querySelector('.copybtn');
    if (!b) { w.insertAdjacentHTML('beforeend', '<button class="copybtn" aria-label="Copy">' + ICON.copy + '</button>'); b = w.querySelector('.copybtn'); }
    b.addEventListener('click', function () {
      var text = w.querySelector('pre').textContent;
      var done = function () { b.setAttribute('data-copied', '1'); setTimeout(function () { b.removeAttribute('data-copied'); }, 1400); };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, done); else done();
    });
  });

  /* ---------- the current section in "On this page" ---------- */
  var links = Array.prototype.slice.call(toc.querySelectorAll('a'));
  var ticking = false;
  function spy() {
    ticking = false;
    var cur = 0;
    for (var i = 0; i < heads.length; i++) { if (heads[i].getBoundingClientRect().top < 140) cur = i; }
    if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 4) cur = heads.length - 1;
    links.forEach(function (a, i) { a.classList.toggle('active', i === cur); });
  }
  if (heads.length) {
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(spy); } }, { passive: true });
    spy();
  }

  /* the frame was built after the browser jumped to #anchor: jump again */
  if (location.hash) {
    var t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (t) t.scrollIntoView();
  }
})();
