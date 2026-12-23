nav: Move from Odoo.sh to your own server
title: Move from Odoo.sh to your own server: step by step
description: How to move Odoo from Odoo.sh to a server of yours: download the backup, import database and attachments, check them, and what is left to do by hand.
keywords: migrate from Odoo.sh, leave Odoo.sh, Odoo.sh self-hosted, import Odoo.sh backup, Odoo.sh alternative
h1: Move from Odoo.sh to your own server.
intro: The code is already yours on GitHub and the backup can be downloaded from Odoo.sh. Here is how to bring everything to your own server with Forgia, what the software does and what is left to you.

## Can it be done?
Yes. The [Odoo.sh FAQ](https://www.odoo.sh/faq) says you can stop at any time, download a dump of your database and import it on your own server. Check three things before you start:
- **Licences.** If you use Enterprise modules, you need the Odoo subscription on your own server too. On the [pricing page](https://www.odoo.com/pricing) as seen from Italy on 23 December 2026, on-premise hosting is listed in the Custom plan with yearly payment. Without a subscription you can only use Community, and this procedure does not turn an Enterprise database into a Community one.
- **The version.** The server must run the same Odoo version. Changing version is a separate job: move first, upgrade later.
- **The extra work.** Server, updates, security and being on call become your job.

## 1. Prepare the server
Install Forgia on a new VPS with Ubuntu 24.04. For free disk space count at least two and a half times the size of the zip, on top of the room for data and backups.
{{code:forgia-vps}}
In the console press **New project** and choose **the same GitHub repository** and **the same version** you use on Odoo.sh, with the Enterprise edition if you use it. Submodules and `requirements.txt` work as before.

## 2. Download the backup from Odoo.sh
Open the **Backups** tab of production, pick a backup and press **Download**, with the testing option (For testing purposes). You get a zip with the database and the attachments.

## 3. Import it into a test branch
Create a development or staging branch, then:
1. open **System → Import from Odoo.sh** and choose project and branch;
2. press **Upload a zip and import…**. If the connection drops, the upload resumes from where it got to;
3. follow the build: Forgia checks the zip, restores database and attachments, updates the modules and starts Odoo.

> warn The import replaces the target | Database and files of the chosen branch are replaced. Check the branch twice before you confirm.

## 4. Check the copy
- Log in with your user and open recent customers, orders and invoices.
- Open a few attachments and print a PDF.
- Try the features of your own modules and read the build log.
- Compare a few totals with Odoo.sh, for example this month's turnover.

## 5. The day of the switch
> warn The imported copy is neutralized | Forgia always turns off email, scheduled actions and payments in the imported database, because production on Odoo.sh is still alive. To use it as real production you have to turn them back on yourself.

1. Warn your users and stop them on Odoo.sh: whatever they write after the backup does not reach the new server.
2. Make a manual backup on Odoo.sh, download it and import it into the production branch in Forgia.
3. In Odoo, turn back on by hand what neutralization switched off (table below).
4. Point the DNS to the new server and add the domain to the branch, under **Custom domains**.
5. Turn on [off-site backups](page:guida-s3) and run the first one straight away.
6. Keep Odoo.sh active for a few more weeks before you cancel.

| What is switched off | What to do |
| Outgoing mail servers | Enter user and password again and delete the dummy one added by neutralization |
| Incoming mail servers | Turn them back on and test them |
| Scheduled actions | Turn back on only those that were active on Odoo.sh |
| Payments | Move the providers from disabled back to enabled |
| Delivery carriers | Turn them back on and set them to the production environment |
| Website | Enter the domain again and fix robots.txt, which blocks search engines |
| Outgoing webhooks | Enter the addresses again |
| Neutralized database notice | Remove the `database.is_neutralized` parameter and disable the banner views |

The list comes from the neutralization scripts of Odoo 19. Other modules may have their own: do a full rehearsal first and write your own list. If your company cannot stop, get help from an Odoo partner.

## What changes afterwards
You still have production, staging, development and a build on every push. You gain the choice of backups and number of staging branches, with no hosting fee for Forgia. You lose a managed service and a support team that answers for the server. The [full comparison](page:confronto) lines everything up, and [what Odoo.sh costs](page:guida-costi) helps you do the sums. The import is described in the [manual](man:7.8).
