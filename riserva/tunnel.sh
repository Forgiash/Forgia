#!/bin/sh
# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
# Server di riserva: porta 5432 di questo container -> 127.0.0.1:<PG_PORT> del server principale, via SSH.
# La chiave puo' solo aprire questo tunnel e usare forgia-gate (vedi app/standby.py). Se cade, il container
# esce e Docker lo riavvia; Postgres in replica si ricollega da solo.
. /k/riserva.conf
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=15 -o ServerAliveCountMax=3 -o BatchMode=yes \
  -o StrictHostKeyChecking=yes -o UserKnownHostsFile=/k/known_hosts -i /k/id_ed25519 -p "${SSH_PORT:-22}" \
  -L "0.0.0.0:5432:127.0.0.1:${PG_PORT:-55432}" "root@$PRIMARIO"
echo "tunnel verso $PRIMARIO chiuso: riprovo tra 10 secondi"
sleep 10
