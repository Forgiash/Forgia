# Forgia Tutorial — Episode 02: Your first project and deploy from GitHub

- **Video**: `ep02-first-project.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:47, ~4,1 MB
- **Subtitles** (14 cues each, `tools/make_srt_ep02.py`): `ep02-first-project.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep02` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp`; during the recording a new project `acme-shop` and branch `feature/margins` are created)
- **Source**: `tools/make_vo_ep02.py`, `tools/recorder/record_ep02.mjs`, `tools/assemble_ep02.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Your first project, deployed from GitHub" + project card mock | In this episode we create our first project on Forgia and deploy it from GitHub. Forgia is open source and free: let's see how projects, branches and builds work. |
| 2 | 0:11 | Projects → New project | Projects page (demo project `acme-erp`) → click **New project**; dialog: name `acme-shop`, Odoo **18.0**, edition Community, repository `acme/odoo-shop`, cursor on **Create the repository on GitHub**, GitHub token, **Create and start** | This is the console, with a demo project already in the list. Click New project. Choose a name, for example acme-shop; the Odoo version — 18.0 here — and the edition: Community or Enterprise. Next, the GitHub repository, in owner slash name form. If the repository does not exist yet, you can tick Create the repository on GitHub: Forgia creates it with a first commit, the production branch and the webhook. If the repository already exists, paste a GitHub token with read and write access, and press Create and start. |
| 3 | 0:43 | First build | Project page: **Build** tab with the first build already **Succeeded** (`instance creation`); hover over the branch tools | Forgia creates the production branch and starts the first build. The Build tab lists every build with its commit, author and result: the first one has already succeeded. |
| 4 | 0:53 | Project tab & webhook | Hover over Build log, Server log, Slow queries, Shell, Monitoring, Backup → **Project** tab: GitHub webhook box (Payload URL, **Copy** → "Copied", Secret), **Check the webhook**, GitHub repository field | Every branch has its own tools: build log, server log, slow queries, shell, monitoring and backup. Let's open the Project tab. Here you find the GitHub repository and the webhook: payload URL, secret, a button to check it, and Forgia can even fix it for you. |
| 5 | 1:09 | New development branch | Open **Development** in the sidebar → **+ Branch** → dialog **New branch**, name `feature/margins`, type Development, **Create** → the branch appears with its own build | Now a development branch: open Development in the sidebar, click plus Branch, type the same name as on GitHub — for example feature slash margins — and press Create. |
| 6 | 1:18 | The new branch | `feature/margins` page: **Build** tab (`new branch`, Succeeded), header buttons Open, Open as…, Editor, Restart Odoo, Rebuild, **Deploy to production**, sidebar entry | The new branch gets its own database, its own address and its own build. Open it to find the same tools, plus the editor, Restart Odoo and Deploy to production. |
| 7 | 1:28 | Deploy to production | **Branch** tab: "Automatic build on every GitHub push" toggled on; cursor on **Deploy to production** | When the branch is ready, Deploy to production merges it and rebuilds production, with a backup first and automatic rollback if something fails. |
| 8 | 1:37 | Next steps | End card: Ep. 03 Backups and restore, forgiash.com/video.html, GitHub | In the next episode: backups and restore. Forgia is open source and free: the code is on GitHub, and the guide is at forgiash.com. |

Note: during the recording the console briefly shows the raw build log (in Italian: the backend writes log lines in the server language) right after a build starts, before switching to the Build tab.

---

## YouTube metadata (English)

**Title**
```
Your first project on Forgia, deployed from GitHub | Open source Odoo hosting
```

**Description**
```
In this second episode we create a new project in the Forgia console, connect it to GitHub, read the first build and open a development branch that is ready to deploy to production.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:11 New project
00:43 First build
00:53 Project tab and GitHub webhook
01:09 New development branch
01:18 The new branch
01:28 Deploy to production
01:37 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 1 — Install Forgia in 4 commands: https://forgiash.com/en/install.html#video

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo project, Odoo GitHub deploy, Odoo webhook, Odoo branches, Odoo staging, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep02-first-project.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with demo projects; no real customer data appears in the video.
