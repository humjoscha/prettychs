import csv
import sys, os
from sqlalchemy import text

# Ensure project root is on sys.path so prettychs_app can be imported
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from prettychs_app import app, db

def load_counties():
    with app.app_context():
        # Path-safe CSV reference (always relative to this script)
        csv_path = os.path.join(os.path.dirname(__file__), "uscounties.csv")
        with open(csv_path, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            row_count = 0
            error_count = 0

            for row in reader:
                try:
                    db.session.execute(text("""
                        INSERT INTO county (state_code, county_name, county_fips, population)
                        VALUES (:state_code, :county_name, :county_fips, :population)
                        ON DUPLICATE KEY UPDATE 
                            population = VALUES(population),
                            county_name = VALUES(county_name)
                    """), {
                        "state_code": row["state_id"],
                        "county_name": row["county"],
                        "county_fips": row["county_fips"],
                        "population": row["population"]
                    })
                    row_count += 1
                except Exception as e:
                    error_count += 1
                    print(f"❌ Error on row {row}: {e}")

            db.session.commit()
            print(f"✅ County table upsert completed successfully. "
                  f"{row_count} rows processed, {error_count} errors.")

if __name__ == "__main__":
    load_counties()