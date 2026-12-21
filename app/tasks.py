# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
import asyncio
import logging

log = logging.getLogger("forgia")
_tasks: set[asyncio.Task] = set()


def spawn(coro) -> asyncio.Task:
    """Start a background task and keep a reference so it is not garbage-collected."""
    t = asyncio.get_running_loop().create_task(coro)
    _tasks.add(t)

    def done(task: asyncio.Task) -> None:
        _tasks.discard(task)
        if not task.cancelled() and task.exception():
            log.error("background task failed", exc_info=task.exception())

    t.add_done_callback(done)
    return t
