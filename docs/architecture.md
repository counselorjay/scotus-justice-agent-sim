# Proposed Architecture

## Phase 1 Focus

The prototype is intentionally dataset-first. It does not try to predict actual Supreme Court votes.
It builds a cited retrieval substrate and a CLI flow that labels every output as educational simulation.

## Pipeline

1. `collect_sources.py`
   - Expands seed source manifests into per-justice metadata JSONL files.
   - Stores links and metadata even when full text cannot or should not be downloaded.

2. `download.py`
   - Checks robots.txt before downloading.
   - Downloads public HTML, PDF, and TXT documents when allowed.
   - Records skipped or failed downloads in metadata notes.

3. `extract_text.py`
   - Extracts text from HTML, PDF, and TXT files.
   - Cleans text and writes normalized `.txt` files under `data/processed/<justice>/`.

4. `chunking.py`
   - Splits cleaned text into retrieval chunks with source metadata.
   - Writes JSONL chunks for indexing.

5. `indexing.py`
   - Embeds chunks through Ollama on the M5 Max by default.
   - Stores a simple local JSONL vector index per justice.
   - Can be extended to ChromaDB without changing agent interfaces.

6. `retrieval.py`
   - Loads per-justice vector indexes.
   - Retrieves top matching chunks and citations for a case prompt.

7. `agent.py`
   - Represents one justice-agent.
   - Retrieves from that justice's own writings before drafting simulated reasoning.
   - Uses local Ollama generation when available and falls back to extractive summaries.

8. `cli.py`
   - Runs initial memos, cross-agent summary exposure, final votes, tally, and simulated opinion summaries.

## Data Layout

```text
data/
  raw/
    justice_name/
  processed/
    justice_name/
  metadata/
    justice_name.jsonl
  indexes/
    justice_name/
```

## Reliability Levels

- `official`: Supreme Court, GovInfo, Congress, official court or institutional archive.
- `institutional`: university, law school, library, Oyez, CourtListener, Justia.
- `secondary`: credible metadata or public catalogue without full source text.
- `unknown`: link retained for review before use.

