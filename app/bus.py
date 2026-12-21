# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Tiny in-process pub/sub used to stream build logs to websockets."""
import asyncio
from collections import defaultdict

_subs: dict[str, set[asyncio.Queue]] = defaultdict(set)


def publish(channel: str, message: str) -> None:
    for q in list(_subs.get(channel, ())):
        try:
            q.put_nowait(message)
        except asyncio.QueueFull:
            pass


def subscribe(channel: str) -> asyncio.Queue:
    q: asyncio.Queue = asyncio.Queue(maxsize=5000)
    _subs[channel].add(q)
    return q


def unsubscribe(channel: str, q: asyncio.Queue) -> None:
    _subs[channel].discard(q)
    if not _subs[channel]:
        _subs.pop(channel, None)
