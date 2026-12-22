# Video tutorial Forgia (registrazioni reali della console, in inglese)

Filmati brevi per spiegare le funzioni di Forgia, da pubblicare su **YouTube** e incorporare in **forgiash.com**.
**Lingua**: inglese, sia nella voce fuori campo sia nell'interfaccia della console registrata. Visual = registrazione reale della console Forgia e del sito.

Cartella di lavoro: `c:\odoo\forgia\video\`.

## Episodio 18 — The build failed, now what? Read the log, copy it, fix, rebuild (pronto)

In `ep18-build-failed/`: `ep18-build-failed.mp4` (1600×900, 30 fps, **1:51** — 111,1 s, ~4,8 MB), sottotitoli `ep18-build-failed.{en,it,fr,es}.srt` (YouTube, 19 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep18** (e `/en/videos.html#ep18`, ecc.) con il player condiviso `#epPlayer`, copertina `covers/ep18-{lingua}.jpg` e menu sottotitoli IT/EN/FR/ES.

Contenuto: console reale in inglese (tema chiaro, admin `demo`), progetto `acme-erp`, branch `feature/invoicing` (Development) → scheda **Build**: `acme_invoicing: invoice priority and VAT check · 9f3c2a1 · demo · Failed` e `new branch · Succeeded` → **Build log** `Build 3 · Failed · … · 20 lines`: comando in azzurro, `ERROR`/`CRITICAL` in rosso, in fondo `Traceback`, `from stdnum.it import iva`, **`ModuleNotFoundError: No module named 'stdnum'`**, `ERROR … Some modules failed to load: acme_invoicing`, `CRITICAL … Failed to initialize database.`, `Build finished: failed`; cursore sulle righe in rosso → **Copy the whole log** → toast **"Log copied (20 lines)"** → card **FIX 1 · A MISSING PYTHON LIBRARY**: `Add it to requirements.txt.` con terminale `acme/odoo-addons · requirements.txt`: `+ python-stdnum==1.20` → **Rebuild**: toast "Build started", `Build 4 · Running · manual rebuild` (`Preparing the image with the Python libraries: forgia-acme-erp:19.0-7d2c9e1a4b`, `Collecting python-stdnum==1.20`, `Successfully installed python-stdnum-1.20`, `Development: new database with demo data`, `$ odoo -d … -i acme_invoicing …`) → **`Build 4 · Failed · manual rebuild · 17 lines`**: giallo `WARNING … Parse error in file acme_invoicing/views/account_move_views.xml:12`, `<field name="acme_prioriti" widget="priority"/>`, `Field "acme_prioriti" does not exist in model "account.move"`, rosso `ERROR … ParseError: while parsing file … near line 12`, rosso `CRITICAL …`, `Build finished: failed` → card **FIX 2 · A WRONG FIELD IN A VIEW**: `Fix the field name in the view.` con `- <field name="acme_prioriti" …/>` / `+ <field name="acme_priority" …/>` → **Rebuild** → `Build 5 · Failed` con `Python libraries already in image forgia-acme-erp:19.0-7d2c9e1a4b`, giallo `WARNING … module acme_invoicing: not installable, skipped`, rosso `ERROR … unable to install module "acme_invoicing": missing dependency "acme_core"`, `CRITICAL …` → card **FIX 3 · A MISSING ODOO DEPENDENCY**: `Remove the missing dependency.` con `- 'depends': ['account', 'acme_core'],` / `+ 'depends': ['account'],` → **Rebuild** → `Build 6 · Succeeded · manual rebuild · 14 lines` (`Modules loaded.`, `Service started: http://acme-erp-feature-invoicing.forgia.localhost`, `Outgoing emails captured by the mail catcher (none reach the recipients): Email tab`, `Build finished: success`) → scheda **Build** con `manual rebuild — Succeeded`, tre `Failed`, `new branch — Succeeded`, ognuno con **Copy log**; cursore sulle righe fallite, sulla produzione `main` in sidebar e su Copy log.

Setup demo: `tools/demo_ep18_server.py` avvia il backend reale in modalità simulata e, solo per la registrazione, traduce in inglese i build log (come l'Ep. 08) e sostituisce le Ricostruzioni sul branch `feature/invoicing` con log sceneggiati (1ª fallisce sul campo della vista, 2ª sulla dipendenza Odoo mancante, 3ª riesce; le prime righe vengono scritte subito per evitare l'attesa "Waiting…" dell'interfaccia). `tools/reset_ep18.py` ricrea `acme-erp` con `main` (produzione) e `feature/invoicing` (sviluppo), traduce i log delle build normali, inserisce la build fallita iniziale (push `9f3c2a1`, log con `ModuleNotFoundError`), azzera il registro attività, crea l'utente `demo` e scrive token e id in `_work/ep18_session_token.txt` e `_work/ep18_demo.json`.

Rigenerazione: avviare `tools\demo_ep18_server.py` con il `.venv` del video, poi `python tools/make_vo_ep18.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep18.py` → `node tools/recorder/record_ep18.mjs` (4 clip in sequenza: `read`, `fail2`, `fail3`, `green`) → `python tools/assemble_ep18.py` → `python tools/make_srt_ep18.py` (legge i tempi da `_work/ep18_base.srt`).

## Episodio 17 — From Odoo.sh to Forgia: code, database and files (pronto)

In `ep17-odoosh-to-forgia/`: `ep17-odoosh-to-forgia.mp4` (1600×900, 30 fps, **2:00** — 120,3 s, ~6,8 MB), sottotitoli `ep17-odoosh-to-forgia.{en,it,fr,es}.srt` (YouTube, 16 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep17** (e `/en/videos.html#ep17`, ecc.) con il player condiviso `#epPlayer`, copertina `covers/ep17-{lingua}.jpg` e menu sottotitoli IT/EN/FR/ES.

Contenuto: console reale in inglese (tema chiaro, admin `demo`) → **Your projects** vuoto → **+ New project**: nome `acme-erp`, Odoo `19.0`, Edizione *Community* (brevemente *Enterprise* e ritorno), repository GitHub `acme/odoo-addons`, branch di produzione `main`, GitHub token (mascherato) → **Create and start**: toast "Provisioning of acme-erp started", si apre il **Build log** di `main` (`Build 1 · Succeeded · instance creation`: `Project acme-erp · branch main (prod) · Odoo 19.0 Community`, `Production: creating the database`, `$ odoo -d acme_erp__main_… -i base …`, `Service started`, `Build finished: success`) → sidebar **STAGING → + Branch**: nuovo branch `staging/invoicing` (tipo Staging) → build avviata → **System** → scheda **Import from Odoo.sh** (nota con Backups → Download "For testing purposes", progetto `acme-erp`, branch `staging/invoicing (staging)`) → **Upload a zip and import…** → dialogo **Import from Odoo.sh**: file `acme-erp-odoo-sh-20261222.zip` (21,1 MB), Target project `acme-erp`, Restore into branch `staging/invoicing (staging)`, spunta *Delete the zip from the server after the import* → **Continue** → conferma *Import acme-erp-odoo-sh-20261222.zip into “acme-erp › staging/invoicing”?* (riepilogo: upload 21.1 MB, database e file del branch sostituiti, copia neutralizzata, spazio libero 1239.4 GB) → **Confirm** → barra di caricamento a blocchi da 8 MB: `Uploading 37% · 8.0 MB of 21.1 MB · 8.0 MB/s · about 2 s left`, `Uploading 75% · 16.0 MB of 21.1 MB · 9.4 MB/s · about 1 s left`, `Checking the file…`, `Starting the import…`, toast "Import started" → **Build log** del branch `staging/invoicing` (`Build 3 · Succeeded · import from Odoo.sh (odoosh-20261222-….zip) · 41 lines`): `Import from Odoo.sh: odoosh-….zip`, `Database and files of the instance removed`, `Contents: database 3.2 GB (SQL), attachments 1.4 GB in 4,812 files`, `Free space on the disk: 318.0 GB, about 7.6 GB needed`, `Loading the database...`, `  database: 10% … 100%`, `Database loaded: 3 users`, `Copying attachments...`, `  file: 10% … 100%`, `Import completed`, `Neutralization: the production on Odoo.sh is still active, this copy must not send emails or run scheduled actions or payments`, `$ odoo neutralize -d …`, log Odoo, `Service started: http://acme-erp-staging-invoicing.forgia.localhost`, `Outgoing emails captured by the mail catcher (none reach the recipients): Email tab`, `File odoosh-….zip deleted to free space`, `Build finished: success` (il terminale scorre i passi) → scheda **Build** di `staging/invoicing` (import from Odoo.sh — Succeeded; new branch — Succeeded), **Build log** con scroll, poi **System → Import from Odoo.sh**: lista *Already on the server* vuota (zip eliminato), Target branch `main (production)` selezionato, cursore su **Upload a zip and import…**.

Setup demo: `tools/demo_ep17_server.py` avvia il backend reale in modalità simulata e, solo per la registrazione, traduce in inglese i build log (come l'Ep. 08, più le righe di import da Odoo.sh e `Database and files of the instance removed`), rallenta ogni blocco di upload (~0,75 s) e il controllo dello zip (~0,6 s) così la barra si vede, e fa stampare al task di import simulato una sequenza realistica (`Contents…`, `Free space…`, `Loading the database`, `database: 10%…100%`, `Database loaded: 3 users`, `Copying attachments`, `file: 10%…100%`, `Import completed`). `tools/reset_ep17.py` svuota la console (nessun progetto), pulisce `fake-data/backups/imports`, scrive lo zip demo `_work/ep17_upload/acme-erp-odoo-sh-20261222.zip` (21,1 MB: `dump.sql` + `filestore/`), azzera il registro attività, crea l'utente `demo` e scrive token e id in `_work/ep17_session_token.txt` e `_work/ep17_demo.json`.

Rigenerazione: avviare `tools\demo_ep17_server.py` con il `.venv` del video, poi `python tools/make_vo_ep17.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep17.py` → `node tools/recorder/record_ep17.mjs` (4 clip in sequenza: `project`, `branch`, `import`, `check`) → `python tools/assemble_ep17.py` → `python tools/make_srt_ep17.py` (legge i tempi da `_work/ep17_base.srt`).

## Trailer — Forgia in 60 secondi (pronto)

In `trailer-forgia-in-60-seconds/`: `forgia-in-60-seconds.mp4` (1600×900, 30 fps, **1:00** — 60,2 s, ~7,5 MB, senza sottotitoli incisi), `forgia-in-60-seconds-linkedin.mp4` (stessa durata, **sottotitoli inglesi incisi** in riquadri scuri a due righe, per il feed LinkedIn muto), sottotitoli `forgia-in-60-seconds.{en,it,fr,es}.srt` (10 battute) e `.vtt`, `thumbnail.png` (1280×720), `script.md` (storyboard, metadati YouTube + impostazioni channel trailer, copia del post LinkedIn in inglese e italiano). Pubblicato sul sito nella **home** (sezione `#video`: `#trailerVideo` con `#trailerSubs`, default = lingua del sito) e in cima a **https://forgiash.com/video.html#trailer** (e `/en/videos.html#trailer`, ecc.), con JSON-LD `#trailer`.

Contenuto: card scura d'apertura con zoom lento («Odoo.sh showed the way. / Forgia does it on your server.», sei pill: GitHub → production, Staging & development, Off-site backups, AI assistant, HTTPS, REST API) → montaggio di spezzoni reali dagli episodi: branch staging `staging/invoicing` creata e build (Ep. 08), Deploy to production di `feature/invoicing` con backup automatico (Ep. 08), backup manuale con barra di avanzamento e copia fuori VPS 2/2 sulla lista (Ep. 15), assistente AI con risposta e citazioni `[8.12]` → PDF a pagina 49 (Ep. 16), domini `www.acme-erp.test` «points here» + Let's Encrypt e terminale `curl` HTTPS/2 200 + `openssl` issuer Let's Encrypt (Ep. 13), Monitoring CPU/memoria, Slow queries e System → Standby server streaming (Ep. 06, Ep. 10), Swagger UI `/docs` dell'API (Ep. 11) → card finale scura «Your server. Your data. 100% free.» → card «forgiash.com», guide `forgiash.com/en/install.html`, codice `github.com/Forgiash/Forgia`.

Setup: nessuna nuova registrazione della console; il trailer è un montaggio dagli MP4 degli episodi già prodotti. `tools/make_vo_trailer.py` (edge-tts, `en-US-BrianNeural`, +3%, 10 blocchi), `tools/assemble_trailer.py` (disegna le 3 card scure e la thumbnail con Pillow, costruisce l'audio per blocco, taglia gli spezzoni a tempi fissi — Ep. 08 `21.60` e `53.00`, Ep. 15 `54.60`, Ep. 16 `64.85` e `75.00`, Ep. 13 `54.60` e `93.20`, Ep. 06 `16.40` e `22.55`, Ep. 10 `39.20`, Ep. 11 `41.60` — applica zoom lento 1.00→1.06 alle card, codifica e concatena; scrive `_work/trailer_base.srt`), `tools/make_srt_trailer.py` (SRT/VTT in 4 lingue + variante LinkedIn con sottotitoli inglesi incisi via ASS/ffmpeg). Rigenerazione: `python tools/make_vo_trailer.py` → `python tools/assemble_trailer.py` → `python tools/make_srt_trailer.py`. Per YouTube: caricare `forgia-in-60-seconds.mp4`, i 4 SRT e `thumbnail.png`, e impostarlo come *channel trailer* per i non iscritti; per LinkedIn: `forgia-in-60-seconds-linkedin.mp4` come video nativo (o il master + SRT).

## Episodio 16 — Turn on the AI assistant: provider, key and model (pronto)

In `ep16-turn-on-the-ai-assistant/`: `ep16-turn-on-the-ai-assistant.mp4` (1600×900, 30 fps, **1:47**, ~5,6 MB), sottotitoli `ep16-turn-on-the-ai-assistant.{en,it,fr,es}.srt` (YouTube, 14 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep16** (e `/en/videos.html#ep16`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console reale in inglese (tema chiaro, admin `demo`), progetto `acme-erp` Odoo 19.0 (`main`, `staging/invoicing`, `feature/invoicing`), assistente inizialmente **Off** → **System** → scheda **Assistant**: nota su come funziona (solo il manuale, citazioni, al modello arrivano solo domanda, conversazione e sezioni trovate), tag **Off**, **Provider** → *Anthropic (Claude)*, *OpenAI (ChatGPT)*, poi di nuovo **OpenRouter** (descrizione con i modelli `:free`, link **Create the key ↗**, catalogo di 11 modelli con prezzi per milione di token) → cursore su **Create the key ↗**, clic su **Key** e digitazione della chiave demo (puntini) → catalogo: filtro `free` (5 di 11 modelli gratuiti), scelta di `qwen/qwen3-235b-a22b:free`, filtro svuotato, scelta di `Claude Sonnet (latest) — ~anthropic/claude-sonnet-latest · $3.0 / $15.0` → **Save and test** → toast **"key and model work"**, tag **On** `OpenRouter · ~anthropic/claude-sonnet-latest`, Provider `OpenRouter · key saved · in use`, Key *"already saved (…1c3e): leave empty to keep it"*, checkbox *Remove this provider's saved key*; in alto compare il pulsante a fumetto accanto a `?` → clic sul fumetto: dialogo **Manual assistant** (*"Answers only from the Forgia manual · ~anthropic/claude-sonnet-latest"*), domanda *"Where do I enter the API key for the assistant?"*, **Ask**: *"Searching the manual…"* poi la risposta in inglese con quattro citazioni `[8.12]` e il riquadro **"In the manual: 8.12 Manual assistant · pp. 49–50"** → clic su una citazione: dialogo **Manual** con il PDF aperto a pagina 49/64, sezione **8.12 Manual assistant** → di nuovo **System → Assistant** (tag **On**), spunta **Remove this provider's saved key**, **Save and use this provider** → toast **"Saved"**, tag **Off**, campo Key vuoto, checkbox sparita, fumetto scomparso dalla barra in alto; nota *"Each provider keeps its own key…"*.

Setup demo: `tools/demo_ep16_server.py` avvia il backend reale in modalità simulata e, solo per la registrazione, traduce in inglese i build log (come l'Ep. 08), restituisce una risposta inglese fissa con citazioni `[8.12]` per l'assistente (la ricerca BM25 sul manuale, le sezioni citate, le pagine e il PDF sono quelli veri), sostituisce il catalogo demo del backend simulato (un solo modello) con un elenco OpenRouter realistico (nomi e prezzi sono dati demo) e allunga di ~1,2 s la prova e la risposta così lo stato occupato si vede. `tools/reset_ep16.py` ricrea `acme-erp` con `main`, `staging/invoicing`, `feature/invoicing`, azzera `assistant_settings` (l'assistente parte **Off**), azzera il registro attività, crea l'utente `demo` e il token di sessione in `_work/ep16_session_token.txt`, scrive gli id in `_work/ep16_demo.json`; imposta `registration.status='never'`.

Rigenerazione: avviare `tools\demo_ep16_server.py` con il `.venv` del video, poi `python tools/make_vo_ep16.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep16.py` → `node tools/recorder/record_ep16.mjs` (3 clip: `enable`, `ask`, `off`; in sequenza: `enable` salva chiave e modello e attiva l'assistente, `ask` fa una domanda e apre il PDF, `off` rimuove la chiave e spegne l'assistente) → `python tools/assemble_ep16.py` → `python tools/make_srt_ep16.py` (legge i tempi da `_work/ep16_base.srt`).

## Episodio 15 — Advanced backups: S3/SFTP, retention and restore test (pronto)

In `ep15-advanced-backups/`: `ep15-advanced-backups.mp4` (1600×900, 30 fps, **1:54**, ~5,6 MB), sottotitoli `ep15-advanced-backups.{en,it,fr,es}.srt` (YouTube, 14 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep15** (e `/en/videos.html#ep15`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console reale in inglese (tema chiaro, admin `demo`), progetto `acme-erp` Odoo 19.0 Community (`main` produzione, `staging/invoicing` staging, `feature/invoicing` sviluppo) → **Project** → **Automatic backups**: Frequency da *Every day* a **Every 12 hours**, Time `03:00`, Keep automatic backups for `14` giorni, nota "Manual backups are never deleted automatically. A backup is always taken before every production update." → **Copies off the VPS**: **+ Add destination** → card SFTP `Office NAS` (Active, Address `192.168.1.50`, Port `22`, User `forgia`, Password, Destination folder `/forgia-backup`), **Test connection** → `Connection successful`; **+ Add destination** → tipo *S3 storage*: `Backblaze B2` (Endpoint `https://s3.eu-central-003.backblazeb2.com`, Bucket `acme-backup`, Access key, Secret key, cartella), **Test all** → entrambe `Connection successful` → **Save** (toast "Saved") → **Backup** → **Back up production now**: barra di progresso con fasi `copying the database`, `archiving the attachments`, `copying off the VPS 1/2 (Office NAS)`, `copying off the VPS 2/2 (Backblaze B2) · 99% · 12.0 MB written` (pulsante disabilitato durante il backup) → elenco backup: nuovo `Manual · main` — *copied off the VPS (2 destinations)*; `Daily · main` e `Manual · main` precedenti con lo stesso esito; `Before deploy · main` — *copied to some destinations only* (tooltip: Office NAS failed, Backblaze B2 OK) → ritorno a **Project**: retention `14` giorni e note su backup manuali e copie fuori dalla VPS → selezione di `staging/invoicing` → scheda **Backup** ("Restores go to the selected branch (staging/invoicing); outside production the database is neutralized.") → **Restore here** sul backup più recente → dialogo "Restore the backup?" ("The database and files of “staging/invoicing” will be replaced with those of the backup.") → **Confirm** → si apre il **Build log**: `Build 4 · Succeeded · restore of backup 4 · 12 lines` (`Restore of backup acme-erp/…-main-manual`, `$ odoo neutralize -d acme_erp__staging_invoicing_… --db-filter …`, `Modules in the repository: none`, `Service started: http://acme-erp-staging-invoicing.forgia.localhost`, `Outgoing emails captured by the mail catcher (none reach the recipients)`, `Build finished: success`).

Setup demo: `tools/demo_ep15_server.py` avvia il backend reale in modalità simulata e, solo per la registrazione, traduce in inglese i build log (come l'Ep. 08, più le righe di ripristino e neutralizzazione), fa riuscire `test_offsite` (rclone non è installato), simula la copia esterna di `_send_one` (circa un secondo per destinazione, successo), allunga `dump_db` a ~1,8 s scrivendo un file da 12 MB (barra di progresso visibile) e `restore_db` a ~1,2 s. `tools/reset_ep15.py` ricrea `acme-erp` con `main`, `staging/invoicing`, `feature/invoicing`, imposta backup giornalieri alle 03:00 con retention 14 giorni e nessuna destinazione, inserisce tre backup di produzione con i file (`manual` e `daily` copiati su 2 destinazioni, `pre-deploy` solo su una), azzera il registro attività, crea l'utente `demo` e il token di sessione in `_work/ep15_session_token.txt`, scrive gli id in `_work/ep15_demo.json`; imposta `registration.status='never'`.

Rigenerazione: avviare `tools\demo_ep15_server.py` con il `.venv` del video, poi `python tools/make_vo_ep15.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep15.py` → `node tools/recorder/record_ep15.mjs` (3 clip: `schedule`, `backup`, `restore`; in sequenza: `schedule` salva frequenza e destinazioni, `backup` crea un backup manuale, `restore` ripristina su `staging/invoicing`) → `python tools/assemble_ep15.py` → `python tools/make_srt_ep15.py` (legge i tempi da `_work/ep15_base.srt`).

## Episodio 14 — Forgia on a NAS / Docker Compose (pronto)

In `ep14-nas-docker-compose/`: `ep14-nas-docker-compose.mp4` (1600×900, 30 fps, **2:09**, ~5,2 MB), sottotitoli `ep14-nas-docker-compose.{en,it,fr,es}.srt` (YouTube, 15 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep14** (e `/en/videos.html#ep14`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: terminale (`nas — bash · ssh · docker compose`, comandi e output in inglese dei file reali `install-nas.sh`, `docker-compose.nas.yml`, `docker-compose.yml`, `docker-compose.local.yml`, `.env.example`) → requisiti: `uname -m` (`x86_64`), `docker --version && docker compose version` (Docker 27.5.1, Compose v2.40.3), `free -m` (3968 MB), `ss -tlnp` (80/443 di nginx/DSM; 8000/8080/2222 libere) → installazione Synology: `ssh admin@192.168.1.10`, `cd /volume1/docker && tar xzf forgia.tar.gz && cd forgia-backend && sudo sh install-nas.sh`: `1/5 System check`, `Architecture x86_64: ok`, `RAM: 3968 MB`, `NAS IP: 192.168.1.10`, `2/5 Folders and configuration`, `.env created (data in /volume1/docker/forgia-data)`, `SSH for collaborators: port 2222`, `3/5 Building and starting the containers`, `[+] Running 5/5` (mailpit, postgres, traefik, api Started), `4/5 Waiting for the console to answer`, `5/5 Downloading the Odoo 18 image (about 650 MB, once)`, `ok`, `Forgia is ready`, `Console: http://192.168.1.10:8000`, `Token: 7c1f…`, `Odoo instances: http://<project>.192-168-1-10.sslip.io:8080`, avviso su `sslip.io` e DNS rebinding → `cat .env` (BASE_DOMAIN `192-168-1-10.sslip.io`, CERT_RESOLVER vuoto, PUBLIC_PORT 8080, API_PORT 8000, DATA_DIR `/volume1/docker/forgia-data`, DATABASE_URL sqlite, PROD_WORKERS 0, SSH_PORT 2222), `docker compose -f docker-compose.nas.yml ps` (traefik `0.0.0.0:8080->80/tcp`, postgres 5432, api `8000->8000` e `2222->2222`, mailpit), `docker volume ls --filter name=forgia` (`forgia_pgdata`, `forgia_mailpit`, volume per istanza) e `ls /volume1/docker/forgia-data` (`backups forgia.db src tls`) → server con Docker: `sudo mkdir -p /srv/forgia/backups`, `cp .env.example .env`, `cat .env` (`odoo.example.com`, resolver `le`, SQLite in `/srv/forgia`, `ACME_EMAIL`, porte 80/443), `dig +short test.odoo.example.com` → `203.0.113.10`, `docker compose up -d --build` (5/5 Started), variante locale `docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build` (Console `http://localhost:8000`, istanze `http://project.forgia.localhost`) → console reale in configurazione NAS: **System → Status** (Containers 6/6: `forgia-api`, `forgia-postgres`, `forgia-traefik`, `forgia-mailpit`, `forgia-acme-erp-main-b28b7a`, `forgia-acme-erp-feature-invoicing-5c2226`), **← Projects** → `acme-erp` → `main` con indirizzo `acme-erp.192-168-1-10.sslip.io:8080`, **Rebuild** e branch `feature/invoicing`.

Setup demo: `tools/demo_ep14_server.py` avvia il backend reale in modalità simulata con la configurazione NAS (`FORGIA_BASE_DOMAIN=192-168-1-10.sslip.io`, HTTP semplice, `FORGIA_PUBLIC_PORT=8080`, `FORGIA_PROD_WORKERS=0`) e aggiunge il contenitore simulato `forgia-mailpit`; `tools/ep14_terminal.html` è il terminale delle scene (output inglese, comandi coerenti con i file reali del repository); `tools/reset_ep14.py` ricrea `acme-erp` con `main` e `feature/invoicing`, crea l'utente `demo` e il token di sessione in `_work/ep14_session_token.txt`, scrive gli id in `_work/ep14_demo.json`.

Rigenerazione: avviare `tools\demo_ep14_server.py` con il `.venv` del video, poi `python tools/make_vo_ep14.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep14.py` → `node tools/recorder/record_ep14.mjs` (5 clip: `requirements`, `install`, `services`, `compose`, `console`) → `python tools/assemble_ep14.py` → `python tools/make_srt_ep14.py` (legge i tempi da `_work/ep14_base.srt`).

## Episodio 13 — Custom domains and HTTPS (pronto)

In `ep13-custom-domains-https/`: `ep13-custom-domains-https.mp4` (1600×900, 30 fps, **1:58**, ~4,4 MB), sottotitoli `ep13-custom-domains-https.{en,it,fr,es}.srt` (YouTube, 14 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep13** (e `/en/videos.html#ep13`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, login admin `demo`), progetto `acme-erp` Odoo 19.0, branch `main` (Production) → scheda **Branch** → riquadro **Custom domains**: inserimento di `www.acme-erp.test`, `shop.acme-erp.test`, `erp.acme-erp.test` (uno per riga) → nota "In each domain's DNS create a CNAME record to `acme-erp.forgia.localhost` or an A record to `203.0.113.10`." → **Save domains** (toast "Domains saved") → **Check DNS**: `www.acme-erp.test` → **points here** (verde), `shop.acme-erp.test` → **points to another server (198.51.100.77)** (rosso), `erp.acme-erp.test` → **not in the DNS yet** (giallo), nota "Each domain's HTTPS certificate comes from Let's Encrypt by itself, a few minutes after the domain points here." → correzione del troubleshooting: si lascia solo `www.acme-erp.test`, di nuovo **Save domains** e **Check DNS** → verde + nota Let's Encrypt; voce sui record DNS sbagliati, propagazione, porta 80 → **System → Certificate**: "This installation uses a public certificate (Let's Encrypt) or no HTTPS: nothing to install." → terminale `https — bash · curl · openssl`: `curl -I http://www.acme-erp.test` → `HTTP/1.1 301 Moved Permanently`, `Location: https://www.acme-erp.test/`, `Server: Traefik`; `curl -I https://www.acme-erp.test` → `HTTP/2 200`, `content-type: text/html; charset=utf-8`, `server: odoo`; `openssl s_client … | openssl x509 -noout -subject -issuer -dates` → `subject=CN = www.acme-erp.test`, `issuer=C = US, O = Let's Encrypt, CN = R12`, `notBefore=Dec 22 13:20:00 2026 GMT`, `notAfter=Mar 22 13:20:00 2027 GMT`.

Setup demo: `tools/demo_ep13_server.py` avvia il backend reale in modalità simulata (log inglesi come l'Ep. 08), imposta `settings.cert_resolver='le'` e `http_port='80'` come su una VPS pubblica, e simula la risoluzione DNS: `acme-erp.forgia.localhost` e `www.acme-erp.test` → `203.0.113.10`, `shop.acme-erp.test` → `198.51.100.77`, `erp.acme-erp.test` → nessun IP (la scheda Branch, il form Custom domains, il salvataggio, il Check DNS reale `GET /api/branches/{id}/domains/check` e la scheda Certificate sono l'UI vera). `tools/ep13_terminal.html` è il terminale della scena finale con un esempio rappresentativo di output `curl -I` e `openssl s_client` (certificato Let's Encrypt su VPS pubblica). `tools/reset_ep13.py` ricrea `acme-erp` con `main`, `staging/invoicing`, `feature/invoicing`, azzera i domini personalizzati e il registro attività, crea l'utente `demo` e il token di sessione in `_work/ep13_session_token.txt`, scrive gli id in `_work/ep13_demo.json`; imposta `registration.status='never'`.

Rigenerazione: avviare `tools\demo_ep13_server.py` con il `.venv` del video, poi `python tools/make_vo_ep13.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep13.py` → `node tools/recorder/record_ep13.mjs` (4 clip: `domains`, `fix`, `certificate`, `verify`; `domains` salva i tre domini e `fix` li riduce a `www`: registrare in sequenza dopo il reset) → `python tools/assemble_ep13.py` → `python tools/make_srt_ep13.py` (legge i tempi da `_work/ep13_base.srt`).

## Episodio 12 — Forgia vs Odoo.sh (pronto)

In `ep12-forgia-vs-odoosh/`: `ep12-forgia-vs-odoosh.mp4` (1600×900, 30 fps, **1:58**, ~14,0 MB), sottotitoli `ep12-forgia-vs-odoosh.{en,it,fr,es}.srt` (YouTube, 14 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep12** (e `/en/videos.html#ep12`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: registrazione reale della pagina di confronto `forgiash.com/en/comparison.html` (in locale `http://127.0.0.1:8099/en/comparison.html`, servita da `forgia-site`): hero "Same workflow. Different ownership.", tabella funzione per funzione (19 righe: Area · Odoo.sh · Forgia · Bottom line) con verdetti **IT DEPENDS**, **FORGIA +**, **ODOO.SH +**, **TIE**; dove vince Forgia: Cost, Backups, Environments and deploys, Access and roles, Audit and API, Alerts, Language and help, Manual assistant, Extensions and system; dove vince Odoo.sh: Developer tools, Monitoring, Enterprise modules, High availability; dipendono: Infrastructure and data, Core updates, Public access and demo links, Version life cycle; alla pari: GitHub integration, Version migration; schede "Where Forgia wins" / "Where Odoo.sh wins"; "In numbers — A complete platform, on one server" (3 ambienti, 4 lingue, ∞ staging, 1 API REST con WebSocket); call to action "Choose control, or choose zero maintenance."; scheda finale "The end · Thank you for watching — Your server, your data." con Get started, All tutorials, Source code.

Setup: nessun backend, solo il sito statico locale (`python -m http.server 8099 --bind 127.0.0.1` in `forgia-site`); `record_ep12.mjs` registra 4 clip (intro, forgia, odoosh, cards) con scroll fluido e cursore su righe e verdetti. Rigenerazione: `python tools/make_vo_ep12.py` (Python di sistema, con `edge-tts`) → server statico su 8099 → `node tools/recorder/record_ep12.mjs` → `python tools/assemble_ep12.py` → `python tools/make_srt_ep12.py` (legge i tempi da `_work/ep12_base.srt`).

## Episodio 11 — API and automation (pronto)

In `ep11-api-automation/`: `ep11-api-automation.mp4` (1600×900, 30 fps, **1:41**, ~3,9 MB), sottotitoli `ep11-api-automation.{en,it,fr,es}.srt` (YouTube, 16 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep11** (e `/en/videos.html#ep11`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: terminale API (`api — bash · curl · WebSocket`, pagina locale `tools/ep11_terminal.html` servita dalla stessa origine della console, che esegue chiamate HTTP e WebSocket reali al backend; i comandi sono mostrati in forma `curl`/`websocat`) → `export API=...`, `export TOKEN=$(cat ~/.forgia_token)`, `GET /api/projects` (`acme-erp`, Odoo 19.0, `acme/odoo-addons`, branch `main`, `staging/invoicing`, `feature/invoicing`) → `POST /api/projects/1/branches` con `{"name":"feature/api","stage":"dev"}`: risposta `{ id: 4, name: "feature/api", stage: "dev", url: "http://acme-erp-feature-api.forgia.localhost", last_build: { id: 4, status: "queued", trigger: "create" } }` → commenti con gli altri endpoint (`# rebuild  POST /branches/4/builds`, `# backup   POST /projects/1/backups`, `# promote  POST /branches/4/merge`) → `/docs` (Swagger UI reale: Forgia 0.1.0 OpenAPI 3.1, pulsante Authorize, elenco endpoint con `/api/projects`, `/api/branches/{bid}/builds`, …) → `POST /api/branches/4/builds`: `{ id: 5, branch_id: 4, trigger: "manual", status: "queued" }` → `websocat "ws://127.0.0.1:8000/api/ws/builds/5?token=$TOKEN"`: log reale in diretta (`Project acme-erp · branch feature/api (dev) · Odoo 19.0 Community`, checkout, `Development: new database with demo data`, `odoo -d acme_erp__feature_api_… -i base --with-demo …`, `Odoo version 19.0`, `Modules loaded.`, `Service started: http://acme-erp-feature-api.forgia.localhost`, mail catcher, `Build finished: success`), poi `-- WebSocket closed` e `build 5 · success · manual` → `websocat "ws://127.0.0.1:8000/api/ws/branches/3/shell?token=$TOKEN"`: `connected: /api/ws/branches/3/shell`, `odoo --version` → `{cmd, exit_code: 0, output: "Odoo Server 19.0\n"}`, `psql -c "select count(*) from res_users"` → output `4\n` → console su `#/p/1/b/4/build/5`: branch `feature/api` (Development), scheda **Build log** `Build 5 · Succeeded · manual rebuild · 13 lines` con le stesse righe → **System → Activity**: righe `emergency token · Admin` per `Shell command · acme-erp/feature/invoicing · psql -c "select count(*) from res_users"`, `Shell command · odoo --version`, `Rebuild · acme-erp/feature/api`, `Branch created · acme-erp/feature/api · dev`, poi `demo · Admin · Signed in · password`.

Setup demo: `tools/demo_ep11_server.py` avvia il backend reale in modalità simulata, traduce in inglese i build log (come l'Ep. 08), rallenta alcuni passi (`rt.delay = 0.50`, sleep extra su ensure_network/stop/start_service) così il log in streaming via WebSocket dura qualche secondo, e restituisce output inglesi realistici per i comandi demo della shell (`odoo --version`, query `psql`, `ls`). `tools/reset_ep11.py` ricrea `acme-erp` con `main`, `staging/invoicing`, `feature/invoicing`, azzera il registro attività, crea l'utente `demo` e il token di sessione in `_work/ep11_session_token.txt`, scrive token API e id in `_work/ep11_demo.json`; imposta `registration.status='never'`. `record_ep11.mjs` registra 6 clip: `intro`, `branch`, `docs`, `build`, `shell`, `console` (i clip `branch`/`build`/`shell` modificano lo stato: azzerare con `reset_ep11.py` prima di registrare e registrare nell'ordine; per ri-registrare `intro` dopo, azzerare e registrare solo `intro`).

Rigenerazione: avviare `tools\demo_ep11_server.py` con il `.venv` del video, poi `python tools/make_vo_ep11.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep11.py` → `node tools/recorder/record_ep11.mjs` → `python tools/assemble_ep11.py` → `python tools/make_srt_ep11.py` (legge i tempi da `_work/ep11_base.srt`).

## Episodio 10 — Standby server and promote (pronto)

In `ep10-standby-server-promote/`: `ep10-standby-server-promote.mp4` (1600×900, 30 fps, **1:48**, ~4,8 MB), sottotitoli `ep10-standby-server-promote.{en,it,fr,es}.srt` (YouTube, 14 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep10** (e `/en/videos.html#ep10`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console primaria in inglese (tema chiaro, login admin `demo`, progetto `acme-erp` Odoo 19.0 con `main`, `staging/invoicing` e `feature/invoicing`) → **System → Standby server** (non collegata): introduzione (replica in streaming del database e copia dei file ogni pochi minuti) e form **Install the standby** → IP `80.211.10.20`, password di root, **Install the standby**: toast "Installation started", "Standby installation running · 80.211.10.20 · connecting to the VPS… / installing on the standby…" e log (`== connect`, `== key`, `== package`, `== upload`, `== install`, `1/7 System check`, … `7/7 Starting the standby`, `Standby ready`) → vista collegata: "Standby · 80.211.10.20 · connected on 22 Dec 13:27", **Database replication** `streaming` ("lag 1 s · 1024 KB to apply · kept for it 50.0 MB (at most 8GB)"), **File copy** `done` ("just now · 3 instances · 42 s · free disk on the standby 38.0 GB"), "Standby installation completed · 80.211.10.20 · just now" con **Show the log** → intervallo copia file da ogni 5 a **ogni 10 minuti** → **Save**: toast "Saved: the standby uses it from the next copy" → nota **If this server stops** (apri la console della riserva, **Promote**, poi sposta il DNS), pulsanti **Open the standby's console**, **Update the standby**, **New code (reinstall the standby)**, **Disconnect the standby** → console della riserva (secondo processo, porta 8001, ruolo standby, token di emergenza): titolo **Standby server**, "Copy of 80.211.10.10 · this server: 80.211.10.20", statistiche **Database replication streaming** ("last change received just now"), **File copy done**, **Domain forgia.localhost** ("stays the same: move the DNS to 80.211.10.20"), pannello **Promote the standby** con avviso "There is no going back" → campo di conferma `PROMOTE` → **Promote**: toast "Promotion started", riquadro "Promotion running: do not close anything, it takes a few minutes." con log progressivo (`1/6 Stopping the automatic copy from the primary`, `2/6 Last file copy, if the primary still answers`, `Copy completed in 41s (3 volumes)`, `3/6 Isolating the old primary`, `4/6 Postgres becomes the primary database`, `Postgres accepts writes…`, `5/6 Forgia configuration`, `6/6 Starting the full Forgia`, `Standby promoted: this is now the primary server`, `The instances restart one by one (production first)… failover builds.`, `Now move the DNS record… to the IP 80.211.10.20.`) → "Promotion completed: this is now the primary server." (statistiche: Database replication `promoted`, File copy `done`).

Setup demo: `tools/demo_ep10_server.py` avvia il backend reale primario in modalità simulata, traduce in inglese i build log (come l'Ep. 08), simula l'installazione della riserva (chiave SSH, upload, passi di `install-riserva.sh` in inglese, configurazione e stato copia file salvati) e fa rispondere Postgres come riserva in streaming (lag 0,8 s, slot riservato 50 MB). `tools/demo_ep10_standby_server.py` avvia un secondo processo Forgia con `FORGIA_ROLE=standby` sulla porta 8001 e la sua cartella `_work/ep10_standby` (`riserva.conf`, `stato-sync.json`): Postgres risponde in recovery con `streaming`, e la promozione (host script) è simulata con le righe inglesi di `riserva.sh promuovi` scritte via via in `promuovi.log` e lo stato in `promozione`. `python tools/reset_ep10.py` (con il `.venv` del video, dopo l'avvio dei due server e senza riavviarli; il primario gira dalla cartella `video` e usa `video\forgia.db`) ricrea `acme-erp` con `main`, `staging/invoicing`, `feature/invoicing`, azzera lo stato riserva del primario (`fake-data\standby`), riscrive `riserva.conf` e lo stato copia della riserva, crea l'utente `demo` e il token di sessione in `_work/ep10_session_token.txt`, `registration.status='never'`.

Rigenerazione: avviare `tools\demo_ep10_server.py` e `tools\demo_ep10_standby_server.py` con il `.venv` del video, poi `python tools/make_vo_ep10.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep10.py` → `node tools/recorder/record_ep10.mjs` (Chrome: 3 clip, install, paired, standby; usa il token di emergenza per la pagina della riserva) → `python tools/assemble_ep10.py` → `python tools/make_srt_ep10.py` (legge i tempi da `_work/ep10_base.srt`).

## Episodio 09 — JupyterLab editor and manual assistant (pronto)

In `ep09-jupyterlab-manual-assistant/`: `ep09-jupyterlab-manual-assistant.mp4` (1600×900, 30 fps, **1:43**, ~4,6 MB), sottotitoli `ep09-jupyterlab-manual-assistant.{en,it,fr,es}.srt` (YouTube, 15 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep09** (e `/en/videos.html#ep09`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, login admin `demo`), progetto `acme-erp` Odoo 19.0 → branch `feature/invoicing` (Development) → pulsanti **Editor** e **Restart Odoo** → clic **Editor**: toast "Preparing the editor: the first time it takes a few minutes, the tab opens by itself." → **JupyterLab** locale: file browser (`acme_invoicing/`, `explore.ipynb`, `README.md`), apertura di `acme_invoicing/models/account_move.py` (`acme_priority`, `action_post`) → `explore.ipynb` con kernel **Odoo shell** (barra di stato "Odoo shell · Idle") → tre celle eseguite (`env['res.partner'].search_count(...)` → `8`; `partners.mapped('name')` → elenco; creazione di `Ribbon Studio`, `env.cr.commit()`, `partner` → `res.partner(42,)`) → **File → New → Terminal**: `odoo-update acme_invoicing` (log del modulo e `Modules loaded.`) → ritorno nella console: **Restart Odoo** (toast "Odoo restarted: it answers again in a few seconds") → scheda **Branch** (sviluppo, Automatic build on every GitHub push) → assistente del manuale (bolla accanto a **?**): domanda "How do I restart Odoo after editing the code?" → risposta con tre citazioni `[6.13]` e fonte "6.13 Online editor · pp. 34–35" → clic sulla citazione: finestra **Manual** con il PDF aperto a pagina 34 (sezione 6.13 Online editor) → **System → Assistant**: tag "On · OpenRouter · ~anthropic/claude-sonnet-latest", fornitore "OpenRouter · key saved · in use", chiave salvata (…1d3e), API address, Model.

Setup demo: `tools/demo_ep09_server.py` avvia il backend reale in modalità simulata, traduce in inglese le righe dei build log (come l'Ep. 08), risponde all'assistente con una risposta fissa in inglese che cita `[6.13]` (la ricerca BM25 sul manuale, le sezioni trovate, le pagine e il PDF sono quelli veri) e indirizza il pulsante Editor al JupyterLab locale. `tools/demo_ep09_ide.py` serve il checkout del branch con un vero JupyterLab 4.7 su `http://127.0.0.1:8899/__forgia/ide/lab` e il kernel "Odoo shell": `tools/ep09_ide_files.py` scrive il modulo demo `acme_invoicing` (con `account_move.py` e la sua view) e il notebook `explore.ipynb` nel checkout, l'`odoo_env.py` del kernel (ambiente `env` superuser simulato in memoria sul database del branch, `env.cr.commit()`) e il comando `odoo-update` (log simulato). `python tools/reset_ep09.py` (da eseguire con il `.venv` del video, dopo l'avvio del demo server e senza riavviarlo; il demo server gira dalla cartella `video` e usa `video\forgia.db`) ricrea `acme-erp` con `main` (prod) e `feature/invoicing` (dev), scrive i file demo nel checkout, configura l'assistente (OpenRouter, chiave demo, modello predefinito), crea l'utente `demo` e il token di sessione in `_work/ep09_session_token.txt`; imposta `registration.status='never'`.

Rigenerazione: installare JupyterLab in un Python separato (`pip install "jupyterlab>=4.2,<5"`; `demo_ep09_ide.py` usa `EP09_JLAB_PYTHON` o il venv in `%TEMP%\opencode\jlab-venv`), avviare `python tools\demo_ep09_ide.py` e `tools\demo_ep09_server.py` con `FORGIA_RUNTIME=fake`, poi `python tools/make_vo_ep09.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep09.py` → `node tools/recorder/record_ep09.mjs` (registra con Chrome i 5 clip: console, lab, notebook, restart, assistant; azzera da solo il workspace di JupyterLab) → `python tools/assemble_ep09.py` → `python tools/make_srt_ep09.py` (legge i tempi da `_work/ep09_base.srt`).

## Episodio 08 — Staging, branches and promotion to production (pronto)

In `ep08-staging-branches-promotion/`: `ep08-staging-branches-promotion.mp4` (1600×900, 30 fps, **1:19**, ~4,0 MB), sottotitoli `ep08-staging-branches-promotion.{en,it,fr,es}.srt` (YouTube, 11 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep08** (e `/en/videos.html#ep08`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, login admin `demo`), progetto `acme-erp` Odoo 19.0 → branch `main` (Production) → scheda **Branch** (nota sulla produzione aggiornata da push o da **Deploy to production**) → **STAGING → + Branch**: nuovo branch `staging/invoicing` di tipo **Staging** → Build 4 (Running → Succeeded): "Staging: copy of the production database (main)", `odoo neutralize`, "Outgoing emails captured by the mail catcher (none reach the recipients): Email tab", "Service started", "Build finished: success" → scheda **Branch** dello staging (Copy the production database again at the next build; Automatic build on every GitHub push) → **DEVELOPMENT → + Branch**: nuovo branch `feature/invoicing` di tipo **Development** → Build 5 ("Development: new database with demo data", "Tests disabled in the project") → scheda **Branch** (Development builds: Database between builds ≈ demo data, copia neutralizzata della produzione, database mantenuto tra le build) → **Deploy to production** → conferma ("The branch “feature/invoicing” will be merged on GitHub into the production branch, then the deploy starts with an automatic backup.") → toast "Production deploy started" → Build 6 di `main` ("merge of feature/invoicing", "Pre-deploy backup: dump of acme_erp__main_b28b7a", "Backup completed", "Service started", "Build finished: success") → scheda **Backup** di `main` (Before deploy, Manual, Before deploy; dimensioni 12.0 MB; Restore here).

Setup demo: `tools/demo_ep08_server.py` avvia il backend reale in modalità simulata e, solo in quel processo, traduce in inglese le righe dei build log (scritte in italiano dal backend), mostra `demo` come autore dei commit simulati, scrive dump simulati di dimensioni realistiche (12 MB) per i backup e rallenta alcuni passi simulati così le build si vedono Running → Succeeded. `python tools/reset_ep08.py` (da eseguire con il `.venv` del video, dopo l'avvio del demo server e senza riavviarlo) ricrea `acme-erp` con `main` (prod), `feature/report` (dev), una build manuale in più, un backup manuale, l'utente `demo` e il token di sessione in `_work/ep08_session_token.txt`; imposta `registration.status='never'` per evitare la finestra di registrazione all'accesso.

Rigenerazione: avviare `demo_ep08_server.py` con `FORGIA_RUNTIME=fake`, poi `python tools/make_vo_ep08.py` (Python di sistema, con `edge-tts`) → `.venv\Scripts\python.exe tools/reset_ep08.py` → `node tools/recorder/record_ep08.mjs` → `python tools/assemble_ep08.py` → `python tools/make_srt_ep08.py` (legge i tempi da `_work/ep08_base.srt`).

## Episodio 07 — Themes, roles and audit log (pronto)

In `ep07-themes-roles-audit-log/`: `ep07-themes-roles-audit-log.mp4` (1600×900, 30 fps, **1:12**, ~3,1 MB), sottotitoli `ep07-themes-roles-audit-log.{en,it,fr,es}.srt` (YouTube, 9 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep07** (e `/en/videos.html#ep07`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, login admin `demo`), branch `feature/report` → selettore **Theme** nella barra in alto: dark, midnight blue, sky blue, automatic, light → click su `demo · Admin` → finestra **Your account** → **Two-step verification → Turn on** (QR + chiave, codice TOTP calcolato e inserito) → **Confirm**, tag "on" e toast "Two-step verification is on" → scheda **Collaborators** (Admin / Tester / Developer; `marco` da Developer a Tester, toast "Role changed") → pulsante **Open as…** (dialog con Mitchell Admin, Marc Demo, Giulia Bianchi, Joel Willis portal) → **System → Activity** (registro: "Collaborator added or changed · acme-erp/marco · developer -> tester", "Two-step verification · demo · turned on", "Signed in · password").

Setup demo: `tools/demo_ep07_server.py` avvia il backend reale in modalità simulata e aggiunge solo l'elenco utenti Odoo per **Open as**. `python tools/reset_ep07.py` ricrea il progetto (Odoo 19.0), gli utenti `demo` (admin Forgia), `giulia` (Tester) e `marco` (Developer), pulisce il registro e salva il token di sessione in `_work/ep07_session_token.txt`.

Rigenerazione: avviare `demo_ep07_server.py` con `FORGIA_RUNTIME=fake`, poi `python tools/make_vo_ep07.py` → `python tools/reset_ep07.py` → `node tools/recorder/record_ep07.mjs` → `python tools/assemble_ep07.py` → `python tools/make_srt_ep07.py` (legge i tempi da `_work/ep07_base.srt`).

## Episodio 06 — Monitoring and diagnostics (pronto)

In `ep06-monitoring-diagnostics/`: `ep06-monitoring-diagnostics.mp4` (1600×900, 30 fps, **1:18**, ~4,3 MB), sottotitoli `ep06-monitoring-diagnostics.{en,it,fr,es}.srt` (YouTube, 11 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep06** (e `/en/videos.html#ep06`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, login admin `demo`), progetto `acme-erp` Odoo 19.0, branch `feature/report` → scheda **Monitoring** (CPU e memoria live ogni 3 s, storico 24 ore CPU/Memoria con picchi) → **Slow queries** (soglia 500 ms, tabella "The heaviest" con query raggruppate e elenco 8 query) → **Build log** (14 righe: checkout, moduli, avvio servizio) → **Server log** (richieste, cron, warning) → **Shell** (`odoo --version` → Odoo Server 19.0; `psql -c "select count(*) from res_users"` → 4) → **Email** (3 email catturate, 1 non letta; apertura di "Your quotation S00042").

Setup demo: `tools/demo_ep06_server.py` avvia il backend reale in modalità simulata aggiungendo, solo in quel processo, dati demo per i pannelli diagnostici: log Postgres per le query lente (`pg_log_text`), Server log Odoo più ricco, risposte shell in inglese e un'API Mailpit locale su `127.0.0.1:8025` con 3 email per `feature/report`. `python tools/reset_ep06.py` ricrea il progetto, imposta `slow_ms=500` su `feature/report`, inserisce 360 campioni CPU/memoria per il grafico storico, riscrive in inglese il log dell'ultima build e crea l'utente `demo` con token di sessione in `_work/ep06_session_token.txt`.

Rigenerazione: avviare `demo_ep06_server.py` con `FORGIA_RUNTIME=fake`, poi `python tools/make_vo_ep06.py` → `python tools/reset_ep06.py` → `node tools/recorder/record_ep06.mjs` → `python tools/assemble_ep06.py` → `python tools/make_srt_ep06.py` (legge i tempi da `_work/ep06_base.srt`).

## Episodio 05 — Public demo link for customers (pronto)

In `ep05-public-demo-link/`: `ep05-public-demo-link.mp4` (1600×900, 30 fps, **1:10**, ~3,5 MB), sottotitoli `ep05-public-demo-link.{en,it,fr,es}.srt` (YouTube, 10 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep05** (e `/en/videos.html#ep05`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, login come utente admin `demo`) → `acme-erp` (Odoo 19.0 · Community), branch `feature/report` → scheda **Branch** → **Public link for clients** → spunta **Public link on** → **Enter Odoo as** `marc.demo`, **Expiry** 30 giorni → **Save** (toast "Public link on"; nota "Expires on 20/01/2027 · Odoo user: marc.demo" e URL generato) → **Copy** (toast "Copied") → **New link** e conferma (toast "New link created", nuovo token) → **System → Activity** (registro: due voci "Public link" di `demo · Admin`, con `on, Odoo: marc.demo, until 2027-01-20` e `new link`, più "Signed in").

Setup demo: `python tools/reset_ep05.py` ricrea `acme-erp` su Odoo 19.0 con `main`, `staging`, `feature/report`, azzera registro e utenti, crea l'utente admin `demo` (password `ForgiaDemo2026!`), fa il login e salva il token di sessione in `_work/ep05_session_token.txt` (usato da `record_ep05.mjs` così il registro mostra `demo` invece del token di emergenza).

Rigenerazione: `python tools/make_vo_ep05.py` → `python tools/reset_ep05.py` (console demo locale avviata) → `node tools/recorder/record_ep05.mjs` → `python tools/assemble_ep05.py` → `python tools/make_srt_ep05.py` (legge i tempi da `_work/ep05_base.srt`).

## Episodio 04 — Odoo updates and version migration (pronto)

In `ep04-odoo-updates-migration/`: `ep04-odoo-updates-migration.mp4` (1600×900, 30 fps, **1:51**, ~6,9 MB), sottotitoli `ep04-odoo-updates-migration.{en,it,fr,es}.srt` (YouTube, 15 battute) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep04** (e `/en/videos.html#ep04`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, dati demo `acme-erp`) → **System → Odoo updates** (pianificazione di Odoo 18.0, ultimo aggiornamento, prossima esecuzione) → **What changed** (changelog: sicurezza, correzioni con importanti, migliorie, altre modifiche) → **Save schedule** (toast "Odoo 18.0 schedule saved") → **← Projects** → `acme-erp` → **Development → feature/report** → scheda **Branch** → **Odoo version 19.0** → **Save** e conferma (database ricreato da zero, build Succeeded) → scheda **Branch** → **Database upgrade** → codice abbonamento `ACME-2026-0001` → **Test the upgrade** e conferma (build "migration of main to Odoo 19.0" Succeeded; **Download the report**) → **Upgrade production** (di nuovo codice abbonamento + nome progetto `acme-erp`) → **Upgrade production to Odoo 19.0** e conferma → build di produzione "production upgrade to Odoo 19.0" Succeeded, header e sidebar su **Odoo 19.0 · Community**.

Setup demo: la pagina **Odoo updates** usa la cartella Enterprise simulata `_work/fake-enterprise/18.0` (avviare la console con `FORGIA_ENTERPRISE_DIR=c:\odoo\forgia\video\_work\fake-enterprise`) e un piano di aggiornamento Odoo 18.0 nel DB demo (`forgia.db`, tabella `update_plans`: settimanale, domenica 04:00, Enterprise + Community, rebuild dev, ultimo aggiornamento riuscito con changelog di 5 commit). La migrazione di prova e quella di produzione richiedono un codice di abbonamento Enterprise nella richiesta, perché il database simulato non ha `database.enterprise_code`: nel video si digita `ACME-2026-0001`.

Rigenerazione: `python tools/make_vo_ep04.py` → `python tools/reset_ep04.py` (ricrea `acme-erp` con `main`, `staging`, `feature/report`; la console demo locale deve essere avviata) → `node tools/recorder/record_ep04.mjs` → `python tools/assemble_ep04.py` → `python tools/make_srt_ep04.py` (legge i tempi da `_work/ep04_base.srt`, scritto da `assemble_ep04.py`).

## Episodio 03 — Backups and restore (pronto)

In `ep03-backups-restore/`: `ep03-backups-restore.mp4` (1600×900, 30 fps, **1:40**, ~4,3 MB), sottotitoli `ep03-backups-restore.{en,it,fr,es}.srt` (YouTube) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep03** (e `/en/videos.html#ep03`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, dati demo `acme-erp`) → scheda **Backup** (backup già presenti) → **Back up production now** (nuovo backup manuale, toast "Backup completed") → scheda **Project** (backup automatici: frequenza, orario, giorni di conservazione, backup anche per lo staging) → copie fuori sede: **+ Add destination** → destinazione **SFTP** `Office NAS` (`nas.example.com`, utente `forgia`, password, Test connection) → **Save** → ritorno alla scheda **Backup** → **Restore here** → conferma nel dialogo → il ripristino è una build (`Succeeded · restore`) nella scheda **Build**, l'elenco backup resta → nota finale su **System › Import from Odoo.sh**.

Rigenerazione: `python tools/make_vo_ep03.py` → `node tools/recorder/record_ep03.mjs` (richiede la console demo locale avviata con progetto demo `acme-erp` e almeno un backup nella lista; cancellare eventuali progetti extra come `acme-shop`) → `python tools/assemble_ep03.py` → `python tools/make_srt_ep03.py`. Nota: la registrazione aggiunge la destinazione fuori sede `Office NAS` alle impostazioni del progetto demo; per rigirare da zero conviene ricreare il progetto demo.

## Episodio 02 — Your first project and deploy from GitHub (pronto)

In `ep02-first-project/`: `ep02-first-project.mp4` (1600×900, 30 fps, **1:47**, ~4,1 MB), sottotitoli `ep02-first-project.{en,it,fr,es}.srt` (YouTube) e `.vtt` (sito), `thumbnail.png`, `script.md` (storyboard + metadati YouTube). Pubblicato sul sito in **https://forgiash.com/video.html#ep02** (e `/en/videos.html#ep02`, ecc.) con menu sottotitoli IT/EN/FR/ES.

Contenuto: console in inglese (tema chiaro, dati demo) → **New project** (`acme-shop`, Odoo 18.0, Community, repo `acme/odoo-shop`, token) → **Create and start** → scheda **Build** con la prima build già riuscita → scheda **Project** (webhook: Payload URL, copia, Secret, Check the webhook, repository) → nuovo branch **feature/margins** dalla barra laterale DEVELOPMENT → build del branch → scheda **Branch** (Automatic build on every GitHub push) → **Deploy to production**.

Rigenerazione: `python tools/make_vo_ep02.py` → `node tools/recorder/record_ep02.mjs` (richiede la console demo locale avviata e progetto demo `acme-erp` senza `acme-shop`) → `python tools/assemble_ep02.py` → `python tools/make_srt_ep02.py`.

## Episodio 01 — Install Forgia in 4 commands (pronto)

| File | Descrizione |
|---|---|
| `ep01-installazione/ep01-install-forgia.mp4` | Video 1600×900, 30 fps, H.264 + AAC, **1:51**, ~3,8 MB |
| `ep01-installazione/ep01-install-forgia.srt` | Sottotitoli inglesi (17 battute) |
| `ep01-installazione/thumbnail.png` | Copertina 1280×720 (inglese) |
| `ep01-installazione/script.md` | Storyboard, testi voce, metadati YouTube (titolo, descrizione, capitoli, tag) |

Contenuto (tutto girato in inglese):

1. **0:00 Title card** — «Install Forgia in 4 commands»
2. **0:12 What you need** — registrazione reale di `forgiash.com/en/install.html#requisiti`
3. **0:33 The four commands** — pagina Installazione, clic su **Copy** e comandi `scp`, `ssh`, `tar`, `install-vps.sh`
4. **0:52 Domain or sslip.io** — scheda **Manual** (record DNS jolly) e ritorno a **VPS** (nota sslip.io)
5. **1:07 Sign in to the console** — console Forgia reale in inglese, tema chiaro: **Use the emergency token**, token digitato, **Sign in**
6. **1:21 Your projects** — progetto demo `acme-erp` (stato, versione Odoo, repository, branch), **Open ›**, schermata progetto con main / staging / development e le schede Build, Backup, Monitoring, Shell…
7. **1:40 Next steps** — guida, manuali, GitHub

## Come è prodotto (tutto rigenerabile)

```
video/
├── README.md
├── ep01-installazione/            video, srt multilingua, thumbnail, script.md
├── ep02-first-project/            video, srt/vtt multilingua, thumbnail, script.md
├── ep03-backups-restore/          video, srt/vtt multilingua, thumbnail, script.md
├── ep04-odoo-updates-migration/   video, srt/vtt multilingua, thumbnail, script.md
├── ep05-public-demo-link/         video, srt/vtt multilingua, thumbnail, script.md
├── ep06-monitoring-diagnostics/   video, srt/vtt multilingua, thumbnail, script.md
├── ep07-themes-roles-audit-log/   video, srt/vtt multilingua, thumbnail, script.md
├── ep08-staging-branches-promotion/ video, srt/vtt multilingua, thumbnail, script.md
├── _work/                         intermedi (rigenerabili)
│   ├── fake-data/                 dati della console demo locale (acme-erp)
│   ├── vo/                        voci MP3 per frase + timings.json
│   ├── rec/                       registrazioni Playwright (.webm + rec.json)
│   └── build/                     clip e audio assemblati
└── tools/
    ├── make_vo.py, make_vo_ep02.py, make_vo_ep03.py, make_vo_ep04.py, make_vo_ep05.py, make_vo_ep06.py, make_vo_ep07.py, make_vo_ep08.py          voce inglese (edge-tts en-US-BrianNeural), una frase alla volta
    ├── assemble_ep01.py, assemble_ep02.py, assemble_ep03.py, assemble_ep04.py, assemble_ep05.py, assemble_ep06.py, assemble_ep07.py, assemble_ep08.py   monta registrazioni + voce, card iniziale/finale, SRT, copertina
    ├── make_srt.py, make_srt_ep02.py, make_srt_ep03.py, make_srt_ep04.py, make_srt_ep05.py, make_srt_ep06.py, make_srt_ep07.py, make_srt_ep08.py        sottotitoli IT/EN/FR/ES in SRT (YouTube) e VTT (sito)
    ├── reset_ep04.py          reset dei dati demo per l'Ep. 04 (acme-erp + main/staging/feature/report)
    ├── reset_ep05.py          reset dati Ep. 05 (acme-erp Odoo 19.0, utente demo, registro pulito, token sessione)
    ├── demo_ep06_server.py    server demo Ep. 06 (slow queries, server log, shell, mail catcher su :8025)
    ├── reset_ep06.py          reset dati Ep. 06 (progetto, soglia 500 ms, metriche, build log, utente demo)
    ├── demo_ep07_server.py    server demo Ep. 07 (elenco utenti Odoo per Open as)
    ├── reset_ep07.py          reset dati Ep. 07 (progetto, utenti giulia/marco, ruoli, registro pulito, login demo)
    ├── demo_ep08_server.py    server demo Ep. 08 (build log in inglese, delay simulati, dump backup 12 MB, autore demo)
    ├── reset_ep08.py          reset dati Ep. 08 (acme-erp main + feature/report, build, backup, utente demo)
    └── recorder/
        ├── package.json
        ├── record_ep01.mjs        registrazione Playwright Chromium 1600×900 (sito + console)
        ├── record_ep02.mjs        registrazione console Ep. 02 (crea acme-shop e feature/margins)
        ├── record_ep03.mjs        registrazione console Ep. 03 (backup manuale + destinazione SFTP Office NAS)
        ├── record_ep04.mjs        registrazione console Ep. 04 (Odoo updates, migrazione 19.0, upgrade produzione)
        ├── record_ep05.mjs        registrazione console Ep. 05 (link pubblico, copia, nuovo link, registro attività)
        ├── record_ep06.mjs        registrazione console Ep. 06 (monitoring, slow queries, log, shell, email)
        ├── record_ep07.mjs        registrazione console Ep. 07 (temi, 2FA, ruoli, Open as, registro attività)
        ├── record_ep08.mjs        registrazione console Ep. 08 (staging, branch di sviluppo, Deploy to production, backup)
        ├── test_video_page.mjs    test del player/sottotitoli sul sito
        └── test_video_page3.mjs   test della pagina Video con i tre episodi (Ep. 01–03)
```

### 1. Console Forgia locale per la registrazione (modalità simulata)

Le riprese della console usano la **console Forgia reale** (`c:\odoo\forgia\Forgia-repo`) avviata in modalità simulata (`FORGIA_RUNTIME=fake`), con un progetto demo `acme-erp` (branch `main`, `staging`, `feature/report` e un backup). Nessun dato reale dei clienti.

```powershell
# dipendenze (una volta sola)
python -m venv c:\odoo\forgia\video\.venv
c:\odoo\forgia\video\.venv\Scripts\python.exe -m pip install -r c:\odoo\forgia\Forgia-repo\requirements-dev.txt

# avvio console demo (porta 8000)
cd c:\odoo\forgia\Forgia-repo
$env:FORGIA_RUNTIME="fake"; $env:FORGIA_API_TOKEN="f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
$env:FORGIA_DATA_DIR="c:\odoo\forgia\video\_work\fake-data"; $env:FORGIA_CERT_RESOLVER=""
c:\odoo\forgia\video\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

I dati demo sono in `_work/fake-data` (SQLite). Per ricrearli da zero: avviare la console, poi via API con il token qui sopra:

```powershell
$h = @{ Authorization = "Bearer f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3" }
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/projects -Headers $h -ContentType application/json -Body (@{name="acme-erp";repo="acme/odoo-addons";odoo_version="18.0";git_token="ghp_demo123";run_tests=$false} | ConvertTo-Json)
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/projects/1/branches -Headers $h -ContentType application/json -Body (@{name="staging";stage="staging"} | ConvertTo-Json)
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/projects/1/branches -Headers $h -ContentType application/json -Body (@{name="feature/report";stage="dev"} | ConvertTo-Json)
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/projects/1/backups -Headers $h -ContentType application/json -Body '{}'
```

**Importante**: la console in modalità simulata tiene lo stato dei container in memoria; se si riavvia il server dopo aver creato i dati demo, i branch risultano «stopped/failed». Quindi creare i dati demo **dopo** l'avvio e **non riavviare** il server prima della registrazione.

### 2. Voce

```powershell
python tools/make_vo.py
```

Genera `_work/vo/<scena>_<n>.mp3` e `_work/vo/timings.json` (durata di ogni frase). Voce: `en-US-BrianNeural` (edge-tts, `RATE="+3%"`). Testi in `SCENES` dentro `tools/make_vo.py`.

### 3. Registrazione (Playwright)

Requisiti (già installati): Node 22+, `video/tools/recorder/node_modules/playwright`, Chromium di Playwright.

```powershell
cd c:\odoo\forgia\video\tools\recorder
node record_ep01.mjs                 # tutte le scene (sito + console)
node record_ep01.mjs console         # solo una scena: site_need | site_commands | site_domain | console
```

- Browser Chromium headless 1600×900, `locale en-US`, tema chiaro; un cursore evidenziato (cerchio arancio) viene iniettato via JS per rendere visibile il puntatore.
- `forgiash.com` è mappato all'IP di GitHub Pages (`--host-resolver-rules`) perché il DNS locale (Tailscale) non lo risolve.
- La console viene registrata in inglese e tema chiaro impostando `localStorage.forgia.lang='en'` e `localStorage.forgia.theme='light'` prima del caricamento.
- Le azioni sono sincronizzate alle durate delle frasi in `timings.json`; `_work/rec/rec.json` salva i tempi chiave (lead, cut, ecc.).

### 4. Montaggio

```powershell
python tools/assemble_ep01.py
```

Taglia le registrazioni sulla lunghezza della voce, aggiunge le card iniziale/finale, genera `ep01-install-forgia.mp4`, `.srt` e `thumbnail.png`.

## Sottotitoli multilingua

`python tools/make_srt.py` genera i sottotitoli nelle quattro lingue dai tempi dell'SRT inglese:

- `ep01-installazione/ep01-install-forgia.{en,it,fr,es}.srt` → per **YouTube**: in YouTube Studio → Sottotitoli → carica un file per lingua (English, Italiano, Français, Español). Lo spettatore sceglie la lingua dall'ingranaggio del player.
- `ep01-installazione/ep01-install-forgia.{en,it,fr,es}.vtt` → copiati in `forgia-site/assets/video/` per il player HTML5 del sito.

## Video già incorporato nel sito

Il video Ep. 01 è pubblicato in:

- **https://forgiash.com/video.html** (e `/en/videos.html`, `/fr/videos.html`, `/es/videos.html`): pagina «Video» con l'elenco degli episodi, raggiungibile dalla voce **Video** nel menu in alto (dopo Installazione) di tutte le pagine;
- **https://forgiash.com/#video** (home) e **https://forgiash.com/installazione.html#video**.

Player HTML5 con poster locale, quattro tracce sottotitoli e menu **Sottotitoli** sotto il video (predefinito nella lingua del sito). Nessuna richiesta esterna.

Per aggiornare il video sul sito: rigenerare l'MP4, copiarlo in `forgia-site/assets/video/ep01-install-forgia.mp4`, rigenerare poster/VTT con `tools/make_srt.py`, poi `python tools/build.py` e push su `gh-pages` dal repository `forgia-site`.

## Pubblicazione su YouTube

1. Carica `ep01-install-forgia.mp4`; copertina `thumbnail.png`; titolo, descrizione, capitoli e tag da `ep01-installazione/script.md`.
2. Sottotitoli: carica i quattro `.srt` (English, Italiano, Français, Español) come tracce separate; lo spettatore sceglie la lingua nel player YouTube.
3. Visibilità: prima **Unlisted** per controllare, poi **Public**.
4. Manda ID/link del video per sostituire o affiancare il player locale sul sito.

## Piano della serie (inglese, console reale)

| Ep. | Titolo di lavoro | Contenuto | Stato |
|---|---|---|---|
| — | **Trailer: Forgia in 60 seconds** | Montaggio dagli episodi, card scure, home + LinkedIn (sottotitoli incisi) + channel trailer YouTube | **pronto** |
| 01 | Install Forgia in 4 commands | Requisiti, comandi, dominio/sslip.io, accesso alla console, progetti | **pronto** |
| 02 | Your first project and deploy from GitHub | Nuovo progetto, repository GitHub, webhook, prima build, branch di sviluppo, Deploy to production | **pronto** |
| 03 | Backups and restore | Pianificazione, pre-deploy, fuori sede SFTP/S3, ripristino, import da Odoo.sh | **pronto** |
| 04 | Odoo updates and version migration | Changelog, aggiornamento dev/staging, prova migrazione, upgrade produzione | **pronto** |
| 05 | Public demo link for customers | Link pubblico, utente Odoo, scadenza, registro | **pronto** |
| 06 | Monitoring and diagnostics | CPU/memoria, query lente, log, shell, mail catcher | **pronto** |
| 07 | Security, roles and audit log | Utenti, TOTP, ruoli, registro, temi console, Open as… | **pronto** |
| 08 | Staging, branches and promotion to production | Branch staging e sviluppo, copia neutralizzata, Deploy to production, backup pre-deploy | **pronto** |
| 09 | JupyterLab editor and manual assistant | Editor su dev/staging, notebook, Riavvia Odoo, assistente | **pronto** |
| 10 | Standby server and promote | Replica streaming, copia file, Promote, DNS | **pronto** |
| 11 | API and automation | Token, curl, WebSocket | **pronto** |
| 12 | Forgia vs Odoo.sh | Confronto onesto | **pronto** |
| 13 | Custom domains and HTTPS | DNS, certificato Let's Encrypt, verifica HTTPS e redirect, problemi comuni | **pronto** |
| 14 | Forgia on a NAS / Docker Compose | Requisiti, volumi e porte per NAS o server con Docker | **pronto** |
| 15 | Advanced backups: S3/SFTP, retention and restore test | Destinazioni esterne, frequenze 6/12 ore, giornaliera, settimanale, prova di ripristino | **pronto** |
| 16 | Turn on the AI assistant: provider, key and model | Sistema → Assistente, fornitore, chiave API, catalogo modelli (free), Salva e prova, domanda con citazioni e PDF, spegnimento | **pronto** |
| 17 | From Odoo.sh to Forgia: code, database and files | Progetto nuovo dallo stesso repository GitHub, branch di staging, zip di Odoo.sh, upload a blocchi, log dell'import, controllo e passaggio in produzione | **pronto** |
| 18 | The build failed, now what? Read the log, copy it, fix, rebuild | Log colorato, Copia tutto il log, tre errori tipici (requirements.txt, ParseError in una vista, dipendenza Odoo) e Ricostruisci fino alla build verde | **pronto** |

Per i prossimi episodi si riusa la stessa struttura: nuova cartella `epNN-.../`, nuovo `make_vo`/`record`/`assemble` (o parametri condivisi) e gli stessi dati demo.

## Incorporamento nel sito (quando ci sarà l'ID YouTube)

- Pagina «Video» (o riquadro in `installazione.html`): anteprima con `thumbnail.png` locale e iframe `youtube-nocookie.com/embed/<ID>` inserito solo al clic (nessuna richiesta esterna a pagina caricata).
- JSON-LD `VideoObject` e aggiornamento di `sitemap.xml`/`hreflang` se si aggiunge una pagina.
