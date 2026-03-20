"""
Live recognition script — records from your microphone and identifies the song.
Usage: python scripts/live_recognize.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.database import SongDatabase
from src.recognize import record_and_recognize

db = SongDatabase.load("data/database.json")
print("\n🎵 Play a song near your microphone!")
record_and_recognize(db, duration=5)
