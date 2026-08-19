# cliphist 📋
![CI](https://github.com/realMNohgee/cliphist/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Clipboard history tracker for macOS.** Zero dependencies, pure Python stdlib.

> Part of the **Trust & Reliability Layer for Agentic AI**

## Why it exists
macOS has no built-in clipboard history. `cliphist` watches your clipboard, stores every change as a timestamped JSONL log, and lets you search, list, and retrieve past entries — great for both human users and agentic workflows that need to track what was copied.

## One tool, many domains

| Domain | What cliphist does |
|---|---|
| **Productivity** | Never lose a copy again — searchable history |
| **Agentic AI** | LLM agents can audit what was copied/pasted |
| **Forensics** | Track clipboard activity over time |
| **Development** | Recover code snippets you copied hours ago |
| **macOS power users** | The clipboard history Apple never built |

## Install

```bash
git clone git@github.com:realMNohgee/cliphist.git
cd cliphist
python3 cliphist.py --help
```

> **Note:** macOS only. Requires `pbpaste` (built-in).

## Quick start

```bash
# Start watching clipboard (Ctrl+C to stop)
python3 cliphist.py watch

# List recent entries
python3 cliphist.py list --limit 10

# Search history
python3 cliphist.py search "error"

# Get a specific entry
python3 cliphist.py get 3

# Clear history
python3 cliphist.py clear
```

## License

MIT — see [LICENSE](LICENSE).

---
🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
