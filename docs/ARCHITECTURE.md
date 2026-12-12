# How Trailwise answers a question

Trailwise compares two ways of answering an English trekking question on the same generator. The guide can consult reviewed records and published itineraries. The baseline receives the question and its own conversation history. Both modes can use dated public weather and trail lookups when enabled. Switching retrieval on also enables structured lookups in the guide, so the measured comparison is between two application modes.

## Trace one answer

Consider “For the uphill leg from Bamboo to Deurali, how many minutes did KeiTreks actually spend moving?”

1. The interface sends the question to `POST /api/ask` once per mode. For a follow-up, the web client supplies the selected parent turn’s route and stage to the guide. It builds the baseline history from that column’s answers alone. [Browser client](../app/static/app.js) · [Chat storage](../app/static/chat-store.mjs)
2. The server resolves the route, direction and requested quantity. For this named stage the guide can select the reviewed moving-time field. The six-day record gives 5 h 6 min, or **306 minutes**. The elapsed-time field includes stops and answers a different question. [Request handler](../app/main.py) · [Stage measurements](../app/stage_metrics.py) · [Source facts](../documents/abc-six-day/facts.jsonl)
3. Other documentary questions can take the vector-search path. The retriever searches Qdrant, and the service passes matching chunks and their source locators to the model. The response carries the answer type and retrieved evidence so the interface can show how the answer was produced. [Retriever](../app/retrieval.py) · [Prompts and answer logic](../app/service.py)
4. The baseline can generate an answer without access to the project records. Its history stays separate across turns. A forecast question can instead trigger a shared public tool in both columns. [Model client](../app/llm.py) · [Live question handling](../app/live_chat.py)

## Three kinds of evidence

| Input | Where it lives | How the app uses it |
| --- | --- | --- |
| Reviewed six-day facts and general guidance | [Release package](../documents/abc-six-day/) | The loader checks manifest and record hashes, accepted IDs, source permissions and dependencies. It builds one chunk per accepted fact, with the statement, qualifications and provenance. The index is derived locally. [Loader](../app/release.py) |
| Five approach schedules | [Structured itineraries](../app/abc_itineraries.json) and [publisher audit](../documents/ABC_ITINERARY_AUDIT.md) | Planning code reads published daily stages, walking endpoints and transfer days. A different approach can have a different day four. These itinerary entries are separate from the count of 85 indexed facts. [Planning code](../app/variant_plans.py) |
| Dated forecasts and notices | [Weather tools](../app/live.py) and [trail updates](../app/trail_updates.py) | A request can fetch a point forecast or a published notice. The two columns can share a short-lived snapshot. Historical climate stays in the reviewed corpus. A missing notice leaves trail access unresolved. [Snapshot handling](../app/live_snapshots.py) |

## Where to run and inspect it

The Mac browser app and Colab notebook use the same FastAPI request handler and presentation release. On Mac, Qwen semantic embeddings and MLX run locally. Colab uses a lightweight hash index and a GGUF model in the teacher’s or reviewer’s own CPU session. Each environment uses the same generation settings for its two columns. [Setup and runtime comparison](../README.md#runtime-and-reproduction) · [Deployment](DEPLOYMENT.md)

To inspect the evidence behind a performance claim, start with the blind-test protocol, first answers and scores. The post-repair replay reuses known questions and has its own result file. [Evaluation guide](../evaluation/README.md)
