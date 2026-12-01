from typing import List

from .llm import LLMClient
from .models import CatalogEntry, LoanRecord, PatronRecommendation


class RecommendationAgent:
    """Agent 3: Matches patrons with available catalog books based on past reading genres."""

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def run(self, loan: LoanRecord, catalog: List[CatalogEntry]) -> PatronRecommendation:
        available = [c for c in catalog if c.book.copies_available > 0 and c.book.title != loan.book_title]
        if self.llm.is_live and available:
            system = (
                "You are an AI library curator. Recommend up to 2 available books for this patron. "
                "Return JSON with keys: recommended_titles (list of str), reasoning (str)."
            )
            catalog_text = "\n".join(f"- {c.book.title} ({c.genre}: {', '.join(c.sub_genres)})" for c in available)
            user = f"Patron: {loan.patron_name}, Past genres: {loan.past_genres}\nAvailable books:\n{catalog_text}"
            res = self.llm.chat_json(system, user)
            return PatronRecommendation(
                patron_name=loan.patron_name,
                patron_email=loan.patron_email,
                recommended_titles=res["recommended_titles"],
                reasoning=res["reasoning"],
            )

        past_lower = {g.lower() for g in loan.past_genres}
        scored = []
        for entry in available:
            tags = {entry.genre.lower(), *(s.lower() for s in entry.sub_genres)}
            overlap = len(past_lower & tags)
            scored.append((overlap, entry))
        scored.sort(key=lambda x: x[0], reverse=True)
        picks = [e.book.title for _, e in scored[:2]]
        reasoning = f"Matched based on {loan.patron_name}'s interest in {', '.join(loan.past_genres)} and current shelf availability."
        return PatronRecommendation(
            patron_name=loan.patron_name,
            patron_email=loan.patron_email,
            recommended_titles=picks,
            reasoning=reasoning,
        )
