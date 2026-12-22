# Forgia Tutorial — Episode 09: JupyterLab editor and manual assistant

- **Video**: `ep09-jupyterlab-manual-assistant.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:43, ~4,6 MB
- **Subtitles** (15 cues each, `tools/make_srt_ep09.py`): `ep09-jupyterlab-manual-assistant.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep09` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console, simulated runtime, demo project `acme-erp` on Odoo 19.0, development branch `feature/invoicing`, signed in as the admin user `demo`)
- **Source**: `tools/make_vo_ep09.py`, `tools/demo_ep09_server.py`, `tools/demo_ep09_ide.py`, `tools/ep09_ide_files.py`, `tools/reset_ep09.py`, `tools/recorder/record_ep09.mjs`, `tools/assemble_ep09.py`, `tools/make_srt_ep09.py`

## Storyboard

| # | Time | Scene | On screen (real console and JupyterLab recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "JupyterLab editor, ask the manual." + mock console card (Editor · JupyterLab, explore.ipynb · Odoo shell, odoo-update acme_invoicing, Manual assistant [6.13]) | In this episode: the online editor, and the manual assistant, on Forgia. We'll open JupyterLab on a development branch, run a notebook on the Odoo shell, change the code, restart Odoo, and ask the assistant. |
| 2 | 0:13 | Development branch | Console on `acme-erp` / `feature/invoicing` (Development): header buttons **Open**, Open as…, **Editor**, **Restart Odoo**, **Rebuild**, Deploy to production | This is a development branch: next to Open, Forgia adds Editor and Restart Odoo. |
| 3 | 0:18 | Editor button | Click **Editor**: toast "Preparing the editor: the first time it takes a few minutes, the tab opens by itself."; the new tab reaches JupyterLab at `127.0.0.1:8899/__forgia/ide/lab` (local stand-in for `<branch host>/__forgia/ide/lab`) | Click Editor: the first time Forgia builds the editor image from the branch's own Odoo image, then JupyterLab opens in a new tab. |
| 4 | 0:27 | JupyterLab: branch code | JupyterLab 4.7 launcher: file browser with `acme_invoicing/`, `explore.ipynb`, `README.md`; open `acme_invoicing/models/account_move.py` (field `acme_priority`, `action_post`) | Here is the branch's code, the checkout of the last build, with a terminal and notebooks connected to its database. |
| 5 | 0:33 | Odoo shell kernel | Open `explore.ipynb`: kernel **Odoo shell** in the notebook toolbar and status bar ("Odoo shell · Idle") | The Odoo shell kernel gives each notebook a superuser environment on the branch database, exactly like odoo shell. |
| 6 | 0:41 | Notebook cells | Run three cells: `env['res.partner'].search_count(...)` → `8`; `partners.mapped('name')` → `['Azure Interior', 'Deco Addict', 'Gemini Furniture', 'Lumber Inc', 'OpenWood']`; create `Ribbon Studio`, `env.cr.commit()`, `partner` → `res.partner(42,)` | We run a query on partners, and the result appears right below the cell: changes are kept only after env.cr.commit(). |
| 7 | 0:48 | Terminal: odoo-update | File → New → Terminal; `odoo-update acme_invoicing`: `odoo.modules.registry: module acme_invoicing: creating or updating database tables`, `loading acme_invoicing/views/account_move_views.xml`, `Modules loaded.` | In the terminal, odoo-update with a module name applies changed views and fields to the database. |
| 8 | 0:55 | Restart Odoo | Back on the branch page: click **Restart Odoo**, toast "Odoo restarted: it answers again in a few seconds" | Back in the console, press Restart Odoo: Odoo reads the Python code again, as it is now. |
| 9 | 1:00 | Rebuild and Branch tab | Hover **Rebuild**, open the **Branch** tab: Type Development, "Automatic build on every GitHub push", Development builds → Database between builds | Remember that a Rebuild or a push puts back the repository's files, so commit and push your changes. |
| 10 | 1:07 | Manual assistant | Speech bubble next to **?** → dialog **Manual assistant**: type "How do I restart Odoo after editing the code?" → **Ask**: answer citing [6.13] three times and "In the manual: 6.13 Online editor · pp. 34–35"; click the citation [6.13] → **Manual** dialog with the PDF at page 34 (section 6.13 Online editor) | Every user also has a manual assistant, next to the question mark: let's ask how to restart Odoo after editing the code. It answers only from the manual, in the console's language, and cites the sections: a click opens the PDF at the right page. |
| 11 | 1:22 | System → Assistant | Close the dialogs → **System** → tab **Assistant**: tag "On · OpenRouter · ~anthropic/claude-sonnet-latest", Provider "OpenRouter · key saved · in use", note on the manual and on data never sent to the model, Key ("already saved (…1d3e)"), API address, Model | Forgia Admins choose the provider, the key and the model in System, Assistant, and the model never sees projects, logs or databases. |
| 12 | 1:31 | Next steps | End card: Ep. 10 Standby server and promote, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: the standby server and how to promote it. Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: `tools/demo_ep09_server.py` runs the real simulated Forgia backend: it translates the Italian build-log lines into English (as Episode 8), answers the manual assistant with a fixed English answer that cites [6.13] (the manual search BM25, the cited section's pages and the PDF are the real ones; the model is not called), and points the Editor button to the local JupyterLab. `tools/reset_ep09.py` recreates `acme-erp` (Odoo 19.0 Community) with `main` (production) and `feature/invoicing` (development), writes the demo addon `acme_invoicing` (with `account_move.py` and its view) and the notebook `explore.ipynb` into the branch checkout, configures the assistant as OpenRouter with a demo key and default model, creates the admin user `demo` and writes `_work/ep09_session_token.txt`. `tools/demo_ep09_ide.py` serves the checkout with a real JupyterLab 4.7 at `http://127.0.0.1:8899/__forgia/ide/lab` and the kernel "Odoo shell": `odoo_env.py` gives the notebook a simulated in-memory `env` on the branch database (partners, users, orders, invoices; `env.cr.commit()` counts commits) and `odoo-update` is a small command that prints the module update log. `record_ep09.mjs` records five Chrome clips (console, lab, notebook, restart, assistant).

---

## YouTube metadata (English)

**Title**
```
JupyterLab editor and manual assistant in Forgia: notebooks on the Odoo shell, Restart Odoo and answers from the manual | Open source Odoo hosting
```

**Description**
```
In this ninth episode we open the online editor of a development branch in the Forgia console: click Editor and JupyterLab opens next to the branch's Odoo, with the branch's code, a terminal and notebooks on the Odoo shell kernel (a superuser environment on the branch database, changes kept only after env.cr.commit()). We run a query on partners, update a module with odoo-update, then press Restart Odoo in the console so the running instance reads the Python code again. Finally we ask the manual assistant, next to the question mark: it answers only from the manual, in the console's language, cites the sections and opens the PDF at the right page; Forgia Admins choose provider, key and model in System > Assistant, and the model never sees projects, logs or databases.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:13 The Editor button on a development branch
00:26 JupyterLab and the branch code
00:40 Odoo shell notebook and odoo-update
00:55 Restart Odoo
01:07 Manual assistant
01:31 Next steps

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

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #JupyterLab #OdooShell
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, JupyterLab, Odoo shell, Odoo notebook, online editor, Odoo development branch, Restart Odoo, odoo-update, manual assistant, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep09-jupyterlab-manual-assistant.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console and JupyterLab shown are real applications running locally in simulated mode with demo data; no real customer data appears in the video, the build log is simulated, the Odoo shell kernel runs on an in-memory demo environment on Windows, the module update is simulated, and the assistant's answer is a fixed English text citing the manual section really found by the search. In production, the editor runs in the branch's own container on Linux with `odoo shell` on the branch database, and the assistant calls the configured model provider.
