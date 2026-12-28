#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo server for Episode 22: the real Forgia 1.3 backend in simulated mode, on port 8000.

Only in this process:
- the clock of the recordings is the story's (Monday 28 December 2026, 16:40 in Rome) and runs 8 times faster
  while the profiler records (the video says "time-lapse");
- the profiler gets a py-spy output written here: a delivery slowed down by a search repeated in a loop.
  Forgia's own code reads it and draws the graph, as with a real recording;
- the minute sampler is off: the history of the charts is written by reset_ep22.py.
FORGIA_REPO = folder of the Forgia code (default: Forgia-repo next to the video folder)."""
import os
import sys
import time as real_time
from datetime import datetime, timedelta, timezone
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
REPO = Path(os.environ.get("FORGIA_REPO", VIDEO_ROOT.parent / "Forgia-repo"))
WORK = VIDEO_ROOT / "_work"
DATA = WORK / "fake-data-ep22"
STORY_NOW = datetime(2026, 12, 28, 15, 40, tzinfo=timezone.utc)   # 16:40 in Rome
SPEED = 8
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"


def environment():
    DATA.mkdir(parents=True, exist_ok=True)
    os.environ.update(FORGIA_RUNTIME="fake", FORGIA_API_TOKEN=ADMIN_TOKEN, FORGIA_DATA_DIR=str(DATA),
                      FORGIA_DATABASE_URL=f"sqlite:///{(DATA / 'forgia.db').as_posix()}", FORGIA_CERT_RESOLVER="",
                      FORGIA_SSH_LISTEN="0")
    sys.path.insert(0, str(REPO))


OD = "/usr/lib/python3/dist-packages/odoo"
ADD = OD + "/addons"
OWN = "/mnt/extra-addons/acme_delivery/models/stock_picking.py"
F = {
    "a": f"Application.__call__ ({OD}/http.py:2610)", "b": f"Request._serve_db ({OD}/http.py:2409)",
    "c": f"retrying ({OD}/service/model.py:156)", "d": f"DataSet.call_button ({ADD}/web/controllers/dataset.py:44)",
    "e": f"call_kw ({OD}/service/model.py:97)", "f": f"StockPicking.button_validate ({ADD}/stock/models/stock_picking.py:1254)",
    "g": f"StockPicking.button_validate ({OWN}:38)", "h": f"StockPicking._delivery_rate ({OWN}:61)",
    "i": f"BaseModel.search ({OD}/orm/models.py:1610)", "j": f"BaseModel._search ({OD}/orm/models.py:5480)",
    "k": f"Cursor.execute ({OD}/sql_db.py:354)", "l": f"StockMove._action_done ({ADD}/stock/models/stock_move.py:2018)",
    "m": f"StockQuant._update_available_quantity ({ADD}/stock/models/stock_quant.py:1022)",
    "n": f"BaseModel.write ({OD}/orm/models.py:4610)", "o": f"BaseModel.web_search_read ({ADD}/web/models/models.py:52)",
    "p": f"BaseModel.web_read ({ADD}/web/models/models.py:96)", "q": f"BaseModel._fetch_query ({OD}/orm/models.py:4021)",
    "t": f"IrCron._callback ({ADD}/base/models/ir_cron.py:402)",
    "u": f"MailMail.process_email_queue ({ADD}/mail/models/mail_mail.py:245)", "v": "dumps (/usr/lib/python3.12/json/__init__.py:231)",
}
STACKS = [("abcdefghijk", 46), ("abcdefghij", 5), ("abcdefgh", 3), ("abcdefglmk", 8), ("abcdefglmn", 4), ("abcdefgln", 3),
          ("abceopqk", 9), ("abceopq", 4), ("abceo", 2), ("abv", 2), ("tuk", 4), ("tu", 2)]


def pyspy(took: float) -> str:
    """What py-spy writes (--format raw) after `took` seconds at 100 looks a second."""
    main = 'process 1:"odoo"'
    lib = "/usr/lib/python3.12/threading.py"
    looks = round(took * 100)
    unit = took * 100 * 0.7 / sum(n for _, n in STACKS)   # busy for 70% of the time
    lines = [f"{main};<module> (/usr/bin/odoo:6);PreforkServer.sleep ({OD}/service/server.py:1064) {looks}"]
    for path, n in STACKS:
        lines.append(f'{main};process 14:"odoo";Thread.run ({lib}:1010);' + ";".join(F[c] for c in path) + f" {round(n * unit)}")
    return "\n".join(lines)


class Clock:
    """Stands for the `time` module inside app.profiler."""
    def __init__(self):
        self.shift = STORY_NOW.timestamp() - real_time.time()
        self.started = None

    def time(self):
        t = real_time.time()
        if self.started:
            t = self.started + (t - self.started) * SPEED
        return t + self.shift

    def fast(self, on: bool):
        if on:
            self.started = real_time.time()
        else:
            self.shift, self.started = self.shift + (real_time.time() - self.started) * (SPEED - 1), None


def main():
    environment()
    import uvicorn
    from app import metrics, profiler
    from app.main import app
    from app.runtime import FakeRuntime, get_runtime

    clock = Clock()

    class StoryDate(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromtimestamp(clock.time(), tz)

    profiler.time, profiler.datetime = clock, StoryDate
    begun = {}
    start, stop = FakeRuntime.profile_start, FakeRuntime.profile_stop

    def profile_start(self, name, target, seconds, rate):
        begun[name] = clock.time()
        clock.fast(True)
        start(self, name, target, seconds, rate)

    def profile_stop(self, name):
        stop(self, name)
        begun[name] = clock.time() - begun[name]
        clock.fast(False)

    def profile_result(self, name):
        self.remove(name)
        return pyspy(begun[name]), begun[name], ""

    FakeRuntime.profile_start, FakeRuntime.profile_stop, FakeRuntime.profile_result = profile_start, profile_stop, profile_result

    async def no_sampler():
        return

    metrics.sampler = no_sampler
    FakeRuntime.stats = lambda self, name: (
        {"status": "running", "cpu_percent": round(21 + 9 * abs((real_time.time() / 7) % 2 - 1), 1),
         "memory_mb": round(912 + 14 * abs((real_time.time() / 11) % 2 - 1), 1), "memory_limit_mb": 4096.0}
        if self.status(name) == "running" else {"status": self.status(name)})
    get_runtime()
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")


if __name__ == "__main__":
    main()
