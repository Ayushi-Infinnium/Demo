import os
import time

db_path = r"clarity_guard.db"

try:
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Database deleted: {}".format(db_path))
    else:
        print("Database file not found")
except Exception as e:
    print("Error: {}".format(e))

# Verify deletion
time.sleep(0.5)
if os.path.exists(db_path):
    print("[!] Database file still exists")
else:
    print("[OK] Database cleared successfully")