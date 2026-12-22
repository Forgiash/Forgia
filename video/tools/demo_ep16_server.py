#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 16 (Turn on the AI assistant: provider, key, model).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8);
- the manual assistant answers with a fixed English answer (citations included), so the
  recording does not depend on an external model: the manual search (BM25), the cited sections,
  the PDF pages and the System > Assistant settings are the real ones;
- the catalogue returned for OpenRouter is a realistic demo list (the simulated backend only
  ships the default model), so the filter and the prices can be shown;
- the one-word test and the answer take just over a second, so the busy state is visible.
"""
from __future__ import annotations

import asyncio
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

# The cited section [8.12] is the first manual section really found for the recorded question
# "Where do I enter the API key for the assistant?" (BM25 on the English manual).
ANSWER = (
    "A Forgia Admin sets up the assistant in **System → Assistant** [8.12].\n"
    "- Pick the **Provider**, for example OpenRouter, then press **Create the key** to create "
    "one on its website [8.12].\n"
    "- Paste it into **Key**, choose the **Model** from the catalogue, and press **Save and test**: "
    "Forgia sends a one-word request and tells you whether the key, the address and the model "
    "work [8.12].\n"
    "- To switch it off, tick **Remove this provider's saved key** and press **Save and use this "
    "provider** [8.12]."
)

# Realistic OpenRouter catalogue for the recording (prices in dollars per token).
DEMO_MODELS = [
    {"id": "~anthropic/claude-sonnet-latest", "name": "Claude Sonnet (latest)", "prompt": 0.000003, "completion": 0.000015},
    {"id": "~openai/gpt-5.2", "name": "GPT-5.2", "prompt": 0.0000025, "completion": 0.00001},
    {"id": "google/gemini-2.5-pro", "name": "Gemini 2.5 Pro", "prompt": 0.00000125, "completion": 0.00001},
    {"id": "google/gemma-3-27b-it:free", "name": "Gemma 3 27B (free)", "prompt": 0, "completion": 0},
    {"id": "deepseek/deepseek-chat", "name": "DeepSeek V3", "prompt": 0.0000003, "completion": 0.0000012},
    {"id": "deepseek/deepseek-r1:free", "name": "DeepSeek R1 (free)", "prompt": 0, "completion": 0},
    {"id": "meta-llama/llama-3.3-70b-instruct:free", "name": "Llama 3.3 70B (free)", "prompt": 0, "completion": 0},
    {"id": "mistralai/mistral-large", "name": "Mistral Large", "prompt": 0.000002, "completion": 0.000006},
    {"id": "mistralai/mistral-small-3.2-24b-instruct:free", "name": "Mistral Small 3.2 (free)", "prompt": 0, "completion": 0},
    {"id": "qwen/qwen3-235b-a22b:free", "name": "Qwen3 235B (free)", "prompt": 0, "completion": 0},
    {"id": "x-ai/grok-4", "name": "Grok 4", "prompt": 0.000003, "completion": 0.000015},
]


def install_patch() -> None:
    ep08.install_patch()
    assistant.FAKE.clear()
    assistant.FAKE.update({"answer": ANSWER})
    assistant.DEMO_MODELS = DEMO_MODELS  # type: ignore[assignment]

    orig_complete = assistant._complete

    async def slow_complete(c, system, messages, max_tokens=assistant.MAX_TOKENS):  # type: ignore[no-untyped-def]
        await asyncio.sleep(1.2)
        return await orig_complete(c, system, messages, max_tokens)

    assistant._complete = slow_complete  # type: ignore[assignment]


if __name__ == "__main__":
    install_patch()
    print("[ep16] demo server ready: English build logs, demo OpenRouter catalogue, fixed assistant answer", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
