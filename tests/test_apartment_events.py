import pytest

from src.manager import Manager
from src.models import ApartmentEvent, Parameters


def test_load_apartment_events():
    manager = Manager(Parameters())
    assert manager.apartment_events == []

    manager.load_additional_data()

    assert len(manager.apartment_events) == 3
    for event in manager.apartment_events:
        assert isinstance(event, ApartmentEvent)
        assert event.apartment == 'apart-polanka'


def test_apartment_events_report():
    manager = Manager(Parameters())
    manager.load_additional_data()

    report = manager.generate_apartment_events_report('apart-polanka')
    assert len(report) == 3

    manager.apartment_events[0].solved = True
    report = manager.generate_apartment_events_report('apart-polanka')
    assert len(report) == 2

    report = manager.generate_apartment_events_report('apart-polanka', only_unsolved=False)
    assert len(report) == 3


def test_apartment_events_report_invalid_key():
    manager = Manager(Parameters())
    manager.load_additional_data()

    with pytest.raises(ValueError):
        manager.generate_apartment_events_report('non-existing-apartment')