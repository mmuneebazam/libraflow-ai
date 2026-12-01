# LibraFlow AI 📚🤖

**Autonomous Library Management — a lightweight, three-agent Python automation pipeline.**

LibraFlow AI demonstrates how specialized AI agents can support routine library operations: enriching book catalog records, triaging overdue loans, drafting reminder emails, and recommending books that are currently available.

![LibraFlow AI architecture](assets/libraflow-architecture.png)

## What it does

| Agent / component | Responsibility | Output |
| --- | --- | --- |
| Auto-Catalog Agent | Classifies books by genre, suggests a Dewey Decimal hint and reading level, and writes a short summary | Enriched JSON catalog |
| Overdue & Fine Agent | Calculates sample fines, assigns Gentle / Urgent / Hold severity, and drafts reminder emails | CSV reminder queue |
| Book Curator Agent | Matches patron reading interests against available inventory | Personalized recommendations |
| Reporting pipeline | Combines results into a simple operations dashboard | HTML report |

The project has an offline Demo Mode that works without an API key. Live mode uses an OpenAI-compatible chat-completions endpoint.

## Quick start

**Requirements:** Python 3.10 or newer. No third-party Python packages are required.

```bash
git clone https://github.com/mmuneebazam/libraflow-ai.git
cd libraflow-ai
python main.py --demo
```

Open `output/library_report.html` in a browser after the run.

## Live LLM mode

Set the API key in your shell. Do not commit secrets or place real patron data in a public repository.

PowerShell:

```powershell
$env:OPENAI_API_KEY = "your-api-key"
$env:OPENAI_MODEL = "gpt-4o-mini"
python main.py
```

Bash:

```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_MODEL="gpt-4o-mini"
python main.py
```

For an OpenAI-compatible provider, optionally set `OPENAI_BASE_URL` to its API base URL.

## CLI options

```bash
python main.py --help
python main.py --demo --books data/books.csv --loans data/loans.csv --output output
```

- `--books`: source book inventory CSV.
- `--loans`: source loan records CSV.
- `--output`: directory for generated reports.
- `--demo`: force offline rule-based demo mode.

## Input data

See `data/books.csv` and `data/loans.csv` for the expected CSV columns and synthetic example records. Replace them with appropriately authorized data before running in a real environment.

## Project structure

```text
libraflow-ai/
├── .github/workflows/       # Continuous integration
├── assets/                  # Project architecture visual
├── data/                    # Synthetic example CSV files
├── docs/                    # Architecture and operational notes
├── libraflow/
│   ├── models.py            # Dataclasses for books, loans, and results
│   ├── llm.py               # OpenAI-compatible LLM client
│   ├── catalog_agent.py     # Automated catalog enrichment
│   ├── overdue_agent.py     # Fine calculation and reminder drafts
│   ├── recommendation_agent.py # Personalized book recommendations
│   └── pipeline.py          # Input loading, orchestration, and exports
├── output/                  # Generated files (ignored by Git)
├── tests/                   # Standard-library unit tests
├── main.py                  # Command-line entry point
├── .env.example             # Optional environment variable template
└── requirements.txt         # No external dependencies
```

## Tests

Run the standard-library test suite:

```bash
python -m unittest discover -s tests -v
```

## Important notes

- Demo Mode uses deterministic keyword rules and sample data; it is not a production library-management integration.
- Fine rates and overdue thresholds are demonstration defaults in the source code. Configure them to match an institution's approved policy before real use.
- Reminder emails are drafts exported to CSV. The project does **not** send emails automatically.
- AI-generated catalog metadata and recommendations should be reviewed by library staff.
- Use synthetic or properly authorized data, protect API credentials, and review privacy requirements before deployment.

## Roadmap

- [ ] Add configurable fine policies and currency settings
- [ ] Add schema validation for input CSV files
- [ ] Add persistent storage and an authenticated staff interface
- [ ] Add human approval before sending patron notifications
- [ ] Add integration tests for multiple OpenAI-compatible providers

## License

MIT — see [LICENSE](LICENSE).
