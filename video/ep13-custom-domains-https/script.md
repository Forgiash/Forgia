# Forgia Tutorial — Episode 13: Custom domains and HTTPS

- **Video**: `ep13-custom-domains-https.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:58, ~4,4 MB
- **Subtitles** (14 cues each, `tools/make_srt_ep13.py`): `ep13-custom-domains-https.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep13` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (local Forgia console on `127.0.0.1:8000`, simulated runtime, project `acme-erp` on Odoo 19.0 with `main`, `staging/invoicing`, `feature/invoicing`; `FORGIA_CERT_RESOLVER=le` and HTTP port 80 as on a public VPS, with simulated DNS answers for the demo domains `www.acme-erp.test`, `shop.acme-erp.test`, `erp.acme-erp.test`)
- **Source**: `tools/make_vo_ep13.py`, `tools/demo_ep13_server.py`, `tools/reset_ep13.py`, `tools/ep13_terminal.html`, `tools/recorder/record_ep13.mjs`, `tools/assemble_ep13.py`, `tools/make_srt_ep13.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Your domain, HTTPS included." + mock HTTPS card (DNS · CNAME / A record → points here; Certificate · Let's Encrypt → auto; HTTP :80 → 301 → https; HTTPS :443 → 200 OK) | In this episode: custom domains and HTTPS, on Forgia. We'll add a domain to a branch, configure its DNS records, get a Let's Encrypt certificate and check the HTTPS redirect and the most common problems. |
| 2 | 0:14 | Branch tab: Custom domains | Console on `acme-erp` / `main` (Production) → **Branch** tab → **Custom domains** box: "The branch also answers on these addresses, besides its Forgia one. One per line, without https:// and without a path, for example www.mycompany.com." Type `www.acme-erp.test`, `shop.acme-erp.test`, `erp.acme-erp.test` (one per line) | In the Branch tab of production, the Custom domains box makes the instance answer on your own addresses: one per line, without https or a path. |
| 3 | 0:23 | DNS records to create | Under the box: "In each domain's DNS create a CNAME record to `acme-erp.forgia.localhost` or an A record to `203.0.113.10`." Cursor on the CNAME target and on the server IP | In your DNS provider create a CNAME record to the branch address, or an A record to the server's IP; the bare domain usually needs the A record. |
| 4 | 0:32 | Save and Check DNS | **Save domains** → toast "Domains saved" → **Check DNS**: instruction line (CNAME/A), then the results: green dot `www.acme-erp.test` → **points here**; red dot `shop.acme-erp.test` → **points to another server (198.51.100.77)**; yellow dot `erp.acme-erp.test` → **not in the DNS yet**; note "Each domain's HTTPS certificate comes from Let's Encrypt by itself, a few minutes after the domain points here." | Press Save domains, then Check DNS: here www points here, shop points to another server, and erp is not in the DNS yet. |
| 5 | 0:42 | Troubleshooting the records | Same results: cursor on `shop.acme-erp.test points to another server (198.51.100.77)` (wrong A/CNAME), then on `erp.acme-erp.test not in the DNS yet` (wait for propagation), then on the textarea | Fix the records at your DNS provider: a domain pointing to another server has the wrong A or CNAME record; one not in the DNS yet needs time, from a few minutes to a few hours. |
| 6 | 0:52 | Leave only the correct domain | Edit the textarea to `www.acme-erp.test` only → **Save domains** (toast "Domains saved") → **Check DNS**: green dot `www.acme-erp.test` → **points here** and note "Each domain's HTTPS certificate comes from Let's Encrypt by itself, a few minutes after the domain points here." | Leave only the domain that points here, save again and check: now it is green, and the HTTPS certificate comes from Let's Encrypt by itself a few minutes later. |
| 7 | 1:01 | Port 80 for Let's Encrypt | Custom domains box with the green result and the Let's Encrypt note; cursor on the note and on Save domains / Check DNS | Remember that Let's Encrypt always calls port 80: if another program uses it, forward public port 80 to Forgia, or no certificate can be issued. |
| 8 | 1:11 | System → Certificate | Console **System → Certificate**: "This installation uses a public certificate (Let's Encrypt) or no HTTPS: nothing to install." | With Let's Encrypt there is nothing to install on your computers: certificates are issued and renewed automatically; the Certificate tab only matters with the private authority. |
| 9 | 1:22 | Verify HTTP → HTTPS | Terminal (`https — bash · curl · openssl`): `curl -I http://www.acme-erp.test` → `HTTP/1.1 301 Moved Permanently`, `Location: https://www.acme-erp.test/`, `Server: Traefik` | To verify HTTPS and the redirect, use curl: a request on HTTP answers 301 Moved Permanently to the HTTPS address. |
| 10 | 1:31 | Verify HTTPS and the certificate | `curl -I https://www.acme-erp.test` → `HTTP/2 200`, `content-type: text/html; charset=utf-8`, `server: odoo`; then `openssl s_client -connect www.acme-erp.test:443 -servername www.acme-erp.test … \| openssl x509 -noout -subject -issuer -dates` → `subject=CN = www.acme-erp.test`, `issuer=C = US, O = Let's Encrypt, CN = R12`, `notBefore=Dec 22 13:20:00 2026 GMT`, `notAfter=Mar 22 13:20:00 2027 GMT` | On HTTPS the page answers 200 OK, and the certificate is issued by Let's Encrypt for this domain. |
| 11 | 1:38 | Renewal and browser warnings | Terminal output held: issuer and validity dates | Traefik renews it before it expires; if the browser still shows a warning, check DNS and port 80 first. |
| 12 | 1:45 | Next episode | End card: Ep. 14 Forgia on a NAS / Docker Compose, forgiash.com/video.html, github.com/Forgiash/Forgia | In the next episode: Forgia on a NAS or with Docker Compose. |
| 13 | 1:50 | Links | End card (same) | Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: `tools/demo_ep13_server.py` runs the real simulated Forgia backend with the Let's Encrypt resolver and HTTP port 80, as on a public VPS. DNS resolution for the demo domains is simulated in the demo process: `acme-erp.forgia.localhost` and `www.acme-erp.test` resolve to the server IP `203.0.113.10`, `shop.acme-erp.test` to another server (`198.51.100.77`), `erp.acme-erp.test` does not exist; the Branch tab, the Custom domains form, Save, Check DNS (the real `GET /api/branches/{id}/domains/check` endpoint) and the Certificate tab are the real Forgia UI. The terminal in the last scene is a browser-rendered terminal (`tools/ep13_terminal.html`) showing the representative `curl -I` and `openssl s_client` output for the demo domain (Let's Encrypt certificate on a public VPS); it is an illustrative verification example, not a live HTTPS request from the local machine. `tools/reset_ep13.py` recreates `acme-erp` with `main`, `staging/invoicing`, `feature/invoicing`, clears custom domains and the audit log, creates the admin user `demo` (session token in `_work/ep13_session_token.txt`) and writes ids to `_work/ep13_demo.json`.

---

## YouTube metadata (English)

**Title**
```
Custom domains and HTTPS in Forgia: DNS records, Let's Encrypt certificate, HTTPS redirect and troubleshooting | Open source Odoo hosting
```

**Description**
```
In this thirteenth episode we connect a custom domain to a Forgia branch and get HTTPS with Let's Encrypt. In the Branch tab of production we add our domains in the Custom domains box (one per line, without https or path), read the records to create in our DNS provider (a CNAME to the branch address or an A record to the server IP; the bare domain usually needs the A record), press Save domains and then Check DNS. The Check DNS view shows each domain's state: points here (green), points to another server (red, the A or CNAME record is wrong) or not in the DNS yet (yellow, wait for propagation from a few minutes to a few hours). We leave only the domain that points here, save and check again: now it is green and Traefik requests a Let's Encrypt certificate for it a few minutes later. We recall the most common problems: wrong DNS record, missing propagation, and the fact that Let's Encrypt always calls port 80 (if another program uses it, forward public port 80 to Forgia). We look at System > Certificate (nothing to install with Let's Encrypt; it matters for the private authority) and verify the result with curl: HTTP answers 301 Moved Permanently to HTTPS, HTTPS answers 200 OK, and the certificate is issued by Let's Encrypt for the domain and renewed before it expires.

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server.

⏱ Chapters
00:00 Intro
00:14 Custom domains in the Branch tab
00:42 Fixing DNS and Let's Encrypt
01:11 The Certificate tab
01:22 Verify HTTPS and the redirect
01:45 Next steps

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
🎬 Episode 9 — JupyterLab editor and manual assistant: https://forgiash.com/en/videos.html#ep09
🎬 Episode 10 — Standby server and promote: https://forgiash.com/en/videos.html#ep10
🎬 Episode 11 — API and automation: https://forgiash.com/en/videos.html#ep11
🎬 Episode 12 — Forgia vs Odoo.sh: https://forgiash.com/en/videos.html#ep12

#Forgia #Odoo #OdooSh #selfhosted #opensource #Docker #domains #HTTPS #LetsEncrypt #DNS
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, Odoo Docker, custom domain, DNS CNAME, A record, HTTPS, Let's Encrypt, Traefik, certificate renewal, HTTPS redirect, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep13-custom-domains-https.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the Forgia console shown is the real application running locally in simulated mode with demo data; DNS answers for the demo domains (`acme-erp.test`, documentation domain, IPs `203.0.113.10` and `198.51.100.77`) are simulated by the demo server, and the terminal verification in the last scene is a representative example of `curl -I` and `openssl s_client` output for a Let's Encrypt certificate on a public VPS.
