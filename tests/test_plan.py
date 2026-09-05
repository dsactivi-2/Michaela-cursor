import pytest

from michaela.plan import MICHAELA_COLLECTION_PLAN, CollectionPlan, FieldSpec


def test_collection_plan_has_unique_ordered_fields() -> None:
    ids = [field.field_id for field in MICHAELA_COLLECTION_PLAN.fields]

    assert ids[:3] == ["permission", "pain", "energieart"]
    assert MICHAELA_COLLECTION_PLAN.get("termin_start").booking_tools is True


def test_collection_plan_rejects_duplicate_ids() -> None:
    with pytest.raises(ValueError, match="unique"):
        CollectionPlan((FieldSpec("pain", "one"), FieldSpec("pain", "two")))
