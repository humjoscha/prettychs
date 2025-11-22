import sys
import os
sys.path.append(os.path.abspath(".."))

try:
    from prettychs.db import db
    print("✅ models.py imported successfully.")
except Exception as e:
    print("❌ Import failed:", e)