from .llm import LLMClient
from .models import LoanRecord, OverdueNotice


class OverdueAgent:
    """Agent 2: Calculates fines, classifies overdue severity, and drafts personalized patron notices."""

    DAILY_FINE = 0.50

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def run(self, loan: LoanRecord) -> OverdueNotice:
        fine = round(max(loan.days_overdue, 0) * self.DAILY_FINE, 2)
        if loan.days_overdue >= 14:
            severity = "Hold"
        elif loan.days_overdue >= 5:
            severity = "Urgent"
        else:
            severity = "Gentle"

        if self.llm.is_live:
            system = (
                "You are a friendly, professional library automation assistant. Draft an overdue notice email. "
                "Return JSON with keys: email_subject (str), email_body (str)."
            )
            user = f"Patron: {loan.patron_name}, Book: {loan.book_title}, Days overdue: {loan.days_overdue}, Fine: ${fine:.2f}, Severity: {severity}"
            res = self.llm.chat_json(system, user)
            return OverdueNotice(loan=loan, fine_amount=fine, severity=severity, **res)

        first = loan.patron_name.split()[0]
        if severity == "Hold":
            subject = f"Action Required: '{loan.book_title}' is {loan.days_overdue} days overdue"
            body = (
                f"Hi {first},\n\n"
                f"Your copy of \"{loan.book_title}\" (due {loan.due_date}) is now {loan.days_overdue} days overdue. "
                f"A temporary borrowing hold has been placed on your account with a current fine of ${fine:.2f}.\n\n"
                f"Please return the book at the front desk or reply to arrange a renewal.\n\n"
                f"Warm regards,\nLibraFlow Automated Desk"
            )
        elif severity == "Urgent":
            subject = f"Reminder: Please return '{loan.book_title}' ({loan.days_overdue} days overdue)"
            body = (
                f"Hi {first},\n\n"
                f"Just a quick reminder that \"{loan.book_title}\" was due on {loan.due_date} "
                f"(current accrued fine: ${fine:.2f}). Returning or renewing it soon helps other patrons access the title!\n\n"
                f"Best,\nLibraFlow Automated Desk"
            )
        else:
            subject = f"Friendly Reminder: '{loan.book_title}' was due on {loan.due_date}"
            body = (
                f"Hi {first},\n\n"
                f"Hope you enjoyed \"{loan.book_title}\"! It's {loan.days_overdue} day(s) past its due date "
                f"(current fine: ${fine:.2f}). You can renew with one click or drop it off anytime.\n\n"
                f"Cheers,\nLibraFlow Automated Desk"
            )

        return OverdueNotice(
            loan=loan,
            fine_amount=fine,
            severity=severity,
            email_subject=subject,
            email_body=body,
        )
