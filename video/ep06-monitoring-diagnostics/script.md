# Forgia Tutorial — Episode 06: Monitoring and diagnostics

- **Video**: `ep06-monitoring-diagnostics.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:18, ~4,3 MB
- **Subtitles** (11 cues each, `tools/make_srt_ep06.py`): `ep06-monitoring-diagnostics.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep06` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp` on Odoo 19.0, branch `feature/report`, signed in as the admin user `demo`)
- **Source**: `tools/make_vo_ep06.py`, `tools/recorder/record_ep06.mjs`, `tools/assemble_ep06.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "See what Odoo is doing, right now." + mock diagnostics card | In this episode: monitoring and diagnostics on Forgia. CPU and memory, slow queries, live logs, a shell in the container and the caught emails: everything you need when something goes wrong. |
| 2 | 0:13 | Monitoring | Branch `feature/report` → **Monitoring** tab: live CPU and memory values updated every three seconds; **History** with last 24 hours CPU and Memory charts (average and peak, tooltip on the CPU chart) | Open the Monitoring tab of the branch: CPU and memory update every three seconds, with the history of the last 24 hours and its peaks. |
| 3 | 0:21 | Slow queries | **Slow queries** tab: threshold `500 ms`, period `24 hours`; **The heaviest** table groups the same query with Times, Total, Average, Max and SQL | In Slow queries, choose a threshold: PostgreSQL logs every statement slower than 500 milliseconds. |
| 4 | 0:28 | Grouped queries and list | Cursor on the summary rows (sale_order report 3× 4,273 ms, account_move_line 2× 1,748 ms, res_partner 2× 1,166 ms, stock_move_line 1× 513 ms), then the **List** terminal with the 8 queries newest first | The same query is grouped with count, total, average and maximum time, and the list below shows the newest first. |
| 5 | 0:35 | Build log | **Build log** tab: Build 3 · Succeeded · new branch · 14 lines: checkout, module/database creation, `odoo` command, module loading, service start, mail catcher note, build finished | The Build log shows what happens during a build, live: checkout, module installation, service start and every Odoo line. |
| 6 | 0:42 | Server log | **Server log** tab: Odoo requests, scheduled actions (cron jobs), slow request warning, worker shutdown | The Server log shows what the running Odoo writes right now: requests, scheduled actions and warnings. |
| 7 | 0:48 | Shell | **Shell** tab: "Connected to feature/report"; type `odoo --version` → `Odoo Server (19.0)`; type `psql -c "select count(*) from res_users"` → `count 4 (1 row)`; note about SSH access below | The Shell runs one command at a time inside the container, as the odoo user: check the version, or query the database with psql. |
| 8 | 0:56 | Email | **Email** tab: "3 emails · 1 unread" — Your quotation S00042, Welcome to the customer portal, Order S00043 confirmed; click the first: rendered email with quotation table | Finally, the Email tab catches everything this branch's Odoo sends: in production emails go out for real; here they stay in the console, ready to inspect. |
| 9 | 1:05 | Next steps | End card: Ep. 07 Themes, roles and audit log, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: themes, roles and the audit log. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: the local simulated backend was started with `tools/demo_ep06_server.py`, which adds realistic demo content only in that process: Postgres slow-query lines, a richer Odoo server log, English shell answers for the two commands, and a local Mailpit-compatible API (port 8025) with three caught emails. `tools/reset_ep06.py` creates the project, sets the `feature/report` slow-query threshold to 500 ms, seeds 360 per-minute CPU/memory samples for the history charts, rewrites the latest build log in English and signs in the admin user `demo`.

---

## YouTube metadata (English)

**Title**
```
Monitoring and diagnostics in Forgia: CPU, slow queries, logs, shell and caught emails | Open source Odoo hosting
```

**Description**
```
In this sixth episode we look at the diagnostics tools of the Forgia console: live CPU and memory with 24-hour history, PostgreSQL slow queries grouped by statement, build and server logs, a shell inside the container and the email catcher for staging and development.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:13 Monitoring: CPU and memory
00:21 Slow queries
00:28 Grouped queries and list
00:35 Build log
00:42 Server log
00:48 Shell
00:56 Email
01:05 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 1 — Install Forgia in 4 commands: https://forgiash.com/en/install.html#video
🎬 Episode 2 — Your first project and deploy from GitHub: https://forgiash.com/en/videos.html#ep02
🎬 Episode 3 — Backups and restore: https://forgiash.com/en/videos.html#ep03
🎬 Episode 4 — Odoo updates and version migration: https://forgiash.com/en/videos.html#ep04
🎬 Episode 5 — Public demo link for customers: https://forgiash.com/en/videos.html#ep05

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #monitoring
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo monitoring, Odoo slow queries, PostgreSQL slow queries, Odoo logs, Odoo shell, Odoo mail catcher, Mailpit, Odoo staging, Odoo diagnostics, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep06-monitoring-diagnostics.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with demo projects; no real customer data appears in the video.
