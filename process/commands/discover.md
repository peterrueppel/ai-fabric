---
description: Phase 1, Fachdomäne erkunden (Glossar, Bounded Contexts, Context Map, Modellgerüste)
argument-hint: "[Thema oder Fachbereich, optional]"
---

Phase **Discover** der KI-Fabrik. Fokus: $ARGUMENTS

1. Lade die Skills `fabric-process:delivery-process`, `fabric-method:ddd-strategic`, `fabric-method:ubiquitous-language` und `fabric-method:domain-model`.
2. Prüfe das Projekt-Layout mit dem Skript aus `delivery-process`. Weicht es ab, die Umstellung vorschlagen und stoppen. Lies `fabric.yaml` und vorhandene Dateien unter `konzeption/domain/`. Fasse in 3 bis 5 Sätzen zusammen, was schon da ist.
3. Erkunde die Domäne **im Dialog**: Stelle pro Runde höchstens 3 gezielte Fragen (Ereignisse, Akteure, Regeln, Begriffe mit mehreren Bedeutungen). Warte auf Antworten, triff keine stillen Annahmen.
4. Aktualisiere nach jeder Runde `konzeption/domain/glossary.md`. Tauchen mehrere Wörter für dasselbe auf, frage, welches gilt, und verbiete die anderen.
5. Schlage einen Schnitt in Bounded Contexts mit Klassifikation vor und begründe ihn. Erst nach Zustimmung weiter.
6. Schreibe `konzeption/domain/context-map.md` und lege je Kontext `konzeption/domain/contexts/<kontext>/model.yaml` (Gerüst mit Aggregat-Kandidaten, Events, Integration) und `notes.md` an.
7. Erzeuge die Architekturdokumentation mit dem Skript aus `fabric-method:architecture-docs`. Validiere und prüfe das Gate der Phase aus `delivery-process`. Nenne als nächsten Schritt `/design-context <Kontext>` für den Kontext mit dem größten Wert (in der Regel `core`).
