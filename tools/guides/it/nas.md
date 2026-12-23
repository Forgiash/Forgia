nav: Odoo su NAS Synology
title: Odoo su NAS Synology: installazione con Container Manager
description: Come installare Odoo su un NAS Synology con Container Manager: modelli adatti, RAM, comandi via SSH, porte, DNS rebinding, backup e limiti da sapere.
keywords: Odoo NAS Synology, Odoo Container Manager, Odoo Docker Synology, Odoo in casa, Odoo DSM
h1: Odoo su un NAS Synology.
intro: Un NAS già acceso in ufficio può ospitare Odoo per prove, sviluppo o una piccola azienda in rete locale. Ecco quali modelli vanno bene, come si installa e dove sono i limiti.

## Il tuo NAS va bene?
- **Processore a 64 bit**, x86_64 oppure ARM. L'immagine ufficiale di Odoo 19 esiste per tutti e due.
- **Container Manager** disponibile nel Centro pacchetti di DSM. Se non lo trovi, il modello non lo supporta.
- **Almeno 4 GB di RAM**, meglio 8. Un'istanza piccola usa da 300 a 600 MB di RAM e 1 o 2 GB di disco; con 4 GB tieni attive due o tre istanze.
- Un utente DSM **amministratore**.

## Metodo 1: Forgia sul NAS
[Forgia](page:index) installa Odoo e PostgreSQL e ti dà una console web per progetti, ambienti di prova e backup. È gratuito e open source.
1. In DSM installa **Container Manager** dal Centro pacchetti. Controlla che esista la cartella condivisa `docker`.
2. Attiva SSH in **Pannello di controllo → Terminale e SNMP**.
3. Dal terminale del computer lancia i comandi qui sotto. L'ultimo chiede la password dell'utente DSM.
4. Apri `http://IP-DEL-NAS:8000` ed entra con il token stampato alla fine.
5. Premi **Nuovo progetto**, scegli nome e versione di Odoo, poi **Crea e avvia**.
{{code:nas-forgia}}
DSM tiene per sé le porte 80 e 443: per questo la console sta sulla 8000 e le istanze sulla 8080, con un indirizzo come `http://progetto.192-168-1-50.sslip.io:8080`. Finita l'installazione puoi spegnere di nuovo SSH.

## Metodo 2: una sola istanza con Container Manager
Se ti basta un Odoo da provare, in Container Manager apri **Progetto → Crea**, scegli una cartella dentro `docker` e incolla questo file, con la stessa password nei due punti:
{{code:nas-compose}}
Quando il progetto è avviato apri `http://IP-DEL-NAS:8069`, scegli una password principale lunga e crea il database. Qui aggiornamenti e backup restano da fare a mano.

## Problemi tipici del NAS
- **La console si apre, le istanze no.** Molti router bloccano i nomi pubblici che puntano a indirizzi privati (DNS rebinding). Aggiungi `sslip.io` alle eccezioni del router, oppure scrivi una riga per istanza nel file hosts del computer.
- **Non risponde niente dagli altri PC.** Se il firewall di DSM è attivo, apri le porte 8000 e 8080 per la rete locale.
- **Il push su GitHub non fa partire la build.** GitHub non può raggiungere un NAS dietro il router. Dopo il push premi **Ricostruisci** nella console.
- **È lento.** Sul NAS Odoo gira senza worker per risparmiare memoria. Cancella i branch di sviluppo che non usi, oppure aggiungi RAM.

> warn Non aprire il NAS su Internet | Questa installazione risponde in HTTP semplice ed è pensata per la rete locale. Se ti serve da fuori, entra con una VPN oppure usa [una VPS con HTTPS](page:guida-vps).

## Il RAID non è un backup
Il RAID protegge da un disco rotto, non da un furto, un ransomware o una cancellazione per errore. Manda le copie anche fuori dal NAS: Forgia lo fa verso [un bucket S3](page:guida-s3) o verso un secondo NAS via SFTP.

## NAS o VPS?
| Situazione | Scelta |
| Prove, corsi, sviluppo | NAS |
| Pochi utenti, tutti in ufficio | NAS, con copie esterne |
| Sito, e-commerce, accesso da fuori | VPS |
| Deploy automatico a ogni push | VPS |

I dettagli sono nel [capitolo del manuale sul NAS](man:2.4).
