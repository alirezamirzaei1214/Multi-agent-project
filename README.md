# 🤖 Multi-Agent Research & Reporting System

A production-style **multi-agent AI system** that turns any topic into a sourced, reviewed research report — fully automated.

**🔗 Live Demo (try it now):** [multi-agent-project.streamlit.app](https://multi-agent-project.streamlit.app/)

---

## 🎬 Demo

> 💡 **How to add your own screenshots/video to this section:**
> 1. Take a screenshot → save as `docs/screenshot_app.png` in the repo
> 2. Record a short video (e.g. with Xbox Game Bar: `Win+G`, or OBS) → save as `docs/demo.mp4`
> 3. Commit & push. Then replace the lines below with:
>
> `![App screenshot](docs/screenshot_app.png)`
>
> For video, GitHub doesn't play `.mp4` in README — use one of these:
> - Upload the video to YouTube → put the link: `[▶ Watch demo](youtube-link)`
> - Or a GIF: `![demo](docs/demo.gif)` (GIFs do play in README)

---

## 🧠 Architecture

```
User topic
    │
    ▼
┌──────────────┐   3-6 sub-questions
│  🗺️ Planner   │──────────────►
└──────────────┘                │
                                ▼
┌──────────────┐   findings + sources
│ 🔍 Researcher │◄──────────────► web search (Wikipedia → Bing → DDG) + page reader
└──────────────┘
    │
    ▼
┌──────────────┐   contradictions, gaps, insights
│ 📊 Analyst    │
└──────────────┘
    │
    ▼
┌──────────────┐   Markdown report (Persian)
│  ✍️ Writer    │◄──── review loop (max 2 rounds)
└──────────────┘        │
                        ▼
┌──────────────┐   approve / issues
│ 🔎 Reviewer   │
└──────────────┘
    │
    ▼
Final report (.md) + SQLite memory + Streamlit UI
```

**Key design decisions:**
- **Prompts live in `.md` files** (`prompts/*.md`) — agents' behavior is editable without touching code
- **Tool registry** — every tool (web search, page reader, calculator, KB search) is registered centrally and exposed to agents through one interface
- **Memory (SQLite)** — repeated topics are served instantly from cache; broken cached reports are auto-detected and re-researched
- **RAG on local docs** — a lightweight inverted-index store (`rag/`), no heavy vector DB dependency
- **Guardrails** — input filter (prompt-injection patterns) + output checks (no fake links, no raw JSON leaks)
- **Resilience** — auto-retry on model timeouts, robust JSON parser that repairs truncated model outputs

---

## ✨ Features

- 5 cooperating agents with separate prompts and responsibilities
- Review loop: the Writer revises until the Reviewer approves (or max rounds)
- Every claim in the report is backed by a cited source
- Analyst section: contradictions, research gaps, synthesized insights
- Memory: instant results for previously researched topics
- Local knowledge base (RAG) search as an agent tool
- Guardrails on both input and output
- Web UI (Streamlit) with live agent progress + downloadable report
- CLI mode too: `python main.py "topic"`

## 🛠 Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.12 |
| LLM | OpenAI-compatible API (any provider) |
| Agents | Custom lightweight framework (no heavy frameworks — full control) |
| Data | Pydantic schemas, SQLite memory, JSON tool registry |
| Search | Wikipedia API, Bing, DuckDuckGo (multi-engine fallback) |
| RAG | Inverted-index store (pure Python) |
| UI | Streamlit |
| Quality | Retry logic, truncated-JSON repair, guardrails, smoke tests |

## 🚀 Run Locally

```bash
git clone https://github.com/YOUR_USERNAME/multi-agent-project.git
cd multi-agent-project

python -m venv venv
.\venv\Scripts\activate        # Windows  (Linux/macOS: source venv/bin/activate)

pip install -r requirements.txt

copy .env.example .env         # then put your API key inside .env

streamlit run ui/app.py        # web UI
# or
python main.py "Quantum Computing"   # CLI
```

## 📁 Project Structure

```
multi_agent_system/
├── config.py            # all settings in one place
├── llm.py               # single LLM gateway (retry + robust JSON parsing)
├── schemas.py           # shared data contracts (Pydantic)
├── orchestrator.py      # pipeline manager (5 stages + review loop)
├── main.py              # CLI entry point
├── memory.py            # SQLite report cache
├── agents/              # planner, researcher, analyst, writer, reviewer + base
├── prompts/             # editable markdown instructions per agent
├── tools/               # web_search, page_reader, calculator, kb_search, registry
├── rag/                 # local docs ingest → store → retrieve
├── guardrails/          # input_checks, output_checks
├── tests/               # smoke tests per stage
├── ui/                  # Streamlit web app
└── outputs/             # generated reports
```

## 🧪 What I Learned / Debugged

Building this meant solving real-world problems:

- Search-engine redirects (Bing base64 link decoding), engine fallbacks and rate limits (429 → custom User-Agent)
- LLM output is unreliable: wrapped JSON, raw strings instead of objects, truncated responses (`finish_reason: length`) → wrote a parser that repairs truncated JSON
- Free-tier APIs are slow → automatic retries with backoff
- Cache poisoning → health-checks on cached reports
- Persian/RTL + copy-paste issues breaking string literals → switched critical files to ASCII-only comments

---

## 👤 Author

Built as a portfolio project to demonstrate: multi-agent orchestration, prompt engineering, RAG, guardrails, observability mindset and real debugging skills.

⭐ Star the repo if you find it useful!
