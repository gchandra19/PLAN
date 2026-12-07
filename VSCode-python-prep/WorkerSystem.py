from typing import Optional, List

class WorkerSystem:
    def __init__(self):
        self.workers = {}     # L1: wid -> {"pos": str, "comp": int, "in_time": Optional[int], "sessions": list}
        self.promotions = {}  # L3 addition: wid -> [(start_ts, new_pos, new_comp), ...]
        self.double_paid = [] # L4 addition: [(start_ts, end_ts), ...]

    # --- LEVEL 3 ADDITION: Split Active Shift at Promotion Timestamp ---
    def _sync_worker(self, timestamp: int, worker_id: str) -> None:
        if worker_id not in self.workers:
            return
        w = self.workers[worker_id]
        remaining = []
        for start_ts, new_pos, new_comp in sorted(self.promotions.get(worker_id, [])):
            if start_ts <= timestamp:
                if w["in_time"] is not None and w["in_time"] < start_ts:
                    w["sessions"].append((w["in_time"], start_ts, w["pos"], w["comp"]))
                    w["in_time"] = start_ts
                w["pos"] = new_pos
                w["comp"] = new_comp
            else:
                remaining.append((start_ts, new_pos, new_comp))
        self.promotions[worker_id] = remaining

    # --- LEVEL 1: Worker CRUD & Clock In/Out ---
    def add_worker(self, worker_id: str, position: str, compensation: int) -> bool:
        if worker_id in self.workers:
            return False
        self.workers[worker_id] = {"pos": position, "comp": compensation, "in_time": None, "sessions": []}
        return True

    def register(self, worker_id: str, timestamp: int) -> Optional[str]:
        # L1 original:
        # toggle w["in_time"] and append (w["in_time"], timestamp) to w["sessions"]
        # L3 update: sync pending promotions first and store (start, end, pos, comp)
        if worker_id not in self.workers:
            return None
        self._sync_worker(timestamp, worker_id)
        w = self.workers[worker_id]
        if w["in_time"] is None:
            w["in_time"] = timestamp
        else:
            w["sessions"].append((w["in_time"], timestamp, w["pos"], w["comp"]))
            w["in_time"] = None
        return "registered"

    def get(self, worker_id: str) -> Optional[int]:
        # L1 original: return sum(end - start for start, end in self.workers[worker_id]["sessions"])
        # L3 update: unpack 4-tuple (start, end, _, _)
        if worker_id not in self.workers:
            return None
        return sum(end - start for start, end, _, _ in self.workers[worker_id]["sessions"])

    # --- LEVEL 2: Top-N Workers by Position ---
    def top_n_workers(self, n: int, position: str) -> List[str]:
        # L2 original:
        # sum all sessions for workers whose current w["pos"] == position
        # L3 update: sum only the specific session intervals where pos == position
        matches = []
        for wid, w in self.workers.items():
            time_in_pos = sum(end - start for start, end, pos, _ in w["sessions"] if pos == position)
            if w["pos"] == position or time_in_pos > 0:
                matches.append((time_in_pos, wid))
        matches.sort(key=lambda x: (-x[0], x[1]))
        return [f"{wid}({t})" for t, wid in matches[:n]]

    # --- LEVEL 3: Scheduled Promotions & Salary Calculation ---
    def promote(self, worker_id: str, new_position: str, new_compensation: int, start_timestamp: int) -> bool:
        if worker_id not in self.workers:
            return False
        self.promotions.setdefault(worker_id, []).append((start_timestamp, new_position, new_compensation))
        return True

    def calc_salary(self, worker_id: str, start_timestamp: int, end_timestamp: int) -> Optional[int]:
        if worker_id not in self.workers:
            return None
        self._sync_worker(end_timestamp, worker_id)
        total = 0
        for s_start, s_end, _, comp in self.workers[worker_id]["sessions"]:
            ov_start = max(s_start, start_timestamp)
            ov_end = min(s_end, end_timestamp)
            if ov_start < ov_end:
                base = (ov_end - ov_start) * comp
                # L3 original: total += base
                # L4 update: add extra 1x bonus pay for overlap with double_paid windows
                bonus = 0
                for dp_start, dp_end in self.double_paid:
                    d_s, d_e = max(ov_start, dp_start), min(ov_end, dp_end)
                    if d_s < d_e:
                        bonus += (d_e - d_s) * comp
                total += base + bonus
        return total

    # --- LEVEL 4: Double-Paid Periods ---
    def add_double_paid_period(self, start_timestamp: int, end_timestamp: int) -> None:
        self.double_paid.append((start_timestamp, end_timestamp))

