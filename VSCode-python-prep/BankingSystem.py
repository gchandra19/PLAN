from typing import Optional, List

class BankingSystem:
    def __init__(self):
        self.accounts = {}      # L1: acc_id -> balance (int)
        self.outgoing = {}      # L2 addition: acc_id -> total_outgoing (int)
        self.scheduled = []     # L3 addition: [[exec_ts, pay_id, acc_id, amount, status], ...]
        self.pay_counter = 0    # L3 addition: auto-increment payment ID ("payment1", ...)
        self.history = {}       # L4 addition: acc_id -> [(ts, balance), ...]
        self.merged_into = {}   # L4 addition: old_acc -> (merge_ts, target_acc)

    # --- LEVEL 3 ADDITION: Process Mature Scheduled Cashbacks ---
    def _process(self, timestamp: int) -> None:
        self.scheduled.sort(key=lambda x: x[0])
        for item in self.scheduled:
            exec_ts, pay_id, acc_id, amount, status = item
            if status == "PENDING" and exec_ts <= timestamp:
                # L3 original: target = acc_id
                # L4 update: follow merge chain if original account was merged
                target = acc_id
                while target in self.merged_into:
                    target = self.merged_into[target][1]
                if target in self.accounts:
                    self.accounts[target] += amount
                    self.history[target].append((exec_ts, self.accounts[target]))
                item[4] = "COMPLETED"

    # --- LEVEL 1: Account CRUD & Transfers ---
    def create_account(self, timestamp: int, account_id: str) -> bool:
        # L1 original:
        # if account_id in self.accounts: return False
        # self.accounts[account_id] = 0; return True
        # L3/L4 update: run _process, block merged IDs, init outgoing & history
        self._process(timestamp)
        if account_id in self.accounts or account_id in self.merged_into:
            return False
        self.accounts[account_id] = 0
        self.outgoing[account_id] = 0
        self.history[account_id] = [(timestamp, 0)]
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> Optional[int]:
        # L1 original:
        # if account_id not in self.accounts: return None
        # self.accounts[account_id] += amount; return self.accounts[account_id]
        # L3/L4 update: run _process first and append to self.history
        self._process(timestamp)
        if account_id not in self.accounts:
            return None
        self.accounts[account_id] += amount
        self.history[account_id].append((timestamp, self.accounts[account_id]))
        return self.accounts[account_id]

    def transfer(
        self, timestamp: int, source_account_id: str, target_account_id: str, amount: int
    ) -> Optional[int]:
        # L1 original:
        # validate accounts & balance, move funds, return self.accounts[source_account_id]
        # L2/L3/L4 update: run _process, track self.outgoing, and log self.history
        self._process(timestamp)
        if (
            source_account_id not in self.accounts
            or target_account_id not in self.accounts
            or source_account_id == target_account_id
            or self.accounts[source_account_id] < amount
        ):
            return None
        self.accounts[source_account_id] -= amount
        self.accounts[target_account_id] += amount
        self.outgoing[source_account_id] += amount
        self.history[source_account_id].append((timestamp, self.accounts[source_account_id]))
        self.history[target_account_id].append((timestamp, self.accounts[target_account_id]))
        return self.accounts[source_account_id]

    # --- LEVEL 2: Top-K Multi-Key Sorting ---
    def top_spenders(self, timestamp: int, n: int) -> List[str]:
        # L2 original:
        # ranked = sorted(self.accounts.keys(), key=lambda acc: (-self.outgoing[acc], acc))
        # return [f"{acc}({self.outgoing[acc]})" for acc in ranked[:n]]
        # L3 update: process mature cashbacks before ranking
        self._process(timestamp)
        ranked = sorted(self.accounts.keys(), key=lambda acc: (-self.outgoing[acc], acc))
        return [f"{acc}({self.outgoing[acc]})" for acc in ranked[:n]]

    # --- LEVEL 3: Delayed Cashback Payments ---
    def pay(self, timestamp: int, account_id: str, amount: int) -> Optional[str]:
        self._process(timestamp)
        if account_id not in self.accounts or self.accounts[account_id] < amount:
            return None
        self.accounts[account_id] -= amount
        self.outgoing[account_id] += amount
        self.history[account_id].append((timestamp, self.accounts[account_id]))
        self.pay_counter += 1
        pay_id = f"payment{self.pay_counter}"
        cashback = (amount * 2) // 100
        self.scheduled.append([timestamp + 86400000, pay_id, account_id, cashback, "PENDING"])
        return pay_id

    def get_payment_status(self, timestamp: int, account_id: str, payment: str) -> Optional[str]:
        self._process(timestamp)
        if account_id not in self.accounts:
            return None
        for _, pay_id, orig_acc, _, status in self.scheduled:
            # L3 original: if pay_id == payment and orig_acc == account_id:
            # L4 update: follow merged_into chain on orig_acc
            curr = orig_acc
            while curr in self.merged_into:
                curr = self.merged_into[curr][1]
            if pay_id == payment and curr == account_id:
                return "CASHBACK_RECEIVED" if status == "COMPLETED" else "IN_PROGRESS"
        return None

    # --- LEVEL 4: Entity Merging & Historical Balance ---
    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        self._process(timestamp)
        if account_id_1 not in self.accounts or account_id_2 not in self.accounts or account_id_1 == account_id_2:
            return False
        self.accounts[account_id_1] += self.accounts[account_id_2]
        self.outgoing[account_id_1] += self.outgoing[account_id_2]
        self.history[account_id_1].append((timestamp, self.accounts[account_id_1]))
        self.merged_into[account_id_2] = (timestamp, account_id_1)
        del self.accounts[account_id_2]
        del self.outgoing[account_id_2]
        return True

    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> Optional[int]:
        self._process(timestamp)
        curr = account_id
        while curr in self.merged_into and self.merged_into[curr][0] <= time_at:
            curr = self.merged_into[curr][1]
        if curr not in self.history:
            return None
        ans = None
        for ts, bal in self.history[curr]:
            if ts <= time_at:
                ans = bal
            else:
                break
        return ans

