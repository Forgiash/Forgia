#!/bin/sh
# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
# Installa Forgia su un NAS Synology (o altro Linux con Docker) per la rete di casa.
# Uso:  sudo sh install-nas.sh [IP-del-NAS]
set -e
export PATH="$PATH:/usr/local/bin:/usr/local/sbin:/usr/sbin:/sbin"
cd "$(dirname "$0")"

say()  { printf '\n\033[1m%s\033[0m\n' "$1"; }
fail() { printf '\n\033[31mERRORE: %s\033[0m\n' "$1"; exit 1; }

[ "$(id -u)" = "0" ] || fail "serve root: lancia  sudo sh install-nas.sh"

say "1/5 Controllo del sistema"
command -v docker >/dev/null || fail "Docker non trovato: installa Container Manager dal Centro pacchetti di DSM"
if docker compose version >/dev/null 2>&1; then DC="docker compose"
elif command -v docker-compose >/dev/null; then DC="docker-compose"
else fail "docker compose non trovato: aggiorna Container Manager"; fi
ARCH=$(uname -m)
case "$ARCH" in
  x86_64|aarch64|arm64) echo "Architettura $ARCH: ok" ;;
  *) fail "architettura $ARCH non supportata dalle immagini Odoo (servono x86_64 o arm64)" ;;
esac
MEM=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
echo "RAM: ${MEM} MB"
[ "$MEM" -ge 3500 ] || echo "Attenzione: con meno di 4 GB tieni al massimo una o due istanze attive."

IP="$1"
[ -n "$IP" ] || IP=$(ip -4 route get 1.1.1.1 2>/dev/null | sed -n 's/.* src \([0-9.]*\).*/\1/p')
[ -n "$IP" ] || fail "non trovo l'IP del NAS: lancialo come  sudo sh install-nas.sh 192.168.1.10"
echo "IP del NAS: $IP"

for P in 8000 8080; do
  if netstat -tln 2>/dev/null | grep -qE "[:.]$P[[:space:]]" && ! docker ps --format '{{.Names}}' | grep -q '^forgia-'; then
    fail "la porta $P è già usata da un altro servizio del NAS"
  fi
done

say "2/5 Cartelle e configurazione"
DATA="${FORGIA_DATA_DIR:-/volume1/docker/forgia-data}"
[ -d /volume1 ] || DATA="${FORGIA_DATA_DIR:-/srv/forgia}"
mkdir -p "$DATA/backups" "$DATA/src"
chmod 777 "$DATA/backups"
if [ ! -f .env ]; then
  rnd() { od -An -tx1 -N24 /dev/urandom | tr -d ' \n'; }
  DOMAIN="$(echo "$IP" | tr . -).sslip.io"
  cat > .env <<ENV
FORGIA_API_TOKEN=$(rnd)
FORGIA_PG_PASSWORD=$(rnd)
FORGIA_BASE_DOMAIN=$DOMAIN
FORGIA_CERT_RESOLVER=
FORGIA_PUBLIC_PORT=8080
FORGIA_API_PORT=8000
FORGIA_DATA_DIR=$DATA
FORGIA_DATABASE_URL=sqlite:///$DATA/forgia.db
FORGIA_PROD_WORKERS=0
ENV
  chmod 600 .env
  echo "Creato .env (dati in $DATA)"
else
  echo ".env esistente: lo tengo"
fi

# SSH per i collaboratori (app/sshgate.py): 2222, o la prima porta libera dopo, ricordata nel .env
used() { netstat -tln 2>/dev/null | grep -qE "[:.]$1[[:space:]]" && ! docker ps --filter "publish=$1" --format '{{.Names}}' | grep -q '^forgia-api$'; }
SSHPUB=$(sed -n 's/^FORGIA_SSH_PORT=//p' .env)
if [ -z "$SSHPUB" ]; then
  SSHPUB=2222
  while used "$SSHPUB"; do SSHPUB=$((SSHPUB + 1)); [ "$SSHPUB" -le 2299 ] || fail "nessuna porta libera tra 2222 e 2299 per l'SSH"; done
  echo "FORGIA_SSH_PORT=$SSHPUB" >> .env
fi
echo "SSH per i collaboratori: porta $SSHPUB"

say "3/5 Costruzione e avvio dei container (la prima volta servono alcuni minuti)"
$DC -f docker-compose.nas.yml up -d --build

say "4/5 Attendo che la console risponda"
i=0
until curl -fs http://localhost:8000/api/health >/dev/null 2>&1; do
  i=$((i+1)); [ $i -lt 60 ] || fail "la console non risponde: guarda i log con  sudo $DC -f docker-compose.nas.yml logs api"
  sleep 2
done

say "5/5 Download dell'immagine Odoo 18 (circa 650 MB, una volta sola)"
docker pull odoo:18.0 >/dev/null && echo "ok" || echo "Download non riuscito: verrà riprovato alla prima istanza."

TOKEN=$(sed -n 's/^FORGIA_API_TOKEN=//p' .env)
DOMAIN=$(sed -n 's/^FORGIA_BASE_DOMAIN=//p' .env)
say "Forgia è pronta"
echo "Console:      http://$IP:8000"
echo "Token:        $TOKEN"
echo "Istanze Odoo: http://<nome-progetto>.$DOMAIN:8080"
echo
echo "Se le istanze non si aprono, il router potrebbe bloccare sslip.io (protezione DNS rebinding):"
echo "vedi la sezione NAS del README."
