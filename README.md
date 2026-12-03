# YakruzaIna website

Static site for GitHub Pages: https://yakruza.github.io/yakruzaina/

Human-directed. AI-made. Backstage with friends.

## What is where

| Path | What |
|---|---|
| `index.html` | Home: opening, 01 Members (portraits), latest videos, gallery preview, Music, About (generated, do not edit by hand) |
| `gallery.html` | Gallery: 8 categories + featured-member filter, lightbox (generated) |
| `watch.html` | Watch: MV, Lyric Video, Anime Vlog, Visual Story, Scene & Motion (playlist player), Friends; member filter (generated) |
| `data/content.json` | members, MV / lyric videos, AI Backstage Shorts, Visual Stories, gallery, Spotify, links |
| `data/i18n.json` | all text in Indonesian (`id`), English (`en`) and Japanese (`ja`) |
| `tools/build.py` | writes the three pages from the data files |
| `assets/css`, `assets/js` | style and behaviour |
| `assets/img`, `assets/video` | web-sized copies of workspace assets (originals stay in the workspace) |
| `assets/vendor`, `assets/fonts` | GSAP, ScrollTrigger, Lenis, and self-hosted fonts (no outside servers) |

## Update the content

1. Edit `data/content.json` (for example add a new video: its YouTube ID, title, type and member) or `data/i18n.json`.
   A "coming soon" card is an entry with `"soon": true` and no ID; give it the ID and remove `soon` once the video is public.
2. Rebuild the pages from this folder:

   ```
   "E:\My Project\YT\Suno\80 Tools\audio-srt\.srt-tools\Scripts\python.exe" tools\build.py
   ```
3. Upload the changed files to GitHub (below).

Filters can be linked: `gallery.html?cat=music&member=SatirM`, `watch.html?member=Elodie#mv`, any page `?lang=en`.

To preview on your PC, double-click `index.html` (YouTube and Spotify need internet).

## Put it online (first time)

1. On github.com (account **YakruzA**) create a new **public** repository named `yakruzaina`. Leave it empty.
2. Upload everything in this folder: either drag the files into the repository page ("uploading an existing file"), or use GitHub Desktop: *Add local repository* → this folder → *Publish*.
3. In the repository: **Settings → Pages → Build and deployment → Source: Deploy from a branch**, branch `main`, folder `/ (root)`, Save.
4. After a minute the site is live at https://yakruza.github.io/yakruzaina/

## Credits

- Fonts: Bodoni Moda, Plus Jakarta Sans, Zen Kaku Gothic New (SIL Open Font License), self-hosted from Fontsource.
- Motion: GSAP and ScrollTrigger (GreenSock standard license), Lenis (MIT).
- Icons: Solar (CC BY 4.0), Simple Icons (CC0).
- Videos play from YouTube (privacy-enhanced `youtube-nocookie.com` embeds, loaded only when clicked); music from Spotify embeds.
