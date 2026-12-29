---
description: Phase 4, einen vertikalen Slice (eine Operation) durch alle Stack-Einträge umsetzen
argument-hint: "<Kontext> <Operation>"
---

Phase **Implement**: $ARGUMENTS

1. Lade `fabric-process:delivery-process`. Lies `fabric.yaml` und bestimme die Stack-Einträge, ihre Rollen und ihre Bindings. Liegt `berichte/<kontext>/<operation>/status.yaml` vor, lies sie und die unter `offen` genannten Berichte, fasse den Stand in 2 bis 3 Sätzen zusammen und setze dort fort: Einträge mit `fertig` startest du nicht erneut. Fehlt ein Stack-Eintrag in der Datei, ergänze ihn mit `offen` und setze `review` und `gate` auf `offen`.
2. Prüfe die Voraussetzungen: Das Modell validiert, die Operation existiert in einem Driving Port, ihre Story mit Akzeptanztests liegt unter `konzeption/stories/<kontext>/<operation>/`, `umsetzung/contracts/openapi/<kontext>.yaml` existiert, das Prüfskript aus `fabric-method:ubiquitous-language` meldet keine Fehler und der Slice berührt keinen offenen Begriff. Fehlt etwas, auf `/design-context` verweisen und stoppen.
   Hat der Stack eine Rolle `frontend` und die Operation einen menschlichen Akteur (nicht `actor: system`), müssen außerdem `konzeption/ux/<kontext>/ux.md` und `konzeption/ux/<kontext>/<operation>.md` den Status `freigegeben` haben und zum aktuellen Modell passen. Sonst auf `/design-ux` verweisen und stoppen. Gibt es den Kontext laut ADR nur auf einer weiteren Oberfläche, bekommt `frontend` `entfaellt`, und diese Bedingung gilt allein für die weitere Oberfläche.
   Hat der API-Vertrag des Kontexts keine Pfade und ein ADR begründet das (Kontext ohne Backend), bekommen `backend` und `systemtest` `entfaellt`.
   Für jede weitere Oberfläche `frontend-<name>` gilt dasselbe mit `konzeption/ux/<kontext>/<name>/`, aber nur, wenn ihre `ux.md` die Operation einer Seite zuordnet. Fehlt ihre `ux.md` oder nennt sie die Operation nicht, bekommt der Eintrag `entfaellt`. Nenne das im Plan ausdrücklich, damit ich widersprechen kann. Nur wenn ich es ausdrücklich verlange, vorab allein das Backend umsetzen. Der Slice ist dann noch nicht fertig.
3. Zeige einen kurzen Plan: welche Modellelemente der Slice berührt, welche Stack-Einträge in welcher Reihenfolge und welche entfallen. Lege `status.yaml` an, falls sie fehlt (Format in `delivery-process`). Schreibe sie nach jedem Agent fort und lies von dessen Bericht nur, was du für Stand, Protokoll und nächste Schritte brauchst.
4. Starte für jeden Stack-Eintrag den Agent **implementer** mit Kontext, Operation und Stack-Eintrag:
   - zuerst `backend`, weil es den API-Vertrag implementiert, außer in einem Kontext ohne Backend,
   - dann `frontend` anhand der freigegebenen UX-Spezifikation, nur wenn die Operation über einen Driving Port mit menschlichem Akteur läuft (nicht `actor: system`),
   - dann jede weitere Oberfläche `frontend-<name>`, die die Operation anbietet, anhand ihrer eigenen UX-Spezifikation,
   - zuletzt `systemtest`, falls im Stack vorhanden: Er bringt die Akzeptanztests der Story gegen das Gesamtsystem zur Ausführung. Braucht das Backend oder Frontend dafür noch etwas (Systemtest-Modus, Startbefehl), ergänzt es zuvor der Implementer der jeweiligen Rolle. Meldet der Systemtest einen Fehler im Anwendungscode, behebt ihn ebenfalls die zuständige Rolle.
5. Meldet ein Implementer eine **Modelllücke** oder einen fehlenden Fachbegriff: stoppen, die Lücke vorlegen, nach Zustimmung Glossar und Modell ändern (Agent domain-modeler) und dann fortsetzen. Betrifft die Änderung die UX-Spezifikation oder meldet ein Implementer eine **UX-Lücke**: stoppen und mit `/design-ux` klären und neu freigeben lassen, bevor die betroffene Oberfläche weitergebaut wird.
6. Starte danach den Agent **gate-checker** mit Phase `implement` für diesen Slice. Lass Fehlschläge vom zuständigen Implementer beheben und die Prüfläufe wiederholen.
7. Starte den Agent **reviewer** für diesen Slice. Lass Muss-Befunde aus `review.md` vom zuständigen Implementer beheben, danach laufen gate-checker und reviewer erneut.
8. Prüfe anhand von `gate.md` und `review.md` das Gate der Phase und setze in `status.yaml` `gate: erfuellt`. Schlage einen Commit `<kontext>: <Operation>` vor, committe aber nicht ohne meine Zustimmung.
