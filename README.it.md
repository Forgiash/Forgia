# Forgia: hosting gestito per Odoo

**Italiano** · [English](README.md)

Backend di una piattaforma in stile Odoo.sh / EasyInstance: crea istanze Odoo in container Docker, le collega a un repository GitHub, ricostruisce a ogni push, gestisce produzione, staging e sviluppo, fa backup e ripristini.

Forgia è un'alternativa self-hosted a Odoo.sh: gira sul tuo server o sul tuo NAS, con i tuoi backup e i tuoi dati.

## Come funziona

```
GitHub ──push──▶ /api/webhooks/github ──▶ build ──▶ container Odoo ──▶ Traefik ──▶ https://progetto.tuodominio.it
                                              │
                         Postgres condiviso ◀─┘──▶ backup in /srv/forgia/backups
```

Ogni **progetto** ha un repository di moduli e più **branch**. Ogni branch è un'istanza Odoo con database, filestore e indirizzo propri:

| Tipo | Indirizzo | Cosa succede a ogni build |
|---|---|---|
| Produzione | `progetto.dominio` | backup, poi aggiornamento dei moduli (`-u`). Se l'aggiornamento fallisce, vengono ripristinati automaticamente il backup e il codice precedente |
| Staging | `progetto-branch.dominio` | alla prima build (o su richiesta) copia del database di produzione, **neutralizzata** (niente email, cron, pagamenti reali), poi aggiornamento dei moduli |
| Sviluppo | `progetto-branch.dominio` | database nuovo con dati dimostrativi, installazione dei moduli del repository, test automatici |

Ogni push su un branch nuovo crea automaticamente un branch di sviluppo. Per portare un branch in produzione si usa `POST /api/branches/{id}/merge`, che fa il merge su GitHub e lancia il deploy, come su Odoo.sh.

Lo stato di una build è: `success`, `warning` (Odoo è partito ma il log contiene errori, per esempio test falliti) oppure `failed`.

## Provarlo subito, senza Docker

La modalità simulata finge container e database: è utile per sviluppare l'interfaccia o provare le API.

```bash
pip install -r requirements-dev.txt
FORGIA_RUNTIME=fake FORGIA_API_TOKEN=prova FORGIA_DATA_DIR=./data FORGIA_CERT_RESOLVER= \
  uvicorn app.main:app --reload
```

La console si apre su http://localhost:8000 (token `prova`); la documentazione delle API su http://localhost:8000/docs. Per i test: `pytest -q`.

## Installazione su una VPS (es. Aruba Cloud) in un comando

Serve una VPS Linux con IP pubblico e le porte 22, 80 e 443 aperte. Dal tuo computer:

```bash
scp forgia.tar.gz root@IP-DELLA-VPS:/root/
ssh root@IP-DELLA-VPS
tar xzf forgia.tar.gz && cd forgia-backend
sh install-vps.sh tua@email.it
```

Senza un tuo dominio, lo script usa `<ip-con-trattini>.sslip.io`, con HTTPS valido. Per usare un tuo dominio, passalo come secondo argomento e crea prima il record DNS jolly (vedi sotto). Alla fine lo script mostra l'indirizzo della console e il token.

## Installazione manuale su un server

Requisiti: un server Linux con Docker (almeno 4 GB di RAM per qualche istanza) e un dominio.

1. **DNS:** crea un record jolly `*.odoo.tuodominio.it` che punta all'IP del server.
2. **Configurazione:**
   ```bash
   sudo mkdir -p /srv/forgia/backups
   cp .env.example .env   # poi modifica token, dominio, password ed email
   ```
3. **Avvio:**
   ```bash
   docker compose up -d --build
   ```
   La console (interfaccia + API) risponde su `https://console.odoo.tuodominio.it`: accedi con il valore di `FORGIA_API_TOKEN`. I certificati HTTPS li crea Traefik con Let's Encrypt.

Per provarlo sul tuo computer senza HTTPS: nel `.env` imposta `FORGIA_BASE_DOMAIN=forgia.localhost` e lascia vuoto `FORGIA_CERT_RESOLVER`, poi
`docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build`.
L'API è su http://localhost:8000 e le istanze su http://nomeprogetto.forgia.localhost.

## Installazione su un NAS Synology (rete di casa)

Funziona su Synology con processore x86_64 o ARM a 64 bit e almeno 4 GB di RAM. Le porte 80 e 443 restano a DSM: Forgia usa la **8000** per la console e la **8080** per le istanze Odoo.

1. In DSM, installa **Container Manager** dal Centro pacchetti.
2. Sempre in DSM, apri Pannello di controllo → Terminale e SNMP e attiva **SSH**. L'utente con cui entri deve essere amministratore.
3. Con File Station carica `forgia.tar.gz` nella cartella condivisa `docker`.
4. Dal computer apri un terminale ed esegui:
   ```bash
   ssh tuoutente@IP-DEL-NAS
   cd /volume1/docker && tar xzf forgia.tar.gz && cd forgia-backend
   sudo sh install-nas.sh
   ```
   Lo script controlla il NAS, crea `.env` con token e password casuali, costruisce e avvia i container e alla fine stampa l'indirizzo della console e il token.
5. Apri `http://IP-DEL-NAS:8000` e accedi con il token.

Le istanze rispondono su `http://<progetto>.<ip-con-trattini>.sslip.io:8080`, per esempio `http://acme.192-168-1-10.sslip.io:8080`. sslip.io è un DNS pubblico che risponde con l'IP scritto nel nome, così non serve configurare nulla.

**Se le istanze non si aprono:** alcuni router (per esempio le FRITZ!Box) bloccano i nomi pubblici che puntano a indirizzi di casa: si chiama protezione dal DNS rebinding. Nelle impostazioni DNS del router aggiungi `sslip.io` tra le eccezioni. In alternativa, sul computer aggiungi al file hosts una riga per ogni istanza, per esempio `192.168.1.10 acme.192-168-1-10.sslip.io`.

**Da sapere sul NAS:**
- **Push da GitHub:** GitHub non può raggiungere un NAS in casa, quindi i push non avviano le build da soli. Dopo un push premi "Ricostruisci" nella console.
- **Prestazioni:** la produzione gira senza worker (`FORGIA_PROD_WORKERS=0`) per risparmiare memoria. Con 4 GB tieni attive due o tre istanze al massimo ed elimina i branch di sviluppo che non usi.
- **Firewall:** se il firewall di DSM è attivo, apri le porte 8000 e 8080 per la rete locale.
- **Comandi utili**, dalla cartella `forgia-backend`:
  - log: `sudo docker compose -f docker-compose.nas.yml logs -f api`
  - fermare: `sudo docker compose -f docker-compose.nas.yml down`
  - riavviare dopo un aggiornamento: `sudo sh install-nas.sh`

## Primo progetto

```bash
TOKEN=il-tuo-token; API=https://console.odoo.tuodominio.it/api

# crea il progetto: parte subito la build della produzione (branch main)
curl -X POST $API/projects -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"acme-erp","repo":"acme/odoo-addons","odoo_version":"18.0","git_token":"ghp_..."}'
```

La risposta contiene `webhook_secret`. Su GitHub apri il repository e vai in **Settings → Webhooks → Add webhook**, poi imposta:

- Payload URL: `https://console.odoo.tuodominio.it/api/webhooks/github`
- Content type: `application/json`
- Secret: il valore di `webhook_secret`
- Eventi: solo `push`

Da quel momento ogni push avvia una build. Il `git_token` serve per i repository privati e per il merge in produzione. Usa un token "fine-grained" con permesso *Contents: read and write* solo su quel repository.

## API principali

Tutte richiedono `Authorization: Bearer <FORGIA_API_TOKEN>`.

| Metodo | Percorso | Uso |
|---|---|---|
| GET/POST | `/api/projects` | elenco e creazione progetti |
| GET/PATCH/DELETE | `/api/projects/{id}` | dettaglio, modifica (versione, repository...), eliminazione |
| POST | `/api/projects/{id}/branches` | nuovo branch (`dev` o `staging`) |
| PATCH/DELETE | `/api/branches/{id}` | cambio tipo, `refresh_from_prod`, eliminazione |
| POST | `/api/branches/{id}/builds` | ricostruisci |
| POST | `/api/branches/{id}/merge` | porta il branch in produzione |
| GET | `/api/branches/{id}/builds` · `/api/builds/{id}` | storico e log delle build |
| GET | `/api/branches/{id}/logs` · `/metrics` | log del server Odoo, CPU e memoria |
| GET/POST | `/api/projects/{id}/backups` | elenco e backup manuale |
| POST | `/api/backups/{id}/restore` | ripristino (anche su un altro branch, es. staging) |
| WS | `/api/ws/builds/{id}?token=` | log della build in tempo reale |
| WS | `/api/ws/branches/{id}/shell?token=` | comandi nel container del branch |

I backup di produzione sono **automatici ogni giorno** (dopo `FORGIA_BACKUP_HOUR`), più uno prima di ogni deploy. Restano per `FORGIA_BACKUP_RETENTION_DAYS` giorni; quelli manuali non vengono cancellati.

## Odoo Enterprise

I moduli Enterprise non sono inclusi: servono un abbonamento Odoo e l'accesso al loro repository. Metti i moduli in `/srv/forgia/enterprise/<versione>` (es. `18.0/`), imposta `FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise` e crea il progetto con `"edition":"enterprise"`.

## Da sapere prima di andare in produzione

- **Sicurezza:** l'API ha accesso al socket Docker, quindi chi ha il token controlla il server. Usa un token lungo, tieni l'API dietro HTTPS e, se puoi, limita gli IP che la raggiungono. La shell esegue comandi dentro i container Odoo.
- **Un solo server:** tutte le istanze girano sulla stessa macchina con un unico Postgres. Per tanti clienti servono più nodi e un Postgres separato (ad esempio gestito).
- **Backup fuori dal server:** copia regolarmente `/srv/forgia/backups` altrove (S3, un altro server…). Un backup sulla stessa macchina non protegge da un guasto del disco.
- **Dati della piattaforma:** di default sono in SQLite (`/srv/forgia/forgia.db`). Per più sicurezza usa Postgres: `FORGIA_DATABASE_URL=postgresql+psycopg://...`.
- **Utenti:** c'è un solo token amministratore. Account multipli, ruoli e fatturazione sono il passo successivo.

## Struttura

`web/index.html` è la console: viene servita dal backend sullo stesso indirizzo delle API. Aperta da sola, senza server, parte in modalità demo con dati simulati.

```
app/
  main.py      avvio, tabelle, scheduler backup
  api.py       API REST e websocket
  webhooks.py  webhook GitHub (firma HMAC, push → build)
  builder.py   pipeline di build per produzione / staging / sviluppo
  odoo.py      comandi Odoo, volumi, etichette Traefik
  backups.py   dump database + filestore, ripristino, backup giornalieri
  runtime.py   Docker reale o simulato
  gitops.py    clone / fetch / checkout
tests/         test end-to-end in modalità simulata
```

## Documentazione

In `docs/` ci sono due manuali utente completi, 37 pagine ciascuno:

- `docs/Forgia-Manuale-IT.pdf` — italiano
- `docs/Forgia-Manual-EN.pdf` — inglese

Coprono installazione su VPS, NAS e in locale, progetti e branch, build e log, backup e ripristino (compreso l'import da Odoo.sh), monitoraggio, sicurezza e il riferimento completo delle API.
