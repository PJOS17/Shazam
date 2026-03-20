import math

"""
Custom hash table with separate chaining.

This is the CORE data structure for the Mini Shazam project.
You must implement this from scratch — no built-in dicts or hashmaps allowed.

Refer to GUIDE.md, Milestone 1 for detailed instructions.
"""


class HashTable:
    """
    Hash table using separate chaining.

    Each bucket is a Python list of (key, value) pairs.
    When multiple entries hash to the same bucket, they form a "chain."

    You will implement:
      - _hash(key)       : Map an integer key to a bucket index
      - insert(key, value): Add a (key, value) pair to the table
      - lookup(key)       : Retrieve all values associated with a key
      - size()            : Return the total number of stored entries
      - capacity()        : Return the number of buckets
      - load_factor()     : Return entries / capacity
      - stats()           : Return collision statistics as a dict
      - _next_prime(n)    : Find the smallest prime >= n
      - _resize()         : Double capacity and rehash all entries
    """

    DEFAULT_CAPACITY = 10007  # A prime number — why prime? See GUIDE.md

    def __init__(self, capacity=None):
        self._capacity = capacity or self.DEFAULT_CAPACITY
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    # ------------------------------------------------------------------ #
    # Hash function
    # ------------------------------------------------------------------ #

    def _hash(self, key):
        """
        Map an integer key to a bucket index using Knuth multiplicative hash.
        """
        return (int(key) * 2654435761) % self._capacity

    # ------------------------------------------------------------------ #
    # Core operations
    # ------------------------------------------------------------------ #

    def insert(self, key, value):
        """
        Insert a (key, value) pair into the hash table.
        Duplicate keys ARE allowed (separate chaining).
        """
        idx = self._hash(key)
        self._buckets[idx].append((key, value))
        self._size += 1
        if self.load_factor() > 0.75:
            self._resize()

    def lookup(self, key):
        """
        Return a list of ALL values associated with the given key.
        """
        idx = self._hash(key)
        return [v for k, v in self._buckets[idx] if k == key]

    # ------------------------------------------------------------------ #
    # Size & statistics
    # ------------------------------------------------------------------ #

    def size(self):
        """Return the total number of stored entries."""
        return self._size

    def capacity(self):
        """Return the current number of buckets."""
        return self._capacity

    def load_factor(self):
        """Return the load factor: entries / capacity."""
        return self._size / self._capacity

    def stats(self):
        """
        Return a dictionary of collision statistics.
        """
        chain_lengths = [len(b) for b in self._buckets]
        non_empty = [l for l in chain_lengths if l > 0]
        return {
            "capacity": self._capacity,
            "size": self._size,
            "load_factor": round(self._size / self._capacity, 4),
            "empty_buckets": chain_lengths.count(0),
            "max_chain_length": max(chain_lengths) if chain_lengths else 0,
            "avg_chain_length": round(sum(non_empty) / len(non_empty), 4) if non_empty else 0.0,
        }

    # ------------------------------------------------------------------ #
    # Resizing
    # ------------------------------------------------------------------ #

    @staticmethod
    def _next_prime(n):
        """
        Find the smallest prime number >= n.
        """
        if n <= 2:
            return 2
        candidate = n if n % 2 != 0 else n + 1
        while True:
            is_prime = True
            for i in range(3, int(math.isqrt(candidate)) + 1, 2):
                if candidate % i == 0:
                    is_prime = False
                    break
            if is_prime:
                return candidate
            candidate += 2

    def _resize(self):
        """
        Double the capacity (to the next prime) and rehash all entries.
        """
        new_capacity = self._next_prime(self._capacity * 2)
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0
        for bucket in old_buckets:
            for key, value in bucket:
                self.insert(key, value)
