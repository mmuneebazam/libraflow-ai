import csv
import html
import json
from dataclasses import asdict
from pathlib import Path
from typing import List, Tuple

from .models import Book, CatalogEntry, LoanRecord, OverdueNotice, PatronRecommendation
from .llm import LLMClient
from .catalog_agent import CatalogAgent
from .overdue_agent import OverdueAgent
from .recommendation_agent import RecommendationAgent


class LibraFlowPipeline:
    """Orchestrates the 3-agent AI Library Management Automation pipeline."""

    def __init__(self, llm: LLMClient):
        self.llm = llm
        self.catalog_agent = CatalogAgent(llm)
        self.overdue_agent = OverdueAgent(llm)
        self.rec_agent = RecommendationAgent(llm)

    def load_books(self, path: Path) -> List[Book]:
        with path.open("r", encoding="utf-8") as stream:
            return [Book(
                isbn=row["isbn"].strip(), title=row["title"].strip(),
                author=row["author"].strip(), year=int(row["year"]),
                raw_description=row["raw_description"].strip(),
                copies_available=int(row["copies_available"]),
            ) for row in csv.DictReader(stream)]

    def load_loans(self, path: Path) -> List[LoanRecord]:
        with path.open("r", encoding="utf-8") as stream:
            return [LoanRecord(
                loan_id=row["loan_id"].strip(), patron_name=row["patron_name"].strip(),
                patron_email=row["patron_email"].strip(), book_title=row["book_title"].strip(),
                due_date=row["due_date"].strip(), days_overdue=int(row["days_overdue"]),
                past_genres=[g.strip() for g in row["past_genres"].split("|") if g.strip()],
            ) for row in csv.DictReader(stream)]

    def run(self, books_csv: Path, loans_csv: Path, output_dir: Path) -> Tuple[List[CatalogEntry], List[OverdueNotice], List[PatronRecommendation]]:
        output_dir.mkdir(parents=True, exist_ok=True)
        books, loans = self.load_books(books_csv), self.load_loans(loans_csv)
        print(f"[Agent 1] Auto-cataloging {len(books)} books...")
        catalog = [self.catalog_agent.run(book) for book in books]
        overdue_loans = [loan for loan in loans if loan.days_overdue > 0]
        print(f"[Agent 2] Processing {len(overdue_loans)} overdue loans & drafting notices...")
        notices = sorted((self.overdue_agent.run(loan) for loan in overdue_loans),
                         key=lambda notice: notice.loan.days_overdue, reverse=True)
        print(f"[Agent 3] Generating personalized book recommendations for {len(loans)} patrons...")
        recs = [self.rec_agent.run(loan, catalog) for loan in loans]
        self._export_catalog_json(catalog, output_dir / "catalog_enriched.json")
        self._export_notices_csv(notices, output_dir / "overdue_notices.csv")
        self._export_html_dashboard(catalog, notices, recs, output_dir / "library_report.html")
        return catalog, notices, recs

    def _export_catalog_json(self, catalog: List[CatalogEntry], path: Path) -> None:
        path.write_text(json.dumps([asdict(entry) for entry in catalog], indent=2), encoding="utf-8")

    def _export_notices_csv(self, notices: List[OverdueNotice], path: Path) -> None:
        fields = ["loan_id", "patron_name", "patron_email", "book_title", "days_overdue",
                  "fine_amount", "severity", "email_subject", "email_body"]
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for notice in notices:
                loan = notice.loan
                writer.writerow({
                    "loan_id": loan.loan_id, "patron_name": loan.patron_name,
                    "patron_email": loan.patron_email, "book_title": loan.book_title,
                    "days_overdue": loan.days_overdue, "fine_amount": f"{notice.fine_amount:.2f}",
                    "severity": notice.severity, "email_subject": notice.email_subject,
                    "email_body": notice.email_body,
                })

    def _export_html_dashboard(self, catalog, notices, recs, path: Path) -> None:
        book_rows = "".join(
            f"<tr><td>{html.escape(item.book.title)}</td><td>{html.escape(item.genre)}</td>"
            f"<td>{html.escape(item.dewey_hint)}</td><td>{item.book.copies_available}</td></tr>"
            for item in catalog
        )
        notice_rows = "".join(
            f"<li>{html.escape(n.loan.patron_name)} — {html.escape(n.loan.book_title)}: "
            f"{n.days_overdue if hasattr(n, 'days_overdue') else n.loan.days_overdue} days overdue; "
            f"${n.fine_amount:.2f} ({html.escape(n.severity)})</li>" for n in notices
        )
        recommendation_rows = "".join(
            f"<li>{html.escape(r.patron_name)}: {html.escape(', '.join(r.recommended_titles))}</li>"
            for r in recs
        )
        total_fines = sum(n.fine_amount for n in notices)
        path.write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>LibraFlow AI — Library Operations</title>
<style>
body{{font:15px system-ui;background:#0b1120;color:#e2e8f0;margin:0;padding:32px}}
main{{max-width:1050px;margin:auto}}h1{{color:#67e8f9}}h2{{color:#a5f3fc;margin-top:32px}}
section{{background:#111c33;border:1px solid #26364f;border-radius:14px;padding:20px;margin:16px 0}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:12px;text-align:left;border-bottom:1px solid #26364f}}
.metric{{display:inline-block;padding:12px 20px;margin:5px;background:#172a42;border-radius:10px}}
</style></head><body><main><h1>LibraFlow AI — Automated Library Operations</h1>
<section><div class="metric">Books cataloged: {len(catalog)}</div>
<div class="metric">Overdue notices: {len(notices)}</div>
<div class="metric">Fines tracked: ${total_fines:.2f}</div>
<div class="metric">Patrons matched: {len(recs)}</div></section>
<section><h2>Auto-Cataloged Inventory</h2><table><thead><tr><th>Book</th><th>Genre</th><th>Dewey</th><th>Available</th></tr></thead><tbody>{book_rows}</tbody></table></section>
<section><h2>Overdue & Fine Triage</h2><ul>{notice_rows}</ul></section>
<section><h2>Personalized Book Recommendations</h2><ul>{recommendation_rows}</ul></section>
</main></body></html>""", encoding="utf-8")
