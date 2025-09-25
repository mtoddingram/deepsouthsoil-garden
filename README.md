# GardenPost — simplified seasonal garden content API

This repository contains a self-contained FastAPI project that demonstrates how
to plan timely gardening work and draft Facebook-ready posts using a handful of
curated knowledge cards.  The original project depended on a PostgreSQL
instance, vector search, and live calls to OpenAI.  Those hooks were replaced
with lightweight YAML/JSON files so the service now runs anywhere Python 3.11 is
available.

The goal of this refresh was to **document, simplify, and repair** the codebase:

- ✅ Replace missing `<file-sync>` placeholders with working Python modules.
- ✅ Provide concise documentation for local development.
- ✅ Ship a deterministic demo dataset that powers both planning and post
  generation endpoints.

## Project layout

```
.
├── api/                  # FastAPI app and routers
├── app/data/             # YAML + JSONL reference data
├── requirements.txt      # Delegates to `api/requirements.txt`
└── README.md             # You're reading it
```

## Getting started

1. **Install dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Run the API**

   ```bash
   cd api
   uvicorn main:app --reload --port 8000
   ```

3. **Explore the docs** — once the server is running, open
   <http://localhost:8000/docs> for the interactive Swagger UI.

## Available endpoints

| Method | Path               | Description |
| ------ | ------------------ | ----------- |
| GET    | `/health`          | Liveness probe used by tests and ops tooling. |
| GET    | `/plan/next`       | Returns the current season, actionable tasks, and suggested categories for a zone/date. |
| POST   | `/generate/post`   | Drafts a caption and task list using in-repo knowledge cards. |
| POST   | `/publish`         | Mock publisher that validates the payload and returns a fake ID. |

### Example plan request

```
GET /plan/next?zone=8a&date_str=2025-03-20
```

Response (abridged):

```json
{
  "zone": "8a",
  "today": "2025-03-20",
  "season": {
    "name": "Early Spring Growth",
    "guidance": "Plant cool-season crops and build healthy soil structure.",
    "start": "2025-03-15",
    "end": "2025-05-31"
  },
  "open_tasks": [
    {
      "category": "soil-care",
      "name": "Refresh raised beds with compost",
      "summary": "Pull back mulch, top-dress with finished compost, and water it in.",
      "window": {"start": "2025-02-20", "end": "2025-03-30"}
    },
    {
      "category": "planting",
      "name": "Direct sow snap peas",
      "summary": "Install trellises and sow pea seeds once soil warms.",
      "window": {"start": "2025-03-10", "end": "2025-04-05"}
    }
  ],
  "suggested_categories": ["soil-care", "planting", "watering"]
}
```

### Example post generation

```bash
curl -X POST "http://localhost:8000/generate/post" \
  -H "Content-Type: application/json" \
  -d '{
        "zone": "8a",
        "today": "2025-03-20",
        "target_category": "soil-care",
        "recent_topics": ["mulching"],
        "recent_tasks": []
      }'
```

Response snippet:

```json
{
  "headline": "Top-dress beds with compost for zone 8A (Early Spring Growth)",
  "caption": "Adding a thin layer of mature compost feeds soil life without shocking roots. This angle stays fresh by steering clear of: mulching. Today's focus: Top-dress beds with compost. Steps: Rake mulch aside from perennial crowns; Spread 1 inch of sifted compost; Water thoroughly to settle the layer.",
  "tasks": [
    "Rake mulch aside from perennial crowns",
    "Spread 1 inch of sifted compost",
    "Water thoroughly to settle the layer"
  ],
  "sources": ["soil_compost_topdress"]
}
```

### Publishing stub

Send the generated payload back to `/publish`.  The endpoint enforces a
few editorial rules (no external links, captions <= 700 chars, at least one task)
and returns a deterministic fake ID you can display to users.

## Reference data

All domain knowledge lives in two flat files under `app/data/`:

- `calendar_rules.zone8a.yaml` — lists seasons and task windows for zone 8a.
- `knowledge_cards.jsonl` — JSON Lines file with reusable action plans.

Feel free to edit them and restart the API to see different behaviour.

## Testing

For this kata there are no automated tests.  Spin up the API and issue a few
requests to confirm the responses match your expectations.
