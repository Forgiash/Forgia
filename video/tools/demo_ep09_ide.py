#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local JupyterLab for the Episode 9 recordings: the "editor" side of the online editor.

Serves the branch checkout (the simulated acme-erp / feature/invoicing build, filled by
reset_ep09.py) with the kernel "Odoo shell" (odoo_env.py) and an odoo-update command, under
http://127.0.0.1:8899/__forgia/ide/lab like the real editor under the branch host.

Needs JupyterLab installed in a separate Python; set EP09_JLAB_PYTHON or use the default venv.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import ep09_ide_files as F  # noqa: E402

JLAB_PY = Path(os.environ.get("EP09_JLAB_PYTHON",
                              r"C:\Users\mauri\AppData\Local\Temp\opencode\jlab-venv\Scripts\python.exe"))
PORT = 8899
BASE = "/__forgia/ide/"


def default_root() -> Path:
    demo = F.WORK / "ep09_demo.json"
    if demo.is_file():
        info = json.loads(demo.read_text(encoding="utf-8"))
        if info.get("ide_root"):
            return Path(info["ide_root"])
    return F.WORK / "fake-data" / "src" / "acme-erp" / "feature-invoicing-5c2226"


def prepare_env(root: Path) -> dict[str, str]:
    share = F.IDE_WORK / "jupyter" / "share" / "jupyter"
    kdir = share / "kernels" / "odoo"
    kdir.mkdir(parents=True, exist_ok=True)
    env_py = F.IDE_WORK / "odoo_env.py"
    env_py.write_text(F.odoo_env_text(), encoding="utf-8", newline="\n")
    (kdir / "kernel.json").write_text(json.dumps({
        "argv": [str(JLAB_PY), "-m", "ipykernel_launcher", "-f", "{connection_file}",
                 f"--IPKernelApp.exec_files={env_py}"],
        "display_name": "Odoo shell",
        "language": "python",
        "env": {"PYTHONUNBUFFERED": "1"},
    }, indent=1), encoding="utf-8")
    bindir = F.IDE_WORK / "bin"
    bindir.mkdir(parents=True, exist_ok=True)
    (bindir / "odoo-update.cmd").write_text(F.odoo_update_text(), encoding="utf-8", newline="\r\n")
    runtime = F.IDE_WORK / "runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    settings = F.IDE_WORK / "settings"
    settings.mkdir(parents=True, exist_ok=True)
    overrides = json.dumps({
        "@jupyterlab/apputils-extension:notification": {"fetchNews": "false", "checkForUpdate": "false"},
    })
    for path in (settings / "overrides.json",
                 JLAB_PY.parent.parent / "share" / "jupyter" / "lab" / "settings" / "overrides.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(overrides, encoding="utf-8")
    env = dict(os.environ)
    env["JUPYTER_PATH"] = str(share)
    env["JUPYTER_RUNTIME_DIR"] = str(runtime)
    env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
    env["PYTHONUTF8"] = "1"
    return env


def main() -> None:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default_root()
    if not JLAB_PY.is_file():
        raise SystemExit(f"JupyterLab python not found: {JLAB_PY} (set EP09_JLAB_PYTHON)")
    env = prepare_env(root)
    cmd = [str(JLAB_PY), "-m", "jupyterlab", "--no-browser",
           "--ServerApp.ip=127.0.0.1", f"--ServerApp.port={PORT}", "--ServerApp.port_retries=0",
           "--ServerApp.open_browser=False", f"--ServerApp.base_url={BASE}",
           f"--ServerApp.root_dir={root}", "--IdentityProvider.token=", "--ServerApp.password=",
           f"--LabApp.user_settings_dir={F.IDE_WORK / 'settings'}",
           "--ServerApp.allow_root=True", "--LabApp.news_url=",
           "--LabApp.check_for_updates_class=jupyterlab.NeverCheckForUpdate"]
    print(f"[ep09-ide] JupyterLab on http://127.0.0.1:{PORT}{BASE}lab  root={root}", flush=True)
    sys.exit(subprocess.call(cmd, env=env))


if __name__ == "__main__":
    main()
