# Forgia Tutorial — Episode 14: Forgia on a NAS / Docker Compose

- **Video**: `ep14-nas-docker-compose.mp4` — 1600×900, 30 fps, H.264 + AAC, 2:09, ~5,2 MB
- **Subtitles** (15 cues each, `tools/make_srt_ep14.py`): `ep14-nas-docker-compose.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep14` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console on `127.0.0.1:8000`, simulated runtime, configured like the NAS install: `FORGIA_BASE_DOMAIN=192-168-1-10.sslip.io`, plain HTTP, `FORGIA_PUBLIC_PORT=8080`, `FORGIA_PROD_WORKERS=0`)
- **Source**: `tools/make_vo_ep14.py`, `tools/demo_ep14_server.py`, `tools/reset_ep14.py`, `tools/ep14_terminal.html`, `tools/recorder/record_ep14.mjs`, `tools/assemble_ep14.py`, `tools/make_srt_ep14.py`

## Storyboard

| # | Time | Scene | On screen (terminal steps and real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Your NAS, your Odoo server." + mock NAS card (forgia-api :8000 running, instances :8080 running, docker-compose.nas.yml up, data · /volume1/docker persisted) | In this episode: Forgia on a NAS, or on a server with Docker. Requirements, ports, volumes and Docker Compose. |
| 2 | 0:09 | Requirements | Terminal `nas — bash · ssh · docker compose`: `uname -m` → `x86_64`; `docker --version && docker compose version` → Docker 27.5.1, Docker Compose v2.40.3; `free -m` → Mem 3968 MB; `sudo ss -tlnp \| grep -E ':(80\|443\|8000\|8080\|2222) '` → only `0.0.0.0:80` and `0.0.0.0:443` (nginx, DSM); comments `# 80 / 443: DSM · 8000: console · 8080: Odoo instances · 2222: SSH` and `# 4 GB RAM: keep two or three instances; production workers = 0` | Forgia needs x86_64 or 64-bit ARM, Docker with Compose, and 4 GB of RAM for a few instances. On a NAS, DSM keeps ports 80 and 443: Forgia uses 8000 for the console, 8080 for Odoo, 2222 for SSH. |
| 3 | 0:29 | Installing on a Synology NAS | `ssh admin@192.168.1.10`; `cd /volume1/docker && tar xzf forgia.tar.gz && cd forgia-backend && sudo sh install-nas.sh`: English translation of the script output — `1/5 System check`, `Architecture x86_64: ok`, `RAM: 3968 MB`, `NAS IP: 192.168.1.10`, `2/5 Folders and configuration`, `.env created (data in /volume1/docker/forgia-data)`, `SSH for collaborators: port 2222`, `3/5 Building and starting the containers`, `[+] Running 5/5`, containers `forgia-mailpit`, `forgia-postgres`, `forgia-traefik`, `forgia-api` Started, `4/5 Waiting for the console to answer`, `5/5 Downloading the Odoo 18 image (about 650 MB, once)`, `ok`, `Forgia is ready`, `Console: http://192.168.1.10:8000`, `Token: 7c1f…`, `Odoo instances: http://<project>.192-168-1-10.sslip.io:8080`, note on `sslip.io` and DNS rebinding protection | On Synology, install Container Manager, enable SSH, upload forgia.tar.gz, run install-nas.sh as root. The script checks the system, writes .env with random token and password, and starts docker-compose.nas.yml. It prints the console address and token; instances answer on the dashed NAS IP dot sslip.io, port 8080. |
| 4 | 0:56 | `.env`, ports and volumes | `cat .env`: `FORGIA_API_TOKEN`, `FORGIA_PG_PASSWORD`, `FORGIA_BASE_DOMAIN=192-168-1-10.sslip.io`, `FORGIA_CERT_RESOLVER=`, `FORGIA_PUBLIC_PORT=8080`, `FORGIA_API_PORT=8000`, `FORGIA_DATA_DIR=/volume1/docker/forgia-data`, `FORGIA_DATABASE_URL=sqlite:////volume1/docker/forgia-data/forgia.db`, `FORGIA_PROD_WORKERS=0`, `FORGIA_SSH_PORT=2222`; `sudo docker compose -f docker-compose.nas.yml ps`: `forgia-traefik` `0.0.0.0:8080->80/tcp`, `forgia-postgres` 5432/tcp, `forgia-api` `0.0.0.0:8000->8000/tcp, 0.0.0.0:2222->2222/tcp`, `forgia-mailpit`; `sudo docker volume ls --filter name=forgia`: `forgia_pgdata`, `forgia_mailpit`, `forgia-acme-erp-main-…-data`, `forgia-acme-erp-feature-invoicing-…-data`; `ls /volume1/docker/forgia-data` → `backups forgia.db src tls` | In .env: dashed IP domain, no HTTPS, ports 8000 and 8080, data folder, SQLite, and no production workers. Postgres, Mailpit and instances keep data in Docker volumes; the data folder holds the platform database, backups and sources. |
| 5 | 1:14 | Docker Compose on a server | `sudo mkdir -p /srv/forgia/backups`; `cp .env.example .env`; `cat .env`: `FORGIA_API_TOKEN`, `FORGIA_BASE_DOMAIN=odoo.example.com`, `FORGIA_CERT_RESOLVER=le`, `FORGIA_PG_PASSWORD`, `FORGIA_DATABASE_URL=sqlite:////srv/forgia/forgia.db`, `ACME_EMAIL=you@example.com`, `FORGIA_HTTP_PORT=80`, `FORGIA_HTTPS_PORT=443`; `dig +short test.odoo.example.com` → `203.0.113.10` (wildcard DNS); `docker compose up -d --build` → 5/5 Started (traefik, postgres, api, mailpit, adminer); comment `# console: https://console.odoo.example.com (Let's Encrypt)`; `docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build` → 4/4 Started, `Console: http://localhost:8000`, `Instances: http://project.forgia.localhost` | On a server with Docker: wildcard DNS record, copy .env.example to .env, and set token, domain, passwords and ACME email. Run docker compose up for HTTPS on 80/443, or add docker-compose.local.yml: console on 8000, instances on project.forgia.localhost. |
| 6 | 1:38 | The console after install | Real Forgia console, **System → Status**: free disk / memory / load / **Containers 6 / 6 running**; container list `forgia-api` (forgia-backend-api), `forgia-postgres` (postgres:16), `forgia-traefik` (traefik:v3.6), `forgia-mailpit`, `forgia-acme-erp-main-b28b7a`, `forgia-acme-erp-feature-invoicing-5c2226` with running tags and Log; then **← Projects** → card `acme-erp` (Production Succeeded, Odoo 19.0 Community, acme/odoo-addons, 2 branches) → branch `main`: address `acme-erp.192-168-1-10.sslip.io:8080`, **Rebuild** button, sidebar with `feature/invoicing` | In the console, System, Status shows Traefik, Postgres, the API, Mailpit and the instances. At home GitHub cannot reach the NAS: press Rebuild after a push; for sslip.io add a router DNS exception, and open ports 8000 and 8080. |
| 7 | 1:54 | Next episode | End card: Ep. 15 Advanced backups, forgiash.com/video.html, github.com/Forgiash/Forgia | Next: advanced backups with S3 and SFTP, retention and a restore test. |
| 8 | 2:00 | Links | End card (same) | Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: the terminal scenes are a browser-rendered terminal (`tools/ep14_terminal.html`) showing the requirements, the steps of `install-nas.sh` and `docker compose` output in English (the real script prints Italian lines; the commands, `.env` variables, port mappings, volume names and paths match the real `install-nas.sh`, `docker-compose.nas.yml`, `docker-compose.yml`, `docker-compose.local.yml` and `.env.example` in the repository). The console scene is the real Forgia UI (`tools/demo_ep14_server.py` runs the simulated backend with the NAS configuration: sslip.io base domain `192-168-1-10.sslip.io`, plain HTTP, public port 8080, production workers 0, and a simulated `forgia-mailpit` container so the Status list shows the whole NAS stack). `tools/reset_ep14.py` creates `acme-erp` with `main` and `feature/invoicing`, clears the audit log, creates the admin user `demo` (session token in `_work/ep14_session_token.txt`) and writes ids to `_work/ep14_demo.json`.

---

## YouTube metadata (English)

**Title**
```
Forgia on a Synology NAS or with Docker Compose: requirements, ports 8000/8080, volumes and .env | Open source Odoo hosting
```

**Description**
```
In this fourteenth episode we install Forgia on a Synology NAS (or any Linux box with Docker) and look at what the Docker Compose setup needs. Requirements: x86_64 or 64-bit ARM, Docker with the Compose plugin, at least 4 GB of RAM for a few instances. On a NAS ports 80 and 443 stay with DSM: Forgia uses 8000 for the console and API, 8080 for the Odoo instances and 2222 for the SSH gate. We see the steps: install Container Manager, enable SSH, upload forgia.tar.gz, run install-nas.sh as root; the script checks the system, creates the data folder and a .env with a random token and password, starts docker-compose.nas.yml, waits for the console and pulls the Odoo image. We inspect .env (sslip.io base domain with the dashed NAS IP, no HTTPS, ports 8000 and 8080, data folder, SQLite, production workers 0), docker compose ps (published ports), docker volume ls (Postgres, Mailpit and one volume per instance) and the data folder (platform database, backups, sources, certificates). Then the variant for a server that already runs Docker: wildcard DNS record, cp .env.example .env, docker compose up for HTTPS on 80/443 with Let's Encrypt, or the local docker-compose.local.yml for a test on port 8000. Finally the console in NAS configuration: System > Status lists Traefik, Postgres, API, Mailpit and the instances, and the project shows the sslip.io:8080 address; from home GitHub cannot reach the NAS, so press Rebuild after a push, allow sslip.io in the router DNS if instances do not open, and open ports 8000 and 8080 in the DSM firewall.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server or NAS.

⏱ Chapters
00:00 Intro and requirements
00:29 Installing on a Synology NAS
00:56 Ports, .env and volumes
01:14 Docker Compose on a server
01:38 The console after install
01:54 Next steps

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
🎬 Episode 10 — Standby server and promote: https://forgiash.com/en/videos.html#ep10
🎬 Episode 11 — API and automation: https://forgiash.com/en/videos.html#ep11
🎬 Episode 12 — Forgia vs Odoo.sh: https://forgiash.com/en/videos.html#ep12
🎬 Episode 13 — Custom domains and HTTPS: https://forgiash.com/en/videos.html#ep13

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #Synology #NAS #DockerCompose #OdooERP
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Synology NAS, Container Manager, Docker Compose, NAS hosting, Odoo on NAS, Docker volumes, ports, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep14-nas-docker-compose.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia application running locally in simulated mode with demo data; the terminal scenes show in English the steps and outputs of the real `install-nas.sh` and Docker Compose files (the script itself prints Italian lines). IPs, tokens and passwords are demo values.
