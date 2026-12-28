# Sito Forgia

Sito vetrina statico di Forgia: sei pagine, disponibili in italiano, inglese, francese e spagnolo, senza dipendenze esterne né build a runtime. Le pagine generate si aprono direttamente dal disco (`index.html`) oppure si pubblicano su qualsiasi hosting statico.

## Struttura

```
forgia-site/
├── index.html, funzioni.html, confronto.html, installazione.html, video.html, licenza.html   Italiano (lingua predefinita)
├── en/    index.html, features.html, comparison.html, install.html, videos.html, license.html
├── fr/    index.html, fonctionnalites.html, comparaison.html, installation.html, videos.html, licence.html
├── es/    index.html, funciones.html, comparacion.html, instalacion.html, videos.html, licencia.html
├── sitemap.xml, robots.txt        Indicizzazione (tutte le versioni linguistiche + hreflang)
├── CNAME                          Dominio personalizzato GitHub Pages (forgiash.com)
├── assets/
│   ├── logo.svg                   Logo Forgia
│   ├── og-image.png               Immagine di anteprima social (1200×630)
│   ├── style.css                  Tutto lo stile (tema chiaro, accento arancio forgia)
│   ├── app.js                     Menu mobile, copia codice, tab, video e sottotitoli, reveal, redirect ?lang=
│   └── video/
│       ├── forgia-in-60-seconds.mp4       Trailer «Forgia in 60 secondi» (inglese, 1:00, 7,5 MB): home #video e scheda #trailer della pagina Video
│       ├── forgia-in-60-seconds-poster.jpg  Anteprima del player del trailer (1600×900)
│       ├── forgia-in-60-seconds.{it,en,fr,es}.vtt  Sottotitoli selezionabili del trailer (WebVTT)
│       ├── covers/trailer-{it,en,fr,es}.jpg  Copertina del trailer nelle quattro lingue (960×540)
│       ├── ep01-install-forgia.mp4        Tutorial Ep. 01 (inglese, 1:54, 4,0 MB)
│       ├── ep01-poster.jpg                Anteprima del player (1600×900)
│       ├── ep01-install-forgia.{it,en,fr,es}.vtt   Sottotitoli selezionabili (WebVTT)
│       ├── ep02-first-project.mp4         Tutorial Ep. 02 (inglese, 1:47, 4,1 MB)
│       ├── ep02-poster.jpg                Anteprima del player Ep. 02 (1600×900)
│       ├── ep02-first-project.{it,en,fr,es}.vtt    Sottotitoli selezionabili Ep. 02 (WebVTT)
│       ├── ep03-backups-restore.mp4       Tutorial Ep. 03 (inglese, 1:40, 4,3 MB)
│       ├── ep03-poster.jpg                Anteprima del player Ep. 03 (1600×900)
│       ├── ep03-backups-restore.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 03 (WebVTT)
│       ├── ep04-odoo-updates-migration.mp4  Tutorial Ep. 04 (inglese, 1:51, 6,9 MB)
│       ├── ep04-poster.jpg                Anteprima del player Ep. 04 (1600×900)
│       ├── ep04-odoo-updates-migration.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 04 (WebVTT)
│       ├── ep05-public-demo-link.mp4      Tutorial Ep. 05 (inglese, 1:10, 3,5 MB)
│       ├── ep05-poster.jpg                Anteprima del player Ep. 05 (1600×900)
│       ├── ep05-public-demo-link.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 05 (WebVTT)
│       ├── ep06-monitoring-diagnostics.mp4  Tutorial Ep. 06 (inglese, 1:18, 4,3 MB)
│       ├── ep06-poster.jpg                Anteprima del player Ep. 06 (1600×900)
│       ├── ep06-monitoring-diagnostics.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 06 (WebVTT)
│       ├── ep07-themes-roles-audit-log.mp4  Tutorial Ep. 07 (inglese, 1:12, 3,1 MB)
│       ├── ep07-poster.jpg                Anteprima del player Ep. 07 (1600×900)
│       ├── ep07-themes-roles-audit-log.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 07 (WebVTT)
│       ├── ep08-staging-branches-promotion.mp4  Tutorial Ep. 08 (inglese, 1:19, 4,0 MB)
│       ├── ep08-poster.jpg                Anteprima del player Ep. 08 (1600×900)
│       ├── ep08-staging-branches-promotion.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 08 (WebVTT)
│       ├── ep09-jupyterlab-manual-assistant.mp4  Tutorial Ep. 09 (inglese, 1:43, 4,6 MB)
│       ├── ep09-poster.jpg                Anteprima del player Ep. 09 (1600×900)
│       ├── ep09-jupyterlab-manual-assistant.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 09 (WebVTT)
│       ├── ep10-standby-server-promote.mp4  Tutorial Ep. 10 (inglese, 1:48, 4,8 MB)
│       ├── ep10-poster.jpg                Anteprima del player Ep. 10 (1600×900)
│       ├── ep10-standby-server-promote.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 10 (WebVTT)
│       ├── ep11-api-automation.mp4  Tutorial Ep. 11 (inglese, 1:41, 3,9 MB)
│       ├── ep11-poster.jpg                Anteprima del player Ep. 11 (1600×900)
│       ├── ep11-api-automation.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 11 (WebVTT)
│       ├── ep12-forgia-vs-odoosh.mp4  Tutorial Ep. 12 (inglese, 1:56, 14,1 MB)
│       ├── ep12-poster.jpg                Anteprima del player Ep. 12 (1600×900)
│       ├── ep12-forgia-vs-odoosh.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 12 (WebVTT)
│       ├── ep13-custom-domains-https.mp4  Tutorial Ep. 13 (inglese, 1:58, 4,4 MB)
│       ├── ep13-poster.jpg                Anteprima del player Ep. 13 (1600×900)
│       ├── ep13-custom-domains-https.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 13 (WebVTT)
│       ├── ep14-nas-docker-compose.mp4  Tutorial Ep. 14 (inglese, 2:09, 5,2 MB)
│       ├── ep14-poster.jpg                Anteprima del player Ep. 14 (1600×900)
│       ├── ep14-nas-docker-compose.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 14 (WebVTT)
│       ├── ep15-advanced-backups.mp4  Tutorial Ep. 15 (inglese, 1:54, 5,6 MB)
│       ├── ep15-poster.jpg                Anteprima del player Ep. 15 (1600×900)
│       ├── ep15-advanced-backups.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 15 (WebVTT)
│       ├── ep16-turn-on-the-ai-assistant.mp4  Tutorial Ep. 16 (inglese, 1:47, 5,6 MB)
│       ├── ep16-poster.jpg                Anteprima del player Ep. 16 (1600×900)
│       ├── ep16-turn-on-the-ai-assistant.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 16 (WebVTT)
│       ├── ep17-odoosh-to-forgia.mp4      Tutorial Ep. 17 (inglese, 2:30, 8,2 MB)
│       ├── ep17-poster.jpg                Anteprima del player Ep. 17 (1600×900)
│       ├── ep17-odoosh-to-forgia.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 17 (WebVTT)
│       ├── ep18-build-failed.mp4          Tutorial Ep. 18 (inglese, 1:51, 4,8 MB)
│       ├── ep18-poster.jpg                Anteprima del player Ep. 18 (1600×900)
│       ├── ep18-build-failed.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 18 (WebVTT)
│       ├── ep19-dev-builds.mp4            Tutorial Ep. 19 (inglese, 1:48, 9,0 MB)
│       ├── ep19-poster.jpg                Anteprima del player Ep. 19 (1600×900)
│       ├── ep19-dev-builds.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 19 (WebVTT)
│       ├── ep20-team.mp4                  Tutorial Ep. 20 (inglese, 2:06, 6,7 MB)
│       ├── ep20-poster.jpg                Anteprima del player Ep. 20 (1600×900)
│       ├── ep20-team.{it,en,fr,es}.vtt     Sottotitoli selezionabili Ep. 20 (WebVTT)
│       ├── ep21-safe-update.mp4           Tutorial Ep. 21 (inglese, 1:51, 4,4 MB)
│       ├── ep21-poster.jpg                Anteprima del player Ep. 21 (1600×900)
│       ├── ep22-find-slow-code.mp4        Tutorial Ep. 22 (inglese, 1:54, 5,9 MB)
│       ├── ep22-poster.jpg                Anteprima del player Ep. 22 (1600×900)
│       ├── ep22-find-slow-code.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 22 (WebVTT)
│       ├── covers/epNN-{it,en,fr,es}.jpg  Copertine delle schede della pagina Video, una per lingua (960×540)
│       └── ep21-safe-update.{it,en,fr,es}.vtt  Sottotitoli selezionabili Ep. 21 (WebVTT)
├── manuali/
│   ├── Forgia-Manuale-IT.pdf      Italiano, 67 pagine
│   ├── Forgia-Manual-EN.pdf       Inglese, 67 pagine
│   ├── Forgia-Manual-ES.pdf       Spagnolo, 70 pagine
│   └── Forgia-Manuel-FR.pdf       Francese, 72 pagine
├── src/                           Sorgenti italiani modificabili (con data-en="...")
└── tools/
    ├── build.py                   Genera tutte le pagine + sitemap.xml + robots.txt
    ├── videopage.py, videos/      Una pagina per video, con la trascrizione
    ├── guide.py, guides/          Guide passo passo: testi nelle quattro lingue e comandi
    ├── seo.py                     Titoli, descrizioni, parole chiave, dati strutturati
    ├── i18n/fr.json, es.json      Traduzioni francese e spagnolo (chiave = testo italiano)
    ├── covers.json                Testi delle copertine nelle quattro lingue
    ├── make_covers.py             Rigenera le copertine (richiede Pillow e Chrome o Edge)
    └── make_og.py                 Rigenera assets/og-image.png (richiede Pillow)
```

Le cartelle `en/`, `fr/`, `es/` e i file HTML in radice (compresi `video.html` e i `videos.html` localizzati) sono **generati** da `tools/build.py`: non modificarli a mano. Il menu in alto ha **Video** dopo Installazione e **Licenza** dopo Video (`/licenza.html`, `/en/license.html`, `/fr/licence.html`, `/es/licencia.html`), presente anche nel footer. La pagina Video ha un indice per tema, una scheda per il trailer («Forgia in 60 secondi», `#trailer`, prima scheda e prima voce dell'indice) e una per episodio (Ep. 01-22) con copertina in lingua, e un solo player in finestra (`#epPlayer`) con sottotitoli selezionabili, Precedente e Successivo; i link `video.html#epNN` e `video.html#trailer` aprono il player su quel video; il trailer è anche il video della home (`#video`: player `#trailerVideo` con `#trailerSubs`), mentre il player Ep. 01 resta in Installazione (`#video`) e nella pagina Video (`#ep01`). `assets/app.js` gestisce tutti i blocchi `.video-wrap` della pagina (un selettore di sottotitoli per ogni video, lingua predefinita = lingua del sito). La pagina Licenza descrive la GNU Affero General Public License v3.0 (AGPL-3.0-only) e riprende, nelle quattro lingue, il testo delle sezioni «License»/«Licenza» dei README di `c:\odoo\forgia\Forgia-repo` (`README.md`, `README.it.md`, `README.fr.md`, `README.es.md`); il link «Testo della licenza» punta a `LICENSE` su GitHub (`Forgiash/Forgia`, branch `main`).

## Aggiungere un episodio alla pagina Video

1. Copia in `assets/video/` il file `epNN-nome.mp4`, i quattro `epNN-nome.{it,en,fr,es}.vtt` e `epNN-poster.jpg` (usato nei dati per i motori di ricerca).
2. Aggiungi i testi della copertina in `tools/covers.json` e lancia `python tools/make_covers.py`.
3. In `src/video.html` aggiungi una voce nell'indice (`.ep-index`, nel tema giusto) e una scheda copiando l'ultimo `<article class="ep-card">`: player e sottotitoli si ricavano da `data-video`. Non serve un blocco video per episodio.
4. Nella scheda il titolo porta alla pagina del video (`href`) e `data-video` al file mp4. Aggiungi l'episodio a `tools/videos/pages.json` e la data vera di pubblicazione a `DATES` in `tools/videopage.py`, le traduzioni in `tools/i18n/fr.json` e `es.json` e i metadati `videoNN` in `tools/seo.py`, poi lancia `python tools/build.py`.

## Pagina Segnala

`segnala.html` (`/en/report.html`, `/fr/signaler.html`, `/es/informar.html`) raccoglie problemi e miglioramenti. Il modulo invia a Formspree (`REPORT_URL` in `tools/build.py`, oggi lo stesso modulo delle registrazioni: si distingue dall'oggetto dell'email); la logica è `setupReportForm` in `assets/app.js`. `?type=idea` sceglie "Un miglioramento" e `?v=1.1.3` compila la versione. I pulsanti GitHub aprono i modelli `bug_report.yml` e `improvement.yml` di `.github/ISSUE_TEMPLATE` nel ramo `main`.

## Modificare i contenuti

1. Modifica la pagina italiana in `src/*.html`.
   - Il testo italiano è il contenuto dell'elemento.
   - Aggiungi o aggiorna `data-en="..."` con la traduzione inglese.
   - Per attributi tradotti: `data-en-content`, `data-en-placeholder`, `data-en-aria-label`, `data-en-title`.
   - Il testo traducibile deve stare in un elemento *senza tag interni* (es. `<p data-en="...">...</p>`, `<li data-en="...">...</li>`).
2. Per francese e spagnolo aggiungi la stessa frase italiana come chiave in `tools/i18n/fr.json` e `tools/i18n/es.json`. Se manca una traduzione il build lo segnala e non scrive nulla di parziale.
3. Rigenera:

```sh
python tools/build.py
```

Il segnale di errore è l'elenco `MISSING fr/es translations`: copia la frase italiana in `src/`, aggiungila ai due JSON e rilancia.

### Elementi speciali nei sorgenti

- `<!--SEO-->`: viene sostituito con canonical, link `hreflang` (it, en, fr, es, x-default), meta keywords/robots, Open Graph, Twitter Card e dati strutturati JSON-LD.
- `<!--LANGSWITCH-->`: selettore lingua IT · EN · FR · ES nell'intestazione, con link alla stessa pagina nelle altre lingue.
- `<!--LANGLINKS-->`: link alle versioni linguistiche nel piè di pagina.
- `<!--MANUAL-->` in `src/manuale.html`: il corpo delle pagine del manuale (`tools/manual.py`), una pagina per capitolo nelle quattro lingue. Il testo sta in `tools/manual/{it,en,fr,es}.json`, copiato dai `content_*.py` dei manuali PDF. Dopo aver cambiato i manuali: `python tools/manual.py C:\odoo\Forgia\docs`, poi `python tools/build.py`. I numeri di sezione nel testo diventano link da soli.
- Pagine dei video (una per episodio, nelle quattro lingue): le genera `tools/videopage.py`. Titoli e testi vengono dalle schede di `src/video.html`, la trascrizione dai file `.vtt`; `tools/videos/pages.json` contiene nome del file, titolo per i motori di ricerca, sezioni del manuale, guida collegata e avviso facoltativo. Il build si ferma se manca un episodio.
- Guide (`guide.html` e una pagina per guida, nelle quattro lingue): le genera `tools/guide.py`, con la cornice di `src/manuale.html`. Il testo sta in `tools/guides/{it,en,fr,es}/*.md` e deve avere gli stessi blocchi in ogni lingua (altrimenti il build si ferma); comandi e file da copiare stanno una volta sola in `tools/guides/code/*.txt`. La sintassi è descritta all'inizio di `guide.py`. Quando ricontrolli i prezzi di Odoo.sh aggiorna `costi.md`, la data in `migra.md` e `UPDATED`/`UPDATED_TEXT` in `guide.py`.
- `data-manual="it|en|es|fr"` su un `<a>`: il link viene puntato al PDF di quella lingua (`href="manuali/..."` viene normalizzato); senza `data-manual`, un link generico a `manuali/Forgia-Manuale-IT.pdf` punta al manuale della lingua corrente.
- I valori di esempio nei comandi (`tua@email.it`, `IP-DELLA-VPS`, `odoo.tuodominio.it`, ...) si scrivono in italiano senza `data-en`: il build li sostituisce nelle altre lingue con la tabella `EXAMPLES` di `tools/build.py`.
- I link interni si scrivono con i nomi italiani (`index.html`, `funzioni.html`, `confronto.html`, `installazione.html`): il build li converte nello slug della lingua (`features.html`, `fonctionnalites.html`, `funciones.html`, ...).

## Registrazione e privacy

`src/registrati.html` (Registrati) e `src/privacy.html` (informativa privacy con modulo di cancellazione) mandano i moduli a Formspree con una sola richiesta JSON, solo quando il visitatore preme il pulsante e, per la registrazione, solo con il consenso spuntato (`assets/app.js`, `setupRegForms`). L'indirizzo del form è `REGISTER_URL` in `tools/build.py`, lo stesso di `FORGIA_REGISTER_URL` della console; il campo nascosto `_gotcha` ferma lo spam. I link alle due pagine sono nel piè di pagina di tutte le pagine.

## Anteprima in locale

Apri `index.html` con un doppio clic, oppure avvia un server statico:

```sh
python -m http.server 8099 --directory forgia-site
# poi apri http://localhost:8099/
```

## Pubblicazione

Sito online: <https://forgiash.com/> — sorgente nella branch `gh-pages` del repository **`Forgiash/Forgia`** (<https://github.com/Forgiash/Forgia>, remote `forgiash`, upstream della branch locale `gh-pages`), pubblicato con GitHub Pages con dominio personalizzato `forgiash.com`. Per aggiornare il sito: commit e `git push` (va su `forgiash`). L'eventuale URL `https://forgiash.github.io/Forgia/` reindirizza a `forgiash.com`.

DNS del dominio (gestito su Cloudflare): record `A` di `@` verso `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` con proxy **DNS only** (l'apex `https://forgiash.com` è servito da GitHub Pages con certificato GitHub/Let's Encrypt). Il record `CNAME` di `www` punta a `forgiash.github.io` con proxy Cloudflare **attivo** (nuvola arancione): Cloudflare termina TLS con il certificato Universal SSL (`forgiash.com`, `*.forgiash.com`), modalità SSL/TLS `Full`, e una regola **Single Redirect** (`http_request_dynamic_redirect`) reindirizza con 301 `www.forgiash.com` → `https://forgiash.com` preservando percorso e query string (sia per HTTP sia per HTTPS). In questo modo `https://www.forgiash.com` funziona senza dipendere dal certificato GitHub Pages per `www`.

La copia precedente in `Bardinish/forgia-site` resta come archivio, senza dominio personalizzato.

In alternativa carica l'intera cartella su Netlify, Cloudflare Pages, un bucket S3 o qualsiasi web server (Nginx, Apache, IIS): i link sono relativi e il sito non richiede riscritture di URL.

## URL e lingue

| Pagina | Italiano | English | Français | Español |
|---|---|---|---|---|
| Home | `/` | `/en/` | `/fr/` | `/es/` |
| Funzioni | `/funzioni.html` | `/en/features.html` | `/fr/fonctionnalites.html` | `/es/funciones.html` |
| Confronto | `/confronto.html` | `/en/comparison.html` | `/fr/comparaison.html` | `/es/comparacion.html` |
| Installazione | `/installazione.html` | `/en/install.html` | `/fr/installation.html` | `/es/instalacion.html` |
| Video | `/video.html` | `/en/videos.html` | `/fr/videos.html` | `/es/videos.html` |
| Manuale | `/manuale.html`, `/manuale-*.html` | `/en/manual.html`, `/en/manual-*.html` | `/fr/manuel.html`, `/fr/manuel-*.html` | `/es/manual.html`, `/es/manual-*.html` |
| Licenza | `/licenza.html` | `/en/license.html` | `/fr/licence.html` | `/es/licencia.html` |

- Ogni pagina dichiara `<html lang="...">`, `canonical`, `hreflang` verso le altre tre lingue e `x-default` (inglese, per chi parla altre lingue).
- Il selettore nell'intestazione è fatto di normali link: ogni lingua ha il suo indirizzo e funziona anche senza JavaScript.
- Solo la home `/` sceglie la lingua da sola (`HOME_LANG_SCRIPT` in `tools/build.py`): prima quella scelta dal menu (ricordata in `localStorage`, chiave `forgia-lang`), poi quella del browser, altrimenti inglese. Non sposta chi arriva da un motore di ricerca, da un link interno o su un'altra pagina, e lascia i motori di ricerca sulla home italiana. Per vedere la home italiana con un browser in un'altra lingua: premere IT.
- I vecchi link `?lang=en` (o `fr`, `es`) vengono reindirizzati da `assets/app.js` alla pagina localizzata corrispondente tramite i link `hreflang`.

## SEO

- `tools/seo.py` contiene per ogni lingua e pagina: `<title>`, meta description, meta keywords, Open Graph/Twitter, `og:locale`, e i dati strutturati JSON-LD (`WebSite`, `SoftwareApplication` sulla home, `WebPage` + `BreadcrumbList` nelle altre pagine, `FAQPage` generata dalle domande della home).
- `sitemap.xml` elenca le 24 pagine con le alternative `xhtml:link`; `robots.txt` punta alla sitemap.
- Dopo un aggiornamento: invia la sitemap in Google Search Console (<https://search.google.com/search-console>) per la proprietà `forgiash.com` e controlla la sezione "Pagine" / "Sitemap".

## Manutenzione dei contenuti

- I dati del confronto con Odoo.sh derivano dalla documentazione Odoo.sh 20.0 e dal README/manuale di Forgia (dicembre 2026). Se Odoo.sh cambia prezzi o funzioni, aggiorna la tabella in `src/confronto.html`.
- I manuali PDF in `manuali/` sono copie di `c:\odoo\forgia\docs\Forgia-Manuale-IT.pdf`, `Forgia-Manual-EN.pdf`, `Forgia-Manual-ES.pdf`, `Forgia-Manuel-FR.pdf`: se rigeneri i manuali, ricopia i quattro PDF qui e aggiorna i conteggi pagine nelle schede in `src/installazione.html` (65, 65, 68, 70).
- Se cambi logo o colori, modifica `assets/logo.svg` e le variabili in cima a `assets/style.css`; per l'immagine social rilancia `python tools/make_og.py`.
- Il trailer «Forgia in 60 secondi» (`forgia-in-60-seconds.*`, prodotto da `c:\odoo\forgia\video\tools\assemble_trailer.py` e `make_srt_trailer.py`) è il video della home (sezione `#video`: `#trailerVideo` con `#trailerSubs`, quattro `<track>` IT/EN/FR/ES, default = lingua del sito) e la prima scheda della pagina Video (`#trailer`, copertina `covers/trailer-{lingua}.jpg`, player condiviso `#epPlayer`); i dati strutturati `#trailer` sono generati da `tools/build.py` per home e pagina Video. La versione per LinkedIn con sottotitoli inglesi incisi (`forgia-in-60-seconds-linkedin.mp4`) resta in `c:\odoo\forgia\video\trailer-forgia-in-60-seconds\`.
- Il video tutorial Ep. 01 è incorporato in `src/installazione.html` (sezione `#video`) con `<video>` e quattro `<track>` (IT/EN/FR/ES); il selettore `#ep01Subs` sotto il player sceglie la lingua dei sottotitoli e `assets/app.js` attiva di default quella del sito. I file (MP4, poster, VTT) stanno in `assets/video/` e sono prodotti da `c:\odoo\forgia\video` (`tools/make_srt.py` genera SRT per YouTube e VTT per il sito). Il video è in inglese con audio inglese; i sottotitoli sono nelle quattro lingue.
- Il repository GitHub del progetto è <https://github.com/Forgiash/Forgia>: il link compare nella home (pulsante nell'hero, sezione «Open source · 100% gratuito», footer) e nel footer di tutte le pagine. L'indirizzo è anche in `GITHUB_URL` in `tools/build.py` (dati strutturati) e nei sorgenti `src/` per i pulsanti.
- Se aggiungi una sezione con un nuovo `id`, gli altri linguaggi la ereditano automaticamente (gli `id` restano in italiano in tutte le lingue).

## Accessibilità e prestazioni

- Skip link, focus visibile, attributi ARIA su menu e tab, FAQ in `<details>` native, rispetto di `prefers-reduced-motion`.
- Fallback senza JavaScript per le animazioni di ingresso (`<noscript>`), menu e tab restano utilizzabili; il cambio lingua funziona anche senza JavaScript.
- Nessuna libreria, nessun font remoto, nessuna richiesta di rete: le uniche risorse esterne sono i link ai PDF.
