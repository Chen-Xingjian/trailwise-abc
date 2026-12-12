# Trailwise · Annapurna Base Camp trekking assistant

**How long did it take to walk from Deurali to Annapurna Base Camp?** On one documented trek, KeiTreks recorded **4 h 30 min moving** and **7 h 43 min including stops**. Trailwise lets a hiker ask that question in English, compare the same language model with and without a reviewed trail guide, and inspect the record behind the answer. [See the original conversation](outputs/weather-stage-gear-first-answers.json)

[![Open the live comparison in Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Chen-Xingjian/trailwise-abc/blob/main/notebooks/abc_rag_walkthrough.ipynb) · [Evaluation results](#evaluation) · [Mac setup](#run-the-full-web-app-on-a-mac)

![Trailwise web app showing the user's question, two answer columns and an expandable source panel](outputs/demo-comparison.jpg)

## Try it

Open Colab, choose **Run all**, and scroll to **Live comparison in Colab**. Enter a new question and select **Compare answers**. The default CPU downloads about 2.74 GB of weights on first use and generates the two replies in sequence. Allow a few minutes per pair. You can run the demo without a GPU, API key or local installation.

> For the uphill leg from Bamboo to Deurali, how many minutes did KeiTreks actually spend moving?

In a hosted CPU test, the guide returned **306 minutes** with the stage record. The baseline said it lacked the trip log and offered a general estimate. Expand **Retrieved guide records** to check which quantity the source measured. Both the test question and any follow-ups run in your own Colab session.

## Explore the project

The [documentation index](docs/README.md) links the current guides and the earlier prototype records.

| To inspect | Start here |
| --- | --- |
| How a question becomes two answers | [Architecture and worked example](docs/ARCHITECTURE.md) → [FastAPI handler](app/main.py) → [answer logic](app/service.py) |
| Which data support the answers | [Data guide](documents/README.md) → [reviewed facts and sources](documents/abc-six-day/) · [five itinerary schedules](documents/ABC_ITINERARY_AUDIT.md) |
| How the claims were tested | [Evaluation guide and score reproduction](evaluation/README.md) → [saved answers and grades](outputs/abc-control-blind-20261125/) |
| How to run or troubleshoot the demo | [Colab notebook](notebooks/abc_rag_walkthrough.ipynb) · [Mac setup](#run-the-full-web-app-on-a-mac) · [deployment guide](docs/DEPLOYMENT.md) |

## What I built

| Engineering decision | Implementation |
| --- | --- |
| **Make individual claims traceable.** A walking time belongs to a particular route version, direction and measurement. | I curated **85 accepted facts from 20 source records** and indexed each fact as one chunk. Each record retains its qualifications and source location. The release loader verifies the manifest before indexing. [Data release](documents/abc-six-day/) · [Release loader](app/release.py) |
| **Keep the selected route across follow-ups.** A request for “day four” depends on the itinerary already in the conversation. | The app tracks the selected approach and stage across overview, detailed-plan and day-specific requests. Regression tests exercise these sequences across five published approaches. [Route comparison](documents/ABC_ITINERARY_AUDIT.md) · [Conversation tests](tests/test_variant_plans.py) |
| **Make the comparison inspectable.** Both answer columns receive the same question and use the same generator configuration within a session. | The guide retrieves evidence or reads a reviewed measurement directly. The baseline has its own chat history. Both can request the same weather and trail tools. The app records which path produced a reply. [Request handling](app/main.py) · [Retrieval](app/retrieval.py) · [Answer generation](app/service.py) |

The five approaches start at Jhinu Danda, Siwai, Ghandruk or Nayapul/Birethanti, or travel via Ghorepani and Poon Hill. Detailed observed stage measurements cover the six-day Siwai reference. Equipment and preparation records draw on selected National Park Service, CDC and Wikivoyage guidance. Historical ERA5 climate summaries are stored separately from dated forecasts and published trail notices. [Data guide](documents/README.md) · [Source permissions and attribution](NOTICE.md)

## Evaluation

I compared the complete guide and baseline on **16 held-out scenarios** covering route planning, gear, weather and preparation. Twelve were single-topic questions and four were two-turn conversations. Each arm got one attempt with matched model settings and live tools switched off. One assessor scored the first replies with the mode labels hidden. [Protocol](outputs/abc-control-blind-20261125/protocol.json) · [Questions](outputs/abc-control-blind-20261125/questions.json)

| Frozen Mac evaluation | With RAG | Without RAG |
| --- | ---: | ---: |
| Final answers across all 16 scenarios | 15/32 | 13/32 |
| Final answers on the four combined scenarios | 2/8 | 3/8 |
| Scenarios won outright | 5 | 5 |

**Six scenarios tied.** The guide could recover a trip-specific measurement, while the baseline scored higher on the combined subset. In a separate recorded conversation, both columns had just shown a forecast but asked for the date again when the user requested gear advice. That failure identifies a concrete improvement target: carry the forecast date and trail section into the equipment follow-up. The small sample and single assessor limit any claim about general performance. [First replies and retrieved IDs](outputs/abc-control-blind-20261125/first-answers.jsonl) · [Scores](outputs/abc-control-blind-20261125/results.json) · [Recorded follow-up](outputs/weather-stage-gear-first-answers.json)

**After repairs.** On a later Mac build, the guide scored **32/32 on a regression replay of the same 16 scenarios**. The replay reused the repair-stage grades after verifying that each answer and its ordered evidence IDs and hashes matched the previously graded output. This checks that the fixes held on known questions. Performance on new questions after those fixes remains unmeasured by this replay. [Per-turn replay and build revision](outputs/abc-control-regression-replay.json)

## Runtime and reproduction

| | Apple Silicon Mac | Google Colab CPU |
| --- | --- | --- |
| Interface | FastAPI and browser-based chat | Interactive two-column notebook |
| Generator | Qwen3.5-4B, 4-bit MLX | Qwen3.5-4B, Q4_K_M GGUF with llama.cpp |
| Retrieval | Qwen3-Embedding-0.6B and Qdrant Local | Lightweight word-hash embeddings and Qdrant Local |
| Data | 85 reviewed chunks | Same 85 reviewed chunks |

The scores above belong to the frozen Mac experiment. Colab trades semantic retrieval for a lighter CPU setup, so its answers can differ. [Mac model revisions](config/model_pins.json) · [Colab implementation](notebooks/abc_rag_walkthrough.ipynb)

### Run the full web app on a Mac

<details>
<summary>Setup and launch commands (Apple Silicon, Python 3.12)</summary>

```sh
git clone https://github.com/Chen-Xingjian/trailwise-abc.git
cd trailwise-abc
python3.12 scripts/setup_mac.py --install
source ~/Library/Caches/Trailwise/nepal-trail-rag/fresh-venv/bin/activate
python scripts/download_models.py
./run-abc-live.command
```

Open the [local chat](http://127.0.0.1:8765/) after startup. For subsequent sessions, run the last command. Ctrl+C stops the app and model server. Model downloads and live weather or notice lookups need internet access.

To use Jupyter on the same configured Mac, activate the environment above, run `python -m pip install jupyterlab ipykernel`, then `python -m jupyterlab notebooks/abc_rag_walkthrough.ipynb` and choose **Run All**.

</details>

<details>
<summary>Validate the data and run the offline tests</summary>

From the repository root with the development environment active and Node.js installed:

```sh
python -m pip install -e '.[dev]'
python scripts/validate_release.py --release documents/abc-six-day
python -m pytest -q
node --test tests/*.test.mjs
```

GitHub Actions checks the release, the offline notebook path, Python tests and browser logic. [Workflow and runs](https://github.com/Chen-Xingjian/trailwise-abc/actions/workflows/ci.yml)

</details>

Originally developed for the JCU CP5403 assessment. The documents, notebooks and outputs layout follows the [course reference project](https://github.com/Georgegiri/cp5403-rag-assessment-helper). Data and model reuse terms are listed in the [project notices](NOTICE.md).
