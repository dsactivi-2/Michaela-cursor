import json

from michaela.events import EventJournal


def test_event_journals_are_isolated_per_call() -> None:
    first = EventJournal(call_id="call-1")
    second = EventJournal(call_id="call-2")

    first.record("permission", erlaubt=True)
    second.record("permission", erlaubt=False)

    assert first.snapshot()["events"][0]["call_id"] == "call-1"
    assert second.snapshot()["events"][0]["call_id"] == "call-2"
    assert len(first.snapshot()["events"]) == 1
    assert len(second.snapshot()["events"]) == 1


def test_event_journal_redacts_free_text_and_identifiers() -> None:
    journal = EventJournal(call_id="call-1")

    event = journal.record(
        "tool",
        antwort="My name and tariff",
        satz="My phone number is 123",
        kunden_id="K-123",
        room="room-secret",
        grund="contains a private name",
        zeitraum="call me after my medical visit",
        status=200,
    )

    assert event["antwort"] == "[redacted]"
    assert event["satz"] == "[redacted]"
    assert event["kunden_id"] == "[redacted]"
    assert event["room"] == "[redacted]"
    assert event["grund"] == "[redacted]"
    assert event["zeitraum"] == "[redacted]"
    assert event["status"] == 200


def test_event_file_is_opt_in_and_contains_only_redacted_data(tmp_path) -> None:
    path = tmp_path / "events.jsonl"
    journal = EventJournal(call_id="call-1", log_path=path)

    journal.record("pain", antwort="private tariff details")

    stored = json.loads(path.read_text().strip())
    assert stored["antwort"] == "[redacted]"
    assert stored["call_id"] == "call-1"
