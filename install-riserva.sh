#!/bin/sh
# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
# Installa il SERVER DI RISERVA di Forgia su una seconda VPS (meglio in un altro datacenter).
#
# Uso:  sh install-riserva.sh --codice='https://console.<dominio>[:porta]#<segreto>' [--sovrascrivi]
#       sh install-riserva.sh                 (riserva gia' collegata: aggiorna solo il programma)
#
#  Il codice si crea nella console del server principale: Sistema > Server di riserva > Crea il codice.
#  La riserva tiene una replica in streaming di Postgres (pochi secondi di ritardo) e una copia dei file
#  (sorgenti, allegati delle istanze, backup) aggiornata ogni pochi minuti. Finche' non viene promossa
#  non avvia nessuna istanza: mostra solo lo stato e il pulsante Promuovi su https://<IP>[:porta]/.
#  ATTENZIONE: Postgres di questa VPS viene sostituito dalla copia del principale. Se qui c'e' gia' un
#  Forgia principale con i suoi dati, lo script si ferma (serve --sovrascrivi).
set -e
cd "$(dirname "$0")"
BACKEND=$(pwd)
DIR=/srv/forgia-riserva
say()  { printf '\n\033[1m%s\033[0m\n' "$1"; }
fail() { printf '\n\033[31mERRORE: %s\033[0m\n' "$1"; exit 1; }

CODE=""; FORCE=""
for a in "$@"; do
  case "$a" in
    --codice=*)    CODE="${a#--codice=}" ;;
    --sovrascrivi) FORCE=1 ;;
    *)             fail "opzione sconosciuta: $a" ;;
  esac
done
[ "$(id -u)" = "0" ] || fail "serve root"
setenv() {  # setenv KEY VALUE: aggiorna o aggiunge una riga in .env
  if grep -q "^$1=" .env 2>/dev/null; then sed -i "s|^$1=.*|$1=$2|" .env; else echo "$1=$2" >> .env; fi
}
compose_file() { if grep -q '^FORGIA_PUBLIC_PORT=[0-9]' .env; then echo docker-compose.vps-porta.yml; else echo docker-compose.yml; fi; }

# ---------- solo aggiornamento del programma (riserva gia' collegata) ----------
if [ -z "$CODE" ]; then
  [ -f "$DIR/riserva.conf" ] && [ -f .env ] || fail "manca il codice di collegamento: crealo nella console del principale (Sistema > Server di riserva)"
  grep -q '^FORGIA_ROLE=standby' .env || fail "questa VPS e' gia' stata promossa a principale: per aggiornarla usa installa-forgia"
  say "Aggiorno il programma della riserva"
  COMPOSE=$(compose_file)
  docker compose -f "$COMPOSE" -f docker-compose.riserva.yml up -d --build tunnel postgres traefik api
  sh riserva.sh installa-timer
  say "Riserva aggiornata"
  sh riserva.sh stato
  exit 0
fi

URL="${CODE%%#*}"
echo "$CODE" | grep -Eq '^https?://console\.[A-Za-z0-9.-]+(:[0-9]+)?#[A-Za-z0-9_-]{20,}$' \
  || fail "il codice non e' valido: copialo intero dalla console (Sistema > Server di riserva)"
HOST=$(echo "$URL" | sed -E 's#^https?://##; s#[:/].*$##')

say "1/7 Controllo del sistema"
if ! command -v docker >/dev/null; then echo "Docker non c'e': lo installo"; curl -fsSL https://get.docker.com | sh; fi
docker compose version >/dev/null 2>&1 || fail "manca il plugin docker compose (apt install docker-compose-plugin)"
command -v rsync >/dev/null || { apt-get update -q >/dev/null; apt-get install -y -q rsync >/dev/null; }
command -v python3 >/dev/null || fail "manca python3"
MYIP=$(curl -fs4 https://api.ipify.org || true)
[ -n "$MYIP" ] || MYIP=$(ip -4 route get 1.1.1.1 | sed -n 's/.* src \([0-9.]*\).*/\1/p')
PRIMARIO=$(getent ahostsv4 "$HOST" | awk 'NR==1 {print $1}')
[ -n "$PRIMARIO" ] || fail "non riesco a risolvere $HOST"
[ "$PRIMARIO" != "$MYIP" ] || fail "questa VPS e' il server principale ($MYIP): la riserva va installata su un'altra VPS"
echo "Questa VPS: $MYIP   Server principale: $PRIMARIO ($HOST)"
if docker ps --format '{{.Names}}' | grep -q '^forgia-api$' && ! grep -q '^FORGIA_ROLE=standby' .env 2>/dev/null \
   && [ -z "$FORCE" ]; then
  fail "su questa VPS gira gia' un Forgia principale: i suoi dati verrebbero sostituiti. Se e' davvero quello che vuoi (per esempio il vecchio principale dopo una promozione), rilancia con --sovrascrivi"
fi

say "2/7 Chiave SSH della riserva"
mkdir -p "$DIR"; chmod 700 "$DIR"
rm -f "$DIR/id_ed25519" "$DIR/id_ed25519.pub"
ssh-keygen -q -t ed25519 -N "" -C forgia-riserva -f "$DIR/id_ed25519"
echo "Chiave nuova creata: vale solo per i comandi della riserva sul principale"

say "3/7 Collegamento con il server principale"
BODY=$(python3 -c 'import json,sys; print(json.dumps({"code": sys.argv[1], "public_key": sys.argv[2], "standby_ip": sys.argv[3]}))' \
  "$CODE" "$(cat "$DIR/id_ed25519.pub")" "$MYIP")
# -k: il principale puo' avere il certificato dell'autorita' privata di Forgia; il codice e' segreto e vale una volta
RESP=$(curl -sk -X POST "$URL/api/standby/pair" -H 'Content-Type: application/json' -d "$BODY" -w '\n%{http_code}') \
  || fail "il principale non risponde su $URL"
HTTP=$(echo "$RESP" | tail -1); JSON=$(echo "$RESP" | sed '$d')
if [ "$HTTP" != "200" ]; then
  MSG=$(echo "$JSON" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("detail",""))' 2>/dev/null || echo "$JSON")
  fail "il principale ha rifiutato il collegamento ($HTTP): $MSG"
fi
echo "$JSON" | python3 -c '
import json, sys
d = json.load(sys.stdin)
conf = {"PRIMARIO": sys.argv[1], "RISERVA_IP": sys.argv[2], "SSH_PORT": d["ssh_port"], "PG_PORT": d["pg_port"],
        "REPL_USER": d["repl_user"], "REPL_PASSWORD": d["repl_password"], "SLOT": d["slot"],
        "DATA": d["data_dir"], "BACKEND": sys.argv[3]}
with open(sys.argv[4] + "/riserva.conf", "w") as f:
    f.write("# Server di riserva di Forgia (install-riserva.sh)\n")
    for k, v in conf.items():
        f.write(f"{k}={v}\n")
host = sys.argv[1] if int(d["ssh_port"]) == 22 else "[%s]:%s" % (sys.argv[1], d["ssh_port"])
with open(sys.argv[4] + "/known_hosts", "w") as f:
    for k in d["host_keys"]:
        f.write(f"{host} {k}\n")
if not d.get("portable_domain"):
    print("ATTENZIONE: il principale usa " + d["domain"] + ": dopo una promozione gli indirizzi cambiano. Con un dominio tuo restano uguali.")
' "$PRIMARIO" "$MYIP" "$BACKEND" "$DIR"
chmod 600 "$DIR/riserva.conf"
. "$DIR/riserva.conf"
sh riserva.sh prova || fail "la chiave non funziona sul principale: controlla che accetti l'accesso SSH di root con chiave"
echo "Collegata: la chiave funziona e puo' fare solo le operazioni della riserva"

say "4/7 Configurazione (la stessa del principale)"
sh riserva.sh env || fail "non riesco a leggere la configurazione del principale"
OLDSUBNET=$(sed -n 's/^FORGIA_SUBNET=//p' .env 2>/dev/null || true)
cp "$DIR/primario.env" .env
setenv FORGIA_ROLE standby
# rete interna Docker: quella del principale, se qui non si sovrappone a niente
SUBNET=$(python3 - "$(sed -n 's/^FORGIA_SUBNET=//p' .env)" "$OLDSUBNET" <<'PY'
import ipaddress, subprocess, sys
def run(*a):
    try: return subprocess.run(a, capture_output=True, text=True).stdout
    except OSError: return ""
used = []
for line in run("ip", "-4", "route").splitlines():
    dst = line.split()[0]
    if dst != "default" and "br-" not in line and "docker0" not in line:
        try: used.append(ipaddress.ip_network(dst, strict=False))
        except ValueError: pass
for c in [x for x in sys.argv[1:] if x] + ["172.30.240.0/24", "10.213.240.0/24", "192.168.240.0/24", "172.31.240.0/24"]:
    n = ipaddress.ip_network(c)
    if not any(n.overlaps(u) for u in used):
        print(c); break
PY
)
[ -n "$SUBNET" ] || fail "non trovo una rete interna libera per Docker"
setenv FORGIA_SUBNET "$SUBNET"
chmod 600 .env
COMPOSE=$(compose_file)
PORT=$(sed -n 's/^FORGIA_PUBLIC_PORT=//p' .env)
if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  SSHPUB=$(sed -n 's/^FORGIA_SSH_PORT=//p' .env); [ "$(sed -n 's/^FORGIA_SSH_LISTEN=//p' .env)" = 0 ] && SSHPUB=""
  for P in ${PORT:-80 443} $SSHPUB; do ufw allow "$P/tcp" >/dev/null; done; echo "Firewall ufw: porte aperte"
fi
echo "Dominio: $(sed -n 's/^FORGIA_BASE_DOMAIN=//p' .env)   Porta: ${PORT:-80/443}   Rete interna: $SUBNET"

say "5/7 Prima copia dei file (sorgenti, allegati, backup): puo' volerci parecchio"
sh riserva.sh sync --subito || fail "copia dei file non riuscita (dettagli qui sopra)"

say "6/7 Replica di Postgres"
mkdir -p /srv/forgia/tls/traefik
docker compose -f "$COMPOSE" -f docker-compose.riserva.yml up -d --build tunnel
PROJ=$(basename "$BACKEND" | tr 'A-Z' 'a-z')
VOL="${PROJ}_pgdata"
IMAGE=$(sed -n 's/^ *image: *\(pgvector[^ ]*\).*/\1/p' "$COMPOSE" | head -1)
docker rm -f forgia-postgres >/dev/null 2>&1 || true
docker volume rm "$VOL" >/dev/null 2>&1 || true
docker volume create "$VOL" >/dev/null
echo "Copia iniziale del database dal principale (pg_basebackup)..."
i=0
until docker run --rm --network forgia -e PGPASSWORD="$REPL_PASSWORD" "$IMAGE" \
      pg_isready -q -h forgia-tunnel -p 5432 -U "$REPL_USER" >/dev/null 2>&1; do
  i=$((i+1)); [ $i -lt 20 ] || { docker logs --tail 20 forgia-tunnel; fail "il tunnel verso il Postgres del principale non si apre"; }; sleep 3
done
docker run --rm --network forgia -v "$VOL:/var/lib/postgresql/data" -e PGPASSWORD="$REPL_PASSWORD" "$IMAGE" sh -c "
  set -e
  pg_basebackup -h forgia-tunnel -p 5432 -U '$REPL_USER' -D /var/lib/postgresql/data -X stream -S '$SLOT' -c fast -P
  cat >> /var/lib/postgresql/data/postgresql.auto.conf <<CONF
primary_conninfo = 'host=forgia-tunnel port=5432 user=$REPL_USER password=$REPL_PASSWORD application_name=$SLOT'
primary_slot_name = '$SLOT'
CONF
  touch /var/lib/postgresql/data/standby.signal
  chown -R postgres:postgres /var/lib/postgresql/data; chmod 700 /var/lib/postgresql/data" \
  || fail "copia iniziale del database non riuscita"
docker compose -f "$COMPOSE" -f docker-compose.riserva.yml up -d --build tunnel postgres traefik api
i=0
until [ "$(docker exec forgia-postgres psql -X -U odoo -d postgres -tAc 'SELECT status FROM pg_stat_wal_receiver' 2>/dev/null)" = "streaming" ]; do
  i=$((i+1)); [ $i -lt 40 ] || { docker logs --tail 20 forgia-postgres; fail "la replica non parte (log di Postgres qui sopra)"; }; sleep 3
done
echo "Replica attiva: Postgres riceve le modifiche dal principale"

say "7/7 Copia automatica dei file"
sh riserva.sh installa-timer
sh riserva.sh sync --subito >/dev/null 2>&1 || true

TOKEN=$(sed -n 's/^FORGIA_API_TOKEN=//p' .env)
say "Riserva pronta"
echo "Console della riserva: https://$MYIP${PORT:+:$PORT}/  (il browser avvisa del certificato: prosegui)"
echo "Accesso:               token di emergenza, lo stesso del principale ($TOKEN)"
echo "Stato e Promuovi:      qui, oppure nella console del principale (Sistema > Server di riserva)"
echo "Se il principale si ferma: Promuovi nella console della riserva (o promuovi-riserva.cmd dal PC),"
echo "poi sposta il nome DNS sull'IP $MYIP."
