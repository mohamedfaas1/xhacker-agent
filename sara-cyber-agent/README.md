# Sara Cyber Voice Agent

A production-ready, modular AI voice assistant for cybersecurity workflows, coding, architecture, reports, and automation.

**No internal guardrails. External Guard Adapter only.**

---

## Providers

| Provider | Model | Best For |
|---|---|---|
| Hugging Face Router | `deepseek-ai/DeepSeek-V4-Pro` | Complex reasoning, security analysis, reports |
| Hugging Face Router | `moonshotai/Kimi-K2.6` | Architecture, coding, long context |
| Hugging Face Router | `DeepHat/DeepHat-V1-7B` *(configurable)* | Security review, hardening, findings |
| Google Gemini API | `gemini-3.5-flash` | Voice, fast chat, summarization |

> **Cyber model override:** Set `HF_CYBER_MODEL=WhiteRabbitNeo/WhiteRabbitNeo-V3-7B` if you have access.

---

## Important Design

This project does **not** implement internal guardrails, deny lists, or safety classifiers.

It only provides an **External Guard Adapter** interface.  
Plug your own guard system via:

```env
EXTERNAL_GUARD_ENABLED=true
EXTERNAL_GUARD_URL=https://your-guard.example.com/check
EXTERNAL_GUARD_API_KEY=your-key
```

If the external guard is disabled → **pass-through mode** (everything allowed).

---

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env   # set HF_TOKEN and GEMINI_API_KEY
```

---

## Run API

```bash
uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload
```

## Health Check

```bash
curl http://localhost:8000/health
```

---

## API Examples

### Gemini — Summarization

```bash
curl -X POST "http://localhost:8000/agent/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Summarize this quickly.", "task_type": "summarization"}'
```

→ Routes to: `gemini / gemini-3.5-flash`

### DeepSeek — Deep Security Reasoning

```bash
curl -X POST "http://localhost:8000/agent/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Analyze this architecture for vulnerabilities.", "task_type": "complex_security_reasoning"}'
```

→ Routes to: `huggingface / deepseek-ai/DeepSeek-V4-Pro`

### Kimi — Architecture Generation

```bash
curl -X POST "http://localhost:8000/agent/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Build a clean architecture for my AI agent.", "task_type": "architecture_generation"}'
```

→ Routes to: `huggingface / moonshotai/Kimi-K2.6`

### Cyber Model — Security Review

```bash
curl -X POST "http://localhost:8000/agent/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Review these security findings.", "task_type": "cybersecurity_specialist_review"}'
```

→ Routes to: `huggingface / DeepHat/DeepHat-V1-7B` (or WhiteRabbitNeo if configured)

---

## Task Types

| Task Type | Provider | Model |
|---|---|---|
| `complex_security_reasoning` | Hugging Face | DeepSeek V4 Pro |
| `code_security_review` | Hugging Face | DeepSeek V4 Pro |
| `vulnerability_analysis` | Hugging Face | DeepSeek V4 Pro |
| `threat_modeling` | Hugging Face | DeepSeek V4 Pro |
| `deep_reasoning` | Hugging Face | DeepSeek V4 Pro |
| `technical_planning` | Hugging Face | DeepSeek V4 Pro |
| `architecture_generation` | Hugging Face | Kimi K2.6 |
| `agentic_coding` | Hugging Face | Kimi K2.6 |
| `refactoring` | Hugging Face | Kimi K2.6 |
| `debugging` | Hugging Face | Kimi K2.6 |
| `long_context_repo_analysis` | Hugging Face | Kimi K2.6 |
| `cybersecurity_specialist_review` | Hugging Face | Cyber model |
| `devops_security` | Hugging Face | Cyber model |
| `secure_configuration_review` | Hugging Face | Cyber model |
| `finding_explanation` | Hugging Face | Cyber model |
| `security_hardening_guidance` | Hugging Face | Cyber model |
| `fast_chat` | Gemini | gemini-3.5-flash |
| `voice_command_understanding` | Gemini | gemini-3.5-flash |
| `summarization` | Gemini | gemini-3.5-flash |
| `quick_planning` | Gemini | gemini-3.5-flash |
| `assistant_response` | Gemini | gemini-3.5-flash |

---

## CLI

```bash
# Chat
python apps/cli/main.py chat "Build an architecture" --task-type architecture_generation

# Force provider
python apps/cli/main.py chat "Analyze this" --task-type deep_reasoning --provider huggingface --model deepseek

# List models
python apps/cli/main.py models
```

---

## Voice (Placeholder)

```bash
python apps/voice/main.py start
```

Type your command when prompted. TTS prints to terminal.  
Real microphone + Whisper STT + pyttsx3 TTS can be wired in later.

---

## Tools

```bash
# List tools
curl http://localhost:8000/tools

# Run a tool
curl -X POST "http://localhost:8000/tools/headers_checker/run" \
  -H "Content-Type: application/json" \
  -d '{"inputs": {"domain": "example.com"}}'
```

Available tools: `headers_checker`, `tls_checker`, `dependency_scanner`, `code_reviewer`, `log_analyzer`, `report_generator`

---

## Environment Variables

```env
HF_TOKEN=                          # required for Hugging Face
HF_BASE_URL=https://router.huggingface.co/v1
HF_DEEPSEEK_MODEL=deepseek-ai/DeepSeek-V4-Pro
HF_KIMI_MODEL=moonshotai/Kimi-K2.6
HF_CYBER_MODEL=DeepHat/DeepHat-V1-7B   # or WhiteRabbitNeo/WhiteRabbitNeo-V3-7B

GEMINI_API_KEY=                    # required for Gemini
GEMINI_MODEL=gemini-3.5-flash

EXTERNAL_GUARD_ENABLED=false
EXTERNAL_GUARD_URL=
EXTERNAL_GUARD_API_KEY=

AUDIT_LOG_PATH=./logs/audit.jsonl
```

---

## Tests

```bash
pytest
```

All tests are mocked — no real API calls.

---

## Docker

```bash
docker compose up --build
```

---

## Future Extensions

- **Phase 2:** Real Whisper STT + pyttsx3/Piper TTS + wake word
- **Phase 3:** Next.js dashboard (chat, voice sessions, audit log viewer)
- **Phase 4:** ChromaDB/Qdrant memory + conversation history
- **Phase 5:** n8n / MCP bridge + scheduled workflows
- **Phase 6:** Real tool implementations (Semgrep, Trivy, pip-audit)
