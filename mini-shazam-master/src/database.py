"""
Song database: wraps the custom hash table to index and store fingerprints.

Refer to GUIDE.md, Milestone 3 for detailed instructions.
"""

import json
import os

from src.fingerprint import fingerprint_audio
from src.hash_table import HashTable
from src.utils import load_audio


class SongDatabase:
    """
    Manages a library of indexed songs using YOUR custom HashTable.
    """

    def __init__(self):
        self.table = HashTable()
        self.song_names = {}  # song_id -> song name
        self._next_id = 0

    def get_song_name(self, song_id):
        """Look up a song's name by its ID. Provided for you."""
        return self.song_names.get(song_id, f"Unknown (id={song_id})")

    # ------------------------------------------------------------------ #
    # Indexing
    # ------------------------------------------------------------------ #

    def index_song(self, filepath, song_name=None):
        """
        Load an audio file, fingerprint it, and insert all fingerprints
        into the hash table.
        """
        audio, sr = load_audio(filepath)
        fingerprints = fingerprint_audio(audio, sr)

        song_id = self._next_id
        self._next_id += 1

        if song_name is None:
            song_name = os.path.splitext(os.path.basename(filepath))[0]

        self.song_names[song_id] = song_name

        for hash_val, time_offset in fingerprints:
            self.table.insert(hash_val, (song_id, time_offset))

        print(f"  Indexed '{song_name}' (id={song_id}, {len(fingerprints)} fingerprints)")
        return song_id

    def index_directory(self, directory):
        """
        Index all .wav files in a directory.
        """
        wav_files = sorted(
            f for f in os.listdir(directory) if f.lower().endswith(".wav")
        )
        print(f"Indexing {len(wav_files)} songs from '{directory}'...")
        for filename in wav_files:
            filepath = os.path.join(directory, filename)
            self.index_song(filepath)
        print(f"Done. Hash table stats: {self.table.stats()}")

    # ------------------------------------------------------------------ #
    # Serialization
    # ------------------------------------------------------------------ #

    def save(self, filepath):
        """
        Serialize the database to a JSON file.
        """
        entries = []
        for bucket in self.table._buckets:
            for key, (song_id, time_offset) in bucket:
                entries.append([int(key), int(song_id), int(time_offset)])

        data = {
            "song_names": {str(k): v for k, v in self.song_names.items()},
            "next_id": self._next_id,
            "capacity": self.table.capacity(),
            "entries": entries,
        }

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(data, f)
        print(f"Database saved to {filepath} ({len(entries)} entries)")

    @classmethod
    def load(cls, filepath):
        """
        Load a database from a JSON file.
        """
        with open(filepath, "r") as f:
            data = json.load(f)

        db = cls()
        db.song_names = {int(k): v for k, v in data["song_names"].items()}
        db._next_id = data["next_id"]
        db.table = HashTable(capacity=data["capacity"])

        for key, song_id, time_offset in data["entries"]:
            db.table.insert(key, (song_id, time_offset))

        print(f"Database loaded from {filepath} ({len(data['entries'])} entries)")
        return db
