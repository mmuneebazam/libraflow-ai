import unittest

from libraflow import CatalogAgent, LLMClient, OverdueAgent, RecommendationAgent
from libraflow.models import Book, CatalogEntry, LoanRecord


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.llm = LLMClient(api_key=None)

    def test_catalog_agent_classifies_ai_book_in_demo_mode(self):
        book = Book("123", "Practical Python", "A. Writer", 2025,
                    "A guide to Python machine learning algorithms.", 2)
        result = CatalogAgent(self.llm).run(book)
        self.assertEqual(result.genre, "Computer Science & AI")
        self.assertEqual(result.dewey_hint, "006.3")

    def test_overdue_agent_calculates_fine_and_severity(self):
        loan = LoanRecord("L-1", "Sam Reader", "sam@example.test", "Test Book",
                          "2026-11-01", 16, ["History"])
        result = OverdueAgent(self.llm).run(loan)
        self.assertEqual(result.fine_amount, 8.0)
        self.assertEqual(result.severity, "Hold")
        self.assertIn("Sam", result.email_body)

    def test_recommendation_agent_only_recommends_available_other_titles(self):
        loan = LoanRecord("L-2", "Alex Reader", "alex@example.test", "Borrowed",
                          "2026-12-01", 0, ["History"])
        catalog = [
            CatalogEntry(Book("1", "Borrowed", "A", 2020, "", 2), "History", [], "Adult", "900", ""),
            CatalogEntry(Book("2", "Unavailable", "B", 2020, "", 0), "History", [], "Adult", "900", ""),
            CatalogEntry(Book("3", "Available History", "C", 2020, "", 1), "History", [], "Adult", "900", ""),
        ]
        result = RecommendationAgent(self.llm).run(loan, catalog)
        self.assertEqual(result.recommended_titles, ["Available History"])


if __name__ == "__main__":
    unittest.main()
