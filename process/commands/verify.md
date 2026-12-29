---
description: Phase 5, Modell, Build, Tests, Architekturregeln und Review für das ganze Projekt oder einen Kontext prüfen
argument-hint: "[Kontext, optional]"
---

Phase **Verify**. Umfang: $ARGUMENTS (leer = ganzes Projekt)

1. Lade `fabric-process:delivery-process`. Lies `fabric.yaml`.
2. Starte den Agent **gate-checker** mit Phase `verify` für den Umfang. Er führt Projekt-Layout, Modell-Validator, Sprachprüfung, Architekturdokumentation sowie **build**, **test** und **architekturprüfung** jedes Bindings aus und schreibt `berichte/verify/gate.md`. Führe diese Prüfläufe nicht selbst aus.
3. Starte danach den Agent **reviewer** für den Umfang. Er schreibt `berichte/verify/review.md`.
4. Berichte anhand der beiden Dateien als Tabelle „Prüfung | Ergebnis | Details“ mit eigenen Zeilen für die Akzeptanztests des Backends und die Systemtests, darunter die Muss-Befunde. Nichts automatisch beheben, sondern die nächsten Schritte vorschlagen.
