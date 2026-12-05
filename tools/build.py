"""Build the YakruzaIna website: index.html (Home), gallery.html, watch.html.

Edit data/content.json (videos, clips, gallery, Spotify, links, members) or
data/i18n.json (ID / EN / JA text), then run from the Site folder:

    python tools/build.py

The pages are fully static: every card is written into the HTML, so they work
without JavaScript (video cards are plain YouTube links, all images are in the
page). assets/js/main.js only adds motion, the language switch, filters, the
video player and the image viewer.
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "data/content.json").read_text(encoding="utf-8"))
T = json.loads((ROOT / "data/i18n.json").read_text(encoding="utf-8"))
ICONS = json.loads((ROOT / "data/icons.json").read_text(encoding="utf-8"))
DEFAULT = "id"
MEMBERS = C["members"]
KEYS = [m["key"] for m in MEMBERS]
COLORS = {m["key"]: m["color"] for m in MEMBERS}
NAMES = {m["key"]: m["name"] for m in MEMBERS}
GOLD = "#C79A55"
CATS = ["music", "daily", "character", "fantasy", "realistic", "archfashion", "cinematic", "label"]
SCENE_MOTION_PLAYLIST = "PLXkJETmCd8O4"

missing = [k for k in T["en"] if k not in T["id"] or k not in T["ja"]]
assert not missing, f"i18n keys missing in id/ja: {missing}"


# ---------- helpers ----------

def t(key):
    return escape(T[DEFAULT][key])


def tx(key, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}">{t(key)}</{tag}>'


def icon(name, size=20, label=None):
    i = ICONS[name]
    aria = f'role="img" aria-label="{escape(label)}"' if label else 'aria-hidden="true"'
    return (f'<svg class="icon" width="{size}" height="{size}" viewBox="0 0 {i["w"]} {i["h"]}" '
            f'{aria} focusable="false">{i["body"]}</svg>')


def kicker(num, en):
    return f'<p class="kicker"><span class="kicker-num">{num}</span> <span class="kicker-en">{en}</span></p>'


def head(num, en, key, hid, level=2):
    return (f'<header class="section-head">{kicker(num, en)}'
            f'<h{level} id="{hid}" class="section-title" data-split data-i18n="{key}.title">{t(key + ".title")}</h{level}>'
            f'<p class="section-desc" data-i18n="{key}.desc">{t(key + ".desc")}</p></header>')


def yt_thumb(vid, short=False):
    first = "oar2.jpg" if short else "maxresdefault.jpg"
    return (f'<img src="https://i.ytimg.com/vi/{vid}/{first}" '
            f'data-fallback="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" decoding="async">')


def yt_url(vid, short=False):
    return f"https://www.youtube.com/shorts/{vid}" if short else f"https://www.youtube.com/watch?v={vid}"


def members_of(item):
    if item.get("members"):
        return [k for k in item["members"] if k in COLORS]
    return [item["member"]] if item.get("member") in COLORS else []


def names(keys):
    if len(set(keys)) == len(KEYS):
        return "YakruzaIna"
    return ", ".join(NAMES[k] for k in keys)


def color_of(keys):
    return COLORS[keys[0]] if len(keys) == 1 else GOLD


def play_link(vid, title, short, inner):
    s = " data-short" if short else ""
    return (f'<a class="card-play" href="{yt_url(vid, short)}" data-yt="{vid}"{s} data-title="{escape(title)}" '
            f'target="_blank" rel="noopener" aria-label="{escape(title)}">{inner}</a>')


def video_card(v, ratio="16x9", meta_top="", extra="", size=26):
    """One video card. ratio: 16x9 | 9x16. Coming-soon entries have no id."""
    keys = members_of(v)
    col = color_of(keys)
    short = ratio == "9x16"
    title = f'<h3 class="card-title">{escape(v["title"])}</h3>'
    attrs = f'class="card card-{ratio} f-item{" is-soon" if v.get("soon") else ""}" data-members="{" ".join(keys)}" style="--c:{col}"{extra} data-reveal'
    if v.get("soon"):
        sprite = keys[0].lower() if keys else "ina"
        media = (f'<div class="card-media soon-media"><img src="assets/img/sprite-{sprite}.webp" alt="" loading="lazy">'
                 f'<span class="soon-label" data-i18n="soon">{t("soon")}</span></div>')
    else:
        media = play_link(v["id"], v["title"], short,
                          f'<span class="card-media">{yt_thumb(v["id"], short)}<span class="play">{icon("play-bold", size)}</span></span>')
    return f'''
      <article {attrs}>
        {media}
        <div class="card-meta">{meta_top}{title}</div>
      </article>'''


def member_chips(scope_label="filter.member"):
    btns = [f'<button type="button" class="chip is-active" data-value="all" aria-pressed="true"><span data-i18n="filter.all">{t("filter.all")}</span></button>']
    for m in MEMBERS:
        btns.append(f'<button type="button" class="chip" data-value="{m["key"]}" aria-pressed="false" style="--c:{m["color"]}">{escape(m["name"])}</button>')
    return (f'<div class="filter-row"><p class="filter-label" data-i18n="{scope_label}">{t(scope_label)}</p>'
            f'<div class="filters" role="group" aria-label="Member" data-filter="member">{"".join(btns)}</div></div>')


def empty_note():
    return f'<p class="empty" data-i18n="empty" hidden>{t("empty")}</p>'


# ---------- page frame ----------

NAV = [("index.html#members", "#members", "nav.members", "home"),
       ("watch.html", "watch.html", "nav.watch", "watch"),
       ("gallery.html", "gallery.html", "nav.gallery", "gallery"),
       ("index.html#music", "#music", "nav.music", "home"),
       ("index.html#about", "#about", "nav.about", "home")]


def nav(page):
    items = []
    for other, here, key, owner in NAV:
        href = here if page == "home" else other
        cur = ' aria-current="page"' if (owner == page and owner != "home") else ""
        items.append(f'<li><a class="chip" href="{href}"{cur} data-i18n="{key}">{t(key)}</a></li>')
    return "".join(items)


def frame(page, title_en, desc, body, extra_js=""):
    return f'''<!doctype html>
<html lang="id" class="no-js" data-page="{page}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_en}</title>
<meta name="description" content="{escape(desc)}">
<meta name="theme-color" content="#151314">
<meta property="og:type" content="website">
<meta property="og:title" content="{title_en}">
<meta property="og:description" content="Human-directed. AI-made. Backstage with friends.">
<meta property="og:image" content="https://yakruza.github.io/yakruzaina/assets/img/og.jpg">
<meta property="og:url" content="https://yakruza.github.io/yakruzaina/{'' if page == 'home' else page + '.html'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@YakruzaIna">
<link rel="icon" href="assets/img/icon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/img/icon-180.png">
<link rel="preload" href="assets/img/yakruzaina-logo-white.png" as="image">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/vendor/lenis.css">
<link rel="stylesheet" href="assets/css/style.css">
<script>document.documentElement.classList.replace('no-js','js');</script>
</head>
<body>
<a class="skip" href="#main" data-i18n="skip">{t("skip")}</a>

<header class="site-header">
  <a class="brand" href="index.html" aria-label="YakruzaIna · Home"><img src="assets/img/yakruzaina-logo-white.png" alt="YakruzaIna" width="1400" height="416"></a>
  <nav class="site-nav" aria-label="Main"><ul>{nav(page)}</ul></nav>
  <div class="lang" role="group" aria-label="Language">
    <button type="button" data-lang="id" aria-pressed="true">ID</button>
    <button type="button" data-lang="en" aria-pressed="false">EN</button>
    <button type="button" data-lang="ja" aria-pressed="false">JP</button>
  </div>
</header>

<main id="main">
{body}
</main>

<footer class="site-footer">
  <img src="assets/img/yakruzaina-logo-white.png" alt="YakruzaIna" class="footer-logo" width="1400" height="416" loading="lazy">
  <nav class="footer-nav" aria-label="Pages"><a class="slash" href="index.html" data-i18n="nav.home">{t("nav.home")}</a><a class="slash" href="watch.html" data-i18n="nav.watch">{t("nav.watch")}</a><a class="slash" href="gallery.html" data-i18n="nav.gallery">{t("nav.gallery")}</a></nav>
  <p data-i18n="footer.ai">{t("footer.ai")}</p>
  <p class="small">© 2026 YakruzaIna · Icons: Solar (CC BY 4.0), Simple Icons (CC0) · <button type="button" class="link-btn" data-consent-open data-i18n="consent.manage">{t("consent.manage")}</button></p>
  <a class="slash" href="#main"><span data-i18n="top">{t("top")}</span>{icon("arrow-up-linear", 16)}</a>
</footer>

<div class="player" id="player" role="dialog" aria-modal="true" aria-label="Video" hidden>
  <div class="player-backdrop" data-close></div>
  <div class="player-box">
    <div class="player-frame"></div>
    <div class="modal-bar">
      <button type="button" class="icon-btn m-prev" data-i18n-label="prev" aria-label="{t("prev")}">{icon("arrow-left-linear", 30)}</button>
      <button type="button" class="icon-btn m-close" data-close data-i18n-label="close" aria-label="{t("close")}">{icon("close-circle-linear", 34)}</button>
      <button type="button" class="icon-btn m-next" data-i18n-label="next" aria-label="{t("next")}">{icon("arrow-right-linear", 30)}</button>
    </div>
  </div>
</div>

<div class="consent" id="consent" role="region" aria-label="Cookies" hidden>
  <p data-i18n="consent.text">{t("consent.text")}</p>
  <div class="consent-actions"><button type="button" class="btn" data-consent="denied" data-i18n="consent.decline">{t("consent.decline")}</button><button type="button" class="btn btn-gold" data-consent="granted" data-i18n="consent.accept">{t("consent.accept")}</button></div>
</div>

<script>window.YKI_I18N={json.dumps(T, ensure_ascii=False)};window.YKI_TRACK={json.dumps(C.get("tracking", {}))};{extra_js}</script>
<script src="assets/vendor/gsap.min.js" defer></script>
<script src="assets/vendor/ScrollTrigger.min.js" defer></script>
<script src="assets/vendor/lenis.min.js" defer></script>
<script src="assets/js/main.js" defer></script>
</body>
</html>
'''


def page_hero(num, en, key):
    return f'''
  <section class="page-hero" aria-labelledby="page-h">
    <div class="page-hero-inner">
      {kicker(num, en)}
      <h1 id="page-h" class="page-title" data-split data-i18n="{key}.title">{t(key + ".title")}</h1>
      <p class="section-desc" data-i18n="{key}.desc">{t(key + ".desc")}</p>
    </div>
    <div class="batik-rule" aria-hidden="true"></div>
  </section>'''


# ---------- HOME ----------

def home_members():
    has_mv = {k for v in C["mv"] for k in members_of(v)}
    has_art = {k for g in C["gallery"] for k in g.get("members", [])}
    cards = []
    for m in MEMBERS:
        k = m["key"]
        title = (f'<img class="member-logo" src="assets/img/{m["logo"]}" alt="{escape(m["name"])}" loading="lazy">'
                 if m.get("logo") else f'<span class="member-name-text">{escape(m["name"])}</span>')
        pic = m.get("portrait_thumb") or m.get("portrait") or f"assets/img/sprite-{k.lower()}.webp"
        cls = "member-portrait" if m.get("portrait") else "member-sprite"
        links = []
        if k in has_mv:
            anchor = "mv" if any(v["type"] != "Lyric Video" and k in members_of(v) for v in C["mv"]) else "lyric"
            links.append(f'<a class="slash" href="watch.html?member={k}#{anchor}"><span data-i18n="members.songs">{t("members.songs")}</span>{icon("arrow-right-linear", 16)}</a>')
        if k in has_art:
            links.append(f'<a class="slash" href="gallery.html?member={k}"><span data-i18n="members.art">{t("members.art")}</span>{icon("arrow-right-linear", 16)}</a>')
        cards.append(f'''
      <article class="member{' member-lead' if k == 'Ina' else ''}" style="--c:{m["color"]}" data-reveal>
        <div class="member-stage"><img class="{cls}" src="{pic}" alt="{escape(m["name"])}" width="720" height="720" loading="lazy" decoding="async"></div>
        <div class="member-body">
          <h3 class="member-title">{title}</h3>
          <p class="member-role" data-i18n="role.{k}">{t("role." + k)}</p>
          <p class="member-bio" data-i18n="bio.{k}">{t("bio." + k)}</p>
          <p class="member-links">{"".join(links)}</p>
        </div>
      </article>''')
    return f'''
  <section id="members" class="section" aria-labelledby="members-h">
    {head("01", "MEMBERS", "members", "members-h")}
    <figure class="intro-video" data-reveal>
      <video controls preload="none" playsinline poster="assets/video/intro-poster.jpg">
        <source src="assets/video/intro-90s.mp4" type="video/mp4">
      </video>
      <figcaption data-i18n="members.intro">{t("members.intro")}</figcaption>
    </figure>
    <div class="member-grid">{"".join(cards)}
    </div>
  </section>'''


def home_latest():
    longform = [v for v in C["mv"] + C["vs"] if v.get("id") and not v.get("soon") and v.get("latest", True)]
    longform.sort(key=lambda v: v.get("date") or "", reverse=True)

    def feature(v, size):
        keys = members_of(v)
        col = color_of(keys)
        kind = v.get("type") or "Visual Story"
        badge = (f'<span class="badge" data-i18n="type.{kind}">{t("type." + kind)}</span>' if "type." + kind in T[DEFAULT]
                 else f'<span class="badge" data-i18n="nav.vs">{t("nav.vs")}</span>')
        return f'''
        <article class="card card-16x9 card-feature" style="--c:{col}" data-reveal>
          {play_link(v["id"], v["title"], False, f'<span class="card-media">{yt_thumb(v["id"])}<span class="play">{icon("play-bold", size)}</span></span>')}
          <div class="card-meta">{badge}<span class="card-member">{escape(names(keys))}</span><h3 class="card-title card-title-lg">{escape(v["title"])}</h3></div>
        </article>'''

    feats = "".join(feature(v, 30) for v in longform[:2])
    shorts = [v for v in C["vlog"] if not v.get("soon")][:6]
    sc = "".join(video_card(v, "9x16", f'<span class="ep">#{v["ep"]:02d}</span>', size=22) for v in shorts)
    return f'''
  <section id="latest" class="section" aria-labelledby="latest-h">
    {head("02", "LATEST", "latest", "latest-h")}
    <div class="latest-grid">
      <div class="latest-long">
        <p class="filter-label" data-i18n="latest.long">{t("latest.long")}</p>{feats}
      </div>
      <div class="latest-shorts">
        <p class="filter-label" data-i18n="latest.vlog">{t("latest.vlog")}</p>
        <div class="grid grid-9x16 grid-3">{sc}
        </div>
      </div>
    </div>
    <p class="cta-row"><a class="btn btn-gold" href="watch.html">{icon("play-bold", 18)}<span data-i18n="cta.watch">{t("cta.watch")}</span></a></p>
  </section>'''


def home_gallery():
    tiles = []
    for c in CATS:
        items = [g for g in C["gallery"] if g["cat"] == c]
        if not items:
            continue
        pick = next((g for g in items if g.get("cover")), items[0])
        tiles.append(f'''
      <a class="cat-tile" href="gallery.html?cat={c}" data-reveal>
        <img src="assets/img/gallery/{pick["src"]}-thumb.webp" alt="" loading="lazy" decoding="async">
        <span class="cat-tile-label"><span data-i18n="cat.{c}">{t("cat." + c)}</span><span class="cat-tile-n">{len(items)}</span></span>
      </a>''')
    return f'''
  <section id="gallery-preview" class="section" aria-labelledby="gal-h">
    {head("03", "GALLERY", "galprev", "gal-h")}
    <div class="cat-tiles">{"".join(tiles)}
    </div>
    <p class="cta-row"><a class="btn btn-gold" href="gallery.html">{icon("arrow-right-linear", 18)}<span data-i18n="cta.gallery">{t("cta.gallery")}</span></a></p>
  </section>'''


def home_music():
    rel = C["spotify"]
    fr = lambda r, h: (f'<iframe title="Spotify: {escape(r["title"])}" src="{r["embed"]}?utm_source=generator&amp;theme=0" '
                       f'height="{h}" loading="lazy" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"></iframe>')
    albums = "".join(fr(r, 352) for r in rel if r["type"] == "album")
    singles = "".join(fr(r, 152) for r in rel if r["type"] != "album")
    follow = C.get("spotify_artist")
    follow_btn = (f'<p class="cta-row"><a class="btn btn-gold" href="{follow}" target="_blank" rel="noopener">{icon("si-spotify", 18)}'
                  f'<span data-i18n="music.follow">{t("music.follow")}</span></a></p>') if follow else ""
    return f'''
  <section id="music" class="section" aria-labelledby="music-h">
    {head("04", "MUSIC", "music", "music-h")}
    <div class="release-grid" data-reveal>{albums}</div>
    <div class="release-singles" data-reveal>{singles}</div>
    {follow_btn}
  </section>'''


def home_about():
    links = "".join(f'<li><a class="link-pill" href="{l["url"]}" rel="noopener" target="_blank">{icon(l["icon"], 18)}<span>{escape(l["name"])}</span></a></li>' for l in C["links"])
    return f'''
  <section id="about" class="section about" aria-labelledby="about-h">
    {kicker("05", "ABOUT")}
    <div class="about-grid">
      <div class="about-text">
        <h2 id="about-h" class="section-title" data-split data-i18n="about.title">{t("about.title")}</h2>
        <p class="lead" data-i18n="about.p1">{t("about.p1")}</p>
        <p data-i18n="about.p2">{t("about.p2")}</p>
        <p data-i18n="about.p3">{t("about.p3")}</p>
        <div class="batik-rule" aria-hidden="true"></div>
        <p class="contact"><a class="btn btn-gold" href="https://x.com/YakruzaIna" rel="noopener" target="_blank">{icon("si-x", 18)}<span data-i18n="about.contact">{t("about.contact")}</span></a></p>
        <h3 class="links-h" data-i18n="about.links">{t("about.links")}</h3>
        <ul class="links">{links}</ul>
      </div>
      <div class="about-art" data-reveal><img src="assets/img/sprite-ina.webp" alt="Anego Ina" loading="lazy"></div>
    </div>
  </section>'''


def home():
    latest = next(v for v in C["mv"] if not v.get("soon"))
    hero = f'''
  <section id="top" class="hero" aria-label="YakruzaIna">
    <video class="hero-video" autoplay muted loop playsinline preload="auto" poster="assets/video/hero-poster.jpg" aria-hidden="true">
      <source src="assets/video/hero-loop.mp4" type="video/mp4">
    </video>
    <div class="hero-shade" aria-hidden="true"></div>
    <div class="hero-inner">
      <p class="kicker"><span class="kicker-num">00</span> <span data-i18n="hero.kicker">{t("hero.kicker")}</span></p>
      <h1 class="hero-logo"><img src="assets/img/yakruzaina-logo-white.png" alt="YakruzaIna" width="1400" height="416"></h1>
      <p class="tagline"><span data-i18n="hero.t1">{t("hero.t1")}</span> <span data-i18n="hero.t2">{t("hero.t2")}</span> <em data-i18n="hero.t3">{t("hero.t3")}</em></p>
      <p class="mission" data-i18n="hero.mission">{t("hero.mission")}</p>
      <div class="hero-actions">
        <a class="btn btn-gold" href="{yt_url(latest["id"])}" data-yt="{latest["id"]}" data-title="{escape(latest["title"])}" target="_blank" rel="noopener">{icon("play-bold", 18)}<span data-i18n="hero.cta">{t("hero.cta")}</span></a>
        <a class="btn" href="#members"><span data-i18n="hero.meet">{t("hero.meet")}</span>{icon("arrow-down-linear", 18)}</a>
      </div>
    </div>
    <a class="scroll-cue" href="#members"><span data-i18n="hero.scroll">{t("hero.scroll")}</span>{icon("arrow-down-linear", 18)}</a>
  </section>
  <div class="batik-rule wide" aria-hidden="true"></div>'''
    body = hero + home_members() + home_latest() + home_gallery() + home_music() + home_about()
    return frame("home", "YakruzaIna · AI anime music label",
                 "Human-directed. AI-made. Backstage with friends. YakruzaIna is a human-directed AI anime music label: six multilingual solo artists, backstage chaos and original music.",
                 body)


# ---------- GALLERY ----------

def gallery():
    counts = {c: sum(1 for g in C["gallery"] if g["cat"] == c) for c in CATS}
    cat_btns = [f'<button type="button" class="chip is-active" data-value="all" aria-pressed="true"><span data-i18n="filter.all">{t("filter.all")}</span> <span class="n">{len(C["gallery"])}</span></button>']
    cat_btns += [f'<button type="button" class="chip" data-value="{c}" aria-pressed="false"><span data-i18n="cat.{c}">{t("cat." + c)}</span> <span class="n">{counts[c]}</span></button>'
                 for c in CATS if counts[c]]
    items = []
    for i, g in enumerate(C["gallery"]):
        keys = [k for k in g.get("members", []) if k in COLORS]
        items.append(f'''
      <figure class="art f-item" data-cat="{g["cat"]}" data-members="{" ".join(keys)}">
        <a href="assets/img/gallery/{g["src"]}.webp" class="art-link" data-index="{i}">
          <img src="assets/img/gallery/{g["src"]}-thumb.webp" alt="{escape(g.get("title", ""))}" width="{g["w"]}" height="{g["h"]}" loading="lazy" decoding="async">
        </a>
        <figcaption data-i18n="cat.{g["cat"]}">{t("cat." + g["cat"])}</figcaption>
      </figure>''')
    data = [{"src": f'assets/img/gallery/{g["src"]}.webp', "title": g.get("title", ""),
             "cat": g["cat"], "members": names([k for k in g.get("members", []) if k in COLORS])} for g in C["gallery"]]
    body = page_hero("01", "GALLERY", "gallery") + f'''
  <section class="section section-tight" aria-label="Gallery">
    <div class="filter-panel" data-filter-scope="art-grid">
      <div class="filter-row"><p class="filter-label" data-i18n="filter.category">{t("filter.category")}</p>
        <div class="filters" role="group" aria-label="Category" data-filter="cat">{"".join(cat_btns)}</div></div>
      {member_chips()}
      <p class="result-count" aria-live="polite"><span class="count-n">{len(C["gallery"])}</span> <span data-i18n="gallery.images">{t("gallery.images")}</span></p>
    </div>
    <div class="masonry" id="art-grid">{"".join(items)}
    </div>
    {empty_note()}
  </section>

<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="Gallery" hidden>
  <div class="player-backdrop" data-close></div>
  <div class="lightbox-box">
    <img class="lightbox-img" alt="">
    <div class="modal-bar">
      <button type="button" class="icon-btn m-prev" data-i18n-label="prev" aria-label="{t("prev")}">{icon("arrow-left-linear", 30)}</button>
      <button type="button" class="icon-btn m-close" data-close data-i18n-label="close" aria-label="{t("close")}">{icon("close-circle-linear", 34)}</button>
      <button type="button" class="icon-btn m-next" data-i18n-label="next" aria-label="{t("next")}">{icon("arrow-right-linear", 30)}</button>
    </div>
  </div>
</div>'''
    return frame("gallery", "Gallery · YakruzaIna",
                 "YakruzaIna gallery: music art, daily life, character art, fantasy, realistic, arch x fashion, cinematic stills and label art.",
                 body, "window.YKI_GALLERY=" + json.dumps(data, ensure_ascii=False) + ";")


# ---------- WATCH ----------

SEGMENTS = [("mv", "nav.mvs"), ("lyric", "nav.lyric"), ("vlog", "nav.vlog"), ("vs", "nav.vs"),
            ("clips", "nav.clips"), ("friends", "nav.friends")]


def watch_section(sid, num, en, key, inner, extra=""):
    return f'''
  <section id="{sid}" class="section watch-sec" aria-labelledby="{sid}-h">
    {head(num, en, key, sid + "-h")}
    {inner}
    {empty_note()}{extra}
  </section>'''


def watch():
    seg = "".join(f'<li><a class="chip chip-ghost" href="#{s}" data-i18n="{k}">{t(k)}</a></li>' for s, k in SEGMENTS)

    def mv_meta(v):
        return (f'<span class="badge" data-i18n="type.{v["type"]}">{t("type." + v["type"])}</span>'
                f'<span class="card-member">{escape(names(members_of(v)))}</span>')

    mvs = [v for v in C["mv"] if v["type"] != "Lyric Video"]
    mvs = [v for v in mvs if v.get("order") != "last"] + [v for v in mvs if v.get("order") == "last"]
    lyr = [v for v in C["mv"] if v["type"] == "Lyric Video"]
    mv_html = f'<div class="grid grid-16x9 f-scope" id="mv-grid">{"".join(video_card(v, meta_top=mv_meta(v)) for v in mvs)}\n    </div>'
    ly_html = f'<div class="grid grid-16x9 f-scope" id="lyric-grid">{"".join(video_card(v, meta_top=mv_meta(v)) for v in lyr)}\n    </div>'

    vl = []
    for i, v in enumerate(C["vlog"]):
        extra = " data-extra" if i >= 12 else ""
        vl.append(video_card(v, "9x16", f'<span class="ep">#{v["ep"]:02d}</span>', extra, 22))
    more = len(C["vlog"]) - 12
    vlog_html = (f'<div class="grid grid-9x16 f-scope" id="vlog-grid">{"".join(vl)}\n    </div>'
                 f'<div class="more-row"><button type="button" class="btn" data-more="vlog-grid" aria-expanded="false" hidden>'
                 f'<span data-i18n="more">{t("more")}</span> <span class="count">({more})</span></button></div>')

    vs_html = (f'<div class="grid grid-vs f-scope" id="vs-grid">'
               f'{"".join(video_card(v, meta_top=f"<span class=card-member>{escape(names(members_of(v)))}</span>", size=30) for v in C["vs"])}\n    </div>')

    sm = [c for c in C["clips"] if c["style"] in ("Motion", "Scene")]
    n_motion = sum(1 for c in sm if c["style"] == "Motion")
    n_scene = len(sm) - n_motion
    def clip_card(c):
        ratio = "9x16" if c["ratio"] in ("9x16", "1x1") else "16x9"
        v = {"id": c["id"], "title": c["title"], "members": c.get("members", [])}
        meta = f'<span class="card-member">{escape(names(v["members"]))}</span>'
        if c.get("friends"):
            meta += f'<p class="credits"><span data-i18n="friends.with">{t("friends.with")}</span> {", ".join(escape(f) for f in c["friends"])}</p>'
        card = video_card(v, ratio, "", "", 22 if ratio == "9x16" else 26)
        return card.replace('</h3>', f'</h3>{meta}', 1)

    scenes = [c for c in sm if c["style"] == "Scene"]
    motions = [c for c in sm if c["style"] == "Motion"]
    clips_html = f'''<div class="playlist-bar" data-reveal>
      <a class="btn btn-gold" href="https://www.youtube.com/playlist?list={SCENE_MOTION_PLAYLIST}" data-playlist="{SCENE_MOTION_PLAYLIST}" target="_blank" rel="noopener">{icon("play-bold", 18)}<span data-i18n="clips.playall">{t("clips.playall")}</span></a>
      <p class="playlist-count"><strong>{len(sm)}</strong> <span data-i18n="clips.count">{t("clips.count")}</span> · {n_motion} Motion · {n_scene} Scene</p>
    </div>
    <div class="grid grid-16x9 f-scope" id="clips-scenes">{"".join(clip_card(c) for c in scenes)}
    </div>
    <div class="grid grid-9x16 f-scope friends-verts" id="clips-motion">{"".join(clip_card(c) for c in motions)}
    </div>'''

    fr = [c for c in C["clips"] if c["style"] == "Friends Video"]

    def friend_card(c):
        keys = c.get("members", [])
        who = escape(names(keys))
        withs = ", ".join(escape(f) for f in c.get("friends", []))
        meta = (f'<span class="card-member">{who}</span>' if who else "") + \
               (f'<p class="credits"><span data-i18n="friends.with">{t("friends.with")}</span> {withs}</p>' if withs else "")
        ratio = "9x16" if c["ratio"] in ("9x16", "1x1") else "16x9"
        v = {"id": c["id"], "title": c["title"], "members": keys}
        card = video_card(v, ratio, "", "", 22 if ratio == "9x16" else 26)
        return card.replace('</h3>', f'</h3>{meta}', 1)

    films = [c for c in fr if c["ratio"] not in ("9x16", "1x1")]
    verts = [c for c in fr if c["ratio"] in ("9x16", "1x1")]
    friends_html = (f'<div class="grid grid-16x9 f-scope" id="friends-films">{"".join(friend_card(c) for c in films)}\n    </div>'
                    f'<div class="grid grid-9x16 f-scope friends-verts" id="friends-clips">{"".join(friend_card(c) for c in verts)}\n    </div>')

    body = page_hero("02", "WATCH", "watchpage") + f'''
  <div class="watch-bar">
    <nav class="seg-nav" aria-label="Watch sections"><ul>{seg}</ul></nav>
    <div class="filter-panel" data-filter-scope=".f-scope">{member_chips("filter.featuring")}</div>
  </div>
{watch_section("mv", "01", "MUSIC VIDEO", "mvs", mv_html)}
{watch_section("lyric", "02", "LYRIC VIDEO", "lyric", ly_html)}
{watch_section("vlog", "03", "ANIME VLOG", "vlog", vlog_html)}
{watch_section("vs", "04", "VISUAL STORY", "vs", vs_html)}
{watch_section("clips", "05", "SCENE &amp; MOTION", "clips", clips_html)}
{watch_section("friends", "06", "FRIENDS", "friends", friends_html)}'''
    return frame("watch", "Watch · YakruzaIna",
                 "Watch YakruzaIna: music videos, lyric videos, the AI Backstage anime vlog, Visual Stories, Scene & Motion clips and films with friends.",
                 body)


# ---------- write ----------

for name, html in (("index.html", home()), ("gallery.html", gallery()), ("watch.html", watch())):
    (ROOT / name).write_text(html, encoding="utf-8")
    print(f"{name} written: {len(html)} bytes")
