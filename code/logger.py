import os
import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LOG_DIR = os.path.join(BASE_DIR, "data", "logs")
LOG_PATH = os.path.join(LOG_DIR, "log.txt")

os.makedirs(LOG_DIR, exist_ok=True)

def log(step, message):
    timestamp = datetime.datetime.now().isoformat()

    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] [{step}] {message}\n")