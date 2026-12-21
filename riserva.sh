#!/bin/sh
# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
# Server di riserva di Forgia: comandi usati da install-riserva.sh, dal timer di systemd e dalla console.
#
#   sh riserva.sh sync [--subito]   copia i file dal principale (il timer la lancia ogni minuto: parte davvero
#                                   solo quando e' passato l'intervallo scelto nella console del principale)
#   sh riserva.sh stato             stato della replica e dell'ultima copia
#   sh riserva.sh promuovi          la riserva diventa il server principale (non si torna indietro)
#   sh riserva.sh prova | env | installa-timer   (usati dall'installazione)
cd "$(dirname "$0")"
BACKEND=$(pwd)
DIR=/srv/forgia-riserva
[ -f "$DIR/riserva.conf" ] || { echo "Questa VPS non e' una riserva di Forgia (manca $DIR/riserva.conf)"; exit 1; }
. "$DIR/riserva.conf"
DATA=${DATA:-/srv/forgia}
SSHOPT="-i $DIR/id_ed25519 -o UserKnownHostsFile=$DIR/known_hosts -o StrictHostKeyChecking=yes -o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=15 -o ServerAliveCountMax=4 -p ${SSH_PORT:-22}"
gate() { ssh $SSHOPT "root@$PRIMARIO" "$@"; }
now() { date -u +%Y-%m-%dT%H:%M:%SZ; }
clean() { printf '%s' "$1" | tr -d '"\\' | tr '\n\r\t' '   ' | cut -c1-300; }
say() { printf '\n\033[1m%s\033[0m\n' "$1"; }
psql_q() { docker exec forgia-postgres psql -X -U odoo -d postgres -tAc "$1" 2>/dev/null; }
compose_file() { if grep -q '^FORGIA_PUBLIC_PORT=[0-9]' .env; then echo docker-compose.vps-porta.yml; else echo docker-compose.yml; fi; }

# ---------------------------------------------------------------- copia dei file
rs() {  # rs SORGENTE DESTINAZIONE [opzioni]: rsync dal principale, codice 24 (file spariti durante la copia) = ok
  src=$1; dst=$2; shift 2
  rsync -a --delete --numeric-ids --timeout=300 -e "ssh $SSHOPT" "$@" "root@$PRIMARIO:$src" "$dst"
  r=$?; [ $r -eq 24 ] && r=0; return $r
}

report() {  # report OK SECONDI MESSAGGIO VOLUMI: stato locale + al principale
  REC=$(psql_q "SELECT pg_is_in_recovery()::text || '|' || coalesce((SELECT status FROM pg_stat_wal_receiver LIMIT 1), '') || '|' || coalesce(extract(epoch FROM now() - pg_last_xact_replay_timestamp())::bigint::text, '')")
  INREC=$(echo "$REC" | cut -d'|' -f1); RECV=$(echo "$REC" | cut -d'|' -f2); LAG=$(echo "$REC" | cut -d'|' -f3)
  case "$INREC" in true) INREC=true ;; false) INREC=false ;; *) INREC=null ;; esac
  case "$LAG" in ''|*[!0-9-]*) LAG=null ;; esac
  set -- "$1" "$2" "$3" "$4" $(df -B1 --output=avail,size "$DATA" 2>/dev/null | tail -1)
  printf '{"at":"%s","ok":%s,"seconds":%s,"message":"%s","volumes":%s,"standby_ip":"%s","in_recovery":%s,"receiver":"%s","lag_s":%s,"disk_free":%s,"disk_total":%s}\n' \
    "$(now)" "$1" "$2" "$(clean "$3")" "${4:-0}" "$RISERVA_IP" "$INREC" "$(clean "$RECV")" "$LAG" "${5:-0}" "${6:-0}" \
    > "$DIR/stato-sync.json.tmp" && mv -f "$DIR/stato-sync.json.tmp" "$DIR/stato-sync.json"
  gate stato < "$DIR/stato-sync.json" >/dev/null 2>&1 || true
}

do_sync() {
  exec 9>"$DIR/sync.lock"
  flock -n 9 || { echo "Una copia e' gia' in corso"; return 0; }
  if [ "$1" != "--subito" ]; then
    [ "$(cat "$DIR/promozione" 2>/dev/null)" = "" ] || return 0
    INT=$(gate intervallo 2>/dev/null | tr -dc 0-9); INT=${INT:-5}
    LAST=$(cat "$DIR/ultima-copia" 2>/dev/null || echo 0)
    [ $(( $(date +%s) - LAST )) -ge $(( INT * 60 - 30 )) ] || return 0
  fi
  T0=$(date +%s); ERR=""; NV=0
  echo "Copia della cartella di Forgia ($DATA)..."
  mkdir -p "$DATA"
  rs "$DATA/" "$DATA/" --exclude=/standby/ --exclude='/forgia.db*' --exclude=/backups/imports/ \
     --exclude=/.forgia-riattiva || ERR="cartella $DATA"
  echo "Copia del database della console..."
  if gate snapshot >/dev/null 2>&1; then
    rs "$DATA/standby/forgia.db" "$DATA/forgia.db.nuovo" && mv -f "$DATA/forgia.db.nuovo" "$DATA/forgia.db" \
      || ERR="${ERR:+$ERR, }database della console"
  else
    ERR="${ERR:+$ERR, }database della console (la console del principale non risponde)"
  fi
  echo "Copia degli allegati delle istanze..."
  if VOLS=$(gate volumi); then
    printf '%s\n' "$VOLS" > "$DIR/volumi.txt"
    while read -r v path; do
      [ -n "$v" ] || continue
      NV=$((NV+1))
      docker volume create "$v" >/dev/null
      LP=$(docker volume inspect -f '{{.Mountpoint}}' "$v")
      rs "$path/" "$LP/" </dev/null || ERR="${ERR:+$ERR, }$v"
    done < "$DIR/volumi.txt"
    for v in $(docker volume ls -q | grep -E '^forgia-.+-data$'); do   # istanze eliminate sul principale
      grep -q "^$v " "$DIR/volumi.txt" || docker volume rm "$v" >/dev/null 2>&1 || true
    done
  else
    ERR="${ERR:+$ERR, }elenco dei volumi"
  fi
  gate env > "$DIR/primario.env.tmp" 2>/dev/null && [ -s "$DIR/primario.env.tmp" ] \
    && { chmod 600 "$DIR/primario.env.tmp"; mv -f "$DIR/primario.env.tmp" "$DIR/primario.env"; }
  SEC=$(( $(date +%s) - T0 ))
  if [ -z "$ERR" ]; then
    date +%s > "$DIR/ultima-copia"
    report true "$SEC" "" "$NV"; echo "Copia completata in ${SEC}s ($NV volumi)"
  else
    report false "$SEC" "non copiato: $ERR" "$NV"; echo "Copia non completa: $ERR"; return 1
  fi
}

# ---------------------------------------------------------------- stato
do_stato() {
  REC=$(psql_q "SELECT pg_is_in_recovery()::text || ' | ricezione: ' || coalesce((SELECT status FROM pg_stat_wal_receiver LIMIT 1), 'ferma') || ' | ultima transazione ricevuta: ' || coalesce(pg_last_xact_replay_timestamp()::text, '-')")
  echo "Principale:      $PRIMARIO"
  echo "Postgres:        in replica = $REC"
  echo "Ultima copia:    $(cat "$DIR/stato-sync.json" 2>/dev/null || echo 'mai')"
  echo "Promozione:      $(cat "$DIR/promozione" 2>/dev/null || echo 'no')"
}

# ---------------------------------------------------------------- promozione
do_promuovi() {
  set -e
  echo "in corso" > "$DIR/promozione"
  trap 'echo fallita > "$DIR/promozione"; printf "\n\033[31mPROMOZIONE NON RIUSCITA: guarda le righe qui sopra.\033[0m\n"' EXIT
  say "1/6 Fermo la copia automatica dal principale"
  systemctl disable --now forgia-riserva-sync.timer >/dev/null 2>&1 || true
  systemctl stop forgia-riserva-sync.service >/dev/null 2>&1 || true

  say "2/6 Ultima copia dei file, se il principale risponde ancora"
  if timeout 25 ssh $SSHOPT "root@$PRIMARIO" intervallo >/dev/null 2>&1; then
    timeout 900 sh "$BACKEND/riserva.sh" sync --subito || echo "Ultima copia non completa: uso quella che c'e'"
  else
    echo "Il principale non risponde: uso la copia dei file del $(sed -n 's/.*"at":"\([^"]*\)".*/\1/p' "$DIR/stato-sync.json" 2>/dev/null) (UTC)"
  fi

  say "3/6 Isolo il vecchio principale"
  if timeout 90 ssh $SSHOPT "root@$PRIMARIO" isola >/dev/null 2>&1; then
    echo "Fermate le istanze e la console del vecchio principale: non scrive piu' nulla"
  else
    echo "ATTENZIONE: il vecchio principale non risponde. Quando torna acceso NON riavviare Forgia li':"
    echo "reinstallalo come nuova riserva di questo server (installa-riserva.cmd con --sovrascrivi)."
  fi

  say "4/6 Postgres diventa il database principale"
  docker rm -f forgia-tunnel >/dev/null 2>&1 || true
  if [ "$(psql_q 'SELECT pg_is_in_recovery()')" = "t" ]; then
    psql_q "SELECT pg_promote(true, 120)" >/dev/null
  fi
  i=0
  until [ "$(psql_q 'SELECT pg_is_in_recovery()')" = "f" ]; do
    i=$((i+1)); [ $i -lt 40 ] || { echo "Postgres non esce dalla replica"; exit 1; }; sleep 3
  done
  psql_q "ALTER SYSTEM RESET primary_conninfo" >/dev/null; psql_q "ALTER SYSTEM RESET primary_slot_name" >/dev/null
  psql_q "SELECT pg_reload_conf()" >/dev/null
  echo "Postgres accetta scritture. Ultima transazione arrivata dal principale: $(psql_q "SELECT coalesce(pg_last_xact_replay_timestamp()::text, '-')")"

  say "5/6 Configurazione di Forgia"
  [ -s "$DIR/primario.env" ] || { echo "manca la configurazione del principale ($DIR/primario.env)"; exit 1; }
  SUBNET=$(sed -n 's/^FORGIA_SUBNET=//p' .env)
  cp .env "$DIR/env-riserva"
  grep -v -e '^FORGIA_ROLE=' -e '^FORGIA_SUBNET=' "$DIR/primario.env" > .env.nuovo
  echo "FORGIA_SUBNET=$SUBNET" >> .env.nuovo
  DOM=$(sed -n 's/^FORGIA_BASE_DOMAIN=//p' .env.nuovo)
  PD=$(echo "$PRIMARIO" | tr . -); MD=$(echo "$RISERVA_IP" | tr . -)
  case "$DOM" in
    *"$PD".sslip.io|*"$PD".nip.io)
      NDOM=$(echo "$DOM" | sed "s/$PD/$MD/")
      sed -i "s|^FORGIA_BASE_DOMAIN=.*|FORGIA_BASE_DOMAIN=$NDOM|" .env.nuovo
      echo "Il principale usava $DOM: questo server usa $NDOM (gli indirizzi cambiano, l'autorita' privata e' nuova)"
      DOM=$NDOM ;;
    *) echo "Dominio: $DOM (resta uguale: sposta il record DNS su $RISERVA_IP)" ;;
  esac
  chmod 600 .env.nuovo; mv -f .env.nuovo .env
  touch "$DATA/.forgia-riattiva"   # la console, appena parte, riavvia tutte le istanze

  say "6/6 Avvio di Forgia completa"
  COMPOSE=$(compose_file)
  TOOL=$(sed -n 's/^FORGIA_DB_TOOL=//p' .env); TOOL=${TOOL:-adminer}
  docker compose -f "$COMPOSE" --profile "$TOOL" up -d --build --remove-orphans
  PORT=$(sed -n 's/^FORGIA_PUBLIC_PORT=//p' .env); LPORT=${PORT:-443}
  i=0
  until curl -fsk --resolve "console.$DOM:$LPORT:127.0.0.1" "https://console.$DOM:$LPORT/api/health" >/dev/null 2>&1; do
    i=$((i+1)); [ $i -lt 60 ] || { echo "la console non risponde"; exit 1; }; sleep 3
  done
  trap - EXIT
  echo fatta > "$DIR/promozione"
  say "Riserva promossa: questo e' ora il server principale"
  echo "Console:  https://console.$DOM${PORT:+:$PORT}"
  echo "Le istanze ripartono una alla volta (produzione per prima): le vedi nella console, build 'failover'."
  echo "Adesso sposta il record DNS (*.$DOM e $DOM) sull'IP $RISERVA_IP."
}

case "$1" in
  sync)           do_sync "$2" ;;
  stato)          do_stato ;;
  prova)          [ "$(gate intervallo 2>/dev/null | tr -dc 0-9)" != "" ] ;;
  env)            gate env > "$DIR/primario.env.tmp" && [ -s "$DIR/primario.env.tmp" ] && chmod 600 "$DIR/primario.env.tmp" \
                    && mv -f "$DIR/primario.env.tmp" "$DIR/primario.env" ;;
  installa-timer)
    cat > /etc/systemd/system/forgia-riserva-sync.service <<EOF
[Unit]
Description=Forgia: copia dei file dal server principale
[Service]
Type=oneshot
ExecStart=/bin/sh $BACKEND/riserva.sh sync
Nice=10
IOSchedulingClass=idle
EOF
    cat > /etc/systemd/system/forgia-riserva-sync.timer <<EOF
[Unit]
Description=Forgia: copia dei file dal server principale (controlla ogni minuto)
[Timer]
OnBootSec=2min
OnUnitInactiveSec=1min
[Install]
WantedBy=timers.target
EOF
    systemctl daemon-reload
    systemctl enable --now forgia-riserva-sync.timer >/dev/null
    echo "Timer attivo: forgia-riserva-sync.timer" ;;
  promuovi)
    case "$(cat "$DIR/promozione" 2>/dev/null)" in
      fatta)      echo "Questa riserva e' gia' stata promossa: ora e' il server principale."; exit 0 ;;
      "in corso") echo "La promozione e' gia' in corso (vedi $DIR/promuovi.log)."; exit 1 ;;
    esac
    : > "$DIR/promuovi.log"
    do_promuovi 2>&1 | tee -a "$DIR/promuovi.log"
    [ "$(cat "$DIR/promozione" 2>/dev/null)" = "fatta" ] ;;
  *) sed -n '2,9p' "$0"; exit 1 ;;
esac
