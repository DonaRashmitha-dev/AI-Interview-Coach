"""
Master seed script — runs phase 1 + phase 1B seeds.
Run: python -m app.db.seed  (from backend/)
"""
from app.db.session import engine
from app.db.models import Base


def run():
    # Create all tables (including new `company` column and knowledge_chunks)
    Base.metadata.create_all(bind=engine)
    print("Tables created/verified.")

    # Phase 1 original seed (import if exists)
    try:
        from app.db import seed_phase1
        seed_phase1.run()
    except ImportError:
        print("No seed_phase1 module found — skipping phase 1 seed.")

    # Phase 1B seed
    from app.db import seed_extra
    seed_extra.run()

    print("Seed complete.")


if __name__ == "__main__":
    run()
