# game_dev_crew

A 3-agent CrewAI setup — **Lore Keeper**, **Narrative Writer**, **Consistency QA** —
sharing one RAG knowledge base, with two ways to hook it up to Unity.

## Setup

```powershell
# from inside your crewai-env venv
pip install -r requirements.txt
copy .env.example .env
# edit .env and add your ANTHROPIC_API_KEY (and OPENAI_API_KEY if you
# keep the default OpenAI embedding model for the RAG tool)
```

## Project layout

```
game_dev_crew/
├── knowledge/
│   ├── lore/              # your world bible / character sheets (.md, .txt, .pdf, .json...)
│   └── previous_runs/     # past session logs, for continuity
├── output/                 # JSON written by export_to_unity.py
├── src/game_dev_crew/
│   ├── config/
│   │   ├── agents.yaml     # 3 agent definitions
│   │   └── tasks.yaml      # write + QA-review tasks
│   ├── crew.py              # builds the shared RagTool + the 3 agents/tasks
│   ├── main.py               # run the crew once, print raw output
│   ├── export_to_unity.py    # Option 1: batch-generate -> JSON for Unity
│   └── server.py              # Option 2: FastAPI server Unity calls live
└── unity_integration/          # drop these into your Unity project's Assets/
    ├── DialogueData.cs          # matches the JSON shape both options produce
    ├── DialogueLoader.cs        # Option 1: reads the baked JSON file
    └── DialogueClient.cs        # Option 2: calls server.py over HTTP
```

## Add your own lore

Drop files into `knowledge/lore/` (markdown, text, PDF, JSON, directories —
anything RagTool supports). Two starter files are included so the pipeline
runs out of the box; replace them with your actual world bible.

## Run it

**Option 1 — offline/batch** (bake dialogue into the build):

```powershell
python -m game_dev_crew.export_to_unity --a Elenya --b Garrick --topic "the fall of the old capital"
```

Writes `output/elenya_garrick.json`. Copy that into your Unity project's
`Assets/StreamingAssets/Dialogue/` folder, and use `DialogueLoader.cs` to
read it at runtime.

**Option 2 — live/runtime** (generate during play):

```powershell
uvicorn game_dev_crew.server:app --reload --port 8000
```

Then from Unity, use `DialogueClient.cs` to POST to
`http://localhost:8000/generate_dialogue` from a coroutine. Expect multi-second
latency per call — don't use this for anything that needs to respond within
a single frame.

## Notes

- All three agents share **one `RagTool` instance** (built once in
  `crew.py`), so they all query the same ChromaDB collection — that's
  your shared lore/memory pool. No extra wiring needed.
- `export_to_unity.py`'s `parse_dialogue()` is a placeholder line parser.
  For production use, switch the Task to structured output (Pydantic
  `output_json`) so you get reliable fields instead of parsing free text.
- The QA agent's task (`qa_review_task` in `tasks.yaml`) is wired as a
  second pass over the writer's output — extend this crew with an
  "Automated QA Testing" agent the same way for your headless simulation
  use case.
