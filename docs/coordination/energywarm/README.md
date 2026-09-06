# EnergyWarm coordination: livekit

Gemeinsame Steuerung: `/Users/activi/Documents/ChatGPT/EnergyWarm Supervisor`. Lies dort PROJECTS.json, HANDOVER_SETUP.md, PLAN.md, DECISIONS.md, CONTRACTS.md, OPERATIONS.md und ACCEPTANCE.md.
Linear: [EnergyWarm – Produktionsfreigabe](https://linear.app/activi/project/energywarm-produktionsfreigabe-5f875586f3ca). Native Linear-MCP-Verbindung; Rollenlabel `stack:livekit`. Aktuelle ACT-Tickets über LINEAR_IMPORT_RECEIPT.json im Supervisor-Ordner zuordnen; Seed nicht neu importieren.

Beim ersten Start `rtk proxy python3 scripts/coordination_probe.py` ausführen. Der Bericht gilt nur für diese Codex-Aufgabe. Bei fehlendem Zugriff nur die konkret benötigte Leseberechtigung melden und sichere eigene Arbeit fortsetzen.

Ein aktiver Claim pro Ticket. Eigene Berichte als neue datierte Dateien in `reports/` gemäß Supervisor-Vorlage templates/REPORT.md; bestehende Berichte nicht überschreiben. Gemeinsame Verträge nur vorschlagen; der Supervisor integriert sie. Technische Änderungen bleiben im eigenen Repository.

Neue PBX: FreeSWITCH/FusionPBX im Projekt FreeSwitch & FusionPBX Gui. GOno PBX ist Legacy und bleibt unverändert. Den aktuellen Entscheidungsstand und die geltenden Freigaben im Supervisor prüfen. Diese Koordinationsanbindung startet selbst keine Worker-Aufgaben oder produktiven Aktionen.
