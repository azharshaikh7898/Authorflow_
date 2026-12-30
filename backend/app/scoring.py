"""Explainable, rule-based lead scoring. A triage aid, not a quality judgement."""
DEFAULT_WEIGHTS = {"genre": 30, "quality": 25, "activity": 20, "market": 15, "completeness": 10}
TARGET_GENRES = {"romance", "thriller", "fantasy", "drama", "horror", "mystery"}
TARGET_MARKETS = {"france": "fr", "germany": "de", "mexico": "es", "india": "en"}


def score_author(author: dict, weights: dict | None = None) -> dict:
    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    reasons, missing, ratios = {}, [], {}

    hit = author.get("genre", "").lower() in TARGET_GENRES
    ratios["genre"] = 1.0 if hit else 0.4
    reasons["genre"] = "Target genre" if hit else "Genre outside target list"

    words = len(author.get("bio", "").split())
    ratios["quality"] = min(words / 40, 1.0)
    reasons["quality"] = f"Proxy only: bio has {words} words; writing itself was not assessed"

    has_work = bool(author.get("work_url"))
    ratios["activity"] = 1.0 if has_work else 0.0
    reasons["activity"] = "Published work link given (unverified)" if has_work else "No published work link"

    country = author.get("country", "").lower()
    if country in TARGET_MARKETS:
        match = TARGET_MARKETS[country] == author.get("language")
        ratios["market"] = 1.0 if match else 0.6
        reasons["market"] = "Target market, matching language" if match else "Target market, other language"
    else:
        ratios["market"] = 0.3
        reasons["market"] = "Outside configured markets"

    fields = ["bio", "profile_url", "work_url", "genre", "country"]
    missing = [f for f in fields if not author.get(f)]
    ratios["completeness"] = 1 - len(missing) / len(fields)
    reasons["completeness"] = f"{len(fields) - len(missing)}/{len(fields)} key fields present"

    breakdown = {k: round(w[k] * ratios[k], 1) for k in w}
    total = round(100 * sum(breakdown.values()) / sum(w.values()))
    if total >= 70:
        action = "Draft an invitation"
    elif missing:
        action = "Collect missing information"
    else:
        action = "Review manually"
    return {"total": total, "breakdown": breakdown, "reasons": reasons,
            "missing": missing, "next_action": action}
