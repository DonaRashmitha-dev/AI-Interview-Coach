"""
Reset DB and reseed everything fresh.
Run ONCE from backend/ with venv active:
    python reset_and_seed.py
"""
from pathlib import Path

for p in list(Path(".").glob("*.db")) + list(Path("..").glob("*.db")):
    p.unlink()
    print(f"Deleted: {p}")

from app.db.session import engine
from app.db.models import Base
Base.metadata.create_all(bind=engine)
print("Tables created fresh.")

from app.db.seed_extra import run as seed_run
seed_run()

from app.db.ingest_knowledge import run as ingest_run
ingest_run()

print("All done!")
