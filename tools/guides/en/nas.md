nav: Odoo on a Synology NAS
title: Odoo on a Synology NAS: install with Container Manager
description: How to install Odoo on a Synology NAS with Container Manager: suitable models, RAM, SSH commands, ports, DNS rebinding, backups and the limits to know.
keywords: Odoo Synology NAS, Odoo Container Manager, Odoo Docker Synology, Odoo at home, Odoo DSM
h1: Odoo on a Synology NAS.
intro: A NAS that is already running in the office can host Odoo for tests, development or a small company on the local network. Here is which models work, how to install it and where the limits are.

## Is your NAS suitable?
- **A 64-bit processor**, x86_64 or ARM. The official Odoo 19 image exists for both.
- **Container Manager** available in the DSM Package Center. If you cannot find it, your model does not support it.
- **At least 4 GB of RAM**, better 8. A small instance uses 300 to 600 MB of RAM and 1 or 2 GB of disk; with 4 GB keep two or three instances running.
- A DSM **administrator** user.

## Method 1: Forgia on the NAS
[Forgia](page:index) installs Odoo and PostgreSQL and gives you a web console for projects, test environments and backups. It is free and open source.
1. In DSM install **Container Manager** from the Package Center. Check that the shared folder `docker` exists.
2. Turn on SSH in **Control Panel → Terminal & SNMP**.
3. Run the commands below from your computer's terminal. The last one asks for the DSM user's password.
4. Open `http://IP-DEL-NAS:8000` and log in with the token printed at the end.
5. Press **New project**, choose a name and the Odoo version, then **Create and start**.
{{code:nas-forgia}}
DSM keeps ports 80 and 443 for itself, so the console is on 8000 and the instances on 8080, with an address such as `http://project.192-168-1-50.sslip.io:8080`. Once the installation is over you can turn SSH off again.

## Method 2: a single instance with Container Manager
If you only need one Odoo to try, open **Project → Create** in Container Manager, choose a folder inside `docker` and paste this file, with the same password in both places:
{{code:nas-compose}}
When the project is running open `http://IP-DEL-NAS:8069`, choose a long master password and create the database. Updates and backups remain manual here.

## Typical NAS problems
- **The console opens, the instances do not.** Many routers block public names that point to private addresses (DNS rebinding). Add `sslip.io` to the router's exceptions, or write one line per instance in your computer's hosts file.
- **Nothing answers from the other PCs.** If the DSM firewall is on, open ports 8000 and 8080 for the local network.
- **A push to GitHub does not start the build.** GitHub cannot reach a NAS behind your router. After the push press **Rebuild** in the console.
- **It is slow.** On the NAS Odoo runs without workers to save memory. Delete the development branches you do not use, or add RAM.

> warn Do not expose the NAS to the Internet | This installation answers over plain HTTP and is meant for the local network. If you need it from outside, connect through a VPN or use [a VPS with HTTPS](page:guida-vps).

## RAID is not a backup
RAID protects you from a broken disk, not from theft, ransomware or an accidental deletion. Send copies away from the NAS too: Forgia does it to [an S3 bucket](page:guida-s3) or to a second NAS over SFTP.

## NAS or VPS?
| Situation | Choice |
| Tests, training, development | NAS |
| A few users, all in the office | NAS, with off-site copies |
| Website, e-commerce, access from outside | VPS |
| Automatic deploy on every push | VPS |

The details are in the [NAS section of the manual](man:2.4).
