# Forgia Tutorial — Episode 01: Install Forgia in 4 commands

- **Video**: `ep01-install-forgia.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:51, ~3,8 MB
- **Subtitles** (17 cues each, `tools/make_srt.py`): `ep01-install-forgia.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (already published on `forgiash.com/en/install.html#video` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp`)
- **Source**: `tools/make_vo.py`, `tools/recorder/record_ep01.mjs`, `tools/assemble_ep01.py`

## Storyboard

| # | Time | Scene | On screen (real recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | Forgia logo, "Install Forgia in 4 commands", terminal mock | In this video we install Forgia on a Linux VPS in four commands. Forgia is open source and free: it gives you production, staging and development for Odoo, on your own server. |
| 2 | 0:12 | What you need | `forgiash.com/en/install.html` → "What you need": A server, A domain, A GitHub repository, Open ports | You need a Linux server with Docker and at least four gigabytes of RAM, with ports twenty-two, eighty and four hundred forty-three open. A domain is optional: without one, the installer uses sslip.io and still gives you a valid HTTPS certificate. And you need the Forgia archive, from the GitHub repository. |
| 3 | 0:33 | The four commands | Installation section, VPS tab: click **Copy**, glide over the commands block | On the Installation page, copy the four commands. Copy the archive to the server with scp. Connect with ssh. Extract the archive and enter the backend folder. Then run install-vps.sh with your email address: Let's Encrypt uses it for the HTTPS certificate. |
| 4 | 0:52 | Domain or sslip.io | Click **Manual** tab (wildcard DNS line), then back to **VPS** tab (note about sslip.io) | If you have your own domain, first create a wildcard DNS record pointing to the server, and pass the domain as the second argument. Without a domain, Forgia answers on an sslip.io address, with a valid certificate. |
| 5 | 1:06 | Sign in to the console | Real console: sign-in dialog → "Use the emergency token" → token typed → **Sign in** | The installer does the rest: it installs Docker, starts the console, PostgreSQL and Traefik, and prints the console address and your admin token. Open the console, choose the emergency token, paste the token and sign in. |
| 6 | 1:20 | Your projects | Projects page with `acme-erp` (Production: Succeeded, Odoo 18.0 · Community, repo, 3 branches) → **Open ›** → project page (production/staging/development, tabs Build, Build log, Server log, Slow queries, Shell, Monitoring, Backup, Branch, Project, Collaborators) | This is your console: each project shows the production status, the Odoo version, the GitHub repository and its branches. Open the project to find production, staging and development on the left, and build, backup, monitoring and shell tools on the right. In the next video, we create a project and deploy it from GitHub. |
| 7 | 1:40 | Next steps | End card: Installation guide, PDF manuals, Source code; "Next episode" pill | Forgia is open source and free. The code is on GitHub, and the full guide and manual are at forgiash dot com. Subscribe, and see you in the next video. |

## Commands shown (for the description / pinned comment)

```bash
# 1 · copy the archive to the VPS
scp forgia.tar.gz root@IP-DELLA-VPS:/root/
# 2 · connect over SSH
ssh root@IP-DELLA-VPS
# 3 · extract the archive and enter the backend folder
tar xzf forgia.tar.gz && cd forgia-backend
# 4 · run the installer with your email
sh install-vps.sh you@email.com
```

With your own domain (create the wildcard DNS record `*.odoo.yourdomain.com → VPS IP` first):

```bash
sh install-vps.sh you@email.com odoo.yourdomain.com
```

---

## YouTube metadata (English)

**Title**
```
Install Forgia in 4 commands | Open source Odoo hosting, 100% free
```

**Description**
```
Forgia is open source, 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

In this first episode we install Forgia on a Linux VPS in four commands, then sign in to the real Forgia console.

⏱ Chapters
00:00 Intro
00:12 What you need
00:33 The four commands
00:52 Domain or sslip.io
01:06 Sign in to the console
01:20 Your projects
01:40 Next steps

🔗 Links
Website: https://forgiash.com/en/
Installation guide: https://forgiash.com/en/install.html
Source code (GitHub): https://github.com/Forgiash/Forgia

📌 Commands
scp forgia.tar.gz root@IP-DELLA-VPS:/root/
ssh root@IP-DELLA-VPS
tar xzf forgia.tar.gz && cd forgia-backend
sh install-vps.sh you@email.com
# with your own domain (wildcard DNS record *.odoo.yourdomain.com -> VPS IP first)
sh install-vps.sh you@email.com odoo.yourdomain.com

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, install Odoo, Odoo VPS, Odoo deploy GitHub, Odoo ERP, Traefik, Let's Encrypt, open source ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks — `ep01-install-forgia.en.srt` (English), `.it.srt` (Italian), `.fr.srt` (French), `.es.srt` (Spanish). Viewers pick the language from the player settings
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia console running in simulated mode with a demo project (`acme-erp`); no real customer data appears in the video.
