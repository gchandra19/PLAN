from typing import Optional, List

class TaskSystem:
    def __init__(self):
        self.tasks = {}     # L1: task_id -> {"user": Optional[str], "prio": int, "status": str, "due": Optional[int]}
        self.snapshots = [] # L4 addition: [(timestamp, state_copy)]

    # --- LEVEL 3 ADDITION: Auto-Expire Overdue Tasks ---
    def _refresh(self, timestamp: int) -> None:
        for t in self.tasks.values():
            if t["status"] == "OPEN" and t["due"] is not None and timestamp >= t["due"]:
                t["status"] = "EXPIRED"

    # --- LEVEL 1: Task CRUD ---
    def create_task(self, timestamp: int, task_id: str, priority: int) -> bool:
        # L1 original: if task_id in self.tasks: return False
        # L3 update: call _refresh(timestamp) first
        self._refresh(timestamp)
        if task_id in self.tasks:
            return False
        self.tasks[task_id] = {"user": None, "prio": priority, "status": "OPEN", "due": None}
        return True

    def assign_task(self, timestamp: int, task_id: str, user_id: str) -> bool:
        # L1 original: assign user if task_id in self.tasks and status == "OPEN"
        # L3 update: call _refresh(timestamp) first so expired tasks cannot be assigned
        self._refresh(timestamp)
        if task_id not in self.tasks or self.tasks[task_id]["status"] != "OPEN":
            return False
        self.tasks[task_id]["user"] = user_id
        return True

    def complete_task(self, timestamp: int, task_id: str) -> bool:
        # L1 original: set status = "DONE" if task_id in self.tasks and status == "OPEN"
        # L3 update: call _refresh(timestamp) first so expired tasks cannot be completed
        self._refresh(timestamp)
        if task_id not in self.tasks or self.tasks[task_id]["status"] != "OPEN":
            return False
        self.tasks[task_id]["status"] = "DONE"
        return True

    # --- LEVEL 2: Priority Queue & Leaderboard ---
    def get_open_tasks(self, timestamp: int, user_id: str) -> List[str]:
        # L2 original: filter user == user_id and status == "OPEN", sort by (-prio, task_id)
        # L3 update: call _refresh(timestamp) first so overdue tasks are excluded
        self._refresh(timestamp)
        matches = [
            (t["prio"], tid)
            for tid, t in self.tasks.items()
            if t["user"] == user_id and t["status"] == "OPEN"
        ]
        matches.sort(key=lambda x: (-x[0], x[1]))
        return [f"{tid}({prio})" for prio, tid in matches]

    def top_completers(self, timestamp: int, n: int) -> List[str]:
        # L2 original: count status == "DONE" per user, sort by (-count, user_id)
        # L3 update: call _refresh(timestamp) first
        self._refresh(timestamp)
        counts = {}
        for t in self.tasks.values():
            if t["status"] == "DONE" and t["user"] is not None:
                counts[t["user"]] = counts.get(t["user"], 0) + 1
        ranked = sorted(counts.keys(), key=lambda u: (-counts[u], u))
        return [f"{u}({counts[u]})" for u in ranked[:n]]

    # --- LEVEL 3: Deadlines ---
    def set_deadline(self, timestamp: int, task_id: str, ttl: int) -> bool:
        self._refresh(timestamp)
        if task_id not in self.tasks or self.tasks[task_id]["status"] != "OPEN":
            return False
        self.tasks[task_id]["due"] = timestamp + ttl
        return True

    # --- LEVEL 4: Checkpoint & Rollback ---
    def checkpoint(self, timestamp: int) -> int:
        self._refresh(timestamp)
        snap = {tid: dict(data) for tid, data in self.tasks.items()}
        self.snapshots.append((timestamp, snap))
        return sum(1 for t in snap.values() if t["status"] == "OPEN")

    def rollback(self, timestamp: int, target_timestamp: int) -> bool:
        for s_ts, snap in reversed(self.snapshots):
            if s_ts <= target_timestamp:
                self.tasks = {
                    tid: {
                        **data,
                        "due": None if data["due"] is None else timestamp + (data["due"] - s_ts),
                    }
                    for tid, data in snap.items()
                }
                return True
        return False
