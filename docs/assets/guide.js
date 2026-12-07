/* The Foreman-Knowledge guide, ported from Foreman's docs/assets/guide.js: one script for every
   page. BOOK is the table of contents and the reading order; a page or a section added to README
   goes here too. */
(function(){
  'use strict';
  var BOOK = [
    {
      "file": "index.html",
      "vi": "Tổng quan",
      "en": "Overview",
      "sections": [
        [
          "eli5",
          "Giải thích cho trẻ lên năm",
          "Explain it like I'm five"
        ],
        [
          "grown-up",
          "Phiên bản kỹ thuật",
          "Now the grown-up version"
        ],
        [
          "what-is-an-entry",
          "Knowledge Entry là gì?",
          "What is a Knowledge Entry?"
        ],
        [
          "why-it-exists",
          "Vì sao cần nó",
          "Why it exists"
        ]
      ]
    },
    {
      "file": "get-started.html",
      "vi": "Bắt đầu",
      "en": "Get started",
      "sections": [
        [
          "before-you-start",
          "Trước khi bắt đầu",
          "Before you start"
        ],
        [
          "install",
          "Cài skill một lần",
          "Install the skill once"
        ],
        [
          "connect",
          "Kết nối với Foreman",
          "Connect it to Foreman"
        ]
      ]
    },
    {
      "file": "run-dreaming.html",
      "vi": "Chạy Dreaming",
      "en": "Run Dreaming",
      "sections": [
        [
          "dream",
          "Học từ một repo: /dream",
          "Learn from one repository: /dream"
        ],
        [
          "dream-org",
          "Chia sẻ cái chung: /dream org",
          "Share what is generic: /dream org"
        ],
        [
          "reviewing",
          "Review và merge",
          "Reviewing and merging"
        ],
        [
          "steering",
          "Định hướng Dreaming",
          "Steering Dreaming"
        ],
        [
          "will-not",
          "Những gì nó không làm",
          "What it will not do"
        ]
      ]
    },
    {
      "file": "add-a-rule.html",
      "vi": "Tự thêm một quy tắc",
      "en": "Add a rule by hand",
      "sections": [
        [
          "the-easy-way-ask-claude",
          "Cách dễ: nhờ Claude",
          "The easy way: ask Claude"
        ],
        [
          "by-hand-in-five-steps",
          "Tự làm bằng tay, năm bước",
          "By hand, in five steps"
        ]
      ]
    },
    {
      "file": "principles.html",
      "vi": "Các nguyên tắc phía sau",
      "en": "The principles behind it",
      "sections": [
        [
          "p-night",
          "Ca đêm đọc nhật ký",
          "The night shift that reads the diaries"
        ],
        [
          "p-split",
          "Script đếm, model phán đoán, chủ repo quyết định",
          "Scripts count, models judge, the owner decides"
        ],
        [
          "p-tiers",
          "Hai cuốn sổ: một cho mỗi nhà, một cho cả công ty",
          "Two notebooks: one per house, one for the whole company"
        ],
        [
          "p-checks",
          "Quy tắc có script kiểm mới là quy tắc",
          "A rule a script checks is a rule"
        ],
        [
          "p-forget",
          "Bị quên vì sai, không bao giờ vì im lặng",
          "Forgotten for being wrong, never for being quiet"
        ],
        [
          "words",
          "Đổi từ",
          "Word swaps"
        ]
      ]
    },
    {
      "file": "how-it-works.html",
      "vi": "Dreaming hoạt động thế nào",
      "en": "How Dreaming works",
      "sections": [
        [
          "cycle",
          "Toàn cảnh chu trình",
          "The cycle at a glance"
        ],
        [
          "repo-pass",
          "Một repository pass, từng bước",
          "A repository pass, step by step"
        ],
        [
          "org-pass",
          "Một organisation pass, từng bước",
          "An organisation pass, step by step"
        ],
        [
          "roles",
          "Các vai trò",
          "The roles"
        ],
        [
          "safety",
          "Các cam kết an toàn",
          "Safety guarantees"
        ]
      ]
    },
    {
      "file": "entry-format.html",
      "vi": "Định dạng Knowledge Entry",
      "en": "The Knowledge Entry format",
      "sections": [
        [
          "entry",
          "Định dạng Knowledge Entry",
          "The Knowledge Entry format"
        ],
        [
          "scopes",
          "Scope: quy tắc chỉ đúng ở một số app",
          "Scopes: rules that hold only in some apps"
        ]
      ]
    },
    {
      "file": "delivery.html",
      "vi": "Knowledge đến Worker như thế nào",
      "en": "How Knowledge reaches a Worker",
      "sections": [
        [
          "topics",
          "Chủ đề: quy tắc trong brief",
          "Topics: the rule in the Brief"
        ]
      ]
    },
    {
      "file": "confidence.html",
      "vi": "Độ tin cậy và tỉ lệ đúng lần đầu",
      "en": "Confidence and the first-attempt rate",
      "sections": [
        [
          "confidence",
          "Độ tin cậy và quên",
          "Confidence and forgetting"
        ],
        [
          "metric",
          "Chỉ số duy nhất: tỉ lệ đúng lần đầu",
          "The one metric: first-attempt rate"
        ]
      ]
    },
    {
      "file": "repository.html",
      "vi": "Repo này",
      "en": "The repository",
      "sections": [
        [
          "contents",
          "Trong repo có gì",
          "What's in this repo"
        ],
        [
          "deps",
          "Foreman-Knowledge phụ thuộc vào gì",
          "What Foreman-Knowledge depends on"
        ],
        [
          "working",
          "Làm việc trên repo này",
          "Working on this repository"
        ],
        [
          "status",
          "Trạng thái",
          "Status"
        ]
      ]
    }
  ];

  var root = document.documentElement;
  var here = location.pathname.split('/').pop() || 'index.html';
  if (here.indexOf('.html') < 0) here = 'index.html';
  var at = BOOK.findIndex(function(p){ return p.file === here; });
  if (at < 0) at = 0;

  /* A link written before the guide was split (index.html#how-iteration) still lands. */
  var wanted = decodeURIComponent(location.hash.slice(1));
  if (wanted && !document.getElementById(wanted)) {
    for (var i = 0; i < BOOK.length; i++) {
      var owns = BOOK[i].sections.some(function(s){ return s[0] === wanted; }) ||
                 BOOK[i].file.replace('.html', '') === wanted;
      if (owns && BOOK[i].file !== here) { location.replace(BOOK[i].file + '#' + wanted); return; }
    }
  }

  function L(vi, en){ return '<span data-lang="vi">' + vi + '</span><span data-lang="en">' + en + '</span>'; }
  var CHEVRON = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>';
  var LEFT = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3.5L5.5 8l4.5 4.5"/></svg>';
  var RIGHT = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3.5L10.5 8 6 12.5"/></svg>';

  /* ---------- left rail: the whole book ---------- */
  var nav = document.getElementById('booknav');
  /* Clicking a part's title opens or closes it, as on a platform doc; its first entry,
     "Overview", opens the page itself. A part with no sections is a plain link. Which parts
     are open is remembered while moving between pages. */
  var OPEN_KEY = 'foreman-knowledge-guide-open', opened = {};
  try { opened = JSON.parse(sessionStorage.getItem(OPEN_KEY) || '{}') || {}; } catch (e) { opened = {}; }
  nav.innerHTML = '<p class="book-title">' + L('Hướng dẫn Foreman-Knowledge', 'Foreman-Knowledge guide') + '</p>' + BOOK.map(function(p, i){
    var cur = i === at;
    if (!p.sections.length) {
      return '<div class="bk-page' + (cur ? ' current' : '') + '"><a class="bk-head" href="' + p.file + '"' +
        (cur ? ' aria-current="page"' : '') + '>' + L(p.vi, p.en) + '</a></div>';
    }
    var open = cur || opened[p.file] === true;
    var secs = '<li><a href="' + p.file + '" data-sec=""' + (cur ? ' aria-current="page"' : '') + '>' + L('Tổng quan', 'Overview') + '</a></li>' +
      p.sections.map(function(s){
        return '<li><a href="' + (cur ? '' : p.file) + '#' + s[0] + '" data-sec="' + s[0] + '">' + L(s[1], s[2]) + '</a></li>';
      }).join('');
    return '<div class="bk-page' + (cur ? ' current' : '') + (open ? ' open' : '') + '" data-file="' + p.file + '">' +
      '<button class="bk-head" type="button" aria-expanded="' + open + '"><span class="bk-label">' + L(p.vi, p.en) + '</span>' + CHEVRON + '</button>' +
      '<ul class="bk-secs">' + secs + '</ul></div>';
  }).join('');
  nav.addEventListener('click', function(e){
    var b = e.target.closest('button.bk-head');
    if (!b) return;
    var pg = b.closest('.bk-page');
    var open = pg.classList.toggle('open');
    b.setAttribute('aria-expanded', open);
    opened[pg.getAttribute('data-file')] = open;
    try { sessionStorage.setItem(OPEN_KEY, JSON.stringify(opened)); } catch (e2) {}
  });

  /* ---------- previous / next ---------- */
  var pager = document.getElementById('pager');
  function card(p, dir){
    var k = dir === 'prev' ? L('Trước', 'Previous') : L('Tiếp theo', 'Next');
    var t = dir === 'prev' ? LEFT + L(p.vi, p.en) : L(p.vi, p.en) + RIGHT;
    return '<a class="pg ' + dir + '" href="' + p.file + '"><span class="pg-k">' + k + '</span><span class="pg-t">' + t + '</span></a>';
  }
  pager.innerHTML = (at > 0 ? card(BOOK[at - 1], 'prev') : '') + (at < BOOK.length - 1 ? card(BOOK[at + 1], 'next') : '');

  /* ---------- right rail: this page's headings ---------- */
  var content = document.getElementById('content');
  var toc = document.getElementById('toc');
  var used = {};
  function slug(t){
    return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd')
      .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60) || 'h';
  }
  var heads = Array.prototype.slice.call(content.querySelectorAll('h2, h3')).filter(function(h){
    return !h.closest('.hero, figure, .pager');
  });
  var items = heads.map(function(h){
    var lang = h.getAttribute('data-lang');
    var box = h.parentElement.closest('[id]');
    var sel = 'h2' + (lang ? '[data-lang="' + lang + '"]' : '') + ', h3' + (lang ? '[data-lang="' + lang + '"]' : '');
    var id = h.id;
    if (!id && box && box !== content && box.querySelector(sel) === h) id = box.id;
    if (!id) {
      id = 'h-' + slug(h.textContent) + (lang === 'vi' ? '-vi' : '');
      while (used[id] || document.getElementById(id)) id += '-';
      h.id = id;
    }
    used[id] = true;
    return { h: h, id: id, lang: lang, lv: h.tagName === 'H2' ? 2 : 3 };
  });
  function esc(t){ return t.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
  if (items.length) {
    toc.innerHTML = '<p class="toc-h">' + L('Trên trang này', 'On this page') + '</p><ul>' + items.map(function(it){
      return '<li class="lv' + it.lv + '"' + (it.lang ? ' data-lang="' + it.lang + '"' : '') + '><a href="#' + it.id + '">' + esc(it.h.textContent.trim()) + '</a></li>';
    }).join('') + '</ul>';
  } else {
    toc.hidden = true;
  }
  var tocLinks = Array.prototype.slice.call(toc.querySelectorAll('a'));
  var secLinks = Array.prototype.slice.call(nav.querySelectorAll('.bk-page.current .bk-secs a'));
  var topLink = secLinks.length && secLinks[0].getAttribute('data-sec') === '' ? secLinks.shift() : null;

  /* ---------- which heading is being read ---------- */
  var LINE = 140;
  function spy(){
    var bottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4;
    var shown = items.filter(function(it){ return it.h.offsetParent !== null; });
    var cur = null;
    shown.forEach(function(it){ if (it.h.getBoundingClientRect().top <= LINE) cur = it; });
    if (bottom && shown.length) cur = shown[shown.length - 1];
    if (!cur && shown.length) cur = shown[0];
    tocLinks.forEach(function(a){ a.classList.toggle('active', !!cur && a.getAttribute('href') === '#' + cur.id); });
    var sec = null;
    secLinks.forEach(function(a){
      var el = document.getElementById(a.getAttribute('data-sec'));
      if (!el) return;
      var mark = Array.prototype.find.call(el.querySelectorAll('h2'), function(h){ return h.offsetParent !== null; });
      if ((mark || el).getBoundingClientRect().top <= LINE) sec = a;
    });
    if (bottom && secLinks.length) sec = secLinks[secLinks.length - 1];
    secLinks.forEach(function(a){ a.classList.toggle('active', a === sec); });
    if (topLink) topLink.classList.toggle('active', !sec);
  }
  var ticking = false;
  window.addEventListener('scroll', function(){
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function(){ ticking = false; spy(); });
  }, { passive: true });
  window.addEventListener('resize', spy);

  /* ---------- language: the head set it before the first paint ---------- */
  var sel = document.getElementById('lang-select'), KEY = 'foreman-knowledge-guide-lang';
  sel.value = root.getAttribute('data-ui-lang') === 'en' ? 'en' : 'vi';
  sel.addEventListener('change', function(){
    root.setAttribute('data-ui-lang', sel.value);
    root.setAttribute('lang', sel.value);
    try { localStorage.setItem(KEY, sel.value); } catch (e) {}
    spy();
  });

  /* ---------- phone: the left rail slides in from the menu button ---------- */
  var toggle = document.getElementById('menu-toggle'), sidebar = document.getElementById('sidebar'), backdrop = document.getElementById('backdrop');
  function close(){ sidebar.classList.remove('open'); backdrop.classList.remove('open'); }
  toggle.addEventListener('click', function(){ sidebar.classList.toggle('open'); backdrop.classList.toggle('open'); });
  backdrop.addEventListener('click', close);
  sidebar.addEventListener('click', function(e){ if (e.target.closest('a')) close(); });

  (function(){
    var buttons=document.querySelectorAll('[data-copy-target]');
    function copy(text, btn){
      var done=function(){ var svg=btn.innerHTML; btn.setAttribute('data-copied','1'); setTimeout(function(){btn.removeAttribute('data-copied')},1400) };
      if(navigator.clipboard){ navigator.clipboard.writeText(text).then(done, done) } else { done() }
    }
    buttons.forEach(function(b){
      b.addEventListener('click',function(){
        var target=document.getElementById(b.dataset.copyTarget);
        if(target) copy(target.textContent, b);
      });
    });
    var installBtn=document.getElementById('copy-install');
    if(installBtn){ installBtn.addEventListener('click',function(){ copy(document.getElementById('install-cmd').textContent, installBtn) }) }
  })();

  spy();
})();
