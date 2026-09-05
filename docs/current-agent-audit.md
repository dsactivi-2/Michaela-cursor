# Michaela Voice Agent: vollständiger Code- und Produktionsaudit

Stand: 5. September 2026

Scope: aktueller lokaler Repository-Zustand, ohne produktive Calls oder Änderungen
am Anwendungscode. LiveKit-Basis: `livekit-agents` 1.7.1 aus `uv.lock`.

> **Umsetzungsnachtrag, 5. September 2026:** Dieser Audit beschreibt den unten
> genannten historischen Snapshot. Die daraus abgeleiteten lokalen Maßnahmen sind
> inzwischen umgesetzt. Der aktuelle Stand hat 41 deterministische Tests, ein
> befülltes Wheel und grüne Ruff-Prüfungen. Produktive Live-Calls, n8n-Vertragsprüfung
> und Audio-/Latenzmessungen wurden bewusst nicht ausgeführt.

## Status der Maßnahmen

| Auditbefund | Aktueller Status |
|---|---|
| Persona-Prompt war nicht aktiv | behoben; der gerenderte Prompt wird an `Agent` übergeben |
| Ergebnisexport vor Session-Ende und doppelt | behoben; einmalig in `on_session_end`, idempotent |
| Modell konnte Kunden-/Raum-IDs liefern | behoben; ausschließlich `CallState.metadata` |
| Buchung nur per Prompt validiert | behoben; Enum, Offer-Allowlist und explizite Bestätigung im Code |
| erfundene Fallback-Termine | behoben; ohne Backend-Slot wird kein Termin gespeichert |
| globale Events/PII-JSONL | behoben; `EventJournal` pro Call, redigiert, Persistenz opt-in |
| breite Tool-Weitergabe | behoben; Kalender-Tools nur im Terminstart-Task |
| harter Backend-/Modellcode | behoben; typisierte Env-Konfiguration und `EnergyBackend`-Seam |
| fehlende Provider-Fallbacks | behoben; optionale STT-, LLM- und TTS-Fallbacklisten |
| leeres Wheel/Python-Mismatch | behoben; `agent` und `michaela` im Wheel, Python >= 3.11 |
| nur sechs Helper-Tests | verbessert; 41 Offline-Tests inklusive fünf Gesprächsszenarien |
| fehlende Architekturentscheidung | behoben; ADR 0001 unter `docs/decisions/` |

Noch offen sind ausschließlich externe Nachweise: fünf LiveKit-Simulationen,
echte n8n-Schema-/Idempotenz-Kompatibilität, SIP-Telefonie sowie p50/p95/p99 für
Turn-Latenz und Abbruchverhalten. Diese Punkte benötigen bewusste externe Läufe.

## Ergebnis

Der Agent ist funktional deutlich weiter als ein Starter: aktuelle kaskadierte
Voice-Pipeline, telephony-geeignete Audioaufbereitung, strukturierter
15-Schritt-Dialog, Terminwerkzeuge, Ergebnisexport und Docker-Deployment sind
vorhanden. Seine technische Produktionsreife liegt dennoch nur bei **2,7 von 5**.
Das ist kein Urteil über die Gesprächsqualität in realen Calls, sondern der
gewichtete Durchschnitt der im Repository belegbaren Fähigkeiten.

Die wichtigsten Blocker sind:

1. Der große Persona- und Sales-Prompt wird erzeugt, aber nicht an den
   `Agent` übergeben.
2. Abschlussreport und Webhook laufen vor dem echten Session-Ende; ein
   Exportfehler kann das Auflegen verhindern.
3. Buchung, Outcome und Kunden-Lookup sind nicht ausreichend in Python
   validiert.
4. Globale Events und lokale JSONL-Logs können Gespräche vermischen und PII
   außerhalb der LiveKit-Redaktion speichern.
5. Die sechs Tests prüfen keine echten Agenten-Turns, Tools, Task-Übergänge
   oder Fehlerpfade.
6. Das gebaute Python-Wheel ist leer; die aktuelle Paketkonfiguration nimmt
   `src/agent.py` nicht auf.

Die ausführliche Soll-Ist-Prüfung gegen offizielle LiveKit-Quellen steht in
[LiveKit Agents: aktuelle Fähigkeiten und Soll-Ist-Bewertung](research/livekit-agents-current-capabilities.md).

## Analysierter Stand

| Artefakt | Rolle | Auditstatus |
|---|---|---|
| `src/agent.py` | gesamte Runtime und Fachlogik, 2.221 Zeilen | vollständig gelesen und statisch ausgewertet |
| `tests/test_agent_logic.py` | sechs deterministische Helper-Tests | ausgeführt |
| `pyproject.toml`, `uv.lock` | Python-, Paket- und Dependency-Konfiguration | geprüft |
| `Dockerfile`, `.dockerignore` | Produktionscontainer | geprüft |
| `livekit.toml` | Cloud-Projekt und Agent-ID | geprüft |
| `.env.example`, `.gitignore` | Secret- und Artefakt-Hygiene | geprüft |
| `README.md` | Betriebs- und Entwicklerdokumentation | geprüft |

Snapshot von `src/agent.py` für diesen Bericht:
`b1a1d057284bfaf0d82541ca5d5b8578dabe106be110446c8d296bb0f7dce7f0`.
Die Datei wuchs während der Prüfung von 2.205 auf 2.221 Zeilen durch einen
externen parallelen Prozess; alle Befunde beziehen sich auf den genannten
finalen Snapshot.

## Verifikation

| Prüfung | Tatsächliches Ergebnis |
|---|---|
| `uv run pytest -q` | `6 passed in 14.86s` |
| `uv run ruff check .` | `All checks passed!` |
| `uv run ruff format --check .` | `12 files already formatted` |
| temporärer Wheel-Build | erfolgreich gebaut, aber nur vier `dist-info`-Dateien; kein Agentencode |
| Serena-Symbolanalyse | nicht möglich: Projekt aktiv, aber `Active language servers: []` |
| mypy/Typecheck | nicht konfiguriert |
| Live-Telephony-/n8n-Test | bewusst nicht ausgeführt; wäre ein externer produktiver Write |

Grüne Tests und Lints sind korrekt, decken aber nur einen kleinen Teil des
Systems ab. Getestet werden `_simulation_mode`, `_pack_dc_results`,
`_fenster_aus_zeitraum`, `_skip_collection`, `_to_json_serializable` und eine
Result-Dataclass. Nicht getestet werden `AgentSession`, alle 15 konkreten Tasks,
20 Tool-Funktionen, n8n, Audio, Unterbrechungen und das Gesprächsende.

## Laufzeitarchitektur

```mermaid
flowchart TD
    J[LiveKit job] --> E[entrypoint]
    E --> S[AgentSession]
    S --> P[STT Nova-3]
    S --> L[LLM GPT-4.1 mini]
    S --> T[TTS Fish Audio S2.1 Pro]
    S --> V[VAD + Turn Detector + BVCTelephony]
    S --> A[DefaultAgent]
    A --> K[optionaler Kunden-Lookup]
    A --> I[IdentitaetTask]
    I -->|falsche Person| F[Ergebnis packen und Call beenden]
    I -->|bestätigt| G[TaskGroup: 14 weitere Tasks]
    G --> B[n8n: Slots lesen / buchen / Ergebnis]
    G --> F
    F --> W[Summary-Webhook]
    F --> H[EndCallTool: Raum löschen]
```

### Voice-Pipeline

| Stufe | Aktuelle Konfiguration | Bewertung |
|---|---|---|
| STT | `deepgram/nova-3`, `de`, statische und automatische Keyterms | modern; Keyterms zu breit und ungemessen |
| LLM | `openai/gpt-4.1-mini` über LiveKit Inference | passend für niedrige Kosten/Latenz; kein Fallback |
| TTS | `fishaudio/s2.1-pro`, feste deutsche Stimme | aktuell unterstützt; Expressive Mode doppelt mit Prompt gesteuert |
| Turn-Taking | Inference-VAD + semantischer Turn Detector | gute Basis; keine messwertbasierte Abstimmung |
| Latenz | Preemptive Generation explizit deaktiviert | nur mit p50/p95/p99-Messung begründbar |
| Telephony-Audio | `BVCTelephony` | passende Wahl für SIP/Telefonie |

### Gesprächs- und Datenerfassungsfluss

Konkrete Tasks, in Reihenfolge:

1. Identität
2. Permission für den kurzen Tarifcheck
3. Pain/Bedarf
4. Energieart
5. aktueller Versorger
6. Jahresverbrauch
7. Jahresgrundpreis
8. kWh-Preis
9. Zählernummer
10. Outcome
11. Art des Neins
12. Grund
13. Terminart
14. Terminstart
15. Terminende

Die `TaskGroup`-Wahl passt grundsätzlich zu strukturierter, korrigierbarer
Datenerfassung. Ein Agent-Handoff fehlt, ist für diese eine Sales-Rolle aber
nicht zwingend. LiveKit empfiehlt Handoffs erst bei echten Rollen-, Kontext-
oder Berechtigungsgrenzen. Siehe
[Workflows](https://docs.livekit.io/agents/logic/workflows/) und
[Tasks](https://docs.livekit.io/agents/logic/tasks/).

### Externe Werkzeuge

| Tool/Pfad | Wirkung | Aktuelle Sicherungen | Lücke |
|---|---|---|---|
| `get_kunde` | Kundenakte aus n8n lesen | Timeout, `ToolError` | übergebene Kunden-/Room-ID wird nicht gegen Job-Metadaten gebunden |
| `get_termine` | freie Slots lesen | Metadaten werden erzwungen, Timeout | `termin_art` nicht als Enum validiert |
| `book_termin` | Slot mutierend buchen | Metadaten werden erzwungen, Interruptions gesperrt | Slot-Prefix, Phase und konkrete Bestätigung nicht in Code geprüft |
| `save_result` | Ergebnis mutierend schreiben | Metadaten werden erzwungen, Interruptions gesperrt | freier Outcome-String, konkurriert mit Summary-Write |
| Summary-POST | Session-/Fachergebnis exportieren | Timeout und Statusprüfung | zu früh, nicht idempotent, kann Hangup blockieren |
| `EndCallTool` | Gespräch und Raum beenden | programmatisch ausgelöst | benutzt Beta-/interne Ausführungspfade |

## Was gut gelöst ist

- Aktuelle LiveKit-`AgentServer`-/`AgentSession`-Struktur.
- Kaskadierte Pipeline erlaubt Transkriptkontrolle, Tool-Nutzung und
  deterministisch gesprochene Ausgaben.
- Telephony-spezifische Noise Cancellation ist vorhanden.
- Identität wird vor dem Pitch separat geprüft.
- Falsche Person und keine Zeit besitzen eigene frühe Pfade.
- Transportaufrufe haben Zehn-Sekunden-Timeouts.
- Mutierende Tools rufen `disallow_interruptions()` auf.
- Kundennummer und Room werden bei Termin- und Ergebniswrites aus Metadaten
  erzwungen, statt dem Modell vertraut.
- Docker läuft als unprivilegierter Benutzer und nutzt den Lockfile.
- `.env*` wird nicht in den Container kopiert und Git behält `.env.example`.
- Helper-Tests sind deterministisch und Ruff ist streng konfiguriert.

## Muss gefixt werden

### P0 — Produktionsblocker

#### P0.1 Der zentrale Agentenprompt ist wirkungslos

`DefaultAgent.__init__` rendert den vollständigen Persona-, Tone-, Goal- und
Sales-Prompt nach `self._agent_instructions`. Der anschließende
`super().__init__` erhält jedoch ausschließlich einen kurzen Zeitzonenhinweis.
Auch die mehrfach vorhandenen `agent_instructions`-Konstruktorargumente der
Tasks werden nicht verwendet.

**Auswirkung:** Persona, Gesprächsstil, globale Geschäftsregeln,
Datensparsamkeit und Close-Vorgabe sind nicht zuverlässig Teil der aktiven
Agent-Instruktionen. Einzelne Task-Prompts kompensieren nur einen Teil davon.

**Fixziel:** Entweder den kanonischen Prompt tatsächlich an die richtige
LiveKit-Instruktionsfläche binden oder ihn löschen und alle verbindlichen
Regeln bewusst in den Supervisor-/Task-Instruktionen zentral erzeugen. Danach
Agententests für Persona, Identität, Consent, Datensparsamkeit und Close.

#### P0.2 Session-Report und Ergebnisexport liegen im falschen Lifecycle

`_send_dc_summary()` erstellt `make_session_report()` vor Abschied und
`EndCallTool`. LiveKit sieht den vollständigen Report in `on_session_end` vor,
weil History, Metriken und Endgrund erst dort final sind.

**Auswirkung:** unvollständige Reports; ein `ToolError` des parallel gestarteten
Summary-Tasks wird nicht vom `ConnectionError`-Handler erfasst und kann den
nachfolgenden Hangup überspringen.

**Fixziel:** fachliches Ergebnis in typed Session-State ablegen, Call-Ende in
einem garantierten `finally`-Pfad ausführen und finalen Report/Export entkoppelt
in `on_session_end` erzeugen. Siehe
[Session report lifecycle](https://docs.livekit.io/deploy/observability/data/#session-report-lifecycle).

#### P0.3 Zwei Ergebniswrites ohne nachweisbare Idempotenz

`save_result` und `_send_dc_summary()` schreiben auf denselben
`energy-call-result`-Endpunkt mit verschiedenen Payloadformen. Das Repository
belegt weder einen Idempotency-Key noch serverseitige Deduplizierung.

**Auswirkung:** doppelte CRM-/n8n-Ereignisse, inkonsistente Outcomes und
doppelte Folgewirkungen.

**Fixziel:** genau ein autoritativer Abschlusswrite. Falls getrennte Events
fachlich notwendig sind: getrennte Eventtypen und stabiler Idempotency-Key aus
Job-/Room-/Call-ID plus Operation. Siehe
[Duplicate-call handling](https://docs.livekit.io/agents/logic/tools/async/#duplicate-call-handling).

#### P0.4 Kritische Toolregeln stehen nur in Prosa

`book_termin` prüft weder `termin_art in {human, ai}` noch den dazu passenden
`slot_id`-Prefix, die aktuelle Dialogphase oder eine konkrete Zeitbestätigung.
`save_result` akzeptiert einen freien String. `record_termin_ende` berechnet die
30 Minuten nicht, obwohl der Prompt dies behauptet.

**Auswirkung:** Das Modell kann ungültige oder falsche mutierende Requests
erzeugen. Prompttext ist keine technische Sicherheitsgrenze.

**Fixziel:** Enum-/Literal-Typen, Zustandsmaschine, Slot-Allowlist aus der
letzten Lookup-Antwort, Bestätigungs-Gate und serverseitige Validierung. Siehe
[Gate critical actions](https://docs.livekit.io/agents/logic/tools/design/#gate-critical-actions).

#### P0.5 `get_kunde` ist nicht an diesen Call gebunden

Anders als Termin- und Ergebniswerkzeuge überschreibt `_http_tool_get_kunde`
die vom Modell gelieferten `kunden_id`- und `room`-Werte nicht mit den
Job-Metadaten.

**Auswirkung:** Ein halluzinierter oder manipulativ verlangter Identifier kann
eine fremde Akte anfordern. Das ist ein Datenzugriffs- und Prompt-Injection-
Risiko.

**Fixziel:** Kunden- und Room-Bindung ausschließlich serverseitig aus dem
aktuellen Session-State; das Tool sollte diese Parameter gar nicht exponieren.

#### P0.6 Prozessglobale Events verletzen Call-Isolation

`_EVENTS` ist eine globale Liste. `_event_karte()` exportiert die letzten 40
Einträge des gesamten Prozesses und leitet `last_evt`/`error_class` aus dem
global letzten Event ab. `mark()` schreibt zusätzlich in eine gemeinsame
JSONL-Datei.

**Auswirkung:** Bei Parallelität können Ereignisse, Fehlerklassen und
Kundendaten verschiedener Gespräche vermischt oder an n8n exportiert werden.

**Fixziel:** sitzungsgebundenes Event-Journal mit Job-/Room-Korrelation;
separate strukturierte Logging-, JSONL- und In-memory-Adapter. JSONL lokal
standardmäßig aus oder sicher rotierend.

#### P0.7 Deutsche PII ist außerhalb der LiveKit-Redaktion

Namen, Telefonnummern, PLZ/Ort, Zähler- und Tarifdaten können in lokalen Logs,
JSONL und n8n-Payloads landen. `michaela-events.jsonl` wird von `.gitignore`
nicht ausgeschlossen. Fehlerlogging in `VariableTemplater` kann ungültige rohe
Metadaten ausgeben.

**Auswirkung:** unbeabsichtigte Speicherung oder Versionierung persönlicher
Daten. LiveKits Cloud-Redaktion schützt eigene Dateien/Webhooks nicht und ist
laut Dokumentation für englische Erkennung ausgelegt.

**Fixziel:** Datenklassifikation, Minimierung, Pseudonymisierung, Retention und
Löschpfad; keine Rohmetadaten im Log; Eventdatei ignorieren und absichern. Siehe
[PII coverage](https://docs.livekit.io/deploy/observability/pii-redaction/#coverage-and-accuracy).

#### P0.8 Ungebuchte Rückrufzeiten werden wie Termine weitergetragen

Fehlen Kalender-/Akte-Daten, erzeugt `TerminStartTask` zwei lokale
Nachmittagswerte, erklärt zugleich, dass kein fester Termin vorliegt, und kann
bei „ja“ oder „passt“ den ersten Wert als `termin_start` speichern. Eine
erfolgreiche Buchung ist dafür nicht erforderlich.

**Auswirkung:** Downstream-Systeme können eine unverbindliche Beispielzeit als
gebuchten Rückruf interpretieren.

**Fixziel:** getrennte Zustände `requested_window`, `offered_slot` und
`booked_slot`; `termin_start` nur aus einer nachweislich erfolgreichen
Buchungsantwort setzen.

### P1 — hohe Priorität

#### P1.1 Typed Session-State statt loser Wörterbücher

Ergebnisse existieren parallel als Dataclasses, Dictionaries und Strings;
späte Heuristik repariert Widersprüche. Call-Daten liegen teilweise im lokalen
`flow` und teilweise in `ctx.proc.userdata`.

**Fixziel:** `AgentSession[CallState](userdata=...)` als einzige Quelle mit
expliziten Übergängen und kanonischer Serialisierung. Siehe
[Passing state](https://docs.livekit.io/agents/logic/agents-handoffs/#passing-state).

#### P1.2 Falsche oder veraltete Textheuristiken

- `_nur_identitaet_satz` enthält mehrfach den festen Namen „Max“, obwohl der
  Leadname dynamisch ist.
- `_ident_grund_aus_text`, `_keine_zeit_gesagt` und `_energieart_aus_text`
  scannen teils die gesamte User-History; ältere Aussagen können spätere
  Entscheidungen überschreiben.
- „nächste Woche“ und „in einer Woche“ werden von der Zeitfensterfunktion nicht
  korrekt geparst; der Fallback kann drei Wochen wählen.
- Wochenenden, Geschäftszeiten und Feiertage sind in lokalen Beispielslots
  nicht fachlich abgesichert.

**Fixziel:** aktuelle Turn-Daten und typed Ereignisse statt globaler
Substring-Heuristiken; deterministischer, getesteter Zeitparser oder
Kalender-Backend als einzige Quelle.

#### P1.3 Outcome- und Termin-Invarianten fehlen

`_pack_dc_results` setzt bei bestätigter Identität und Permission ohne
explizites Outcome automatisch `interessiert`. Outcome-, Terminart-, Start- und
End-Tools akzeptieren freie beziehungsweise unvollständige Werte.

**Fixziel:** erlaubte Zustandsübergänge zentral definieren; kein positives
Outcome ohne explizites fachliches Ereignis; Ende deterministisch aus einem
gebuchten Start ableiten.

#### P1.4 Provider-Fallbacks und Session-Error-Handler fehlen

Jede Pipeline-Stufe besitzt genau einen Provider; es gibt keinen
`session.on("error")`-Handler und keine TTS-unabhängige Notfallansage.

**Fixziel:** getestete STT-/LLM-/TTS-Fallback-Kette, Alarmierung und kurze
voraufgenommene Fehleransage. Siehe
[Fallback strategies](https://docs.livekit.io/agents/logic/fallback-strategies/).

#### P1.5 Keine echten Agenten-, Workflow- oder Audio-Tests

Die aktuelle Testoberfläche importiert private Hilfsfunktionen. Sie belegt
weder das aktive Prompting noch Toolargumente, Task-Reihenfolge, Korrekturen,
Interruptions, Providerfehler oder Hangup.

**Fixziel:** LiveKit-Tests mit `AgentSession.run()`, Tool-Mocks und geordneten
Event-Assertions; danach Text- und Audio-Simulationen für deutsche Namen,
Zahlen, Hintergrundgeräusch, Paketverlust und Barge-in. Siehe
[Test framework](https://docs.livekit.io/agents/start/testing/test-framework/)
und [Simulations](https://docs.livekit.io/agents/start/testing/simulations/).

#### P1.6 Alle Backend-Tools werden zu breit weitergereicht

Ab dem Energieart-Task erhalten fast alle folgenden Tasks dasselbe Toolset.
Damit kann ein Feldtask fachfremde Kalender- oder Ergebniswrites sehen.

**Fixziel:** Lookup nur in Read-Phasen, Kalender nur im Terminmodul,
Ergebniswrite nur im kontrollierten Abschluss. Ein zusätzlicher Agent-Handoff
ist dafür noch nicht nötig.

#### P1.7 HTTP-Fehler- und Latenzstrategie ist unvollständig

Zehn Sekunden blockierte Stille sind im Sprachkanal lang. Es fehlen
idempotente Retries, Circuit Breaker beziehungsweise Outbox und garantiertes
hörbares Fortschrittsfeedback. Einige HTTP-Pfade markieren Events, andere
nicht.

**Fixziel:** ein gemeinsames Energy-Backend-Modul mit aiohttp- und Fake-Adapter,
operation-spezifischen Timeouts, standardisierten Fehlern, Metriken und kurzer
gecachter Ansage vor langsamen Writes.

#### P1.8 Python-Paket und Versionsangabe sind inkonsistent

Der temporäre `uv build --wheel` erzeugte nur Metadaten. `src/agent.py` wird
nicht paketiert. Zusätzlich verspricht `requires-python = ">=3.10"`, der Code
importiert aber `datetime.UTC`, das erst ab Python 3.11 verfügbar ist.

**Fixziel:** echtes Paketlayout (`src/<paket>/...`) oder bewusstes
Application-only-Setup; Python-Anforderung auf mindestens 3.11 korrigieren
oder `timezone.utc` verwenden; Wheel-Inhalt in CI prüfen.

### P2 — zu viel, falsch dokumentiert oder zu optimieren

| Befund | Bewertung | Maßnahme |
|---|---|---|
| 2.221-Zeilen-Monolith | geringe Locality, schwer testbar | Supervisor, Call-State, Backend und Event-Journal vertiefen |
| 15 sehr granulare Tasks | teils fachlich sinnvoll, teils shallow | Identität/Permission/Termin behalten; einfache Felder deklarativ bündeln |
| Regeln mehrfach in Hauptprompt, Task-Prompts, Beschreibungen und Code | Drift-Risiko | eine kanonische Regelquelle erzeugt alle Oberflächen |
| `agent_instructions`-Parameter mehrfach ungenutzt | irreführende Interface | entfernen oder tatsächlich verwenden |
| `dict(os.environ)` im Template-Kontext | unnötig breite Secret-Fläche | nur explizit benötigte Secret-Namen lesen |
| `summary = None` wird immer exportiert | tote Payloadfläche | echte Summary oder Feld entfernen |
| Beta-`TaskGroup`, Beta-`EndCallTool` und interne `llm.utils` | Upgrade-Risiko | Changelog-Gate und Regressionstests; öffentliche Fläche bevorzugen |
| Preemptive Generation deaktiviert | mögliche Mehrlatenz | anhand p50/p95/p99 und Token-Waste entscheiden |
| Expressive Mode plus großer Delivery-Prompt | doppelte Stilsteuerung | Persona/Inhalt im Prompt, Delivery in Expressive Options |
| breite Keyterm-Liste plus Auto-Erkennung | zusätzlicher LLM-Pass und Bias | nur gemessene Entitäten, `turn_interval`/`max_keyterms` |
| Dev-Gruppe im Produktionsimage | unnötige Größe und Angriffsfläche | `uv sync --locked --no-dev` für Runtime |
| harte n8n-URLs, Modelle und Voice-ID | Deploymentkopplung | typed Konfiguration mit sicheren Defaults |
| README nennt „Single prompt“ und Builder-Identität | falsch | Architektur, Betrieb und Grenzen neu dokumentieren |
| README verweist auf fehlende `AGENTS.md` | kaputter Verweis | Datei ergänzen oder Text entfernen |
| `.env.example` ohne `ENERGY_WEBHOOK_KEY` und optionale Runtime-Variablen | Setup unvollständig | nur Variablennamen, nie Werte, dokumentieren |
| `.gitignore` ohne Eventlog, `build/`, `dist/`, Coverage | Artefaktrisiko | Ignore-Liste ergänzen |

## Bewertungsmatrix

| Bereich | Wertung | Kurzbegründung |
|---|---:|---|
| Session-/Workflow-Architektur | 4/5 | passendes LiveKit-Modell; experimentelle TaskGroup |
| STT/LLM/TTS | 4/5 | aktuelle Inference-Modelle; keine Fallbacks |
| Turn-Taking/Audio | 3,5/5 | starke Basis; ungemessene Tuning-Entscheidungen |
| Tools/externe Aktionen | 2,5/5 | Timeouts vorhanden; Code-Gates und Idempotenz fehlen |
| State/Lifecycle | 2/5 | falscher Reportzeitpunkt und loser State |
| Resilienz | 1,5/5 | keine Provider-Fallbacks oder Session-Error-Strategie |
| Observability/Datenschutz | 2/5 | eigene Events; Cross-Call-/PII-Risiko |
| Tests/Evaluation | 1/5 | nur Helper-Tests |
| Deployment/Secrets | 3,5/5 | solide Containerbasis; Paket-/Doku-/CI-Lücken |
| Telephony | 3/5 | Raumseite vorhanden; Dialer/SIP-E2E nicht im Repo |

## Empfohlene Zielarchitektur

```mermaid
flowchart LR
    LK[LiveKit adapter] --> FLOW[ConversationFlow]
    FLOW --> STATE[typed CallState]
    FLOW --> PLAN[CollectionPlan]
    FLOW --> BACKEND[EnergyBackend interface]
    FLOW --> EVENTS[per-call EventJournal]
    BACKEND --> HTTP[aiohttp adapter]
    BACKEND --> FAKE[fake adapter]
    EVENTS --> LOG[structured-log adapter]
    EVENTS --> MEMORY[in-memory test adapter]
    FLOW --> END[guaranteed Hangup]
    END --> REPORT[on_session_end report + one idempotent export]
```

- `AgentServer`: Lifecycle, Health, Error-Events, finaler Report.
- `AgentSession[CallState]`: einzige Quelle für call-spezifischen Zustand.
- `ConversationFlow`: Identität → Permission → Erfassung → Termin → Ende.
- `CollectionPlan`: Feldreihenfolge, Aktivierung, Prompt und Validierung.
- `EnergyBackend`: Kundenakte, Slots, Buchung, Ergebnis; HTTP/Fake-Adapter.
- `EventJournal`: ausschließlich ein Gespräch, PII-minimiert.
- `Supervisor Agent`: nur aktuelle Phase und minimale Tools.
- `TaskGroup`: nur dort, wo geordnete Korrekturen den experimentellen Einsatz
  rechtfertigen.

## Fix-Reihenfolge

### Phase 1 — Sicherheits- und Datenkorrektheit

1. Aktiven Prompt korrigieren und durch Agententests belegen.
2. `get_kunde`, Buchung, Outcome und Terminparameter in Code binden/validieren.
3. Beispielzeit von gebuchtem Termin fachlich trennen.
4. Globales Eventlog durch per-call Journal ersetzen und PII minimieren.
5. Einen Ergebniswrite mit Idempotenz festlegen.
6. Hangup garantieren; finalen Export nach `on_session_end` verschieben.

### Phase 2 — Testbare Architektur

1. Typed `CallState` einführen.
2. `EnergyBackend`-Interface mit HTTP- und Fake-Adapter einführen.
3. `ConversationFlow` als produktive Testoberfläche extrahieren.
4. Unit-, Agent-, Workflow- und Fehlerpfadtests ergänzen.

### Phase 3 — Resilienz und Qualität

1. Provider-Fallbacks und Session-Error-Handler.
2. Telephony-Outcomes und SIP-Fehlerpfade end-to-end belegen.
3. LiveKit-Metriken, Tooldauer und PII-sichere Korrelation exportieren.
4. Audio-Simulationen und messwertbasiertes Turn-/Keyterm-Tuning.

### Phase 4 — Bereinigung

1. Feldtasks gezielt zusammenfassen, keine blinde Vereinheitlichung.
2. tote Parameter, doppelte Regeln und `summary = None` entfernen.
3. Paketlayout, Python-Version, Runtime-Dependencies und README korrigieren.
4. Beta-/interne LiveKit-Flächen bei jedem SDK-Upgrade regressionsprüfen.

## Abnahmekriterien für Produktionsreife

- Der tatsächlich aktive Prompt ist durch Verhaltenstests nachgewiesen.
- Jeder mutierende Call validiert Phase, Typ, Session-Bindung und bestätigte
  konkrete Aktion.
- Kein unverbindlicher Slot kann als gebucht exportiert werden.
- Ergebnisexport ist genau einmal oder nachweislich idempotent.
- Auflegen funktioniert auch bei n8n-, STT-, LLM- und TTS-Ausfall.
- Report entsteht in `on_session_end` mit finaler History und Metriken.
- Events und Logs sind per Call isoliert und enthalten keine unnötige PII.
- LiveKit-Agententests prüfen Turns, Toolnamen/-argumente, Task-Übergänge,
  Korrekturen und Endzustand.
- Audio-Simulationen belegen deutsche Entity Accuracy, Barge-in und akzeptable
  p50/p95/p99-E2E-Latenz.
- Busy, Reject, No Answer, Voicemail und beide Hangup-Richtungen besitzen
  deterministische Outcomes.
- Wheel oder bewusstes Application-Artefakt enthält den Agentencode; CI prüft
  Test, Lint, Format, Paket/Container und Deploy-Preflight.
- Datenschutz, Retention, Löschung, Rollback und Post-Deploy-Prüfung sind
  dokumentiert und getestet.
