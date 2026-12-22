# Forgia Tutorial — Episode 15: Advanced backups — S3/SFTP, retention and restore test

- **Video**: `ep15-advanced-backups.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:54, ~5,6 MB
- **Subtitles** (14 cues each, `tools/make_srt_ep15.py`): `ep15-advanced-backups.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep15` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (real Forgia console on `127.0.0.1:8000`, simulated runtime)
- **Source**: `tools/make_vo_ep15.py`, `tools/demo_ep15_server.py`, `tools/reset_ep15.py`, `tools/recorder/record_ep15.mjs`, `tools/assemble_ep15.py`, `tools/make_srt_ep15.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Backed up, copied, and restored." + mock backup card (Manual · main · 12.5 MB — off-site 2/2; Daily · 03:00 · 14 days — scheduled; Office NAS · SFTP — ok; Backblaze B2 · S3 — ok) | In this episode: advanced backups, off-site copies, retention and a restore test, on Forgia. |
| 2 | 0:06 | Title card (still) | Same title card | We'll configure automatic backups, add an SFTP NAS and an S3 bucket, run a backup and restore it into staging. |
| 3 | 0:15 | Project → Automatic backups | Branch `main` (Production), **Project** tab: **Frequency** set to *Every 12 hours*; hover on **Time (for daily and weekly)** `03:00`, **Keep automatic backups for (days)** `14`, *Back up staging branches too* (unchecked) | In the Project tab, Automatic backups sets the frequency: every 6 or 12 hours, every day, or every Sunday, with the time and how many days to keep automatic backups. |
| 4 | 0:25 | Manual backups note | Hover on the note: *"Manual backups are never deleted automatically. A backup is always taken before every production update."* | Manual backups are never deleted, and every production deploy always takes a backup first. |
| 5 | 0:30 | Copies off the VPS — adding destinations | **+ Add destination**: SFTP card `Office NAS`, Active, Address `192.168.1.50`, Port `22`, User `forgia`, Password; **Test connection** → `Connection successful`; **+ Add destination** → Type *S3 storage*: `Backblaze B2`, Endpoint `https://s3.eu-central-003.backblazeb2.com`, Bucket `acme-backup`, Access key, Secret key, folder | Under Copies off the VPS, add destinations: a NAS over SFTP with address, user and password, or S3 storage with endpoint, bucket and keys. |
| 6 | 0:41 | Test all and Save | **Test all** → both cards show `Connection successful`; hover on each result; **Save** → toast *Saved* (settings persisted: frequency 12h, 03:00, 14 days, both destinations active) | Test each destination before saving; every backup goes to all active destinations, and if one does not answer the others still get the copy. |
| 7 | 0:50 | Backup → Back up production now | **Back up production now** → progress bar above the list: `copying the database`, `archiving the attachments`, `copying off the VPS 1/2 (Office NAS)`, `copying off the VPS 2/2 (Backblaze B2) · 99% · 12.0 MB written`; button disabled while running | Now Back up production now: the bar shows the database, the attachments, then the copy off the VPS, destination by destination. |
| 8 | 0:58 | Backup list | New row `Manual · main` — *copied off the VPS (2 destinations)*; older rows `Daily · main` and `Manual · main` with the same outcome; `Before deploy · main` — *copied to some destinations only* (hover shows Office NAS: failed, Backblaze B2: OK) | The new manual backup appears in the list, copied off the VPS to both destinations; an older one shows when only some destinations received it. |
| 9 | 1:07 | Back to Project — retention | **Keep automatic backups for (days)** `14`, note *Manual backups are never deleted automatically*, note on Copies off the VPS *"Every backup is copied to all active destinations, one after the other… if one does not answer, the others still get the copy"*, saved card `Office NAS` | Retention deletes automatic backups older than the configured days, on the external destinations too; manual backups stay. |
| 10 | 1:15 | Select `staging/invoicing` → Backup tab | Left bar: **staging/invoicing** (Staging) selected; tab **Backup**: *"Restores go to the selected branch (staging/invoicing); outside production the database is neutralized."* + list of the project backups (`Manual`, `Daily`, `Manual`, `Before deploy` of `main`) | To test a restore without touching production, select another branch, like staging, and open its Backup tab. |
| 11 | 1:21 | Restore here + confirm | **Restore here** on the latest backup → dialog **Restore the backup?** *"The database and files of “staging/invoicing” will be replaced with those of the backup."* → **Confirm** → build starts and its log opens | Next to a backup, press Restore here and confirm: Forgia replaces database and files of staging, then updates the modules and restarts it. |
| 12 | 1:29 | Build log | `Build 4 · Succeeded · restore of backup 4 · 12 lines`: `Restore of backup acme-erp/…-main-manual`, `$ odoo neutralize -d acme_erp__staging_invoicing_… --db-filter …`, `Modules in the repository: none`, `Service started: http://acme-erp-staging-invoicing.forgia.localhost`, `Outgoing emails captured by the mail catcher (none reach the recipients)`, `Build finished: success`; branch `staging/invoicing` shows *Succeeded · just now* | Outside production the restored database is neutralized: no emails, scheduled actions or payments; the build log shows the result. |
| 13 | 1:38 | End card | "Backed up. Copied. Restored." + cards: *Get started* `forgiash.com/en/install.html`, *All tutorials* `forgiash.com/video.html`, *Source code* `github.com/Forgiash/Forgia` | A backup you never restored is only a hypothesis: schedule it, copy it off-site, and try a restore now and then. |
| 14 | 1:45 | End card (same) | Same end card | Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: the whole video is the real Forgia console (English UI, light theme). `tools/demo_ep15_server.py` runs the real backend in simulated mode and, for the recording only, translates the build log lines into English (as in Episode 8, plus the restore/neutralization lines), makes the off-site connection tests succeed (rclone is not installed here), simulates the off-site copy of a backup (about a second per destination, success for both), makes the database dump take ~1.8 s and write a 12 MB file so the progress bar is visible, and the restore ~1.2 s. `tools/reset_ep15.py` creates `acme-erp` (Odoo 19.0 Community, `acme/odoo-addons`) with `main` (production), `staging/invoicing` (staging) and `feature/invoicing` (development), sets daily backups at 03:00 with 14 days retention and no destinations, seeds three production backups with their files (`manual` and `daily` both copied off the VPS to 2 destinations, `pre-deploy` copied to one destination only), clears the audit log, creates the admin user `demo` (session token in `_work/ep15_session_token.txt`) and writes ids to `_work/ep15_demo.json`. The destination names, addresses, bucket and keys shown are demo values.

---

## YouTube metadata (English)

**Title**
```
Forgia advanced backups: S3 and SFTP off-site copies, retention every 6/12 hours, and a real restore test | Open source Odoo hosting
```

**Description**
```
In this fifteenth episode we go beyond the basic backup and configure advanced backups in Forgia: automatic schedule, off-site copies to an SFTP NAS and an S3 bucket, retention, and a real restore test into a staging branch.

In the Project tab, Automatic backups sets the frequency (off, every 6 hours, every 12 hours, every day, every Sunday), the time for daily and weekly backups, the retention in days (14 by default) and whether staging branches are backed up too. Manual backups are never deleted automatically, and every production deploy always takes a backup first. Under Copies off the VPS we add two destinations: an office NAS over SFTP (address, port, user, password, folder) and an S3 bucket (Backblaze B2 endpoint, bucket, region, access key, secret key), we test each connection (Test connection / Test all) and press Save. Every backup is copied to all active destinations, one after the other: if one does not answer, the others still get the copy.

In the Backup tab we press Back up production now: the progress bar shows the database dump, the attachments archive and the copy off the VPS destination by destination. The new manual backup appears in the list as copied off the VPS (2 destinations); an older before-deploy backup shows when only some destinations received it, and hovering reveals the outcome of each destination. Retention deletes automatic backups older than the configured days, on the external destinations too, while manual backups stay.

Then the restore test: we select the staging branch, open its Backup tab, press Restore here on the latest backup and confirm. Forgia replaces database and files of staging, neutralizes the restored database (no emails, scheduled actions or payments) and restarts the service; the build log shows the whole restore step by step. A backup you never restored is only a hypothesis: schedule it, copy it off-site, and try a restore now and then.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server or NAS.

⏱ Chapters
00:00 Intro
00:15 Automatic backups and off-site destinations (SFTP, S3)
00:50 Manual backup, progress bar and retention
01:15 Restore test into staging
01:38 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Manual — Backups: https://forgiash.com/en/manual.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 1 — Install Forgia in 4 commands: https://forgiash.com/en/install.html#video
🎬 Episode 2 — Your first project and deploy from GitHub: https://forgiash.com/en/videos.html#ep02
🎬 Episode 3 — Backups and restore: https://forgiash.com/en/videos.html#ep03
🎬 Episode 4 — Odoo updates and version migration: https://forgiash.com/en/videos.html#ep04
🎬 Episode 5 — Public demo link for customers: https://forgiash.com/en/videos.html#ep05
🎬 Episode 6 — Monitoring and diagnostics: https://forgiash.com/en/videos.html#ep06
🎬 Episode 7 — Themes, roles and audit log: https://forgiash.com/en/videos.html#ep07
🎬 Episode 8 — Staging branches and Deploy to production: https://forgiash.com/en/videos.html#ep08
🎬 Episode 9 — JupyterLab editor and manual assistant: https://forgiash.com/en/videos.html#ep09
🎬 Episode 10 — Standby server and promote: https://forgiash.com/en/videos.html#ep10
🎬 Episode 11 — API and automation: https://forgiash.com/en/videos.html#ep11
🎬 Episode 12 — Forgia vs Odoo.sh: https://forgiash.com/en/videos.html#ep12
🎬 Episode 13 — Custom domains and HTTPS: https://forgiash.com/en/videos.html#ep13
🎬 Episode 14 — Forgia on a NAS / Docker Compose: https://forgiash.com/en/videos.html#ep14

#Forgia #Odoo #OdooSh #selfhosted #opensource #Backup #S3 #SFTP #DisasterRecovery #OdooERP
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo backup, advanced backups, off-site backup, SFTP backup, S3 backup, Backblaze B2, NAS backup, rclone, backup retention, restore test, disaster recovery, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep15-advanced-backups.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia application running locally in simulated mode with demo data: the off-site connection tests and copies are simulated (rclone is not installed in the recording environment), the build log lines are shown in English, and the retention purge is explained on the settings, not waited for in real time. Destinations, addresses, buckets and keys are demo values.
