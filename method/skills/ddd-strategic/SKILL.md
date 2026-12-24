---
name: ddd-strategic
description: "Strategisches Domain-Driven Design: Fachdomäne erkunden, Ubiquitous Language aufbauen, Subdomänen klassifizieren, Bounded Contexts schneiden und eine Context Map erstellen. Nutzen in der Discover-Phase oder wenn Kontextgrenzen, Glossar oder Beziehungen zwischen Kontexten geklärt werden."
---

# Strategisches DDD

Ziel: Die Fachdomäne so zerlegen, dass jeder Bounded Context ein in sich stimmiges Modell mit eigener Sprache hat. Ergebnisse sind `konzeption/domain/glossary.md`, `konzeption/domain/context-map.md` und je Kontext ein Gerüst unter `konzeption/domain/contexts/<kontext>/model.yaml`.

## Vorgehen

1. **Domäne erzählen lassen.** Mit Domain Storytelling oder Event Storming arbeiten: Welche fachlichen Ereignisse passieren (Vergangenheitsform: „Medium ausgeliehen“)? Wer löst sie aus? Was muss vorher gelten? Fragen stellen statt annehmen, nur wenige Fragen pro Runde.
2. **Sprache sammeln.** Jeden Fachbegriff ins Glossar: Begriff, Kontext, Bedeutung, Abgrenzung, Beispiel. Bedeutet ein Begriff in zwei Bereichen Unterschiedliches, ist das ein starker Hinweis auf eine Kontextgrenze. Dann gibt es **zwei Einträge**, je einer pro Kontext. Nennt jemand mehrere Wörter für dasselbe, eines auswählen lassen und die anderen unter „Verbotene Begriffe“ eintragen (Policy im Skill `ubiquitous-language`).
3. **Subdomänen klassifizieren.**
   - `core`: Wettbewerbsvorteil, hier lohnt sich das reichhaltige Modell.
   - `supporting`: notwendig, fachspezifisch, aber kein Differenzierungsmerkmal.
   - `generic`: Standardproblem, lieber kaufen oder einfach halten.
4. **Bounded Contexts schneiden.** Heuristiken:
   - eine Sprache pro Kontext, kein Begriff mit zwei Bedeutungen
   - hohe Kohäsion der Ereignisse, wenige Abhängigkeiten nach außen
   - ein Team bzw. ein Verantwortlicher pro Kontext denkbar
   - Konsistenzanforderungen: Was *sofort* konsistent sein muss, liegt im selben Kontext, alles andere darf eventual consistent über Events laufen
   - lieber zu Beginn weniger, größere Kontexte und später teilen
5. **Context Map erstellen.** Für jede Beziehung: Upstream, Downstream und Muster.

## Beziehungsmuster der Context Map

| Muster | Bedeutung |
|---|---|
| Customer–Supplier | Downstream äußert Bedürfnisse, Upstream liefert |
| Conformist | Downstream übernimmt das Upstream-Modell unverändert |
| Anti-Corruption Layer (ACL) | Downstream übersetzt das fremde Modell in das eigene |
| Open Host Service / Published Language | Upstream bietet eine stabile, dokumentierte Schnittstelle bzw. ein stabiles Event-Format |
| Shared Kernel | gemeinsam gepflegter kleiner Modellteil (sparsam einsetzen) |
| Separate Ways | keine Integration |

Standard dieser Fabrik: **Published Language über Domain Events plus ACL im Downstream**. Im Modell steht das unter `integration.publishes` und `integration.consumes[].translation`.

## Vorlagen

**glossary.md**: Tabellen „Begriffe“, „Akteure“ und „Verbotene Begriffe“, Format im Skill `ubiquitous-language`.

**context-map.md**: Liste der Kontexte mit Klassifikation und Verantwortung, dann eine Tabelle der Beziehungen (Upstream, Downstream, Muster, ausgetauschte Events) und ein Mermaid-Diagramm (`flowchart LR`).

## Fertig, wenn
- jeder Kontext eine Klassifikation und einen Satz Verantwortung hat,
- jeder Begriff im Glossar genau einem Kontext zugeordnet ist (oder bewusst mehreren, mit getrennter Bedeutung),
- das Prüfskript aus `ubiquitous-language` keine Fehler meldet und kein Synonym geduldet wird,
- jede Beziehung ein Muster und die ausgetauschten Events nennt,
- für jeden Kontext ein `model.yaml` existiert, das validiert (siehe Skill `domain-model`).
