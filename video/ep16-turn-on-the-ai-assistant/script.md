# Forgia Tutorial — Episode 16: Turn on the AI assistant — provider, key and model

- **Video**: `ep16-turn-on-the-ai-assistant.mp4` — 1600×900, 30 fps, H.264 + AAC, 1:47, ~5,6 MB
- **Subtitles** (14 cues each, `tools/make_srt_ep16.py`): `ep16-turn-on-the-ai-assistant.en.srt` (English), `.it.srt` (Italiano), `.fr.srt` (Français), `.es.srt` (Español) for YouTube; `.en/.it/.fr/.es.vtt` for the website player (published on `forgiash.com/video.html#ep16` with a subtitle language menu)
- **Thumbnail**: `thumbnail.png` (1280×720)
- **Voice**: `en-US-BrianNeural` (edge-tts, rate +3%)
- **Console language**: English · light theme (real Forgia console on `127.0.0.1:8000`, simulated runtime)
- **Source**: `tools/make_vo_ep16.py`, `tools/demo_ep16_server.py`, `tools/reset_ep16.py`, `tools/recorder/record_ep16.mjs`, `tools/assemble_ep16.py`, `tools/make_srt_ep16.py`

## Storyboard

| # | Time | Scene | On screen (real console recording) | Voice-over |
|---|---|---|---|---|
| 1 | 0:00 | Title card | "Turn on the AI. Ask your manual." + mock card (System → Assistant: Off → On; Provider: OpenRouter; Key: saved …1c3e; Model: claude-sonnet; Test: key + model work; Answer: cites [8.12]) | In this episode: how to turn on the AI assistant in Forgia, with the provider and the key you choose. |
| 2 | 0:06 | Title card (still) | Same title card | We'll create an API key, save it in System, Assistant, test it, ask a question from the console, and switch it off. |
| 3 | 0:14 | System → Assistant (off state) | Branch `main` (Production). Top bar: `?` without the speech bubble. **System** → tab **Assistant**: note on how the assistant works (only this manual, citations, only question/conversation/sections reach the model), red tag **Off** — *"choose a provider, its key and the model, then press Save"*; **Provider** `OpenRouter · in use`; description *"Hundreds of models from every provider… Free ones have :free in their name: type free in the catalogue filter. Create the key ↗"*; fields Key, API address `https://openrouter.ai/api/v1`, Model `~anthropic/claude-sonnet-latest` | The assistant is off until a Forgia Admin enables it: in the top bar open System, then choose the Assistant tab. |
| 4 | 0:20 | Choosing the provider | Provider select switched to **Anthropic (Claude)** (note *"Anthropic's own API: Claude models…"*, link *Create the key ↗*, Model `claude-opus-5-5`, catalogue waits for the key), then **OpenAI (ChatGPT)**, then back to **OpenRouter** (note with `:free` models, catalogue of 11 models with prices per million tokens: Claude Sonnet latest $3.0/$15.0, DeepSeek V3, DeepSeek R1 (free), Gemini 2.5 Pro, Gemma 3 27B (free), Llama 3.3 70B (free), Mistral Large, Mistral Small 3.2 (free), GPT-5.2, Qwen3 235B (free), Grok 4) | Pick the provider: OpenRouter, with one key for hundreds of models, Anthropic, OpenAI, Google Gemini, DeepSeek, OpenCode, or any OpenAI-compatible service. |
| 5 | 0:32 | Create the key, paste it | Cursor on **Create the key ↗** (opens the provider's website: in this recording it is not clicked), then click **Key** and type the demo key (masked as dots) | Press Create the key to open the provider's website and create yours, then paste it into the Key field. |
| 6 | 0:38 | Choosing the model | Catalogue: type **free** in *Filter by name* → 5 of 11 models remain (Gemma 3 27B, Llama 3.3 70B, Mistral Small 3.2, Qwen3 235B, DeepSeek R1 — all `· free`); pick `qwen/qwen3-235b-a22b:free` (Model updates); clear the filter (11 of 11 models), pick `Claude Sonnet (latest) — ~anthropic/claude-sonnet-latest · $3.0 / $15.0`; note *"For reliable answers pick a model that follows instructions well…"* | Choose the model from the catalogue: type free to see the free ones, or keep the default, Claude Sonnet latest on OpenRouter. |
| 7 | 0:44 | Save and test → On | **Save and test** → busy for a moment → toast **"key and model work"**; the page refreshes: green tag **On** `OpenRouter · ~anthropic/claude-sonnet-latest`, Provider `OpenRouter · key saved · in use`, Key placeholder *"already saved (…1c3e): leave empty to keep it"*, checkbox *Remove this provider's saved key*; the speech-bubble button appears in the top bar next to `?` | Press Save and test: Forgia sends a one-word request and tells you if the key, the address and the model work; the status turns On and the assistant button appears. |
| 8 | 0:55 | Ask the manual from the console | Top bar: click the **speech bubble** → dialog **Manual assistant** (*"Answers only from the Forgia manual · ~anthropic/claude-sonnet-latest"*, buttons `?`, `New conversation`, `Close`), greeting *"Hi! I answer questions about Forgia using only its manual…"*; type *"Where do I enter the API key for the assistant?"*, press **Ask**: *"Searching the manual…"* then the answer | Now the speech bubble next to the question mark is there for every user: click it and ask a question in plain language. |
| 9 | 1:01 | The answer and its citations | Answer in plain English: *"A Forgia Admin sets up the assistant in **System → Assistant** [8.12]"*, then three bullets: pick the provider and **Create the key** [8.12]; paste it into **Key**, choose the **Model** and press **Save and test** [8.12]; to switch it off tick **Remove this provider's saved key** and press **Save and use this provider** [8.12]; chip **"In the manual: 8.12 Manual assistant · pp. 49–50"** | The assistant searches the manual, sends the model only the closest sections, and answers in the console's language with a citation after each sentence. |
| 10 | 1:10 | Click a citation → PDF | Click a `[8.12]` citation → dialog **Manual** (*"8.12 Manual assistant · pages 49–50"*) with the PDF open on page 49/64, section **8.12 Manual assistant** visible; hovering the page and the title | Click a citation to open the PDF at the right page: it answers only from the manual, and never sees projects, logs or databases. |
| 11 | 1:19 | Switch it off | **System** → **Assistant** (now green tag **On**); scroll to the checkbox **Remove this provider's saved key**, tick it, scroll to **Save and use this provider** and click → toast **"Saved"**, page refreshes: red tag **Off**, empty Key field, no checkbox | To switch it off, tick Remove this provider's saved key and save: the assistant turns off and the bubble disappears. |
| 12 | 1:26 | Off state and providers | Hover on the **Off** tag, the note *"choose a provider, its key and the model, then press Save"*, the Provider select (`OpenRouter · in use`), the bottom note *"Each provider keeps its own key: you can save several and switch between them without typing them again. The provider in use answers. Keys are never shown."*; cursor to the top bar where the speech bubble is gone | Each provider keeps its own key and model, so you can try another one and come back without typing the key again. |
| 13 | 1:33 | End card | "Turned on. Asked. Answered." + cards: *Get started* `forgiash.com/en/install.html`, *All tutorials* `forgiash.com/video.html`, *Source code* `github.com/Forgiash/Forgia` | One key, the manual at hand, and answers you can check: that's the AI assistant in Forgia. |
| 14 | 1:38 | End card (same) | Same end card | Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com. |

Demo data note: the whole video is the real Forgia console (English UI, light theme). `tools/demo_ep16_server.py` runs the real backend in simulated mode and, for the recording only, translates the build log lines into English (as in Episode 8), returns a fixed English answer with citations for the manual assistant (the manual search BM25, the cited sections, the pages and the PDF are the real ones), replaces the one-model demo catalogue of the simulated backend with a realistic OpenRouter list (model names and prices are demo data) so the filter and prices can be shown, and makes the one-word test and the answer take just over a second so the busy state is visible. The API key, providers' links, models and prices shown are demo values: no real provider is called. `tools/reset_ep16.py` creates `acme-erp` (Odoo 19.0 Community, `acme/odoo-addons`) with `main` (production), `staging/invoicing` (staging) and `feature/invoicing` (development), clears the assistant settings (the assistant starts **Off**), clears the audit log, creates the admin user `demo` (session token in `_work/ep16_session_token.txt`) and writes ids to `_work/ep16_demo.json`.

---

## YouTube metadata (English)

**Title**
```
How to turn on the AI assistant in Forgia: provider, API key and model (OpenRouter, free models) | Open source Odoo hosting
```

**Description**
```
In this sixteenth episode we turn on the manual assistant of Forgia, the AI that answers questions about Forgia using only its manual and cites the sections. It all starts from your own provider's key.

The assistant is off until a Forgia Admin enables it: in the top bar open System and choose the Assistant tab. Pick the provider: OpenRouter, with one key for hundreds of models, Anthropic, OpenAI, Google Gemini, DeepSeek, OpenCode, or any OpenAI-compatible service with its address. Press Create the key to open the provider's website and create your own, paste it into the Key field, then choose the model from the catalogue: type free to filter the free models (their name ends with :free), or keep the default, Claude Sonnet latest on OpenRouter. Press Save and test: Forgia sends a one-word request and tells you if the key, the address and the model work; the status turns On and the speech bubble appears next to the question mark for every user.

Then we ask a question from the console: "Where do I enter the API key for the assistant?". The assistant searches the manual, sends the model only the closest sections and answers in the console's language with a citation after each sentence. A click on a citation opens the PDF at the right page: the answer cites section 8.12 Manual assistant, pages 49-50. It answers only from the manual and never sees projects, branches, logs or databases; only the question, the current conversation and the manual sections reach the model.

Finally we switch it off: System, Assistant, tick Remove this provider's saved key and save. The assistant turns off and the bubble disappears. Each provider keeps its own key and model, so you can try another one and come back without typing the key again, and keys are never shown (only their last four characters).

Forgia is open source and 100% free Odoo hosting: production, staging and development from GitHub, backups, automatic HTTPS and a full API, on your own server or NAS.

⏱ Chapters
00:00 Intro
00:14 Turn on the assistant: provider, key and model
00:55 Ask the manual from the console
01:19 Switch it off and switch providers
01:33 Next steps

🔗 Links
Website: https://forgiash.com/en/
All tutorials: https://forgiash.com/en/videos.html
Installation guide: https://forgiash.com/en/install.html
Manual — 8.12 Manual assistant: https://forgiash.com/en/manual.html
Source code (GitHub): https://github.com/Forgiash/Forgia

🎬 Episode 1 — Install Forgia in 4 commands: https://forgiash.com/en/install.html#video
🎬 Episode 2 — Your first project and deploy from GitHub: https://forgiash.com/en/videos.html#ep02
🎬 Episode 3 — Backups and restore: https://forgiash.com/en/videos.html#ep03
🎬 Episode 4 — Odoo updates and version migration: https://forgiash.com/en/videos.html#ep04
🎬 Episode 5 — Public demo link for customers: https://forgiash.com/en/videos.html#ep05
🎬 Episode 6 — Monitoring and diagnostics: https://forgiash.com/en/videos.html#ep06
🎬 Episode 7 — Themes, roles and audit log: https://forgiash.com/en/videos.html#ep07
🎬 Episode 8 — Staging branches and Deploy to production: https://forgiash.com/en/videos.html#ep08
🎬 Episode 9 — JupyterLab editor and manual assistant: https://forgiash.com/en/videos.html#ep09
🎬 Episode 10 — Standby server and promote: https://forgiash.com/en/videos.html#ep10
🎬 Episode 11 — API and automation: https://forgiash.com/en/videos.html#ep11
🎬 Episode 12 — Forgia vs Odoo.sh: https://forgiash.com/en/videos.html#ep12
🎬 Episode 13 — Custom domains and HTTPS: https://forgiash.com/en/videos.html#ep13
🎬 Episode 14 — Forgia on a NAS / Docker Compose: https://forgiash.com/en/videos.html#ep14
🎬 Episode 15 — Advanced backups: S3/SFTP, retention and restore test: https://forgiash.com/en/videos.html#ep15

#Forgia #Odoo #OdooSh #selfhosted #opensource #AI #OpenRouter #LLM #OdooERP
```

**Tags**: Forgia, Odoo, Odoo.sh alternative, open source Odoo hosting, free Odoo hosting, self-hosted Odoo, AI assistant, manual assistant, OpenRouter, API key, free LLM models, OpenRouter free models, RAG, local LLM, Ollama, Odoo ERP

**Upload settings**
- Language: English · Subtitles: upload the four SRT files as separate tracks (`ep16-turn-on-the-ai-assistant.en.srt`, `.it.srt`, `.fr.srt`, `.es.srt`)
- Thumbnail: `thumbnail.png`
- Visibility: *Unlisted* first, then *Public*
- Playlist: "Forgia tutorials"

**Note for the description**: the console shown is the real Forgia application running locally in simulated mode with demo data: no real AI provider is called (the answer is a fixed text whose citations, sections and PDF pages come from the real manual search), the OpenRouter catalogue with model names and prices is demo data, and the API key shown is a demo value. The steps match `System → Assistant` in Forgia (manual section 8.12).
