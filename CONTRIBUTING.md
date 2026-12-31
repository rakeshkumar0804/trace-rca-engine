# Contributing to TRACE

Thanks for helping improve TRACE. This guide covers the layout and the
checks to run before opening a pull request. For database and environment
setup, see [SETUP.md](SETUP.md).

## Repository layout

| Path | What it is |
| --- | --- |
| `services/api/` | FastAPI backend: generator, timeline, retrieval, hypothesis scoring, LLM grounding, evaluation |
| `services/api/tests/` | Pytest suite for the backend |
| `services/web/` | Next.js frontend |
| `data/` | Sample incidents and benchmark data |
| `scripts/` | Benchmark and demo scripts |

## Backend tests

```bash
cd services/api
pip install -r requirements.txt
python -m pytest tests/ -q
```

Notes:

- Tests marked `integration` (see `pytest.ini` at the repository root)
  need real neural models or database services; the rest of the suite is
  deterministic and runs without external services.
- Pure modules (scoring, evaluation metrics, grounding, generator clock)
  should get unit tests that need no database, network, or LLM calls.
- The scoring and grounding modules must only use investigator-facing
  evidence. Never join or query ground-truth data from them; that
  isolation is what makes the benchmark numbers meaningful.

## Pull requests

- Keep each pull request to one logical change.
- Describe what changed, why, and how you verified it (test command and
  result).
- Do not commit secrets, `.env` files, or generated artifacts.
- Update the README or SETUP.md when behaviour or setup steps change.
