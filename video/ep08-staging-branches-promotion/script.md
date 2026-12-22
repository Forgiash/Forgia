# Forgia Tutorial — Episode 08: Staging, branches and promotion to production

- **Video**: `ep08-staging-branches-promotion.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:19, ~4,0 MB
- **Subtitles** (11 cues each, `tools/make_srt_ep08.py`): `ep08-staging-branches-promotion.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep08` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp` on Odoo 19.0, branches `main` (production) and `feature/report` (development), signed in as the admin user `demo`)
- **Source**: `tools/make_vo_ep08.py`, `tools/demo_ep08_server.py`, `tools/reset_ep08.py`, `tools/recorder/record_ep08.mjs`, `tools/assemble_ep08.py`, `tools/make_srt_ep08.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Staging, branches, one-click deploy." + mock branches card | In this episode: staging, development branches, and how to promote a change to production, on Forgia. We'll create a staging branch and a development branch, see how their databases differ, and deploy to production with one click. |
| 2 | 0:14 | Production is `main` | Build tab of `main` (Production, builds *manual rebuild* and *instance creation*) → **Branch** tab: "This is the production branch: it is updated by pushes or with “Deploy to production” from another branch." | This is production, the main branch: it is updated by pushes, or with Deploy to production from another branch. |
| 3 | 0:20 | New staging branch | Sidebar **STAGING → + Branch**: dialog "New branch", name `staging/invoicing`, Type **Staging** (preselected) → **Create**: toast "Branch created, build started", Build log 4 runs and succeeds (12 lines: checkout, modules, staging copy of production, `odoo neutralize`, service started, mail catcher, success) | Let's add a staging branch: click plus Branch under Staging, name it staging slash invoicing, and keep Staging as the type. |
| 4 | 0:27 | Staging database: neutralized copy | Build log of `staging/invoicing`: "Staging: copy of the production database (main)", `odoo neutralize …`, "Outgoing emails captured by the mail catcher (none reach the recipients): Email tab", "Service started: http://acme-erp-staging-invoicing.forgia.localhost", "Build finished: success" | On its first build, staging copies the production database and neutralizes it: no emails, scheduled actions or payments leave this copy. |
| 5 | 0:35 | Staging **Branch** tab | Branch tab of `staging/invoicing`: Type **Staging**, checkbox "Copy the production database again at the next build", "Automatic build on every GitHub push" and "Every push to this branch starts a build." | In the Branch tab you can have it copy production again at the next build, or let every push rebuild it automatically. |
| 6 | 0:42 | New development branch | Sidebar **DEVELOPMENT → + Branch**: dialog "New branch", name `feature/invoicing`, Type **Development** → **Create**: toast "Branch created, build started", Build log 5 runs and succeeds ("Development: new database with demo data", "Tests disabled in the project", "Build finished: success"); **Branch** tab: "Development builds → Database between builds: New at every build, with demo data (as on Odoo.sh)" and its note on keeping the database or starting from a neutralized production copy | A development branch works the same way: its database starts from demo data or from a neutralized copy of production, and can stay across builds. |
| 7 | 0:50 | Deploy to production | Header of `feature/invoicing` → **Deploy to production** → confirmation dialog "Deploy to production? The branch “feature/invoicing” will be merged on GitHub into the production branch, then the deploy starts with an automatic backup." → **Confirm**: toast "Production deploy started", Build log of `main` (Build 6 · merge of feature/invoicing) shows "Pre-deploy backup: dump of acme_erp__main_b28b7a", "Backup completed", "Service started", "Build finished: success" | When the change is ready, open the branch and click Deploy to production: Forgia merges it into main on GitHub and deploys with an automatic backup first. |
| 8 | 0:59 | Pre-deploy backups | **Backup** tab of `main`: "Before deploy · main" (newest, from the deploy), "Manual · main", an older "Before deploy · main", each with date, size (12.0 MB) and **Restore here** / **Delete** | If something goes wrong, production rolls back to that backup, and every pre-deploy copy stays in the Backup tab. |
| 9 | 1:06 | Next steps | End card: Ep. 09 JupyterLab editor and assistant, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: the JupyterLab editor and the manual assistant. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: `tools/demo_ep08_server.py` runs the real simulated backend and, only for the recording, translates the Italian build-log lines into English, shows the simulated commit author as `demo`, writes realistic-size (simulated) database dumps for backups and slows a few simulated steps so the Running → Succeeded builds are visible. `tools/reset_ep08.py` recreates `acme-erp` (Odoo 19.0 Community) with `main` (production), `feature/report` (development), a manual backup and the admin user `demo`, signs in `demo` and writes `_work/ep08_session_token.txt`. `record_ep08.mjs` creates `staging/invoicing` (Staging) and `feature/invoicing` (Development) live, then promotes `feature/invoicing` to production.

---

## YouTube metadata (English)

**Title**
```
Staging branches and Deploy to production in Forgia: neutralized copy, GitHub merge and backup | Open source Odoo hosting
```

**Description**
```
In this eighth episode we see how staging and development branches work in the Forgia console: create a staging branch and a development branch, watch the first staging build copy the production database and neutralize it (no emails, scheduled actions or payments), choose how each branch keeps its database between builds, then promote a change with Deploy to production: Forgia merges it into main on GitHub and deploys with an automatic pre-deploy backup.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:13 Production is main
00:20 Creating a staging branch
00:27 Staging copies and neutralizes production
00:35 Staging branch settings
00:42 Development branch
00:50 Deploy to production
00:59 Pre-deploy backups
01:06 Next steps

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
🎬 Episode 6 — Monitoring and diagnostics: https://forgiash.com/en/videos.html#ep06
🎬 Episode 7 — Themes, roles and audit log: https://forgiash.com/en/videos.html#ep07

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #staging #deploy
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo staging, Odoo development branch, deploy to production, GitHub merge, Odoo database neutralization, pre-deploy backup, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep08-staging-branches-promotion.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with demo data; no real customer data appears in the video, and the GitHub merge is simulated by the runtime.
