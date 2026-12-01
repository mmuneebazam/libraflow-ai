from .llm import LLMClient
from .models import Book, CatalogEntry


class CatalogAgent:
    """Agent 1: Auto-catalogs new books with genre, Dewey hint, reading level, and summary."""

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def run(self, book: Book) -> CatalogEntry:
        if self.llm.is_live:
            system = (
                "You are an expert AI librarian. Return JSON with keys: "
                "genre (str), sub_genres (list of 2 str), reading_level (str), dewey_hint (str), ai_summary (str, 1 sentence)."
            )
            user = f"Title: {book.title} by {book.author} ({book.year}). Notes: {book.raw_description}"
            res = self.llm.chat_json(system, user)
            return CatalogEntry(book=book, **res)

        desc = book.raw_description.lower()
        if any(k in desc for k in ["machine learning", "neural", "ai", "algorithm", "python"]):
            genre, subs, dewey, level = "Computer Science & AI", ["Machine Learning", "Automation"], "006.3", "University / Professional"
        elif any(k in desc for k in ["history", "empire", "civilization", "war"]):
            genre, subs, dewey, level = "History", ["World History", "Geopolitics"], "909", "General Adult"
        elif any(k in desc for k in ["habit", "productivity", "focus", "psychology"]):
            genre, subs, dewey, level = "Self-Development", ["Behavioral Psychology", "Productivity"], "158.1", "General Adult"
        else:
            genre, subs, dewey, level = "Fiction", ["Contemporary", "Literary"], "813.6", "Young Adult / Adult"

        return CatalogEntry(
            book=book,
            genre=genre,
            sub_genres=subs,
            reading_level=level,
            dewey_hint=dewey,
            ai_summary=f"{book.title} ({book.year}) by {book.author} — {book.raw_description}",
        )
