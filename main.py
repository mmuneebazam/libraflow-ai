import argparse
from pathlib import Path
from libraflow import LLMClient, LibraFlowPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="LibraFlow AI — Autonomous Library Management Automation")
    parser.add_argument("--books", type=Path, default=Path("data/books.csv"), help="Path to books CSV")
    parser.add_argument("--loans", type=Path, default=Path("data/loans.csv"), help="Path to loans CSV")
    parser.add_argument("--output", type=Path, default=Path("output"), help="Directory for generated reports")
    parser.add_argument("--demo", action="store_true", help="Run offline Demo Mode (no API key needed)")
    args = parser.parse_args()
    llm = LLMClient()
    if args.demo:
        llm.api_key = None
    mode = "LIVE LLM" if llm.is_live else "DEMO (no API key needed)"
    print(f"Starting LibraFlow AI Library Automation [{mode}]...")
    pipeline = LibraFlowPipeline(llm)
    catalog, notices, recs = pipeline.run(args.books, args.loans, args.output)
    print(f"\nDone! Cataloged {len(catalog)} books, drafted {len(notices)} overdue notices, generated {len(recs)} recommendations.")
    print(f"  - Enriched Catalog: {args.output / 'catalog_enriched.json'}")
    print(f"  - Overdue Notices:  {args.output / 'overdue_notices.csv'}")
    print(f"  - HTML Dashboard:   {args.output / 'library_report.html'}")


if __name__ == "__main__":
    main()
