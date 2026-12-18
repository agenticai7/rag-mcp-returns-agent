# Installation Guide

## 1. Check your system

### Platform requirements

| Platform | Supported | Notes |
|---|---|---|
| macOS | Yes, Apple Silicon (M1+) and Intel | Use a recent macOS version that Docker Desktop supports |
| Linux | Yes, 64-bit (Ubuntu 22.04+ or similar) | Docker Engine with the Compose plugin also works instead of Docker Desktop |
| Windows | Yes, 10/11 64-bit with **WSL 2** | Run every command inside the WSL (Ubuntu) terminal, not PowerShell |

### Hardware

| Resource | Minimum | Recommended | Why |
|---|---|---|---|
| RAM | 8 GB | 16 GB | Mostly MySQL in Docker |
| Free disk | 3 GB | 5 GB | Docker images (~1.5 GB) + Python packages (~0.5 GB) |
| CPU | Any 64-bit, 4 cores | — | No GPU needed |
| Internet | Needed | — | Setup downloads images and packages; Gemini needs it at run time |
| Free ports | 3306, 5050 | — | MySQL and the MCP server |

### Prerequisites

| Tool | Version | Get it from | Check it works |
|---|---|---|---|
| Python | 3.10 or newer | python.org | `python3 --version` |
| Docker Desktop | Recent, with Compose v2 | docker.com | `docker compose version` |
| Git | Any | git-scm.com | `git --version` |
| A free Google Gemini API key | — | Step 2 below | — |

Make sure **Docker Desktop is running** before step 4.

## 2. Get a free Google Gemini API key

This project uses **Google Gemini** for both the LLM and the embeddings. Its free tier needs no credit card.

### Create the key

1. Open **https://aistudio.google.com/apikey** and sign in with any Google account.
2. If it's your first visit, accept the terms of service.
3. Click **Create API key**.
4. If it asks for a Google Cloud project, pick the default one it suggests (or let it create one). You don't need to set up billing.
5. Copy the key. It's a long string, usually starting with `AIza`. You'll paste it in step 5.

You can find the key again later on the same page.

### Check the key works (optional)

```bash
curl "https://generativelanguage.googleapis.com/v1beta/models?key=PASTE_YOUR_KEY"
```

A list of models means the key works. The list also shows the model names you can put in `GEMINI_MODEL` in `.env`.

### Free-tier notes

| Note | Detail |
|---|---|
| Limits | Requests per minute and per day are capped. This demo uses only a few requests per question. See your limits in AI Studio |
| Availability | The free tier isn't offered in every country, and you must be 18+ |
| Data | On the free tier, Google may use your prompts to improve its products. Don't send real customer data |

### Keep the key safe

- Put it only in `.env`. That file is in `.gitignore`, so it won't be committed.
- Never paste it into code, screenshots, videos or chats.
- If it leaks, delete it on the same AI Studio page and create a new one.

## 3. Download the project

```bash
git clone https://github.com/agenticai7/rag-mcp-returns-agent.git
cd rag-mcp-returns-agent
```

## 4. Start MySQL and the MCP server

```bash
docker compose up -d
```

Wait about 30 seconds, then check that both are running:

```bash
docker compose ps
```

You should see `mysql` (healthy) and `mcp-toolbox` (running).

## 5. Set up Python

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows (WSL) is the same
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and paste your key after `GOOGLE_API_KEY=` (no quotes or spaces).

## 6. Load the policy document into the vector store

```bash
python -m rag.ingest
```

This sends the policy text to Gemini to create embeddings. You should see `Indexed ... chunks`.

## 7. Run the agent

```bash
python agent.py
```

You should see the RAG step, the MCP step and the agent's decision. See the README for questions to try.

## Stop everything

```bash
docker compose down
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `Connection refused` on port 5050 | The MCP server isn't up yet. Run `docker compose ps`, wait for MySQL to show *healthy*, then try again. Logs: `docker compose logs mcp-toolbox` |
| Port 3306 or 5050 already in use | Stop whatever uses it, or change the left-hand port in `docker-compose.yml` (and `MCP_URL` in `.env` for 5050) |
| `GOOGLE_API_KEY` error | Check `.env` has your key with no quotes or spaces |
| Gemini `429` / quota error | Free-tier limit reached; wait a minute and try again |
| Gemini `503` (high demand) or `504` (deadline exceeded) | That model is overloaded on Google's side. Wait a few minutes, or set `GEMINI_MODEL` in `.env` to another model, such as `gemini-flash-latest` |
| Model not found | Set `GEMINI_MODEL` in `.env` to a model listed in AI Studio |
| Changed the sample orders but nothing changed | Init scripts only run on first start. Reset with `docker compose down -v` and `docker compose up -d` |
