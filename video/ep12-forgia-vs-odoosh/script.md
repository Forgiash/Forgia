# Forgia Tutorial — Episode 12: Forgia vs Odoo.sh

- **Video**: `ep12-forgia-vs-odoosh.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:58, ~14,0 MB
- **Subtitles** (14 cues each, `tools/make_srt_ep12.py`): `ep12-forgia-vs-odoosh.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep12` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Visual**: real recording of the comparison page `forgiash.com/en/comparison.html` in Chrome (hero, the 19-row feature-by-feature table, the "Where Forgia wins / Where Odoo.sh wins" cards, the numbers and the call to action)
- **Source**: `tools/make_vo_ep12.py`, `tools/recorder/record_ep12.mjs`, `tools/assemble_ep12.py`, `tools/make_srt_ep12.py`

## Storyboard

| # | Time | Scene | On screen (real comparison page recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Same workflow, different ownership." + mock comparison scorecard (Cost · backups · staging → Forgia +; Developer tools · monitoring → Odoo.sh +; GitHub · migrations → tie; Infrastructure · updates → depends) | In this final episode: Forgia compared with Odoo.sh, honestly. Same workflow, different ownership: let's see where Forgia wins, where Odoo.sh wins, and what depends on you. |
| 2 | 0:13 | Comparison page hero | `/en/comparison.html`: **Forgia vs Odoo.sh — Same workflow. Different ownership.** "Odoo.sh is the official managed platform: zero infrastructure, many built-in developer tools. Forgia reproduces its branch-and-build model on a server you control. Here is the honest, feature-by-feature comparison." | Odoo.sh is the official managed platform: zero infrastructure and many built-in developer tools, on Odoo's cloud. |
| 3 | 0:21 | The table | Scroll to the comparison table: columns **Area · Odoo.sh · Forgia · Bottom line**; rows Infrastructure and data, Cost, Backups, Environments and deploys, GitHub integration, Developer tools, Monitoring; verdict pills IT DEPENDS, FORGIA +, ODOO.SH +, TIE | Forgia reproduces its branch-and-build model on a server you control; here is the feature-by-feature comparison. |
| 4 | 0:28 | Where Forgia wins: cost, backups, environments | Rows Cost ("No hosting fee: you pay for the server…"), Backups ("pre-deploy backup before every production build, manual backups never deleted, automatic staging backups too…"), Environments and deploys ("free staging with no set number… persistent databases"): verdict **FORGIA +** | Where Forgia wins: predictable cost, no hosting fee per worker or staging, and backups with your own frequency: manual backups never expire, and every deploy takes a pre-deploy backup. |
| 5 | 0:40 | Where Forgia wins: staging, access, API, alerts | Rows Access and roles ("Users with TOTP: optional GitHub login, emergency token; the same roles plus a global Admin"), Audit and API ("Audit of sign-ins, commands and actions for one year. Full REST API and WebSocket."), Alerts ("Configurable SMTP alerts on failed builds, backups, off-site copies and updates"): verdict **FORGIA +** | Staging is free and unlimited, databases persist, local users get two-step verification without GitHub, and there is a full REST and WebSocket API with one year of audit log. |
| 6 | 0:51 | Where Forgia wins: languages, assistant, extensions | Rows Language and help ("Console in Italian, English, Spanish and French; contextual help that opens the PDF manual at the right page"), Manual assistant ("In-console assistant that answers only from the Forgia manual…"), Extensions and system ("Your own PostgreSQL, extensions possible (for example pgvector)…"): verdict **FORGIA +** | And the console speaks four languages, with contextual PDF help and an optional manual assistant. |
| 7 | 0:57 | Where Odoo.sh wins | Rows Developer tools ("Online editor with terminals, Python and Odoo consoles, Jupyter, on production too… profiler…"), Monitoring ("Detailed memory, CPU and storage, HTTP requests, concurrency, response times, incoming and outgoing email"), High availability ("Replicated storage, backups on 3 servers, 24/7 monitoring, servers managed by Odoo"), Enterprise modules: verdict **ODOO.SH +** | Where Odoo.sh wins: zero infrastructure to maintain, the online editor on production too, a profiler, deeper monitoring with HTTP and email metrics, and managed high availability. |
| 8 | 1:10 | It depends, or a tie | Rows Core updates (**IT DEPENDS**), Version migration (**TIE**: "Test the production migration on a development branch with the same Odoo service…"), GitHub integration (**TIE**: "Signed webhook with a secret, check, ping and one-click fix from the console…"), Public access and demo links (**IT DEPENDS**), Version life cycle (**IT DEPENDS**) | It depends on your needs: data sovereignty, update scheduling, public demo links and the version life cycle; GitHub integration and migrations are on par. |
| 9 | 1:19 | Honest limits | Rows Enterprise modules ("Enterprise sources provided and updated by the platform; the licence is not included in hosting" vs "Downloaded from the odoo/enterprise GitHub repository with a token…") and High availability ("Optional standby on a second VPS: streaming replication, file copies, Promote button. Promotion and DNS changes are manual."): verdict **ODOO.SH +** | And Forgia is honest about its limits: it is not a managed service, it does not include Enterprise sources, and high availability needs a second VPS you promote yourself. |
| 10 | 1:29 | Where Forgia wins / Where Odoo.sh wins | Two cards side by side: **Where Forgia wins** (data sovereignty and root access, predictable cost, backup policy, platform API and one-year audit log, PostgreSQL extensions and custom images, four console languages with PDF help and manual assistant) and **Where Odoo.sh wins** (zero infrastructure, online editor on production, profiler and multi-tab web shell, deeper monitoring, managed high availability and backups on three servers, automatic weekly core updates, Enterprise sources) | Choose Odoo.sh for zero infrastructure and managed monitoring; choose Forgia for your data, your server and predictable costs, if you are comfortable running Docker. |
| 11 | 1:39 | Numbers and call to action | "In numbers — A complete platform, on one server": 3 environments · 4 console languages · ∞ staging branches with no extra fee · 1 REST API with WebSocket channels; dark call to action "Choose control, or choose zero maintenance." and buttons Get started with Forgia / Explore the features | The full comparison is on forgiash.com, in four languages. |
| 12 | 1:45 | End card | "The end · Thank you for watching — Your server, your data."; Get started `forgiash.com/en/install.html`, All tutorials `forgiash.com/video.html`, Source code `github.com/Forgiash/Forgia` | That's all for the Forgia video series: Forgia is open source and free, the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |
| 13 | 1:55 | Final line | End card (same) | Install it on your server, and tell us what you build. |

Demo data note: the page recorded is the real English comparison page built from `forgia-site/src/confronto.html` (served locally on `127.0.0.1:8099/en/comparison.html`); no synthetic screen content. The comparison is a summary: verdicts are one-word summaries and the page itself notes "Verdicts are a summary; read both columns for the details". Sources shown in the page: Odoo.sh 20.0 documentation (Getting started, Branches, Builds, Settings, Online editor, Advanced topics), Odoo.sh pricing/FAQ, the Standard and extended support page and the Odoo Enterprise agreement, checked in December 2026; Forgia source code and manual. Odoo.sh features and prices can change; Forgia is an independent project and is not affiliated with Odoo S.A.

---

## YouTube metadata (English)

**Title**
```
Forgia vs Odoo.sh: the honest comparison (cost, backups, tools, monitoring, API) | Open source Odoo hosting
```

**Description**
```
The final episode of the Forgia series: an honest, feature-by-feature comparison with Odoo.sh. Odoo.sh is the official managed platform: zero infrastructure, a rich developer toolbox and managed high availability. Forgia reproduces the branch-and-build workflow on a server you control. Where Forgia wins: predictable cost with no hosting fee per worker or staging, backups with your own frequency and pre-deploy backups, manual backups that never expire, free unlimited staging, local users with two-step verification, a REST and WebSocket API with one year of audit log, four console languages with contextual PDF help and an optional manual assistant. Where Odoo.sh wins: zero infrastructure, the online editor on production too, a profiler, deeper monitoring with HTTP and email metrics, managed high availability and automatic weekly core updates. It depends: data sovereignty, update scheduling, public demo links and the version life cycle; GitHub integration and migrations are on par. And the limits, stated plainly: Forgia is not a managed service, does not include Enterprise sources, and high availability needs a second VPS you promote yourself. The full table is on https://forgiash.com/en/comparison.html.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:13 Two platforms, one workflow
00:28 Where Forgia wins
00:57 Where Odoo.sh wins
01:29 Choosing Forgia or Odoo.sh
01:45 Thank you

🔗 Links
Website: https://forgiash.com/en/
Full comparison: https://forgiash.com/en/comparison.html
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

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #comparison #ERP
```

**Tags**: Forgia, Odoo, Odoo.sh, Odoo.sh alternative, Odoo vs Odoo.sh, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, Odoo staging, Odoo backups, Odoo monitoring, Odoo API, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep12-forgia-vs-odoosh.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the comparison shown is the real forgiash.com comparison page in English; sources and the date they were checked (December 2026) are stated on the page. Odoo is a registered trademark of Odoo S.A.; Forgia is an independent project, not affiliated with Odoo S.A.
