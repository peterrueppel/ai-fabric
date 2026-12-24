---
description: Phase 5, Modell, Build, Tests, Architekturregeln und Review für das ganze Projekt oder einen Kontext prüfen
argument-hint: "[Kontext, optional]"
---

Phase **Verify**. Umfang: $ARGUMENTS (leer = ganzes Projekt)

1. Lade `fabric-process:delivery-process`, `fabric-method:domain-model`, `fabric-method:ubiquitous-language` und `fabric-method:architecture-docs`. Lies `fabric.yaml`.
2. Prüfe das Projekt-Layout mit dem Skript aus `delivery-process`. Führe den Modell-Validator über `konzeption/domain/contexts` und das Prüfskript der Ubiquitous Language über das Projekt aus. Prüfe die Architekturdokumentation mit `--check`.
3. Lade für jede Stack-Rolle das Binding und führe dessen Befehle **build**, **test** und **architekturprüfung** im jeweiligen `path` aus. **test** enthält beim Backend die Akzeptanztests; nenne sie im Bericht in einer eigenen Zeile, ebenso die Systemtests der Rolle `systemtest`.
4. Starte den Agent **reviewer** für den Umfang.
5. Berichte als Tabelle „Prüfung | Ergebnis | Details“ und darunter die Muss-Befunde. Nichts automatisch beheben, sondern die nächsten Schritte vorschlagen.
