from __future__ import annotations

import argparse

from apps.api.app.database import SessionLocal, init_db, reset_db
from data.seeds.generate_seed_data import seed_database


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed mdg-control-tower synthetic master data.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dirty", action="store_true", help="Seed dirty demo data.")
    mode.add_argument("--clean", action="store_true", help="Seed clean demo data.")
    parser.add_argument("--reset", action="store_true", help="Drop and recreate tables before seeding.")
    args = parser.parse_args()

    if args.reset:
        reset_db()
    else:
        init_db()

    with SessionLocal() as db:
        counts = seed_database(db, dirty=not args.clean)

    seeded_mode = "clean" if args.clean else "dirty"
    print(f"Seeded {seeded_mode} synthetic data: {counts}")


if __name__ == "__main__":
    main()

