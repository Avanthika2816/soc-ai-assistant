# SOC AI Assistant

A simple, terminal-based chatbot that helps beginners learn Security
Operations Center (SOC) fundamentals — SIEM, IDS/IPS, incident response,
common attacks, MITRE ATT&CK, SOC tools, and more.

It works **completely offline** using a built-in knowledge base (~26 core
topics). If you optionally set an `ANTHROPIC_API_KEY`, it will also answer
open-ended questions outside that knowledge base using the real Claude API.

---

## Files

```
soc_assistant/
├── soc_assistant.py   # the chatbot itself
├── requirements.txt   # dependencies
└── README.md           # this file
```

---

## 1. Setup on Kali Linux

Kali ships with Python 3, but `pip` installs system-wide packages are
often blocked (PEP 668). Easiest path: use a virtual environment.

```bash
# 1. Make sure python3 + venv are available (usually already on Kali)
sudo apt update
sudo apt install -y python3 python3-venv python3-pip

# 2. Go into the project folder (wherever you saved the files)
cd soc_assistant

# 3. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

> If you don't want a venv and just want the quickest possible start,
> you can instead run:
> ```bash
> pip install colorama --break-system-packages
> ```
> The assistant works even with **zero** dependencies installed — it just
> won't have colored text without `colorama`.

---

## 2. Run it

```bash
python3 soc_assistant.py
```

You'll see a banner and a `You >` prompt. Try asking things like:

```
You > what is a SIEM?
You > difference between IDS and IPS
You > explain the incident response lifecycle
You > what tools do SOC analysts use?
You > quiz
```

### Built-in commands

| Command       | What it does                                   |
|---------------|-------------------------------------------------|
| `help`        | shows usage help                                 |
| `list`        | lists every topic in the knowledge base          |
| `quiz`        | runs a quick 5-question self-test                |
| `clear`       | clears the screen                                |
| `exit`/`quit` | leaves the assistant                             |

---

## 3. (Optional) Enable live AI answers for anything else

The built-in knowledge base covers the SOC fundamentals a newbie needs,
but if someone asks something outside it (e.g. "explain a specific CVE"),
you can let the assistant call the real Claude API instead of just saying
"I don't know."

```bash
export ANTHROPIC_API_KEY="your-key-here"
python3 soc_assistant.py
```

Get a key at https://console.anthropic.com. Without this variable set,
the assistant simply runs in fully offline mode — nothing breaks.

---

## 4. How the matching works (in short)

1. It first checks if any keyword from the knowledge base appears
   directly in your question (e.g. "siem" in "what is a siem").
2. If not, it fuzzy-matches individual words against known keywords
   (handles typos, e.g. "fierwall").
3. If still nothing, it fuzzy-matches your whole question.
4. If nothing matches at all, and `ANTHROPIC_API_KEY` is set, it asks
   Claude directly. Otherwise it tells you honestly that it doesn't know.

---

## 5. Extending it

All the knowledge lives in the `KB` dictionary near the top of
`soc_assistant.py`. To add a new topic, just add a new entry:

```python
"new_topic": {
    "keywords": ["some term", "another way to say it"],
    "answer": "Your explanation here.",
},
```

No other code changes needed — matching and quiz mode pick it up
automatically.

---

## Notes

- This tool is purely **educational** — it explains concepts, it doesn't
  scan networks, run exploits, or touch live systems.
- Tested on Python 3.12 (Kali's default Python 3 works fine too).

