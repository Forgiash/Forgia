# Forgia Tutorial — Episode 05: Public demo link for customers

- **Video**: `ep05-public-demo-link.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:10, ~3,5 MB
- **Subtitles** (10 cues each, `tools/make_srt_ep05.py`): `ep05-public-demo-link.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep05` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp` on Odoo 19.0 with branches `main`, `staging` and `feature/report`; during the recording the admin user `demo` turns on the public link of `feature/report`, copies it, generates a new link and checks the activity log)
- **Source**: `tools/make_vo_ep05.py`, `tools/recorder/record_ep05.mjs`, `tools/assemble_ep05.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "A demo link for your client, no account needed." + mock public link card | In this episode: public demo links for your customers, on Forgia. We'll turn on a link to a development branch, choose the Odoo user and the expiry, generate a new link, and check the activity log. |
| 2 | 0:12 | Branch tab | Project `acme-erp` (Odoo 19.0 · Community), branch `feature/report` (Development) → **Branch** tab → scroll to **Public link for clients** box ("A link to send to a client to try this branch…") | Open the development branch feature report, go to the Branch tab, and scroll down to Public link for clients. |
| 3 | 0:18 | Turn on Public link | Click **Public link on**; the note explains the link works on staging and development branches, never on production | Turn on Public link. It works on staging and development branches, never on production. |
| 4 | 0:24 | Odoo user and expiry | Type `marc.demo` in **Enter Odoo as** (a demo user with few permissions), leave **Expiry** on `30 days`, press **Save** → toast "Public link on"; the box shows "Expires on 20/01/2027 · Odoo user: marc.demo" and the read-only URL | Type the Odoo user the visitor becomes: marc.demo has few permissions. Choose an expiry, thirty days here, and press Save. |
| 5 | 0:32 | Link and Copy | Cursor on the generated URL `https://acme-erp-feature-report.forgia.localhost/__forgia/connect/demo/…` and **Copy** → button shows "Copied" and toast "Copied"; note under the URL | Forgia creates the link and shows it with a Copy button: send this address to your client. Every opening enters Odoo as marc.demo, without a Forgia account. |
| 6 | 0:41 | New link | Click **New link** → dialog "Create a new link? The current link stops working: you will have to send the new one to whoever should try the demo." → **Confirm** → toast "New link created"; the URL token changes, same expiry and Odoo user | If the link leaks or the demo is over, press New link: the old address stops working immediately, and a new one is generated. |
| 7 | 0:48 | System → Activity | Click **System** in the top bar → **Activity** tab: rows "demo · Admin · Public link · acme-erp/feature/report · on, Odoo: marc.demo, until 2027-01-20, new link", the previous link, and "Signed in · password"; filter by person | Finally, open System and the Activity tab: every public link created and every visitor opening is recorded in the audit log, with the user and the time. |
| 8 | 0:58 | Next steps | End card: Ep. 06 Monitoring and diagnostics, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: monitoring and diagnostics. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Note: the demo console is signed in as the admin user `demo` (session token from `tools/reset_ep05.py`), so the Activity log shows the real author of the actions instead of the emergency API token. The expiry date shown depends on the recording date (30 days from 21/12/2026 = 20/01/2027).

---

## YouTube metadata (English)

**Title**
```
Public demo link for customers in Forgia: share a branch safely | Open source Odoo hosting
```

**Description**
```
In this fifth episode we turn on a public demo link on a development branch of the Forgia console: choose the Odoo user a visitor becomes, set an expiry, copy the link for your client, generate a new link when needed and check every opening in the activity log.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:12 Branch tab: Public link for clients
00:18 Turn on the public link
00:24 Odoo user and expiry
00:32 The link and Copy
00:41 New link
00:48 System: Activity log
00:58 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 1 — Install Forgia in 4 commands: https://forgiash.com/en/install.html#video
🎬 Episode 2 — Your first project and deploy from GitHub: https://forgiash.com/en/videos.html#ep02
🎬 Episode 3 — Backups and restore: https://forgiash.com/en/videos.html#ep03
🎬 Episode 4 — Odoo updates and version migration: https://forgiash.com/en/videos.html#ep04

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #demo
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo demo link, Odoo public link, Odoo staging, Odoo development branch, Odoo audit log, Odoo activity log, Odoo staging environment, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep05-public-demo-link.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with demo projects; no real customer data appears in the video.
