from typing import Optional, List

class LibrarySystem:
    def __init__(self):
        self.books = {}          # L1: book_id -> {"title": str, "holder": Optional[str], "count": int}
        self.reservations = {}   # L3 addition: book_id -> (member_id, expiry_ts)
        self.merged_members = {} # L4 addition: old_member -> active_member
        self.borrow_log = {}     # L4 addition: member_id -> [book_id, ...]

    # --- LEVEL 3 ADDITION: Lazy Reservation Expiration ---
    def _clean_reservation(self, timestamp: int, book_id: str) -> None:
        if book_id in self.reservations:
            _, exp = self.reservations[book_id]
            if timestamp >= exp:
                del self.reservations[book_id]

    # --- LEVEL 4 ADDITION: Follow Merged Member Chain ---
    def _resolve_member(self, member_id: str) -> str:
        while member_id in self.merged_members:
            member_id = self.merged_members[member_id]
        return member_id

    # --- LEVEL 1: Book CRUD & Borrow/Return ---
    def add_book(self, timestamp: int, book_id: str, title: str) -> bool:
        if book_id in self.books:
            return False
        self.books[book_id] = {"title": title, "holder": None, "count": 0}
        return True

    def borrow_book(self, timestamp: int, member_id: str, book_id: str) -> bool:
        # L1 original:
        # if book_id not in self.books or self.books[book_id]["holder"] is not None: return False
        # self.books[book_id]["holder"] = member_id; self.books[book_id]["count"] += 1; return True
        # L3/L4 update: clean expired holds, enforce reservations, block merged member IDs
        if book_id not in self.books or member_id in self.merged_members:
            return False
        self._clean_reservation(timestamp, book_id)
        b = self.books[book_id]
        if b["holder"] is not None:
            return False
        if book_id in self.reservations and self.reservations[book_id][0] != member_id:
            return False
        self.reservations.pop(book_id, None)
        b["holder"] = member_id
        b["count"] += 1
        self.borrow_log.setdefault(member_id, []).append(book_id)
        return True

    def return_book(self, timestamp: int, member_id: str, book_id: str) -> bool:
        # L1 original:
        # if book_id not in self.books or self.books[book_id]["holder"] != member_id: return False
        # L4 update: resolve merged member so active member can return books from old ID
        if book_id not in self.books:
            return False
        active_member = self._resolve_member(member_id)
        b = self.books[book_id]
        if b["holder"] not in (member_id, active_member):
            return False
        b["holder"] = None
        return True

    # --- LEVEL 2: Prefix Search & Most Borrowed ---
    def search_books(self, timestamp: int, prefix: str) -> List[str]:
        matches = [(bid, b["title"]) for bid, b in self.books.items() if b["title"].startswith(prefix)]
        matches.sort(key=lambda x: (x[1], x[0]))
        return [f"{bid}({title})" for bid, title in matches]

    def most_borrowed(self, timestamp: int, n: int) -> List[str]:
        ranked = sorted(self.books.keys(), key=lambda bid: (-self.books[bid]["count"], bid))
        return [f"{bid}({self.books[bid]['count']})" for bid in ranked[:n]]

    # --- LEVEL 3: Timed Reservations ---
    def reserve_book(self, timestamp: int, member_id: str, book_id: str, hold_duration: int) -> bool:
        if book_id not in self.books or member_id in self.merged_members:
            return False
        self._clean_reservation(timestamp, book_id)
        if self.books[book_id]["holder"] is not None or book_id in self.reservations:
            return False
        self.reservations[book_id] = (member_id, timestamp + hold_duration)
        return True

    # --- LEVEL 4: Merge Members ---
    def merge_members(self, timestamp: int, target_member: str, source_member: str) -> bool:
        if target_member == source_member or target_member in self.merged_members or source_member in self.merged_members:
            return False
        for b in self.books.values():
            if b["holder"] == source_member:
                b["holder"] = target_member
        for bid, (mid, exp) in list(self.reservations.items()):
            if mid == source_member:
                self.reservations[bid] = (target_member, exp)
        self.borrow_log.setdefault(target_member, []).extend(self.borrow_log.pop(source_member, []))
        self.merged_members[source_member] = target_member
        return True

