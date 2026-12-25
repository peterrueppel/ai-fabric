// Vorlage des Bindings "flutter": setzt die Regeln aus fabric-method:ports-adapters durch.
// Ablage: test/architecture_test.dart. Platzhalter {paket} = name aus pubspec.yaml.
// Die Regeln nicht lockern, Ausnahmen nur per ADR.
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

const paket = '{paket}';

/// Schicht -> Schichten desselben Kontexts, von denen sie abhängen darf.
const erlaubt = <String, Set<String>>{
  'domain': {'domain'},
  'application': {'domain', 'application'},
  'adapter': {'domain', 'application', 'adapter'},
  'ui': {'domain', 'application', 'ui'},
};

/// Fremdpakete, die `domain` und `application` nutzen dürfen.
const fachlichErlaubtePakete = {'meta', 'collection', 'decimal'};

/// Aus Flutter darf `application` nur das hier nutzen (ChangeNotifier, ValueNotifier).
const anwendungErlaubt = {'package:flutter/foundation.dart'};

/// Pakete für Leitung und Speicher: nur in `adapter` (und in der Verdrahtung).
const adapterPakete = {
  'dio',
  'retrofit',
  'json_annotation',
  'drift',
  'drift_flutter',
  'sqlite3',
  'path_provider',
};

final _import = RegExp(
  r'''^\s*(?:import|export)\s+['"]([^'"]+)['"]''',
  multiLine: true,
);

/// Ort einer Datei unter lib/: Kontext ('' für shared und Wurzel) und Schicht.
/// Schicht ist eine aus [erlaubt], 'shared', 'modul' (Verdrahtung eines
/// Kontexts), 'wurzel' (main, App) oder 'unbekannt'.
({String kontext, String schicht}) ort(String relativ) {
  final teile = relativ.split('/');
  if (teile.length == 1) return (kontext: '', schicht: 'wurzel');
  if (teile.first == 'shared') return (kontext: '', schicht: 'shared');
  if (teile.length == 2) return (kontext: teile.first, schicht: 'modul');
  return (
    kontext: teile.first,
    schicht: erlaubt.containsKey(teile[1]) ? teile[1] : 'unbekannt',
  );
}

String? pruefeFremdpaket(String schicht, String angabe) {
  if (angabe.startsWith('dart:')) {
    final verboten = angabe == 'dart:io' || angabe == 'dart:ui';
    return schicht == 'domain' && verboten ? '$angabe in domain' : null;
  }
  final name = angabe.substring('package:'.length).split('/').first;
  switch (schicht) {
    case 'domain':
      return fachlichErlaubtePakete.contains(name)
          ? null
          : 'Fremdpaket $name in domain';
    case 'application':
      return fachlichErlaubtePakete.contains(name) ||
              anwendungErlaubt.contains(angabe)
          ? null
          : 'Fremdpaket $name in application';
    case 'ui':
      return adapterPakete.contains(name) ? 'Adapter-Paket $name in ui' : null;
    default:
      return null;
  }
}

String? pruefeEigenes(
  ({String kontext, String schicht}) von,
  ({String kontext, String schicht}) nach,
) {
  if (nach.schicht == 'unbekannt') return 'Ziel liegt in keiner Schicht';
  if (nach.schicht == 'shared') return null;
  switch (von.schicht) {
    case 'shared':
      return 'shared darf nur von shared abhängen';
    case 'wurzel':
      return nach.schicht == 'wurzel' || nach.schicht == 'modul'
          ? null
          : 'Wurzel darf nur die Verdrahtung der Kontexte nutzen';
    case 'modul':
      return nach.kontext == von.kontext
          ? null
          : 'Verdrahtung greift in Kontext ${nach.kontext}';
    default:
      if (nach.kontext != von.kontext) {
        return 'Kontext ${von.kontext} greift in Kontext ${nach.kontext}';
      }
      return erlaubt[von.schicht]!.contains(nach.schicht)
          ? null
          : '${von.schicht} darf nicht von ${nach.schicht} abhängen';
  }
}

void main() {
  test('Ports & Adapters: Abhängigkeiten zeigen nur nach innen', () {
    final lib = Directory('lib').absolute.uri;
    final dateien = Directory('lib')
        .listSync(recursive: true)
        .whereType<File>()
        .where((d) => d.path.endsWith('.dart'))
        .toList();
    expect(dateien, isNotEmpty, reason: 'keine Dateien unter lib/ gefunden');

    final verstoesse = <String>[];
    for (final datei in dateien) {
      final eigeneUri = datei.absolute.uri;
      final relativ = eigeneUri.path.substring(lib.path.length);
      final von = ort(relativ);
      if (von.schicht == 'unbekannt') {
        verstoesse.add('$relativ: liegt in keiner Schicht');
        continue;
      }
      for (final treffer in _import.allMatches(datei.readAsStringSync())) {
        final angabe = treffer.group(1)!;
        String? grund;
        final eigenesPaket = angabe.startsWith('package:$paket/');
        if (angabe.startsWith('dart:') ||
            (angabe.startsWith('package:') && !eigenesPaket)) {
          grund = pruefeFremdpaket(von.schicht, angabe);
        } else {
          final ziel = eigenesPaket
              ? lib.resolve(angabe.substring('package:$paket/'.length))
              : eigeneUri.resolve(angabe);
          grund = ziel.path.startsWith(lib.path)
              ? pruefeEigenes(von, ort(ziel.path.substring(lib.path.length)))
              : 'Ziel liegt außerhalb von lib/';
        }
        if (grund != null) verstoesse.add('$relativ -> $angabe: $grund');
      }
    }
    expect(verstoesse, isEmpty, reason: verstoesse.join('\n'));
  });
}
