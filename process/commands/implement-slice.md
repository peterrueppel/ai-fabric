---
description: Phase 3, einen vertikalen Slice (eine Operation) durch alle Stack-Rollen umsetzen
argument-hint: "<Kontext> <Operation>"
---

Phase **Implement**: $ARGUMENTS

1. Lade `fabric-process:delivery-process`. Lies `fabric.yaml` und bestimme die Stack-Rollen und ihre Bindings.
2. Prüfe die Voraussetzungen: Das Modell validiert, die Operation existiert in einem Driving Port, `contracts/openapi/<kontext>.yaml` existiert. Fehlt etwas, auf `/design-context` verweisen und stoppen.
3. Zeige einen kurzen Plan: welche Modellelemente der Slice berührt, welche Rollen in welcher Reihenfolge.
4. Starte für jede Rolle den Agent **implementer** mit Kontext, Operation und Rolle:
   - zuerst `backend`, weil es den API-Vertrag implementiert,
   - dann `frontend`, nur wenn die Operation über einen Driving Port mit menschlichem Akteur läuft (nicht `actor: system`).
5. Meldet ein Implementer eine **Modelllücke**: stoppen, die Lücke vorlegen, nach Zustimmung das Modell ändern (Agent domain-modeler) und dann fortsetzen.
6. Starte danach den Agent **reviewer** für diesen Slice. Lass Muss-Befunde vom zuständigen Implementer beheben.
7. Prüfe das Gate der Phase. Schlage einen Commit `<kontext>: <Operation>` vor, committe aber nicht ohne meine Zustimmung.
