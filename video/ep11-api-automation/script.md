# Forgia Tutorial — Episode 11: API and automation

- **Video**: `ep11-api-automation.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:41, ~3,9 MB
- **Subtitles** (16 cues each, `tools/make_srt_ep11.py`): `ep11-api-automation.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep11` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console on `127.0.0.1:8000`, simulated runtime, demo project `acme-erp` on Odoo 19.0 with `main`, `staging/invoicing`, `feature/invoicing`; API terminal on the same origin; `/docs` Swagger UI; signed in as `demo` for the console scenes, emergency token for the API calls)
- **Source**: `tools/make_vo_ep11.py`, `tools/demo_ep11_server.py`, `tools/reset_ep11.py`, `tools/ep11_terminal.html`, `tools/recorder/record_ep11.mjs`, `tools/assemble_ep11.py`, `tools/make_srt_ep11.py`

## Storyboard

| # | Time | Scene | On screen (real API calls and console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "One REST API, script it all." + mock API card (GET /api/projects 200, POST /api/branches/4/builds 202, WS /api/ws/builds/5 streaming, WS /api/ws/branches/3/shell exit 0) | In this episode: the Forgia API, and how to automate it. We'll list projects, create a branch, start a build, follow its log over a WebSocket and run a command in the branch shell. |
| 2 | 0:12 | Authentication | API terminal (`api — bash · curl · WebSocket`): `export API=http://127.0.0.1:8000/api`, `export TOKEN=$(cat ~/.forgia_token)`, comment `# every request: Authorization: Bearer $TOKEN` | Everything the console does goes through a REST API; each request carries an Authorization header with the emergency token, or with a session token from the login endpoint. |
| 3 | 0:21 | List projects | `curl -s $API/projects -H "Authorization: Bearer $TOKEN"` → JSON with `acme-erp`, `odoo_version: 19.0`, `repository: acme/odoo-addons` and the branches `main` (prod), `staging/invoicing` (staging), `feature/invoicing` (dev) | Here we list the projects: one GET call returns acme-erp and its branches. |
| 4 | 0:28 | Create a branch | `curl -s -X POST $API/projects/1/branches -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"name":"feature/api","stage":"dev"}'` → `{ "id": 4, "name": "feature/api", "stage": "dev", "url": "http://acme-erp-feature-api.forgia.localhost", "last_build": { "id": 4, "status": "queued", "trigger": "create" } }` | Now we create a development branch with a POST request: Forgia queues its build and answers at once with the new branch. |
| 5 | 0:34 | Other endpoints | Terminal comments: `# rebuild  POST /branches/4/builds`, `# backup   POST /projects/1/backups`, `# promote  POST /branches/4/merge` | The same endpoints can rebuild a branch, take a backup, restore it or promote to production. |
| 6 | 0:40 | Interactive documentation | `/docs` Swagger UI: **Forgia 0.1.0 OpenAPI 3.1**, **Authorize** button, the endpoint list scrolling (GET /api/projects List Projects, POST /api/branches/{bid}/builds Rebuild, GET /api/branches/{bid}/builds List Builds, …) | And every endpoint is documented at docs of your installation, where you can try it out. |
| 7 | 0:46 | Rebuild via API | `curl -s -X POST $API/branches/4/builds -H "Authorization: Bearer $TOKEN"` → `{ "id": 5, "branch_id": 4, "trigger": "manual", "status": "queued" }` | To rebuild a branch, POST to its builds endpoint: the answer is a queued build, and the work goes on in the background. |
| 8 | 0:53 | Build log over WebSocket | `websocat "ws://127.0.0.1:8000/api/ws/builds/5?token=$TOKEN"`: the real log streams line by line (`Project acme-erp · branch feature/api (dev) · Odoo 19.0 Community`, checkout, modules, `Development: new database with demo data`, Odoo `-i base --with-demo`, `Service started: http://acme-erp-feature-api.forgia.localhost`, mail catcher, `Build finished: success`), then `-- WebSocket closed` and `build 5 · success · manual` | Opening the WebSocket of the build, with the token in the query string, sends the log produced so far, then every new line live, until the build ends. |
| 9 | 1:01 | No polling | End of the streamed log, cursor on the final lines | No polling needed: it is the same stream the console shows. |
| 10 | 1:06 | Branch shell WebSocket | `websocat "ws://127.0.0.1:8000/api/ws/branches/3/shell?token=$TOKEN"` → `connected: /api/ws/branches/3/shell` | The API also has a WebSocket for the branch shell: send one command per message and read the exit code and the output. |
| 11 | 1:13 | Commands in the shell | `odoo --version` → `{"cmd":"odoo --version","exit_code":0,"output":"Odoo Server 19.0\n"}`; `psql -c "select count(*) from res_users"` → `{"cmd":"psql -c \"select count(*) from res_users\"","exit_code":0,"output":"4\n"}` | Here the Odoo version and a psql query run inside the branch container. |
| 12 | 1:19 | Console: the new branch and its build | Console on `acme-erp` / `feature/api` (Development), sidebar with `staging/invoicing` and `feature/invoicing`, **Build log** tab: `Build 5 · Succeeded · manual rebuild · 13 lines` with the same log lines (checkout, `Development: new database with demo data`, Odoo `-i base`, `Service started`, `Build finished: success`) | Back in the console, the new branch and its build are here, with the same log lines. |
| 13 | 1:24 | Activity log | **System → Activity**: rows for `emergency token · Admin`: `Shell command · acme-erp/feature/invoicing · psql -c "select count(*) from res_users"`, `Shell command · odoo --version`, `Rebuild · acme-erp/feature/api`, `Branch created · acme-erp/feature/api · dev`, then `demo · Admin · Signed in · password` | The token's actions are in the activity log, like every other change. |
| 14 | 1:29 | Next steps | End card: Ep. 12 Forgia vs Odoo.sh, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: Forgia compared with Odoo.sh. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: `tools/demo_ep11_server.py` runs the real simulated Forgia backend: it translates the Italian build-log lines into English (as Episode 8), slows a few steps so the build log streamed over the WebSocket is visible line by line, and returns realistic English output for the demo shell commands (`odoo --version`, a `psql` query). The API terminal (`tools/ep11_terminal.html`, served from the console origin in the recording) is a recording of real HTTP and WebSocket calls to this backend: the commands are shown in curl and websocat form, and every response and log line comes from the real API endpoints (`GET /api/projects`, `POST /api/projects/1/branches`, `POST /api/branches/4/builds`, `/api/ws/builds/5`, `/api/ws/branches/3/shell`); the token comes from the `~/.forgia_token` demo file, and the documentation page is the real Swagger UI on `/docs`. `tools/reset_ep11.py` recreates `acme-erp` with `main`, `staging/invoicing` and `feature/invoicing`, clears the activity log, creates the admin user `demo` (session token in `_work/ep11_session_token.txt`) and writes the API token and ids to `_work/ep11_demo.json`.

---

## YouTube metadata (English)

**Title**
```
Forgia API and automation: REST endpoints, token, build log over WebSocket, branch shell | Open source Odoo hosting
```

**Description**
```
In this eleventh episode we automate Forgia through its REST API. With an Authorization: Bearer token we list the projects, create a development branch (feature/api) with a POST, see the queued build in the response, rebuild the branch and follow the build log live over the WebSocket /api/ws/builds/{id}: the server sends the log produced so far and then every new line until the build ends. We also connect to /api/ws/branches/{id}/shell, send one command per message (odoo --version, a psql query) and read the exit code and output. Every endpoint is documented in the interactive Swagger UI on /docs, and back in the console the new branch, its build log and the activity log show the same actions performed with the emergency token.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:12 Authentication and project list
00:27 Create a branch and API docs
00:46 Build log over WebSocket
01:05 Branch shell WebSocket
01:18 Console and activity log
01:28 Next steps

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

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #API #REST #WebSocket #automation
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, platform API, REST API, WebSocket, API automation, curl, bearer token, Odoo hosting, DevOps, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep11-api-automation.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the backend, the REST responses, the WebSocket streams and the Swagger UI shown are from the real Forgia application running locally in simulated mode with demo data; no real customer data appears in the video. The API terminal is a browser-rendered terminal that sends real HTTP and WebSocket requests to the local backend; the commands are shown in their curl / websocat form, the token is a demo token, and the build and shell output come from the simulated runtime.
