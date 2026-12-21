#!/bin/sh
# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
# Rende disponibili a Forgia i moduli Odoo Enterprise gia' presenti sulla VPS
# Uso: sh enterprise-setup.sh [versione] [progetto]
#  con [progetto]: scarica odoo/enterprise da GitHub usando il token salvato in quel progetto di Forgia
#  senza:          cerca i moduli gia' presenti sulla VPS (cartelle o container Odoo esistenti)
set -e
cd "$(dirname "$0")"
V="${1:-19.0}"
PROJ="$2"
DEST="/srv/forgia/enterprise/$V"
say()  { printf '\n\033[1m%s\033[0m\n' "$1"; }
fail() { printf '\n\033[31mERRORE: %s\033[0m\n' "$1"; exit 1; }

if [ -d "$DEST/web_enterprise" ]; then
  echo "Moduli Enterprise $V gia' presenti in $DEST"
elif [ -n "$PROJ" ]; then
  say "1/3 Scarico odoo/enterprise $V da GitHub con il token del progetto $PROJ (qualche minuto)"
  docker exec -e V="$V" -e PROJ="$PROJ" -e DEST="$DEST" forgia-api sh -c '
    TOK=$(python -c "from sqlalchemy import select; from app.db import SessionLocal; from app.models import Project
s = SessionLocal(); p = s.scalar(select(Project).where(Project.name == \"$PROJ\")); print((p.git_token or \"\") if p else \"\")")
    [ -n "$TOK" ] || { echo "Il progetto $PROJ non ha un token GitHub: salvalo in Progetto > Nuovo token GitHub"; exit 2; }
    rm -rf "$DEST.tmp" && mkdir -p "$(dirname "$DEST")"
    GIT_TERMINAL_PROMPT=0 git clone -q --depth 1 --single-branch --branch "$V" \
      "https://x-access-token:$TOK@github.com/odoo/enterprise.git" "$DEST.tmp" 2>&1 | sed "s/$TOK/***/g"
    [ -d "$DEST.tmp/web_enterprise" ] || { echo "Download non riuscito: il token deve avere lo scope repo e il tuo account accesso a odoo/enterprise"; exit 3; }
    rm -rf "$DEST.tmp/.git" && mv "$DEST.tmp" "$DEST"' || fail "scaricamento di odoo/enterprise $V non riuscito (vedi il messaggio qui sopra)"
  chmod -R a+rX "$DEST"
  echo "Moduli Enterprise $V pronti in $DEST ($(ls "$DEST" | wc -l) moduli)"
else
  say "1/3 Cerco i moduli Enterprise $V (la cartella che contiene web_enterprise)"
  TMP=$(mktemp -d)
  P=$(find / -xdev -maxdepth 8 -type d -name web_enterprise -not -path '/srv/forgia/*' -not -path '/proc/*' 2>/dev/null | head -1 || true)
  if [ -n "$P" ]; then
    SRC=$(dirname "$P"); echo "Trovati sul disco: $SRC"
    cp -a "$SRC/." "$TMP/"
  else
    for C in $(docker ps --format '{{.Names}}' | grep -i odoo | grep -v '^forgia-'); do
      P=$(docker exec "$C" sh -c "find / -xdev -maxdepth 8 -type d -name web_enterprise 2>/dev/null | head -1" || true)
      if [ -n "$P" ]; then
        SRC=$(dirname "$P"); echo "Trovati nel container $C: $SRC"
        docker cp "$C:$SRC/." "$TMP/"; break
      fi
    done
  fi
  [ -n "$(ls -A "$TMP")" ] || fail "moduli Enterprise $V non trovati sulla VPS. Scarica i sorgenti Enterprise $V da odoo.com (area download, con il tuo abbonamento) e dimmelo: ti preparo il passo successivo."

  say "2/3 Tengo solo i moduli Enterprise (tolgo quelli gia' inclusi nell'immagine Community)"
  docker pull -q "odoo:$V" >/dev/null
  COMMUNITY=$(docker run --rm --entrypoint ls "odoo:$V" /usr/lib/python3/dist-packages/odoo/addons)
  mkdir -p "$DEST"
  N=0
  for d in "$TMP"/*/; do
    m=$(basename "$d")
    [ -f "$d/__manifest__.py" ] || continue
    echo "$COMMUNITY" | grep -qx "$m" && continue
    cp -a "$d" "$DEST/$m"; N=$((N+1))
  done
  rm -rf "$TMP"
  chmod -R a+rX "$DEST"
  [ -d "$DEST/web_enterprise" ] || fail "copia non riuscita: web_enterprise manca in $DEST"
  echo "Copiati $N moduli Enterprise in $DEST"
fi

say "3/3 Attivo Enterprise in Forgia"
if grep -q '^FORGIA_ENTERPRISE_DIR=' .env; then
  sed -i 's|^FORGIA_ENTERPRISE_DIR=.*|FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise|' .env
else
  echo "FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise" >> .env
fi
COMPOSE=docker-compose.yml
grep -q '^FORGIA_CERT_RESOLVER=self' .env && COMPOSE=docker-compose.vps-porta.yml
docker compose -f "$COMPOSE" up -d --build api >/dev/null 2>&1
say "Fatto: ora puoi creare istanze Odoo $V Enterprise dalla console"
