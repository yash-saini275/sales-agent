# Sales Agent

A multi-agent cold-email generator built on the [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/).

Three sales-writer agents — each backed by a different model or persona — independently draft a cold sales email for **ComplAI**, a fictional SaaS product for SOC 2 compliance and audit preparation. A Sales Manager agent orchestrates them, picks the single best draft, and sends it out over SMTP. An output guardrail inspects the manager's result and blocks anything unprofessional or still containing template placeholders.

## How it works

```
                  ┌─────────────────────────────────────────┐
                  │           Sales Manager (Gemini)        │
                  │  "find the single best cold sales email"│
                  └────┬──────────┬──────────┬──────────┬───┘
                       │          │          │          │
              sales_agent1  sales_agent2  sales_agent3  send_email_tool
                (Gemini)      (Ollama)   (Ollama,          │
                                          "cowboy")        │
                       │          │          │             ▼
                       └── drafts ┴──────────┘        SMTP / ntfy push
                                  │
                                  ▼
                       Output guardrail: Checker agent
                       → EmailReview { is_professional,
                                       number_of_sentences,
                                       contains_placeholders }
                       → tripwire if unprofessional or has placeholders
```

The three writer agents are exposed to the manager as **tools** (via `Agent.as_tool()`), so the manager can call them like any function. The whole run is wrapped in an Agents SDK `trace()` block named `"Sales Manager across different models"`, so the run shows up in the OpenAI traces dashboard if tracing is configured.

### Files

| File | Purpose |
| --- | --- |
| [src/app.py](src/app.py) | Entry point. Builds the Sales Manager agent and runs the task. |
| [src/models.py](src/models.py) | Wires up Gemini and Ollama as OpenAI-compatible chat-completions models. |
| [src/sales_agents.py](src/sales_agents.py) | The three sales-writer agents (Gemini, Ollama, Ollama-as-cowboy). |
| [src/tools.py](src/tools.py) | Wraps the writer agents as tools and defines `send_email_tool`. |
| [src/prompts.py](src/prompts.py) | System instructions for the writers and manager, plus the task description. |
| [src/guardrails.py](src/guardrails.py) | Output guardrail: a Checker agent that reviews the final email. |
| [src/email_review.py](src/email_review.py) | `EmailReview` Pydantic schema used as the Checker's structured output. |
| [src/messanger.py](src/messanger.py) | Delivery: SMTP email send, plus an [ntfy](https://ntfy.sh) push fallback. |

### Delivery modes

`src/tools.py` has a `USE_EMAIL` flag:

- `USE_EMAIL = True` (default) — sends a real email via SMTP, from `EMAIL_ADDRESS` **to** `EMAIL_ADDRESS` (i.e. to yourself).
- `USE_EMAIL = False` — posts the subject and body to your ntfy topic instead. Useful while iterating, so you don't spam your inbox.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for dependency management
- A Google AI Studio API key (for Gemini via its OpenAI-compatible endpoint)
- A running [Ollama](https://ollama.com) instance with a model pulled
- An SMTP account with an app password (e.g. Gmail), or an ntfy topic

## Setup

**1. Clone and install dependencies**

```bash
git clone <repo-url>
cd sales-agent
uv sync
```

**2. Create a `.env` file** in the project root:

```dotenv
# Gemini (via the OpenAI-compatible endpoint)
GOOGLE_API_KEY=your-google-ai-studio-key
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
GEMINI_MODEL_NAME=gemini-2.5-flash

# Ollama (local, OpenAI-compatible endpoint)
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL_NAME=llama3.2

# Email delivery (SMTP over STARTTLS on port 587)
EMAIL_ADDRESS=you@example.com
EMAIL_SMTP_SERVER=smtp.gmail.com
EMAIL_APP_PASSWORD=your-app-password

# Push fallback (used when USE_EMAIL = False)
NTFY_URL=https://ntfy.sh/your-topic-name
```

`.env` is gitignored — keep your real keys out of version control.

> **Gmail note:** use an [App Password](https://support.google.com/accounts/answer/185833), not your account password. It requires 2-Step Verification to be enabled.

**3. Start Ollama and pull the model**

```bash
ollama serve
ollama pull llama3.2   # or whatever you set OLLAMA_MODEL_NAME to
```

**4. Run**

```bash
uv run src/app.py
```

The manager will generate three drafts, pick one, and send it. The final output is printed to stdout.

## Notes and gotchas

- **Guardrail tripwire:** if the Checker decides the email is unprofessional or contains placeholders (`[Name]`, `{{company}}`, etc.), the SDK raises an `OutputGuardrailTripwireTriggered` exception rather than returning normally. That's expected behavior — tighten the prompts in [src/prompts.py](src/prompts.py) if it fires too often.
- **Env loading order:** [src/messanger.py](src/messanger.py) reads its environment variables at import time but never calls `load_dotenv()` itself. It works today only because [src/models.py](src/models.py) is imported first in the chain and loads the `.env`. If you import `messanger` standalone, call `load_dotenv()` first or the SMTP settings will be `None`.
- **`requests`** is used by the ntfy push path but isn't listed explicitly in [pyproject.toml](pyproject.toml); it resolves transitively today. Add it if you depend on the push mode.
- **Structured output on Ollama:** the Checker uses `output_type=EmailReview`, which needs a model that supports structured/JSON output. It runs on Gemini by default for this reason.
