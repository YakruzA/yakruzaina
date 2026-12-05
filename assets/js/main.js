(() => {
  const I18N = window.YKI_I18N || {};
  const GALLERY = window.YKI_GALLERY || [];
  const html = document.documentElement;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  let lenis = null;
  const refresh = () => { if (window.ScrollTrigger) window.ScrollTrigger.refresh(); };

  /* ---------- storage (can be unavailable) ---------- */
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* ignore */ } }
  };

  /* ---------- split headings into words (accessible) ---------- */
  function split(el) {
    const text = el.textContent.trim();
    el.setAttribute('aria-label', text);
    el.innerHTML = '';
    const parts = html.lang === 'ja' ? [text] : text.split(/(\s+)/);
    parts.forEach(p => {
      if (/^\s+$/.test(p)) { el.appendChild(document.createTextNode(' ')); return; }
      const s = document.createElement('span');
      s.className = 'split-word';
      s.setAttribute('aria-hidden', 'true');
      s.textContent = p;
      el.appendChild(s);
    });
  }

  /* ---------- language ---------- */
  const params = new URLSearchParams(location.search);
  function pickLang() {
    const q = params.get('lang');
    if (q && I18N[q]) return q;
    const saved = store.get('yki-lang');
    if (saved && I18N[saved]) return saved;
    const n = (navigator.language || 'id').toLowerCase();
    if (n.startsWith('ja')) return 'ja';
    if (n.startsWith('id') || n.startsWith('ms')) return 'id';
    return 'en';
  }
  function setLang(lang, save) {
    const dict = I18N[lang];
    if (!dict) return;
    html.lang = lang;
    $$('[data-i18n]').forEach(el => {
      const v = dict[el.dataset.i18n];
      if (v == null) return;
      el.textContent = v;
      if (el.hasAttribute('data-split')) split(el);
    });
    $$('[data-i18n-label]').forEach(el => {
      const v = dict[el.dataset.i18nLabel];
      if (v) el.setAttribute('aria-label', v);
    });
    $$('.lang button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lang === lang)));
    if (save) store.set('yki-lang', lang);
    refresh();
  }
  $$('.lang button').forEach(b => b.addEventListener('click', () => setLang(b.dataset.lang, true)));
  setLang(pickLang(), false);

  /* ---------- thumbnail fallback (missing maxres / vertical thumbs) ---------- */
  $$('img[data-fallback]').forEach(img => {
    const swap = () => { if (img.dataset.fallback && img.src !== img.dataset.fallback) img.src = img.dataset.fallback; };
    img.addEventListener('error', swap, { once: true });
    if (img.complete && img.naturalWidth === 0) swap();
  });

  /* ---------- "show all" for the vlog grid ---------- */
  const expanded = new Set();
  const moreBtns = $$('[data-more]');

  /* ---------- filters: category and/or member, combined ---------- */
  // A panel holds one or more chip groups ([data-filter="cat"|"member"]) and filters
  // every .f-item inside its scope (an id, or a selector for several grids).
  const panels = $$('.filter-panel').map(panel => {
    const scope = panel.dataset.filterScope;
    const roots = scope.startsWith('.') ? $$(scope) : [document.getElementById(scope)].filter(Boolean);
    const groups = {};
    $$('[data-filter]', panel).forEach(g => { groups[g.dataset.filter] = 'all'; });
    return { panel, roots, groups };
  });

  function matches(item, groups) {
    if (groups.cat && groups.cat !== 'all' && item.dataset.cat !== groups.cat) return false;
    if (groups.member && groups.member !== 'all') {
      const ms = (item.dataset.members || '').split(' ');
      if (!ms.includes(groups.member)) return false;
    }
    return true;
  }

  function apply(p) {
    const filtering = Object.values(p.groups).some(v => v !== 'all');
    let shown = 0;
    p.roots.forEach(root => {
      let inRoot = 0;
      $$('.f-item', root).forEach(item => {
        const extraHidden = item.hasAttribute('data-extra') && !filtering && !expanded.has(root.id);
        const on = matches(item, p.groups) && !extraHidden;
        item.hidden = !on;
        if (on) { inRoot++; if (window.gsap) window.gsap.set(item, { y: 0, opacity: 1 }); }
        if (matches(item, p.groups)) shown++;
      });
      root.hidden = inRoot === 0 && root.classList.contains('friends-verts');
      const sec = root.closest('section');
      const empty = sec && $('.empty', sec);
      if (empty) {
        const anyVisible = $$('.f-item', sec).some(i => !i.hidden);
        empty.hidden = anyVisible || !$('.f-item', sec);
      }
    });
    moreBtns.forEach(b => { b.hidden = filtering || !$$('[data-extra]', document.getElementById(b.dataset.more)).length; });
    const count = $('.count-n', p.panel);
    if (count) count.textContent = shown;
    $$('[data-filter]', p.panel).forEach(g => {
      $$('.chip', g).forEach(c => {
        const on = c.dataset.value === p.groups[g.dataset.filter];
        c.classList.toggle('is-active', on);
        c.setAttribute('aria-pressed', String(on));
      });
    });
    refresh();
  }

  function syncUrl(p) {
    const u = new URL(location.href);
    Object.entries(p.groups).forEach(([k, v]) => { if (v === 'all') u.searchParams.delete(k); else u.searchParams.set(k, v); });
    history.replaceState(null, '', u.pathname + u.search + u.hash);
  }

  panels.forEach(p => {
    Object.keys(p.groups).forEach(k => {
      const v = params.get(k);
      if (v && $(`[data-filter="${k}"] .chip[data-value="${CSS.escape(v)}"]`, p.panel)) p.groups[k] = v;
    });
    $$('[data-filter]', p.panel).forEach(g => g.addEventListener('click', e => {
      const chip = e.target.closest('.chip');
      if (!chip) return;
      // Tapping the chip that is already chosen clears it back to "All".
      const key = g.dataset.filter;
      p.groups[key] = (chip.dataset.value === p.groups[key]) ? 'all' : chip.dataset.value;
      apply(p);
      syncUrl(p);
    }));
    apply(p);
  });

  moreBtns.forEach(btn => {
    const grid = document.getElementById(btn.dataset.more);
    if (!grid || !$$('[data-extra]', grid).length) return;
    const p = panels.find(x => x.roots.includes(grid));
    if (!p) {
      $$('[data-extra]', grid).forEach(c => { c.hidden = true; });
      btn.hidden = false;
    }
    btn.addEventListener('click', () => {
      const open = expanded.has(grid.id);
      if (open) expanded.delete(grid.id); else expanded.add(grid.id);
      if (p) apply(p); else $$('[data-extra]', grid).forEach(c => { c.hidden = open; });
      btn.setAttribute('aria-expanded', String(!open));
      const label = $('[data-i18n]', btn);
      label.dataset.i18n = open ? 'more' : 'less';
      label.textContent = I18N[html.lang][label.dataset.i18n];
      $('.count', btn).hidden = !open;
      refresh();
    });
  });

  /* ---------- dialogs (video player, lightbox) ---------- */
  let lastFocus = null;
  let openD = null;
  // The phone's Back button closes an open video/image instead of leaving the page:
  // opening a dialog adds one history step, Back removes it and we close the dialog.
  function openDialog(d) {
    lastFocus = document.activeElement;
    d.hidden = false;
    openD = d;
    document.body.style.overflow = 'hidden';
    if (lenis) lenis.stop();
    try { history.pushState({ ykiModal: true }, ''); } catch (_) {}
    const f = $('.m-close', d) || $('button', d);
    if (f) f.focus({ preventScroll: true });
  }
  function hideDialog(d) {
    if (d.hidden) return;
    d.hidden = true;
    openD = null;
    if (d.onHide) d.onHide();
    document.body.style.overflow = '';
    if (lenis) lenis.start();
    if (lastFocus) lastFocus.focus({ preventScroll: true });
  }
  function closeDialog(d) {
    if (history.state && history.state.ykiModal) history.back(); // popstate below hides it
    else hideDialog(d);
  }
  window.addEventListener('popstate', () => { if (openD) hideDialog(openD); });
  function trap(d, e) {
    if (e.key !== 'Tab') return;
    const items = $$('a[href], button:not([hidden]), iframe', d).filter(x => x.offsetParent !== null && x.style.visibility !== 'hidden');
    if (!items.length) return;
    const first = items[0], last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
  const setNav = (d, on) => $$('.m-prev, .m-next', d).forEach(x => { x.style.visibility = on ? '' : 'hidden'; });

  const player = $('#player');
  if (player) {
    const frame = $('.player-frame', player);
    let list = [], pos = 0;
    const load = src => {
      frame.innerHTML = '';
      const f = document.createElement('iframe');
      f.src = src;
      f.title = 'YouTube';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      frame.appendChild(f);
    };
    const play = i => {
      pos = (i + list.length) % list.length;
      const b = list[pos];
      load(`https://www.youtube.com/embed/${encodeURIComponent(b.dataset.yt)}?autoplay=1&rel=0&playsinline=1`);
      $('iframe', frame).title = b.dataset.title || 'YouTube';
      $('.player-box', player).classList.toggle('is-short', b.hasAttribute('data-short'));
    };
    player.onHide = () => { frame.innerHTML = ''; };
    document.addEventListener('click', e => {
      const b = e.target.closest('[data-yt]');
      if (!b || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      // previous/next stay within the same group (Shorts with Shorts, long videos with long videos)
      const short = b.hasAttribute('data-short');
      const scope = b.closest('section') || document;
      const seen = new Set();
      list = $$('[data-yt]', scope).filter(x => x.hasAttribute('data-short') === short && x.offsetParent !== null && !seen.has(x.dataset.yt) && seen.add(x.dataset.yt));
      if (!list.includes(b)) list = [b];
      setNav(player, list.length > 1);
      play(list.indexOf(b));
      openDialog(player);
    });
    $('.m-prev', player).addEventListener('click', () => play(pos - 1));
    $('.m-next', player).addEventListener('click', () => play(pos + 1));
    $$('[data-close]', player).forEach(x => x.addEventListener('click', () => closeDialog(player)));
    player.addEventListener('keydown', e => {
      if (e.key === 'Escape') closeDialog(player);
      trap(player, e);
    });

    /* ---------- Scene & Motion: "play all" opens the playlist in the player ---------- */
    $$('[data-playlist]').forEach(a => a.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      load(`https://www.youtube.com/embed/videoseries?list=${encodeURIComponent(a.dataset.playlist)}&autoplay=1&rel=0&playsinline=1`);
      $('.player-box', player).classList.remove('is-short');
      setNav(player, false); // the YouTube playlist player has its own next/previous
      openDialog(player);
    }));
  }

  /* ---------- gallery lightbox ---------- */
  const lb = $('#lightbox');
  if (lb) {
    const lbImg = $('.lightbox-img', lb);
    let lbIndex = 0;
    const visible = () => $$('#art-grid .art:not([hidden]) .art-link').map(a => Number(a.dataset.index));
    const show = i => {
      lbIndex = i;
      const g = GALLERY[i];
      lbImg.src = g.src;
      lbImg.alt = [g.title, g.members].filter(Boolean).join(' · ');
    };
    const step = dir => {
      const list = visible();
      const pos = list.indexOf(lbIndex);
      show(list[(pos + dir + list.length) % list.length]);
    };
    $$('.art-link').forEach(a => a.addEventListener('click', e => {
      e.preventDefault();
      show(Number(a.dataset.index));
      setNav(lb, visible().length > 1);
      openDialog(lb);
    }));
    $('.m-prev', lb).addEventListener('click', () => step(-1));
    $('.m-next', lb).addEventListener('click', () => step(1));
    $$('[data-close]', lb).forEach(x => x.addEventListener('click', () => closeDialog(lb)));
    // tapping the empty space around the picture closes it, like the dark background
    $('.lightbox-box', lb).addEventListener('click', e => { if (e.target === e.currentTarget) closeDialog(lb); });
    lb.addEventListener('keydown', e => {
      if (e.key === 'Escape') closeDialog(lb);
      if (e.key === 'ArrowLeft') step(-1);
      if (e.key === 'ArrowRight') step(1);
      trap(lb, e);
    });
  }

  /* ---------- ad tags (Google Ads, Meta Pixel): only after consent ---------- */
  const TRACK = window.YKI_TRACK || {};
  let tagsLoaded = false;
  function loadTags() {
    if (tagsLoaded) return;
    tagsLoaded = true;
    if (TRACK.google_ads) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag('js', new Date());
      window.gtag('config', TRACK.google_ads);
      const g = document.createElement('script');
      g.async = true;
      g.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(TRACK.google_ads)}`;
      document.head.appendChild(g);
    }
    if (TRACK.meta_pixel) {
      /* Meta Pixel base code */
      !function (f, b, e, v, n, t, s) {
        if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
        if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = [];
        t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
      }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
      window.fbq('init', TRACK.meta_pixel);
      window.fbq('track', 'PageView');
    }
  }
  const banner = $('#consent');
  const choice = store.get('yki-consent');
  if (!TRACK.consent_required || choice === 'granted') loadTags();
  else if (!choice && banner) banner.hidden = false;
  $$('[data-consent]').forEach(btn => btn.addEventListener('click', () => {
    store.set('yki-consent', btn.dataset.consent);
    if (banner) banner.hidden = true;
    if (btn.dataset.consent === 'granted') loadTags();
    else if (tagsLoaded) location.reload();
  }));
  $$('[data-consent-open]').forEach(b => b.addEventListener('click', () => { if (banner) banner.hidden = false; }));

  /* ---------- active section in the nav (same-page links only) ---------- */
  const navLinks = $$('.site-nav a[href^="#"], .seg-nav a[href^="#"]');
  if (navLinks.length) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        navLinks.forEach(a => a.setAttribute('aria-current', String(a.getAttribute('href') === '#' + en.target.id)));
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    $$('main section[id]').forEach(s => io.observe(s));
  }

  /* ---------- hero video: pause when off screen or reduced motion ---------- */
  const heroVideo = $('.hero-video');
  if (heroVideo) {
    if (reduce) { heroVideo.removeAttribute('autoplay'); heroVideo.pause(); }
    else {
      new IntersectionObserver(([en]) => {
        if (en.isIntersecting) { const pr = heroVideo.play(); if (pr && pr.catch) pr.catch(() => {}); }
        else heroVideo.pause();
      }).observe(heroVideo);
      document.addEventListener('visibilitychange', () => { if (document.hidden) heroVideo.pause(); });
    }
  }

  /* ---------- motion ---------- */
  if (reduce || !window.gsap) return;
  const gsap = window.gsap;
  if (window.ScrollTrigger) gsap.registerPlugin(window.ScrollTrigger);

  const headerOffset = () => $('.site-header').offsetHeight + ($('.watch-bar') ? $('.watch-bar').offsetHeight : 0) + 8;
  if (window.Lenis) {
    lenis = new window.Lenis({ lerp: 0.11, smoothWheel: true });
    lenis.on('scroll', () => window.ScrollTrigger && window.ScrollTrigger.update());
    gsap.ticker.add(time => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
    $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
      const id = a.getAttribute('href');
      const el = id === '#main' ? document.body : document.querySelector(id);
      if (!el) return;
      e.preventDefault();
      lenis.scrollTo(el, { offset: id === '#main' ? 0 : -headerOffset() });
      if (id !== '#main') history.replaceState(null, '', location.pathname + location.search + id);
    }));
    window.addEventListener('load', () => {
      refresh();
      if (location.hash && location.hash.length > 1) {
        const el = document.querySelector(location.hash);
        if (el) lenis.scrollTo(el, { offset: -headerOffset(), immediate: true });
      }
    });
  }

  // intro: hero on Home, page title elsewhere
  const tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
  if ($('.hero')) {
    tl.from('.hero .kicker', { y: 16, opacity: 0, duration: .6 })
      .from('.hero-logo img', { clipPath: 'inset(0 100% 0 0)', duration: 1.1, ease: 'power4.inOut' }, '-=.2')
      .from('.tagline > *', { y: 30, opacity: 0, duration: .8, stagger: .12 }, '-=.45')
      .from('.mission, .hero-actions', { y: 20, opacity: 0, duration: .7, stagger: .1 }, '-=.5');
  } else if ($('.page-hero')) {
    tl.from('.page-hero .kicker', { y: 16, opacity: 0, duration: .6 })
      .from('.page-title .split-word', { yPercent: 110, opacity: 0, duration: .9, stagger: .06 }, '-=.3')
      .from('.page-hero .section-desc, .page-hero .batik-rule', { y: 16, opacity: 0, duration: .7, stagger: .1 }, '-=.5');
  }
  tl.from('.site-header', { y: -20, opacity: 0, duration: .6 }, 0.1);

  if (!window.ScrollTrigger) return;

  $$('.section [data-split]').forEach(h => {
    gsap.from($$('.split-word', h), {
      yPercent: 110, opacity: 0, duration: .9, stagger: .06, ease: 'power3.out',
      scrollTrigger: { trigger: h, start: 'top 85%', once: true }
    });
  });
  $$('.section-head .kicker, .section .section-desc').forEach(el => {
    gsap.from(el, { y: 18, opacity: 0, duration: .7, ease: 'power2.out', scrollTrigger: { trigger: el, start: 'top 90%', once: true } });
  });

  gsap.set('[data-reveal]:not([hidden])', { y: 34, opacity: 0 });
  window.ScrollTrigger.batch('[data-reveal]', {
    start: 'top 94%',
    once: true,
    onEnter: batch => gsap.to(batch, { y: 0, opacity: 1, duration: .8, stagger: .06, ease: 'power3.out', overwrite: true })
  });
  if ($('.hero-video')) {
    gsap.to('.hero-video', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  }
})();
