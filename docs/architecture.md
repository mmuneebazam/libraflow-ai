# Architecture

LibraFlow is organized as a sequential pipeline with three specialized agents.

```text
books.csv ──> Auto-Catalog Agent ──> enriched catalog JSON ─┐
                                                           ├─> HTML operations report
loans.csv ──> Overdue & Fine Agent ──> reminder CSV ────────┤
         └──> Book Curator Agent ──> patron recommendations ┘
```

## Execution modes

- **Demo Mode:** deterministic local rules; no network call or API key is needed.
- **Live LLM Mode:** `LLMClient` sends JSON-mode chat-completion requests to the configured OpenAI-compatible endpoint.

The pipeline loads CSV rows into dataclasses, invokes the agents, and exports JSON, CSV, and HTML artifacts. Generated artifacts are intentionally excluded from version control; each run creates fresh files under `output/`.

## Agent responsibilities

1. `CatalogAgent` enriches each `Book` with a genre, sub-genres, reading level, Dewey hint, and summary.
2. `OverdueAgent` calculates a demonstration fine and severity, then drafts a reminder for overdue loans.
3. `RecommendationAgent` filters unavailable and currently borrowed titles, then ranks available catalog entries against a patron's past genres.

## Trust boundaries

Live model output is parsed as JSON and should be validated before operational use. The current project is a portfolio demonstration: it does not authenticate staff, connect to a library management system, send email, or enforce a real institution's lending policy.
