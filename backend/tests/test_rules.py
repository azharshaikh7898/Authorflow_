from app.rules import analyse_message, parse_csv, safe_cell


def test_payment_goes_to_human():
    result = analyse_message("When will my royalty payment arrive?")
    assert result["category"] == "Payment question" and result["needs_human"]


def test_known_faq_is_answered():
    result = analyse_message("How do I reset my password?")
    assert result["category"] == "Technical support" and not result["needs_human"]


def test_unknown_message_goes_to_human():
    assert analyse_message("zzz qqq")["needs_human"]


def test_csv_parsing():
    rows = parse_csv("full_name,country,profile_url\nDemo A,India,\n")
    assert rows == [(2, {"full_name": "Demo A", "country": "India",
                         "profile_url": None, "work_url": None})]


def test_formula_cells_are_neutralised():
    assert safe_cell("=1+1") == "'=1+1"
