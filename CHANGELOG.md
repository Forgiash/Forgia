# Forgia changelog

**English** · [Italiano](CHANGELOG.it.md) · [Español](CHANGELOG.es.md) · [Français](CHANGELOG.fr.md)

Version numbers: the third digit changes for fixes, the second for new features, the first for changes that require action when upgrading.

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
