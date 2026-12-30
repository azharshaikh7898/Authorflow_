"""Pure logic with no database or web framework, so it is easy to test."""
import csv
import io
import re

CATEGORIES = {
    "Payment question": ["payment", "paid", "royalty", "royalties", "invoice", "money", "refund",
                         "paiement", "zahlung", "pago"],
    "Technical support": ["error", "bug", "login", "password", "upload failed", "crash", "not working"],
    "Content submission": ["submit", "manuscript", "chapter", "draft", "upload my"],
    "Collaboration interest": ["collaborate", "collaboration", "interested", "partner", "join"],
    "General enquiry": ["how", "what", "when", "where", "platform"],
}
SENSITIVE = ["legal", "lawyer", "contract", "copyright", "complaint", "delete my data",
             "harassment", "refund"]
# Approved knowledge base. Replace with your platform's real answers.
FAQ = [
    (["submit", "manuscript"], "You can submit a sample chapter through the submission form."),
    (["language", "languages"], "We support English, French, German and Spanish."),
    (["reset", "password"], "Use the 'Forgot password' link on the sign-in page."),
]


def _has(text: str, word: str) -> bool:
    return re.search(rf"\b{re.escape(word)}\b", text) is not None


def analyse_message(text: str) -> dict:
    lower = text.lower()
    scores = {c: sum(_has(lower, w) for w in words) for c, words in CATEGORIES.items()}
    best = max(scores, key=scores.get)
    category = best if scores[best] else "Other"
    answer = next((a for words, a in FAQ if any(_has(lower, w) for w in words)), None)
    handoff = (category in ("Payment question", "Other")
               or any(_has(lower, w) for w in SENSITIVE) or answer is None)
    return {"category": category, "needs_human": handoff,
            "suggested_reply": answer or "Thanks for your message. A team member will reply."}


def parse_csv(text: str) -> list[tuple[int, dict]]:
    """Returns (line number, row) pairs; blank optional URLs become None."""
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    rows = []
    for number, raw in enumerate(reader, start=2):
        item = {k.strip(): (v or "").strip() for k, v in raw.items() if k}
        for key in ("profile_url", "work_url"):
            if not item.get(key):
                item[key] = None
        rows.append((number, item))
    return rows


def safe_cell(value) -> str:
    """Stops spreadsheet apps from running exported text as a formula."""
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text
