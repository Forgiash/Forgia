# Forgia Tutorial — Episode 07: Themes, roles and audit log

- **Video**: `ep07-themes-roles-audit-log.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:12, ~3,1 MB
- **Subtitles** (9 cues each, `tools/make_srt_ep07.py`): `ep07-themes-roles-audit-log.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep07` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp` on Odoo 19.0, branch `feature/report`, signed in as the admin user `demo`)
- **Source**: `tools/make_vo_ep07.py`, `tools/recorder/record_ep07.mjs`, `tools/assemble_ep07.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Five themes, clear roles, every action logged." + mock security card | In this episode: themes, roles and the audit log, on Forgia. We'll change the console theme, turn on two-step verification, assign project roles, use Open as, and check the activity log. |
| 2 | 0:13 | Five console themes | Top bar **Theme** selector: dark → midnight blue → sky blue → automatic → light; the whole console changes colours instantly (the choice is saved in this browser) | Forgia has five console themes: automatic, light, dark, midnight blue and sky blue. Pick one from the top bar: it is saved in this browser. |
| 3 | 0:21 | Two-step verification | Click `demo · Admin` → **Your account** dialog → **Two-step verification** → **Turn on**: QR code and manual key appear; enter a valid 6-digit TOTP code → **Confirm** → tag "on", "Two-step verification is on" toast | To secure your account, click your name and turn on two-step verification: scan the QR code with an authenticator app, then enter the six-digit code it shows. |
| 4 | 0:30 | Project roles | Close the dialog → **Collaborators** tab: "Admin: everything in the project… Tester: development and staging branches. Developer: development branches only." `giulia` is Tester, `marco` changes from Developer to Tester → toast "Role changed" | In the Collaborators tab you decide who works on the project and with which role: Admin, Tester or Developer. Each role only reaches the branches it is allowed to. |
| 5 | 0:40 | Open as | Header **Open as…**: dialog "Open Odoo as…" lists the database users — Mitchell Admin (administrator), Marc Demo, Giulia Bianchi, Joel Willis (portal) — with search | Open as lets you enter Odoo as any user of the database, to see menus and access rights exactly as that user sees them. |
| 6 | 0:47 | System → Activity | Close the dialog → **System** → **Activity**: audit log rows — "Collaborator added or changed · acme-erp/marco · developer -> tester", "Two-step verification · demo · turned on", "Signed in · password" | Finally, System and the Activity tab: every sign-in, role change, two-step verification and access to Odoo is recorded in the audit log, with the user, the action and the time. |
| 7 | 0:59 | Next steps | End card: Ep. 08 JupyterLab editor and assistant, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: the JupyterLab editor and the manual assistant. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: `tools/reset_ep07.py` creates the project, the users `demo` (Forgia admin), `giulia` (Tester) and `marco` (Developer), clears the audit log and signs in `demo`. `tools/demo_ep07_server.py` runs the real simulated backend and only adds the Odoo user list for the **Open as** dialog (admin, marc.demo, giulia, portal). The TOTP code is computed from the freshly generated QR secret, so the recording really enables two-step verification.

---

## YouTube metadata (English)

**Title**
```
Themes, roles and audit log in Forgia: five themes, 2FA, project roles and Open as | Open source Odoo hosting
```

**Description**
```
In this seventh episode we look at security and customisation in the Forgia console: five colour themes, two-step verification with a QR code, project roles (Admin, Tester, Developer), Open as to see Odoo as any user, and the activity log that records every action.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:13 Five console themes
00:21 Two-step verification
00:30 Project roles
00:40 Open as
00:47 Activity log
00:59 Next steps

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

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #security
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo security, two-step verification, TOTP, Odoo user roles, Odoo collaborators, Odoo audit log, Odoo activity log, console themes, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep07-themes-roles-audit-log.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with demo projects; no real customer data appears in the video.
