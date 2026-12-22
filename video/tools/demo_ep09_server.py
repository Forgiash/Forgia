#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 9 (JupyterLab editor and manual assistant).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8);
- the manual assistant answers with a fixed English answer (citations included), so that the
  interview with the manual does not depend on an external model: the manual search (BM25), the
  cited sections, the PDF pages and the System > Assistant settings are the real ones.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)
sys.path.insert(0, str(TOOLS))
os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")

from app import assistant  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en

# Cited section [6.13] is the first manual section really found for the recorded question.
ANSWER = (
    "After editing the code in the online editor, press **Restart Odoo** in the console, next to "
    "Editor [6.13].\n"
    "- If you changed views, data or fields, type `odoo-update module_name` in the terminal first "
    "[6.13].\n"
    "- Press Restart Odoo after the update: Odoo reads the Python code again [6.13]."
)

# Local JupyterLab (tools/demo_ep09_ide.py): the console's Editor button opens it in a new tab.
IDE_LOCAL = "http://127.0.0.1:8899"


def install_patch() -> None:
    ep08.install_patch()
    assistant.FAKE.clear()
    assistant.FAKE.update({"answer": ANSWER})

    # Editor button: the first POST answers "preparing" (toast), the next one "ready" with the
    # local JupyterLab address instead of the branch host (no Traefik on this machine).
    from app import ide, names

    class _Names:
        def __getattr__(self, key):  # type: ignore[no-untyped-def]
            return getattr(names, key)

        @staticmethod
        def url(project, branch, stage):  # type: ignore[no-untyped-def]
            return IDE_LOCAL

    ide.names = _Names()  # type: ignore[assignment]
    orig_listening = ide.listening
    seen: set[str] = set()

    async def listening(cname: str) -> bool:
        if cname not in seen:
            seen.add(cname)
            return False
        return await orig_listening(cname)

    ide.listening = listening  # type: ignore[assignment]


if __name__ == "__main__":
    install_patch()
    print("[ep09] demo server ready: English build logs, fixed assistant answer", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
