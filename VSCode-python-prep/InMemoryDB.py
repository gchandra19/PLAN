from typing import Optional, List

class InMemoryDB:
    def __init__(self):
        self.db = {}       # L1: key -> {field: value} | L3 update: key -> {field: (value, expiry)}
        self.backups = []  # L4 addition: [(timestamp, snapshot)]

    # --- LEVEL 3 ADDITION: Lazy Expiration Helper ---
    def _get_valid(self, timestamp: int, key: str, field: str) -> Optional[str]:
        item = self.db.get(key, {}).get(field)
        if not item:
            return None
        val, exp = item
        if exp is not None and timestamp >= exp:
            del self.db[key][field]
            return None
        return val

    # --- LEVEL 1: Basic CRUD ---
    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        # L1 original: self.db.setdefault(key, {})[field] = value
        # L3 update: store tuple with None expiry (clears any previous TTL)
        self.db.setdefault(key, {})[field] = (value, None)

    def get(self, timestamp: int, key: str, field: str) -> Optional[str]:
        # L1 original: return self.db.get(key, {}).get(field)
        # L3 update: delegate to _get_valid to check expiration
        return self._get_valid(timestamp, key, field)

    def compare_and_set(
        self, timestamp: int, key: str, field: str, expected_value: str, new_value: str
    ) -> bool:
        # L1 original: if self.db.get(key, {}).get(field) == expected_value: self.db[key][field] = new_value
        # L3 update: check _get_valid and store (new_value, None)
        if self._get_valid(timestamp, key, field) == expected_value:
            self.db[key][field] = (new_value, None)
            return True
        return False

    def compare_and_delete(
        self, timestamp: int, key: str, field: str, expected_value: str
    ) -> bool:
        # L1 original: if self.db.get(key, {}).get(field) == expected_value: del self.db[key][field]
        # L3 update: check _get_valid before deleting
        if self._get_valid(timestamp, key, field) == expected_value:
            del self.db[key][field]
            return True
        return False

    # --- LEVEL 2: Scan & Prefix Filter ---
    def scan(self, timestamp: int, key: str) -> List[str]:
        # L2 original: return [f"{f}({v})" for f, v in sorted(self.db.get(key, {}).items())]
        # L3 update: iterate over list(...) of keys and filter via _get_valid
        res = []
        for f in sorted(list(self.db.get(key, {}).keys())):
            val = self._get_valid(timestamp, key, f)
            if val is not None:
                res.append(f"{f}({val})")
        return res

    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> List[str]:
        # L2 original: return [f"{f}({v})" for f, v in sorted(self.db.get(key, {}).items()) if f.startswith(prefix)]
        # L3 update: reuse self.scan so expired items are already filtered out
        return [s for s in self.scan(timestamp, key) if s.startswith(prefix)]

    # --- LEVEL 3: TTL Operations ---
    def set_with_ttl(
        self, timestamp: int, key: str, field: str, value: str, ttl: int
    ) -> None:
        self.db.setdefault(key, {})[field] = (value, timestamp + ttl)

    def compare_and_set_with_ttl(
        self, timestamp: int, key: str, field: str, expected_value: str, new_value: str, ttl: int
    ) -> bool:
        if self._get_valid(timestamp, key, field) == expected_value:
            self.db[key][field] = (new_value, timestamp + ttl)
            return True
        return False

    # --- LEVEL 4: Backup & Restore ---
    def backup(self, timestamp: int) -> int:
        snapshot = {}
        for key in list(self.db.keys()):
            valid_fields = {}
            for field in list(self.db[key].keys()):
                val = self._get_valid(timestamp, key, field)
                if val is not None:
                    valid_fields[field] = self.db[key][field]
            if valid_fields:
                snapshot[key] = valid_fields
        self.backups.append((timestamp, snapshot))
        return len(snapshot)

    def restore(self, timestamp: int, timestamp_to_restore: int) -> None:
        for b_ts, snapshot in reversed(self.backups):
            if b_ts <= timestamp_to_restore:
                new_db = {}
                for key, fields in snapshot.items():
                    new_db[key] = {}
                    for field, (val, exp) in fields.items():
                        new_exp = None if exp is None else timestamp + (exp - b_ts)
                        new_db[key][field] = (val, new_exp)
                self.db = new_db
                break
