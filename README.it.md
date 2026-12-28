# Forgia: hosting gestito per Odoo

**Italiano** · [English](README.md) · [Español](README.es.md) · [Français](README.fr.md)

**Versione attuale: 1.2.0** · [Novità](CHANGELOG.it.md) · [Release](https://github.com/Forgiash/Forgia/releases)

Backend di una piattaforma in stile Odoo.sh / EasyInstance: crea istanze Odoo in container Docker, le collega a un repository GitHub, ricostruisce a ogni push, gestisce produzione, staging e sviluppo, fa backup e ripristini.

Forgia è un'alternativa self-hosted a Odoo.sh: gira sul tuo server o sul tuo NAS, con i tuoi backup e i tuoi dati.

## Forgia e Odoo.sh a confronto

| Aspetto | Odoo.sh | Forgia | Differenze principali (in più / in meno) |
|---|---|---|---|
| Infrastruttura e dati | Cloud gestito da Odoo su data center Google Cloud (in Europa: Belgio). La regione si sceglie alla creazione e non si cambia. | Server tuo con Docker: VPS Linux, NAS Synology (x86_64 o arm64) o macchina locale. | **Forgia in più:** controllo totale e sovranità sui dati, scegli tu dove stanno. **Forgia in meno:** manutenzione di server, rete, dominio e sistema operativo a tuo carico. |
| Modello di costo | Due voci: licenza Odoo Enterprise (piano Custom, per utente al mese) più l'hosting Odoo.sh a consumo: worker, GB di storage, ambienti di staging aggiuntivi, eventuale server dedicato. | Nessun canone di hosting, nessun costo per worker o staging: paghi il server che possiedi o noleggi, più una seconda VPS se vuoi la riserva, e ci metti il tempo per gestirlo. La licenza Odoo per utente resta dovuta se usi Enterprise; con Community nessuna licenza. | **Forgia in più:** costo di hosting fisso e prevedibile, staging e worker senza sovrapprezzo. **Forgia in meno:** il tempo di gestione è a tuo carico. **Pari:** la licenza Enterprise per utente si paga in entrambi i casi. |
| Backup: posizione e durata | Produzione: backup giornaliero, conservati 7 giornalieri, 4 settimanali e 3 mensili (fino a 3 mesi), su 3 server di backup in luoghi diversi; i mensili si recuperano solo tramite il supporto. Backup automatico "Update" quando un merge cambia la versione di un modulo o le dipendenze Python. Manuali (produzione e staging) durano 3 giorni, massimo 5 al giorno. Staging solo manuale, sviluppo mai. | In locale (/srv/forgia/backups/) più copie fuori sede facoltative su quante destinazioni vuoi, SFTP/NAS o S3 anche insieme (ogni backup va su tutte quelle attive; se una non risponde, le altre la ricevono comunque). Pianificati (ogni 6 h, 12 h, giorno o settimana; produzione e, se vuoi, staging) e pre-deploy prima di ogni build di produzione, con retention per progetto (14 giorni di default) applicata anche su ogni destinazione fuori sede. Manuali mai cancellati, né in locale né fuori sede. Pre-rinomina mai cancellati in locale, ma fuori sede seguono la retention. Eliminando un progetto i file di backup restano sul server (se non spunti "Elimina anche i backup") e le copie fuori sede non vengono toccate, ma escono dalla console: si recuperano a mano o si tolgono da Sistema › Pulizia. | **Forgia in più:** backup manuali senza scadenza anche fuori sede, frequenza e retention a scelta, backup automatici dello staging, copie su storage tuoi e su più destinazioni insieme, import diretto degli zip di Odoo.sh. **Forgia in meno:** la ridondanza geografica la configuri tu (destinazioni fuori sede); niente copia immutabile gestita da terzi. |
| Aggiornamenti core Odoo e changelog | Automatici ogni settimana su odoo, enterprise e themes (più passaggi straordinari per sicurezza urgente), produzione compresa. Un branch di sviluppo può fissare una revisione, che scade dopo 3 mesi. Nessun elenco delle modifiche. | Per ogni versione di Odoo: manuale, oppure giornaliero o settimanale (di default spento). Scegli se aggiornare Enterprise e/o l'immagine Community e cosa ricostruire: niente, sviluppo, o sviluppo e staging. La produzione non viene mai ricostruita in automatico. Finestra "Cosa è cambiato" con i nuovi commit divisi in Sicurezza, Correzioni di bug, Miglioramenti e Altro, con i più importanti evidenziati. | **Forgia in più:** decidi tu quando allinearti e vedi cosa cambia prima di ricostruire la produzione. **Forgia in meno:** le correzioni di sicurezza arrivano solo se pianifichi o lanci tu l'aggiornamento. |
| Documentazione e help in-app | Documentazione e FAQ sul sito odoo.com / odoo.sh. | Pulsante ? accanto alle funzioni e in ogni pagina della console: apre il manuale PDF alla pagina della funzione, in italiano, inglese, spagnolo o francese. | **Forgia in più:** help contestuale integrato nella lingua della console. |
| Lingua dell'interfaccia | Inglese. | Console in italiano, inglese, spagnolo e francese, scelta dal menu in alto (la prima volta quella del browser). | **Forgia in più:** interfaccia e manuale in quattro lingue, italiano compreso. |
| Moduli Enterprise | Sorgenti Enterprise forniti e aggiornati dalla piattaforma; la licenza non è inclusa nel prezzo dell'hosting (serve un abbonamento Odoo). | Scaricati da GitHub (odoo/enterprise) con il token GitHub di un progetto che ha accesso al repository. | **Odoo.sh in più:** nessuna configurazione. **Forgia in meno:** serve un accesso al repository Enterprise e un token. **Pari:** abbonamento Odoo necessario in entrambi i casi. |
| Alta affidabilità (HA) | Storage replicato in tempo reale, backup su 3 server, monitoraggio 24/7, server gestiti e migrati da Odoo. Non è un cluster attivo-attivo dichiarato. | Server di riserva facoltativo su una seconda VPS: replica in streaming del database, copia dei file ogni pochi minuti, pulsante **Promuovi** nella console. Senza riserva: un solo server e un solo PostgreSQL condiviso da tutte le istanze. | **Pari:** copia dei dati in un altro datacenter, se colleghi una riserva. **Odoo.sh in più:** passaggio gestito e monitoraggio 24/7. **Forgia in meno:** la promozione e il cambio del DNS li fai tu. |
| Ambienti e deploy | Produzione, staging (neutralizzato, con mail catcher) e sviluppo (dati demo e test), aggiornati a ogni push su GitHub. Staging oltre quelli inclusi a pagamento; database di staging cancellati dopo un mese, di sviluppo dopo circa 3 giorni. | Produzione, staging neutralizzato (niente azioni pianificate né pagamenti reali) e sviluppo (dati demo, test facoltativi), aggiornati a ogni push con webhook GitHub firmato (HMAC SHA-256). Mail catcher (Mailpit) su staging e sviluppo: le email si leggono nella scheda Email del branch, con le regole del ruolo. Staging gratuiti e senza limite di numero (contano RAM e disco del server); i database non vengono cancellati in automatico. Ogni branch di sviluppo sceglie quali moduli installare (tutti quelli del repository o un elenco), se eseguire i test e con quali test tag. Un branch di sviluppo può usare un'altra versione di Odoo (per preparare una migrazione) e bloccare la revisione di Odoo per 3 mesi. Ogni branch può rispondere anche su domini tuoi, con certificato Let's Encrypt automatico (serve Forgia sulle porte 80 e 443). | **Pari:** stessa logica per branch, merge in produzione, neutralizzazione e mail catcher. **Forgia in più:** staging senza costi aggiuntivi, finché bastano RAM e disco, e database persistenti. |
| Accesso e sicurezza | Solo account GitHub (con la sua verifica in due passaggi); SSH ai build con chiave personale. | Utente e password locali con verifica in due passaggi (TOTP), accesso con GitHub facoltativo, token di emergenza (anche per gli script). Il pulsante Apri entra in Odoo come amministratore del database, come Connect su Odoo.sh, secondo il ruolo e nel registro; Apri come… entra come un qualsiasi altro utente del database (Connect as). | **Forgia in più:** collaboratori senza obbligo di account GitHub. |
| Strumenti di sviluppo | Shell web interattiva (più schede), SSH, editor online (IDE), profiler, mail catcher, log in tempo reale (odoo, install, update, query lente, webshell, editor), scheda Upgrade. | SSH al server (VPS o NAS) con accesso root: da lì `docker exec -it` dà una shell interattiva in qualsiasi container e `psql` su tutti i database. Nella console: shell nel container un comando alla volta, non interattiva (psql già configurato), con i limiti del ruolo e ogni comando nel registro; SSH per ogni collaboratore con la sua chiave e i permessi del ruolo, con i comandi Odoo pronti (`odoo-shell`, `odoo-update`, `odoo-restart`…) e ogni sessione nel registro; log di build e server, da copiare negli appunti con un clic; browser del database per gli Admin di Forgia (Adminer o pgAdmin, scelto all'installazione); download dei backup; log delle query lente per branch con soglia, ricerca e riepilogo; profiler con flame graph e funzioni più pesanti, anche in produzione; editor online JupyterLab sui branch di sviluppo e di staging (codice modificabile, terminale interattivo con git, notebook con la shell di Odoo) e pulsante Riavvia Odoo; prova della migrazione a una nuova versione con il servizio di Odoo (upgrade.odoo.com) su un branch di sviluppo, con rapporto scaricabile, poi passaggio guidato della produzione alla nuova versione (sito fermo, migrazione rifatta sui dati più recenti, ritorno indietro automatico se qualcosa non va). | **Forgia in più:** accesso root completo al server, browser del database via web. **Odoo.sh in più:** editor online anche in produzione (con il codice in sola lettura), shell web interattiva a più schede. **Da sapere:** in Forgia una migrazione completa con il servizio di Odoo non è ancora stata provata dal vivo. |
| Audit, monitoraggio e API | Registro di audit per gli Admin del progetto e log della webshell; Monitor con memoria, CPU, storage, richieste HTTP, tempi di risposta e email (dati vecchi aggregati). API: solo XML-RPC di Odoo, nessuna API della piattaforma; PostgreSQL esterno in sola lettura solo su hosting dedicato. | Registro attività (accessi e tentativi falliti, ogni comando della shell, build, backup, utenti, sistema) conservato 1 anno. CPU e memoria per branch e server, richieste, errori e tempi di risposta per branch: al minuto per 35 giorni, orari per 400 giorni. API REST completa della piattaforma più WebSocket (log delle build e shell). | **Forgia in più:** API della piattaforma per script e automazioni, storico delle metriche più lungo, registro con ogni comando. **Forgia in meno:** nessun grafico delle email. |
| Avvisi | Email agli Admin del progetto (per esempio revisione in scadenza o cambio di IP). | Email da un tuo server SMTP quando falliscono una build, un backup, una copia fuori sede o un aggiornamento di Odoo, quando un sito non risponde, il disco si riempie o un certificato sta per scadere; eventi, destinatari e lingua a scelta (Sistema › Notifiche). | **Forgia in più:** avvisi su backup, build, siti e disco. |
| Aiuto sulla piattaforma | Documentazione online su odoo.com da consultare. | **Assistente del manuale** nella console: domande in linguaggio naturale, risposte prese solo dal manuale di Forgia nella lingua della console, con le sezioni citate che aprono il PDF alla pagina giusta. Il modello lo scegli tu: API native di Claude, ChatGPT, Gemini e DeepSeek, aggregatori come OpenRouter e OpenCode Zen/Go, modelli gratuiti o qualsiasi servizio compatibile OpenAI, anche un Ollama in casa (Sistema › Assistente). | **Forgia in più:** risposte immediate sul funzionamento della piattaforma. **Forgia in meno:** serve la chiave di un fornitore di modelli, di solito a consumo (i modelli gratuiti hanno limiti d'uso). |
| Ruoli e permessi | Admin, Tester, Developer per progetto; solo gli Admin vedono impostazioni e audit. | Stessi ruoli con gli stessi limiti per stage, più l'Admin di Forgia che gestisce il server, tutti i progetti e gli utenti. | **Forgia in più:** livello amministrativo globale e gestione centralizzata degli utenti. |
| Accesso pubblico e link demo | Impostazione Allow public access: la pagina delle build diventa pubblica e i visitatori possono aprire le build di sviluppo con log, shell ed email. Di produzione e staging vedono solo lo stato. | Link pubblico per i clienti su sviluppo e staging: apre Odoo come l'utente del database che scegli, con scadenza (da 1 a 90 giorni o nessuna), limite di aperture e ogni accesso nel registro. La produzione non ha mai un link pubblico e i log delle build restano privati. | **Dipende:** sono funzioni diverse. Odoo.sh apre le build di sviluppo a chi vuole esaminarle; Forgia dà al cliente un accesso controllato a Odoo. |
| Ciclo di vita delle versioni Odoo | Correzioni di sicurezza per circa 3 anni (supporto standard). Dopo 3 anni e mezzo +25% sull'abbonamento; a 6 anni la versione è dismessa e i database bloccati. | Nessun blocco: tieni la versione che vuoi, a tuo rischio, perché finito il supporto standard Odoo non pubblica più correzioni di sicurezza. Con un abbonamento Enterprise il supplemento del 25% di Odoo vale anche sul tuo server. | **Dipende:** Forgia non impone aggiornamenti, ma una versione fuori supporto resta senza correzioni di sicurezza. |

Fonti per Odoo.sh: documentazione ufficiale ([Branches](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/branches.html), [Settings](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/settings.html)), [prezzi](https://www.odoo.sh/pricing), [FAQ](https://www.odoo.sh/faq), [supporto standard ed esteso](https://www.odoo.com/documentation/20.0/administration/standard_extended_support.html) e [contratto Enterprise](https://github.com/odoo/documentation/blob/20.0/content/legal/terms/enterprise.rst), verificate a dicembre 2026.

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

Ogni push su un branch nuovo crea automaticamente un branch di sviluppo. Per ogni branch di sviluppo scegli il database tra una build e l'altra: nuovo con dati dimostrativi (come Odoo.sh), mantenuto con solo l'aggiornamento dei moduli, oppure una copia neutralizzata della produzione che poi resta (`dev_db`: `new`, `keep`, `prod`). I sottomoduli Git si scaricano a ogni build; quelli privati su GitHub con il token del progetto (che deve avere accesso anche ai loro repository), come la deploy key di Odoo.sh. Come su Odoo.sh, l'esito di ogni build compare su GitHub accanto al commit (permesso del token "Commit statuses: read and write", si spegne nelle impostazioni del progetto), e il pulsante "Verifica il webhook" controlla, prova con un ping e corregge il webhook del repository (permesso "Webhooks: read and write"). Per portare un branch in produzione si usa `POST /api/branches/{id}/merge`, che fa il merge su GitHub e lancia il deploy, come su Odoo.sh.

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

Serve una VPS Linux con IP pubblico e le porte 22, 80 e 443 aperte. Entra nel server e lancia questi comandi, che scaricano Forgia da GitHub e la installano:

```bash
ssh root@IP-DELLA-VPS
mkdir -p forgia-backend
curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
  | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
cd forgia-backend
sh install-vps.sh tua@email.it
```

Senza un tuo dominio, lo script usa `<ip-con-trattini>.sslip.io`, con HTTPS valido. Per usare un tuo dominio, aggiungi `--dominio=odoo.tuodominio.it` dopo l'email e crea prima il record DNS jolly (vedi sotto). Alla fine lo script mostra l'indirizzo della console e il token.

Le porte sono 80 e 443 di default; altre si scelgono con `--porta-http=` e `--porta-https=` (lo script le ricorda). Let's Encrypt chiama sempre la porta 80 pubblica: con un'altra porta HTTP il certificato è quello privato di Forgia, a meno che la porta 80 sia inoltrata a quella (`--certificato=le`). Vedi il manuale, 2.6.

## Installazione manuale su un server

Requisiti: un server Linux con Docker (almeno 4 GB di RAM per qualche istanza) e un dominio.

1. **DNS:** crea un record jolly `*.odoo.tuodominio.it` che punta all'IP del server.
2. **Download:** scarica Forgia da GitHub:
   ```bash
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   ```
3. **Configurazione:**
   ```bash
   sudo mkdir -p /srv/forgia/backups
   cp .env.example .env   # poi modifica token, dominio, password ed email
   ```
4. **Avvio:**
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
3. Dal computer apri un terminale ed esegui:
   ```bash
   ssh tuoutente@IP-DEL-NAS
   cd /volume1/docker
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   sudo sh install-nas.sh
   ```
   Lo script controlla il NAS, crea `.env` con token e password casuali, costruisce e avvia i container e alla fine stampa l'indirizzo della console e il token.
4. Apri `http://IP-DEL-NAS:8000` e accedi con il token.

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

Il repository non c'è ancora? Aggiungi `"create_repo": true` (e `"repo_private": false` se lo vuoi pubblico): Forgia lo crea su GitHub con un primo commit, il branch di produzione e il webhook dei push già configurato, quindi i passaggi qui sopra non servono. Nella console è la casella **Crea il repository su GitHub** del nuovo progetto. Il token deve poter creare repository: permesso classico `repo`, oppure fine-grained con *Administration*, *Contents* e *Webhooks* in scrittura. Dettagli nella sezione 4.1 del manuale.

## API principali

Tutte richiedono `Authorization: Bearer <FORGIA_API_TOKEN>`.

| Metodo | Percorso | Uso |
|---|---|---|
| GET/POST | `/api/projects` | elenco e creazione progetti |
| GET/PATCH/DELETE | `/api/projects/{id}` | dettaglio, modifica (versione, repository...), eliminazione |
| POST | `/api/projects/{id}/branches` | nuovo branch (`dev` o `staging`) |
| PATCH/DELETE | `/api/branches/{id}` | cambio tipo, `refresh_from_prod`, moduli e test dello sviluppo (`install_mode`, `install_modules`, `test_mode`, `test_tags`), domini personalizzati (`domains`), versione e revisione di Odoo dello sviluppo (`odoo_version`, `pin_odoo`), eliminazione |
| POST | `/api/branches/{id}/builds` | ricostruisci |
| POST | `/api/branches/{id}/merge` | porta il branch in produzione |
| GET | `/api/projects/{id}/webhook` | verifica del webhook GitHub del progetto |
| POST | `/api/projects/{id}/webhook/ping` · `/webhook/fix` | ping del webhook; correzione o creazione con indirizzo e secret di Forgia |
| POST | `/api/branches/{id}/upgrade` | prova la migrazione della produzione alla versione del branch con il servizio di Odoo (`{"contract": ...}` facoltativo), come la scheda Upgrade di Odoo.sh |
| GET | `/api/builds/{id}/upgrade-report` | rapporto della migrazione |
| POST | `/api/branches/{id}/upgrade-production` | porta la produzione alla versione e al codice del branch di sviluppo provato (`{"confirm": "<nome del progetto>", "contract": ...}`), con ritorno indietro automatico |
| POST | `/api/branches/{id}/connect` | apri Odoo già collegato come amministratore, o come l'utente in `{"login": ...}` (link di un minuto, come Connect / Connect as su Odoo.sh) |
| POST | `/api/branches/{id}/connect/warm` | prepara in sottofondo la sessione di Odoo e carica la sua interfaccia, così Apri è immediato (la sessione si crea senza odoo shell) |
| GET | `/api/branches/{id}/domains/check` | dove puntano nel DNS i domini personalizzati del branch |
| GET | `/api/branches/{id}/odoo-users` | utenti attivi del database, per Apri come… |
| GET / PUT | `/api/branches/{id}/public` | link pubblico per i clienti: stato, attivazione (`enabled`, `login`, `days`, `new_link`) |
| GET | `/api/branches/{id}/builds` · `/api/builds/{id}` | storico e log delle build |
| GET | `/api/branches/{id}/logs` · `/metrics` | log del server Odoo, CPU e memoria |
| GET | `/api/branches/{id}/metrics/history` | storico di CPU, memoria, richieste, errori e tempi di risposta |
| POST | `/api/branches/{id}/ide` | avvia l'editor online di un branch di sviluppo o di staging (la prima volta prepara l'immagine: rispondi di nuovo finché `state` è `preparing`); quando gira restituisce il link di un minuto che apre JupyterLab. `GET` dà lo stato, `DELETE` lo chiude |
| POST | `/api/branches/{id}/restart` | riavvia Odoo del branch così com'è, per rileggere il codice Python modificato nell'editor |
| GET | `/api/branches/{id}/slow-queries` | query lente del database del branch e riepilogo (`hours` da 1 a 168); soglia con `PATCH /api/branches/{id}` e `slow_ms` (0 = spento) |
| GET / POST | `/api/branches/{id}/profiles`, `/profiles/stop` | registrazioni del profiler: elenco, avvio (`seconds` da 5 a 300), stop; `/{n}` dà il grafico, `/{n}/raw` il file per speedscope, `DELETE` la elimina |
| GET/POST | `/api/projects/{id}/backups` | elenco e backup manuale |
| POST | `/api/backups/{id}/restore` | ripristino (anche su un altro branch, es. staging) |
| WS | `/api/ws/builds/{id}?token=` | log della build in tempo reale |
| GET/PUT | `/api/system/notify` | notifiche email (Admin di Forgia) |
| POST | `/api/system/notify/test` | manda un'email di prova |
| POST | `/api/assistant/ask` | domanda all'assistente del manuale: risposta e sezioni citate |
| GET/PUT | `/api/system/assistant` | fornitore, chiavi, indirizzi e modelli dell'assistente (Admin di Forgia) |
| GET | `/api/system/assistant/models?provider=…` | catalogo dei modelli di un fornitore (Admin di Forgia) |
| GET/POST/DELETE | `/api/system/register` | registrazione facoltativa per gli aggiornamenti: stato, invio con consenso, ritiro (Admin di Forgia) |
| POST | `/api/system/register/skip` | `later` (di nuovo tra 30 giorni) o `never` |
| GET | `/api/ssh` | SSH per i collaboratori: attivo o no, porta, impronta del server |
| GET/POST/DELETE | `/api/auth/ssh-keys` · `/api/auth/ssh-keys/{id}` | chiavi SSH del proprio account |
| POST | `/api/auth/ssh-keys/github` | importa le chiavi pubbliche dell'account GitHub collegato |
| WS | `/api/ws/branches/{id}/shell?token=` | comandi nel container del branch |

I backup di produzione sono **automatici ogni giorno** (dopo `FORGIA_BACKUP_HOUR`), più uno prima di ogni deploy. Restano per `FORGIA_BACKUP_RETENTION_DAYS` giorni; quelli manuali non vengono cancellati.

## Accesso SSH per i collaboratori

Come su Odoo.sh, ogni collaboratore entra via SSH nel container di un branch con **la propria chiave** e **i permessi del suo ruolo** (Admin ovunque, Tester su sviluppo e staging, Developer sullo sviluppo): una shell vera, con i programmi interattivi. Le chiavi pubbliche si aggiungono in **Il tuo account** (o si importano dall'account GitHub collegato); il comando da copiare è nella scheda **Shell** del branch:

```
ssh -p 2222 forgia-acme-feat-1a2b@console.tuodominio.it
ssh -p 2222 forgia-acme-feat-1a2b@console.tuodominio.it odoo-update mio_modulo
```

Comandi pronti: `odoo-shell`, `odoo-update` e `odoo-install` MODULI, `odoo-restart`, `odoo-test` (solo sviluppo), `odoo-log`, `psql`. Solo chiavi, niente password, inoltro di porte o SFTP; ogni sessione finisce nel registro e Forgia ricontrolla utente e ruolo ogni 30 secondi. La porta (2222 di default) si sceglie con `--porta-ssh=N` o si spegne con `--porta-ssh=no`; se il fornitore della VPS ha un firewall suo, aprila anche lì. Dettagli nella sezione 6.14 del manuale.

## Link pubblico per i clienti

Per far provare una demo a un cliente senza dargli un account: nella scheda **Branch** di un branch di sviluppo o di staging un Admin del progetto attiva **Link pubblico per i clienti**, sceglie l'utente di Odoo con cui il visitatore entra e la scadenza (1, 7, 30, 90 giorni o nessuna). Il link, del tipo `https://<branch>/__forgia/connect/demo/<codice>`, apre Odoo già collegato; **Nuovo link** invalida il precedente. La produzione non ha mai un link pubblico, ogni apertura finisce nel registro attività con l'IP del visitatore e al massimo 20 aperture ogni 10 minuti. Usa un utente di Odoo con pochi permessi: lo staging contiene una copia neutralizzata dei dati veri. Dettagli nella sezione 6.15 del manuale.

## Odoo Enterprise

I moduli Enterprise non sono inclusi: servono un abbonamento Odoo e l'accesso al loro repository. Metti i moduli in `/srv/forgia/enterprise/<versione>` (es. `18.0/`), imposta `FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise` e crea il progetto con `"edition":"enterprise"`.

## Temi della console

In alto, accanto alla lingua, si sceglie il tema dei colori: **automatico** (chiaro o scuro come il sistema), **scuro**, **chiaro**, **blu notte** o **azzurro**. La scelta resta nel browser e si applica subito; sul telefono il selettore è in **Il tuo account**. Dettagli nella sezione 1.8 del manuale.

## Assistente del manuale

Il pulsante con il fumetto in alto nella console apre un assistente che risponde alle domande su Forgia usando **solo il manuale**, nella lingua della console, e cita le sezioni da cui prende la risposta (un clic apre il PDF alla pagina giusta). Forgia cerca le sezioni più vicine alla domanda e manda al modello solo quelle, la domanda e gli ultimi scambi: mai dati di progetti, branch, log o database.

Il modello lo fornisce un servizio a scelta, che un Admin di Forgia imposta in Sistema › Assistente: [OpenRouter](https://openrouter.ai) (una chiave per centinaia di modelli, anche gratuiti con `:free` nel nome), le API native di Anthropic (Claude), OpenAI (ChatGPT), Google Gemini (con livello gratuito) e DeepSeek, gli aggregatori OpenCode Zen e OpenCode Go, oppure qualsiasi servizio compatibile OpenAI a un indirizzo a scelta (Groq, Mistral, Together, un Ollama o LM Studio nella tua rete). Ogni fornitore tiene la sua chiave, il suo modello e il suo indirizzo, così si passa dall'uno all'altro senza riscriverli; il modello si sceglie da un catalogo con filtro e, dove il fornitore li pubblica, i prezzi. Predefiniti: `~anthropic/claude-sonnet-latest` su OpenRouter, `claude-opus-5-5` su Anthropic. Tutto si cambia quando vuoi, senza toccare il codice; senza chiave l'assistente è spento. Dettagli nella sezione 8.12 del manuale.

## Registrazione per ricevere aggiornamenti

Al primo accesso di un Admin la console propone, una volta sola, **Registrati per ricevere aggiornamenti**: email (obbligatoria), nome e azienda (facoltativi) e un consenso privacy esplicito. Si può rispondere **Più tardi** (lo richiede dopo 30 giorni) o **Non chiedere più**. Senza il consenso non parte nulla: Forgia manda una sola richiesta, quando premi Registrati, con esattamente i dati del modulo e la lingua della console, mai informazioni sul server, sui progetti o sugli utenti. I dati arrivano all'autore di Forgia tramite [Formspree](https://formspree.io) e servono solo per le email su nuove versioni e novità. In Sistema › Registrazione si vede lo stato e si può ritirare il consenso: Forgia invia la richiesta di cancellazione e toglie i dati dal server. L'indirizzo è `FORGIA_REGISTER_URL` nel file `.env`; vuoto, la registrazione è spenta. Dettagli nella sezione 8.13 del manuale.

## Server di riserva

Una seconda VPS, meglio in un altro datacenter, tiene una copia aggiornata di tutto ed è pronta a prendere il posto del server principale.

- **Database:** replica in streaming di Postgres attraverso un tunnel SSH; la porta di Postgres resta chiusa verso Internet.
- **File:** ogni 2-60 minuti (si sceglie nella console) la riserva copia con rsync la cartella di Forgia, il database della console e gli allegati di ogni istanza.
- **Chiave limitata:** la chiave SSH della riserva può solo leggere quelle cartelle, aprire il tunnel e mandare il proprio stato.
- **Installazione:** in Sistema → Server di riserva scrivi l'IP della nuova VPS e la password di root (o incolli una chiave SSH) e premi **Installa la riserva**. La console entra una volta con la password, ci mette una sua chiave SSH e poi usa solo quella: la password non viene salvata. Dopo un aggiornamento di Forgia premi **Aggiorna la riserva**. In alternativa resta `installa-riserva.cmd` dal PC, con un codice di collegamento valido 24 ore.
- **Promozione:** se il principale si ferma premi **Promuovi** nella console della riserva (o lancia `promuovi-riserva.cmd`). In pochi minuti la riserva isola il vecchio principale se risponde, promuove Postgres e riavvia tutte le istanze; poi sposti il DNS sul suo IP.

Serve un dominio tuo con TTL basso (60-300 secondi): con sslip.io l'indirizzo contiene l'IP e cambia per tutti dopo una promozione. Dettagli nella sezione 8.10 del manuale.

## Da sapere prima di andare in produzione

- **Sicurezza:** l'API ha accesso al socket Docker, quindi chi ha il token controlla il server. Usa un token lungo, tieni l'API dietro HTTPS e, se puoi, limita gli IP che la raggiungono. La shell esegue comandi dentro i container Odoo.
- **Un solo server:** tutte le istanze girano sulla stessa macchina con un unico Postgres. Per tanti clienti servono più nodi e un Postgres separato (ad esempio gestito).
- **Backup fuori dal server:** nella scheda Progetto della console aggiungi una o più destinazioni fuori sede (NAS via SFTP, storage S3), senza limite di numero: ogni backup viene copiato su tutte. Un backup sulla stessa macchina non protegge da un guasto del disco.
- **Dati della piattaforma:** di default sono in SQLite (`/srv/forgia/forgia.db`). Per più sicurezza usa Postgres: `FORGIA_DATABASE_URL=postgresql+psycopg://...`.
- **Notifiche:** in Sistema › Notifiche imposta un server SMTP e i destinatari, così una build,
  un backup o una copia fuori sede non riusciti, un sito che non risponde o il disco quasi pieno non passano inosservati. Se cade l'intera VPS Forgia non può scriverti: aggiungi un controllo esterno, per esempio UptimeRobot (manuale, 8.11).
- **Aggiornamenti di Forgia:** installare un aggiornamento riavvia Forgia. Le build in corso o in coda risultano interrotte, ma la più recente di ogni branch (un push o Ricostruisci) riparte da sola, una volta. Ripristini, importazioni e migrazioni vanno rilanciati a mano.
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
  standby.py   server di riserva: installazione, stato, codice, promozione
  notify.py    notifiche email (build, backup, copie fuori sede, aggiornamenti non riusciti)
  watch.py     avvisi su siti che non rispondono, disco quasi pieno e certificati
  assistant.py assistente del manuale (ricerca nelle sezioni, modelli di più fornitori)
  register.py  registrazione facoltativa per gli aggiornamenti (solo con consenso)
  sshgate.py   SSH per i collaboratori (chiavi, ruoli, comandi Odoo pronti)
  version.py   numero di versione (la console lo mostra accanto al logo)
tests/         test end-to-end in modalità simulata
```

## Documentazione

In `docs/` ci sono quattro manuali utente completi, 64-69 pagine ciascuno:

- `docs/Forgia-Manuale-IT.pdf` — italiano
- `docs/Forgia-Manual-EN.pdf` — inglese
- `docs/Forgia-Manual-ES.pdf` — spagnolo
- `docs/Forgia-Manuel-FR.pdf` — francese

Coprono installazione su VPS, NAS e in locale, progetti e branch, build e log, backup e ripristino (compreso l'import da Odoo.sh), monitoraggio, sicurezza e il riferimento completo delle API.

## Licenza

Forgia è software libero, distribuito con la **GNU Affero General Public License v3.0 (solo versione 3)**
(AGPL-3.0-only), © 2026 Maurizio Girometti: il testo completo è nel file [`LICENSE`](LICENSE) e ogni file sorgente porta
l'intestazione `SPDX-License-Identifier`.

In pratica:

- puoi usare Forgia gratuitamente, per te o per i tuoi clienti, modificarla e ridistribuirla;
- se distribuisci una versione modificata, o la fai usare ad altri via rete (per esempio come
  servizio di hosting), devi offrire loro il codice sorgente con la stessa licenza;
- Forgia è fornita senza alcuna garanzia.

Odoo non fa parte di Forgia. **Odoo Community** è distribuito da Odoo S.A. con licenza LGPLv3 e
Forgia lo fa girare soltanto in container separati, con le immagini ufficiali. **Odoo Enterprise**
è software proprietario di Odoo S.A.: i suoi moduli non sono inclusi in questo repository e non
vengono distribuiti con Forgia. Forgia li scarica solo sul tuo server, con il tuo token GitHub, e
per usarli serve un abbonamento Odoo Enterprise valido.
