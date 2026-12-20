"""Manual assistant: questions in plain language, answered only from Forgia's own manual.

The manual is split by section (web/manual/text.json, written by docs/manual_forgia.py next to
pages.json). A question is matched against the sections of the user's language with BM25, on
words without accents and cut to their stem, and the best few sections go to a language model
with the instruction to answer only from them, citing each section as [6.9]. The console shows
the cited sections as links that open the PDF at the right page.

The model runs on OpenRouter: in System > Assistant an Admin sets the OpenRouter key and the
model (for example ~anthropic/claude-sonnet-latest) and can change them at any time. Without a
key the assistant is off. Nothing but the question, the recent conversation and the matched
manual sections leaves the server: no project, branch, log or database data."""
import json
import logging
import math
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Literal

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .auth import Actor, audit, require_admin, require_token
from .config import settings
from .db import SessionLocal
from .models import AssistantSettings, utcnow

log = logging.getLogger("forgia")
router = APIRouter(prefix="/api/assistant", dependencies=[Depends(require_token)])
admin = APIRouter(prefix="/api/system/assistant", dependencies=[Depends(require_admin)])

OPENROUTER = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "~anthropic/claude-sonnet-latest"
MANUAL = Path(__file__).resolve().parent.parent / "web" / "manual"
LANGS = ("it", "en", "es", "fr")
LANG_NAME = {"it": "Italian", "en": "English", "es": "Spanish", "fr": "French"}
TOP_K = 6                  # sections sent to the model
CONTEXT_CHARS = 14000      # at most this much manual text per question
MAX_TOKENS = 1200
RATE = (30, 600)           # questions per user in a window of seconds
_calls: dict[str, list[float]] = {}
FAKE: dict = {}            # tests: {"answer": "...", "error": "..."} replaces the call to OpenRouter


# ---------- the manual, split by section ----------
STOP = set("""
il lo la i gli le un una uno di da in con su per tra fra e ed o od a al allo alla ai agli alle del dello della dei
degli delle dal dallo dalla dai dagli dalle nel nello nella nei negli nelle sul sullo sulla sui sugli sulle che chi
non come cosa si se ma anche piu poi quando dove questo questa questi queste quello quella sono essere ha hanno ho
the a an of to in on at for from by with and or is are be it this that these those as not can do does how what
when where which who you your my i we there if then than so into about
el la los las un una unos unas de del al en con por para y o u que es son se lo como cuando donde mi tu su sus
le la les un une des de du au aux en dans avec pour par et ou que qui est sont se ce cette ces comment quand ou mon
votre vos ne pas plus
""".split())


def norm(text: str) -> list[str]:
    """Words without accents, lower case, stop words out, cut to a 6-letter stem (good enough
    for Italian, Spanish and French endings and for English plurals)."""
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    out = []
    for w in re.findall(r"[a-z0-9_]+", t):
        if w in STOP or len(w) < 2:
            continue
        out.append(w[:6] if not w.isdigit() else w)
    return out


class Index:
    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self.docs = [Counter(norm(c["t"]) * 3 + norm(c["x"])) for c in chunks]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = (sum(self.lens) / len(self.lens)) if self.lens else 1
        df = Counter()
        for d in self.docs:
            df.update(d.keys())
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    def search(self, query: str, k: int = TOP_K) -> list[tuple[float, dict]]:
        q = Counter(norm(query))
        scored = []
        for i, d in enumerate(self.docs):
            s = 0.0
            for w, qn in q.items():
                f = d.get(w)
                if f:
                    s += qn * self.idf[w] * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * self.lens[i] / self.avg))
            if s > 0:
                scored.append((s, self.chunks[i]))
        scored.sort(key=lambda x: -x[0])
        return scored[:k]


_cache: dict = {"mtime": None, "idx": {}, "pages": {}}


def _load() -> dict:
    """{lang: Index}; read again when text.json changes (a new manual installed with Forgia)."""
    f = MANUAL / "text.json"
    try:
        mtime = f.stat().st_mtime
    except OSError:
        return {}
    if _cache["mtime"] != mtime:
        data = json.loads(f.read_text(encoding="utf-8"))
        _cache["idx"] = {lang: Index(data[lang]) for lang in LANGS if data.get(lang)}
        try:
            _cache["pages"] = json.loads((MANUAL / "pages.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _cache["pages"] = {}
        _cache["mtime"] = mtime
    return _cache["idx"]


def _source(lang: str, sec: str, title: str) -> dict:
    ed = _cache["pages"].get(lang) or {}
    pg = (ed.get("sections") or {}).get(sec)
    return {"s": sec, "title": pg[2] if pg else title, "from": pg[0] if pg else None, "to": pg[1] if pg else None}


# ---------- settings (System > Assistant, Forgia Admins) ----------
def _row(s) -> AssistantSettings:
    row = s.get(AssistantSettings, 1)
    if row is None:
        row = AssistantSettings(id=1, model=DEFAULT_MODEL)
        s.add(row)
        s.flush()
    return row


def _config() -> tuple[str, str]:
    with SessionLocal() as s:
        row = s.get(AssistantSettings, 1)
        return (row.api_key, row.model or DEFAULT_MODEL) if row else ("", DEFAULT_MODEL)


def _out(row: AssistantSettings | None) -> dict:
    key = row.api_key if row else ""
    return {"enabled": bool(key), "has_key": bool(key),
            "key_hint": ("…" + key[-4:]) if len(key) > 8 else "",
            "model": (row.model if row else "") or DEFAULT_MODEL, "default_model": DEFAULT_MODEL,
            "updated_at": row.updated_at.isoformat() + "Z" if row and row.updated_at else None,
            "manual": bool(_load())}


class AssistantIn(BaseModel):
    api_key: str | None = Field(None, max_length=300)   # None or empty: keep the stored one
    clear_key: bool = False
    model: str = Field(DEFAULT_MODEL, min_length=1, max_length=120, pattern=r"^[~A-Za-z0-9._:/@-]+$")


@admin.get("")
def get_settings():
    with SessionLocal() as s:
        return _out(s.get(AssistantSettings, 1))


@admin.put("")
def put_settings(data: AssistantIn, actor: Actor = Depends(require_admin)):
    key = (data.api_key or "").strip()
    if key and not re.fullmatch(r"[A-Za-z0-9_\-]{20,300}", key):
        raise HTTPException(400, "chiave OpenRouter non valida")
    with SessionLocal() as s:
        row = _row(s)
        row.model = data.model.strip()
        if data.clear_key:
            row.api_key = ""
        elif key:
            row.api_key = key
        row.updated_at = utcnow()
        s.commit()
        out = _out(row)
    audit(actor, "assistant.update", "", f"model={data.model}, key={'tolta' if data.clear_key else 'nuova' if key else 'invariata'}")
    return out


def _headers(key: str) -> dict:
    return {"Authorization": f"Bearer {key}", "X-Title": "Forgia",
            "HTTP-Referer": f"https://console.{settings.base_domain}"}


def _or_error(r: httpx.Response) -> str:
    try:
        m = r.json().get("error", {}).get("message") or r.text
    except ValueError:
        m = r.text
    return f"OpenRouter ha risposto {r.status_code}: {str(m)[:300]}"


@admin.post("/test")
async def test_key(actor: Actor = Depends(require_admin)):
    """Checks the stored key and model with a one-word request."""
    key, model = _config()
    if not key:
        raise HTTPException(400, "serve la chiave OpenRouter")
    try:
        text, _ = await _complete(key, model, [{"role": "user", "content": "Reply with the single word: OK"}], 5)
    except HTTPException as e:
        audit(actor, "assistant.test", "", f"non riuscita: {e.detail}"[:500])
        return {"ok": False, "message": e.detail}
    audit(actor, "assistant.test", "", model)
    return {"ok": True, "message": "chiave e modello funzionano", "model": model, "reply": text[:40]}


_models: dict = {"at": 0.0, "list": []}


@admin.get("/models")
async def models():
    """OpenRouter's public model list (cached for an hour), for the suggestions in the model field."""
    if FAKE or settings.runtime == "fake":
        return [{"id": DEFAULT_MODEL, "name": "Claude Sonnet (latest)", "prompt": None, "completion": None}]
    if time.time() - _models["at"] > 3600 or not _models["list"]:
        try:
            async with httpx.AsyncClient(timeout=15) as cl:
                r = await cl.get(f"{OPENROUTER}/models")
            r.raise_for_status()
            rows = r.json().get("data", [])
        except (httpx.HTTPError, ValueError) as e:
            raise HTTPException(502, f"elenco dei modelli non disponibile: {str(e)[:200]}")
        _models["list"] = sorted(
            ({"id": m["id"], "name": m.get("name", m["id"]),
              "prompt": (m.get("pricing") or {}).get("prompt"), "completion": (m.get("pricing") or {}).get("completion")}
             for m in rows if m.get("id")), key=lambda m: m["id"])
        _models["at"] = time.time()
    return _models["list"]


# ---------- questions (every signed-in user) ----------
class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., max_length=6000)


class AskIn(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    lang: Literal["it", "en", "es", "fr"] = "it"
    history: list[Turn] = Field(default_factory=list, max_length=12)


@router.get("")
def status():
    key, model = _config()
    return {"enabled": bool(key) and bool(_load()), "model": model}


def _rate(user: str) -> None:
    n, win = RATE
    now = time.time()
    calls = [t for t in _calls.get(user, []) if now - t < win]
    if len(calls) >= n:
        raise HTTPException(429, "troppe domande all'assistente: riprova tra qualche minuto")
    calls.append(now)
    _calls[user] = calls


SYSTEM = """You are the assistant of the Forgia console, a self-hosted platform for Odoo hosting.
Answer ONLY with information from the manual excerpts below. Each excerpt starts with its section
number in square brackets.
Rules:
- Answer in {lang}, whatever language the excerpts or the question are in.
- After each statement, cite the section it comes from, as [8.11] (several: [5.3][7.6]).
- If the excerpts do not contain the answer, say plainly that the manual does not cover it and
  suggest the closest section, if any. Never use outside knowledge, never guess, never invent
  buttons, settings, commands or file names.
- Use the console's labels exactly as the manual writes them. Be brief: short paragraphs or a
  numbered list of steps. Plain text with simple Markdown (bold, lists, `code`), no headings.

Manual excerpts:
{context}"""


async def _complete(key: str, model: str, messages: list[dict], max_tokens: int) -> tuple[str, dict]:
    if FAKE:
        if FAKE.get("error"):
            raise HTTPException(502, FAKE["error"])
        FAKE.setdefault("calls", []).append({"model": model, "messages": messages})
        return FAKE.get("answer", ""), {"prompt_tokens": 1, "completion_tokens": 1}
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0.1}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(120, connect=15)) as cl:
            r = await cl.post(f"{OPENROUTER}/chat/completions", headers=_headers(key), json=body)
    except httpx.HTTPError as e:
        raise HTTPException(502, f"OpenRouter non raggiungibile: {str(e)[:200]}")
    if r.status_code != 200:
        raise HTTPException(502, _or_error(r))
    try:
        j = r.json()
        if j.get("error"):
            raise HTTPException(502, f"OpenRouter ha risposto {j['error'].get('code', '?')}: {str(j['error'].get('message'))[:300]}")
        text = j["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError):
        raise HTTPException(502, "risposta di OpenRouter non valida")
    return text.strip(), j.get("usage") or {}


@router.post("/ask")
async def ask(data: AskIn, actor: Actor = Depends(require_token)):
    key, model = _config()
    if not key:
        raise HTTPException(400, "assistente non configurato: un Admin imposta la chiave OpenRouter in Sistema")
    idx = _load()
    if not idx:
        raise HTTPException(503, "testo del manuale non trovato in questa installazione")
    _rate(actor.username)
    lang = data.lang if data.lang in idx else "en"
    # a follow-up ("and for staging?") is searched together with the previous question
    prev = next((t.content for t in reversed(data.history) if t.role == "user"), "")
    hits = idx[lang].search(data.question + " " + data.question + " " + prev[:500])
    if not hits:
        return {"answer": "", "found": False, "sources": [], "model": model}
    parts, size, used = [], 0, []
    for _, c in hits:
        piece = f"[{c['s']}] {c['t']}\n{c['x']}"
        if size + len(piece) > CONTEXT_CHARS and parts:
            break
        parts.append(piece)
        size += len(piece)
        used.append(c)
    messages = [{"role": "system", "content": SYSTEM.format(lang=LANG_NAME[data.lang], context="\n\n".join(parts))}]
    messages += [{"role": t.role, "content": t.content} for t in data.history[-6:]]
    messages.append({"role": "user", "content": data.question})
    answer, usage = await _complete(key, model, messages, MAX_TOKENS)
    cited = list(dict.fromkeys(re.findall(r"\[([0-9]+(?:\.[0-9]+)?|[A-E])\]", answer)))
    known = {c["s"]: c["t"] for c in used}
    secs = [s for s in cited if s in known] or ([] if cited else list(dict.fromkeys(c["s"] for c in used))[:3])
    sources = [_source(lang, s, known[s]) for s in secs]
    log.info("assistente: %s, %s, %s token", actor.username, model,
             (usage.get("prompt_tokens") or 0) + (usage.get("completion_tokens") or 0))
    return {"answer": answer, "found": True, "sources": sources, "model": model}
