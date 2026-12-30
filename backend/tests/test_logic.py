from app import config, llm
from app.scoring import score_author

FULL = {"full_name": "Demo A", "country": "France", "language": "fr", "genre": "romance",
        "bio": "word " * 50, "profile_url": "https://example.com/a",
        "work_url": "https://example.com/w"}


def test_full_profile_scores_100():
    assert score_author(FULL)["total"] == 100


def test_missing_work_loses_activity_points():
    result = score_author({**FULL, "work_url": None})
    assert result["breakdown"]["activity"] == 0
    assert "work_url" in result["missing"]


def test_weights_are_configurable():
    assert score_author({**FULL, "work_url": None}, {"activity": 0})["total"] > 90


def test_demo_outputs_are_labelled(monkeypatch):
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")
    report, simulated = llm.research(FULL)
    assert simulated and report.summary.startswith("[SIMULATED]")


def test_drafts_in_every_language_and_objective(monkeypatch):
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")
    for lang, objectives in llm.BODY.items():
        for objective in objectives:
            message, _ = llm.draft(FULL, objective, lang)
            assert "Demo A" in message.body
