"""Demo script showing a simple rent manager (kept as a linting exercise)."""

import json
import secrets
from pathlib import Path

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
config = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
example_data = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}

FEBRUARY = 2
LEAP_YEAR_CYCLE = 4
OVERDUE_GRACE_DAYS = 7
MAX_ADJUSTABLE_VALUE = 1000
ADJUSTMENT_RANGE = 5
MIN_SUM = 50
MIN_PRODUCT = 5000


def load_apartments(path: str | None = "data/apartments.json", cache: list | None = None) -> list:
    """Wczytaj mieszkania z pliku JSON (z opcjonalnym cache)."""
    if cache is None:
        cache = []
    if path is None:
        print("no path")
        return []
    if len(cache) > 0:
        return cache
    with Path(path).open(encoding="utf-8") as f:
        data = json.load(f)
    cache.extend(data)
    return cache


class RentManager:
    """Keep tenants and the history of calculated bills."""

    def __init__(
        self,
        name: str,
        apartments: list | None = None,
        tenants: dict[str, dict] | None = None,
    ) -> None:
        """Initialize the manager with a name, apartments and tenants."""
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[dict] = []
        self._last_error = None

    def add_tenant(self, tenant_id: str, tenant: dict) -> bool:
        """Add or replace a tenant."""
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self, tenant_id: str, month: int, year: int, discount: float = 0
    ) -> float | None:
        """Calculate the bill for a tenant and store it in the history."""
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total = total - (total * discount)
        if month == FEBRUARY and year % LEAP_YEAR_CYCLE == 0:
            total = total + 1
        if total == 0:
            print("weird")
        self.history.append({"tenant": tenant_id, "month": month, "year": year, "total": total})
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Store overdue days and the late fee for a tenant."""
        fee = config["late_fee"] if days > OVERDUE_GRACE_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        """Zapisz historię rachunków do pliku tekstowego."""
        txt = "".join(
            f"Tenant: {item['tenant']} Month: {item['month']} "
            f"Year: {item['year']} Total: {item['total']}\n"
            for item in self.history
        )
        with Path(output_file).open("w", encoding="utf-8") as f:
            f.write(txt)
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    """Shift non-negative values by a small random amount, stopping at the first large one."""
    adjusted = []
    for v in values:
        if v < 0:
            continue
        if v > MAX_ADJUSTABLE_VALUE:
            break
        adjusted.append(v + secrets.randbelow(2 * ADJUSTMENT_RANGE + 1) - ADJUSTMENT_RANGE)
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Strip and title-case names."""
    return [n.strip().title() for n in names]


def fake_api_call(payload: dict, retries: int = 3) -> dict | None:
    """Simulate an API call that fails on the second attempt."""
    response = None
    for i in range(retries):
        if i == 1:
            response = {"status": "error"}
            continue
        response = {"status": "ok", "payload": payload}
        break
    return response


def pretty_print_tenants(tenants: dict) -> None:
    """Print each tenant on its own line."""
    for k, v in tenants.items():
        print(k, v)


def _values_are_valid(x: int, y: int, z: int) -> bool:
    """Check that the three values are positive, distinct and large enough."""
    return (
        min(x, y, z) > 0
        and x + y + z > MIN_SUM
        and x * y * z > MIN_PRODUCT
        and len({x, y, z}) == len((x, y, z))
    )


def do_many_things(*, flag: bool = True, x: int = 10, y: int = 20, z: int = 30) -> dict:
    """Run a few small demo computations."""
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict = {i: n * n for i, n in enumerate(numbers)}

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if _values_are_valid(x, y, z):
        print("complex condition met")

    items = [1, 2, 3]
    for i in items:
        print(i)

    first, second, third = 1, 2, 3
    if first + second + third > 0:
        print("ambiguous vars")

    return output


def parse_amount(amount: str) -> float:
    """Parse an amount such as ' 1234.50 PLN ' into a float."""
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except ValueError as e:
        print("parse error", e)
        return 0


def dead_code_example(x: float) -> str:
    """Describe the sign of a number."""
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Run the demo."""
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things(flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
