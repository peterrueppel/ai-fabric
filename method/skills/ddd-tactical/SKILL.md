---
name: ddd-tactical
description: "Taktisches Domain-Driven Design: Aggregate, Entities, Value Objects, Invarianten, Commands, Domain Events, Domain Services, Repositories und Read Models innerhalb eines Bounded Context modellieren. Nutzen beim Ausarbeiten oder Prüfen eines model.yaml und bei Fragen, wo eine Regel hingehört."
---

# Taktisches DDD

Ziel: Für einen Bounded Context ein vollständiges, validierendes `model.yaml` (Format im Skill `domain-model`), aus dem jedes Technik-Binding Code erzeugen kann, ohne fachliche Annahmen treffen zu müssen.

## Bausteine und Entscheidungsregeln

**Value Object**: wird über seine Werte verglichen, ist unveränderlich und validiert sich selbst (`rules`). Im Zweifel zuerst ein Value Object wählen. Primitive Obsession vermeiden: Geldbetrag, E-Mail und Signatur sind Value Objects, kein `string` oder `integer`.

**Entity**: hat eine Identität, die über Zustandsänderungen hinweg gleich bleibt. Existiert nur innerhalb eines Aggregats.

**Aggregat**: Konsistenzgrenze. Alles, was eine Invariante **sofort und gemeinsam** einhalten muss, liegt in einem Aggregat. Regeln:
1. Nur die Aggregatwurzel ist von außen erreichbar; Änderungen laufen über ihre Commands.
2. Andere Aggregate werden **nur über ihre Identity** referenziert (der Validator erzwingt das).
3. Eine Transaktion ändert genau ein Aggregat. Konsistenz über Aggregate hinweg entsteht über Domain Events (eventual consistency).
4. Klein halten: so groß wie die Invarianten es verlangen, nicht größer.

**Invariante** (`INV-n`): eine Regel, die nach jedem Command gilt. Formulierung in der Fachsprache, prüfbar, ohne Technik. Jede Invariante wird von mindestens einem Command unter `checks` referenziert.

**Command**: Absicht im Imperativ (`MediumAusleihen`). Hat `params`, prüft Invarianten, emittiert Events und kann mit benannten fachlichen Fehlern scheitern (`failsWith`, z. B. `MediumBereitsAusgeliehen`). Genau ein Command pro Aggregat hat `creates: true` (Factory), es sei denn, es entsteht auf mehrere Arten.

**Domain Event**: Tatsache in der Vergangenheitsform (`MediumAusgeliehen`). Enthält, was Konsumenten brauchen, ohne das Aggregat erneut zu laden. Events, die andere Kontexte erreichen, stehen zusätzlich unter `integration.publishes` und sind damit Published Language: Änderungen daran müssen abwärtskompatibel sein.

**Domain Service**: nur für Fachlogik, die mehrere Aggregate oder externe Fachregeln braucht und keinem Aggregat natürlich gehört. Kein Ersatz für Methoden auf dem Aggregat.

**Read Model / Query**: lesende Sicht, zugeschnitten auf einen Anwendungsfall. Queries geben nie Aggregate zurück.

**Repository** (Driven Port `kind: repository`): genau eines pro Aggregat. Standardoperationen (laden per Identity, speichern) sind implizit; zusätzliche Operationen unter `operations` angeben.

## Vorgehen für einen Kontext

1. Events des Kontexts aus der Discover-Phase sammeln.
2. Für jedes Event fragen: Welcher Command löst es aus? Welche Regeln müssen dabei gelten?
3. Commands und Regeln gruppieren, die dieselben Daten konsistent halten müssen → Aggregat-Kandidaten.
4. Für jedes Aggregat Identity, Attribute, Entities und Value Objects festlegen.
5. Invarianten nummerieren und den Commands zuordnen; fachliche Fehler benennen.
6. Read Models und Queries aus den Anzeige-Bedürfnissen der Akteure ableiten.
7. Driving Ports je Akteur bilden, Driven Ports ergänzen (siehe Skill `ports-adapters`).
8. Validieren (Skill `domain-model`), Warnungen entscheiden.
9. Je Command mindestens ein Szenario in `notes.md` festhalten (Gegeben, Wenn, Dann), inklusive der Fehlerfälle. Diese Szenarien werden später zu Tests.

## Typische Fehler
- Aggregat enthält ein anderes Aggregat statt dessen Identity
- „God Aggregate“, das alles enthält, weil „es ja zusammengehört“
- Invarianten, die eigentlich UI-Validierung sind (Format) → gehören ins Value Object
- Anämisches Modell: Commands fehlen, nur Attribute → eher ein Read Model
- Technikbegriffe im Modell (`DTO`, `Tabelle`, `Endpoint`, `Service-Klasse`)
