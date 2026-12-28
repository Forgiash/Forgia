# -*- coding: utf-8 -*-
"""SEO metadata for the Forgia site: titles, descriptions, keywords, JSON-LD."""

SITE = "https://forgiash.com"
OG_IMAGE = SITE + "/assets/og-image.png"

OG_LOCALES = {"it": "it_IT", "en": "en_US", "fr": "fr_FR", "es": "es_ES"}
OG_LOCALE_NAMES = {"it": "Italian", "en": "English", "fr": "French", "es": "Spanish"}

META = {
    "it": {
        "home_name": "Home",
        "tagline": "Hosting Odoo self-hosted · alternativa a Odoo.sh",
        "free_note": "Open source e 100% gratuito: nessun canone di piattaforma, paghi solo il server; la licenza Odoo Enterprise, se usata, resta a parte.",
        "video0": {
            "name": "Forgia in 60 secondi — trailer ufficiale",
            "description": "Trailer in inglese di Forgia, hosting Odoo open source e 100% gratuito sul tuo server: deploy da GitHub, staging e produzione, backup fuori sede su NAS e S3, assistente AI sul manuale, domini con HTTPS, monitoraggio e server di riserva, API. Sottotitoli in quattro lingue.",
        },
        "video2": {
            "name": "Your first project and deploy from GitHub — Forgia tutorial, Episode 2",
            "description": "Tutorial in inglese di un minuto e mezzo: creare il primo progetto su Forgia, collegarlo a GitHub, leggere la prima build, aprire un branch di sviluppo e il deploy in produzione. Registrazione reale della console, sottotitoli in quattro lingue.",
        },
        "video3": {
            "name": "Backups and restore — Forgia tutorial, Episode 3",
            "description": "Tutorial in inglese: backup manuali e automatici, copie fuori sede SFTP o S3, ripristino in un clic e import da Odoo.sh. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video4": {
            "name": "Odoo updates and version migration — Forgia tutorial, Episode 4",
            "description": "Tutorial in inglese: pianificazione degli aggiornamenti Odoo, changelog delle novità, prova di migrazione a Odoo 19.0 su un branch di sviluppo e passaggio guidato della produzione. Registrazione reale della console Forgia, sottotitoli in quattro lingue. La migrazione mostrata è simulata, con dati dimostrativi: non passa dal servizio di Odoo.",
        },
        "video5": {
            "name": "Public demo link for customers — Forgia tutorial, Episode 5",
            "description": "Tutorial in inglese: link pubblico su un branch di sviluppo o staging, utente Odoo e scadenza, copia dell'indirizzo, nuovo link e controllo del registro delle attività. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video6": {
            "name": "Monitoring and diagnostics — Forgia tutorial, Episode 6",
            "description": "Tutorial in inglese: monitoraggio di CPU e memoria, query lente raggruppate, log di build e server, shell nel container ed email catturate. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video7": {
            "name": "Themes, roles and audit log — Forgia tutorial, Episode 7",
            "description": "Tutorial in inglese: i cinque temi della console, verifica in due passaggi con codice QR, ruoli di progetto, Apri come e registro delle attività. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video8": {
            "name": "Staging, branches and promotion to production — Forgia tutorial, Episode 8",
            "description": "Tutorial in inglese: branch di staging e di sviluppo, copia neutralizzata del database di produzione, Deploy to production con merge su GitHub e backup pre-deploy automatico. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video9": {
            "name": "JupyterLab editor and manual assistant — Forgia tutorial, Episode 9",
            "description": "Tutorial in inglese: editor JupyterLab su un branch di sviluppo con codice, terminale e notebook sulla shell di Odoo, Restart Odoo, odoo-update e assistente del manuale che risponde solo dal manuale e apre il PDF. Registrazione reale della console Forgia e di JupyterLab, sottotitoli in quattro lingue.",
        },
        "video10": {
            "name": "Standby server and promote — Forgia tutorial, Episode 10",
            "description": "Tutorial in inglese: server di riserva su una seconda VPS con replica in streaming del database e copia dei file, Promuovi con conferma PROMOTE, isolamento del vecchio principale, riavvio delle istanze come build failover e spostamento del DNS. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video11": {
            "name": "JupyterLab editor and manual assistant — Forgia tutorial, Episode 11",
            "description": "Tutorial in inglese: API REST di Forgia con token, elenco progetti, creazione di un branch, build in coda, log in diretta via WebSocket, shell del branch via WebSocket, documentazione interattiva /docs e registro attività. Registrazione reale dell'API e della console Forgia, sottotitoli in quattro lingue.",
        },
        "video12": {
            "name": "JupyterLab editor and manual assistant — Forgia tutorial, Episode 12",
            "description": "Tutorial in inglese: confronto onesto funzione per funzione tra Forgia e Odoo.sh, costo, backup, ambienti, strumenti di sviluppo, monitoraggio, aggiornamenti, alta affidabilità, API, dove vince Forgia, dove vince Odoo.sh, cosa dipende e limiti dichiarati. Registrazione della pagina di confronto di forgiash.com, sottotitoli in quattro lingue.",
        },
        "video13": {
            "name": "Domini personalizzati e HTTPS — tutorial Forgia, episodio 13",
            "description": "Tutorial in inglese: domini personalizzati su un branch, record DNS CNAME o A, verifica DNS con esito, certificato Let's Encrypt automatico, redirect HTTP-HTTPS, verifica con curl e openssl, problemi comuni su DNS e porta 80. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video14": {
            "name": "Forgia su un NAS o con Docker Compose — tutorial Forgia, episodio 14",
            "description": "Tutorial in inglese: Forgia su NAS Synology con install-nas.sh o su un server con Docker e Docker Compose, requisiti, porte 8000 e 8080, volumi, file .env, compose principale e variante locale, console dopo l'installazione. Registrazione della console Forgia e passi da terminale, sottotitoli in quattro lingue.",
        },
        "video15": {
            "name": "Backup avanzati: S3/SFTP, retention e prova di ripristino — tutorial Forgia, episodio 15",
            "description": "Tutorial in inglese: backup avanzati in Forgia, frequenza ogni 6 o 12 ore, giornaliera o settimanale, orario e conservazione, copie fuori dalla VPS su NAS SFTP e bucket S3 con prova di connessione, backup manuale con barra di avanzamento ed esito per destinazione, retention e ripristino di prova in staging con database neutralizzato. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video16": {
            "name": "Attiva l'assistente AI: fornitore, chiave e modello — tutorial Forgia, episodio 16",
            "description": "Tutorial in inglese: come attivare l'assistente del manuale di Forgia, Sistema → Assistente, scelta del fornitore tra OpenRouter, Anthropic, OpenAI, Gemini, DeepSeek, OpenCode o servizio compatibile, creazione e salvataggio della chiave API, scelta del modello dal catalogo con filtro free, Salva e prova, domanda dalla console con risposta citata e apertura del PDF del manuale, spegnimento rimuovendo la chiave. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video17": {
            "name": "Da Odoo.sh a Forgia: codice, database e file — tutorial Forgia, episodio 17",
            "description": "Tutorial in inglese: passare da Odoo.sh a Forgia, nuovo progetto dallo stesso repository GitHub, creazione del branch di staging, zip di Odoo.sh scaricato da Backups con Download, import in Sistema → Importa da Odoo.sh con upload a blocchi da 8 MB, conferma, log della build con ripristino del dump, copia degli allegati, neutralizzazione e avvio del servizio, controllo della copia e passaggio in produzione. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video18": {
            "name": "La build è fallita, e adesso? Leggi il log, copialo, correggi e ricostruisci — tutorial Forgia, episodio 18",
            "description": "Tutorial in inglese: cosa fare quando una build di Forgia fallisce, lettura del log dal fondo con errori in rosso, avvisi in giallo e comandi in azzurro, Copia tutto il log negli appunti, tre errori tipici su un branch di sviluppo (libreria Python mancante in requirements.txt, campo sbagliato in una vista con ParseError, dipendenza Odoo mancante nel manifest), la correzione e Ricostruisci fino alla build riuscita. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video19": {
            "name": "Build di sviluppo su misura: dati tra le build, moduli e test, un'altra versione di Odoo per branch — tutorial Forgia, episodio 19",
            "description": "Tutorial in inglese: le opzioni della scheda Branch di Forgia per i branch di sviluppo, Database tra una build e l'altra per mantenere i dati, Moduli da installare da un elenco, Test e Test tag, versione di Odoo diversa per branch con conferma e ricreazione del database (Odoo 20.0), log della build con moduli scelti e test. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video20": {
            "name": "Lavorare in squadra: chiavi SSH, ruoli e avvisi email quando una build o un backup fallisce — tutorial Forgia, episodio 20",
            "description": "Tutorial in inglese: le chiavi SSH nel proprio account (Importa da GitHub, aggiunta, impronte, rimozione) e il comando SSH della scheda Shell; la scheda Collaboratori con i ruoli Admin, Tester e Developer e cosa vede un Developer su sviluppo, staging e produzione; Sistema > Notifiche con destinatari, build, backup, copie fuori sede e aggiornamenti Odoo falliti, server SMTP ed email di prova. Registrazione reale della console Forgia, sottotitoli in quattro lingue.",
        },
        "video21": {
            "name": "Aggiornare Forgia senza rischi: backup della produzione, note di rilascio, aggiornamento sul VPS e controlli — tutorial Forgia, episodio 21",
            "description": "Tutorial in inglese: Backup della produzione ora con barra di avanzamento e backup completato con Ripristina qui; numero di versione e finestra Novità di Forgia; i comandi per aggiornare Forgia sul VPS (database della console, forgia.tar.gz, docker compose up -d --build, installa-forgia.cmd su Windows); controlli dopo l'aggiornamento in Sistema > Stato e nel progetto. Registrazione reale della console Forgia con scheda animata, sottotitoli in quattro lingue.",
        },
        "video22": {
            "name": "Odoo è lento? Trova la riga di codice con i grafici del Monitoraggio e il profiler — tutorial Forgia, episodio 22",
            "description": "Tutorial in inglese: i grafici di richieste, errori e tempo di risposta nella scheda Monitoraggio di Forgia 1.3, il salto da circa 200 a più di 600 ms dopo un deploy, il Profiler con Avvia la registrazione e Ferma e mostra senza riavviare Odoo, il grafico a fiamma con il file e la riga da correggere (una ricerca dentro un ciclo), la correzione e il controllo del giorno dopo. Registrazione reale della console Forgia con dati demo, sottotitoli in quattro lingue.",
        },
        "operating_system": "Linux, Docker, Synology DSM",
        "features": [
            "Open source su GitHub",
            "100% gratuito, nessun canone di piattaforma",
            "Hosting Odoo self-hosted",
            "Deploy Odoo da GitHub",
            "Produzione, staging e sviluppo",
            "Backup e ripristino",
            "Aggiornamenti Odoo",
            "Link pubblico per i clienti",
            "Editor JupyterLab e assistente del manuale",
            "API REST e WebSocket",
        ],
        "pages": {
            "registrati": {
                "nav": "Registrati",
                "title": "Registrati per gli aggiornamenti — Forgia",
                "description": "Lascia la tua email per sapere quando esce una nuova versione di Forgia, una correzione importante o una funzione nuova. Facoltativo, gratuito, con consenso esplicito.",
                "keywords": "Forgia aggiornamenti, newsletter Forgia, novità Forgia, registrazione Forgia, hosting Odoo open source",
            },
            "privacy": {
                "nav": "Privacy",
                "title": "Informativa privacy — Forgia",
                "description": "Informativa privacy della registrazione agli aggiornamenti di Forgia e delle segnalazioni: quali dati, perché, dove finiscono, per quanto tempo e come cancellarli.",
                "keywords": "privacy Forgia, informativa privacy, GDPR, cancellazione dati",
            },
            "segnala": {
                "nav": "Segnala",
                "title": "Segnala un problema o un miglioramento — Forgia",
                "description": "Segnala un problema di Forgia o proponi un miglioramento: modulo senza account oppure GitHub, con le segnalazioni pubbliche e il loro stato.",
                "keywords": "segnalare bug Forgia, problemi Forgia, proporre miglioramenti Forgia, assistenza Forgia, hosting Odoo open source",
            },
            "index": {
                "nav": "Home",
                "title": "Forgia — hosting Odoo open source e 100% gratuito, alternativa a Odoo.sh",
                "description": "Forgia è l'alternativa open source e 100% gratuita a Odoo.sh: codice su GitHub, istanze Odoo in Docker, produzione, staging e sviluppo, backup, link pubblico per i clienti e API REST. Sul tuo server o NAS.",
                "keywords": "Forgia, Forgia open source, alternativa Odoo.sh open source, alternativa Odoo.sh gratuita, hosting Odoo open source, hosting Odoo gratuito, Odoo.sh alternative, hosting Odoo self-hosted, hosting Odoo, deploy Odoo GitHub, Odoo Docker, staging Odoo, backup Odoo, Odoo Enterprise, Odoo Community, Odoo 18, Odoo 19, Odoo 20, VPS Odoo, NAS Synology Odoo, gestionale Odoo, piattaforma Odoo, API Odoo, Traefik, Let's Encrypt",
            },
            "funzioni": {
                "nav": "Funzioni",
                "title": "Funzioni — Forgia: deploy GitHub, backup, staging e API per Odoo",
                "description": "Tutte le funzioni di Forgia: deploy da GitHub, backup e ripristino, monitoraggio, sicurezza, aggiornamenti Odoo, server di riserva, link pubblico per i clienti, editor JupyterLab e API.",
                "keywords": "funzioni Forgia, deploy Odoo GitHub, webhook GitHub Odoo, backup Odoo, ripristino Odoo, monitoraggio Odoo, sicurezza Odoo, aggiornamenti Odoo, Odoo.sh funzioni, editor JupyterLab Odoo, assistente manuale Odoo, link pubblico clienti, server di riserva Odoo, API Odoo, temi console Forgia",
            },
            "confronto": {
                "nav": "Confronto",
                "title": "Forgia vs Odoo.sh — confronto delle funzionalità | Forgia",
                "description": "Confronto tra Forgia e Odoo.sh: infrastruttura, costi, backup, ambienti, strumenti di sviluppo, monitoraggio, aggiornamenti, alta affidabilità, ruoli, accesso pubblico e API.",
                "keywords": "Forgia vs Odoo.sh, Odoo.sh alternativa, confronto Odoo.sh, Odoo.sh alternative, Odoo.sh prezzo, Odoo.sh costi, hosting Odoo, Odoo.sh self-hosted, migrazione da Odoo.sh, alternativa self-hosted Odoo, Odoo.sh vs Forgia, piattaforma Odoo fai da te",
            },
            "installazione": {
                "nav": "Installazione",
                "title": "Installazione — Forgia: installa Odoo self-hosted su VPS o NAS",
                "description": "Installa Forgia su una VPS Linux, un NAS Synology o in locale: requisiti, primo progetto, repository GitHub creato da Forgia, webhook, API e checklist di sicurezza. Video tutorial e manuali PDF in italiano, inglese, spagnolo e francese.",
                "keywords": "installare Forgia, installazione Odoo VPS, video tutorial installazione Forgia, tutorial Odoo installazione, Odoo NAS Synology, Odoo Docker, webhook GitHub Odoo, Odoo self-hosted installazione, manuale Odoo PDF, manuale Forgia PDF, Odoo VPS Linux, sslip.io, Traefik, Let's Encrypt, Odoo Docker Compose, requisiti Odoo",
                "video_name": "Install Forgia in 4 commands — Forgia tutorial, Episode 1",
                "video_description": "Tutorial in inglese di due minuti: come installare Forgia, hosting Odoo open source e gratuito, su una VPS Linux in quattro comandi. Requisiti, comandi, dominio o sslip.io e primo accesso alla console Forgia. Sottotitoli in italiano, inglese, francese e spagnolo.",
            },
            "video": {
                "nav": "Video",
                "title": "Video tutorial — Forgia: installazione, deploy, backup e aggiornamenti per Odoo",
                "description": "I video tutorial di Forgia: installazione in 4 comandi, primo progetto e deploy da GitHub, backup, aggiornamenti Odoo e altro. Registrazioni reali della console Forgia, con sottotitoli in italiano, inglese, francese e spagnolo.",
                "keywords": "video tutorial Forgia, tutorial Odoo, video installazione Odoo, video Odoo self-hosted, Forgia console, Odoo deploy GitHub, backup Odoo, aggiornamenti Odoo, tutorial Odoo italiano, Odoo sottotitoli, Odoo.sh alternativa video, Odoo hosting open source video",
            },
            "licenza": {
                "nav": "Licenza",
                "title": "Licenza — Forgia: software libero sotto GNU AGPLv3 (AGPL-3.0-only)",
                "description": "Forgia è software libero, distribuito con la GNU Affero General Public License v3.0 (solo versione 3, AGPL-3.0-only), © 2026 Maurizio Girometti. Cosa puoi fare, obblighi di distribuzione, nessuna garanzia e licenze di Odoo Community ed Enterprise.",
                "keywords": "licenza Forgia, AGPLv3, AGPL-3.0-only, GNU Affero General Public License, Forgia open source, licenza software libero, hosting Odoo open source, licenza di Forgia, Odoo Community LGPLv3, Odoo Enterprise, copyright Maurizio Girometti, SPDX-License-Identifier",
            },
        },
    },
    "en": {
        "home_name": "Home",
        "tagline": "Self-hosted Odoo hosting · Odoo.sh alternative",
        "free_note": "Open source and 100% free: no platform fee, you only pay for the server; the Odoo Enterprise licence, if used, is separate.",
        "video0": {
            "name": "Forgia in 60 seconds — official trailer",
            "description": "English trailer of Forgia, open-source and 100% free Odoo hosting on your own server: GitHub deploys, staging and production, off-site backups to a NAS and S3, an AI assistant on the manual, custom domains with HTTPS, monitoring and a standby server, API. Subtitles in four languages.",
        },
        "video2": {
            "name": "Your first project and deploy from GitHub — Forgia tutorial, Episode 2",
            "description": "A one-minute-and-a-half English tutorial: create your first project on Forgia, connect it to GitHub, read the first build, open a development branch and deploy to production. A real recording of the console, subtitles in four languages.",
        },
        "video3": {
            "name": "Backups and restore — Forgia tutorial, Episode 3",
            "description": "English tutorial: manual and automatic backups, off-site copies over SFTP or S3, a one-click restore and import from Odoo.sh. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video4": {
            "name": "Odoo updates and version migration — Forgia tutorial, Episode 4",
            "description": "English tutorial: Odoo update schedule, changelog of what changed, testing an Odoo 19.0 migration on a development branch and the guided production upgrade. A real recording of the Forgia console, subtitles in four languages. The migration shown is simulated, with demo data: it does not go through Odoo's service.",
        },
        "video5": {
            "name": "Public demo link for customers — Forgia tutorial, Episode 5",
            "description": "English tutorial: a public link on a development or staging branch, Odoo user and expiry, copying the address, generating a new link and checking the activity log. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video6": {
            "name": "Monitoring and diagnostics — Forgia tutorial, Episode 6",
            "description": "English tutorial: CPU and memory monitoring, grouped slow queries, build and server logs, a shell inside the container and caught emails. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video7": {
            "name": "Themes, roles and audit log — Forgia tutorial, Episode 7",
            "description": "English tutorial: the five console themes, two-step verification with a QR code, project roles, Open as and the activity log. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video8": {
            "name": "Staging, branches and promotion to production — Forgia tutorial, Episode 8",
            "description": "English tutorial: staging and development branches, the neutralized copy of the production database, Deploy to production with the GitHub merge and an automatic pre-deploy backup. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video9": {
            "name": "JupyterLab editor and manual assistant — Forgia tutorial, Episode 9",
            "description": "English tutorial: the JupyterLab editor on a development branch with code, terminal and notebooks on the Odoo shell, Restart Odoo, odoo-update and the manual assistant that answers only from the manual and opens the PDF. A real recording of the Forgia console and JupyterLab, subtitles in four languages.",
        },
        "video10": {
            "name": "Standby server and promote — Forgia tutorial, Episode 10",
            "description": "English tutorial: standby server on a second VPS with streaming database replication and file copy, Promote with PROMOTE confirmation, isolation of the old primary, instances restarted as failover builds and the DNS move. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video11": {
            "name": "JupyterLab editor and manual assistant — Forgia tutorial, Episode 11",
            "description": "English tutorial: the Forgia REST API with a bearer token, listing projects, creating a branch, a queued build, the live build log over WebSocket, the branch shell over WebSocket, the interactive /docs and the activity log. A real recording of the Forgia API and console, subtitles in four languages.",
        },
        "video12": {
            "name": "JupyterLab editor and manual assistant — Forgia tutorial, Episode 12",
            "description": "English tutorial: an honest, feature-by-feature comparison of Forgia and Odoo.sh, cost, backups, environments, developer tools, monitoring, updates, high availability, API, where Forgia wins, where Odoo.sh wins, what depends and the stated limits. A recording of the forgiash.com comparison page, subtitles in four languages.",
        },
        "video13": {
            "name": "Custom domains and HTTPS — Forgia tutorial, Episode 13",
            "description": "English tutorial: custom domains on a branch, CNAME or A DNS records, DNS check with results, automatic Let's Encrypt certificate, HTTP-to-HTTPS redirect, verification with curl and openssl, common DNS and port 80 issues. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video14": {
            "name": "Forgia on a NAS or with Docker Compose — Forgia tutorial, Episode 14",
            "description": "English tutorial: Forgia on a Synology NAS with install-nas.sh or on a server with Docker and Docker Compose, requirements, ports 8000 and 8080, volumes, .env file, main compose file and local override, console after installation. A recording of the Forgia console and terminal steps, subtitles in four languages.",
        },
        "video15": {
            "name": "Advanced backups: S3/SFTP, retention and restore test — Forgia tutorial, Episode 15",
            "description": "English tutorial: advanced backups in Forgia, frequency every 6 or 12 hours, daily or weekly, time and retention, copies off the VPS to an SFTP NAS and an S3 bucket with connection tests, manual backup with progress bar and per-destination outcome, retention and a restore test into staging with a neutralized database. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video16": {
            "name": "Turn on the AI assistant: provider, key and model — Forgia tutorial, Episode 16",
            "description": "English tutorial: how to turn on Forgia's manual assistant, System → Assistant, choosing the provider among OpenRouter, Anthropic, OpenAI, Gemini, DeepSeek, OpenCode or any OpenAI-compatible service, creating and saving the API key, picking a model from the catalogue with the free filter, Save and test, asking a question from the console with a cited answer that opens the manual PDF, and switching it off by removing the key. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video17": {
            "name": "From Odoo.sh to Forgia: code, database and files — Forgia tutorial, Episode 17",
            "description": "English tutorial: moving from Odoo.sh to Forgia, a new project from the same GitHub repository, a staging branch, the Odoo.sh zip downloaded from Backups with Download, import in System → Import from Odoo.sh with 8 MB chunks, confirmation, build log with dump restore, attachments copy, neutralization and service start, then checking the copy and moving production. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video18": {
            "name": "The build failed, now what? Read the log, copy it, fix and rebuild — Forgia tutorial, Episode 18",
            "description": "English tutorial: what to do when a Forgia build fails, reading the log from the bottom with errors in red, warnings in yellow and commands in light blue, Copy the whole log to the clipboard, three classic errors on a development branch (missing Python library in requirements.txt, wrong field in a view with a ParseError, missing Odoo dependency in the manifest), the fix and Rebuild until the build succeeds. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video19": {
            "name": "Development builds on your terms: keep the data between builds, choose modules and tests, another Odoo version per branch — Forgia tutorial, Episode 19",
            "description": "English tutorial: the Branch tab options that Forgia gives to every development branch, Database between builds to keep the data, Modules to install from a list, Tests and Test tags, a different Odoo version per branch with confirmation and database recreated (Odoo 20.0), build log with chosen modules and tests. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video20": {
            "name": "Working as a team: SSH keys, roles and email alerts when a build or a backup fails — Forgia tutorial, Episode 20",
            "description": "English tutorial: SSH keys in your account (Import from GitHub, add, fingerprints, remove) and the SSH command in the branch Shell tab; the Collaborators tab with Admin, Tester and Developer roles and what a Developer sees on development, staging and production; System > Notifications with recipients, failed builds, backups, off-site copies and Odoo updates, SMTP server and test email. A real recording of the Forgia console, subtitles in four languages.",
        },
        "video21": {
            "name": "Updating Forgia safely: back up production, read the release notes, run the update and check everything works — Forgia tutorial, Episode 21",
            "description": "English tutorial: Back up production now with the progress bar and the completed backup with Restore here; the version number and the What's new in Forgia window; the commands to update Forgia on the VPS (console database, forgia.tar.gz, docker compose up -d --build, installa-forgia.cmd on Windows); the checks after the update in System > Status and in the project. A real recording of the Forgia console with an animated card, subtitles in four languages.",
        },
        "video22": {
            "name": "Odoo is slow? Find the line of code with the Monitoring charts and the profiler — Forgia tutorial, Episode 22",
            "description": "English tutorial: the charts of requests, errors and response time in the Monitoring tab of Forgia 1.3, the jump from about 200 to more than 600 ms after a deploy, the Profiler with Start recording and Stop and show without restarting Odoo, the flame graph with the file and the line to fix (a search inside a loop), the fix and the check the day after. A real recording of the Forgia console with demo data, subtitles in four languages.",
        },
        "operating_system": "Linux, Docker, Synology DSM",
        "features": [
            "Open source on GitHub",
            "100% free, no platform fee",
            "Self-hosted Odoo hosting",
            "Odoo deploy from GitHub",
            "Production, staging and development",
            "Backup and restore",
            "Odoo updates",
            "Public demo link for customers",
            "JupyterLab editor and manual assistant",
            "REST and WebSocket API",
        ],
        "pages": {
            "registrati": {
                "nav": "Register",
                "title": "Register for updates — Forgia",
                "description": "Leave your email to hear when a new version of Forgia, an important fix or a new feature comes out. Optional, free, with explicit consent.",
                "keywords": "Forgia updates, Forgia newsletter, Forgia news, Forgia registration, open source Odoo hosting",
            },
            "privacy": {
                "nav": "Privacy",
                "title": "Privacy notice — Forgia",
                "description": "Privacy notice for the registration to Forgia updates and for reports: which data, why, where it goes, how long it is kept and how to delete it.",
                "keywords": "Forgia privacy, privacy notice, GDPR, data deletion",
            },
            "segnala": {
                "nav": "Report",
                "title": "Report a problem or suggest an improvement — Forgia",
                "description": "Report a problem with Forgia or suggest an improvement: a form with no account needed, or GitHub, with public reports and their status.",
                "keywords": "report Forgia bug, Forgia issues, Forgia feature request, Forgia feedback, open source Odoo hosting",
            },
            "index": {
                "nav": "Home",
                "title": "Forgia — free open source Odoo hosting on Docker, an Odoo.sh alternative",
                "description": "Forgia is the free, open source alternative to Odoo.sh: source code on GitHub, Odoo instances in Docker, production, staging and development, backups, public demo links and a REST API. On your own server or NAS.",
                "keywords": "Forgia, Forgia open source, free Odoo.sh alternative, open source Odoo.sh alternative, free open source Odoo hosting, self-hosted Odoo hosting, Odoo hosting, Odoo deploy GitHub, Odoo Docker, Odoo staging, Odoo backup, Odoo Enterprise, Odoo Community, Odoo 18, Odoo 19, Odoo 20, Odoo VPS, Synology NAS Odoo, Odoo ERP, Odoo API, Traefik, Let's Encrypt, GitHub",
            },
            "funzioni": {
                "nav": "Features",
                "title": "Features — Forgia: GitHub deploys, backups, staging and API for Odoo",
                "description": "Every Forgia feature: deploys from GitHub, backup and restore, monitoring, security, Odoo updates, standby server, public demo link for customers, JupyterLab editor, manual assistant and API.",
                "keywords": "Forgia features, Odoo deploy GitHub, GitHub webhook Odoo, Odoo backup, Odoo restore, Odoo monitoring, Odoo security, Odoo updates, Odoo.sh features, JupyterLab Odoo editor, Odoo manual assistant, public demo link, Odoo standby server, Odoo API, Forgia console themes",
            },
            "confronto": {
                "nav": "Comparison",
                "title": "Forgia vs Odoo.sh — feature comparison | Forgia",
                "description": "Forgia vs Odoo.sh: infrastructure, costs, backups, environments, developer tools, monitoring, updates, high availability, roles, public access and API.",
                "keywords": "Forgia vs Odoo.sh, Odoo.sh alternative, Odoo.sh comparison, self-hosted Odoo.sh alternative, Odoo.sh price, Odoo.sh cost, Odoo hosting, Odoo.sh self-hosted, migrate from Odoo.sh, Odoo.sh vs Forgia, self-hosted Odoo platform",
            },
            "installazione": {
                "nav": "Get started",
                "title": "Get started — Forgia: install self-hosted Odoo on a VPS or NAS",
                "description": "Install Forgia on a Linux VPS, a Synology NAS or locally: requirements, first project, GitHub repository created by Forgia, webhook, API and security checklist. Video tutorial and PDF manuals in Italian, English, Spanish and French.",
                "keywords": "install Forgia, install Odoo VPS, Forgia installation video tutorial, Odoo installation tutorial, Odoo Synology NAS, Odoo Docker, GitHub webhook Odoo, self-hosted Odoo installation, Odoo manual PDF, Forgia manual PDF, Odoo Linux VPS, sslip.io, Traefik, Let's Encrypt, Odoo Docker Compose, Odoo requirements",
                "video_name": "Install Forgia in 4 commands — Forgia tutorial, Episode 1",
                "video_description": "A two-minute English tutorial: how to install Forgia, free open source Odoo hosting, on a Linux VPS in four commands. Requirements, commands, domain or sslip.io, and the first sign-in to the Forgia console. Subtitles in Italian, English, French and Spanish.",
            },
            "video": {
                "nav": "Videos",
                "title": "Video tutorials — Forgia: install, deploy, backups and updates for Odoo",
                "description": "Watch the Forgia video tutorials: installation in 4 commands, first project and deploy from GitHub, backups, Odoo updates and more. Real recordings of the Forgia console, with subtitles in Italian, English, French and Spanish.",
                "keywords": "Forgia video tutorials, Odoo tutorial video, install Odoo video, self-hosted Odoo video, Forgia console, Odoo deploy GitHub, Odoo backup, Odoo updates, open source Odoo hosting video, Odoo.sh alternative video, Odoo subtitles",
            },
            "licenza": {
                "nav": "Licence",
                "title": "Licence — Forgia: free software under the GNU AGPLv3 (AGPL-3.0-only)",
                "description": "Forgia is free software, released under the GNU Affero General Public License v3.0 only (AGPL-3.0-only), © 2026 Maurizio Girometti. What you can do, distribution obligations, no warranty, and the licences of Odoo Community and Enterprise.",
                "keywords": "Forgia licence, AGPLv3, AGPL-3.0-only, GNU Affero General Public License, Forgia open source, free software licence, open source Odoo hosting, Forgia license, Odoo Community LGPLv3, Odoo Enterprise, copyright Maurizio Girometti, SPDX-License-Identifier",
            },
        },
    },
    "fr": {
        "home_name": "Accueil",
        "tagline": "Hébergement Odoo auto-hébergé · alternative à Odoo.sh",
        "free_note": "Open source et 100 % gratuit : aucun abonnement de plateforme, vous ne payez que le serveur ; la licence Odoo Enterprise, si elle est utilisée, reste à part.",
        "video0": {
            "name": "Forgia en 60 secondes — bande-annonce officielle",
            "description": "Bande-annonce en anglais de Forgia, hébergement Odoo open source et 100 % gratuit sur votre serveur : déploiements GitHub, staging et production, sauvegardes hors site sur NAS et S3, assistant IA sur le manuel, domaines avec HTTPS, supervision et serveur de secours, API. Sous-titres en quatre langues.",
        },
        "video2": {
            "name": "Your first project and deploy from GitHub — tutoriel Forgia, épisode 2",
            "description": "Tutoriel d'une minute et demie en anglais : créez votre premier projet sur Forgia, reliez-le à GitHub, lisez le premier build, ouvrez une branche de développement et déployez en production. De vraies captures de la console, sous-titres en quatre langues.",
        },
        "video3": {
            "name": "Backups and restore — tutoriel Forgia, épisode 3",
            "description": "Tutoriel en anglais : sauvegardes manuelles et automatiques, copies hors site SFTP ou S3, restauration en un clic et import depuis Odoo.sh. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video4": {
            "name": "Odoo updates and version migration — tutoriel Forgia, épisode 4",
            "description": "Tutoriel en anglais : planification des mises à jour Odoo, journal des nouveautés, test d'une migration vers Odoo 19.0 sur une branche de développement et migration guidée de la production. De vraies captures de la console Forgia, sous-titres en quatre langues. La migration montrée est simulée, avec des données de démonstration : elle ne passe pas par le service d'Odoo.",
        },
        "video5": {
            "name": "Public demo link for customers — tutoriel Forgia, épisode 5",
            "description": "Tutoriel en anglais : lien public sur une branche de développement ou de staging, utilisateur Odoo et expiration, copie de l'adresse, nouveau lien et consultation du journal des activités. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video6": {
            "name": "Monitoring and diagnostics — tutoriel Forgia, épisode 6",
            "description": "Tutoriel en anglais : supervision du CPU et de la mémoire, requêtes lentes regroupées, journaux de build et du serveur, shell dans le conteneur et e-mails capturés. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video7": {
            "name": "Themes, roles and audit log — tutoriel Forgia, épisode 7",
            "description": "Tutoriel en anglais : les cinq thèmes de la console, vérification en deux étapes avec code QR, rôles du projet, Ouvrir en tant que et journal des activités. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video8": {
            "name": "Staging, branches and promotion to production — tutoriel Forgia, épisode 8",
            "description": "Tutoriel en anglais : branches de staging et de développement, copie neutralisée de la base de données de production, Mettre en production avec fusion sur GitHub et sauvegarde automatique avant déploiement. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video9": {
            "name": "JupyterLab editor and manual assistant — tutoriel Forgia, épisode 9",
            "description": "Tutoriel en anglais : l'éditeur JupyterLab sur une branche de développement avec code, terminal et notebooks sur le shell Odoo, Restart Odoo, odoo-update et l'assistant du manuel qui répond uniquement à partir du manuel et ouvre le PDF. De vraies captures de la console Forgia et de JupyterLab, sous-titres en quatre langues.",
        },
        "video10": {
            "name": "Standby server and promote — tutoriel Forgia, épisode 10",
            "description": "Tutoriel en anglais : serveur de secours sur un second VPS avec réplique en streaming de la base de données et copie des fichiers, Promouvoir avec confirmation PROMOTE, isolement de l'ancien principal, redémarrage des instances en builds failover et déplacement du DNS. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video11": {
            "name": "JupyterLab editor and manual assistant — tutoriel Forgia, épisode 11",
            "description": "Tutoriel en anglais : l'API REST de Forgia avec un jeton, la liste des projets, la création d'une branche, une build en file, le journal de build en direct par WebSocket, le shell de la branche par WebSocket, la documentation interactive /docs et le journal d'activité. De vraies captures de l'API et de la console Forgia, sous-titres en quatre langues.",
        },
        "video12": {
            "name": "JupyterLab editor and manual assistant — tutoriel Forgia, épisode 12",
            "description": "Tutoriel en anglais : comparaison honnête fonction par fonction entre Forgia et Odoo.sh, coût, sauvegardes, environnements, outils de développement, supervision, mises à jour, haute disponibilité, API, où Forgia gagne, où Odoo.sh gagne, ce qui dépend et les limites annoncées. Capture de la page de comparaison de forgiash.com, sous-titres en quatre langues.",
        },
        "video13": {
            "name": "Domaines personnalisés et HTTPS — tutoriel Forgia, épisode 13",
            "description": "Tutoriel en anglais : domaines personnalisés sur une branche, enregistrements DNS CNAME ou A, vérification DNS avec résultat, certificat Let's Encrypt automatique, redirection HTTP-HTTPS, vérification avec curl et openssl, problèmes courants de DNS et de port 80. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video14": {
            "name": "Forgia sur un NAS ou avec Docker Compose — tutoriel Forgia, épisode 14",
            "description": "Tutoriel en anglais : Forgia sur un NAS Synology avec install-nas.sh ou sur un serveur avec Docker et Docker Compose, prérequis, ports 8000 et 8080, volumes, fichier .env, compose principal et variante locale, console après l'installation. Capture de la console Forgia et étapes en terminal, sous-titres en quatre langues.",
        },
        "video15": {
            "name": "Sauvegardes avancées : S3/SFTP, rétention et test de restauration — tutoriel Forgia, épisode 15",
            "description": "Tutoriel en anglais : sauvegardes avancées dans Forgia, fréquence toutes les 6 ou 12 heures, quotidienne ou hebdomadaire, heure et rétention, copies hors du VPS vers un NAS SFTP et un bucket S3 avec test de connexion, sauvegarde manuelle avec barre de progression et résultat par destination, rétention et restauration de test dans staging avec base neutralisée. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video16": {
            "name": "Activer l'assistant IA : fournisseur, clé et modèle — tutoriel Forgia, épisode 16",
            "description": "Tutoriel en anglais : comment activer l'assistant du manuel de Forgia, Système → Assistant, choix du fournisseur parmi OpenRouter, Anthropic, OpenAI, Gemini, DeepSeek, OpenCode ou un service compatible OpenAI, création et enregistrement de la clé API, choix du modèle dans le catalogue avec le filtre free, Enregistrer et tester, question depuis la console avec une réponse citée qui ouvre le PDF du manuel, extinction en retirant la clé. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video17": {
            "name": "D'Odoo.sh à Forgia : code, base de données et fichiers — tutoriel Forgia, épisode 17",
            "description": "Tutoriel en anglais : passer d'Odoo.sh à Forgia, nouveau projet depuis le même dépôt GitHub, branche staging, zip d'Odoo.sh téléchargé depuis Backups avec Download, import dans Système → Importer depuis Odoo.sh avec envoi par blocs de 8 Mo, confirmation, journal de la build avec restauration du dump, copie des pièces jointes, neutralisation et démarrage du service, puis vérification de la copie et passage en production. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video18": {
            "name": "La build a échoué, et maintenant ? Lire le journal, le copier, corriger et relancer — tutoriel Forgia, épisode 18",
            "description": "Tutoriel en anglais : que faire quand une build de Forgia échoue, lire le journal par le bas avec les erreurs en rouge, les avertissements en jaune et les commandes en bleu clair, Copier tout le log dans le presse-papiers, trois erreurs classiques sur une branche de développement (bibliothèque Python manquante dans requirements.txt, champ erroné dans une vue avec ParseError, dépendance Odoo manquante dans le manifeste), la correction et Reconstruire jusqu'à la build réussie. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video19": {
            "name": "Builds de développement sur mesure : garder les données entre builds, choisir modules et tests, une autre version d'Odoo par branche — tutoriel Forgia, épisode 19",
            "description": "Tutoriel en anglais : les options de l'onglet Branch de Forgia pour chaque branche de développement, Base de données entre les builds pour garder les données, Modules à installer depuis une liste, Tests et Test tags, une autre version d'Odoo par branche avec confirmation et base recréée (Odoo 20.0), journal de la build avec modules choisis et tests. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video20": {
            "name": "Travailler en équipe : clés SSH, rôles et alertes e-mail quand un build ou une sauvegarde échoue — tutoriel Forgia, épisode 20",
            "description": "Tutoriel en anglais : les clés SSH de votre compte (Importer depuis GitHub, ajout, empreintes, retrait) et la commande SSH de l'onglet Shell ; l'onglet Collaborateurs avec les rôles Admin, Tester et Developer et ce que voit un Developer sur développement, staging et production ; Système > Notifications avec destinataires, builds, sauvegardes, copies externes et mises à jour Odoo échoués, serveur SMTP et e-mail de test. De vraies captures de la console Forgia, sous-titres en quatre langues.",
        },
        "video21": {
            "name": "Mettre à jour Forgia sans risques : sauvegarder la production, lire les notes de version, lancer la mise à jour et vérifier que tout fonctionne — tutoriel Forgia, épisode 21",
            "description": "Tutoriel en anglais : Sauvegarder la production maintenant avec la barre de progression et la sauvegarde terminée avec Restaurer ici ; le numéro de version et la fenêtre Nouveautés de Forgia ; les commandes pour mettre à jour Forgia sur le VPS (base de la console, forgia.tar.gz, docker compose up -d --build, installa-forgia.cmd sous Windows) ; les contrôles après la mise à jour dans Système > État et dans le projet. De vraies captures de la console Forgia avec une carte animée, sous-titres en quatre langues.",
        },
        "video22": {
            "name": "Odoo est lent ? Trouvez la ligne de code avec les graphiques de Supervision et le profiler — tutoriel Forgia, épisode 22",
            "description": "Tutoriel en anglais : les graphiques des requêtes, des erreurs et du temps de réponse dans l'onglet Supervision de Forgia 1.3, le saut d'environ 200 à plus de 600 ms après un déploiement, le Profiler avec Lancer l'enregistrement et Arrêter et afficher sans redémarrer Odoo, le graphique en flammes avec le fichier et la ligne à corriger (une recherche dans une boucle), la correction et le contrôle du lendemain. De vraies captures de la console Forgia avec des données de démonstration, sous-titres en quatre langues.",
        },
        "operating_system": "Linux, Docker, Synology DSM",
        "features": [
            "Open source sur GitHub",
            "100 % gratuit, sans abonnement de plateforme",
            "Hébergement Odoo auto-hébergé",
            "Déploiement Odoo depuis GitHub",
            "Production, staging et développement",
            "Sauvegarde et restauration",
            "Mises à jour Odoo",
            "Lien de démonstration public pour les clients",
            "Éditeur JupyterLab et assistant du manuel",
            "API REST et WebSocket",
        ],
        "pages": {
            "registrati": {
                "nav": "Inscription",
                "title": "Inscription aux mises à jour — Forgia",
                "description": "Laissez votre e-mail pour savoir quand sort une nouvelle version de Forgia, une correction importante ou une nouvelle fonction. Facultatif, gratuit, avec consentement explicite.",
                "keywords": "mises à jour Forgia, newsletter Forgia, nouveautés Forgia, inscription Forgia, hébergement Odoo open source",
            },
            "privacy": {
                "nav": "Confidentialité",
                "title": "Information sur la confidentialité — Forgia",
                "description": "Information sur la confidentialité de l'inscription aux mises à jour de Forgia et des signalements : quelles données, pourquoi, où elles vont, combien de temps et comment les supprimer.",
                "keywords": "confidentialité Forgia, RGPD, suppression des données",
            },
            "segnala": {
                "nav": "Signaler",
                "title": "Signaler un problème ou proposer une amélioration — Forgia",
                "description": "Signalez un problème de Forgia ou proposez une amélioration : formulaire sans compte ou GitHub, avec les signalements publics et leur état.",
                "keywords": "signaler un bug Forgia, problèmes Forgia, proposer une amélioration Forgia, hébergement Odoo open source",
            },
            "index": {
                "nav": "Accueil",
                "title": "Forgia — hébergement Odoo open source et 100 % gratuit, alternative à Odoo.sh",
                "description": "Forgia est l'alternative open source et 100 % gratuite à Odoo.sh : code source sur GitHub, instances Odoo en Docker, production, staging et développement, sauvegardes, lien de démonstration public et API REST. Sur votre serveur ou NAS.",
                "keywords": "Forgia, Forgia open source, alternative Odoo.sh open source, alternative Odoo.sh gratuite, hébergement Odoo open source, hébergement Odoo gratuit, Odoo.sh alternative, hébergement Odoo auto-hébergé, hébergement Odoo, déploiement Odoo GitHub, Odoo Docker, staging Odoo, sauvegarde Odoo, Odoo Enterprise, Odoo Community, Odoo 18, Odoo 19, Odoo 20, VPS Odoo, NAS Synology Odoo, ERP Odoo, API Odoo, Traefik, Let's Encrypt, GitHub",
            },
            "funzioni": {
                "nav": "Fonctionnalités",
                "title": "Fonctionnalités — Forgia : déploiement GitHub, sauvegardes, staging et API pour Odoo",
                "description": "Toutes les fonctionnalités de Forgia : déploiement depuis GitHub, sauvegarde et restauration, surveillance, sécurité, mises à jour Odoo, serveur de secours, lien public pour les clients, éditeur JupyterLab et API.",
                "keywords": "fonctionnalités Forgia, déploiement Odoo GitHub, webhook GitHub Odoo, sauvegarde Odoo, restauration Odoo, surveillance Odoo, sécurité Odoo, mises à jour Odoo, fonctionnalités Odoo.sh, éditeur JupyterLab Odoo, assistant manuel Odoo, lien public clients, serveur de secours Odoo, API Odoo, thèmes console Forgia",
            },
            "confronto": {
                "nav": "Comparaison",
                "title": "Forgia vs Odoo.sh — comparaison des fonctionnalités | Forgia",
                "description": "Comparaison entre Forgia et Odoo.sh : infrastructure, coûts, sauvegardes, environnements, outils de développement, surveillance, mises à jour, haute disponibilité, rôles, accès public et API.",
                "keywords": "Forgia vs Odoo.sh, alternative Odoo.sh, comparaison Odoo.sh, Odoo.sh alternative, prix Odoo.sh, coût Odoo.sh, hébergement Odoo, Odoo.sh auto-hébergé, migrer depuis Odoo.sh, Odoo.sh vs Forgia, plateforme Odoo auto-hébergée",
            },
            "installazione": {
                "nav": "Installation",
                "title": "Installation — Forgia : installer Odoo auto-hébergé sur VPS ou NAS",
                "description": "Installez Forgia sur un VPS Linux, un NAS Synology ou en local : prérequis, premier projet, dépôt GitHub créé par Forgia, webhook, API et liste de sécurité. Tutoriel vidéo et manuels PDF en italien, anglais, espagnol et français.",
                "keywords": "installer Forgia, installation Odoo VPS, tutoriel vidéo installation Forgia, tutoriel installation Odoo, Odoo NAS Synology, Odoo Docker, webhook GitHub Odoo, installation Odoo auto-hébergé, manuel Odoo PDF, manuel Forgia PDF, Odoo VPS Linux, sslip.io, Traefik, Let's Encrypt, Odoo Docker Compose, prérequis Odoo",
                "video_name": "Install Forgia in 4 commands — tutoriel Forgia, épisode 1",
                "video_description": "Tutoriel de deux minutes en anglais : comment installer Forgia, hébergement Odoo open source et gratuit, sur un VPS Linux en quatre commandes. Prérequis, commandes, domaine ou sslip.io et première connexion à la console Forgia. Sous-titres en italien, anglais, français et espagnol.",
            },
            "video": {
                "nav": "Vidéos",
                "title": "Tutoriels vidéo — Forgia : installation, déploiement, sauvegardes et mises à jour pour Odoo",
                "description": "Les tutoriels vidéo de Forgia : installation en 4 commandes, premier projet et déploiement depuis GitHub, sauvegardes, mises à jour Odoo et plus. De vraies captures de la console Forgia, avec sous-titres en italien, anglais, français et espagnol.",
                "keywords": "tutoriels vidéo Forgia, tutoriel Odoo, vidéo installation Odoo, vidéo Odoo auto-hébergé, console Forgia, déploiement Odoo GitHub, sauvegarde Odoo, mises à jour Odoo, alternative Odoo.sh vidéo, hébergement Odoo open source vidéo, sous-titres Odoo",
            },
            "licenza": {
                "nav": "Licence",
                "title": "Licence — Forgia : logiciel libre sous GNU AGPLv3 (AGPL-3.0-only)",
                "description": "Forgia est un logiciel libre, distribué sous la GNU Affero General Public License v3.0 (version 3 uniquement, AGPL-3.0-only), © 2026 Maurizio Girometti. Ce que vous pouvez faire, obligations de distribution, absence de garantie et licences d'Odoo Community et Enterprise.",
                "keywords": "licence Forgia, AGPLv3, AGPL-3.0-only, GNU Affero General Public License, Forgia open source, licence logiciel libre, hébergement Odoo open source, licence de Forgia, Odoo Community LGPLv3, Odoo Enterprise, copyright Maurizio Girometti, SPDX-License-Identifier",
            },
        },
    },
    "es": {
        "home_name": "Inicio",
        "tagline": "Hosting Odoo autoalojado · alternativa a Odoo.sh",
        "free_note": "Open source y 100 % gratuito: sin cuota de plataforma, solo pagas el servidor; la licencia Odoo Enterprise, si se usa, es aparte.",
        "video0": {
            "name": "Forgia en 60 segundos — tráiler oficial",
            "description": "Tráiler en inglés de Forgia, hosting Odoo open source y 100% gratuito en tu servidor: despliegues desde GitHub, staging y producción, copias fuera de la VPS en NAS y S3, asistente de IA sobre el manual, dominios con HTTPS, monitorización y servidor de reserva, API. Subtítulos en cuatro idiomas.",
        },
        "video2": {
            "name": "Your first project and deploy from GitHub — tutorial de Forgia, episodio 2",
            "description": "Tutorial de un minuto y medio en inglés: crea tu primer proyecto en Forgia, conéctalo a GitHub, lee el primer build, abre una rama de desarrollo y despliega en producción. Grabación real de la consola, subtítulos en cuatro idiomas.",
        },
        "video3": {
            "name": "Backups and restore — tutorial de Forgia, episodio 3",
            "description": "Tutorial en inglés: copias manuales y automáticas, copias fuera del sitio SFTP o S3, restauración en un clic e importación desde Odoo.sh. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video4": {
            "name": "Odoo updates and version migration — tutorial de Forgia, episodio 4",
            "description": "Tutorial en inglés: programación de actualizaciones de Odoo, registro de novedades, prueba de migración a Odoo 19.0 en una rama de desarrollo y migración guiada de producción. Grabación real de la consola Forgia, subtítulos en cuatro idiomas. La migración que se muestra es simulada, con datos de demostración: no pasa por el servicio de Odoo.",
        },
        "video5": {
            "name": "Public demo link for customers — tutorial de Forgia, episodio 5",
            "description": "Tutorial en inglés: enlace público en una rama de desarrollo o staging, usuario de Odoo y caducidad, copia de la dirección, enlace nuevo y consulta del registro de actividad. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video6": {
            "name": "Monitoring and diagnostics — tutorial de Forgia, episodio 6",
            "description": "Tutorial en inglés: monitorización de CPU y memoria, consultas lentas agrupadas, registros de build y del servidor, shell dentro del contenedor y correos capturados. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video7": {
            "name": "Themes, roles and audit log — tutorial de Forgia, episodio 7",
            "description": "Tutorial en inglés: los cinco temas de la consola, verificación en dos pasos con código QR, roles del proyecto, Abrir como y registro de actividad. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video8": {
            "name": "Staging, branches and promotion to production — tutorial de Forgia, episodio 8",
            "description": "Tutorial en inglés: ramas de staging y de desarrollo, copia neutralizada de la base de datos de producción, Pasar a producción con fusión en GitHub y copia de seguridad automática previa al despliegue. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video9": {
            "name": "JupyterLab editor and manual assistant — tutorial de Forgia, episodio 9",
            "description": "Tutorial en inglés: el editor JupyterLab en una rama de desarrollo con código, terminal y notebooks sobre la shell de Odoo, Restart Odoo, odoo-update y el asistente del manual que responde solo con el manual y abre el PDF. Grabación real de la consola Forgia y de JupyterLab, subtítulos en cuatro idiomas.",
        },
        "video10": {
            "name": "Standby server and promote — tutorial de Forgia, episodio 10",
            "description": "Tutorial en inglés: servidor de reserva en una segunda VPS con réplica en streaming de la base de datos y copia de archivos, Promover con confirmación PROMOTE, aislamiento del antiguo principal, reinicio de las instancias como builds failover y cambio del DNS. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video11": {
            "name": "JupyterLab editor and manual assistant — tutorial de Forgia, episodio 11",
            "description": "Tutorial en inglés: la API REST de Forgia con token, lista de proyectos, creación de una rama, build en cola, log en directo por WebSocket, shell de la rama por WebSocket, documentación interactiva /docs y registro de actividad. Grabación real de la API y la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video12": {
            "name": "JupyterLab editor and manual assistant — tutorial de Forgia, episodio 12",
            "description": "Tutorial en inglés: comparación honesta función por función entre Forgia y Odoo.sh, coste, copias de seguridad, entornos, herramientas de desarrollo, monitorización, actualizaciones, alta disponibilidad, API, dónde gana Forgia, dónde gana Odoo.sh, qué depende y los límites declarados. Grabación de la página de comparación de forgiash.com, subtítulos en cuatro idiomas.",
        },
        "video13": {
            "name": "Dominios personalizados y HTTPS — tutorial de Forgia, episodio 13",
            "description": "Tutorial en inglés: dominios personalizados en una rama, registros DNS CNAME o A, comprobación DNS con resultado, certificado Let's Encrypt automático, redirección HTTP-HTTPS, verificación con curl y openssl, problemas comunes de DNS y puerto 80. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video14": {
            "name": "Forgia en un NAS o con Docker Compose — tutorial de Forgia, episodio 14",
            "description": "Tutorial en inglés: Forgia en un NAS Synology con install-nas.sh o en un servidor con Docker y Docker Compose, requisitos, puertos 8000 y 8080, volúmenes, archivo .env, compose principal y variante local, consola tras la instalación. Grabación de la consola Forgia y pasos de terminal, subtítulos en cuatro idiomas.",
        },
        "video15": {
            "name": "Copias de seguridad avanzadas: S3/SFTP, retención y prueba de restauración — tutorial de Forgia, episodio 15",
            "description": "Tutorial en inglés: copias de seguridad avanzadas en Forgia, frecuencia cada 6 o 12 horas, diaria o semanal, hora y retención, copias fuera de la VPS a un NAS SFTP y un bucket S3 con prueba de conexión, copia manual con barra de progreso y resultado por destino, retención y restauración de prueba en staging con base neutralizada. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video16": {
            "name": "Activa el asistente de IA: proveedor, clave y modelo — tutorial de Forgia, episodio 16",
            "description": "Tutorial en inglés: cómo activar el asistente del manual de Forgia, Sistema → Asistente, elección del proveedor entre OpenRouter, Anthropic, OpenAI, Gemini, DeepSeek, OpenCode o un servicio compatible con OpenAI, creación y guardado de la clave API, elección del modelo del catálogo con el filtro free, Guardar y probar, pregunta desde la consola con respuesta citada que abre el PDF del manual, y apagado quitando la clave. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video17": {
            "name": "De Odoo.sh a Forgia: código, base de datos y archivos — tutorial de Forgia, episodio 17",
            "description": "Tutorial en inglés: pasar de Odoo.sh a Forgia, proyecto nuevo desde el mismo repositorio de GitHub, rama de staging, zip de Odoo.sh descargado desde Backups con Download, importación en Sistema → Importar desde Odoo.sh con subida en bloques de 8 MB, confirmación, log de la build con restauración del dump, copia de los adjuntos, neutralización e inicio del servicio, y comprobación de la copia y paso a producción. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video18": {
            "name": "¿La build ha fallado y ahora? Leer el log, copiarlo, corregir y reconstruir — tutorial de Forgia, episodio 18",
            "description": "Tutorial en inglés: qué hacer cuando una build de Forgia falla, lectura del log desde abajo con errores en rojo, avisos en amarillo y comandos en azul claro, Copiar todo el log al portapapeles, tres errores típicos en una rama de desarrollo (librería Python que falta en requirements.txt, campo equivocado en una vista con ParseError, dependencia de Odoo que falta en el manifest), la corrección y Reconstruir hasta la build correcta. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video19": {
            "name": "Builds de desarrollo a medida: conservar los datos entre builds, elegir módulos y tests, otra versión de Odoo por rama — tutorial de Forgia, episodio 19",
            "description": "Tutorial en inglés: las opciones de la pestaña Branch de Forgia para cada rama de desarrollo, Base de datos entre builds para conservar los datos, Módulos a instalar desde una lista, Tests y Test tags, otra versión de Odoo por rama con confirmación y base recreada (Odoo 20.0), log de la build con módulos elegidos y tests. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video20": {
            "name": "Trabajar en equipo: claves SSH, roles y avisos por correo cuando una build o una copia de seguridad falla — tutorial de Forgia, episodio 20",
            "description": "Tutorial en inglés: las claves SSH de tu cuenta (Importar de GitHub, añadir, huellas, quitar) y el comando SSH de la pestaña Shell; la pestaña Colaboradores con los roles Admin, Tester y Developer y lo que ve un Developer en desarrollo, staging y producción; Sistema > Notificaciones con destinatarios, builds, copias de seguridad, copias externas y actualizaciones de Odoo fallidas, servidor SMTP y correo de prueba. Grabación real de la consola Forgia, subtítulos en cuatro idiomas.",
        },
        "video21": {
            "name": "Actualizar Forgia sin riesgos: copia de producción, notas de la versión, actualización en el VPS y comprobaciones — tutorial de Forgia, episodio 21",
            "description": "Tutorial en inglés: Hacer copia de producción ahora con barra de progreso y la copia completada con Restaurar aquí; el número de versión y la ventana Novedades de Forgia; los comandos para actualizar Forgia en el VPS (base de la consola, forgia.tar.gz, docker compose up -d --build, installa-forgia.cmd en Windows); las comprobaciones tras actualizar en Sistema > Estado y en el proyecto. Grabación real de la consola Forgia con una tarjeta animada, subtítulos en cuatro idiomas.",
        },
        "video22": {
            "name": "¿Odoo va lento? Encuentra la línea de código con los gráficos de Monitorización y el profiler — tutorial de Forgia, episodio 22",
            "description": "Tutorial en inglés: los gráficos de peticiones, errores y tiempo de respuesta en la pestaña Monitorización de Forgia 1.3, el salto de unos 200 a más de 600 ms después de un despliegue, el Profiler con Iniciar la grabación y Detener y mostrar sin reiniciar Odoo, el gráfico de llamas con el archivo y la línea que hay que corregir (una búsqueda dentro de un bucle), la corrección y la comprobación del día siguiente. Grabación real de la consola Forgia con datos de demostración, subtítulos en cuatro idiomas.",
        },
        "operating_system": "Linux, Docker, Synology DSM",
        "features": [
            "Open source en GitHub",
            "100 % gratuito, sin cuota de plataforma",
            "Hosting Odoo autoalojado",
            "Despliegue de Odoo desde GitHub",
            "Producción, staging y desarrollo",
            "Copia de seguridad y restauración",
            "Actualizaciones de Odoo",
            "Enlace público de demostración para clientes",
            "Editor JupyterLab y asistente del manual",
            "API REST y WebSocket",
        ],
        "pages": {
            "registrati": {
                "nav": "Registro",
                "title": "Registro para las actualizaciones — Forgia",
                "description": "Deja tu correo para saber cuándo sale una nueva versión de Forgia, una corrección importante o una función nueva. Opcional, gratuito, con consentimiento explícito.",
                "keywords": "actualizaciones Forgia, boletín Forgia, novedades Forgia, registro Forgia, hosting Odoo open source",
            },
            "privacy": {
                "nav": "Privacidad",
                "title": "Aviso de privacidad — Forgia",
                "description": "Aviso de privacidad del registro a las actualizaciones de Forgia y de los informes enviados desde el sitio: qué datos, por qué, dónde terminan, cuánto tiempo y cómo borrarlos.",
                "keywords": "privacidad Forgia, aviso de privacidad, RGPD, eliminación de datos",
            },
            "segnala": {
                "nav": "Informar",
                "title": "Informar de un problema o proponer una mejora — Forgia",
                "description": "Informa de un problema de Forgia o propón una mejora: formulario sin cuenta o GitHub, con los informes públicos y su estado.",
                "keywords": "informar error Forgia, problemas Forgia, proponer mejoras Forgia, hosting Odoo open source",
            },
            "index": {
                "nav": "Inicio",
                "title": "Forgia — hosting Odoo open source y 100 % gratuito, alternativa a Odoo.sh",
                "description": "Forgia es la alternativa open source y 100 % gratuita a Odoo.sh: código en GitHub, instancias Odoo en Docker, producción, staging y desarrollo, copias de seguridad, enlace público de demostración y API REST. En tu servidor o NAS.",
                "keywords": "Forgia, Forgia open source, alternativa Odoo.sh open source, alternativa Odoo.sh gratuita, hosting Odoo open source, hosting Odoo gratuito, Odoo.sh alternative, hosting Odoo autoalojado, hosting Odoo, despliegue Odoo GitHub, Odoo Docker, staging Odoo, copia de seguridad Odoo, Odoo Enterprise, Odoo Community, Odoo 18, Odoo 19, Odoo 20, VPS Odoo, NAS Synology Odoo, ERP Odoo, API Odoo, Traefik, Let's Encrypt, GitHub",
            },
            "funzioni": {
                "nav": "Funciones",
                "title": "Funciones — Forgia: despliegue GitHub, copias, staging y API para Odoo",
                "description": "Todas las funciones de Forgia: despliegue desde GitHub, copia y restauración, monitorización, seguridad, actualizaciones Odoo, servidor de reserva, enlace público para clientes, editor JupyterLab y API.",
                "keywords": "funciones Forgia, despliegue Odoo GitHub, webhook GitHub Odoo, copia de seguridad Odoo, restauración Odoo, monitorización Odoo, seguridad Odoo, actualizaciones Odoo, funciones Odoo.sh, editor JupyterLab Odoo, asistente manual Odoo, enlace público clientes, servidor de reserva Odoo, API Odoo, temas consola Forgia",
            },
            "confronto": {
                "nav": "Comparación",
                "title": "Forgia vs Odoo.sh — comparación de funciones | Forgia",
                "description": "Comparación entre Forgia y Odoo.sh: infraestructura, costes, copias de seguridad, entornos, herramientas de desarrollo, monitorización, actualizaciones, alta disponibilidad, roles, acceso público y API.",
                "keywords": "Forgia vs Odoo.sh, alternativa Odoo.sh, comparación Odoo.sh, Odoo.sh alternative, precio Odoo.sh, coste Odoo.sh, hosting Odoo, Odoo.sh autoalojado, migrar desde Odoo.sh, Odoo.sh vs Forgia, plataforma Odoo autoalojada",
            },
            "installazione": {
                "nav": "Instalación",
                "title": "Instalación — Forgia: instalar Odoo autoalojado en VPS o NAS",
                "description": "Instala Forgia en un VPS Linux, un NAS Synology o en local: requisitos, primer proyecto, repositorio GitHub creado por Forgia, webhook, API y lista de seguridad. Vídeo tutorial y manuales PDF en italiano, inglés, español y francés.",
                "keywords": "instalar Forgia, instalación Odoo VPS, vídeo tutorial instalación Forgia, tutorial instalación Odoo, Odoo NAS Synology, Odoo Docker, webhook GitHub Odoo, instalación Odoo autoalojado, manual Odoo PDF, manual Forgia PDF, Odoo VPS Linux, sslip.io, Traefik, Let's Encrypt, Odoo Docker Compose, requisitos Odoo",
                "video_name": "Install Forgia in 4 commands — tutorial de Forgia, episodio 1",
                "video_description": "Tutorial de dos minutos en inglés: cómo instalar Forgia, hosting Odoo open source y gratuito, en un VPS Linux en cuatro comandos. Requisitos, comandos, dominio o sslip.io y primer acceso a la consola Forgia. Subtítulos en italiano, inglés, francés y español.",
            },
            "video": {
                "nav": "Vídeos",
                "title": "Vídeos tutoriales — Forgia: instalación, despliegue, copias y actualizaciones para Odoo",
                "description": "Los vídeos tutoriales de Forgia: instalación en 4 comandos, primer proyecto y despliegue desde GitHub, copias de seguridad, actualizaciones de Odoo y más. Grabaciones reales de la consola Forgia, con subtítulos en italiano, inglés, francés y español.",
                "keywords": "vídeos tutoriales Forgia, tutorial Odoo, vídeo instalación Odoo, vídeo Odoo autoalojado, consola Forgia, despliegue Odoo GitHub, copia de seguridad Odoo, actualizaciones Odoo, alternativa Odoo.sh vídeo, hosting Odoo open source vídeo, subtítulos Odoo",
            },
            "licenza": {
                "nav": "Licencia",
                "title": "Licencia — Forgia: software libre bajo GNU AGPLv3 (AGPL-3.0-only)",
                "description": "Forgia es software libre, distribuido bajo la GNU Affero General Public License v3.0 (solo la versión 3, AGPL-3.0-only), © 2026 Maurizio Girometti. Qué puedes hacer, obligaciones de distribución, sin garantía y licencias de Odoo Community y Enterprise.",
                "keywords": "licencia Forgia, AGPLv3, AGPL-3.0-only, GNU Affero General Public License, Forgia open source, licencia software libre, hosting Odoo open source, licencia de Forgia, Odoo Community LGPLv3, Odoo Enterprise, copyright Maurizio Girometti, SPDX-License-Identifier",
            },
        },
    },
}
