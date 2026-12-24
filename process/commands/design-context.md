---
description: Phase 2, taktisches Modell eines Bounded Context ausarbeiten und API-Vertrag ableiten
argument-hint: "<Kontext>"
---

Phase **Design** für den Kontext: $ARGUMENTS

1. Lade `fabric-process:delivery-process`. Lies `fabric.yaml`.
2. Prüfe, dass `domain/contexts/<kontext>/model.yaml` existiert. Sonst zuerst `/discover` empfehlen und stoppen.
3. Übergib die Ausarbeitung an den Agent **domain-modeler**: Modell vervollständigen, Szenarien schreiben, validieren und den API-Vertrag `contracts/openapi/<kontext>.yaml` erzeugen.
4. Lege das Ergebnis vor: Aggregate mit Invarianten, Commands mit Fehlern, Driving Ports, **offene Begriffe, Annahmen und offene Fragen**. Kläre die offenen Fragen mit mir und lass das Modell danach anpassen.
5. Prüfe das Gate der Phase (Validator und Prüfskript aus `fabric-method:ubiquitous-language` selbst ausführen). Schlage den ersten Slice vor: eine Operation, die den meisten fachlichen Wert bzw. das meiste Risiko trägt. Nächster Schritt ist `/design-ux` oder, wenn die Phase UX für die Operation entfällt, direkt `/implement-slice`.
