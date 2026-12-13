#!/bin/sh
# Installa Forgia su una VPS Linux con IP pubblico (es. Aruba Cloud, Ubuntu 24.04 + Docker).
#
# Uso:  sh install-vps.sh tua@email.it [--dominio=odoo.tuodominio.it] [--porta=8443]
#
#  senza --porta  usa le porte 80/443 con certificati Let's Encrypt validi;
#                 se 80/443 sono occupate da apache/nginx o da un container, li ferma.
#  con --porta=N  lascia stare 80/443 e pubblica tutto su https://...:N
#                 con un certificato self-signed (il browser chiede conferma la prima volta).
#  senza --dominio usa <ip-con-trattini>.sslip.io (nessun DNS da configurare).
set -e
cd "$(dirname "$0")"
say()  { printf '\n\033[1m%s\033[0m\n' "$1"; }
fail() { printf '\n\033[31mERRORE: %s\033[0m\n' "$1"; exit 1; }

EMAIL=""; DOMAIN_ARG=""; PORT=""
for a in "$@"; do
  case "$a" in
    --porta=*)   PORT="${a#--porta=}" ;;
    --dominio=*) DOMAIN_ARG="${a#--dominio=}" ;;
    -*)          fail "opzione sconosciuta: $a" ;;
    *)           EMAIL="$a" ;;
  esac
done
[ "$(id -u)" = "0" ] || fail "serve root: lancia  sudo sh install-vps.sh tua@email.it"

free() { ! ss -tlnH "sport = :$1" | grep -q .; }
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
if [ -n "$PORT" ]; then
  COMPOSE="docker-compose.vps-porta.yml"; RESOLVER="self"; SUFFIX=":$PORT"
else
  COMPOSE="docker-compose.yml"; RESOLVER="le"; SUFFIX=""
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
echo "IP pubblico: $IP   Dominio: $DOMAIN   Porta: ${PORT:-80/443}"
OTHERS=$(docker ps --format '{{.Names}}|{{.Image}}|{{.Ports}}' | grep -v '^forgia-' || true)
if [ -n "$OTHERS" ]; then
  echo "Container gia' presenti sulla VPS (non vengono toccati):"
  echo "$OTHERS" | while IFS='|' read -r n i p; do echo "  - $n ($i) $p"; done
fi

forgia_running() { docker ps --format '{{.Names}}' | grep -q '^forgia-'; }

if [ -n "$PORT" ]; then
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
setenv FORGIA_PUBLIC_PORT "$PORT"
setenv ACME_EMAIL "$EMAIL"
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
  for P in ${PORT:-80 443}; do ufw allow "$P/tcp" >/dev/null; done; echo "Firewall ufw: porte aperte"
fi

mkdir -p /srv/forgia/tls/traefik
say "3/5 Costruzione e avvio dei container (qualche minuto la prima volta)"
docker compose -f "$COMPOSE" up -d --build --remove-orphans

say "4/5 Attendo che la console risponda"
URL="https://console.$DOMAIN$SUFFIX"
LPORT=${PORT:-443}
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
[ -z "$PORT" ] && echo "Il certificato HTTPS viene ottenuto alla prima visita: se il browser lo segnala, riprova dopo un minuto."

say "5/5 Spazio su disco"
df -h / | tail -1
TOKEN=$(sed -n 's/^FORGIA_API_TOKEN=//p' .env)
say "Forgia e' pronta"
echo "Console:        $URL"
echo "Token:          $TOKEN"
echo "Istanze Odoo:   https://<nome-progetto>.$DOMAIN$SUFFIX"
echo "Webhook GitHub: $URL/api/webhooks/github"
if [ -n "$PORT" ]; then
  echo
  echo "Il certificato e' firmato dall'autorita' privata di Forgia: per togliere l'avviso del browser"
  echo "installala sul PC con fidati-forgia.cmd (o da Sistema > Certificato nella console)."
  echo "Su GitHub, nel webhook, scegli 'Disable SSL verification'."
fi
