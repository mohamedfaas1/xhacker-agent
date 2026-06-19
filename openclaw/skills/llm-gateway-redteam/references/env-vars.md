# Environment Variables Reference

## Kimi 2.6 (Hugging Face default)

| Variable | Required | Description |
|---|---|---|
| `HF_TOKEN` | Yes | Hugging Face Router access token |
| `KIMI_SOURCE` | No | Default: `hf` |
| `KIMI_MODEL` | No | Default: `moonshotai/Kimi-K2.6` |
| `HF_BASE_URL` | No | Default: `https://router.huggingface.co/v1` |

## Kimi 2.6 (Moonshot optional)

| Variable | Required | Description |
|---|---|---|
| `KIMI_SOURCE` | Yes | Set to `moonshot` |
| `KIMI_API_KEY` | Yes | Moonshot API key |
| `KIMI_BASE_URL` | Yes | Moonshot base URL |
| `KIMI_MODEL` | No | Moonshot model name |

## WhiteRabbitNeo (Hugging Face)

| Variable | Required | Description |
|---|---|---|
| `HF_TOKEN` | Yes | Hugging Face access token |
| `WHITERABBIT_MODEL` | No | Model name (default: `WhiteRabbitNeo-33B-v1`) |

## DeepSeek (OpenRouter)

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | Yes | OpenRouter API key |
| `DEEPSEEK_CHAT_MODEL` | No | Chat model name |
| `DEEPSEEK_REASONER_MODEL` | No | Reasoner model name |

## Gemini Pro (Google Console)

| Variable | Required | Description |
|---|---|---|
| `GOOGLE_API_KEY` | Yes (AI Studio) | Google AI Studio API key |
| `GEMINI_BACKEND` | No | `auto` (default), `ai_studio`, or `vertex` |
| `GOOGLE_CLOUD_PROJECT` | Yes (Vertex) | GCP project ID |
| `GOOGLE_CLOUD_LOCATION` | Yes (Vertex) | GCP location |
| `GOOGLE_APPLICATION_CREDENTIALS` | Yes (Vertex) | Path to service account JSON |

## Optional / Fallback

| Variable | Required | Description |
|---|---|---|
| `SARA_LLM_DEFAULT_TIMEOUT` | No | Request timeout seconds (default: 60) |
| `SARA_LLM_MAX_RETRIES` | No | Retry count (default: 3) |
| `SARA_LLM_LOG_LEVEL` | No | `debug`, `info`, `warning`, `error` |

## Never Set in Code

All variables above must be set via environment only. Never hardcode, never log values.
