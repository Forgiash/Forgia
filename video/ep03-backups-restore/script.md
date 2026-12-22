# Forgia Tutorial — Episode 03: Backups and restore

- **Video**: `ep03-backups-restore.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:40, ~4,3 MB
- **Subtitles** (15 cues each, `tools/make_srt_ep03.py`): `ep03-backups-restore.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep03` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp` with branches `main`, `staging` and `feature/report`; during the recording a manual backup is taken and an off-site SFTP destination `Office NAS` is added to the project settings)
- **Source**: `tools/make_vo_ep03.py`, `tools/recorder/record_ep03.mjs`, `tools/assemble_ep03.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Backups and restore, your data, safe." + mock backup list card | In this episode: backups and restore on Forgia. Scheduled backups, off-site copies to your own storage, and a restore in a click. |
| 2 | 0:09 | Backup tab | Project `acme-erp`, branch `main` (Production) → **Backup** tab: **Back up production now**, existing scheduled/manual backups with **Restore here** and **Delete** | Every branch has its own backups. Open the Backup tab of the production branch: here are the backups already taken. |
| 3 | 0:16 | Manual backup | Click **Back up production now** → toast "Backup completed", a new **Manual · main** entry appears at the top of the list | Click Back up production now: Forgia takes a manual backup of the database and files and adds it to the list. |
| 4 | 0:22 | Automatic backups | **Project** tab: Automatic backups box — Frequency (`Every day`), Time (`03:00`), Keep for (`14` days), Back up staging branches too, manual backups note | Manual backups are never deleted automatically, and a pre-deploy backup is always taken before each production build. Automatic backups live in the Project tab: frequency, time and how many days to keep them. |
| 5 | 0:35 | Off-site copies | Scroll to **Copies off the VPS?** and click **+ Add destination** | Here you can also add off-site copies: as many SFTP or S3 destinations as you like, even mixed. |
| 6 | 0:42 | SFTP destination | Fill Name `Office NAS`, Address `nas.example.com`, User `forgia`, Password `demo-password`; hover **Test connection** | For an SFTP destination, enter a name, the address of your NAS or server, the user and the password: every backup is then copied there too. |
| 7 | 0:51 | Save | Click **Save** → toast "Saved"; the destination is stored and the project keeps it active | Press Save: from now on every backup is copied to all the active destinations; if one does not answer, the others still receive it. |
| 8 | 0:58 | Restore | Back to the **Backup** tab → **Restore here** on a backup → dialog "Restore the backup? The database and files of 'main' will be replaced with those of the backup." | Now the restore. Go back to the Backup tab and press Restore here on a backup: Forgia replaces the database and files of the branch with those of the backup. |
| 9 | 1:07 | Confirm | Hover the explanation ("Restores go to the selected branch (main); outside production the database is neutralized") → **Confirm** | Restores go to the branch you selected: outside production the database is neutralized. Press Confirm to start the restore. |
| 10 | 1:15 | Restore build | The console switches to the restore build (Build tab: `Succeeded · restore`), hover the build entry, then **Backup** tab again: the backup list is still there | The restore is a build like any other: you can follow it in the Build tab and read the log, and the backup list is still there. |
| 11 | 1:21 | Import from Odoo.sh | Cursor on the note at the bottom of the Backup tab: "To bring a backup downloaded from Odoo.sh here, use System › Import from Odoo.sh." | Backups downloaded from Odoo.sh can be imported from System, Import from Odoo.sh, to bring your data here. |
| 12 | 1:30 | Next steps | End card: Ep. 04 Odoo updates and migration, forgiash.com/video.html, GitHub | In the next episode: Odoo updates and version migration. Forgia is open source and free: the code is on GitHub, and the guide is at forgiash.com. |

Note: right after **Confirm** the console briefly selects the Build log tab (the backend writes raw log lines in Italian) before switching to the Build tab: the recording moves straight to **Build**, as in Episode 2.

---

## YouTube metadata (English)

**Title**
```
Backups and restore on Forgia: off-site copies and one-click restore | Open source Odoo hosting
```

**Description**
```
In this third episode we look at backups in the Forgia console: a manual backup of production in one click, scheduled automatic backups, off-site copies to your own NAS (SFTP) or S3 storage, and a restore of the database and files.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:09 The Backup tab
00:16 Back up production now
00:22 Automatic backups
00:35 Off-site copies (SFTP / S3)
00:42 SFTP destination
00:51 Save
00:58 Restore a backup
01:07 Confirm the restore
01:15 The restore build
01:21 Import from Odoo.sh
01:30 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 1 — Install Forgia in 4 commands: https://forgiash.com/en/install.html#video
🎬 Episode 2 — Your first project and deploy from GitHub: https://forgiash.com/en/videos.html#ep02

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #backup
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo backup, Odoo restore, Odoo backup SFTP, Odoo S3 backup, Odoo off-site backup, Odoo staging, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep03-backups-restore.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with demo projects; no real customer data appears in the video.
