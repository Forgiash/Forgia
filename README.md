# Forgia: managed hosting for Odoo

[Italiano](README.it.md) · **English** · [Español](README.es.md) · [Français](README.fr.md)

**Current version: 1.2.0** · [What's new](CHANGELOG.md) · [Releases](https://github.com/Forgiash/Forgia/releases)

Backend of an Odoo.sh / EasyInstance-style platform: it creates Odoo instances in Docker
containers, connects them to a GitHub repository, rebuilds them on every push, runs production,
staging and development, and takes care of backups and restores.

Forgia is a self-hosted replacement for Odoo.sh: it runs on your own server or NAS, with your own
backups and your own data.

## Forgia and Odoo.sh compared

| Aspect | Odoo.sh | Forgia | Main differences (pros / cons) |
|---|---|---|---|
| Infrastructure and data | Cloud managed by Odoo in Google Cloud data centres (Europe: Belgium). The region is chosen at creation and cannot be changed. | Your own server with Docker: Linux VPS, Synology NAS (x86_64 or arm64) or local machine. | **Forgia pro:** full control and data sovereignty, you choose where data lives. **Forgia con:** server, network, domain and OS maintenance are on you. |
| Cost model | Two parts: Odoo Enterprise licence (Custom plan, per user per month) plus usage-based Odoo.sh hosting: workers, GB of storage, extra staging environments, optional dedicated server. | No hosting fee, nothing per worker or staging: you pay for the server you own or rent, plus a second VPS if you want a standby, and you put in the time to run it. The per-user Odoo licence is still due for Enterprise; Community needs no licence. | **Forgia pro:** fixed, predictable hosting cost, staging and workers at no extra charge. **Forgia con:** the upkeep time is yours. **Same:** the per-user Enterprise licence is paid either way. |
| Backups: location and lifetime | Production: daily, keeping 7 daily, 4 weekly and 3 monthly (up to 3 months), on 3 backup servers in different locations; monthly ones only through support. Automatic "Update" backup when a merge bumps a module version or changes the Python dependencies. Manual backups (production and staging) last 3 days, at most 5 a day. Staging manual only, development never. | Local (/srv/forgia/backups/) plus optional off-site copies to as many destinations as you like, SFTP/NAS or S3 even mixed (every backup goes to all the active ones; if one does not answer, the others still get it). Scheduled (every 6 h, 12 h, day or week; production and optionally staging) and pre-deploy before every production build, with per-project retention (14 days by default) applied on every off-site destination too. Manual backups never deleted, locally or off-site. Pre-rename backups never deleted locally, but follow retention off-site. Deleting a project leaves the backup files on the server (unless "Also delete the backups" is ticked) and the off-site copies untouched, but they leave the console: recover them by hand or remove them in System › Cleanup. | **Forgia pro:** manual backups never expire, even off-site; frequency and retention of your choice; automatic staging backups; copies on your own storage and on several destinations at once; direct import of Odoo.sh zips. **Forgia con:** geographic redundancy is yours to set up (off-site destinations); no third-party immutable copy. |
| Odoo core updates and changelog | Automatic every week on odoo, enterprise and themes (plus extra runs for urgent security fixes), production included. A development branch can pin a revision, which expires after 3 months. No list of changes. | Per Odoo version: manual, or daily or weekly (off by default). Choose whether to update Enterprise and/or the Community image and what to rebuild: nothing, development, or development and staging. Production is never rebuilt automatically. "What changed" window with the new commits grouped as Security, Bug fixes, Improvements and Other, important ones flagged. | **Forgia pro:** you decide when to catch up and see what changes before rebuilding production. **Forgia con:** security fixes arrive only when you schedule or run the update. |
| Documentation and in-app help | Docs and FAQ on odoo.com / odoo.sh. | ? button next to features and on every console page: opens the PDF manual at that feature's page, in Italian, English, Spanish or French. | **Forgia pro:** built-in contextual help in the console's language. |
| Interface language | English. | Console in Italian, English, Spanish and French, chosen from the menu at the top (the browser language the first time). | **Forgia pro:** interface and manual in four languages, Italian included. |
| Enterprise modules | Enterprise sources provided and updated by the platform; the licence is not included in the hosting price (an Odoo subscription is needed). | Downloaded from GitHub (odoo/enterprise) with the GitHub token of a project that can access the repository. | **Odoo.sh pro:** no setup. **Forgia con:** needs access to the Enterprise repository and a token. **Same:** an Odoo subscription is needed either way. |
| High availability (HA) | Live storage replication, backups on 3 servers, 24/7 monitoring, servers managed and migrated by Odoo. Not a declared active-active cluster. | Optional standby server on a second VPS: streaming replica of the database, files copied every few minutes, **Promote** button in the console. Without a standby: a single server and a single PostgreSQL shared by every instance. | **Same:** a copy of the data in another datacenter, if you connect a standby. **Odoo.sh pro:** managed failover and 24/7 monitoring. **Forgia con:** you do the promotion and the DNS change. |
| Environments and deployment | Production, staging (neutralized, with mail catcher) and development (demo data and tests), updated on every GitHub push. Staging beyond those included is paid; staging databases deleted after a month, development ones after about 3 days. | Production, neutralized staging (no scheduled actions or real payments) and development (demo data, optional tests), updated on every push via a signed GitHub webhook (HMAC SHA-256). Mail catcher (Mailpit) on staging and development: emails are read in the branch's Email tab, with the role's rules. Free staging with no set number (the server's RAM and disk are the limit); databases are never deleted automatically. Each development branch chooses which modules to install (all of the repository's or a list), whether to run tests and with which test tags. A development branch can use another Odoo version (to prepare a migration) and pin the Odoo revision for 3 months. Every branch can also answer on domains of your own, with an automatic Let's Encrypt certificate (Forgia needs ports 80 and 443). | **Same:** branch workflow, merge to production, neutralization and mail catcher. **Forgia pro:** staging at no extra charge, as long as RAM and disk allow, and persistent databases. |
| Access and security | GitHub account only (with its two-step verification); SSH to builds with a personal key. | Local username and password with two-step verification (TOTP), optional GitHub sign-in, emergency token (also for scripts). The Open button signs in to Odoo as the database administrator, like Connect on Odoo.sh, by role and in the audit log; Open as… signs in as any other user of the database (Connect as). | **Forgia pro:** collaborators don't need a GitHub account. |
| Development tools | Interactive web shell (several tabs), SSH, online editor (IDE), profiler, mail catcher, live logs (odoo, install, update, slow queries, webshell, editor), Upgrade tab. | SSH to the server (VPS or NAS) with root access: from there `docker exec -it` gives an interactive shell in any container and `psql` on every database. In the console: container shell, one non-interactive command at a time (psql preconfigured), within role limits and with every command logged; SSH for each collaborator with their own key and the role's permissions, with Odoo commands ready (`odoo-shell`, `odoo-update`, `odoo-restart`…) and every session logged; build and server logs, copied to the clipboard in one click; database browser for Forgia Admins (Adminer or pgAdmin, chosen at install); backup download; slow query log per branch with threshold, search and summary; profiler with flame graph and heaviest functions, on production too; JupyterLab online editor on development and staging branches (editable code, interactive terminal with git, notebooks with the Odoo shell) and a Restart Odoo button; test of the upgrade to a new version with Odoo's service (upgrade.odoo.com) on a development branch, with a downloadable report, then a guided switch of production to the new version (site stopped, upgrade redone on the latest data, automatic rollback if something fails). | **Forgia pro:** full root access to the server, web database browser. **Odoo.sh pro:** online editor on production too (with read-only code), multi-tab interactive web shell. **Good to know:** in Forgia, a complete upgrade with Odoo's service has not been tested live yet. |
| Audit, monitoring and API | Audit log for project Admins and webshell log; Monitor with memory, CPU, storage, HTTP requests, response times and email (older data aggregated). API: Odoo's XML-RPC only, no platform API; read-only external PostgreSQL only on dedicated hosting. | Activity log (sign-ins and failed attempts, every shell command, builds, backups, users, system) kept 1 year. CPU and memory per branch and server, requests, errors and response times per branch: per minute for 35 days, hourly for 400 days. Full REST platform API plus WebSocket (build logs and shell). | **Forgia pro:** platform API for scripts and automation, longer metrics history, log of every command. **Forgia con:** no email chart. |
| Alerts | Emails to project Admins (for example an expiring revision or an IP change). | Emails through your own SMTP server when a build, a backup, an off-site copy or an Odoo update fails, a site does not answer, the disk fills up or a certificate is about to expire; events, recipients and language of your choice (System › Notifications). | **Forgia pro:** alerts on backups, builds, sites and disk. |
| Help on the platform | Online documentation on odoo.com to look up. | **Manual assistant** in the console: questions in plain language, answers taken only from the Forgia manual in the console's language, with the cited sections opening the PDF at the right page. You choose the model: native Claude, ChatGPT, Gemini and DeepSeek APIs, aggregators like OpenRouter and OpenCode Zen/Go, free models or any OpenAI-compatible service, even an Ollama at home (System › Assistant). | **Forgia pro:** instant answers on how the platform works. **Forgia con:** it needs a key from a model provider, usually paid per use (free models have usage limits). |
| Roles and permissions | Admin, Tester, Developer per project; only Admins see settings and audit. | Same roles with the same per-stage limits, plus the Forgia Admin who manages the server, every project and the users. | **Forgia pro:** global admin level and central user management. |
| Public access and demo links | Allow public access setting: the builds page becomes public and visitors can open development builds with their logs, shell and emails. For production and staging they only see the status. | Public link for customers on development and staging: opens Odoo as the database user you choose, with expiry (1 to 90 days or none), rate limits and every opening in the audit log. Production never has a public link, and build logs stay private. | **It depends:** these are different features. Odoo.sh opens development builds to anyone who wants to inspect them; Forgia gives the customer controlled access to Odoo. |
| Odoo version lifecycle | Security fixes for about 3 years (standard support). After 3.5 years +25% on the subscription; at 6 years the version is retired and databases are blocked. | No block: keep whatever version you like, at your own risk, because once standard support ends Odoo no longer releases security fixes. With an Enterprise subscription, Odoo's 25% surcharge applies on your own server too. | **It depends:** Forgia forces no upgrade, but an unsupported version gets no security fixes. |

Odoo.sh sources: official documentation ([Branches](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/branches.html), [Settings](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/settings.html)), [pricing](https://www.odoo.sh/pricing), [FAQ](https://www.odoo.sh/faq), [standard and extended support](https://www.odoo.com/documentation/20.0/administration/standard_extended_support.html) and [Enterprise agreement](https://github.com/odoo/documentation/blob/20.0/content/legal/terms/enterprise.rst), checked in December 2026.

## How it works

```
GitHub ──push──▶ /api/webhooks/github ──▶ build ──▶ Odoo container ──▶ Traefik ──▶ https://project.domain
                                              │
                         shared Postgres ◀────┘──▶ backups in /srv/forgia/backups
```

Every **project** has a module repository and several **branches**. Every branch is an Odoo
instance with its own database, filestore and address:

| Type | Address | What happens at every build |
|---|---|---|
| Production | `project.domain` | backup, then module update (`-u`). If the update fails, the backup and the previous code are restored automatically |
| Staging | `project-branch.domain` | at the first build (or on request) a copy of the production database, **neutralised** (no email, cron or real payments), then module update |
| Development | `project-branch.domain` | a new database with demo data, installation of the repository modules, automated tests |

Every push to a new branch creates a development branch automatically. For each development branch you choose the database between builds: new with demo data (as on Odoo.sh), kept with only the module update, or a neutralized copy of production that then stays (`dev_db`: `new`, `keep`, `prod`). Git submodules are fetched at every build; private ones on GitHub with the project's token (which must also reach their repositories), like Odoo.sh's deploy key. As on Odoo.sh, each build's result appears on GitHub next to the commit (token permission "Commit statuses: read and write", can be switched off in the project settings), and the "Check the webhook" button checks, pings and fixes the repository's webhook ("Webhooks: read and write" permission). To promote a branch to
production use `POST /api/branches/{id}/merge`, which merges on GitHub and starts the deploy, as
on Odoo.sh.

A build ends as `success`, `warning` (Odoo started but the log contains errors, for example
failed tests) or `failed`.

## Try it right away, without Docker

The simulated mode fakes containers and databases: it is useful to develop the interface or to
try the API.

```bash
pip install -r requirements-dev.txt
FORGIA_RUNTIME=fake FORGIA_API_TOKEN=prova FORGIA_DATA_DIR=./data FORGIA_CERT_RESOLVER= \
  uvicorn app.main:app --reload
```

The console opens on http://localhost:8000 (token `prova`); the API documentation on
http://localhost:8000/docs. To run the tests: `pytest -q`.

## One-command install on a VPS (e.g. Aruba Cloud)

You need a Linux VPS with a public IP and ports 22, 80 and 443 open. Sign in to the
server and run these commands, which download Forgia from GitHub and install it:

```bash
ssh root@VPS-IP
mkdir -p forgia-backend
curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
  | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
cd forgia-backend
sh install-vps.sh you@email.com
```

Without a domain of your own, the script uses `<dashed-ip>.sslip.io`, with a valid HTTPS
certificate. To use your own domain, add `--dominio=odoo.yourdomain.com` after the email and
create the wildcard DNS record first (see below). At the end the script prints the console address and the token.

The ports are 80 and 443 by default; choose others with `--porta-http=` and `--porta-https=` (the script remembers them). Let's Encrypt always calls the public port 80: with another HTTP port the certificate is Forgia's private one, unless port 80 is forwarded to it (`--certificato=le`). See the manual, 2.6.

## Manual installation on a server

Requirements: a Linux server with Docker (at least 4 GB of RAM for a few instances) and a domain.

1. **DNS:** create a wildcard record `*.odoo.yourdomain.com` pointing to the server IP.
2. **Download:** download Forgia from GitHub:
   ```bash
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   ```
3. **Configuration:**
   ```bash
   sudo mkdir -p /srv/forgia/backups
   cp .env.example .env   # then change token, domain, password and email
   ```
4. **Start:**
   ```bash
   docker compose up -d --build
   ```
   The console (interface + API) answers on `https://console.odoo.yourdomain.com`: sign in with
   the value of `FORGIA_API_TOKEN`. Traefik obtains the HTTPS certificates from Let's Encrypt.

To try it on your computer without HTTPS: in `.env` set
`FORGIA_BASE_DOMAIN=forgia.localhost` and leave `FORGIA_CERT_RESOLVER` empty, then
`docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build`.
The API is on http://localhost:8000 and the instances on http://projectname.forgia.localhost.

## Synology NAS install (home network)

It works on Synology with an x86_64 or 64-bit ARM processor and at least 4 GB of RAM. Ports 80
and 443 stay with DSM: Forgia uses **8000** for the console and **8080** for the Odoo instances.

1. In DSM, install **Container Manager** from Package Center.
2. Still in DSM, open Control Panel → Terminal and SNMP and enable **SSH**. The user you sign in
   with must be an administrator.
3. From your computer open a terminal and run:
   ```bash
   ssh youruser@NAS-IP
   cd /volume1/docker
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   sudo sh install-nas.sh
   ```
   The script checks the NAS, creates `.env` with a random token and password, builds and starts
   the containers and at the end prints the console address and the token.
4. Open `http://NAS-IP:8000` and sign in with the token.

Instances answer on `http://<project>.<dashed-ip>.sslip.io:8080`, for example
`http://acme.192-168-1-10.sslip.io:8080`. sslip.io is a public DNS that answers with the IP
written in the name, so there is nothing to configure.

**If the instances do not open:** some routers (FRITZ!Box for example) block public names that
point to home addresses: it is called DNS rebinding protection. In the router DNS settings add
`sslip.io` to the exceptions. Alternatively, on the computer add one line per instance to the
hosts file, for example `192.168.1.10 acme.192-168-1-10.sslip.io`.

**Worth knowing on a NAS:**
- **Pushes from GitHub:** GitHub cannot reach a NAS at home, so pushes do not start builds by
  themselves. After a push press "Rebuild" in the console.
- **Performance:** production runs without workers (`FORGIA_PROD_WORKERS=0`) to save memory. With
  4 GB keep two or three instances running at most and delete the development branches you do
  not use.
- **Firewall:** if the DSM firewall is on, open ports 8000 and 8080 for the local network.
- **Useful commands**, from the `forgia-backend` folder:
  - logs: `sudo docker compose -f docker-compose.nas.yml logs -f api`
  - stop: `sudo docker compose -f docker-compose.nas.yml down`
  - restart after an update: `sudo sh install-nas.sh`

## First project

```bash
TOKEN=your-token; API=https://console.odoo.yourdomain.com/api

# create the project: the production build starts right away (main branch)
curl -X POST $API/projects -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"acme-erp","repo":"acme/odoo-addons","odoo_version":"18.0","git_token":"ghp_..."}'
```

The response contains `webhook_secret`. On GitHub open the repository and go to
**Settings → Webhooks → Add webhook**, then set:

- Payload URL: `https://console.odoo.yourdomain.com/api/webhooks/github`
- Content type: `application/json`
- Secret: the value of `webhook_secret`
- Events: `push` only

From that moment every push starts a build. The `git_token` is needed for private repositories and
for merging into production. Use a "fine-grained" token with *Contents: read and write* on that
repository only.

No repository yet? Add `"create_repo": true` (and `"repo_private": false` if you want it public): Forgia creates it on GitHub with a first commit, the production branch and the push webhook already set up, so the steps above are not needed. In the console it is the **Create the repository on GitHub** box of a new project. The token must be able to create repositories: classic `repo` scope, or fine-grained with write access to *Administration*, *Contents* and *Webhooks*. Details in section 4.1 of the manual.

## Main API

All calls require `Authorization: Bearer <FORGIA_API_TOKEN>`.

| Method | Path | Use |
|---|---|---|
| GET/POST | `/api/projects` | list and create projects |
| GET/PATCH/DELETE | `/api/projects/{id}` | detail, change (version, repository...), delete |
| POST | `/api/projects/{id}/branches` | new branch (`dev` or `staging`) |
| PATCH/DELETE | `/api/branches/{id}` | change type, `refresh_from_prod`, development modules and tests (`install_mode`, `install_modules`, `test_mode`, `test_tags`), custom domains (`domains`), development Odoo version and revision (`odoo_version`, `pin_odoo`), delete |
| POST | `/api/branches/{id}/builds` | rebuild |
| POST | `/api/branches/{id}/merge` | promote the branch to production |
| GET | `/api/projects/{id}/webhook` | check of the project's GitHub webhook |
| POST | `/api/projects/{id}/webhook/ping` · `/webhook/fix` | webhook ping; fix or creation with Forgia's address and secret |
| POST | `/api/branches/{id}/upgrade` | test the upgrade of production to the branch's version with Odoo's service (optional `{"contract": ...}`), like Odoo.sh's Upgrade tab |
| GET | `/api/builds/{id}/upgrade-report` | upgrade report |
| POST | `/api/branches/{id}/upgrade-production` | moves production to the tested development branch's version and code (`{"confirm": "<project name>", "contract": ...}`), with automatic rollback |
| POST | `/api/branches/{id}/connect` | open Odoo already signed in as administrator, or as the user in `{"login": ...}` (one-minute link, like Connect / Connect as on Odoo.sh) |
| POST | `/api/branches/{id}/connect/warm` | prepares the Odoo session in the background and loads its interface, so Open is immediate (the session is made without odoo shell) |
| GET | `/api/branches/{id}/domains/check` | where the branch's custom domains point in the DNS |
| GET | `/api/branches/{id}/odoo-users` | active users of the database, for Open as… |
| GET / PUT | `/api/branches/{id}/public` | public link for clients: status, turning on (`enabled`, `login`, `days`, `new_link`) |
| GET | `/api/branches/{id}/builds` · `/api/builds/{id}` | build history and log |
| GET | `/api/branches/{id}/logs` · `/metrics` | Odoo server log, CPU and memory |
| GET | `/api/branches/{id}/metrics/history` | history of CPU, memory, requests, errors and response times |
| POST | `/api/branches/{id}/ide` | starts the online editor of a development or staging branch (the first time it prepares the image: ask again while `state` is `preparing`); once it runs, returns the one-minute link that opens JupyterLab. `GET` gives the state, `DELETE` closes it |
| POST | `/api/branches/{id}/restart` | restarts the branch's Odoo as it is, to read the Python code changed in the editor again |
| GET | `/api/branches/{id}/slow-queries` | slow queries of the branch's database and summary (`hours` 1 to 168); threshold with `PATCH /api/branches/{id}` and `slow_ms` (0 = off) |
| GET / POST | `/api/branches/{id}/profiles`, `/profiles/stop` | profiler recordings: list, start (`seconds` 5 to 300), stop; `/{n}` gives the graph, `/{n}/raw` the file for speedscope, `DELETE` removes it |
| GET/POST | `/api/projects/{id}/backups` | list and take a manual backup |
| POST | `/api/backups/{id}/restore` | restore (also into another branch, e.g. staging) |
| WS | `/api/ws/builds/{id}?token=` | build log in real time |
| GET/PUT | `/api/system/notify` | email notifications (Forgia Admins) |
| POST | `/api/system/notify/test` | send a test email |
| POST | `/api/assistant/ask` | question to the manual assistant: answer and cited sections |
| GET/PUT | `/api/system/assistant` | the assistant's provider, keys, addresses and models (Forgia Admins) |
| GET | `/api/system/assistant/models?provider=…` | a provider's model catalogue (Forgia Admins) |
| GET/POST/DELETE | `/api/system/register` | optional registration for updates: status, sending with consent, withdrawal (Forgia Admins) |
| POST | `/api/system/register/skip` | `later` (again in 30 days) or `never` |
| GET | `/api/ssh` | SSH for collaborators: on or off, port, server fingerprint |
| GET/POST/DELETE | `/api/auth/ssh-keys` · `/api/auth/ssh-keys/{id}` | your own account's SSH keys |
| POST | `/api/auth/ssh-keys/github` | imports the public keys of the linked GitHub account |
| WS | `/api/ws/branches/{id}/shell?token=` | commands inside the branch container |

Production backups are **automatic every day** (after `FORGIA_BACKUP_HOUR`), plus one before
every deploy. They are kept for `FORGIA_BACKUP_RETENTION_DAYS` days; manual ones are never
deleted.

## SSH access for collaborators

As on Odoo.sh, every collaborator enters a branch's container over SSH with **their own key** and **the permissions of their role** (Admins everywhere, Testers on development and staging, Developers on development): a real shell, with interactive programs. Public keys are added in **Your account** (or imported from the linked GitHub account); the command to copy is in the branch's **Shell** tab:

```
ssh -p 2222 forgia-acme-feat-1a2b@console.yourdomain.com
ssh -p 2222 forgia-acme-feat-1a2b@console.yourdomain.com odoo-update my_module
```

Ready commands: `odoo-shell`, `odoo-update` and `odoo-install` MODULES, `odoo-restart`, `odoo-test` (development only), `odoo-log`, `psql`. Keys only, no passwords, port forwarding or SFTP; every session goes in the activity log and Forgia checks user and role again every 30 seconds. The port (2222 by default) is chosen with `--porta-ssh=N` or turned off with `--porta-ssh=no`; if the VPS provider has a firewall of its own, open it there too. Details in section 6.14 of the manual.

## Public link for clients

To let a client try a demo without giving them an account: in the **Branch** tab of a development or staging branch, a project Admin turns on **Public link for clients** and chooses the Odoo user the visitor becomes and the expiry (1, 7, 30, 90 days or none). The link, like `https://<branch>/__forgia/connect/demo/<code>`, opens Odoo already signed in; **New link** invalidates the previous one. Production never has a public link, every opening goes in the activity log with the visitor's IP, and at most 20 openings every 10 minutes are allowed. Use an Odoo user with few permissions: staging holds a neutralized copy of real data. Details in section 6.15 of the manual.

## Odoo Enterprise

Enterprise modules are not included: you need an Odoo subscription and access to their
repository. Put the modules in `/srv/forgia/enterprise/<version>` (e.g. `18.0/`), set
`FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise` and create the project with
`"edition":"enterprise"`.

## Console themes

At the top, next to the language, you choose the colour theme: **automatic** (light or dark like the system), **dark**, **light**, **midnight blue** or **sky blue**. The choice stays in the browser and applies at once; on a phone the selector is in **Your account**. Details in section 1.8 of the manual.

## Manual assistant

The speech bubble button at the top of the console opens an assistant that answers questions about Forgia using **only the manual**, in the console's language, and cites the sections the answer comes from (one click opens the PDF at the right page). Forgia looks for the sections closest to the question and sends the model only those, the question and the last turns: never project, branch, log or database data.

The model comes from a service of your choice, which a Forgia Admin sets in System › Assistant: [OpenRouter](https://openrouter.ai) (one key for hundreds of models, free ones too, with `:free` in their name), the native APIs of Anthropic (Claude), OpenAI (ChatGPT), Google Gemini (with a free tier) and DeepSeek, the OpenCode Zen and OpenCode Go aggregators, or any OpenAI-compatible service at an address of your choice (Groq, Mistral, Together, an Ollama or LM Studio on your network). Each provider keeps its own key, model and address, so you can switch between them without typing them again; the model is picked from a catalogue with a filter and, where the provider publishes them, prices. Defaults: `~anthropic/claude-sonnet-latest` on OpenRouter, `claude-opus-5-5` on Anthropic. Everything can be changed at any time without touching the code; with no key the assistant is off. Details in section 8.12 of the manual.

## Registration for updates

At an Admin's first sign-in the console offers, once, **Register to receive updates**: email (required), name and company (optional) and an explicit privacy consent. You can answer **Later** (asked again after 30 days) or **Don't ask again**. Without the consent nothing is sent: Forgia sends a single request, when you press Register, with exactly the data in the form and the console language, never information about the server, the projects or the users. The data goes to Forgia's author through [Formspree](https://formspree.io) and is used only for emails about new versions and news. System › Registration shows the status and lets you withdraw the consent: Forgia sends the deletion request and removes the data from the server. The address is `FORGIA_REGISTER_URL` in the `.env` file; empty, registration is off. Details in section 8.13 of the manual.

## Standby server

A second VPS, ideally in another datacenter, keeps an up-to-date copy of everything and is ready to take over from the primary server.

- **Database:** Postgres streaming replication over an SSH tunnel; the Postgres port stays closed to the Internet.
- **Files:** every 2 to 60 minutes (set in the console) the standby copies with rsync the Forgia folder, the console database and every instance's attachments.
- **Restricted key:** the standby's SSH key can only read those folders, open the tunnel and report its status.
- **Installation:** in System → Standby server enter the new VPS's IP and root password (or paste an SSH key) and press **Install the standby**. The console logs in once with the password, adds its own SSH key and then uses only that: the password is not saved. After a Forgia update press **Update the standby**. The PC script `installa-riserva.cmd`, with a connection code valid for 24 hours, is still available.
- **Promotion:** if the primary goes down, press **Promote** in the standby's console (or run `promuovi-riserva.cmd`). Within minutes the standby isolates the old primary if it answers, promotes Postgres and restarts every instance; then you point the DNS to its IP.

You need your own domain with a low TTL (60-300 seconds): with sslip.io the address contains the IP and changes for everyone after a promotion. Details in section 8.10 of the manual.

## Before going to production

- **Security:** the API has access to the Docker socket, so whoever has the token controls the
  server. Use a long token, keep the API behind HTTPS and, if you can, limit the IPs that can
  reach it. The shell runs commands inside the Odoo containers.
- **One server only:** all instances run on the same machine with a single Postgres. Many
  customers need more nodes and a separate (for example managed) Postgres.
- **Backups off the server:** in the console's Project tab add one or more off-site destinations
  (NAS via SFTP, S3 storage), with no limit on their number: every backup is copied to all of them. A backup on the same machine does not protect you from a disk failure.
- **Platform data:** by default it lives in SQLite (`/srv/forgia/forgia.db`). For more safety use
  Postgres: `FORGIA_DATABASE_URL=postgresql+psycopg://...`.
- **Notifications:** in System › Notifications set an SMTP server and the recipients, so that a
  failed build, backup or off-site copy, a site that does not answer or a disk almost full does not go unnoticed. If the whole VPS goes down Forgia cannot write to you: add an external check, for example UptimeRobot (manual, 8.11).
- **Forgia updates:** installing an update restarts Forgia. Running or queued builds are cut short, but the newest one of each branch (a push or Rebuild) starts again by itself, once. Restores, imports and upgrades must be started again by hand.
- **Users:** there is a single administrator token. Multiple accounts, roles and billing are the
  next step.

## Layout

`web/index.html` is the console: it is served by the backend on the same address as the API.
Opened on its own, without a server, it starts in demo mode with simulated data.

```
app/
  main.py      startup, tables, backup scheduler
  api.py       REST API and websocket
  webhooks.py  GitHub webhook (HMAC signature, push → build)
  builder.py   build pipeline for production / staging / development
  odoo.py      Odoo commands, volumes, Traefik labels
  backups.py   database dump + filestore, restore, daily backups
  runtime.py   real or simulated Docker
  gitops.py    clone / fetch / checkout
  standby.py   standby server: install, status, pairing code, promotion
  notify.py    email notifications (failed builds, backups, off-site copies, updates)
  watch.py     alerts on sites that do not answer, a disk almost full and certificates
  assistant.py manual assistant (section search, models from several providers)
  register.py  optional registration for updates (only with consent)
  sshgate.py   SSH for collaborators (keys, roles, ready Odoo commands)
  version.py   version number (the console shows it next to the logo)
tests/         end-to-end tests in simulated mode
```

## Documentation

Four complete user manuals, 64-69 pages each, are in `docs/`:

- `docs/Forgia-Manual-EN.pdf` — English
- `docs/Forgia-Manuale-IT.pdf` — Italian
- `docs/Forgia-Manual-ES.pdf` — Spanish
- `docs/Forgia-Manuel-FR.pdf` — French

They cover installation on a VPS, a NAS and locally, projects and branches, builds and logs,
backup and restore (including the import from Odoo.sh), monitoring, security and the full API
reference.

## License

Forgia is free software, released under the **GNU Affero General Public License v3.0 only**
(AGPL-3.0-only), © 2026 Maurizio Girometti: the full text is in [`LICENSE`](LICENSE) and every source file carries an
`SPDX-License-Identifier` header.

In practice:

- you can use Forgia for free, for yourself or for your clients, change it and redistribute it;
- if you distribute a modified version, or let other people use it over the network (for example
  as a hosting service), you must offer them its source code under the same license;
- Forgia comes with no warranty.

Odoo is not part of Forgia. **Odoo Community** is released by Odoo S.A. under the LGPLv3 and
Forgia only runs it in separate containers, using the official images. **Odoo Enterprise** is
proprietary software of Odoo S.A.: its modules are not included in this repository and are not
distributed with Forgia. Forgia downloads them only on your own server, with your own GitHub
token, and using them requires a valid Odoo Enterprise subscription.
