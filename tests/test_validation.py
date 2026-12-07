import pytest

from src.manager import Manager
from src.models import ApartmentSettlement, Parameters


def test_invalid_month_raises_error():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_settlement("apart-polanka", 2025, 13)
    with pytest.raises(ValueError):
        manager.get_debtors("apart-polanka", 2025, 0)
    with pytest.raises(ValueError):
        manager.has_any_bills("apart-polanka", 2025, 13)

    bad_settlement = ApartmentSettlement(
        key="x", apartment="apart-polanka", month=13, year=2025, total_due_pln=0.0
    )
    with pytest.raises(ValueError):
        manager.create_tenants_settlements(bad_settlement)


def test_unknown_apartment():
    manager = Manager(Parameters())

    assert manager.get_settlement("non-existing", 2025, 1) is None

    unknown_settlement = ApartmentSettlement(
        key="x", apartment="non-existing", month=1, year=2025, total_due_pln=0.0
    )
    assert manager.create_tenants_settlements(unknown_settlement) is None

    with pytest.raises(ValueError):
        manager.has_any_bills("non-existing", 2025, 1)
