nav: Install Odoo on a VPS with Docker
title: How to install Odoo on a VPS with Docker: full guide
description: Install Odoo 19 on an Ubuntu VPS with Docker Compose, PostgreSQL and automatic HTTPS: requirements, ready-made files, tested commands and common errors.
keywords: install Odoo VPS, Odoo Docker, Odoo docker compose, Odoo 19 Ubuntu, Odoo HTTPS
h1: Install Odoo on a VPS with Docker.
intro: From an empty VPS to Odoo 19 with PostgreSQL and HTTPS. First by hand with Docker Compose, then with Forgia if you also need staging, deploys from GitHub and backups.

## What you need
- A VPS with Ubuntu 24.04, root access and a public IP. For a single instance start with 2 CPUs, 4 GB of RAM and 40 GB of disk; 4 CPUs, 8 GB and 80 GB are comfortable.
- A domain name, for example `odoo.tuodominio.it`, with a DNS A record pointing to the IP of the VPS. Create it first: the HTTPS certificate needs it.
- Ports 22, 80 and 443 open, also in your provider's firewall panel if there is one.

> note Community or Enterprise? | The official Docker image contains Odoo Community, which is free. Enterprise modules require an Odoo subscription on your own server too.

## Method 1: Docker Compose by hand
Fine for a single instance that you look after yourself. It uses the official Odoo and PostgreSQL images, plus Caddy, which obtains and renews the HTTPS certificate on its own.

### 1. Install Docker
{{code:vps-docker}}

### 2. Prepare the folder and the database password
{{code:vps-folder}}
The `.env` file holds a random password: keep it out of public repositories. Your own modules go in the `addons` folder.

### 3. Create compose.yaml
Save this text as `/opt/odoo/compose.yaml`. `azienda` is the database name: if you change it, change it in every command.
{{code:vps-compose}}
Odoo and PostgreSQL publish no ports: only Caddy can be reached from the Internet. The `--no-database-list` option turns off the page that lets people create, download and delete databases.

### 4. Create the Caddyfile
In the same folder, a file called `Caddyfile` with your domain:
{{code:vps-caddy}}

### 5. Create the database and start
Write a real password in place of `UNA-PASSWORD-LUNGA`. This way the `admin` user never goes online with the default password.
{{code:vps-start}}
Open `https://odoo.tuodominio.it` and log in as `admin`. Add languages in the Odoo Settings and apps from the Apps menu.

> warn The Ubuntu firewall is not enough | Docker opens the ports you publish even if ufw blocks them. That is why the file publishes only 80 and 443: do not add `ports` to `db`.

## Method 2: Forgia, with one command
Doing it by hand leaves test environments, deploys, backups and updates to you. [Forgia](page:index) is free and open source and handles them from a web console, with a workflow similar to Odoo.sh. On a new VPS:
{{code:forgia-vps}}
The script installs Docker if missing, sets up PostgreSQL, HTTPS and the firewall, and finally prints the console address and the token to log in. Without a domain it uses an sslip.io name with the IP of the VPS, still over HTTPS. Then press **New project** in the console, choose an Odoo version from 16.0 to 20.0 and, if you like, a GitHub repository.

> warn Use a dedicated VPS | To free ports 80 and 443 the script may stop Apache, nginx or containers that are already there. Do not run it on the same VPS as method 1 without reading the [installation chapter](man:2.1).

| What | Compose by hand | Forgia |
| Odoo and PostgreSQL | Yes | Yes |
| HTTPS | With Caddy | Automatic |
| Several instances on one VPS | To be configured | From the console |
| Staging with a neutralized copy of the data | By hand | From the console |
| Deploy on every push to GitHub | No | Yes |
| Backups and off-site copies | With a script | From the console |

## If something goes wrong
- **The certificate does not arrive.** The DNS does not point to the VPS yet, or port 80 is closed. Check `docker compose logs caddy`.
- **Password error towards the database.** PostgreSQL uses the password only the first time it creates the volume. If you changed `.env` later, put the previous one back.
- **The VPS freezes while installing apps.** It almost always ran out of RAM: 2 GB is not enough.
- **Your module does not show up.** It must be in `addons`; then restart Odoo and update the apps list with developer mode on.

## Before you rely on it
Odoo on your own server means updates and backups are your job. The next step is [backing up to S3](page:guida-s3): do it before you enter real data.
