# Forgia changelog

**English** · [Italiano](CHANGELOG.it.md) · [Español](CHANGELOG.es.md) · [Français](CHANGELOG.fr.md)

Version numbers: the third digit changes for fixes, the second for new features, the first for changes that require action when upgrading.

## 1.3.0 - 2026-12-28

**Requests, errors and profiler**

### What's new

- **Requests, errors and response times**: the Monitoring tab of each branch has three new charts next to CPU and memory, from the last 24 hours to a date range.
- **Real errors**: Forgia also counts those the user sees in an Odoo dialog, not only the pages with error 500.
- **Profiler**: the new Profiler tab of each branch records for a few minutes what Odoo is doing and shows where the time goes, with a flame graph and the heaviest functions: in your code, in Odoo's or waiting for the database. It works on production too, without restarting the instance.

### Upgrading

The new charts fill up by themselves from the moment you upgrade: no need to rebuild the instances or change settings.

## 1.2.0 - 2026-12-28

**Alerts on sites, disk and certificates**

### What's new

- **Sites that do not answer**: Forgia checks the production sites every minute and, if you like, the staging ones. After about 3 minutes without an answer it emails you the reason, and writes again when the site is back.
- **Disk almost full**: an email when used space goes above the threshold you choose, 90% unless you change it.
- **HTTPS certificates**: an email if a certificate expires within 14 days or is not issued.
- **Current problems**: System › Notifications lists the ones open now. The manual also explains how to be alerted from outside if the whole VPS stops.

### Upgrading

If email notifications are already on, the new alerts start by themselves for production, disk and certificates. Change them in System › Notifications.

## 1.1.3 - 2026-12-23

**Lighter console and reliable saving**

### Fixes

- **Server memory**: with the console open, Forgia kept re-reading the full logs of every build and, with a long history, could use up the server's memory. It now reads only the latest build of each branch.
- **Saving**: if Forgia's database is busy, saving waits up to 15 seconds instead of 5. If that is not enough, the console explains why instead of showing only 500.
- **Locked database**: a failed save no longer blocks the requests that follow.

### Upgrading

Recommended for everyone. Upgrading requires no settings changes.

## 1.1.2 - 2026-12-22

**First numbered release of Forgia**

### What's new

- **Version number**: it is next to the logo in the top bar and on the System page.
- **What's new window**: click the version number to see what changed, in Italian, English, Spanish and French.
- **Manuals 1.1.2**: the four PDF manuals carry the same version number as the console.

### What Forgia 1.1.2 includes

- Production, staging and development per branch, with a build at every push to GitHub.
- Automatic backups, copies to several SFTP/NAS or S3 destinations and a standby server.
- Import from Odoo.sh and guided migration to a newer Odoo version.
- Roles, two-step verification, SSH for collaborators and an activity log.
- Online editor, manual assistant and public links for clients.

### Upgrading

Until now Forgia had no version number: the API always reported 0.1.0. Upgrading requires no settings changes.
