nav: Passare da Odoo.sh al proprio server
title: Passare da Odoo.sh al proprio server: guida passo passo
description: Come spostare Odoo da Odoo.sh a un server tuo: scaricare il backup, importarlo con database e allegati, controllarlo e cosa resta da fare a mano prima del via.
keywords: migrare da Odoo.sh, lasciare Odoo.sh, Odoo.sh self-hosted, importare backup Odoo.sh, alternativa a Odoo.sh
h1: Passare da Odoo.sh al proprio server.
intro: Il codice è già tuo su GitHub e il backup si scarica da Odoo.sh. Ecco come portare tutto su un server tuo con Forgia, cosa fa il programma e cosa resta da fare a te.

## Si può fare?
Sì. Le [FAQ di Odoo.sh](https://www.odoo.sh/faq) dicono che puoi smettere quando vuoi, scaricare un dump del database e importarlo sul tuo server. Prima di partire controlla tre cose:
- **Le licenze.** Se usi moduli Enterprise l'abbonamento Odoo serve anche sul tuo server. Sulla [pagina dei prezzi](https://www.odoo.com/it_IT/pricing), il 23 dicembre 2026, l'installazione on-premise è indicata nel piano Personalizzato con pagamento annuale. Senza abbonamento puoi usare solo Community, e un database Enterprise non diventa Community con questa procedura.
- **La versione.** Il server deve avere la stessa versione di Odoo. Cambiare versione è un lavoro separato: prima sposta, poi aggiorna.
- **Il lavoro in più.** Server, aggiornamenti, sicurezza e reperibilità diventano compito tuo.

## 1. Prepara il server
Su una VPS nuova con Ubuntu 24.04 installa Forgia. Come disco libero conta almeno due volte e mezzo la dimensione dello zip, oltre allo spazio per i dati e per i backup.
{{code:forgia-vps}}
In console premi **Nuovo progetto**, scegli **lo stesso repository GitHub** e **la stessa versione** che usi su Odoo.sh, edizione Enterprise se la usi. Sottomoduli e `requirements.txt` funzionano come prima.

## 2. Scarica il backup da Odoo.sh
Apri la scheda **Backups** della produzione, scegli un backup e premi **Download**, con l'opzione per i test (For testing purposes). Ottieni uno zip con database e allegati.

## 3. Importa in un branch di prova
Crea un branch di sviluppo o staging, poi:
1. apri **Sistema → Importa da Odoo.sh** e scegli progetto e branch;
2. premi **Carica uno zip e importa…**. Se la connessione cade, il caricamento riprende da dove era arrivato;
3. segui la build: Forgia controlla lo zip, ripristina database e allegati, aggiorna i moduli e avvia Odoo.

> warn L'import sostituisce la destinazione | Database e file del branch scelto vengono rimpiazzati. Controlla due volte il branch prima di confermare.

## 4. Controlla la copia
- Entra con il tuo utente e apri clienti, ordini e fatture recenti.
- Apri qualche allegato e stampa un PDF.
- Prova le funzioni dei tuoi moduli e leggi il log della build.
- Confronta qualche totale con Odoo.sh, per esempio il fatturato del mese.

## 5. Il giorno del passaggio
> warn La copia importata è neutralizzata | Forgia spegne sempre email, azioni pianificate e pagamenti nel database importato, perché su Odoo.sh la produzione è ancora viva. Per usarla come produzione vera li devi riattivare tu.

1. Avvisa gli utenti e fermali su Odoo.sh: quello che scrivono dopo il backup non arriva sul server nuovo.
2. Fai un backup manuale su Odoo.sh, scaricalo e importalo nel branch di produzione di Forgia.
3. In Odoo riattiva a mano ciò che la neutralizzazione ha spento (tabella qui sotto).
4. Fai puntare il DNS al server nuovo e aggiungi il dominio al branch, in **Domini personalizzati**.
5. Attiva i [backup fuori dal server](page:guida-s3) e lancia subito il primo.
6. Tieni Odoo.sh attivo ancora per qualche settimana prima di disdire.

| Cosa si spegne | Cosa fare |
| Server email in uscita | Riscrivere utente e password ed eliminare quello finto della neutralizzazione |
| Server email in entrata | Riattivarli e provarli |
| Azioni pianificate | Riattivare solo quelle che erano attive su Odoo.sh |
| Pagamenti | Riportare i fornitori da disabilitati ad attivi |
| Corrieri | Riattivarli e rimetterli in ambiente di produzione |
| Sito web | Riscrivere il dominio e il robots.txt, che blocca i motori di ricerca |
| Webhook in uscita | Riscrivere gli indirizzi |
| Avviso di database neutralizzato | Togliere il parametro `database.is_neutralized` e disattivare le viste del banner |

L'elenco viene dagli script di neutralizzazione di Odoo 19. Altri moduli possono averne di propri: fai prima una prova completa e scrivi la tua lista. Se la tua azienda non può fermarsi, fatti aiutare da un partner Odoo.

## Cosa cambia dopo
Ritrovi produzione, staging, sviluppo e build a ogni push. In più scegli tu backup e numero di staging, senza canone di hosting per Forgia. In meno non hai un servizio gestito né un'assistenza che risponde per il server. Il [confronto completo](page:confronto) mette tutto in fila, e [quanto costa Odoo.sh](page:guida-costi) ti aiuta a fare i conti. L'import è descritto nel [manuale](man:7.8).
