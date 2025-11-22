import csv
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from prettychs.app_factory import create_app
from prettychs.db import db
from prettychs.models import County
from sqlalchemy import text

with app.app_context():
    with open('uscounties.csv', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        inserted, skipped = 0, 0

        for row in reader:
            county_name = row['county'].strip()
            state_code = row['state_id'].strip()
            fips_code = row['county_fips'].strip()
            population = int(row['population']) if row['population'].isdigit() else None

            if not county_name or not state_code:
                continue

            # 🔍 Check for existing entry
            exists = db.session.execute(text("""
                SELECT COUNT(*) FROM county
                WHERE county_name = :county_name AND state_code = :state_code
            """), {
                'county_name': county_name,
                'state_code': state_code
            }).scalar()

            if exists:
                skipped += 1
                continue

            # ✅ Insert new county
            db.session.execute(text("""
                INSERT INTO county (county_name, state_code, county_fips, population)
                VALUES (:county_name, :state_code, :county_fips, :population)
            """), {
                'county_name': county_name,
                'state_code': state_code,
                'county_fips': fips_code,
                'population': population
            })
            inserted += 1

        db.session.commit()
        print(f"✅ Imported {inserted} counties. Skipped {skipped} duplicates.")