import json

import pytest

httpx = pytest.importorskip("httpx")

from app import config, llm

AUTHOR = {"full_name": "Demo A", "country": "India", "language": "en", "genre": "romance",
          "bio": "", "profile_url": None, "work_url": None}
REPORT = {"summary": "s", "genre_classification": "romance", "content_niche": "n",
          "relevant_experience": "e", "potential_fit": "f", "missing_information": [],
          "confidence": 0.5}


def fake(monkeypatch, content):
    calls = []

    def post(url, **kwargs):
        calls.append(url)
        return httpx.Response(200, request=httpx.Request("POST", url),
                              json={"choices": [{"message": {"content": content}}]})

    monkeypatch.setattr(config, "LLM_API_KEY", "fake")
    monkeypatch.setattr(httpx, "post", post)
    return calls


def test_provider_reply_is_validated(monkeypatch):
    calls = fake(monkeypatch, json.dumps(REPORT))
    report, simulated = llm.research(AUTHOR)
    assert not simulated and report.confidence == 0.5
    assert calls[0].endswith("/chat/completions")


def test_bad_reply_is_retried_then_fails(monkeypatch):
    calls = fake(monkeypatch, "not json")
    with pytest.raises(ValueError):
        llm.research(AUTHOR)
    assert len(calls) == 3
