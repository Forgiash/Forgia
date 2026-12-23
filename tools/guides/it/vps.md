nav: Installare Odoo su una VPS con Docker
title: Installare Odoo su una VPS con Docker: guida completa
description: Come installare Odoo 19 su una VPS Ubuntu con Docker Compose, PostgreSQL e HTTPS automatico: requisiti, file pronti, comandi provati ed errori comuni.
keywords: installare Odoo VPS, Odoo Docker, Odoo docker compose, Odoo 19 Ubuntu, Odoo HTTPS
h1: Installare Odoo su una VPS con Docker.
intro: Dalla VPS vuota a Odoo 19 con PostgreSQL e HTTPS. Prima a mano con Docker Compose, poi con Forgia se ti servono anche staging, deploy da GitHub e backup.

## Cosa serve
- Una VPS con Ubuntu 24.04, accesso root e un IP pubblico. Per una sola istanza parti da 2 CPU, 4 GB di RAM e 40 GB di disco; per lavorare comodo 4 CPU, 8 GB e 80 GB.
- Un nome a dominio, per esempio `odoo.tuodominio.it`, con un record DNS di tipo A che punta all'IP della VPS. Crealo prima di iniziare: serve per il certificato HTTPS.
- Le porte 22, 80 e 443 aperte, anche nel firewall del pannello del fornitore se ne ha uno.

> note Community o Enterprise? | L'immagine Docker ufficiale contiene Odoo Community, che è gratuito. I moduli Enterprise richiedono un abbonamento Odoo anche sul tuo server.

## Metodo 1: Docker Compose a mano
Va bene per una sola istanza che gestisci tu. Usa le immagini ufficiali di Odoo e PostgreSQL, più Caddy che ottiene e rinnova da solo il certificato HTTPS.

### 1. Installa Docker
{{code:vps-docker}}

### 2. Prepara la cartella e la password del database
{{code:vps-folder}}
Il file `.env` contiene una password casuale: non metterlo in un repository pubblico. I tuoi moduli vanno nella cartella `addons`.

### 3. Crea compose.yaml
Salva questo testo in `/opt/odoo/compose.yaml`. `azienda` è il nome del database: se lo cambi, cambialo in tutti i comandi.
{{code:vps-compose}}
Odoo e PostgreSQL non pubblicano porte: da Internet si raggiunge solo Caddy. L'opzione `--no-database-list` spegne la pagina che permette di creare, scaricare e cancellare i database.

### 4. Crea il Caddyfile
Nella stessa cartella, un file di nome `Caddyfile` con il tuo dominio:
{{code:vps-caddy}}

### 5. Crea il database e avvia
Scrivi una password vera al posto di `UNA-PASSWORD-LUNGA`. Così l'utente `admin` non va mai online con la password predefinita.
{{code:vps-start}}
Apri `https://odoo.tuodominio.it` ed entra come `admin`. La lingua si aggiunge nelle Impostazioni di Odoo, le app dal menu App.

> warn Il firewall di Ubuntu non basta | Docker apre le porte che pubblichi anche se ufw le blocca. Per questo il file pubblica solo 80 e 443: non aggiungere `ports` a `db`.

## Metodo 2: Forgia, con un comando
Il metodo a mano ti lascia da fare gli ambienti di prova, i deploy, i backup e gli aggiornamenti. [Forgia](page:index) è gratuito e open source e li gestisce da una console web, con un flusso simile a quello di Odoo.sh. Su una VPS nuova:
{{code:forgia-vps}}
Lo script installa Docker se manca, prepara PostgreSQL, HTTPS e firewall e alla fine stampa l'indirizzo della console e il token per entrare. Senza un dominio usa un nome sslip.io con l'IP della VPS, comunque in HTTPS. Poi in console premi **Nuovo progetto**, scegli la versione di Odoo da 16.0 a 20.0 e, se vuoi, un repository GitHub.

> warn Usa una VPS dedicata | Per liberare le porte 80 e 443 lo script può fermare Apache, nginx o container già presenti. Non lanciarlo sulla stessa VPS del metodo 1 senza aver letto il [capitolo sull'installazione](man:2.1).

| Cosa | Compose a mano | Forgia |
| Odoo e PostgreSQL | Sì | Sì |
| HTTPS | Con Caddy | Automatico |
| Più istanze sulla stessa VPS | Da configurare | Dalla console |
| Staging con copia neutralizzata dei dati | A mano | Dalla console |
| Deploy a ogni push su GitHub | No | Sì |
| Backup e copie fuori dal server | Con uno script | Dalla console |

## Se qualcosa non va
- **Il certificato non arriva.** Il DNS non punta ancora alla VPS, oppure la porta 80 è chiusa. Guarda `docker compose logs caddy`.
- **Errore di password verso il database.** PostgreSQL usa la password solo la prima volta che crea il volume. Se hai cambiato `.env` dopo, rimetti quella di prima.
- **La VPS si blocca durante l'installazione delle app.** Quasi sempre è finita la RAM: 2 GB non bastano.
- **Un tuo modulo non compare.** Dev'essere in `addons`, poi riavvia Odoo e aggiorna l'elenco delle app con la modalità sviluppatore attiva.

## Prima di usarlo davvero
Odoo su un server tuo significa che aggiornamenti e backup sono compito tuo. Il passo successivo è [il backup su S3](page:guida-s3): fallo prima di inserire dati veri.
