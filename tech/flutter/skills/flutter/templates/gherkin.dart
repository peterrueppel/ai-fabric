// Vorlage des Bindings "flutter": liest die Feature-Dateien der Stories
// unverändert an ihrem Ablageort und führt sie mit Schrittdefinitionen aus.
// Ablage: test/acceptance/gherkin.dart. Nicht je Projekt umbauen.
//
// Unterstützt: "# language: de", Funktionalität, Grundlage, Szenario/Beispiel,
// Szenariogrundriss/Szenariovorlage mit Beispiele, Tags, die Schrittwörter
// Angenommen, Gegeben sei(en), Wenn, Dann, Und, Aber.
// Nicht unterstützt: Datentabellen und Doc Strings an Schritten (Fehler beim Laden).
import 'dart:io';

typedef Schritt<W> = Future<void> Function(W welt, List<String> werte);

class Szenario {
  Szenario(this.funktionalitaet, this.name, this.tags, this.schritte);

  final String funktionalitaet;
  final String name;
  final Set<String> tags;
  final List<String> schritte;
}

const _schrittwoerter = [
  'Angenommen ',
  'Gegeben seien ',
  'Gegeben sei ',
  'Wenn ',
  'Dann ',
  'Und ',
  'Aber ',
];

String? _nach(String zeile, List<String> anfaenge) {
  for (final anfang in anfaenge) {
    if (zeile.startsWith(anfang)) return zeile.substring(anfang.length).trim();
  }
  return null;
}

List<String> _zellen(String zeile) => zeile
    .substring(1, zeile.lastIndexOf('|'))
    .split('|')
    .map((z) => z.trim())
    .toList();

/// Liest eine Feature-Datei. Grundrisse werden je Beispielzeile zu einem Szenario.
List<Szenario> leseFeature(String pfad) {
  final szenarien = <Szenario>[];
  var funktionalitaet = '';
  var featureTags = <String>{};
  var offeneTags = <String>{};
  final grundlage = <String>[];

  String? name;
  var tags = <String>{};
  var schritte = <String>[];
  var grundriss = false;
  List<String>? kopf;
  final zeilenDerBeispiele = <List<String>>[];
  var ziel = 'kopf'; // kopf | grundlage | szenario | beispiele

  Never fehler(int nr, String text) =>
      throw FormatException('$pfad:${nr + 1}: $text');

  void schliesseAb() {
    final n = name;
    if (n == null) return;
    if (!grundriss) {
      szenarien.add(Szenario(funktionalitaet, n, tags, [...grundlage, ...schritte]));
    } else {
      final k = kopf;
      if (k == null || zeilenDerBeispiele.isEmpty) {
        throw FormatException('$pfad: Szenariogrundriss "$n" ohne Beispiele');
      }
      for (final zeile in zeilenDerBeispiele) {
        String ersetze(String text) {
          for (var i = 0; i < k.length; i++) {
            text = text.replaceAll('<${k[i]}>', zeile[i]);
          }
          return text;
        }

        szenarien.add(Szenario(
          funktionalitaet,
          '${ersetze(n)} (${zeile.join(', ')})',
          tags,
          [...grundlage, ...schritte.map(ersetze)],
        ));
      }
    }
    name = null;
    schritte = <String>[];
    kopf = null;
    zeilenDerBeispiele.clear();
  }

  final zeilen = File(pfad).readAsLinesSync();
  for (var nr = 0; nr < zeilen.length; nr++) {
    final zeile = zeilen[nr].trim();
    if (zeile.isEmpty || zeile.startsWith('#')) continue;

    if (zeile.startsWith('@')) {
      offeneTags.addAll(zeile.split(RegExp(r'\s+')));
      continue;
    }
    if (zeile.startsWith('"""') || zeile.startsWith('```')) {
      fehler(nr, 'Doc Strings werden nicht unterstützt');
    }

    final feature = _nach(zeile, ['Funktionalität:', 'Funktion:']);
    if (feature != null) {
      funktionalitaet = feature;
      featureTags = offeneTags;
      offeneTags = <String>{};
      continue;
    }
    if (_nach(zeile, ['Grundlage:', 'Hintergrund:', 'Voraussetzungen:']) != null) {
      ziel = 'grundlage';
      continue;
    }
    final neuerGrundriss = _nach(zeile, ['Szenariogrundriss:', 'Szenariovorlage:']);
    final neuesSzenario =
        neuerGrundriss ?? _nach(zeile, ['Szenario:', 'Beispiel:']);
    if (neuesSzenario != null) {
      schliesseAb();
      name = neuesSzenario;
      grundriss = neuerGrundriss != null;
      tags = {...featureTags, ...offeneTags};
      offeneTags = <String>{};
      ziel = 'szenario';
      continue;
    }
    if (_nach(zeile, ['Beispiele:']) != null) {
      if (!grundriss || name == null) fehler(nr, 'Beispiele ohne Szenariogrundriss');
      offeneTags = <String>{};
      ziel = 'beispiele';
      continue;
    }
    if (zeile.startsWith('|')) {
      if (ziel != 'beispiele') {
        fehler(nr, 'Datentabellen an Schritten werden nicht unterstützt');
      }
      final zellen = _zellen(zeile);
      final k = kopf;
      if (k == null) {
        kopf = zellen;
      } else {
        if (zellen.length != k.length) fehler(nr, 'Spaltenzahl passt nicht zum Kopf');
        zeilenDerBeispiele.add(zellen);
      }
      continue;
    }

    final schritt = _nach(zeile, _schrittwoerter);
    if (schritt != null) {
      if (ziel == 'grundlage') {
        grundlage.add(schritt);
      } else if (ziel == 'szenario') {
        schritte.add(schritt);
      } else {
        fehler(nr, 'Schritt außerhalb von Grundlage oder Szenario');
      }
      continue;
    }
    // Freitext unter Funktionalität, Grundlage oder Szenariotitel ist Beschreibung.
    if (ziel == 'beispiele' || (ziel == 'szenario' && schritte.isNotEmpty)) {
      fehler(nr, 'Zeile nicht verstanden: "$zeile"');
    }
  }
  schliesseAb();
  return szenarien;
}

/// Lädt die Szenarien der eingetragenen Stories (`<kontext>/<operation>`).
/// Eine Auswahl ohne Szenarien ist ein Fehler.
List<Szenario> ladeStories(
  String wurzel,
  List<String> stories, {
  Set<String> ohneTags = const {},
}) {
  final szenarien = <Szenario>[];
  for (final story in stories) {
    final verzeichnis = Directory('$wurzel/$story/acceptance-tests');
    if (!verzeichnis.existsSync()) {
      throw StateError('Story-Verzeichnis fehlt: ${verzeichnis.path}');
    }
    final dateien = verzeichnis
        .listSync()
        .whereType<File>()
        .where((d) => d.path.endsWith('.feature'))
        .map((d) => d.path)
        .toList()
      ..sort();
    final gelesen = dateien.expand(leseFeature).toList();
    if (gelesen.isEmpty) throw StateError('Story ohne Szenarien: $story');
    szenarien.addAll(gelesen);
  }
  final auswahl =
      szenarien.where((s) => !s.tags.any(ohneTags.contains)).toList();
  if (auswahl.isEmpty) {
    throw StateError('Keine Szenarien ausgewählt. Stories eintragen.');
  }
  return auswahl;
}

class _Definition<W> {
  _Definition(this.muster, this.ausdruck, this.ausfuehren);

  final String muster;
  final RegExp ausdruck;
  final Schritt<W> ausfuehren;
}

/// Schrittdefinitionen aller Kontexte. Platzhalter im Muster:
/// `{string}` (in Anführungszeichen), `{int}`, `{float}`.
/// Die Werte kommen als Text in der Reihenfolge des Musters an.
class Schritte<W> {
  final _definitionen = <_Definition<W>>[];

  void schritt(String muster, Schritt<W> ausfuehren) {
    if (_definitionen.any((d) => d.muster == muster)) {
      throw StateError('Schritt doppelt definiert: "$muster"');
    }
    final quelle = RegExp.escape(muster)
        .replaceAll(r'\{string\}', '"([^"]*)"')
        .replaceAll(r'\{int\}', r'(-?\d+)')
        .replaceAll(r'\{float\}', r'(-?\d+(?:[.,]\d+)?)');
    _definitionen.add(_Definition(muster, RegExp('^$quelle\$'), ausfuehren));
  }

  /// Führt die Schritte der Reihe nach aus. Undefinierte und mehrdeutige
  /// Schritte lassen das Szenario scheitern.
  Future<void> ausfuehren(W welt, Szenario szenario) async {
    for (final text in szenario.schritte) {
      final passend = <_Definition<W>>[
        for (final d in _definitionen)
          if (d.ausdruck.hasMatch(text)) d,
      ];
      if (passend.isEmpty) {
        throw StateError('Undefinierter Schritt: "$text"');
      }
      if (passend.length > 1) {
        throw StateError(
          'Mehrdeutiger Schritt: "$text" passt auf '
          '${passend.map((d) => '"${d.muster}"').join(' und ')}',
        );
      }
      final treffer = passend.single.ausdruck.firstMatch(text)!;
      await passend.single.ausfuehren(welt, [
        for (var i = 1; i <= treffer.groupCount; i++) treffer.group(i)!,
      ]);
    }
  }
}
