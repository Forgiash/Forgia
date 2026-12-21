#!/bin/sh
# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
# Installa Forgia su una VPS Linux con IP pubblico (es. Aruba Cloud, Ubuntu 24.04 + Docker).
#
# Uso:  sh install-vps.sh tua@email.it [--dominio=odoo.tuodominio.it] [--porta=8443] [--db=adminer|pgadmin]
#                         [--porta-http=80] [--porta-https=443] [--certificato=auto|le|self]
#
#  senza --porta  usa le porte 80/443 con certificati Let's Encrypt validi;
#                 se 80/443 sono occupate da apache/nginx o da un container, li ferma.
#  con --porta=N  lascia stare 80/443 e pubblica tutto su https://...:N
#                 con un certificato self-signed (il browser chiede conferma la prima volta).
#  --porta-http=N --porta-https=M  porte scelte da te (default 80 e 443), ricordate per le installazioni
#                 successive. Let's Encrypt chiama sempre la porta 80 pubblica: con --certificato=auto
#                 (default) il certificato e' Let's Encrypt se la porta HTTP e' 80, altrimenti quello privato.
#                 --certificato=le con una porta HTTP diversa da 80 vale solo se la porta 80 pubblica e'
#                 inoltrata a quella (router, firewall o un altro proxy). --porta-http=no: nessuna porta HTTP.
#                 --porte-auto torna alla scelta automatica di prima; --porta=N anche, con una sola porta.
#  senza --dominio usa <ip-con-trattini>.sslip.io (nessun DNS da configurare).
#  --db=adminer|pgadmin  strumento per il database su https://console.../db/ (senza: quello di prima,
#                 la prima volta Adminer). La password per entrarci arriva nella variabile
#                 FORGIA_NEW_DB_PASSWORD (vuota: resta quella di prima, la prima volta ne genera una).
#  --porta-ssh=N|no  porta dell'SSH per i collaboratori (default 2222, o la prima libera dopo; ricordata
#                 per le installazioni successive). no: SSH per i collaboratori spento.
set -e
cd "$(dirname "$0")"
say()  { printf '\n\033[1m%s\033[0m\n' "$1"; }
fail() { printf '\n\033[31mERRORE: %s\033[0m\n' "$1"; exit 1; }

EMAIL=""; DOMAIN_ARG=""; PORT=""; DBTOOL=""; RESETP=""; HTTPP=""; HTTPSP=""; CERTM=""; SSHP=""
for a in "$@"; do
  case "$a" in
    --porta-http=*)  HTTPP="${a#--porta-http=}" ;;
    --porta-https=*) HTTPSP="${a#--porta-https=}" ;;
    --certificato=*) CERTM="${a#--certificato=}" ;;
    --porta-ssh=*) SSHP="${a#--porta-ssh=}" ;;
    --porta=*)   PORT="${a#--porta=}" ;;
    --porte-auto) PORT="auto"; RESETP=1 ;;
    --db=*)      DBTOOL="${a#--db=}" ;;
    --dominio=*) DOMAIN_ARG="${a#--dominio=}" ;;
    -*)          fail "opzione sconosciuta: $a" ;;
    *)           EMAIL="$a" ;;
  esac
done
case "$DBTOOL" in ""|adminer|pgadmin) ;; *) fail "--db vuole adminer oppure pgadmin" ;; esac
case "$CERTM" in ""|auto|le|self) ;; *) fail "--certificato vuole auto, le oppure self" ;; esac
isport() { echo "$1" | grep -Eq '^[0-9]{1,5}$' && [ "$1" -ge 1 ] && [ "$1" -le 65535 ]; }
[ -z "$HTTPP" ] || [ "$HTTPP" = no ] || isport "$HTTPP" || fail "--porta-http vuole un numero da 1 a 65535 oppure no"
[ -z "$HTTPSP" ] || isport "$HTTPSP" || fail "--porta-https vuole un numero da 1 a 65535"
[ -z "$SSHP" ] || [ "$SSHP" = no ] || isport "$SSHP" || fail "--porta-ssh vuole un numero da 1 a 65535 oppure no"
if [ -n "$HTTPP$HTTPSP$CERTM" ] && { [ -n "$RESETP" ] || { [ -n "$PORT" ] && [ "$PORT" != auto ]; }; }; then
  fail "--porta=N e --porte-auto non si usano insieme a --porta-http, --porta-https o --certificato"
fi
NEWPW="${FORGIA_NEW_DB_PASSWORD:-}"; unset FORGIA_NEW_DB_PASSWORD
# stesse regole dell'installatore per Windows: niente caratteri che .env, Docker o pgpass leggerebbero male
if [ -n "$NEWPW" ] && ! printf '%s' "$NEWPW" | grep -Eq '^[A-Za-z0-9._+!?@*%,=~^-]{8,64}$'; then
  fail "la password del database vuole 8-64 caratteri tra lettere, cifre e . _ - + ! ? @ * % , = ~ ^"
fi
[ "$(id -u)" = "0" ] || fail "serve root: lancia  sudo sh install-vps.sh tua@email.it"

free() { ! ss -tlnH "sport = :$1" | grep -q .; }
envget() { sed -n "s/^$1=//p" .env 2>/dev/null | tail -1; }
# Porte scelte da te: dalla riga di comando o ricordate da un'installazione precedente. --porta=N le dimentica.
CUSTOM=""
if [ -n "$HTTPP$HTTPSP$CERTM" ] || { [ "$PORT" = auto ] && [ -z "$RESETP" ] && [ "$(envget FORGIA_PORTS_CUSTOM)" = 1 ]; }; then
  CUSTOM=1
  [ -n "$HTTPP" ]  || HTTPP=$(envget FORGIA_HTTP_PORT_CHOICE);  [ -n "$HTTPP" ]  || HTTPP=80
  [ -n "$HTTPSP" ] || HTTPSP=$(envget FORGIA_HTTPS_PORT);       [ -n "$HTTPSP" ] || HTTPSP=443
  [ -n "$CERTM" ]  || CERTM=$(envget FORGIA_CERT_MODE);         [ -n "$CERTM" ]  || CERTM=auto
  [ "$HTTPP" != "$HTTPSP" ] || fail "la porta HTTP e quella HTTPS devono essere diverse"
  RESOLVER=$CERTM
  if [ "$RESOLVER" = auto ]; then [ "$HTTPP" = 80 ] && RESOLVER=le || RESOLVER=self; fi
  [ "$RESOLVER" = le ] && [ "$HTTPP" = no ] && fail "Let's Encrypt ha bisogno di una porta HTTP: togli --porta-http=no oppure usa --certificato=self"
  PORT=""
fi
if [ "$PORT" = "auto" ] && { free 80 && free 443 || docker ps --format '{{.Names}}' | grep -q 'traefik'; } \
   && ! grep -q '^FORGIA_PUBLIC_PORT=[0-9]' .env 2>/dev/null; then
  PORT=""   # 80/443 libere: certificati Let's Encrypt validi
fi
if [ "$PORT" = "auto" ]; then
  OLD=$(sed -n 's/^FORGIA_PUBLIC_PORT=//p' .env 2>/dev/null || true)
  if [ -n "$OLD" ] && docker ps --format '{{.Names}}' | grep -q '^forgia-api$'; then PORT="$OLD"
  else
    for c in 8443 8444 8445 8843 9445 10443 18443 28443; do
      if ! ss -tlnH "sport = :$c" | grep -q .; then PORT=$c; break; fi
    done
    [ "$PORT" != "auto" ] || fail "non trovo una porta libera: indicane una con --porta="
  fi
fi
if [ -n "$CUSTOM" ]; then
  if [ "$RESOLVER" = le ]; then COMPOSE="docker-compose.yml"; else COMPOSE="docker-compose.vps-porta.yml"; fi
  if [ "$HTTPSP" = 443 ]; then SUFFIX=""; PUBPORT=""; else SUFFIX=":$HTTPSP"; PUBPORT="$HTTPSP"; fi
  # con il certificato privato Traefik ascolta solo in HTTPS
  [ "$RESOLVER" = le ] && HTTPEFF="$HTTPP" || HTTPEFF=""
  LISTEN="$HTTPSP"; [ -n "$HTTPEFF" ] && LISTEN="$HTTPEFF $HTTPSP"
elif [ -n "$PORT" ]; then
  COMPOSE="docker-compose.vps-porta.yml"; RESOLVER="self"; SUFFIX=":$PORT"; PUBPORT="$PORT"
  HTTPSP="$PORT"; HTTPEFF=""; LISTEN="$PORT"
else
  COMPOSE="docker-compose.yml"; RESOLVER="le"; SUFFIX=""; PUBPORT=""
  HTTPSP=443; HTTPEFF=80; LISTEN="80 443"
fi

say "1/5 Controllo del sistema"
if ! command -v docker >/dev/null; then
  echo "Docker non c'e': lo installo"
  curl -fsSL https://get.docker.com | sh
fi
docker compose version >/dev/null 2>&1 || fail "manca il plugin docker compose (apt install docker-compose-plugin)"
MEM=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
echo "RAM: ${MEM} MB"

IP=$(curl -fs4 https://api.ipify.org || true)
[ -n "$IP" ] || IP=$(ip -4 route get 1.1.1.1 | sed -n 's/.* src \([0-9.]*\).*/\1/p')
DOMAIN="${DOMAIN_ARG:-$(echo "$IP" | tr . -).sslip.io}"
echo "IP pubblico: $IP   Dominio: $DOMAIN   Porta: ${PUBPORT:-443}"
[ "$RESOLVER" = le ] && CERTNAME="Let's Encrypt" || CERTNAME="autorita' privata di Forgia"
echo "Porte: HTTP ${HTTPEFF:-nessuna}, HTTPS $HTTPSP, certificato $CERTNAME$([ -n "$CUSTOM" ] && echo ' (scelte da te)')"
if [ "$RESOLVER" = le ] && [ "$HTTPEFF" != 80 ]; then
  echo "ATTENZIONE: Let's Encrypt chiama sempre la porta 80 pubblica. I certificati arrivano solo se la"
  echo "porta 80 del tuo IP pubblico e' inoltrata alla porta $HTTPEFF di questo server."
fi
if [ -n "$CUSTOM" ] && [ "$RESOLVER" = self ] && [ -n "$HTTPP" ] && [ "$HTTPP" != no ]; then
  echo "Con il certificato privato Forgia usa solo la porta HTTPS: la porta HTTP $HTTPP resta libera."
fi
OTHERS=$(docker ps --format '{{.Names}}|{{.Image}}|{{.Ports}}' | grep -v '^forgia-' || true)
if [ -n "$OTHERS" ]; then
  echo "Container gia' presenti sulla VPS (non vengono toccati):"
  echo "$OTHERS" | while IFS='|' read -r n i p; do echo "  - $n ($i) $p"; done
fi

forgia_running() { docker ps --format '{{.Names}}' | grep -q '^forgia-'; }

ours() { docker ps --filter "publish=$1" --format '{{.Names}}' | grep -q 'traefik'; }
if [ -n "$CUSTOM" ]; then
  for P in $LISTEN; do
    LINE=$(ss -tlnpH "sport = :$P" 2>/dev/null | head -1)
    [ -n "$LINE" ] || continue
    ours "$P" && continue
    PROC=$(echo "$LINE" | sed -n 's/.*users:(("\([^"]*\)".*/\1/p')
    fail "la porta $P e' usata da '${PROC:-un altro programma}'. Liberala o scegline un'altra con --porta-http= / --porta-https="
  done
elif [ -n "$PORT" ]; then
  if ss -tlnH "sport = :$PORT" | grep -q . && ! forgia_running; then
    fail "anche la porta $PORT e' occupata: $(ss -tlnpH "sport = :$PORT" | head -1). Scegline un'altra con --porta="
  fi
else
  for P in 80 443; do
    LINE=$(ss -tlnpH "sport = :$P" 2>/dev/null | head -1)
    [ -n "$LINE" ] || continue
    forgia_running && continue
    PROC=$(echo "$LINE" | sed -n 's/.*users:(("\([^"]*\)".*/\1/p')
    case "$PROC" in
      apache2|nginx|lighttpd|httpd|caddy)
        echo "Porta $P occupata da $PROC: lo fermo e lo disattivo"
        systemctl stop "$PROC" 2>/dev/null || true
        systemctl disable "$PROC" 2>/dev/null || true ;;
      docker-proxy)
        for C in $(docker ps --filter "publish=$P" --format '{{.Names}}'); do
          echo "Porta $P occupata dal container $C: lo fermo (per riavviarlo: docker start $C)"
          docker update --restart=no "$C" >/dev/null 2>&1 || true
          docker stop "$C" >/dev/null
        done ;;
      *) fail "la porta $P e' usata da '$PROC'. Fermalo, oppure usa un'altra porta con --porta=8443" ;;
    esac
  done
  sleep 2
  for P in 80 443; do
    if ss -tlnH "sport = :$P" | grep -q . && ! forgia_running; then
      fail "la porta $P e' ancora occupata: $(ss -tlnpH "sport = :$P" | head -1)"
    fi
  done
fi

# SSH per i collaboratori (app/sshgate.py): una porta in piu', di solito 2222. --porta-ssh=no lo spegne
# (la porta resta solo su 127.0.0.1). La scelta si ricorda per le installazioni successive.
[ -n "$SSHP" ] || SSHP=$(envget FORGIA_SSH_CHOICE)
sshours() { docker ps --filter "publish=$1" --format '{{.Names}}' | grep -q '^forgia-api$'; }
SSHPUB=""; isport "$SSHP" && SSHPUB=$SSHP
[ -n "$SSHPUB" ] || SSHPUB=$(envget FORGIA_SSH_PORT)
if [ -n "$SSHPUB" ] && { free "$SSHPUB" || sshours "$SSHPUB"; }; then :
elif isport "$SSHP"; then fail "la porta SSH $SSHP e' usata da un altro programma: scegline un'altra con --porta-ssh="
else
  SSHPUB=2222
  while ! free "$SSHPUB" && ! sshours "$SSHPUB"; do
    SSHPUB=$((SSHPUB + 1)); [ "$SSHPUB" -le 2299 ] || fail "nessuna porta libera tra 2222 e 2299 per l'SSH: indicala con --porta-ssh="
  done
fi
if [ "$SSHP" = no ]; then SSHBIND=127.0.0.1; SSHLISTEN=0
else SSHBIND=0.0.0.0; SSHLISTEN=2222; LISTEN="$LISTEN $SSHPUB"; fi

say "2/5 Cartelle e configurazione"
mkdir -p /srv/forgia/backups /srv/forgia/src
chmod 777 /srv/forgia/backups
rnd() { od -An -tx1 -N24 /dev/urandom | tr -d ' \n'; }
setenv() {  # setenv KEY VALUE: aggiorna o aggiunge una riga in .env
  if grep -q "^$1=" .env 2>/dev/null; then sed -i "s|^$1=.*|$1=$2|" .env; else echo "$1=$2" >> .env; fi
}
if [ ! -f .env ]; then
  WORKERS=2; [ "$MEM" -lt 3500 ] && WORKERS=0
  { echo "FORGIA_API_TOKEN=$(rnd)"; echo "FORGIA_PG_PASSWORD=$(rnd)"
    echo "FORGIA_DATA_DIR=/srv/forgia"; echo "FORGIA_DATABASE_URL=sqlite:////srv/forgia/forgia.db"
    echo "FORGIA_PROD_WORKERS=$WORKERS"; } > .env
  echo "Creato .env"
fi
setenv FORGIA_BASE_DOMAIN "$DOMAIN"
setenv FORGIA_CERT_RESOLVER "$RESOLVER"
setenv FORGIA_PUBLIC_PORT "$PUBPORT"
setenv FORGIA_HTTP_PORT "$HTTPEFF"      # letto da docker-compose.yml e dalla console (avvisi su Let's Encrypt)
setenv FORGIA_HTTPS_PORT "$HTTPSP"
if [ -n "$CUSTOM" ]; then
  setenv FORGIA_PORTS_CUSTOM 1; setenv FORGIA_HTTP_PORT_CHOICE "$HTTPP"; setenv FORGIA_CERT_MODE "$CERTM"
else
  setenv FORGIA_PORTS_CUSTOM 0
fi
setenv ACME_EMAIL "$EMAIL"
setenv FORGIA_SSH_PORT "$SSHPUB"; setenv FORGIA_SSH_BIND "$SSHBIND"; setenv FORGIA_SSH_LISTEN "$SSHLISTEN"
setenv FORGIA_SSH_CHOICE "$SSHP"
if [ "$SSHLISTEN" = 0 ]; then echo "SSH per i collaboratori: spento"; else echo "SSH per i collaboratori: porta $SSHPUB"; fi
# strumento per il database e la sua password: si ricordano tra un'installazione e l'altra
[ -n "$DBTOOL" ] || DBTOOL=$(sed -n 's/^FORGIA_DB_TOOL=//p' .env)
case "$DBTOOL" in adminer|pgadmin) ;; *) DBTOOL=adminer ;; esac
setenv FORGIA_DB_TOOL "$DBTOOL"
setenv COMPOSE_PROFILES "$DBTOOL"
if [ -n "$NEWPW" ]; then setenv FORGIA_DB_PASSWORD "$NEWPW"; echo "Password del database: quella scelta ora"
elif grep -q '^FORGIA_DB_PASSWORD=.' .env; then echo "Password del database: invariata"
else setenv FORGIA_DB_PASSWORD "$(rnd | cut -c1-20)"; echo "Password del database: generata (la console la copia quando apri il database)"
fi
DBPW=$(sed -n 's/^FORGIA_DB_PASSWORD=//p' .env)
DBUSER=$(sed -n 's/^FORGIA_DB_USER=//p' .env); DBUSER=${DBUSER:-forgia}
# pgAdmin legge la password da qui (formato pgpass); deve poterlo leggere solo il suo utente (uid 5050)
mkdir -p /srv/forgia/pgadmin
printf 'forgia-postgres:5432:*:%s:%s\n' "$DBUSER" "$DBPW" > /srv/forgia/pgadmin/pgpass
chown 5050:5050 /srv/forgia/pgadmin/pgpass; chmod 600 /srv/forgia/pgadmin/pgpass
# rete interna Docker che non si sovrapponga a nessuna rete gia' presente sul server
if ! grep -q '^FORGIA_SUBNET=' .env; then
  SUBNET=$(python3 - <<'PY'
import ipaddress, subprocess
def run(*a):
    try: return subprocess.run(a, capture_output=True, text=True).stdout
    except OSError: return ""
used = []
for line in run("ip", "-4", "route").splitlines():
    dst = line.split()[0]
    if dst != "default":
        try: used.append(ipaddress.ip_network(dst, strict=False))
        except ValueError: pass
for line in run("ip", "-4", "-o", "addr").splitlines():
    used.append(ipaddress.ip_network(line.split()[3], strict=False))
for c in ["172.30.240.0/24", "10.213.240.0/24", "192.168.240.0/24", "172.31.240.0/24"]:
    n = ipaddress.ip_network(c)
    if not any(n.overlaps(u) for u in used):
        print(c); break
PY
)
  [ -n "$SUBNET" ] || fail "non trovo una rete interna libera per Docker"
  setenv FORGIA_SUBNET "$SUBNET"
fi
echo "Rete interna Docker: $(sed -n 's/^FORGIA_SUBNET=//p' .env)"
chmod 600 .env

if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  for P in $LISTEN; do ufw allow "$P/tcp" >/dev/null; done; echo "Firewall ufw: porte aperte"
fi

mkdir -p /srv/forgia/tls/traefik
say "3/5 Costruzione e avvio dei container (qualche minuto la prima volta)"
docker compose -f "$COMPOSE" --profile "$DBTOOL" up -d --build --remove-orphans
# l'altro strumento per il database, se c'era da un'installazione precedente, si ferma e libera la RAM
for T in adminer pgadmin; do
  [ "$T" = "$DBTOOL" ] || docker rm -f "forgia-$T" >/dev/null 2>&1 || true
done

# utente Postgres dello strumento per il database: entra con la password scelta e lavora come l'utente
# di Odoo (stessi permessi, e i database creati da li' appartengono a Odoo). La password interna di Odoo
# (FORGIA_PG_PASSWORD) non cambia: le istanze Odoo gia' avviate continuano a funzionare.
i=0
until docker exec forgia-postgres pg_isready -U odoo -q 2>/dev/null; do
  i=$((i+1)); [ $i -lt 40 ] || fail "Postgres non risponde"; sleep 3
done
docker exec -i forgia-postgres psql -X -q -U odoo -d postgres -v ON_ERROR_STOP=1 -v u="$DBUSER" -v pw="$DBPW" >/dev/null <<'SQL' \
  || fail "non riesco a creare l'utente del database"
SET client_min_messages = warning;
SELECT NOT EXISTS (SELECT FROM pg_roles WHERE rolname = :'u') AS nuovo \gset
\if :nuovo
CREATE ROLE :"u" LOGIN;
\endif
ALTER ROLE :"u" WITH LOGIN PASSWORD :'pw';
GRANT odoo TO :"u";
ALTER ROLE :"u" SET role = 'odoo';
SQL

say "4/5 Attendo che la console risponda"
URL="https://console.$DOMAIN$SUFFIX"
LPORT=$HTTPSP
# controllo dall'interno: su molti cloud la VPS non raggiunge il proprio IP pubblico
i=0
until curl -fsk --resolve "console.$DOMAIN:$LPORT:127.0.0.1" "https://console.$DOMAIN:$LPORT/api/health" >/dev/null 2>&1; do
  i=$((i+1))
  if [ $i -ge 60 ]; then
    echo "--- ultimi log di traefik e api ---"; docker compose -f "$COMPOSE" logs --tail 15 traefik api 2>&1 | tail -30
    fail "la console non risponde (i log qui sopra dicono perche')"
  fi
  sleep 3
done
echo "Console attiva"
[ "$RESOLVER" = le ] && echo "Il certificato HTTPS viene ottenuto alla prima visita: se il browser lo segnala, riprova dopo un minuto."

say "5/5 Spazio su disco"
df -h / | tail -1
TOKEN=$(sed -n 's/^FORGIA_API_TOKEN=//p' .env)
say "Forgia e' pronta"
echo "Console:        $URL"
echo "Token:          $TOKEN"
echo "Istanze Odoo:   https://<nome-progetto>.$DOMAIN$SUFFIX"
echo "Webhook GitHub: $URL/api/webhooks/github"
[ "$DBTOOL" = pgadmin ] && DBNAME=pgAdmin || DBNAME=Adminer
echo "Database:       $URL/db/  ($DBNAME, utente $DBUSER: Sistema > Apri database nella console)"
if [ "$RESOLVER" = self ]; then
  echo
  echo "Il certificato e' firmato dall'autorita' privata di Forgia: per togliere l'avviso del browser"
  echo "installala sul PC con fidati-forgia.cmd (o da Sistema > Certificato nella console)."
  echo "Su GitHub, nel webhook, scegli 'Disable SSL verification'."
fi
