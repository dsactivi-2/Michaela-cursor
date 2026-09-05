# LiveKit Agents: aktuelle Fähigkeiten und Soll-Ist-Bewertung

Stand: 5. September 2026

Basis: aktueller Repository-Zustand, `livekit-agents` 1.7.1 aus `uv.lock`, offizielle LiveKit-Dokumentation. Diese Analyse verändert keinen Anwendungscode.

## Kurzurteil

Der Agent ist kein einfacher Demo-Agent mehr. Er besitzt eine aktuelle STT–LLM–TTS-Pipeline über LiveKit Inference, telephony-taugliche Audioaufbereitung, einen expliziten 15-stufigen Datenerfassungs-Workflow, n8n-Werkzeuge und ein eigenes fachliches Ergebnisformat. Die Wahl von `AgentSession`, `AgentTask` und `TaskGroup` passt grundsätzlich zum Anwendungsfall einer geordneten Lead- und Terminerfassung. LiveKit beschreibt genau diese Konstrukte für strukturierte, korrigierbare Mehrschritt-Dialoge. [`AgentSession`](https://docs.livekit.io/agents/logic/sessions/) [`Workflows`](https://docs.livekit.io/agents/logic/workflows/) [`Tasks`](https://docs.livekit.io/agents/logic/tasks/)

Die Produktionsreife ist trotzdem nicht ausreichend belegt. Die kritischsten Lücken sind: ein Session Report wird vor dem tatsächlichen Session-Ende erzeugt, ein fehlgeschlagener Abschluss-Webhook kann das programmatische Auflegen überspringen, derselbe Ergebnis-Endpunkt kann aus zwei Pfaden geschrieben werden, mutierende Tools verlassen sich zu stark auf Prompt-Regeln statt Code-Validierung, Provider-Fallbacks fehlen und die vorhandenen Tests prüfen fast keine echte Agenteninteraktion. LiveKit sieht für diese Bereiche `on_session_end`, Error-Events/Fallbacks, Code-Gates für kritische Aktionen und das eigene Agent-Testframework beziehungsweise Simulationen vor. [`Data hooks`](https://docs.livekit.io/deploy/observability/data/) [`Events und Fehler`](https://docs.livekit.io/reference/agents/events/) [`Fallbacks`](https://docs.livekit.io/agents/logic/fallback-strategies/) [`Tool-Loop-Design`](https://docs.livekit.io/agents/logic/tools/design/) [`Testframework`](https://docs.livekit.io/agents/start/testing/test-framework/)

**Bewertung:** funktional fortgeschritten, architektonisch überwiegend passend, aber ohne die P0/P1-Punkte unten nicht belastbar als ausfallsicherer Produktions-Agent einzustufen.

## Bewertungsmatrix

Die Werte bewerten ausschließlich das, was im Repository nachweisbar ist. LiveKit-Cloud-Einstellungen, SIP-Trunks, n8n-Idempotenz und tatsächlich gemessene Gesprächsqualität konnten read-only aus diesem Repository nicht verifiziert werden.

| Bereich | Wertung | Nachweis und Bewertung |
|---|---:|---|
| Session- und Workflow-Architektur | 4/5 | `AgentSession`, ein kontrollierender `Agent`, typed Result-Dataclasses und `AgentTask`/`TaskGroup` entsprechen dem offiziellen Workflow-Modell; `TaskGroup` ist laut LiveKit jedoch weiterhin experimentell. [`Workflows`](https://docs.livekit.io/agents/logic/workflows/) [`Tasks`](https://docs.livekit.io/agents/logic/tasks/) |
| STT/LLM/TTS | 4/5 | Deepgram Nova-3 (`de`), GPT-4.1 mini und Fish Audio S2.1 Pro sind aktuell über LiveKit Inference verfügbar; LiveKit Inference benötigt keine einzelnen Provider-Keys und arbeitet standardmäßig mit Zero Data Retention beim Modellzugriff. [`Inference`](https://docs.livekit.io/agents/models/inference/) [`Deepgram`](https://docs.livekit.io/agents/models/stt/deepgram/) [`Fish Audio`](https://docs.livekit.io/agents/models/tts/fishaudio/) |
| Turn-Taking und Audio | 3.5/5 | Inference-VAD, semantischer Turn Detector und `BVCTelephony` sind vorhanden. Adaptive Interruption ist unter den Cloud-Voraussetzungen standardmäßig verfügbar. Preemptive Generation ist entgegen dem LiveKit-Default deaktiviert und es fehlen gemessene Tuning-Ziele. [`Turn-Tuning`](https://docs.livekit.io/agents/logic/turns/tuning/) [`Adaptive Interruptions`](https://docs.livekit.io/agents/logic/turns/adaptive-interruption-handling/) |
| Tools und externe Aktionen | 2.5/5 | Timeouts, `ToolError` und `disallow_interruptions()` sind teilweise richtig umgesetzt. Code-Gates, Idempotenz, fachliche Typgrenzen, Retry-Strategie und hörbares Fortschrittsfeedback fehlen oder sind unvollständig. [`Tool-Loop-Design`](https://docs.livekit.io/agents/logic/tools/design/) [`External Data`](https://docs.livekit.io/agents/logic/external-data/) |
| Session-State und Lifecycle | 2/5 | Der Dialogzustand liegt in einem lokalen `dict`, Abschlussdaten zusätzlich in `ctx.proc.userdata`; LiveKit empfiehlt typed `AgentSession.userdata`. Der Session Report wird nicht im dafür vorgesehenen `on_session_end`-Callback erzeugt. [`State/Handoffs`](https://docs.livekit.io/agents/logic/agents-handoffs/#passing-state) [`Data hooks`](https://docs.livekit.io/deploy/observability/data/#session-reports) |
| Fehlerbehandlung und Resilienz | 1.5/5 | HTTP-Fehler werden teilweise übersetzt, aber es gibt keine Session-Error-Handler, keine STT/LLM/TTS-Fallback-Kette und keinen TTS-unabhängigen Fehlerhinweis. [`Events und Fehler`](https://docs.livekit.io/reference/agents/events/#handling-errors) [`Fallbacks`](https://docs.livekit.io/agents/logic/fallback-strategies/) |
| Observability und Datenschutz | 2/5 | Eigene strukturierte Events und ein Ergebnis-Payload existieren, jedoch ohne die aktuellen per-turn/session-Metrikflächen; lokales JSONL und n8n-Exports liegen außerhalb der LiveKit-PII-Redaktion. Für deutsche Gespräche ist die LiveKit-Cloud-Redaktion laut Dokumentation ohnehin nicht verlässlich, da die Erkennung nur Englisch unterstützt. [`Data hooks`](https://docs.livekit.io/deploy/observability/data/) [`PII-Redaktion`](https://docs.livekit.io/deploy/observability/pii-redaction/) |
| Tests und Evaluation | 1/5 | Sechs deterministische Helper-Tests sind vorhanden, aber keine `AgentSession.run()`-Dialogtests, Tool-Call-Assertions, TaskGroup-Regressions, Simulationen oder Audio-Evals. [`Testframework`](https://docs.livekit.io/agents/start/testing/test-framework/) [`Simulationen`](https://docs.livekit.io/agents/start/testing/simulations/) |
| Deployment und Secrets | 3.5/5 | Dockerfile, unprivilegierter User, `uv --locked`, feste Start-Command und `livekit.toml` passen zu LiveKit Cloud. `ENERGY_WEBHOOK_KEY` fehlt in `.env.example`; CI-/Rollout-Nachweise fehlen. [`Builds`](https://docs.livekit.io/deploy/agents/builds/) [`Secrets`](https://docs.livekit.io/deploy/agents/secrets/) [`Deployments`](https://docs.livekit.io/deploy/agents/managing-deployments/) |
| Telephony | 3/5 | `agent_name`, `BVCTelephony` und `EndCallTool` sind vorhanden. Outbound-Dispatch, `CreateSIPParticipant`, Answer-/SIP-Fehlerbehandlung und Telephony-E2E-Tests liegen nicht im Repository. [`Outbound Calls`](https://docs.livekit.io/telephony/making-calls/outbound-calls/) [`Telephony Testing`](https://docs.livekit.io/telephony/testing/) |

## Was der Agent aktuell besitzt

### 1. Aktuelle Voice-Pipeline

In `src/agent.py:2163-2205` wird eine kaskadierte Pipeline aufgebaut:

- STT: `deepgram/nova-3`, Sprache Deutsch;
- LLM: `openai/gpt-4.1-mini`;
- TTS: `fishaudio/s2.1-pro`, deutsche Sprache und feste Voice-ID;
- LiveKit Inference für alle drei Modellstufen;
- `inference.VAD()` und `inference.TurnDetector()`;
- `expressive=True`;
- telephony-spezifische Background Voice Cancellation über `BVCTelephony`.

Alle drei Modellkennungen sind am Stichtag offiziell unterstützt. Nova-3 unterstützt `de`, Fish Audio S2.1 Pro unterstützt Deutsch und Expressive Mode. LiveKit charakterisiert die STT–LLM–TTS-Pipeline als die Variante mit hoher Kontrolle über Transkript, Tools und exakt gesprochene Ausgabe; die Latenzen der Stufen addieren sich, werden aber durch Streaming reduziert. [`Pipeline-Typen`](https://docs.livekit.io/agents/models/pipelines/) [`Inference-Modellliste`](https://docs.livekit.io/agents/models/inference/) [`Deepgram`](https://docs.livekit.io/agents/models/stt/deepgram/) [`Fish Audio`](https://docs.livekit.io/agents/models/tts/fishaudio/)

Die statischen Keyterms und die automatische Keyterm-Erkennung in `src/agent.py:2165-2190` nutzen eine aktuelle Session-Funktion. LiveKit empfiehlt Keyterms vor allem für distinctive Wörter wie Marken, Namen und Fachbegriffe; automatische Erkennung führt standardmäßig nach jedem User-Turn einen zusätzlichen Hintergrund-LLM-Lauf aus. [`Keyterm Management`](https://docs.livekit.io/agents/models/stt/keyterms/)

### 2. Strukturierter Sales-Workflow

Der Agent besitzt einen vorgeschalteten Identitäts-Task und anschließend 14 geordnete Tasks für Permission, Bedarf, Energieart, Versorger, Verbrauch/Preis, Zähler, Outcome und Termin. Ergebnisse werden in Dataclasses abgelegt und am Ende normalisiert. Dies entspricht dem offiziellen Zweck von Tasks: kurzlebige, fokussierte Einheiten mit typed result; `TaskGroup` ist für geordnete Datenerfassung mit gemeinsamem Kontext und Rücksprung/Korrektur vorgesehen. [`Tasks und Task Groups`](https://docs.livekit.io/agents/logic/tasks/) [`Workflows`](https://docs.livekit.io/agents/logic/workflows/)

Ein echter Agent-Handoff existiert nicht. Das ist aktuell kein Mangel an sich: LiveKit empfiehlt Handoffs erst für deutlich andere Rollen, Modelle, Kontexte oder Berechtigungen. Für einen einzigen Sales-Dialog ist der Supervisor-plus-Tasks-Ansatz einfacher; Berechtigungen sollten zunächst durch kleinere, task-spezifische Toolsets getrennt werden. [`Agents und Handoffs`](https://docs.livekit.io/agents/logic/agents-handoffs/) [`Workflows: Pattern-Auswahl`](https://docs.livekit.io/agents/logic/workflows/#choosing-a-pattern)

### 3. Externe Werkzeuge und Abschluss

Der Agent besitzt vier fachliche n8n-Funktionen: Kundenakte laden, Termine lesen, Termin buchen und Ergebnis speichern. Die Funktionen verwenden einen gemeinsamen HTTP-Client, Zehn-Sekunden-Timeouts, ein Secret im Header und überwiegend `ToolError` für transportbezogene Fehler. Schreibende Calls sperren Unterbrechungen. Das folgt Teilen der LiveKit-Empfehlung: externe Calls müssen zeitlich begrenzt sein, mutierende Calls sollten `disallow_interruptions()` verwenden und Tool-Fehler müssen dem Modell einen handlungsfähigen Rückweg geben. [`Tool-Loop-Design`](https://docs.livekit.io/agents/logic/tools/design/)

Das Gesprächsende wird über `EndCallTool(delete_room=True)` ausgelöst. Für Telephony ist das richtig, weil ein bloßes Session-Ende ohne Raumlöschung beim Anrufer sonst als Stille weiterlaufen kann. [`Outbound Calls: Hang up`](https://docs.livekit.io/telephony/making-calls/outbound-calls/#hang-up)

### 4. Deployment-Grundlage

Das Dockerfile verwendet Debian slim, `uv`, einen Lockfile-basierten Install, Bytecode-Kompilierung, einen unprivilegierten Benutzer und `start` als festen Prozess. Das deckt die wesentlichen LiveKit-Cloud-Vorgaben ab. Der `AgentServer` bringt automatisch einen Health-Endpunkt an `/` mit, standardmäßig Port 8081 im Production-Modus; LiveKit Cloud verwendet ihn vor dem Traffic-Switch beim Rolling Deployment. [`Builds und Dockerfiles`](https://docs.livekit.io/deploy/agents/builds/) [`Server Health Check`](https://docs.livekit.io/agents/server/options/#health-check-endpoint) [`Rolling Deployments`](https://docs.livekit.io/deploy/agents/managing-deployments/#health-checks)

## Was gefixt werden muss

### P0 – vor produktiver Freigabe

#### P0.1 Session-Abschluss und Report-Lifecycle korrigieren

`_send_dc_summary()` ruft in `src/agent.py:1771` `make_session_report()` auf, wird aber bereits in `_finish_data_collection()` vor Abschieds-Speech und vor `EndCallTool` gestartet (`src/agent.py:1700-1756`). Damit können finale History, Metriken, Endgrund und letzte Events fehlen. LiveKit spezifiziert, dass `ctx.make_session_report()` im `on_session_end`-Callback erzeugt werden soll, weil History und Metriken erst dort finalisiert sind. [`Session report lifecycle`](https://docs.livekit.io/deploy/observability/data/#session-report-lifecycle)

**Fixziel:** Ergebnis-State vor Session-Ende nur in `session.userdata` festhalten; den vollständigen Report und den finalen Webhook im `on_session_end`-Callback des `@server.rtc_session(...)` erzeugen. Das Enden des Gesprächs darf nicht von diesem Export abhängen.

#### P0.2 Fehler im Summary-Webhook dürfen das Auflegen nicht verhindern

`summary_task` wird in `src/agent.py:1719-1720` awaited; der umgebende Block fängt nur `ConnectionError`. `_send_dc_summary()` kann aber `ToolError` auslösen. Dann wird der nachfolgende programmatische `EndCallTool`-Block nicht erreicht. LiveKit empfiehlt Error-Events für nicht-recoverable Pipeline-Fehler und einen klaren, fehlertoleranten Session-Abschluss. [`Events und Fehlerbehandlung`](https://docs.livekit.io/reference/agents/events/#handling-errors) [`Job-/Session-Lifecycle`](https://docs.livekit.io/agents/logic/sessions/#lifecycle)

**Fixziel:** Auflegen in einen garantiert ausgeführten `finally`-Pfad legen; Exportfehler getrennt protokollieren und retrybar außerhalb der Sprachsession behandeln.

#### P0.3 Doppelte Ergebnis-Writes verhindern

Der Modell-Toolpfad `save_result` und `_send_dc_summary()` schreiben beide auf `energy-call-result` (`src/agent.py:1827` und `src/agent.py:2094`). Es ist im Repository weder ein Idempotency-Key noch eine deduplizierende Zustandsmaschine nachweisbar. LiveKit betont, dass kritische Aktionen in Code gegated werden müssen und dass doppelte Toolaufrufe standardmäßig erlaubt sind; Prompttext allein ist keine Sicherheitsgrenze. [`Critical action gates`](https://docs.livekit.io/agents/logic/tools/design/#gate-critical-actions) [`Duplicate-call handling`](https://docs.livekit.io/agents/logic/tools/async/#duplicate-call-handling)

**Fixziel:** genau einen autoritativen Write-Pfad festlegen. Falls beide fachlich benötigt werden, eindeutige Eventtypen und einen stabilen Idempotency-Key aus Job-/Room-/Call-ID plus Operation verwenden; n8n muss deduplizieren.

#### P0.4 Mutierende Toolparameter in Code validieren

`book_termin` beschreibt zulässige `termin_art`-Werte und den `slot_id`-Prefix nur im Docstring; die Implementierung prüft sie vor dem POST nicht. `save_result` typisiert `outcome` nur als freies `str`. Ein LLM kann deshalb ungültige oder inkonsistente Werte senden. LiveKit fordert, Correctness aus dem Prompt in Code zu verschieben und kritische Aktionen erst nach einer nachweisbaren Bestätigung auszuführen. Enge Typen und Prosa sollen sich ergänzen, nicht ersetzen. [`Pin parameter values`](https://docs.livekit.io/agents/logic/tools/design/#pin-down-parameter-values) [`Gate critical actions`](https://docs.livekit.io/agents/logic/tools/design/#gate-critical-actions)

**Fixziel:** `Literal`/Enum-Grenzen, strikte Slot-ID-Prüfung, Kundenbestätigungs-Gate und serverseitige Validierung vor jedem Write. Fehlversuche sollen eine konkrete, nicht-technische `ToolError`-Meldung liefern.

#### P0.5 Datenschutz für deutsche Kundendaten explizit lösen

Der Agent verarbeitet Namen, Telefonnummern, PLZ/Ort, Zähler- und Tarifdaten. `mark()` schreibt Events in eine lokale JSONL-Datei und zugleich in Logs (`src/agent.py:43-72`); Session-Daten werden zusätzlich an n8n exportiert. LiveKit-PII-Redaktion schützt ausschließlich in LiveKit Cloud gespeicherte Daten, nicht lokale Dateien, eigene Webhooks oder eigene OTLP-Exports. Außerdem ist die automatische PII-Erkennung laut LiveKit derzeit nur für englische Transkripte ausgelegt. [`PII coverage`](https://docs.livekit.io/deploy/observability/pii-redaction/#coverage-and-accuracy)

**Fixziel:** Datenklassifikation und Aufbewahrung definieren; PII nicht in Log-Message-Text schreiben; Events minimieren/pseudonymisieren; lokale JSONL standardmäßig abschalten oder rotieren und sicher entsorgen; n8n-Transport, Zugriff, Retention und Löschpfad dokumentieren. Cloud-PII-Redaction kann zusätzlich aktiviert werden, ersetzt diese Maßnahmen für Deutsch aber nicht.

### P1 – hohe Priorität

#### P1.1 Call-State in typed `AgentSession.userdata` verlagern

Call-spezifische Daten liegen in einem untypisierten `flow`-Dictionary und zusätzlich in `ctx.proc.userdata` (`src/agent.py:1545-1550`, `1692`, `1774`, `2207`). LiveKit dokumentiert `proc.userdata` im Server-Kontext für vorgewärmte Prozessressourcen, während per-Session-State als typed `AgentSession[MyState](userdata=...)` vorgesehen ist und über `session.userdata` sowie `RunContext.userdata` verfügbar bleibt. [`Passing state`](https://docs.livekit.io/agents/logic/agents-handoffs/#passing-state) [`Prewarm/process userdata`](https://docs.livekit.io/agents/server/options/#prewarm-function)

**Fixziel:** eine typed Session-State-Dataclass als einzige Quelle für Identität, Consent, Felder, Termin und Outcome; keine Call-Ergebnisse in Prozess-Userdata.

#### P1.2 Provider-Fallbacks und Session-Error-Handler ergänzen

Der Agent konfiguriert je genau ein STT-, LLM- und TTS-Modell. Es gibt keine Inference-Fallback-Kette und keinen `session.on("error")`-Handler. LiveKit kann über Inference-Fallbacks bei Session-, Verbindungs- und Mid-stream-Fehlern zum nächsten Provider wechseln; das Error-Event unterscheidet recoverable und unrecoverable Fehler. Bei TTS-Ausfall ist für eine garantierte Ansage vorab aufgenommenes Audio erforderlich. [`Fallback strategies`](https://docs.livekit.io/agents/logic/fallback-strategies/) [`Error event`](https://docs.livekit.io/reference/agents/events/#error-event) [`Pre-recorded fallback`](https://docs.livekit.io/reference/agents/events/#pre-recorded-audio-fallback)

**Fixziel:** mindestens STT- und TTS-Fallbacks, sinnvolle LLM-Alternative, Alarmierung bei Provider-Wechsel sowie eine kurze lokale Fehler-Audiodatei. Auswahl und Reihenfolge durch Audio-Simulation und Kosten-/Latenzmetriken validieren.

#### P1.3 Echte Agententests und Simulationen hinzufügen

`tests/test_agent_logic.py` enthält sechs synchrone Helper-/Serialisierungs-Tests. Nicht geprüft werden Begrüßung, Identitätsstopp, Permission-Pfad, Task-Reihenfolge, falscher Toolaufruf, Toolargumente, HTTP-Fehlerreaktion, Terminbestätigung, Interruptionsverhalten oder EndCall. LiveKits Testframework unterstützt `AgentSession.run()`, geordnete Event-Assertions, Tool-Call-/Output-Assertions, Tool-Mocks, Mehrturn-Tests und JudgeGroups. Simulationen testen ganze Dialoge; Audio-Simulationen messen zusätzlich Turn-Taking, Barge-in, STT-Entitäten und wahrgenommene Latenz. [`Testframework`](https://docs.livekit.io/agents/start/testing/test-framework/) [`Agent simulations`](https://docs.livekit.io/agents/start/testing/simulations/)

**Fixziel:** zuerst deterministische Tool- und Zustandsprüfungen; danach textbasierte Szenarien in CI; Audio-Szenarien nightly/pre-release für deutsche Zahlen, Namen, Zeitfenster, Hintergrundgeräusch, Packet Loss und Unterbrechungen.

#### P1.4 Toolsets pro Task wirklich begrenzen

Ab `EnergieartTask` wird `_task_tools` an fast alle nachfolgenden Tasks weitergereicht (`src/agent.py:1541`, `1585-1665`). Dadurch kann ein Feldtask auch fachfremde Schreib- oder Kalenderwerkzeuge sehen. Vier Tools liegen zwar unter LiveKits grobem Ziel von fünf bis zehn Tools pro Agent, aber unterschiedliche Phasen haben unterschiedliche Berechtigungen. LiveKit empfiehlt fokussierte Toolsets, dynamische Registrierung und getrennte Agents erst dann, wenn Rollen oder Permissions tatsächlich auseinandergehen. [`Focus the toolset`](https://docs.livekit.io/agents/logic/tools/design/#focus-the-toolset) [`Workflow pattern choice`](https://docs.livekit.io/agents/logic/workflows/#choosing-a-pattern)

**Fixziel:** Read-Tools nur den Lookup-Schritten, Kalender-Tools nur dem Termin-Teil und den Ergebnis-Write nur dem kontrollierten Abschluss geben. Ein Handoff ist dafür noch nicht zwingend; `update_tools()` oder task-spezifische Tools reichen.

#### P1.5 Hörbares Feedback bei langsamen n8n-Calls

Jeder HTTP-Call darf bis zu zehn Sekunden dauern. Während mutierender Tools werden Interruptions gesperrt, aber es gibt keinen garantierten kurzen Statussatz. Für Voice entsteht so potenziell lange, nicht unterbrechbare Stille. LiveKit empfiehlt bei Calls über ungefähr einer Sekunde eine kurze vorbestimmte Ansage oder Async-Tool-Fortschrittsupdates; externe Tools müssen zusätzlich einen Timeout behalten. [`Manage tool latency`](https://docs.livekit.io/agents/logic/tools/design/#manage-loop-latency) [`External data feedback`](https://docs.livekit.io/agents/logic/external-data/#user-feedback) [`Async tools`](https://docs.livekit.io/agents/logic/tools/async/)

**Fixziel:** kurze gecachte Ansage vor Kalender-/Buchungswrites; Timeout je Operation messwertbasiert senken; read-only Lookup optional cancellable, Writes nicht cancellable.

### P2 – Optimierung und Bereinigung

#### P2.1 Preemptive Generation nur mit Metriken deaktivieren

Der Code setzt `preemptive_generation={"enabled": False}`. LiveKit aktiviert die Funktion standardmäßig, um nach einem finalen Transkript schon vor bestätigtem Turn-Ende mit der LLM-Generierung zu beginnen. Deaktivieren spart verworfene Tokens, erhöht aber potenziell die Antwortlatenz. LiveKit weist ausdrücklich darauf hin, dass die Wirkung gemessen werden soll. [`Preemptive generation`](https://docs.livekit.io/agents/logic/turns/tuning/#all-options) [`Troubleshooting`](https://docs.livekit.io/agents/logic/turns/tuning/#troubleshooting)

**Fixziel:** A/B-Vergleich in Audio-Simulationen und Produktion anhand `e2e_latency`, Unterbrechungsrate und verworfener Generierungen; Konfiguration erst danach festschreiben.

#### P2.2 Expressive Mode und manuellen Stilprompt entflechten

Der Agent aktiviert Expressive Mode und schreibt zugleich zahlreiche manuelle Vorgaben zu Füllwörtern, Pausen, Lautstärke und hörbaren Effekten in den Hauptprompt. LiveKit erklärt, dass Expressive Mode den LLM-Prompt selbst um die TTS-Markup-Anleitung ergänzt und empfiehlt, Delivery-Regeln aus dem normalen Inhaltsprompt herauszuhalten. Bei Bedarf lässt sich die Ausdrucksbreite über `ExpressiveOptions.speech_steering` gezielt einschränken. [`Expressive Mode`](https://docs.livekit.io/agents/models/tts/expressive/)

**Fixziel:** Hauptprompt auf Persona, Inhalt und Gesprächsregeln reduzieren; Disfluencies, nonverbale Sounds und Pace über `ExpressiveOptions` konfigurieren. Für einen regulierten Sales-Agenten insbesondere Lachen, Gesang, Mund- und Reflexgeräusche eher deaktivieren.

#### P2.3 Keyterms verkleinern und automatische Erkennung begrenzen

Die aktuelle Liste mischt distinctive Begriffe (`StepEnergy`, `Michaela`, `Kilowattstunden`) mit sehr allgemeinen Wörtern (`Strom`, `Gas`, `Termin`, `Anbieter`). Da Keyterms die Erkennung aktiv beeinflussen und automatische Erkennung standardmäßig jeden Turn einen zusätzlichen LLM-Pass ausführt, sollte die Liste anhand realer WER-/Entity-Fehler kuratiert werden. LiveKit bietet dafür `turn_interval` und `max_keyterms`. [`Keyterm Management`](https://docs.livekit.io/agents/models/stt/keyterms/)

**Fixziel:** nur nachweislich fehleranfällige Entitäten behalten; `turn_interval`/`max_keyterms` setzen; Entity Recall in deutschen Audio-Simulationen messen.

#### P2.4 TaskGroup-Granularität und Beta-Abhängigkeiten beobachten

Die 15 Tasks sind fachlich nachvollziehbar, erzeugen aber viele einzelne Instruktions- und Toolschritte. Eng gekoppelte Felder könnten nach Messung in weniger Tasks gesammelt werden. Wichtiger: `TaskGroup` ist offiziell experimentell, und der Code importiert sowohl Workflows als auch `EndCallTool` aus `livekit.agents.beta`. [`Tasks: Experimental TaskGroup`](https://docs.livekit.io/agents/logic/tasks/#task-group) [`Workflows`](https://docs.livekit.io/agents/logic/workflows/)

**Fixziel:** SDK-Upgrades bewusst testen und changelog-gebunden durchführen; TaskGroup-Verhalten durch Regressionstests absichern; Tasks nur dann zusammenlegen, wenn Korrekturpfade und Dialogqualität erhalten bleiben.

#### P2.5 Eigene Observability auf die aktuellen LiveKit-Flächen ausrichten

`mark()` liefert fachliche Ereignisse, aber keine standardisierten per-turn Latenzen oder laufende Modellnutzung. LiveKit stellt vier Ebenen bereit: per-Plugin-Metriken, `ChatMessage.metrics` pro Turn, `session_usage_updated`/`session.usage` während der Session und `SessionReport` am Ende. Das session-level `metrics_collected`-Event ist deprecated. [`Metrics and usage`](https://docs.livekit.io/deploy/observability/data/#metrics-and-usage-data) [`Events`](https://docs.livekit.io/reference/agents/events/#session_usage_updated)

**Fixziel:** mindestens `e2e_latency`, LLM TTFT, TTS TTFB, Transcription-/EOU-Delay, Unterbrechungsmetriken, Tooldauer, HTTP-Status, Outcome und Modellnutzung mit Job-/Room-Korrelation exportieren; keine PII in Message-Text interpolieren.

## Telephony-spezifische Bewertung

Der Agent ist im Raum telephony-fähig: SIP-Teilnehmer werden von `RoomIO` standardmäßig akzeptiert, `BVCTelephony` ist der empfohlene Noise-Cancellation-Modus für SIP, und `EndCallTool` kann Raum und Call sauber beenden. [`Room participant management`](https://docs.livekit.io/agents/logic/sessions/#participant-management) [`Turn-Tuning für SIP`](https://docs.livekit.io/agents/logic/turns/tuning/#recommended-starting-config) [`Outbound Hangup`](https://docs.livekit.io/telephony/making-calls/outbound-calls/#hang-up)

Nicht im Repository vorhanden beziehungsweise nicht nachweisbar sind der Outbound-Orchestrator, Agent Dispatch vor dem Wählen, `CreateSIPParticipant`, `wait_until_answered`, Abbildung von SIP-Fehlercodes auf `mailbox`/`keine_antwort`/`abgelehnt`, Trunk-Konfiguration und End-to-End-Tests. LiveKit verlangt für agent-initiierte Outbound Calls zuerst Agent Dispatch und danach das Erzeugen des SIP-Teilnehmers; Pre-answer- und Mid-call-Fehler müssen separat geprüft werden. [`Agent initiated outbound calls`](https://docs.livekit.io/telephony/making-calls/outbound-calls/#agent-initiated-outbound-calls) [`Telephony failure tests`](https://docs.livekit.io/telephony/testing/#test-hangups-and-failure-paths)

Das kann außerhalb dieses Repositories in n8n oder einem Dialer existieren und ist deshalb als **nicht verifiziert**, nicht automatisch als fehlend, zu behandeln. Für eine vollständige Produktionsfreigabe müssen folgende Belege vorliegen:

- Agentname `Michaela` stimmt exakt mit Dispatch/Rule überein;
- Outbound-Trunk und Caller-ID sind korrekt, Credentials stimmen, Transport ist passend;
- Room, Agent-Teilnehmer und SIP-Attribute einschließlich Call-ID sind korrelierbar;
- Reject, Busy, No Answer, Voicemail, Caller Hangup und Agent Hangup besitzen deterministische Outcomes;
- erfolgreiche und fehlgeschlagene Calls werden sowohl im Provider als auch in LiveKit Sessions/Logs geprüft.

Diese Prüfschritte entsprechen LiveKits offizieller Telephony-Testreihenfolge. [`Telephony Testing`](https://docs.livekit.io/telephony/testing/)

## Deployment-, Health- und Secret-Bewertung

Der Server benötigt keinen selbst implementierten `/healthz`-Handler: `AgentServer` stellt automatisch `/` bereit und antwortet `200`, wenn Server und Inference-Prozess funktionieren, sonst `503`. LiveKit Cloud wartet beim Rolling Deployment bis zu fünf Minuten auf einen gesunden neuen Worker und lässt bestehende Sessions auf alten Instanzen bis zu einer Stunde auslaufen. [`Health endpoint`](https://docs.livekit.io/agents/server/options/#health-check-endpoint) [`Rolling deployment`](https://docs.livekit.io/deploy/agents/managing-deployments/#deploying-new-versions)

Die Repo-Konfiguration nutzt `.env.local` lokal und ignoriert `.env*` mit Ausnahme der leeren `.env.example`. Das entspricht der LiveKit-Empfehlung. Für Cloud-Deployments injiziert LiveKit `LIVEKIT_URL`, `LIVEKIT_API_KEY` und `LIVEKIT_API_SECRET` automatisch; andere Secrets werden verschlüsselt verwaltet und als Umgebungsvariablen oder Dateien gemountet. [`Secrets management`](https://docs.livekit.io/deploy/agents/secrets/)

Offene Punkte:

- `ENERGY_WEBHOOK_KEY` wird im Code vorausgesetzt, ist aber in `.env.example` nicht als erforderlicher Name dokumentiert;
- keine CI-Datei belegt Tests vor Deployment oder ein kontrolliertes `lk agent deploy`;
- keine dokumentierte Prüfung von Health, Logs und Session Insights nach Deployment;
- keine explizite Retention-/Redaction-Entscheidung für LiveKit-Aufnahmen und eigene n8n-Daten;
- `michaela-events.jsonl` ist nicht in `.gitignore` eingetragen und sollte wegen möglicher Kundendaten nicht versehentlich versioniert werden.

LiveKit empfiehlt Lockfile, `uv sync --locked`, unprivilegierten Container, Runtime-Secrets und Rolling Deployment mit Health Gate; diese Basis ist weitgehend vorhanden, der operative Nachweis fehlt. [`Builds`](https://docs.livekit.io/deploy/agents/builds/) [`Deployment management`](https://docs.livekit.io/deploy/agents/managing-deployments/) [`Agent Insights`](https://docs.livekit.io/deploy/observability/insights/)

## Empfohlene Zielarchitektur

1. `AgentServer` mit `on_session_end`, Session-Error-Handlern und unverändertem automatischem Health-Endpunkt.
2. `AgentSession[CallState]` als einzige typed Quelle für Kundendaten, Consent, Tasks, Termin und Outcome.
3. Ein Supervisor-Agent mit wenigen task-spezifischen Tools; `TaskGroup` nur für die geordnete, korrigierbare Datenerfassung.
4. Ein einziger, idempotenter Abschluss-Write im `on_session_end`; Kalenderbuchung separat mit Bestätigungs-Gate.
5. Inference- oder Agent-Fallbacks für STT/LLM/TTS und voraufgenommenes Audio für den Totalausfall von TTS.
6. LiveKit-Metriken plus sparsame fachliche Events; PII-Minimierung vor jedem eigenen Export.
7. Drei Testschichten: reine Business-Unit-Tests, LiveKit-Agent-Tests mit Tool-Mocks, vollständige Text-/Audio-Simulationen.
8. Telephony-Orchestrator mit explizitem Dispatch, SIP-Outcome-Mapping, Call-ID-Korrelation und Failure-Path-Tests.

Diese Zielaufteilung folgt LiveKits Trennung: Session orchestriert Medien und Modellpipeline, Agent hält die langlebige Dialogkontrolle, Tasks kapseln diskrete Arbeit, Tools führen externe Aktionen aus, und Handoffs kommen erst bei echten Rollen- oder Berechtigungsgrenzen hinzu. [`Sessions`](https://docs.livekit.io/agents/logic/sessions/) [`Workflows`](https://docs.livekit.io/agents/logic/workflows/) [`Tools`](https://docs.livekit.io/agents/logic/tools/) [`Handoffs`](https://docs.livekit.io/agents/logic/agents-handoffs/)

## Abnahmekriterien für „produktionsreif“

- Kein Ergebnis-Write kann doppelt erfolgen; Retry und Idempotenz sind getestet.
- Jeder mutierende Toolcall validiert Typ, Phase, Bestätigung, Kunden-/Room-Bindung und zulässigen Zustandsübergang in Code.
- Session-Ende und Auflegen funktionieren auch bei n8n-, STT-, LLM- oder TTS-Ausfall.
- Finaler Report entsteht in `on_session_end` und enthält vollständige History, Metriken, Close Reason und Outcome. [`Data hooks`](https://docs.livekit.io/deploy/observability/data/#session-reports)
- Provider-Fallbacks sind in kontrollierten Fehlerfällen getestet. [`Fallbacks`](https://docs.livekit.io/agents/logic/fallback-strategies/)
- LiveKit-Agententests prüfen Toolnamen/-argumente, Toolfehler, Taskübergänge und Endzustand; Simulationen decken Happy Path, Wrong Person, No Time, Hard No, Toolausfall und Korrekturen ab. [`Testframework`](https://docs.livekit.io/agents/start/testing/test-framework/) [`Simulationen`](https://docs.livekit.io/agents/start/testing/simulations/)
- Audio-Simulationen zeigen akzeptable p50/p95/p99-E2E-Latenz, Entity Accuracy, Barge-in-Verhalten und keine häufigen False Interruptions. [`Audio simulations`](https://docs.livekit.io/agents/start/testing/simulations/#audio-simulations)
- Datenschutzregeln für LiveKit Cloud, lokale Logs und n8n sind dokumentiert und umgesetzt; deutsche PII wird nicht auf LiveKits englische Redaction allein gestützt. [`PII-Redaktion`](https://docs.livekit.io/deploy/observability/pii-redaction/)
- Ein Telephony-Abnahmelauf belegt Dispatch, SIP-Attribute, Call-ID-Korrelation sowie Reject/Busy/No Answer/Hangup. [`Telephony Testing`](https://docs.livekit.io/telephony/testing/)
- Deployment läuft mit Lockfile, Secret-Injection, Health Gate, Rollback-Pfad und Post-Deploy-Sessionprüfung. [`Builds`](https://docs.livekit.io/deploy/agents/builds/) [`Deployment management`](https://docs.livekit.io/deploy/agents/managing-deployments/)

## Offizielle Primärquellen

- [Agent sessions](https://docs.livekit.io/agents/logic/sessions/)
- [Workflows](https://docs.livekit.io/agents/logic/workflows/)
- [Tasks and task groups](https://docs.livekit.io/agents/logic/tasks/)
- [Agents and handoffs](https://docs.livekit.io/agents/logic/agents-handoffs/)
- [Tool loop design](https://docs.livekit.io/agents/logic/tools/design/)
- [Turn-taking tuning](https://docs.livekit.io/agents/logic/turns/tuning/)
- [Fallback strategies](https://docs.livekit.io/agents/logic/fallback-strategies/)
- [Events and error handling](https://docs.livekit.io/reference/agents/events/)
- [Data hooks and metrics](https://docs.livekit.io/deploy/observability/data/)
- [Agent Insights](https://docs.livekit.io/deploy/observability/insights/)
- [PII redaction](https://docs.livekit.io/deploy/observability/pii-redaction/)
- [Test framework](https://docs.livekit.io/agents/start/testing/test-framework/)
- [Agent simulations](https://docs.livekit.io/agents/start/testing/simulations/)
- [Builds and Dockerfiles](https://docs.livekit.io/deploy/agents/builds/)
- [Server options and health](https://docs.livekit.io/agents/server/options/)
- [Secrets management](https://docs.livekit.io/deploy/agents/secrets/)
- [Outbound calls](https://docs.livekit.io/telephony/making-calls/outbound-calls/)
- [Telephony testing](https://docs.livekit.io/telephony/testing/)
