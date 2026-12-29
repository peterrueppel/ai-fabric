---
description: Phase 3, Bedienung einer Operation im Dialog abstimmen (Varianten, klickbarer Entwurf, freigegebene UX-Spezifikation)
argument-hint: "<Kontext> <Operation> [Oberfläche]"
---

Phase **UX**: $ARGUMENTS

Ohne dritte Angabe gilt die Hauptoberfläche (Stack-Eintrag `frontend`, Ablage `konzeption/ux/<kontext>/`). Mit `<name>` gilt die weitere Oberfläche `frontend-<name>` mit der Ablage `konzeption/ux/<kontext>/<name>/`. „UX-Verzeichnis“ meint unten diese Ablage.

Führe diese Phase **selbst im Dialog mit mir**. Übergib sie nicht an einen Agent, denn Agents können keine Rückfragen mit mir klären.

1. Lade `fabric-process:delivery-process`, `fabric-method:ux-design` und `fabric-method:ubiquitous-language`. Lies `fabric.yaml`, `konzeption/domain/glossary.md`, `model.yaml` und `notes.md` des Kontexts, die Story samt Akzeptanztests unter `konzeption/stories/<kontext>/<operation>/` sowie vorhandene Dateien unter `konzeption/ux/`, auch die der anderen Oberflächen.
2. Prüfe die Voraussetzungen: Der Stack hat den Eintrag der gewählten Oberfläche, das Gate der Phase Design ist erfüllt, die Operation existiert in einem Driving Port mit menschlichem Akteur (nicht `actor: system`). Fehlt etwas am Modell, auf `/design-context` verweisen und stoppen. Braucht die Operation keine Oberfläche, das sagen und stoppen.
3. Fasse kurz zusammen: Akteur, Ziel, Eingaben, Ergebnis, mögliche Fehler. Stelle dann pro Runde höchstens 3 gezielte Fragen (Nutzungssituation, Häufigkeit, was davor und danach passiert). Warte auf Antworten.
4. Ist die `ux.md` im UX-Verzeichnis noch nicht freigegeben, kläre **zuerst** Seiten und Navigation für alle Operationen des Kontexts mit menschlichem Akteur und hole meine Freigabe dafür ein. Für eine weitere Oberfläche kläre dabei mit mir, welche Operationen sie überhaupt anbietet. Ordnet ihre freigegebene `ux.md` die Operation keiner Seite zu, frage, ob sie aufgenommen werden soll, statt sie stillschweigend zu entwerfen. Muss sich eine freigegebene `ux.md` für diese Operation inhaltlich ändern, lege die Änderung zur erneuten Freigabe vor.
5. Erstelle 2 bis 3 Varianten als Entwürfe. Nenne je Variante den absoluten Dateipfad, die Idee, Stärken und Schwächen, und gib eine Empfehlung ab. Bei einer kleinen Operation, für die freigegebene Muster die Bedienung schon festlegen, genügt ein Entwurf. Sag das dann dazu.
6. Schärfe die gewählte Variante mit mir nach und schreibe dabei die Spezifikation `<operation>.md` im UX-Verzeichnis mit `status: entwurf`.
7. Zeigt sich eine **Modelllücke** (fehlende Angabe, Operation oder fehlender Begriff): stoppen, die Lücke mit einem Vorschlag vorlegen und nach meiner Zustimmung Modell und API-Vertrag anpassen lassen (Agent domain-modeler). Danach weiter entwerfen.
8. Benenne den gewählten Entwurf in `<operation>.html` um, lösche die übrigen in dieser Runde erstellten Varianten und halte die Entscheidung in `ux.md` fest. Führe das Prüfskript der Ubiquitous Language aus und gehe die Fertig-Kriterien aus `ux-design` durch.
9. Frage ausdrücklich nach der Freigabe. Setze erst nach meinem Ja `status: freigegeben` mit Datum und nenne `/implement-slice <Kontext> <Operation>` als nächsten Schritt.
