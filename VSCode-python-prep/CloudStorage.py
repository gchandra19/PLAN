from typing import Optional, List

class CloudStorage:
    def __init__(self):
        self.files = {}    # L1: name -> size | L3 update: name -> (size, owner)
        self.users = {}    # L3 addition: user_id -> {"cap": int, "used": int}
        self.backups = {}  # L4 addition: user_id -> {name: size}

    # --- LEVEL 1: File CRUD ---
    def add_file(self, name: str, size: int) -> bool:
        # L1 original:
        # if name in self.files: return False
        # self.files[name] = size; return True
        # L3 update: delegate to "admin" user with unlimited capacity
        return self.add_file_by("admin", name, size) is not None

    def copy_file(self, name_from: str, name_to: str) -> bool:
        # L1 original:
        # if name_from not in self.files or name_to in self.files: return False
        # self.files[name_to] = self.files[name_from]; return True
        # L3 update: unpack (size, owner) and enforce owner's storage capacity
        if name_from not in self.files or name_to in self.files:
            return False
        size, owner = self.files[name_from]
        if owner != "admin":
            u = self.users[owner]
            if u["used"] + size > u["cap"]:
                return False
            u["used"] += size
        self.files[name_to] = (size, owner)
        return True

    def get_file_size(self, name: str) -> Optional[int]:
        # L1 original: return self.files.get(name)
        # L3 update: extract size from (size, owner) tuple
        return self.files[name][0] if name in self.files else None

    # --- LEVEL 2: Prefix/Suffix Search & Multi-Key Sort ---
    def find_file(self, prefix: str, suffix: str) -> List[str]:
        # L2 original:
        # matches = [(name, size) for name, size in self.files.items() if name.startswith(prefix) and name.endswith(suffix)]
        # L3 update: unpack (size, _) tuple
        matches = [
            (name, size)
            for name, (size, _) in self.files.items()
            if name.startswith(prefix) and name.endswith(suffix)
        ]
        matches.sort(key=lambda x: (-x[1], x[0]))
        return [f"{name}({size})" for name, size in matches]

    # --- LEVEL 3: User Quotas & Capacity Limits ---
    def add_user(self, user_id: str, capacity: int) -> bool:
        if user_id in self.users:
            return False
        self.users[user_id] = {"cap": capacity, "used": 0}
        return True

    def add_file_by(self, user_id: str, name: str, size: int) -> Optional[int]:
        if name in self.files:
            return None
        if user_id != "admin":
            if user_id not in self.users:
                return None
            u = self.users[user_id]
            if u["used"] + size > u["cap"]:
                return None
            u["used"] += size
            self.files[name] = (size, user_id)
            return u["cap"] - u["used"]
        self.files[name] = (size, "admin")
        return 0

    def update_capacity(self, user_id: str, capacity: int) -> Optional[int]:
        if user_id not in self.users:
            return None
        u = self.users[user_id]
        u["cap"] = capacity
        if u["used"] <= capacity:
            return 0
        user_files = sorted(
            [(name, size) for name, (size, owner) in self.files.items() if owner == user_id],
            key=lambda x: (-x[1], x[0]),
        )
        removed = 0
        for name, size in user_files:
            if u["used"] <= capacity:
                break
            del self.files[name]
            u["used"] -= size
            removed += 1
        return removed

    # --- LEVEL 4: User Backup & Restore ---
    def backup_user(self, user_id: str) -> Optional[int]:
        if user_id not in self.users:
            return None
        snap = {name: size for name, (size, owner) in self.files.items() if owner == user_id}
        self.backups[user_id] = snap
        return len(snap)

    def restore_user(self, user_id: str) -> Optional[int]:
        if user_id not in self.users:
            return None
        for name in [n for n, (_, owner) in self.files.items() if owner == user_id]:
            del self.files[name]
        u = self.users[user_id]
        u["used"] = 0
        restored = 0
        for name, size in self.backups.get(user_id, {}).items():
            if name not in self.files and u["used"] + size <= u["cap"]:
                self.files[name] = (size, user_id)
                u["used"] += size
                restored += 1
        return restored

