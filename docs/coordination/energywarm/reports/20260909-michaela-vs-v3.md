# Michaela Original versus Simulation V3

Stand: 9. September 2026. Bewertung: **PASS_WITH_GAPS** für den lokalen Vergleich; keine Produktionsabnahme. Direkter Nutzerauftrag, kein neuer EnergyWarm-Ticketclaim. Bewertet sind die tatsächlichen Arbeitsdateien einschließlich vorhandener uncommitteter Änderungen.

## Urteil

V3 erweitert dieselbe Michaela-Gesprächslogik um eine deutlich stärkere Simulations- und Prüfplattform. Alle **16 Task-Klassen einschließlich der gemeinsamen Basisklasse sind strukturell identisch**. Ein besserer Gesprächsablauf, höhere Abschlussquote oder bessere Audioqualität ist damit nicht nachgewiesen. Das Original besitzt den regulären Einstieg mit n8n-Anbindung; V3 verweigert normale Jobs ohne Simulationskontext ausdrücklich.

Für kontrollierte Weiterentwicklung ist V3 die bessere Prüfgrundlage. Das Original bleibt der Referenz- und Integrationsstand. Beide teilen fachliche Lücken; V3 ist in seiner jetzigen Form kein direkt einsetzbarer Ersatz für den regulären Agenten.

## Exakter Quellvergleich

| Bestandteil | Original | V3 | Bedeutung |
|---|---|---|---|
| Git HEAD | `99de8d766f6af275a04c7c8eae652a801b8a366b` | `43dc9d443d131b0735fd3786ccf9896665e26742` | Beide Arbeitsbäume waren bereits verändert. HEAD allein beschreibt ihren Inhalt nicht. |
| `src/agent.py` | 2.182 Zeilen | 2.217 Zeilen | Änderungen an Simulationsanbindung, Uhr, Backend-Auswahl und Abschluss; +35 Nettozeilen. |
| `src/michaela/state.py` | 217 Zeilen | 218 Zeilen | Zusätzlich `simulation: Any`, von Repräsentation und Gleichheitsvergleich ausgeschlossen. |
| Sechs weitere gemeinsame Quelldateien | Vorhanden | Bytegleich | `__init__.py`, `backend.py`, `config.py`, `events.py`, `plan.py`, `result.py`. |
| `src/michaela/simulation.py` | Fehlt | 496 Zeilen | Szenarioreferenz, Fake-Backend, Zeitsteuerung, Berichte und Bewertung. |
| `src/michaela/call_control.py` | Fehlt | 284 Zeilen | Lokaler Telefonie-Prototyp mit SQLite und Testtransport. |
| Task-Klassen | 16 | Dieselben 16 | Identität, Permission, Pain, Energieart, Tarifdaten, Outcome und Termine sind unverändert. |
| Abhängigkeiten | `pyproject.toml`, `uv.lock` | Bytegleich | V3 erhält keinen anderen Modell-/SDK-Stack durch diese Dateien. |
| Bestehende Tests | 11 Python-Dateien inklusive Helfern | Bytegleich übernommen | Drei zusätzliche Testdateien in V3. |
| Simulationswerkzeuge | Keine entsprechenden Dateien | Fünf Dateien unter `scripts/simulations/` | `__init__.py`, `manage.py`, `campaign.py`, `telephony.py`, `verify.py`. |

Die Inventur ausgewählter Dateien unter `src/`, `tests/`, `simulations/`, `scripts/` und der benannten Projektmanifeste umfasst 27 identische, zwei geänderte und 125 ausschließlich in V3 vorhandene Dateien. Viele Ergänzungen sind generierte Szenarien. Das ist **keine Gesamtzählung aller Dokumente oder privaten Konfigurationsdateien**. Einzelpfade und SHA-256 stehen im [Manifest](20260909-agent-comparison-evidence/manifest.json); sämtliche Änderungen an gemeinsamen Laufzeitquellen im [vollständigen Diff](20260909-agent-comparison-evidence/source.diff).

## Konkrete Verhaltensunterschiede

1. **Jobannahme:** Das [Original](</Users/activi/Documents/ChatGPT/Livekit agent/src/agent.py:2091>) bindet Job-Metadaten an den Raum und erstellt `N8nEnergyBackend`. [V3](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/src/agent.py:2104>) verlangt `ctx.simulation_context()` und bricht andernfalls mit `ValueError` ab. Der noch vorhandene alternative n8n-Zweig ist nach dieser Schranke im regulären V3-Einstieg nicht erreichbar.
2. **Datenherkunft:** V3 akzeptiert eine lokale Szenario-ID mit passendem Inhaltshash. Kunden-, Slot- und Fehlerdaten stammen aus diesem Szenario; veränderte oder unbekannte Referenzen werden abgewiesen. [load_case](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/src/michaela/simulation.py:30>)
3. **Buchungstests:** Im einfachen Simulationsmodus des Originals werden Kundenabruf, Kalender und Buchung übersprungen beziehungsweise blockiert. V3 mit zugeordneter Runtime durchläuft die bestehenden Tool- und Bestätigungsprüfungen gegen `ScenarioBackend`. Dieses hält Angebote, Belegungen und idempotente Quittungen im Speicher und kann Fehler vor oder nach einem Commit simulieren. Das überprüft den Agenten gegen den Fake, nicht den echten n8n-Vertrag. [ScenarioBackend](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/src/michaela/simulation.py:67>)
4. **Zeit:** Relative Rückrufausdrücke nutzen in V3 eine Szenariouhr, sofern ein Simulationskontext vorhanden ist; das Original verwendet die aktuelle Berliner Zeit. So werden Tests reproduzierbar.
5. **Ergebnis und Evidenz:** Das Original versucht beim Sitzungsabschluss den finalen n8n-Export. V3 führt stattdessen `SimulationRuntime.finish()` aus und schreibt lokale Berichte, Gesprächsverlauf, Messwerte, Backend-Aufrufe, State und Bewertung. Die Runtime sperrt konkurrierende Abschlussaufrufe und fordert unter anderem Transkript, Metriken, ausgelöste Fehler und korrekte Buchungsbelege. [Runtime](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/src/michaela/simulation.py:209>)
6. **Bewertung:** In V3 müssen sowohl der native Simulator-Judge als auch die Codeprüfungen bestehen. Unvollständige Evidenz bleibt unvollständig beziehungsweise fehlerhaft. [Abschlussbewertung](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/src/michaela/simulation.py:453>)
7. **Telefonie:** V3 enthält deduplizierte Ereignisverarbeitung, gemeldete Ringzyklen, Mailbox/Besetzt/Abweisung und persistente lokale Queue-Zustände. `LocalCallConnection` ist ein Testtransport. Das Modul ist nicht mit dem Agenteneinstieg als echter SIP-Treiber verdrahtet; n8n bleibt laut ADR für produktive Wiederanrufplanung zuständig. [CallControl](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/src/michaela/call_control.py:15>), [Zuständigkeit](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/docs/decisions/2026-09-06-n8n-retry-ownership.md>)

Beide verwenden im Quellcode dieselben Defaults: Deepgram Nova-3 für STT, GPT-4.1-mini als LLM, Fish Audio S2.1 Pro für TTS, Deutsch, dieselbe Voice-ID und konfigurierbare Fallbacks. Dies beschreibt **Code-Defaults**, nicht die ungeprüften effektiven Umgebungswerte oder einen laufenden Cloud-Agenten. [Konfiguration](</Users/activi/Documents/ChatGPT/Livekit agent/src/michaela/config.py:23>)

## Frische Verifikation

| Prüfung | Original | V3 |
|---|---|---|
| Offline-pytest | **79 bestanden**, 0 Fehler/Fehlschläge/Skips | **132 bestanden**, 0 Fehler/Fehlschläge/Skips |
| Ruff am Agentencode und Tests | **PASS**, `src tests` | **PASS**, `src tests scripts/simulations` |
| Format derselben Bereiche | **PASS**, 19 Dateien | **PASS**, 29 Dateien |
| Ruff im gesamten Repository | **FAIL**, zwei Befunde | **FAIL**, dieselben zwei Befunde |
| Format im gesamten Repository | **FAIL**, eine historische Datei | **FAIL**, dieselbe historische Datei |

Die gemeinsamen Repository-Befunde betreffen ausschließlich das bei beiden bytegleiche `docs/audits/reconciliation/2026-09-05T220358Z/VERIFY_LOCAL.py`: Importordnung (`I001`), `datetime.UTC` (`UP017`) und Formatierung. Das historische Skript wurde nicht verändert.

Die **53 zusätzlichen Tests** verteilen sich auf 19 Runtime-, 14 Kampagnen- und 20 CallControl-Testfälle. Sie prüfen Testinfrastruktur und lokale Komponenten. Sie sind kein Nachweis für 53 zusätzliche korrekt geführte Kundengespräche.

V3s `suite.json` enthält **276 verfasste Fälle**: 213 `text_state`, 24 `text`, 18 `audio`, 21 `offline_events`; jeweils 92 einfache, mittlere und schwere Fälle. Alle 276 tragen im Inventar `AUTHORED_NOT_EXECUTED`. Die Dokumentation nennt zusätzlich frühere lokale Telefonieprüfungen; dieses Inventarfeld ist deshalb kein vollständiges Ausführungsjournal. Eine erfolgreiche vollständige Gesprächs-/Audiokampagne ist hier nicht belegt. [Suite](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/simulations/michaela/v3/suite.json>)

Tests liefen mit bestehenden uv-Umgebungen (`--no-sync --offline`), abgeschaltetem Bytecode-/pytest-Cache und temporären Testdaten. Der beigefügte `offline_guard.py` blockierte Netzwerkverbindungen und `.env`-Laden. Dadurch wurden keine echten Provider oder privaten Umgebungsdateien benötigt. Exakte Resultate: [Original-JUnit](20260909-agent-comparison-evidence/tests-0.xml), [V3-JUnit](20260909-agent-comparison-evidence/tests-1.xml), [Prüfzusammenfassung](20260909-agent-comparison-evidence/verification.json).

## Gemeinsame fachliche Grenzen

**Ablehnung und Rückruf sind nicht ausreichend getrennt.** `PermissionTask.record_permission()` sagt bei negativem Ergebnis außerhalb der Sicherheitsabbruchpfade einen Rückruf an. `_pack_dc_results()` macht aus `permission=False` ohne anderes Outcome `interessiert` mit Terminart `ai`. Das Flag enthält keine belastbare Unterscheidung zwischen mangelnder Zeit und echter Ablehnung. Beide Arbeitsstände ergeben im frischen Minimal-Repro dieselben Werte. Das ist noch keine tatsächlich ausgeführte Buchung: deren separate Bestätigungspflichten bleiben bestehen. [Permission](</Users/activi/Documents/ChatGPT/Livekit agent/src/agent.py:863>), [Ergebnisabbildung](</Users/activi/Documents/ChatGPT/Livekit agent/src/agent.py:554>)

**Falsche Person stoppt den Ablauf, hat aber keinen vollständigen terminalen Ergebnisweg.** Identitätsablehnung beendet die Sammlung; `_pack_dc_results()` entfernt das Outcome. `CallState.validate_final()` verlangt eines. Ein solcher State führt in beiden Arbeitsständen beim Payload-Bau reproduzierbar zu `final result requires an explicit outcome`. Das vermeidet ein erfundenes Verkaufsresultat, lässt aber die strukturierte Abschlussmeldung für diesen Fall offen. Das erweiterte V3-ADR zur anderen Person ist nicht durch geänderte Identitäts-Tasks umgesetzt. [Identität](</Users/activi/Documents/ChatGPT/Livekit agent/src/agent.py:770>), [Finalprüfung](</Users/activi/Documents/ChatGPT/Livekit agent/src/michaela/state.py:202>)

**Neue V3-Sollvorgaben sind teilweise erst Prüferwartungen.** Gas/Strom-Trennung und Kontaktkorrekturen stehen in ergänzenden ADRs und Szenarien; die Datensammel-Tasks bleiben identisch. Beispielsweise nimmt `JahresverbrauchTask` weiterhin ein einzelnes `kwh`-Feld entgegen. Der neue Kontaktkorrekturtest setzt State und Ergebnisdaten selbst, um die Bewertung zu testen; er beweist keine tatsächliche Gesprächs- oder Persistenzfunktion des Agenten. [Verbrauch](</Users/activi/Documents/ChatGPT/Livekit agent/src/agent.py:1165>), [Kontakt-Test](</Users/activi/Documents/ChatGPT/Livekit agent Simulation V3/tests/test_simulation_runtime.py:323>)

Die Minimal-Repros sind in [repro.py](20260909-agent-comparison-evidence/repro.py) erhalten und wurden in beiden vorhandenen Umgebungen mit dem Offline-Guard ausgeführt. Ihre tatsächlichen Ausgaben stehen in `verification.json`. Es wurden keine Produktfixes vorgenommen.

## Bewertung nach Zweck

| Dimension | Original | V3 |
|---|---|---|
| Fachlicher Gesprächsablauf | Teilweise ausgereift; genannte Lücken | Gleicher Reifegrad, dieselben Lücken |
| Buchungsschutz | Gute lokale Schutzmechanismen: Call-Bindung, angebotener Slot, Bestätigung, positive Quittung | Dieselben Schutzmechanismen, zusätzlich gezielt simulierbare Fehler |
| Wartbarkeit | Solide Modulgrenzen für Backend/State/Result; großes 2.182-Zeilen-Einstiegsmodul mit vielen Tasks | Gleiche Grundstruktur; zusätzliche Testmodule helfen, Gesprächsmodul bleibt ähnlich groß |
| Reproduzierbarkeit und Diagnose | Ordentliche Offline-Regressionen und redigiertes Journal | Deutlich stärker durch Szenariouhr, State-/Backendbelege, Hashes und Kampagnenkontrollen |
| Eignung für reguläre Integration | Passender Einstieg vorhanden; aktuelle externe Funktionsfähigkeit ungeprüft | Absichtlich auf Simulation beschränkt; echte Telefonie-Anbindung des neuen Prototyps fehlt |
| Nachgewiesene Gesprächs-/Audioqualität | Nicht durch diesen Vergleich bestimmt | Nicht durch diesen Vergleich bestimmt |
| Produktionsreife | Nicht nachgewiesen | Nicht nachgewiesen; derzeit Simulationseinstieg |

Eine pauschale Punktzahl würde produktiven Ablauf und Testplattform vermischen. **Das Original ist die reguläre Integrationsbasis mit fachlichem Nachbesserungsbedarf. V3 ist die stärkere Entwicklungs- und Prüfplattform für diese Basis.** Die Empfehlung lautet, gemeinsame Lücken in V3 mit passenden Verhaltenstests zu korrigieren und anschließend nur geprüfte Deltas nach dem geltenden Übernahmeverfahren zu übertragen. Eine vollständige Ordnerkopie würde unter anderem die Simulationsschranke in den regulären Einstieg übernehmen.

## Aussagegrenzen und Dokumentationsstand

Keine LiveKit-Cloud-Kampagne, keine STT-/LLM-/TTS-Anfrage, kein SIP-Anruf, kein Kalender-/n8n-Write, kein Deployment und keine Änderung an bestehenden Produkt- oder Auditdateien. Private Umgebungswerte und tatsächliche Cloud-Versionen wurden nicht verglichen. Mypy ist in den beiden Projektmanifesten nicht konfiguriert. Ein neuer Paketbuild war für diesen unveränderten Quellvergleich nicht erforderlich.

Die ältere Auditnote 2,7/5 ist ausdrücklich historisch und wurde nicht als heutige Gesamtnote übernommen. Der ergänzende [Dokumentenvergleich](20260909-agent-comparison-documented.md) trennt alte Nachweise, spätere Entscheidungen und noch nicht implementierte Erwartungen.

Die zu Beginn erfassten Quell-, Test- und Simulationshashes wurden nach den Prüfungen erneut verglichen: unverändert. Die hier neu erzeugten Berichte und Evidenzdateien sind die einzigen beabsichtigten Repository-Schreibzugriffe dieses Vergleichs.
