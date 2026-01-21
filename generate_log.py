import os
import random
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "server_log_generated.txt")

ips = [f"192.168.1.{i}" for i in range(1, 100)]
methods = ["GET", "POST", "PUT", "DELETE"]
status_codes = [200, 200, 200, 404, 403, 500]

start_time = datetime.now()

with open(LOG_FILE, "w", encoding="utf-8") as f:
    for _ in range(50000):
        timestamp = start_time + timedelta(seconds=random.randint(1, 100000))
        f.write(
            f"{timestamp} "
            f"{random.choice(ips)} "
            f"{random.choice(methods)} "
            f"{random.choice(status_codes)}\n"
        )

print("Log file generated successfully:", LOG_FILE)
