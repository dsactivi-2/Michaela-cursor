# Michaela Original und Simulation V3: Dokumentenvergleich

Datum: 2026-09-09. Status: **PASS_WITH_GAPS**. Recherche der vorhandenen Projektdokumente; keine neue Prüfung von Agentenverhalten, keine Tests, Provideraufrufe oder externen Änderungen. Historische Testergebnisse werden ausdrücklich als historische Angaben wiedergegeben. Aktueller Quellvergleich und aktuelle Testläufe sind eine getrennte Prüfung.

## Kernergebnis

Die beiden Ordner dokumentieren denselben deutschsprachigen StepEnergy-Outbound-Agenten und dieselbe Grundarchitektur. V3 ist eine isolierte Vorbereitungskopie mit erweitertem Simulationssystem und lokalen Telefonie-Komponententests. Der Name V3 und die größere Testsuite belegen keine bessere Gesprächsqualität oder Produktionsabnahme. README.md und docs/current-agent-audit.md wurden in dieser Recherche mittels `cmp -s` in beiden Ordnern bytegleich vorgefunden. [Original-README](</Users/activi/Documents/ChatGPT/Livekit agent/README.md>), [V3-README](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/README.md>), [V3-Umsetzungsstand](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/simulation-implementation/README.md>)

ADR-005 weist dem Original die Koordinationsrolle und den Referenzstand zu; technische Vorbereitung und spätere ticketbezogene Korrekturen gehören nach V3. Übernahme erfordert einen konkreten geprüften Auftrag, keine pauschale Synchronisation. Es handelt sich weiterhin um eine LiveKit-Workerrolle mit zwei Arbeitsbereichen. [ADR-005](</Users/activi/Documents/ChatGPT/EnergyWarm Supervisor/docs/decisions/ADR-005-livekit-v3-workflow.md>)

## Dokumentierte Unterschiede

| Aspekt | Original | Simulation V3 | Aussagegrenze |
|---|---|---|---|
| Fachlicher Zweck | Identität, Gesprächserlaubnis, Tarifdatenerfassung, menschlicher Termin oder AI-Rückruf | Derselbe Zweck | Gemeinsame README, keine eigenständige neue Persona belegt. |
| Grundarchitektur | CallState, EnergyBackend, EventJournal, CollectionPlan, finaler Ergebnisexport | Dieselbe ADR-0001-Basis | Architekturbeschreibung, keine unabhängige Prüfung jedes Pfads. |
| Testsystem | Historischer Plan nennt 13 bestehende Repo-Szenarien; 276 V3-Fälle damals nur geplant | 276 angelegte Fälle in 92 Dateien: 237 Text, 18 Audio, 21 Ereignisse | Angelegt ist nicht ausgeführt. |
| Fachliche Testaktionen | Planung bemängelt übersprungene Buchungs-/Backendpfade im damaligen Simulationsschalter | Dokumentiert echte Bestätigungs-/Slotprüfungen mit zustandsbehaftetem Fake-Backend | V3-Nachweis lokal; echte n8n-Verträge separat. |
| Kampagnensteuerung | Im historischen Plan noch fehlend | Drei Fälle je Runde, maximal vier rote Runden; Checkpoint nach Grün, Blockierung bei unvollständigem Nachweis | Keine dokumentierte vollständige Gesprächskampagne. |
| Messung und Artefakte | Historischer Plan benennt Lücken bei Reports, Metriken und Vergleich | Manifeste, Quell-/Test-/Lock-Hashes, SessionReport, Transkript, Metriken, Backend-/Statebelege, Prüfsummen, Comparator | Instrumentierung laut Dokumentation implementiert; Live-Verdrahtung unbestätigt. |
| Telefonie | Reale SIP-/Outcome-Nachweise offen | Lokaler CallControl mit SQLite-Transaktion und zwölf grünen Ereignisfällen | LocalCallConnection ist ein Testtransport; kein echter SIP-Anruf. |
| Betriebsrolle | Geschützte Referenz und Koordinationswurzel | Isolierte Testkopie, die laut Umsetzungsstand normale Agentenjobs verweigert | Kein fertig übernommener Produktionsnachfolger. |

Quellen: [Gemeinsame Architektur](</Users/activi/Documents/ChatGPT/Livekit agent/docs/decisions/0001-call-scoped-architecture.md>), [ursprünglicher Bestandsbericht](</Users/activi/Documents/ChatGPT/Livekit agent/docs/testing-system/bestandsbericht.md>), [V3-Umsetzungsstand](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/simulation-implementation/README.md>), [Telefonie-Runbook](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/simulation-implementation/TELEPHONY-RUNBOOK.md>).

## Fachliche Entscheidungen in V3 sind nicht automatisch fertige Funktionen

- **Andere Person am Telefon:** Haushalt/Anschluss klären, Zielperson erfragen oder der anderen Person eigene Beratung anbieten; Angaben dürfen nicht dem ursprünglichen Lead zugeordnet werden. Das ADR verlangt ausdrücklich noch Implementierungs- und Testnachweise. [Entscheidung](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/decisions/2026-09-06-wrong-person-routing.md>)
- **Kontakte und Gas:** zuletzt ausdrücklich bestätigte Kontaktkorrekturen übernehmen, Strom-/Gasfelder trennen; 70 % Strom und 30 % Strom plus Gas als Betriebsmix. Der lokale Kontakt-Ergebnisvertrag ist keine bestätigte Änderung des produktiven n8n-Vertrags. Das Dokument erklärt ausdrücklich, Agentenlogik nicht durch diese Dokumentation vorab optimiert zu haben. [Entscheidung](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/decisions/2026-09-06-simulation-contact-and-gas.md>)
- **Telefonie:** Mailbox ohne Nachricht beenden; keine Antwort nach sieben bis acht gemeldeten Ringzyklen, Besetzt und Abweisung einmalig zur Wiedereinreihung übergeben. Zwölf lokale Fälle bestanden laut Runbook; echte Erkennung, Ringkadenz und externe Übergabe bleiben offen. [Telefonie-Entscheidung](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/decisions/2026-09-06-telephony-outcomes.md>), [Runbook](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/simulation-implementation/TELEPHONY-RUNBOOK.md>)
- **Providerfehler:** funktionierenden Ersatz nutzen, sonst Verbindung ohne erforderliche Ansage beenden. Neun STT-/LLM-/TTS-Ereignisfälle sind fachlich entschieden, aber deren dedizierte Treiber/technische Verdrahtung laut ADR weiterhin offen. [Entscheidung](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/decisions/2026-09-06-provider-failure-policy.md>)
- **Wiederanrufe:** n8n verantwortet Leads, Zeitfenster und Versuchslimits. V3s SQLite-Queue bleibt Testprototyp; ihr WAITING_FOR_CALL_RULES-Status ist kein fehlender Nutzerentscheid und keine produktive Leadverwaltung. [Zuständigkeitskorrektur](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/decisions/2026-09-06-n8n-retry-ownership.md>)

## Frühere Testergebnisse und scheinbare Widersprüche

| Quelle/Stand | Dokumentierter Befund | Richtige Interpretation |
|---|---|---|
| Audit 05.09.2026 | 2,7/5; im ursprünglichen Snapshot sechs Helper-Tests und erhebliche Blocker | Historische Note, nicht aktuelle Bewertung. |
| Nachtrag im selben Audit | 41 deterministische Tests, behobene lokale Befunde, Ruff und Wheel grün | Späterer Stand innerhalb derselben Datei; überschreibt historische Blockerbewertung nicht vollständig redaktionell. |
| Testsystemplan 05.09.2026 | 52 Tests, 276 Fälle geplant, null angelegt/ausgeführt | Planungsstand vor V3-Implementierung. |
| Original-Koordinationspilot 06.09.2026 | 79 Tests bestanden; Ruff src/tests/scripts grün | Neuerer dokumentierter Original-Nachweis; keine neue Verifikation am 09.09. |
| V3-Umsetzungsstand 06.09.2026 | 132 Python-Tests; zwölf lokale Telefonie-Ereignisfälle; vier Checkpoints | Historischer Komponentennachweis, keine Gesprächs-/Audioabnahme. |

Quellen: [Audit inklusive Nachtrag](</Users/activi/Documents/ChatGPT/Livekit agent/docs/current-agent-audit.md>), [Testsystem-Verifikation](</Users/activi/Documents/ChatGPT/Livekit agent/docs/testing-system/verifikation.md>), [Original-Pilotbericht](</Users/activi/Documents/ChatGPT/Livekit agent/docs/coordination/energywarm/reports/20260906T173909Z-livekit-01a077bf-3ddc-7a42-9c46-f9d0795b274f-ACT-54.md>), [V3-Umsetzungsstand](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/simulation-implementation/README.md>).

Beide Ordner bewahren historische Dokumente. Insbesondere V3 erklärt docs/testing-system ausdrücklich zum historischen Plan. Die dortige Aussage „noch nicht implementiert“ widerspricht deshalb nicht dem späteren V3-Umsetzungsstand. Dessen Gesamtstatus bleibt PASS_WITH_GAPS: keine gestartete Gesprächs-/Audio-Kampagne, keine belegte Langfuse-Anbindung und keine gemessene Lastprüfung. Die detaillierte V3-Falltabelle benutzt für manche Providerfälle noch BLOCKED_CONTRACT, obwohl das neuere Provider-ADR die fachliche Frage als entschieden und die technische Verdrahtung als fehlend bezeichnet. [V3-Umsetzungsstand](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/simulation-implementation/README.md>), [Provider-ADR](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/decisions/2026-09-06-provider-failure-policy.md>)

Eine weitere ausdrückliche Korrektur betrifft Ablehnungen: Die Prüfung vom 06.09. nennt PermissionTask und NeinArtTask damals identisch in Original und Kopie, keinen Drei-Nein-Zähler und eine Vermischung von Ablehnung mit Rückruf. Sie erklärt die frühere pauschale Aussage einer bereits sauberen Ablehnungsbehandlung für falsch. Dies ist ein wichtiger Prüfhinweis für den aktuellen Quellvergleich, kein neu ausgeführter Repro. [Ablehnungsbefund](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/simulation-implementation/refusal-current-findings.md>)

## Dokumentengestützte Bewertung

**Original:** nachvollziehbare gemeinsame Agentenbasis und Referenz für kontrollierte Übernahme. Die jüngste hier gelesene historische lokale Evidenz ist stärker als die alte Auditnote vermuten lässt; zahlreiche historische Risiko- und Integrationsdokumente verlangen aktuelle Gegenprüfung.

**V3:** deutlich weiter ausgearbeitetes Prüf- und Reproduktionssystem; lokale Telefoniekomponente mit konkret beschriebenen Belegen. Gesprächsqualität, Anbieterfehler und End-to-End-Integration bleiben unbewiesen. Eine höhere Testanzahl allein rechtfertigt weder eine Qualitätsnote für reale Kundengespräche noch eine Freigabe zum Überschreiben des Originals.

Diese Bewertungen sind Schlussfolgerungen aus den oben verlinkten Dokumenten. Für eine aktuelle Gesamtnote müssen tatsächliche Quellunterschiede, frische deterministische Tests und externe Beweisgrenzen getrennt betrachtet werden.
