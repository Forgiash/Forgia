# Forgia: managed hosting for Odoo

[Italiano](README.it.md) · **English**

Backend of an Odoo.sh / EasyInstance-style platform: it creates Odoo instances in Docker
containers, connects them to a GitHub repository, rebuilds them on every push, runs production,
staging and development, and takes care of backups and restores.

Forgia is a self-hosted replacement for Odoo.sh: it runs on your own server or NAS, with your own
backups and your own data.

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

Every push to a new branch creates a development branch automatically. To promote a branch to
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

You need a Linux VPS with a public IP and ports 22, 80 and 443 open. From your computer:

```bash
scp forgia.tar.gz root@VPS-IP:/root/
ssh root@VPS-IP
tar xzf forgia.tar.gz && cd forgia-backend
sh install-vps.sh you@email.com
```

Without a domain of your own, the script uses `<dashed-ip>.sslip.io`, with a valid HTTPS
certificate. To use your own domain, pass it as the second argument and create the wildcard DNS
record first (see below). At the end the script prints the console address and the token.

## Manual installation on a server

Requirements: a Linux server with Docker (at least 4 GB of RAM for a few instances) and a domain.

1. **DNS:** create a wildcard record `*.odoo.yourdomain.com` pointing to the server IP.
2. **Configuration:**
   ```bash
   sudo mkdir -p /srv/forgia/backups
   cp .env.example .env   # then change token, domain, password and email
   ```
3. **Start:**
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
3. With File Station upload `forgia.tar.gz` into the `docker` shared folder.
4. From your computer open a terminal and run:
   ```bash
   ssh youruser@NAS-IP
   cd /volume1/docker && tar xzf forgia.tar.gz && cd forgia-backend
   sudo sh install-nas.sh
   ```
   The script checks the NAS, creates `.env` with a random token and password, builds and starts
   the containers and at the end prints the console address and the token.
5. Open `http://NAS-IP:8000` and sign in with the token.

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

## Main API

All calls require `Authorization: Bearer <FORGIA_API_TOKEN>`.

| Method | Path | Use |
|---|---|---|
| GET/POST | `/api/projects` | list and create projects |
| GET/PATCH/DELETE | `/api/projects/{id}` | detail, change (version, repository...), delete |
| POST | `/api/projects/{id}/branches` | new branch (`dev` or `staging`) |
| PATCH/DELETE | `/api/branches/{id}` | change type, `refresh_from_prod`, delete |
| POST | `/api/branches/{id}/builds` | rebuild |
| POST | `/api/branches/{id}/merge` | promote the branch to production |
| GET | `/api/branches/{id}/builds` · `/api/builds/{id}` | build history and log |
| GET | `/api/branches/{id}/logs` · `/metrics` | Odoo server log, CPU and memory |
| GET/POST | `/api/projects/{id}/backups` | list and take a manual backup |
| POST | `/api/backups/{id}/restore` | restore (also into another branch, e.g. staging) |
| WS | `/api/ws/builds/{id}?token=` | build log in real time |
| WS | `/api/ws/branches/{id}/shell?token=` | commands inside the branch container |

Production backups are **automatic every day** (after `FORGIA_BACKUP_HOUR`), plus one before
every deploy. They are kept for `FORGIA_BACKUP_RETENTION_DAYS` days; manual ones are never
deleted.

## Odoo Enterprise

Enterprise modules are not included: you need an Odoo subscription and access to their
repository. Put the modules in `/srv/forgia/enterprise/<version>` (e.g. `18.0/`), set
`FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise` and create the project with
`"edition":"enterprise"`.

## Before going to production

- **Security:** the API has access to the Docker socket, so whoever has the token controls the
  server. Use a long token, keep the API behind HTTPS and, if you can, limit the IPs that can
  reach it. The shell runs commands inside the Odoo containers.
- **One server only:** all instances run on the same machine with a single Postgres. Many
  customers need more nodes and a separate (for example managed) Postgres.
- **Backups off the server:** copy `/srv/forgia/backups` somewhere else regularly (S3, another
  server...). A backup on the same machine does not protect you from a disk failure.
- **Platform data:** by default it lives in SQLite (`/srv/forgia/forgia.db`). For more safety use
  Postgres: `FORGIA_DATABASE_URL=postgresql+psycopg://...`.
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
tests/         end-to-end tests in simulated mode
```

## Documentation

Two complete user manuals are in `docs/`:

- `docs/Forgia-Manual-EN.pdf` — English, 37 pages
- `docs/Forgia-Manuale-IT.pdf` — Italian, 37 pages

They cover installation on a VPS, a NAS and locally, projects and branches, builds and logs,
backup and restore (including the import from Odoo.sh), monitoring, security and the full API
reference.
