# Forgia Tutorial — Episode 04: Odoo updates and version migration

- **Video**: `ep04-odoo-updates-migration.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:51, ~6,9 MB
- **Subtitles** (15 cues each, `tools/make_srt_ep04.py`): `ep04-odoo-updates-migration.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep04` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp` with branches `main`, `staging` and `feature/report`; during the recording the update schedule is saved, `feature/report` is switched to Odoo 19.0, the migration is tested with subscription code `ACME-2026-0001`, then production is upgraded to Odoo 19.0)
- **Source**: `tools/make_vo_ep04.py`, `tools/recorder/record_ep04.mjs`, `tools/assemble_ep04.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Odoo updates and migration, without surprises." + mock update/migration card | In this episode: Odoo updates and version migration on Forgia. We'll see the update schedule and what changed, then test a major-version migration on a development branch before upgrading production. |
| 2 | 0:13 | System → Odoo updates | **System** → **Odoo updates** tab: Odoo 18.0 card (used by `acme-erp`, last update 2 days ago scheduled: new version installed; next update Sun 04:00; schedule Every week / Sunday / 04:00; Enterprise modules, Community image, list what changed, Rebuild development branches) | Forgia keeps Odoo up to date. Open System, Odoo updates: here is the schedule for Odoo 18.0 and the result of the last run. |
| 3 | 0:22 | What changed | Click **What changed**: dialog "What changed in Odoo 18.0" with Enterprise modules, 5 commits in 4 groups: Security (1), Bug fixes (2) · 1 important, Improvements (1), Other changes (1) | Click What changed to see the Odoo commits that arrived, grouped into security, bug fixes, improvements and other changes. |
| 4 | 0:29 | Schedule | Close the dialog, hover Rebuild select and Schedule, click **Save schedule** → toast "Odoo 18.0 schedule saved"; note "Production is never rebuilt automatically" | You can change the schedule, choose which branches to rebuild, and save it. Production is never rebuilt automatically. |
| 5 | 0:36 | Back to the project | **← Projects** → project card `acme-erp` → **Open ›** → sidebar **Development** → `feature/report` (Odoo 18.0 · Community, still on 18.0) | Now the migration. Back to Projects, open acme-erp and its development branch feature report, still on Odoo 18.0 like production. |
| 6 | 0:45 | Branch settings: Odoo 19.0 | `feature/report` → **Branch** tab → scroll to **Odoo version**, select **19.0**, **Save** → dialog "Switch to Odoo 19.0? The database of 'feature/report' is deleted and recreated empty with Odoo 19.0." → **Confirm** → **Build** tab: "Odoo 19.0: database recreated from scratch" running, then Succeeded | In the Branch tab, change the Odoo version to 19.0 and press Save. The branch gets a fresh Odoo 19.0 database, while production stays on 18.0. |
| 7 | 0:57 | Database upgrade | **Branch** tab again: **Database upgrade** box — a copy of the production database (Odoo 18.0) goes to Odoo's upgrade service and comes back on this branch migrated to Odoo 19.0; production is not touched | Now the Database upgrade box sends a copy of the production database to Odoo's migration service and brings it back migrated to 19.0 on this branch. |
| 8 | 1:06 | Test the upgrade | Type subscription code `ACME-2026-0001` in **Subscription code**, click **Test the upgrade** → dialog "Upgrade a copy of production to Odoo 19.0?" → **Confirm** → **Build** tab: "migration of main to Odoo 19.0" running | Enter the subscription code and press Test the upgrade, then confirm: the copy leaves the server for Odoo and comes back neutralized. |
| 9 | 1:14 | Migration build | Build tab: migration running → **Succeeded**; **Branch** tab: note "This branch's database comes from the upgrade service…", button **Download the report** and the **Upgrade production** box | The migration is a build like any other: follow it in the Build tab, and when it succeeds you can download the report. |
| 10 | 1:21 | Upgrade production | In **Upgrade production**: type subscription code `ACME-2026-0001` again and project name `acme-erp`, click **Upgrade production to Odoo 19.0** → dialog "Upgrade production to Odoo 19.0 now? 'main' stops at once and stays down until Odoo's service has finished…" → **Confirm** | When the test has gone well, type the subscription code and the project name, then press Upgrade production to Odoo 19.0. |
| 11 | 1:28 | Production on 19.0 | Production `main` → **Build** tab: "production upgrade to Odoo 19.0" running → **Succeeded**; header and sidebar now show **Odoo 19.0 · Community** | Forgia takes a backup, stops production, migrates its database and starts it again on Odoo 19.0 with the code tested on the branch. |
| 12 | 1:38 | Next steps | End card: Ep. 05 Public demo link, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: public demo links for your customers. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Note: right after **Confirm** on a migration the console briefly selects the Build log tab (raw log lines are in the server language, Italian) before the recording moves to **Build**, as in Episodes 2 and 3. In this demo the subscription code is typed because the simulated production database has no `database.enterprise_code` registered: in a real installation the field can stay empty when production already has its Odoo Enterprise subscription code.

---

## YouTube metadata (English)

**Title**
```
Odoo updates and version migration on Forgia: test on a dev branch, then upgrade production | Open source Odoo hosting
```

**Description**
```
In this fourth episode we look at Odoo updates and major-version migration in the Forgia console: the update schedule, the changelog of what changed, testing an Odoo 19.0 migration on a development branch and the guided upgrade of production.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:13 System: Odoo updates
00:22 What changed in Odoo
00:29 Schedule and save
00:36 Project and development branch
00:45 Branch settings: Odoo 19.0
00:57 Database upgrade
01:06 Test the upgrade
01:14 The migration build
01:21 Upgrade production
01:28 Production upgrade build
01:38 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 1 — Install Forgia in 4 commands: https://forgiash.com/en/install.html#video
🎬 Episode 2 — Your first project and deploy from GitHub: https://forgiash.com/en/videos.html#ep02
🎬 Episode 3 — Backups and restore: https://forgiash.com/en/videos.html#ep03

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #Odoo19 #upgrade
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo update, Odoo migration, upgrade Odoo 19, Odoo 18 to 19, Odoo upgrade service, Odoo backup before upgrade, Odoo branches, Odoo staging, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep04-odoo-updates-migration.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with demo projects; no real customer data appears in the video.
