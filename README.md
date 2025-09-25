# GardenPost — AI-Powered Seasonal Garden Content API

GardenPost is an API backend for planning, generating, and publishing Facebook-ready garden log posts. It uses FastAPI, PostgreSQL with pgvector, and OpenAI for retrieval-augmented generation (RAG) of timely, practical gardening content tailored to your zone and season.

---

## Features

- **Seasonal Planning:** Suggests timely gardening categories and tasks based on your zone and date.
- **Knowledge Card Retrieval:** Uses vector search to find relevant how-to cards from a curated database.
- **AI Post Generation:** Calls an LLM with custom prompts to draft posts, enforcing a strict JSON schema.
- **Validation:** Rejects posts with external links or overlength captions.
- **Publishing Stub:** Simulates publishing to Facebook (extendable for real integrations).
- **Extensible:** Easily add new cards, rules, or prompts for other zones or platforms.

---

## Directory Structure

- [`api/`](api/) — FastAPI app (basic endpoints, no LLM)
- [`app/data/`](app/data/) — Knowledge cards, calendar rules, prompts
- [`db/`](db/) — Postgres + pgvector setup, schema, and data loader scripts
- [`prompts_fallback/`](prompts_fallback/) — Bundled fallback prompts

---

## Quickstart

### 1. Start the Database

```bash
cd db
docker compose up -d
# Wait for "healthy" status
```

### 2. Load Data

```bash
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/garden
export OPENAI_API_KEY=sk-... # Your OpenAI key

python db/scripts/load_rules.py
python db/scripts/ingest_cards.py
```

### 3. Run the API

**Phase 3 (recommended):**

```bash
cd app_phase3
python -m pip install -r requirements.txt
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/garden
export OPENAI_API_KEY=sk-... # Your OpenAI key

python [load_rules.py](http://_vscodecontentref_/0)
python [ingest_cards.py](http://_vscodecontentref_/1)
```

**Phase 2 (basic, no LLM):**

```bash
cd api
python -m pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

---

## Environment Variables

See [`app/.env`](app/.env) for examples.

- `DATABASE_URL` — Postgres connection string
- `OPENAI_API_KEY` — OpenAI API key
- `PROMPTS_DIR` — (optional) Custom prompt directory
- `EMBED_MODEL` — (optional) Embedding model name

---

## API Endpoints

- `GET /health` — Service status
- `GET /plan/next?date_str=YYYY-MM-DD&zone=8a`  
  Returns season, open windows, and suggested categories.
- `POST /generate/post`  
  Generates a garden post using RAG and LLM.  
  **Body:**
  ```json
  {
    "today": "2025-09-23",
    "zone": "8a",
    "target_category": "soil-care",
    "recent_topics": [],
    "recent_tasks": []
  }
  ```
- `POST /publish`  
  Stub endpoint for publishing (returns a dev post ID).

---

## Data Model

- **Knowledge Cards:**  
  See [`app/data/knowledge_cards.jsonl`](app/data/knowledge_cards.jsonl) for examples.
- **Calendar Rules:**  
  See [`app/data/calendar_rules.zone8a.yaml`](app/data/calendar_rules.zone8a.yaml).

---

## Prompts

- Customizable system and RAG prompts in [`app/data/prompts/`](app/data/prompts/) or [`app_phase3/prompts_fallback/`](app_phase3/prompts_fallback/).

---

## Development & Extensibility

- Add new cards to `knowledge_cards.jsonl` and re-run `ingest_cards.py`.
- Add new rules for other zones in YAML and re-run `load_rules.py`.
- Customize prompts for different platforms or tones.

---

## Testing

- Smoke-test DB:
  ```bash
  docker exec -it gardenpost_db psql -U postgres -d garden -c "SELECT count(*) FROM cards;"
  ```
- Example API calls:
  ```bash
  curl "http://localhost:8000/plan/next?zone=8a"
  curl -X POST "http://localhost:8000/generate/post" -H "Content-Type: application/json" -d '{"zone":"8a"}'
  ```

---

## License

MIT (see LICENSE)

---

## Authors

Built by [deepsouthsoil](https://github.com/deepsouthsoil) and contributors.

---

## See Also

- [`db/README_PHASE1.md`](db/README_PHASE1.md) — Database setup
- [`README_PHASE2.md`](README_PHASE2.md) — Phase 2 API details
- [`app_phase3/README_PHASE3.md`](app_phase3/README_PHASE3.md) — Phase 3 RAG API details

---