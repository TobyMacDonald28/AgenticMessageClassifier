# Agentic Message Classifier

An LLM-powered notification router for WhatsApp, built in 24 hours for the **HackerRank Orchestrate** hackathon (August 2026). For every incoming message — text, image poster or voice note — it decides whether the user should be interrupted now (`notify`), shown it later (`digest`), or never see it (`mute`), and explains why.

The full challenge spec, input schema and allowed labels are in [`problem_statement.md`](./problem_statement.md).

---

## How It Works

Each message in `dataset/messages.csv` goes through a five-stage pipeline:

```text
messages.csv ──► load ──► normalise media ──► build context ──► LLM decision ──► output.csv
```

1. **Load** (`data_loader.py`) — Reads every dataset CSV once and turns it into lookup tables keyed by user, group, business and message ID. Message history is grouped per sender (the business ID for business chats, the user ID otherwise) and sorted by time.
2. **Normalise media** (`media.py`) — Text passes straight through. Images are base64-encoded and sent to a vision model on Groq (`qwen/qwen3.6-27b`), which describes the poster or screenshot's text and visual context in 2–3 sentences so the rest of the pipeline only ever deals with text.
3. **Build context** (`context_builder.py`, `context_class.py`) — Assembles everything the decision model needs into a single `MessageContext` prompt:
   - the recipient's 30-day engagement stats (opened, replied, dismissed, reported);
   - **business senders**: verified status, account age, recent report count, sending-domain age, and an explicit warning when the domain a sender uses doesn't match the business's official domain — a strong phishing signal;
   - **group chats**: group name and member count;
   - the sender's last 5 messages, each with how the user reacted to it;
   - the decisions already made for the same sender earlier in the run, so repeated messages are handled consistently.
4. **Decide** (`decision.py`) — Sends the context to `openai/gpt-oss-20b` on Groq using structured outputs: the response is forced to match a JSON schema generated from a Pydantic `Decision` model (`action`, `message_type`, `reason`, `confidence`, `evidence_message_ids`) and validated on the way back. Temperature is kept at 0.2 for consistency.
5. **Write** (`main.py`) — Runs the pipeline over every message, falls back to a zero-confidence `mute` if the decision call fails so no row goes missing, and writes `dataset/output.csv` in the exact column order the grader expects.

---

## 📁 Repository Layout

```text
.
├── code/
│   ├── main.py               # Entry point: runs the pipeline and writes output.csv
│   ├── config.py             # Dataset and output paths
│   ├── data_loader.py        # CSVs → lookup dictionaries
│   ├── media.py              # Image description (and voice-note transcription, WIP)
│   ├── context_builder.py    # Builds the per-message context
│   ├── context_class.py      # MessageContext dataclass and prompt template
│   ├── decision.py           # Structured-output LLM call and Decision schema
│   └── evaluation/           # Placeholder for an evaluation script
├── dataset/                  # Challenge data, media and output.csv (from HackerRank)
├── problem_statement.md      # Full challenge statement
└── requirements.txt
```

---

## 🛠️ Setup

Requires Python 3.10+ and a [Groq](https://console.groq.com) API key.

```bash
git clone https://github.com/TobyMacDonald28/AgenticMessageClassifier.git
cd AgenticMessageClassifier
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key_here" > .env   # .env is git-ignored
```

## 🏃‍♂️ Running

Run from the repository root (paths are resolved relative to it):

```bash
python code/main.py
```

Progress is printed per message, and predictions are written to `dataset/output.csv`. The copy committed there was generated before a fix to how past reactions are read into the prompt, so re-run the pipeline to refresh it.

---

## 🔭 Limitations & Next Steps

This was a 24-hour build, and a few parts of the spec are still open:

- **Voice notes** — The dataset marks them with `media_type = voice`, but the transcription branch checks for `voice_note`, so voice messages currently reach the model with no text. Wiring this to Groq's Whisper endpoint is the next fix.
- **Evidence IDs** — History is summarised without message IDs, so the model has nothing to cite and `evidence_message_ids` is always `none`. The spec also expects IDs separated by semicolons.
- **Label set** — `message_type` is a free string in the schema; restricting it to the 11 allowed values (`personal`, `urgent`, `event`, `payment`, `business_update`, `promotion`, `greeting`, `forward`, `spam`, `scam`, `unknown`) would stop the model inventing categories.
- **Do-not-disturb windows** — Each user has one in `users.csv`, but they aren't used yet.
- **Evaluation** — `code/evaluation/` is a stub; scoring predictions against the solved examples in `dataset/sample_messages.csv` would make prompt changes measurable.

---

## Acknowledgements

The challenge, dataset and media come from HackerRank's [Orchestrate starter repository](https://github.com/interviewstreet/hackerrank-orchestrate-august26), which this repo is forked from.
