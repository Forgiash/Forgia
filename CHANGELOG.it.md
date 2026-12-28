# Novità di Forgia

[English](CHANGELOG.md) · **Italiano** · [Español](CHANGELOG.es.md) · [Français](CHANGELOG.fr.md)

Numeri di versione: la terza cifra cambia per le correzioni, la seconda per le funzioni nuove, la prima per i cambiamenti che richiedono un intervento a chi aggiorna.

## 1.3.0 - 2026-12-28

**Richieste, errori e profiler**

### Novità

- **Richieste, errori e tempi di risposta**: la scheda Monitoraggio di ogni branch ha tre grafici nuovi accanto a CPU e memoria, dalle ultime 24 ore a un intervallo di date.
- **Errori veri**: Forgia conta anche quelli che l'utente vede in una finestra di Odoo, non solo le pagine con errore 500.
- **Profiler**: la nuova scheda Profiler di ogni branch registra per qualche minuto che cosa fa Odoo e mostra dove va il tempo, con un flame graph e le funzioni più pesanti: nel tuo codice, in quello di Odoo o in attesa del database. Funziona anche in produzione e senza riavviare l'istanza.

### Aggiornamento

I nuovi grafici si riempiono da soli dal momento dell'aggiornamento: non serve ricostruire le istanze né cambiare impostazioni.

## 1.2.0 - 2026-12-28

**Avvisi su siti, disco e certificati**

### Novità

- **Siti che non rispondono**: Forgia controlla ogni minuto i siti di produzione e, se vuoi, di staging. Dopo circa 3 minuti senza risposta ti scrive un'email con il motivo, e un'altra quando il sito torna.
- **Disco quasi pieno**: un'email quando lo spazio usato supera la soglia che scegli, 90% se non la cambi.
- **Certificati HTTPS**: un'email se un certificato scade entro 14 giorni o non viene rilasciato.
- **Problemi in corso**: in Sistema › Notifiche vedi quelli aperti adesso. Il manuale spiega anche come farti avvisare da fuori se si ferma l'intera VPS.

### Aggiornamento

Se le notifiche email sono già attive, i nuovi avvisi partono da soli per la produzione, il disco e i certificati. Si cambiano in Sistema › Notifiche.

## 1.1.3 - 2026-12-23

**Console più leggera e salvataggi affidabili**

### Correzioni

- **Memoria del server**: con la console aperta Forgia rileggeva di continuo i log completi di tutte le build e, con uno storico lungo, poteva esaurire la memoria del server. Ora legge solo l'ultima build di ogni branch.
- **Salvataggi**: se il database di Forgia è occupato, il salvataggio aspetta fino a 15 secondi invece di 5. Se non basta, la console spiega il motivo al posto di mostrare solo 500.
- **Database bloccato**: un salvataggio non riuscito non blocca più le richieste successive.

### Aggiornamento

Aggiornamento consigliato a tutti. Chi aggiorna non deve cambiare nessuna impostazione.

## 1.1.2 - 2026-12-22

**Prima versione numerata di Forgia**

### Novità

- **Numero di versione**: è accanto al logo nella barra in alto e nella pagina Sistema.
- **Finestra Novità**: un clic sul numero di versione mostra che cosa è cambiato, in italiano, inglese, spagnolo e francese.
- **Manuali 1.1.2**: i quattro manuali PDF riportano lo stesso numero di versione della console.

### Cosa comprende Forgia 1.1.2

- Produzione, staging e sviluppo per branch, con una build a ogni push su GitHub.
- Backup automatici, copie su più destinazioni SFTP/NAS o S3 e server di riserva.
- Import da Odoo.sh e migrazione guidata a una versione più recente di Odoo.
- Ruoli, verifica in due passaggi, SSH per i collaboratori e registro attività.
- Editor online, assistente del manuale e link pubblici per i clienti.

### Aggiornamento

Fino a oggi Forgia non aveva un numero di versione: l'API indicava sempre 0.1.0. Chi aggiorna non deve cambiare nessuna impostazione.
