"""Public data source adapters. Uses official APIs only; no scraping."""
import httpx

COUNTRIES = {"France": ("Q142", "fr"), "Germany": ("Q183", "de"),
             "Mexico": ("Q96", "es"), "India": ("Q668", "en")}
GENRES = ["romance", "thriller", "fantasy", "drama", "horror", "mystery", "poetry", "memoir"]

# Living novelists born after 1940, most widely covered first.
QUERY = """
SELECT ?a ?aLabel ?aDescription (SAMPLE(?site) AS ?website) (SAMPLE(?gl) AS ?genre)
       (SAMPLE(?links) AS ?n) WHERE {
  ?a wdt:P106 wd:Q6625963; wdt:P27 wd:%s; wdt:P569 ?born; wikibase:sitelinks ?links.
  FILTER(YEAR(?born) >= 1940)
  FILTER NOT EXISTS { ?a wdt:P570 ?died. }
  OPTIONAL { ?a wdt:P856 ?site. }
  OPTIONAL { ?a wdt:P136 ?g. ?g rdfs:label ?gl. FILTER(LANG(?gl) = "en") }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
GROUP BY ?a ?aLabel ?aDescription
ORDER BY DESC(?n)
LIMIT %d
"""


def parse(payload: dict, country: str) -> list[dict]:
    language = COUNTRIES[country][1]
    authors = []
    for item in payload["results"]["bindings"]:
        def value(key):
            return item.get(key, {}).get("value", "")

        name, entity = value("aLabel"), value("a").rsplit("/", 1)[-1]
        if not entity or name == entity or len(name) < 2:
            continue  # no readable name
        raw = value("genre").lower()
        note = "Language assumed from country; please verify."
        if value("website"):
            note += f" Website: {value('website')}"
        authors.append({
            "full_name": name[:120], "country": country, "language": language,
            "genre": next((g for g in GENRES if g in raw), "unspecified"),
            "bio": value("aDescription")[:2000],
            "profile_url": f"https://www.wikidata.org/wiki/{entity}",
            "work_url": None, "source": "wikidata", "notes": note[:2000]})
    return authors


def search_wikidata(country: str, limit: int) -> list[dict]:
    res = httpx.get("https://query.wikidata.org/sparql",
                    params={"query": QUERY % (COUNTRIES[country][0], limit), "format": "json"},
                    headers={"User-Agent": "AuthorFlowAI/1.0 (portfolio project; "
                             "https://github.com/azharshaikh7898/Authorflow_)"},
                    timeout=60)
    res.raise_for_status()
    return parse(res.json(), country)
