import threading
import time
from app.db.sqlite_handler import get_connection
import requests
from app.config import API_URL

def sync_loop():
    while True:
        # check internet, push & pull data
        time.sleep(10)

def start_sync():
    threading.Thread(target=sync_loop, daemon=True).start()
