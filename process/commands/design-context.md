---
description: Phase 2, taktisches Modell eines Bounded Context ausarbeiten und API-Vertrag ableiten
argument-hint: "<Kontext>"
---

Phase **Design** für den Kontext: $ARGUMENTS

1. Lade `fabric-process:delivery-process`. Lies `fabric.yaml`.
2. Prüfe, dass `konzeption/domain/contexts/<kontext>/model.yaml` existiert. Sonst zuerst `/discover` empfehlen und stoppen.
3. Übergib die Ausarbeitung an den Agent **domain-modeler**: Modell vervollständigen, je Operation User Story mit Gherkin-Akzeptanztests unter `konzeption/stories/` anlegen, validieren und den API-Vertrag `umsetzung/contracts/openapi/<kontext>.yaml` erzeugen.
4. Lies den Bericht `berichte/<kontext>/design.md` und `notes.md` und lege das Ergebnis vor: Aggregate mit Invarianten, Commands mit Fehlern, Driving Ports, angelegte Stories, **offene Begriffe, Annahmen und offene Fragen**. Kläre die offenen Fragen mit mir und lass das Modell danach anpassen.
5. Starte den Agent **gate-checker** mit Phase `design` für den Kontext und prüfe anhand seines Berichts `berichte/<kontext>/gate-design.md` das Gate der Phase. Schlage den ersten Slice vor: eine Operation, die den meisten fachlichen Wert bzw. das meiste Risiko trägt. Nächster Schritt ist `/design-ux` oder, wenn die Phase UX für die Operation entfällt, direkt `/implement-slice`.
