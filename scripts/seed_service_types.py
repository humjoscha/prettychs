import mysql.connector
import os
from dotenv import load_dotenv

# 🔐 Load environment variables
load_dotenv()

# 🛠️ Connect to MySQL using .env credentials
db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "prettychs_web"),
    password=os.getenv("DB_PASSWORD", "S1mpL3webAccess"),
    database=os.getenv("DB_NAME", "prettychs_db")
)

cursor = db.cursor()

# 📥 Seed service types dynamically
cursor.execute("""
    INSERT INTO service_types (name, requires_certification)
    VALUES 
      ('All Services', 0),
      ('Other', 0)
    ON DUPLICATE KEY UPDATE
      requires_certification = VALUES(requires_certification);
""")

db.commit()
cursor.close()
db.close()

print("✅ Service types seeded successfully.")