/* La Cuisine d'Ophély : l'interactivité du site. Le contenu est déjà dans le HTML ; ce fichier ne fait que l'animer. */
(function () {
  'use strict';
  var d = document, w = window;
  var reduce = !!(w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches);
  function $(s, r) { return (r || d).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); }
  function on(el, ev, fn, opt) { if (el) el.addEventListener(ev, fn, opt); }
  function goTo(el) { if (el) el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }
  function store(k, v) {
    try {
      if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null');
      localStorage.setItem(k, JSON.stringify(v));
    } catch (err) { return null; }
  }

  /* ---------- apparition des blocs au défilement ---------- */
  var rv = $$('.rv');
  if ('IntersectionObserver' in w && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* ---------- en-tête : transparent sur la grande photo de l'accueil ---------- */
  var head = $('#head'), hero = $('.hero'), heroSets = $('.hero-sets');
  if (head && hero) {
    var onHero = function () {
      var y = w.pageYOffset;
      head.classList.toggle('is-over', y < hero.offsetHeight - head.offsetHeight - 40);
      if (heroSets && !reduce && y < hero.offsetHeight) heroSets.style.transform = 'translateY(' + Math.round(y * 0.3) + 'px)';
    };
    on(w, 'scroll', onHero, { passive: true });
    on(w, 'resize', onHero);
    onHero();
  }

  /* ---------- bandeau bordeaux : les messages défilent ---------- */
  var msgs = $$('.ban-msg');
  if (msgs.length > 1) {
    var bi = 0, bt = 0, bPause = false;
    var showB = function (i) { msgs[bi].classList.remove('on'); bi = (i + msgs.length) % msgs.length; msgs[bi].classList.add('on'); };
    var autoB = function () { clearInterval(bt); if (!reduce) bt = setInterval(function () { if (!bPause && !d.hidden) showB(bi + 1); }, 6000); };
    on($('.ban-prev'), 'click', function () { showB(bi - 1); autoB(); });
    on($('.ban-next'), 'click', function () { showB(bi + 1); autoB(); });
    var ban = $('.banner');
    on(ban, 'mouseenter', function () { bPause = true; });
    on(ban, 'mouseleave', function () { bPause = false; });
    on(ban, 'focusin', function () { bPause = true; });
    on(ban, 'focusout', function () { bPause = false; });
    autoB();
  }

  /* ---------- menu ---------- */
  var menu = $('#menu'), veil = $('.menu-veil'), burger = $('.burger'), lastFocus = null;
  function setMenu(open) {
    if (!menu) return;
    menu.classList.toggle('open', open);
    veil.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    d.documentElement.style.overflow = open ? 'hidden' : '';
    if (open) { lastFocus = d.activeElement; setTimeout(function () { var b = $('.menu-top button', menu); if (b) b.focus(); }, 80); }
    else if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  on(burger, 'click', function () { setMenu(true); });
  $$('[data-menu-close]').forEach(function (b) { on(b, 'click', function () { setMenu(false); }); });
  if (menu) $$('a', menu).forEach(function (a) { on(a, 'click', function () { setMenu(false); }); });
  on(d, 'keydown', function (ev) {
    if (!menu || !menu.classList.contains('open')) return;
    if (ev.key === 'Escape') { setMenu(false); return; }
    if (ev.key === 'Tab') {
      var f = $$('a,button', menu), first = f[0], last = f[f.length - 1];
      if (ev.shiftKey && d.activeElement === first) { ev.preventDefault(); last.focus(); }
      else if (!ev.shiftKey && d.activeElement === last) { ev.preventDefault(); first.focus(); }
    }
  });

  /* ---------- accueil : les onglets des collections ---------- */
  var tabs = $$('.feat .tab');
  function selectTab(k) {
    tabs.forEach(function (t) {
      var sel = t.getAttribute('data-col') === k;
      t.setAttribute('aria-selected', sel ? 'true' : 'false');
      t.tabIndex = sel ? 0 : -1;
      var p = d.getElementById(t.getAttribute('aria-controls'));
      if (p) p.hidden = !sel;
    });
  }
  tabs.forEach(function (t, i) {
    on(t, 'click', function () { selectTab(t.getAttribute('data-col')); });
    on(t, 'keydown', function (ev) {
      var j = ev.key === 'ArrowRight' ? i + 1 : ev.key === 'ArrowLeft' ? i - 1 : null;
      if (j === null) return;
      j = (j + tabs.length) % tabs.length;
      tabs[j].focus();
      selectTab(tabs[j].getAttribute('data-col'));
    });
  });

  /* ---------- accueil : la grande photo change avec les collections ---------- */
  var sets = $$('.hero-set'), cols = $$('.hero-col');
  if (sets.length) {
    var order = cols.map(function (c) { return c.getAttribute('data-col'); });
    var cur = order[0], hovering = false;
    var showSet = function (k) {
      cur = k;
      sets.forEach(function (s) { s.classList.toggle('on', s.getAttribute('data-set') === k); });
      cols.forEach(function (c) { c.classList.toggle('on', c.getAttribute('data-col') === k); });
    };
    cols.forEach(function (c) {
      var k = c.getAttribute('data-col');
      on(c, 'mouseenter', function () { hovering = true; showSet(k); });
      on(c, 'focus', function () { showSet(k); });
      on(c, 'click', function (ev) {
        if (!tabs.length) return;
        ev.preventDefault();
        showSet(k); selectTab(k); goTo($('#a-la-une'));
      });
    });
    on($('.hero-in'), 'mouseleave', function () { hovering = false; });
    if (!reduce) setInterval(function () { if (!hovering && !d.hidden) showSet(order[(order.indexOf(cur) + 1) % order.length]); }, 5200);
  }

  /* ---------- accueil : un film, une recette ---------- */
  var rings = $$('.ring');
  rings.forEach(function (r) {
    on(r, 'click', function () {
      var k = r.getAttribute('data-film');
      rings.forEach(function (x) { x.setAttribute('aria-pressed', x === r ? 'true' : 'false'); });
      $$('.film-copy').forEach(function (x) { x.hidden = x.getAttribute('data-film') !== k; });
      $$('.film-img').forEach(function (x) { x.classList.toggle('on', x.getAttribute('data-film') === k); });
    });
  });

  /* ---------- index : recherche et filtres ---------- */
  var grid = $('#grid');
  if (grid) (function () {
    var norm = function (s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };
    var idx = $('#idx'), cards = $$('.card', grid), q = $('#q'), clr = $('#q-clear'), count = $('#count'),
      empty = $('#empty'), pills = $('#pills'), reset = $('#reset');
    var fcols = $$('.fcol'), ffams = $$('.ffam'), ctiles = $$('.coltile'), chips = $$('.sugg .chip');
    var colKeys = fcols.map(function (b) { return b.getAttribute('data-col'); });
    var famKeys = ffams.map(function (b) { return b.getAttribute('data-fam'); });
    var P = new URLSearchParams(location.search);
    var st = {
      c: colKeys.indexOf(P.get('c')) > 0 ? P.get('c') : '',
      f: (P.get('f') || '').split(',').filter(function (k) { return famKeys.indexOf(k) >= 0; }),
      q: P.get('q') || ''
    };
    q.value = st.q;
    var labelOf = function (list, attr, k) { var b = list.filter(function (x) { return x.getAttribute(attr) === k; })[0]; return b ? b.getAttribute('data-label') : k; };
    var match = function (cd, ign) {
      if (ign !== 'c' && st.c && cd.getAttribute('data-col') !== st.c) return false;
      if (ign !== 'f' && st.f.length && st.f.indexOf(cd.getAttribute('data-fam')) < 0) return false;
      var hay = cd.getAttribute('data-hay'), words = norm(st.q).split(/\s+/).filter(Boolean);
      for (var i = 0; i < words.length; i++) if (hay.indexOf(words[i]) < 0) return false;
      return true;
    };
    var pill = function (label, fn) {
      var b = d.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.setAttribute('aria-pressed', 'true');
      b.setAttribute('aria-label', 'Enlever le filtre ' + label);
      b.innerHTML = '<span></span><svg width="9" height="9" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 2l12 12M14 2L2 14" stroke="currentColor" stroke-width="1.8"/></svg>';
      b.firstChild.textContent = label;
      b.addEventListener('click', function () { fn(); render(); });
      pills.appendChild(b);
    };
    function render() {
      var n = 0;
      cards.forEach(function (cd) { var ok = match(cd); cd.hidden = !ok; if (ok) n++; });
      count.textContent = n + (n > 1 ? ' recettes' : ' recette');
      empty.hidden = n > 0; grid.hidden = n === 0;
      fcols.forEach(function (b) {
        var k = b.getAttribute('data-col');
        $('.n', b).textContent = cards.filter(function (cd) { return match(cd, 'c') && (!k || cd.getAttribute('data-col') === k); }).length;
        b.setAttribute('aria-pressed', k === st.c ? 'true' : 'false');
      });
      ffams.forEach(function (b) {
        var k = b.getAttribute('data-fam'), sel = st.f.indexOf(k) >= 0;
        var m = cards.filter(function (cd) { return match(cd, 'f') && cd.getAttribute('data-fam') === k; }).length;
        $('.n', b).textContent = m;
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
        b.classList.toggle('off', m === 0 && !sel);
      });
      ctiles.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-col') === st.c ? 'true' : 'false'); });
      idx.classList.toggle('has-col', !!st.c);
      chips.forEach(function (b) { b.setAttribute('aria-pressed', st.q && norm(st.q) === norm(b.getAttribute('data-sugg')) ? 'true' : 'false'); });
      clr.hidden = !st.q;
      reset.hidden = !(st.c || st.f.length || st.q);
      pills.innerHTML = '';
      if (st.c) pill(labelOf(fcols, 'data-col', st.c), function () { st.c = ''; });
      st.f.forEach(function (k) { pill(labelOf(ffams, 'data-fam', k), function () { st.f = st.f.filter(function (x) { return x !== k; }); }); });
      if (st.q) pill('« ' + st.q.trim() + ' »', function () { st.q = ''; q.value = ''; });
      var p = new URLSearchParams();
      if (st.c) p.set('c', st.c);
      if (st.f.length) p.set('f', st.f.join(','));
      if (st.q.trim()) p.set('q', st.q.trim());
      var s = p.toString();
      try { history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash); } catch (err) { /* fichier local */ }
    }
    var clearAll = function () { st = { c: '', f: [], q: '' }; q.value = ''; render(); };
    fcols.forEach(function (b) { on(b, 'click', function () { var k = b.getAttribute('data-col'); st.c = st.c === k ? '' : k; render(); }); });
    ctiles.forEach(function (b) { on(b, 'click', function () { var k = b.getAttribute('data-col'); st.c = st.c === k ? '' : k; render(); }); });
    ffams.forEach(function (b) {
      on(b, 'click', function () {
        var k = b.getAttribute('data-fam');
        st.f = st.f.indexOf(k) >= 0 ? st.f.filter(function (x) { return x !== k; }) : st.f.concat([k]);
        render();
      });
    });
    chips.forEach(function (b) {
      on(b, 'click', function () { var v = b.getAttribute('data-sugg'); st.q = norm(st.q) === norm(v) ? '' : v; q.value = st.q; render(); });
    });
    on(q, 'input', function () { st.q = q.value; render(); });
    on($('#recherche'), 'submit', function (ev) { ev.preventDefault(); q.blur(); goTo($('.results')); });
    on(clr, 'click', function () { st.q = ''; q.value = ''; render(); q.focus(); });
    on(reset, 'click', clearAll);
    on($('#reset2'), 'click', clearAll);
    var focusSearch = function () { if (location.hash === '#recherche') setTimeout(function () { q.focus(); }, 60); };
    on(w, 'hashchange', focusSearch);
    focusSearch();
    render();
  })();

  /* ---------- page recette ---------- */
  var rec = $('.recipe');
  if (rec) (function () {
    var KEY = 'recette:' + rec.getAttribute('data-slug'), BASE = +rec.getAttribute('data-base') || 16;
    var saved = store(KEY) || {};
    var D = [14, 16, 20].indexOf(saved.d) >= 0 ? saved.d : BASE, chk = saved.chk || {}, cur = 0;
    var save = function () { store(KEY, { d: D, chk: chk }); };
    var fmt = function (v) { var r = v < 10 ? Math.round(v * 2) / 2 : v < 100 ? Math.round(v) : Math.round(v / 5) * 5; return String(r).replace('.', ','); };
    var mq = w.matchMedia('(max-width:760px)');

    /* vue Ingrédients | Étapes, au téléphone */
    var vtabs = $$('.rtabs button');
    var setView = function (v, scroll) {
      rec.setAttribute('data-view', v);
      vtabs.forEach(function (b) { b.setAttribute('aria-selected', b.getAttribute('data-view') === v ? 'true' : 'false'); });
      if (scroll) goTo(mq.matches ? $('.rtabs') : d.getElementById(v === 'steps' ? 'etapes' : 'ingredients'));
    };
    vtabs.forEach(function (b) { on(b, 'click', function () { setView(b.getAttribute('data-view'), true); }); });
    $$('[data-go]').forEach(function (a) {
      on(a, 'click', function (ev) { ev.preventDefault(); setView(a.getAttribute('data-go'), true); });
    });
    setView('ing', false);

    /* moules */
    var molds = $$('.molds button'), note = $('#mold-note');
    var renderMold = function () {
      var f = (D * D) / (BASE * BASE);
      $$('.ing .q[data-q]').forEach(function (el) {
        var a = +el.getAttribute('data-q'), b = el.getAttribute('data-q2'), u = el.getAttribute('data-u');
        el.textContent = (b ? fmt(a * f) + ' à ' + fmt(+b * f) : fmt(a * f)) + (u ? ' ' + u : '');
      });
      $$('[data-mold-txt]').forEach(function (el) { el.textContent = D + ' cm'; });
      molds.forEach(function (b) { b.setAttribute('aria-checked', +b.getAttribute('data-d') === D ? 'true' : 'false'); });
      note.textContent = D === BASE ? 'Les quantités d\u2019Ophély, pour 3 moules de ' + BASE + ' cm.'
        : 'Quantités recalculées pour des moules de ' + D + ' cm, d\u2019après leur surface. La cuisson est donnée pour ' + BASE + ' cm\u00a0: surveille-la.';
    };
    molds.forEach(function (b) { on(b, 'click', function () { D = +b.getAttribute('data-d'); renderMold(); save(); }); });

    /* préparations et cases à cocher */
    var grps = $$('.grp'), ings = $$('.ing');
    var selectGroup = function (k, focus) {
      grps.forEach(function (g) {
        var sel = g.getAttribute('data-g') === k;
        g.setAttribute('aria-selected', sel ? 'true' : 'false'); g.tabIndex = sel ? 0 : -1;
        if (sel && focus) g.focus();
      });
      $$('.ing-list').forEach(function (l) { l.hidden = l.id !== 'g-' + k; if (!l.hidden) $('#g-name').textContent = l.getAttribute('data-name'); });
    };
    grps.forEach(function (g, i) {
      on(g, 'click', function () { selectGroup(g.getAttribute('data-g')); });
      on(g, 'keydown', function (ev) {
        var j = (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') ? i + 1 : (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') ? i - 1 : null;
        if (j === null) return;
        ev.preventDefault(); j = (j + grps.length) % grps.length; selectGroup(grps[j].getAttribute('data-g'), true);
      });
    });
    var renderChk = function () {
      var done = 0;
      ings.forEach(function (b) { var v = !!chk[b.getAttribute('data-k')]; b.setAttribute('aria-checked', v ? 'true' : 'false'); if (v) done++; });
      grps.forEach(function (g) {
        var k = g.getAttribute('data-g'), list = $$('#g-' + k + ' .ing'), m = list.filter(function (b) { return chk[b.getAttribute('data-k')]; }).length;
        $('.n', g).textContent = m ? m + ' / ' + list.length : list.length + ' ingr.';
      });
      $('#ready').textContent = done + ' sur ' + ings.length + ' ingrédients prêts';
    };
    ings.forEach(function (b) { on(b, 'click', function () { var k = b.getAttribute('data-k'); if (chk[k]) delete chk[k]; else chk[k] = 1; renderChk(); save(); }); });
    on($('#uncheck'), 'click', function () { chk = {}; renderChk(); save(); });

    /* étapes */
    var steps = $$('.step'), prev = $('#prev'), next = $('#next'), timerBox = $('#timer');
    var renderStep = function () {
      steps.forEach(function (s, i) {
        s.classList.toggle('on', i === cur); s.classList.toggle('done', i < cur);
        if (i === cur) s.setAttribute('aria-current', 'step'); else s.removeAttribute('aria-current');
      });
      $('#step-of').textContent = 'Étape ' + (cur + 1) + ' sur ' + steps.length;
      $('#step-name').textContent = $('.step-t', steps[cur]).firstChild.textContent;
      $('#bar').style.width = Math.round(((cur + 1) / steps.length) * 100) + '%';
      prev.disabled = cur === 0;
      next.textContent = cur === steps.length - 1 ? 'C\u2019est prêt' : 'Étape suivante';
      if (cur === 2 || tState) timerBox.removeAttribute('data-off'); else timerBox.setAttribute('data-off', '');
    };
    var setStep = function (i, scroll) {
      cur = Math.max(0, Math.min(steps.length - 1, i)); renderStep();
      if (scroll && mq.matches) goTo($('.rtabs'));
    };
    steps.forEach(function (s, i) {
      on(s, 'click', function () { setStep(i, false); });
      on(s, 'keydown', function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); setStep(i, false); } });
    });
    on(prev, 'click', function () { setStep(cur - 1, true); });
    on(next, 'click', function () { setStep(cur + 1, true); });

    /* minuteur : 25 min, le milieu de 22 à 28 min */
    var T = 25 * 60000, tEnd = 0, tState = '', tInt = 0, actx = null;
    var tT = $('#timer-t'), tB = $('#timer-b'), tN = $('#timer-note');
    var beep = function () {
      if (navigator.vibrate) navigator.vibrate([300, 150, 300, 150, 300]);
      if (!actx) return;
      try {
        [0, 0.4, 0.8].forEach(function (t) {
          var o = actx.createOscillator(), g = actx.createGain(), t0 = actx.currentTime + t;
          o.frequency.value = 880; o.connect(g); g.connect(actx.destination);
          g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.25, t0 + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.3);
          o.start(t0); o.stop(t0 + 0.32);
        });
      } catch (err) { /* pas de son */ }
    };
    var renderTimer = function () {
      var left = tState === 'run' ? Math.max(0, tEnd - Date.now()) : tState === 'done' ? 0 : T;
      if (tState === 'run' && left === 0) { tState = 'done'; clearInterval(tInt); beep(); }
      var mm = Math.floor(left / 60000), ss = Math.floor((left % 60000) / 1000);
      tT.textContent = (mm < 10 ? '0' : '') + mm + ':' + (ss < 10 ? '0' : '') + ss;
      tB.textContent = tState === 'run' ? 'Arrêter' : tState === 'done' ? 'Remettre' : 'Lancer';
      tN.textContent = tState === 'run' ? 'Cuisson en cours, 165\u00a0°C.' : tState === 'done' ? 'C\u2019est l\u2019heure\u00a0: vérifie la cuisson avec la pointe d\u2019un couteau.' : 'Réglé sur 25 min, le milieu de la fourchette 22 à 28 min.';
      d.title = (tState === 'run' ? tT.textContent + ' · ' : tState === 'done' ? 'C\u2019est cuit · ' : '') + baseTitle;
    };
    var baseTitle = d.title;
    on(tB, 'click', function () {
      if (tState === '') {
        try { if (!actx) { var A = w.AudioContext || w.webkitAudioContext; if (A) actx = new A(); } } catch (err) { actx = null; }
        tState = 'run'; tEnd = Date.now() + T; clearInterval(tInt); tInt = setInterval(renderTimer, 500);
        if (cur !== 2) setStep(2, false);
      } else { tState = ''; clearInterval(tInt); }
      renderTimer(); renderStep();
    });

    /* barre des sections, sur ordinateur */
    var sub = $('#subbar'), top = $('.r-top'), links = $$('#subbar nav a');
    var onSub = function () {
      if (!sub || mq.matches) return;
      var h = head ? head.offsetHeight : 0;
      sub.classList.toggle('show', top.getBoundingClientRect().bottom < h);
      var act = null;
      links.forEach(function (a) { var s = $(a.getAttribute('href')); if (s && s.getBoundingClientRect().top < h + 52 + 80) act = a; });
      links.forEach(function (a) { a.classList.toggle('on', a === act); });
    };
    on(w, 'scroll', onSub, { passive: true });
    on(w, 'resize', onSub);

    renderMold(); renderChk(); renderStep(); renderTimer(); onSub();
  })();
})();
