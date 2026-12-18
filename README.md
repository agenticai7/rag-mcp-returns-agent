# RAG + MCP Returns Agent

**Production AI Lab — hands-on build for Episode 01: "RAG vs MCP: Why Production AI Needs Both".**

A customer asks to return a toy. The agent answers the way Episode 01 describes:

- **RAG** searches the return-policy document for the rules.
- **MCP** fetches the live order from a MySQL database.
- **The LLM** checks the order against the rules and decides.

```mermaid
flowchart TD
    U[Customer question] --> A[LangChain agent]
    A -->|RAG: search_return_policy| R[(Chroma<br/>policy chunks)]
    A -->|MCP: get_order_details| M[MCP Toolbox]
    M --> D[(MySQL<br/>orders)]
    R -->|rules| G[Gemini decides]
    D -->|live order| G
    G --> O[Eligible / not eligible + reason]
```

## Setup

**Needs:** macOS, Linux or Windows (WSL 2) · 8 GB RAM · 3 GB free disk · Python 3.10+ · Docker Desktop · Git · a free Google Gemini key. No GPU.

Follow **[INSTALL.md](INSTALL.md)**: about 10 minutes, and no paid accounts needed. It covers the platform and hardware requirements and how to create a free Gemini API key.

## Run it

```bash
python agent.py
python agent.py "Can I return order 1001? It's a wooden train set."
```

Example output from a real run (the policy text is shortened here, and wording varies between runs):

```
[USER] Hi, I want to return the teddy bear I ordered last month. My order id is 1002.

[RAG] calling search_return_policy({'query': 'teddy bear return policy window category final sale'})
Most toys can be returned within **30 days of the delivery date**. ...

[MCP] calling get_order_details({'order_id': 1002})
{"order_id":1002,"product_name":"Plush Teddy Bear","category":"Toys","is_final_sale":0,
 "delivery_date":"2026-11-07T00:00:00Z","status":"DELIVERED","days_since_delivery":41, ...}

[AGENT] decision:
Your teddy bear return is not eligible. Under ToyTown's return policy, standard toys must be
returned within 30 days of the delivery date, but it has been 41 days since your order was
delivered on November 7, 2026.
```

## What each tool and file does

| Tool / file | Purpose |
|---|---|
| **LangChain** (`agent.py`) | Orchestration: runs the agent loop, decides which tool to call, and writes the answer |
| **Chroma** (`chroma_db/`) | Vector store that holds the policy document's chunks for search (the RAG part) |
| **Gemini embeddings** (`gemini-embedding-001`) | Turns text into vectors so Chroma can search it; uses the same free key |
| **MCP Toolbox for Databases** (`mcp/tools.yaml`) | MCP server that exposes MySQL as one fixed, read-only tool: `get_order_details`. The model never writes SQL |
| **langchain-mcp-adapters** | Connects LangChain to the MCP server and turns its tools into LangChain tools |
| **MySQL** (Docker) | The live orders database |
| **Google Gemini** (`langchain-google-genai`) | The LLM: reads the rules and the order, and makes the decision |
| `docs/return_policy.md` | Sample policy document that RAG searches |
| `db/01_orders.sql` | Creates the `orders` table with 5 sample orders |
| `db/02_readonly_user.sql` | Creates the read-only database user that the MCP server uses |
| `rag/ingest.py` | Splits the policy into chunks and loads them into Chroma. Run it again after editing `docs/` |
| `docker-compose.yml` | Starts MySQL and the MCP server with one command |
| `.env.example` | Template for your Gemini key and model name |

## Sample orders

Dates are set relative to today, so the answers stay the same whenever you run the demo.

| Order | Product | Situation | Expected answer |
|---|---|---|---|
| 1001 | Wooden Train Set | Delivered 12 days ago | Eligible (30-day window) |
| 1002 | Plush Teddy Bear | Delivered 41 days ago | Not eligible: past 30 days |
| 1003 | Remote Control Car | Electronic toy, delivered 20 days ago | Not eligible: electronic toys have 15 days |
| 1004 | Jigsaw Puzzle Bundle | Final sale | Not eligible: final sale |
| 1005 | Building Blocks Kit | Still in transit | Can't return yet; refuse or cancel instead |

## Try your own

- Change a rule in `docs/return_policy.md`, run `python -m rag.ingest`, and ask again: the answer follows the document.
- Change an order date in MySQL: the answer follows the live data, with no re-indexing.

That difference is the point of Episode 01: **RAG brings the policy. MCP brings the live data. The agent makes the decision.**
