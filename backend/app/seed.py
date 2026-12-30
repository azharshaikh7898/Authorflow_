"""Insert 32 fictional authors. Safe to run twice."""
from sqlalchemy import select

from .db import Author, Base, SessionLocal, engine

MARKETS = [("France", "fr"), ("Germany", "de"), ("Mexico", "es"), ("India", "en")]
GENRES = ["romance", "thriller", "fantasy", "drama", "horror", "mystery", "poetry", "memoir"]


def main():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.scalar(select(Author).where(Author.is_demo).limit(1)):
            print("Demo data already present")
            return
        for i in range(32):
            country, language = MARKETS[i % 4]
            genre = GENRES[(i + i // 4) % 8]
            db.add(Author(
                full_name=f"Demo Author {i + 1:02d}", country=country, language=language,
                genre=genre, source="demo-seed", is_demo=True,
                bio=f"Fictional demo profile. Writes {genre} stories. " * (1 + i % 5),
                work_url=f"https://example.com/work/{i + 1}" if i % 3 else None,
                profile_url=f"https://example.com/author/{i + 1}"))
        db.commit()
    print("Seeded 32 fictional authors")


if __name__ == "__main__":
    main()
