"""
load_data.py - Week 10: Fill the database.
"""

from pathlib import Path

from app_model.db import connect_database
from app_model.schema import create_user_table, create_records_table
from app_model.records import load_csv, count_records
from app_model.users import migrate_users_file


DATA_FOLDER = Path(__file__).parent / "DATA"


def main():
    conn = connect_database()

    try:
        create_user_table(conn)
        create_records_table(conn)

        csv_file = DATA_FOLDER / "raw.csv"

        if csv_file.exists():
            if count_records(conn) == 0:
                loaded = load_csv(conn, csv_file)
                print(f"Loaded {loaded} records.")
            else:
                print("Records already exist. Skipping CSV import.")
        else:
            print("DATA/raw.csv not found.")

        moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
        print(f"Migrated {moved} user(s).")

    finally:
        conn.close()


if __name__ == "__main__":
    main()