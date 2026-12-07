import json
from pathlib import Path

import pytest
from pydantic import BaseModel

from src.models import Apartment, ApartmentEvent, Bill, Tenant, TenantBlacklistEntry, Transfer


@pytest.mark.parametrize(
    ("model", "wrong_data"),
    [
        (Apartment, []),
        (Tenant, []),
        (TenantBlacklistEntry, {}),
        (Transfer, {}),
        (Bill, {}),
        (ApartmentEvent, {}),
    ],
)
def test_from_json_file_wrong_type(
    tmp_path: Path, model: type[BaseModel], wrong_data: dict[str, object] | list[object]
) -> None:
    path = tmp_path / "data.json"
    path.write_text(json.dumps(wrong_data), encoding="utf-8")

    with pytest.raises(TypeError):
        model.from_json_file(str(path))
