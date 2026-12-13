"""How Odoo containers are described: image, env, volumes, command lines, Traefik labels."""
from pathlib import Path

from . import names
from .config import settings
from .models import Branch, Project

BASE_ADDONS = "/usr/lib/python3/dist-packages/odoo/addons"


def major(version: str) -> int:
    return int(version.split(".")[0])


def image(p: Project) -> str:
    # set by the builder when the repository has a requirements.txt
    return getattr(p, "custom_image", None) or f"{settings.odoo_image}:{p.odoo_version}"


REQUIREMENTS_SCRIPT = r"""#!/bin/sh
# Installs Python libraries in the official Odoo image (Ubuntu):
#  - /tmp/requirements.txt: the repository's file, must install
#  - /tmp/extra.txt: external_dependencies declared in the modules' manifests, best effort
# Adds pip/git when missing and replaces packages that pip cannot uninstall because Ubuntu
# installed them (no RECORD file).
set -e
NEED=""
python3 -m pip --version >/dev/null 2>&1 || NEED="$NEED python3-pip"
if grep -qi 'git+' /tmp/requirements.txt /tmp/extra.txt 2>/dev/null && ! command -v git >/dev/null; then NEED="$NEED git"; fi
if [ -n "$NEED" ]; then
  apt-get update && apt-get install -y --no-install-recommends $NEED && rm -rf /var/lib/apt/lists/*
fi
PIP="python3 -m pip install --no-cache-dir --break-system-packages"
pipinstall() {
  i=0
  while :; do
    if $PIP "$@" 2>/tmp/pip.err; then cat /tmp/pip.err >&2; return 0; fi
    cat /tmp/pip.err >&2
    PKG=$(sed -n 's/.*Cannot uninstall \([A-Za-z0-9_.-]*\).*/\1/p' /tmp/pip.err | head -1)
    i=$((i+1))
    if [ -z "$PKG" ] || [ $i -gt 15 ]; then return 1; fi
    echo ">>> $PKG installato da Ubuntu: lo sostituisco con la versione di pip"
    $PIP --ignore-installed --no-deps "$PKG"
  done
}
if [ -s /tmp/requirements.txt ]; then pipinstall -r /tmp/requirements.txt; fi
if [ -s /tmp/extra.txt ]; then
  while read -r PKG; do
    [ -n "$PKG" ] || continue
    if python3 -c "import importlib.metadata as m, sys; m.version(sys.argv[1])" "$PKG" 2>/dev/null; then continue; fi
    echo ">>> Dipendenza dichiarata nei moduli: $PKG"
    pipinstall "$PKG" || echo ">>> ATTENZIONE: $PKG non installato, i moduli che lo usano non si installeranno"
  done < /tmp/extra.txt
fi
"""


def manifest_python_deps(path: Path, only: set[str] | None = None) -> list[str]:
    """Python libraries listed in external_dependencies of the modules' manifests
    (all modules in path, or only those named in `only`)."""
    import ast

    deps: set[str] = set()
    if not path.is_dir():
        return []
    for m in path.iterdir():
        if only is not None and m.name not in only:
            continue
        f = m / "__manifest__.py"
        if not f.is_file():
            continue
        try:
            data = ast.literal_eval(f.read_text(encoding="utf-8"))
            for d in (data.get("external_dependencies") or {}).get("python") or []:
                if isinstance(d, str) and d.strip():
                    deps.add(d.strip())
        except (ValueError, SyntaxError, AttributeError):
            continue
    return sorted(deps, key=str.lower)


def requirements_dockerfile(base: str) -> str:
    return (f"FROM {base}\nUSER root\nCOPY requirements.txt extra.txt install-requirements.sh /tmp/\n"
            "RUN sh /tmp/install-requirements.sh\nUSER odoo\n")


def env() -> dict:
    # Variables read by the entrypoint of the official odoo image
    return {"HOST": settings.pg_container, "USER": settings.pg_user, "PASSWORD": settings.pg_password}


def addons_dir(p: Project, b: Branch) -> Path:
    src = names.src_dir(p.name, b.name)
    return src / p.addons_subdir if p.addons_subdir else src


def volumes(p: Project, b: Branch) -> dict:
    v = {str(addons_dir(p, b)): {"bind": "/mnt/extra-addons", "mode": "ro"},
         names.volume(p.name, b.name): {"bind": "/var/lib/odoo", "mode": "rw"}}
    if p.edition == "enterprise" and settings.enterprise_dir:
        v[str(Path(settings.enterprise_dir) / p.odoo_version)] = {"bind": "/mnt/enterprise", "mode": "ro"}
    return v


def base_args(p: Project, b: Branch) -> list[str]:
    db = names.db_name(p.name, b.name)
    args = ["-d", db, "--db-filter", f"^{db}$"]
    if p.edition == "enterprise" and settings.enterprise_dir:
        args += ["--addons-path", f"/mnt/enterprise,/mnt/extra-addons,{BASE_ADDONS}"]
    return args


def demo_args(p: Project, with_demo: bool) -> list[str]:
    # From Odoo 19 demo data is opt-in (--with-demo); before it was opt-out.
    if major(p.odoo_version) >= 19:
        return ["--with-demo"] if with_demo else []
    return [] if with_demo else ["--without-demo=all"]


def init_cmd(p: Project, b: Branch, modules: list[str], with_demo: bool, tests: bool) -> list[str]:
    cmd = ["odoo", *base_args(p, b), "-i", ",".join(["base", *modules]),
           *demo_args(p, with_demo), "--stop-after-init", "--no-http"]
    if tests and modules:
        cmd += ["--test-enable", "--test-tags", ",".join(f"/{m}" for m in modules)]
    return cmd


def update_cmd(p: Project, b: Branch, modules: list[str]) -> list[str]:
    return ["odoo", *base_args(p, b), "-u", ",".join(modules), "--stop-after-init", "--no-http"]


def neutralize_cmd(p: Project, b: Branch) -> list[str]:
    # Disables outgoing mail servers, crons, payment providers... on non-production copies
    return ["odoo", "neutralize", *base_args(p, b)]


def service_cmd(p: Project, b: Branch) -> list[str]:
    cmd = ["odoo", *base_args(p, b), "--proxy-mode", "--no-database-list"]
    if b.stage == "prod" and settings.prod_workers > 0:
        cmd += ["--workers", str(settings.prod_workers), "--max-cron-threads", "1"]
    return cmd


def labels(p: Project, b: Branch) -> dict:
    n = names.container(p.name, b.name)
    host = names.hostname(p.name, b.name, b.stage)
    ep = "websecure" if settings.cert_resolver else "web"
    lab = {"traefik.enable": "true", "traefik.docker.network": settings.network,
           "forgia.project": p.name, "forgia.branch": b.name, "forgia.stage": b.stage}

    def router(rid: str, rule: str, port: int) -> None:
        lab[f"traefik.http.routers.{rid}.rule"] = rule
        lab[f"traefik.http.routers.{rid}.entrypoints"] = ep
        lab[f"traefik.http.routers.{rid}.service"] = rid
        lab[f"traefik.http.services.{rid}.loadbalancer.server.port"] = str(port)
        if settings.cert_resolver == "self":  # Traefik's own certificate (non-standard ports)
            lab[f"traefik.http.routers.{rid}.tls"] = "true"
        elif settings.cert_resolver:
            lab[f"traefik.http.routers.{rid}.tls.certresolver"] = settings.cert_resolver

    router(n, f"Host(`{host}`)", 8069)
    if b.stage == "prod" and settings.prod_workers > 0:
        # With workers, the websocket / bus runs on the gevent port
        router(f"{n}-ws", f"Host(`{host}`) && PathPrefix(`/websocket`)", 8072)
    return lab


def read_depends(module_dir: Path) -> list[str] | None:
    import ast

    try:
        data = ast.literal_eval((module_dir / "__manifest__.py").read_text(encoding="utf-8"))
        if not data.get("installable", True):
            return None
        return [d for d in data.get("depends", []) if isinstance(d, str)]
    except (OSError, ValueError, SyntaxError, AttributeError):
        return None


def installable(repo_dir: Path, other_available: set[str]) -> tuple[list[str], dict[str, str]]:
    """Repo modules whose dependencies (recursively) are all available.

    other_available: module names provided by Odoo itself and by Enterprise.
    Returns (installable modules, {skipped module: reason})."""
    deps: dict[str, list[str] | None] = {m: read_depends(repo_dir / m) for m in detect_modules(repo_dir)}
    skipped: dict[str, str] = {m: "non installabile (manifest)" for m, d in deps.items() if d is None}
    changed = True
    while changed:
        changed = False
        for m, d in deps.items():
            if m in skipped or d is None:
                continue
            for dep in d:
                if dep in skipped:
                    skipped[m] = f"dipende da {dep}, saltato"
                elif dep not in deps and dep not in other_available:
                    skipped[m] = f"manca il modulo {dep}"
                else:
                    continue
                changed = True
                break
    return sorted(m for m in deps if m not in skipped), skipped


def dependency_closure(start: list[str], dirs: list[Path]) -> set[str]:
    """All modules reachable from `start` through `depends`, among those found in dirs."""
    seen: set[str] = set()
    todo = list(start)
    while todo:
        m = todo.pop()
        if m in seen:
            continue
        seen.add(m)
        for d in dirs:
            if (d / m / "__manifest__.py").is_file():
                todo.extend(read_depends(d / m) or [])
                break
    return seen


def enterprise_dir(p: Project) -> Path | None:
    if p.edition != "enterprise" or not settings.enterprise_dir:
        return None
    return Path(settings.enterprise_dir) / p.odoo_version


def enterprise_modules(p: Project) -> set[str]:
    if p.edition != "enterprise" or not settings.enterprise_dir:
        return set()
    return set(detect_modules(Path(settings.enterprise_dir) / p.odoo_version))


def detect_modules(path: Path) -> list[str]:
    if not path.is_dir():
        return []
    return sorted(d.name for d in path.iterdir() if (d / "__manifest__.py").is_file())
