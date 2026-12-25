// Vorlage des Bindings "flutter": führt die Akzeptanztests der Stories als
// Widget-Tests an der Oberfläche aus. Ablage: test/acceptance/acceptance_test.dart.
// Aufruf aus dem Projektverzeichnis (stack.frontend.path), darauf bezieht sich der Pfad.
import 'package:flutter_test/flutter_test.dart';

import 'gherkin.dart';
import 'welt.dart';
// Je Kontext: import '{ctx}/{thema}_schritte.dart';

/// Wurzel der Stories, relativ zu stack.frontend.path. Bei tieferem Pfad anpassen.
const storiesWurzel = '../../konzeption/stories';

/// Je umgesetzter Operation ein Eintrag '<kontext>/<operation>'.
const stories = <String>[
  // '{ctx}/{op}',
];

void main() {
  final schritte = Schritte<Welt>();
  // Je Schrittdatei: registriere{Thema}Schritte(schritte);

  for (final szenario in ladeStories(storiesWurzel, stories)) {
    testWidgets('${szenario.funktionalitaet}: ${szenario.name}', (tester) async {
      await schritte.ausfuehren(Welt(tester), szenario);
    });
  }
}
