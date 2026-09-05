from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FieldSpec:
    field_id: str
    description: str
    booking_tools: bool = False


@dataclass(frozen=True, slots=True)
class CollectionPlan:
    fields: tuple[FieldSpec, ...]

    def __post_init__(self) -> None:
        ids = [field.field_id for field in self.fields]
        if len(ids) != len(set(ids)):
            raise ValueError("collection field IDs must be unique")

    def get(self, field_id: str) -> FieldSpec:
        for field in self.fields:
            if field.field_id == field_id:
                return field
        raise KeyError(field_id)


MICHAELA_COLLECTION_PLAN = CollectionPlan(
    fields=(
        FieldSpec(
            "permission",
            "Permission für den Tarifcheck; keine Zeit führt nur zum Rückruf.",
        ),
        FieldSpec("pain", "Ein kurzer Bedarfssatz: zu teuer oder Tarif unklar."),
        FieldSpec("energieart", "Energieart geschlossen als strom oder strom_und_gas."),
        FieldSpec("aktueller_versorger", "Aktuelle Anbieter passend zur Energieart."),
        FieldSpec(
            "jahresverbrauch", "Ungefährer Jahresverbrauch; unbekannt ist zulässig."
        ),
        FieldSpec("jahresgrundpreis", "Optionaler jährlicher Grundpreis."),
        FieldSpec("kwh_preis", "Arbeitspreis nur, wenn der Verbrauch unbekannt ist."),
        FieldSpec("zaehlernummer", "Optionale Zählernummer, ohne Nachdruck."),
        FieldSpec("outcome", "Geschlossenes Gesprächsergebnis aus dem Outcome-Enum."),
        FieldSpec("nein_art", "Nur bei Ablehnung: weich oder hart."),
        FieldSpec("grund", "Kurzer Abschluss- oder Ablehnungsgrund."),
        FieldSpec("termin_art", "termin führt zu human, interessiert zu ai."),
        FieldSpec(
            "termin_start",
            "Nur die Startzeit eines erfolgreich gebuchten Slots.",
            booking_tools=True,
        ),
        FieldSpec("termin_ende", "Deterministisch Terminstart plus dreißig Minuten."),
    )
)
