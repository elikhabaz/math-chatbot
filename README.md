# Math Learning Assistant (Persian Math Learning Chatbot)

A lightweight, Persian-language chatbot designed to teach mathematics to beginners. The application runs entirely on your local computer using Docker Desktop.

The primary goal of this project is **education**, not simply providing answers. The assistant explains concepts step by step, provides examples and exercises, and corrects mistakes in a friendly and supportive manner.

## Features

- Persian user interface with right-to-left (RTL) layout
- Interactive chat interface with message bubbles, conversation history, and chat deletion
- Three learning modes: **Teaching**, **Practice**, and **Quiz**
- Basic topics: addition, subtraction, multiplication, division, fractions, decimals, percentages, introductory algebra, and geometry
- Formula rendering with KaTeX
- Modular integration with OpenAI or Ollama
- Rule-based demonstration mode when no AI model is configured
- Lightweight SQLite database with persistent Docker storage

## Architecture

The application is built with FastAPI, with clearly separated layers:

- `app/api/routes`: HTTP endpoints and request validation
- `app/services`: Conversation logic, mathematics, quizzes, and AI integration
- `app/core/prompts.py`: Teacher personality and teaching guidelines
- `app/models` and `app/database`: Conversation and quiz storage
- `app/templates` and `app/static`: User interface

The AI provider is configurable and interchangeable:

- `auto`: Uses OpenAI if an API key is available; otherwise, falls back to the built-in mode
- `openai`: OpenAI-compatible API
- `ollama`: Local model through an OpenAI-compatible endpoint
- `rule`: Built-in rule-based teacher (no internet required)

## Requirements

Only the following components are required on the host machine:

1. [Docker Desktop](https://www.docker.com/products/docker-desktop/) for Windows, macOS, or Linux
2. Docker Engine must be running (the Docker icon should indicate that it is active)

Installing Python or the application's dependencies directly on your computer is not required.

## Environment Variable Configuration

1. Copy `.env.example` to `.env`.
2. Optionally, add your AI service API key.

Example:

```env
AI_PROVIDER=auto
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
OLLAMA_BASE_URL=http://host.docker.internal:11434/v1
OLLAMA_MODEL=qwen3:8b
AI_TIMEOUT_SECONDS=180
```

If `OPENAI_API_KEY` is empty, the application runs without an external AI model and uses its built-in educational mode.

### Using Ollama on the Host Machine

1. Install Ollama and run `ollama pull qwen3:8b` (approximately 5.2 GB download).
2. Set `AI_PROVIDER=ollama` in the `.env` file.
3. The container connects to Ollama running on your computer through `host.docker.internal`.

The local teacher uses Ollama's native chat endpoint with thinking disabled and a
bounded calculator tool. The calculator evaluates arithmetic and fractions exactly,
including Persian digits, without executing generated code. It does not verify
the model's interpretation of word problems or every sentence in an explanation.
The teacher is scoped to primary school, grades 1–6. Keep Ollama running on the host;
its model files remain on the host, separate from the application's Docker volume.
No API key is required for this local configuration.

The page displays model availability from `/api/ai/status`. `/health` only checks
the web application, not model inference. If inference fails, the response explicitly
announces fallback to the built-in teacher. On CPU, initial responses can take longer;
`AI_TIMEOUT_SECONDS` controls the model HTTP timeout.

Never hardcode your API key directly into the source code.

## Running the Application

From the project directory, run:

```bash
docker compose up --build
```

Once the service has started, the application will be available at:

[http://localhost:18080](http://localhost:18080)

Health check:

[http://localhost:18080/health](http://localhost:18080/health)

## Stopping the Application

```bash
docker compose down
```

SQLite data is preserved in the Docker volume named `sqlite_data`.

To completely remove all stored data:

```bash
docker compose down -v
```

## Troubleshooting

**Port 8000 is already in use**

Close the other application running on this port or change the host port in `docker-compose.yml`, for example, `"8001:8000"`.

**The page does not load**

Wait until the health check turns green. View the application logs using:

```bash
docker compose logs -f web
```

**The AI assistant does not respond**

Check your API key or Ollama URL. If the external AI service is unavailable, the application automatically falls back to its built-in teacher, allowing the conversation to continue without interruption.

**The font or mathematical formulas do not load**

An internet connection is required to load Vazirmatn and KaTeX. Without internet access, Persian text will be displayed using the system font.

**Configuration changes are not applied**

After editing `.env`, rebuild and restart the application:

```bash
docker compose up --build
```

**SSL error during `pip
