# Forgia Tutorial — Episode 10: Standby server and promote

- **Video**: `ep10-standby-server-promote.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:48, ~4,8 MB
- **Subtitles** (14 cues each, `tools/make_srt_ep10.py`): `ep10-standby-server-promote.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep10` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (primary console on `127.0.0.1:8000`, simulated runtime, demo project `acme-erp` on Odoo 19.0 with `main`, `staging/invoicing` and `feature/invoicing`; standby console on `127.0.0.1:8001`, role standby, signed in with the emergency token)
- **Source**: `tools/make_vo_ep10.py`, `tools/demo_ep10_server.py`, `tools/demo_ep10_standby_server.py`, `tools/reset_ep10.py`, `tools/recorder/record_ep10.mjs`, `tools/assemble_ep10.py`, `tools/make_srt_ep10.py`

## Storyboard

| # | Time | Scene | On screen (real console recordings) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "A standby server, one click to promote." + mock standby card (Database replication streaming, File copy done, Promote primary, DNS record move) | In this episode: the standby server, and how to promote it, on Forgia. We'll install a standby on a second VPS, watch it replicate the database and copy the files, then promote it when the primary is down. |
| 2 | 0:13 | System → Standby server | Primary console: **System** → tab **Standby server**: intro ("A second VPS, ideally in another datacenter, keeps a streaming replica of the database ... and a copy of the files ...") and form **Install the standby** (Standby VPS IP, SSH port, Access, Root password, checkbox, button) | In System, Standby server, Forgia explains it: a second VPS, ideally in another datacenter, keeps a streaming replica of the database and a copy of the files. |
| 3 | 0:24 | Install the standby | Type IP `80.211.10.20` and a root password → **Install the standby**: "Standby installation running · 80.211.10.20 · connecting to the VPS… / installing on the standby…" with the log scrolling (`== connect`, `== key`, `== package`, `== upload`, `== install`, 1/7 System check … 7/7 Starting the standby), toast "Installation started" | Enter the new VPS's IP and its root password: Forgia logs in once with the password, adds its own SSH key, installs itself as a standby, copies the files and the database and starts the replication. |
| 4 | 0:37 | Standby installed | Paired view: "Standby · 80.211.10.20 · connected on 22 Dec"; **Database replication** tag streaming ("lag 1 s · 1024 KB to apply · kept for it 50.0 MB (at most 8GB)"); **File copy** tag done ("just now · 3 instances · 42 s · free disk on the standby 38.0 GB"); "Standby installation completed · 80.211.10.20 · just now" with Show the log | The steps and the log scroll in the tab; when it is done, the standby shows replication streaming and a successful file copy. |
| 5 | 0:45 | Standby server tab | File copy interval changed from every 5 minutes to **every 10 minutes** → **Save**: toast "Saved: the standby uses it from the next copy"; buttons **Open the standby's console**, **Update the standby**, **New code (reinstall the standby)**, **Disconnect the standby** | Back in the Standby server tab you choose how often the files are copied, update the standby after a Forgia update, or disconnect it. |
| 6 | 0:53 | If this server stops | "If this server stops" note: open the standby's console, press **Promote**, then move the DNS record to the standby's IP; hover **Open the standby's console** and **Update the standby** | If this server stops, open the standby's console, press Promote, then move the DNS record to its IP. |
| 7 | 1:00 | Standby console | Standby's console (`127.0.0.1:8001`, "Emergency token", body class standby): **Standby server**, "Copy of 80.211.10.10 · this server: 80.211.10.20"; stats **Database replication streaming** (last change received just now), **File copy done**, **Domain forgia.localhost** ("stays the same: move the DNS to 80.211.10.20"); **Promote the standby** note | This is the standby's console: until it is promoted it starts no instance; it shows the replication, the last file copy and the domain. |
| 8 | 1:08 | Confirm PROMOTE | Type `PROMOTE` in "To confirm type PROMOTE" → click **Promote**: toast "Promotion started", pane "Promotion running: do not close anything, it takes a few minutes." with the log starting (1/6 Stopping the automatic copy from the primary, 2/6 Last file copy…) | To confirm, type PROMOTE and press Promote. |
| 9 | 1:11 | Promotion log | Log scrolling: 1/6 Stopping the automatic copy…, 2/6 Last file copy…, Copy completed in 41s (3 volumes), 3/6 Isolating the old primary (Instances and console of the old primary stopped…), 4/6 Postgres becomes the primary database (Postgres accepts writes…), 5/6 Forgia configuration (Domain: forgia.localhost…), 6/6 Starting the full Forgia | The standby stops the automatic copy, isolates the old primary if it still answers, promotes Postgres and starts the full Forgia. |
| 10 | 1:19 | Failover | Log: "Waiting for the console on https://console.forgia.localhost…", "Standby promoted: this is now the primary server", "Console: https://console.forgia.localhost", "The instances restart one by one (production first): you will see them in the console, failover builds." | Every instance restarts with the replicated data, production first, as a failover build. |
| 11 | 1:24 | Promotion completed | Pane "Promotion completed: this is now the primary server."; stats Database replication **promoted**, File copy **done**; final log lines incl. "Now move the DNS record (*.forgia.localhost and forgia.localhost) to the IP 80.211.10.20." | It takes a few minutes: at most you lose a few seconds of database data and the attachments added after the last file copy, then users are back when the DNS points to the new IP. |
| 12 | 1:35 | Next steps | End card: Ep. 11 API and automation, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: the API and automation. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: `tools/demo_ep10_server.py` runs the real primary Forgia backend in simulated mode: it translates the Italian build-log lines into English (as Episode 8) and simulates the installation of the standby on a second VPS (SSH key, upload, install-riserva.sh steps in English, saved configuration and file-copy status), while Postgres answers as a streaming standby with a 0.8 s lag and a reserved replication slot. `tools/demo_ep10_standby_server.py` runs a second Forgia process with `FORGIA_ROLE=standby` on port 8001, with its own standby dir `_work/ep10_standby` (`riserva.conf`, file-copy status): Postgres answers as a standby in recovery streaming from the primary, and the promotion (host script) is simulated, with the English lines of `riserva.sh promuovi` written step by step to `promuovi.log` and the state file `promozione`. `tools/reset_ep10.py` recreates `acme-erp` with `main`, `staging/invoicing` and `feature/invoicing`, clears the primary standby state, writes the standby configuration and the admin user `demo` (session token in `_work/ep10_session_token.txt`).

---

## YouTube metadata (English)

**Title**
```
Standby server and Promote in Forgia: streaming Postgres replica, file copy, failover and DNS | Open source Odoo hosting
```

**Description**
```
In this tenth episode we install a standby server on a second VPS from the Forgia console: System > Standby server, the new VPS's IP and root password, then Forgia adds its own SSH key, installs the standby, copies the files and the database and starts the replication. The tab shows the database replication streaming with its lag and the result of the file copy; there you choose the file copy interval, update the standby or disconnect it. When the primary is down, open the standby's console, type PROMOTE and press Promote: the standby stops the automatic copy, isolates the old primary if it still answers, promotes Postgres, starts every instance with the replicated data (production first, as failover builds) and prints the final DNS instruction.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:13 Installing the standby
00:45 Standby server tab
01:00 Standby console
01:11 Promote
01:35 Next steps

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
🎬 Episode 8 — Staging branches and Deploy to production: https://forgiash.com/en/videos.html#ep08
🎬 Episode 9 — JupyterLab editor and manual assistant: https://forgiash.com/en/videos.html#ep09

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #standby #failover #PostgreSQL
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, standby server, warm standby, PostgreSQL streaming replication, failover, promote, Odoo hosting, disaster recovery, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep10-standby-server-promote.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the primary console and the standby's console are the real Forgia applications running locally in simulated mode with demo data; no real customer data appears in the video. The installation on the second VPS and the promotion are simulated by the demo servers (SSH and systemd are not run), the build log is simulated, and the domain `forgia.localhost` and IPs `80.211.10.10` / `80.211.10.20` are demo values.
