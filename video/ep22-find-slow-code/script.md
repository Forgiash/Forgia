# Forgia Tutorial — Episode 22: Odoo is slow? Find the line (request charts and profiler, Forgia 1.3)

- **Video**: `ep22-find-slow-code.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:54, ~5.9 MB
- **Subtitles** (18 cues each, `tools/make_srt_ep22.py`): `.en/.it/.fr/.es.srt` for YouTube, `.en/.it/.fr/.es.vtt` for the website player
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Visual**: the real Forgia 1.3.0 console in simulated mode, in English, light theme; the cards are drawn by `tools/assemble_ep22.py`
- **Source**: `tools/make_vo_ep22.py`, `tools/demo_ep22_server.py`, `tools/reset_ep22.py`, `tools/recorder/record_ep22.mjs`, `tools/assemble_ep22.py`, `tools/make_srt_ep22.py`

## Storyboard

| # | Time | Scene | On screen |
|---|---|---|---|
| 1 | 0:00 | Title card | "Odoo is slow? Find the line." |
| 2 | 0:13 | `main` → Monitoring | Requests and errors as usual; response time steps from about 200 ms to about 650 ms at 10:30 |
| 3 | 0:37 | Build tab | The deploy of 10:30: "feat: delivery rates by product category" |
| 4 | 0:43 | Profiler | Start recording, progress bar (time-lapse, marked on screen), Stop and show |
| 5 | 1:00 | Flame graph | 72.8% waiting for the database, 75% in your modules; click on `_delivery_rate` → `acme_delivery/models/stock_picking.py:61` |
| 6 | 1:22 | Card: the fix | A search inside the loop, then one search before the loop |
| 7 | 1:34 | Monitoring, next day | The response time goes back to about 200 ms after the deploy of the fix |
| 8 | 1:42 | End card | "Measured, not guessed." |

## Regenerate

With the video `.venv`: start `tools/demo_ep22_server.py` (`FORGIA_REPO` = folder of the Forgia 1.3 code, default `Forgia-repo`), then
`make_vo_ep22.py` → `reset_ep22.py` → `node tools/recorder/record_ep22.mjs` → `assemble_ep22.py` → `make_srt_ep22.py --no-site`.
Run `reset_ep22.py` again before every full recording. Away from Windows the cards use Gelasio, Selawik and Inconsolata from `_work/fonts`.

---

## YouTube metadata (English)

**Title**
```
Odoo is slow? Find the line of code: monitoring charts and profiler | Open source Odoo hosting
```

**Description**
```
Users say Odoo got slow. When did it happen, and which line of code is to blame? In this episode we answer both with the two new tools of Forgia 1.3.

First, Monitoring: next to CPU and memory, every branch now has charts for requests, errors and response time. Traffic is normal and errors are few, but at 10:30 the response time jumps from about 200 to more than 600 milliseconds, right after a deploy.

Then the Profiler: start recording, repeat the slow operation in Odoo, stop. Forgia shows how much time went into your modules, into Odoo and waiting for the database, with a flame graph. One click on the widest box gives the file and the line: a search inside a loop. The instance is not restarted; recording slows Odoo down a little, so in production keep it short (5 minutes at most).

We fix it with a single search before the loop, and the next day the same chart shows that the response time is back to where it was.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server or NAS.

The console is the real Forgia application running in simulated mode with demo data.

⏱ Chapters
00:00 Intro
00:13 When did it get slow? Requests, errors, response time
00:43 Record with the profiler
01:00 Read the graph: file and line
01:22 The fix
01:34 Check that it worked
01:42 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 6 — Monitoring and diagnostics: https://forgiash.com/en/videos.html#ep06
🎬 Episode 8 — Staging branches and Deploy to production: https://forgiash.com/en/videos.html#ep08
🎬 Episode 21 — Updating Forgia safely: https://forgiash.com/en/videos.html#ep21

#Forgia #Odoo #OdooSh #selfhosted #opensource #performance #profiler
```

**Tags**: Forgia, Odoo, Odoo slow, Odoo performance, Odoo profiler, flame graph, Odoo monitoring, response time, Odoo.sh alternative, open source Odoo hosting, self-hosted Odoo, py-spy, Odoo ERP

**Upload settings**
- Language: English · Subtitles: the four SRT files as separate tracks
- Thumbnail: `thumbnail.png` · Visibility: Public · Playlist: "Forgia tutorials"

**Demo data**: the charts, the deploys and the profile are written by the demo scripts (project `acme-erp`, module `acme_delivery`); Forgia's own code reads them and draws the pages.

## Website cover (`tools/covers.json`)
```json
{"n": "22", "bar": "main · Profiler", "title": {"it": ["Odoo è lento?", "Trova la riga."], "en": ["Odoo is slow?", "Find the line."], "fr": ["Odoo est lent ?", "Trouvez la ligne."], "es": ["¿Odoo va lento?", "Encuentra la línea."]}, "rows": [{"it": ["Tempo di risposta", "200 → 650 ms"], "en": ["Response time", "200 → 650 ms"], "fr": ["Temps de réponse", "200 → 650 ms"], "es": ["Tiempo de respuesta", "200 → 650 ms"]}, {"it": ["stock_picking.py", "riga 61"], "en": ["stock_picking.py", "line 61"], "fr": ["stock_picking.py", "ligne 61"], "es": ["stock_picking.py", "línea 61"]}]}
```
