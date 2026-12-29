// Vorlage des Bindings "wear-compose": liest die Feature-Dateien der Stories
// unverändert an ihrem Ablageort und führt sie mit Schrittdefinitionen aus.
// Ablage: app/src/test/kotlin/<basePackage als Pfad>/acceptance/Gherkin.kt. Nicht je Projekt umbauen.
//
// Unterstützt: "# language: de", Funktionalität, Grundlage, Szenario/Beispiel,
// Szenariogrundriss/Szenariovorlage mit Beispiele, Tags, die Schrittwörter
// Angenommen, Gegeben sei(en), Wenn, Dann, Und, Aber.
// Datentabellen an Schritten: erste Zeile ist der Kopf, Schrittdefinition mit `schrittMitTabelle`.
// Nicht unterstützt: Doc Strings an Schritten (Fehler beim Laden).
package {basePackage}.acceptance

import java.io.File

typealias Schritt<W> = (welt: W, werte: List<String>) -> Unit

/** Zeilen einer Datentabelle, je Zeile Spaltenname -> Zelle. */
typealias Tabelle = List<Map<String, String>>

typealias SchrittMitTabelle<W> = (welt: W, werte: List<String>, tabelle: Tabelle) -> Unit

/** Ein Schritt einer Feature-Datei. [tabelle] enthält die Zeilen samt Kopf, ohne Datentabelle ist sie leer. */
data class Schrittzeile(val text: String, val tabelle: List<List<String>> = emptyList()) {
    fun zeilen(): Tabelle = tabelle.drop(1).map { tabelle.first().zip(it).toMap() }
}

class Szenario(
    val funktionalitaet: String,
    val name: String,
    val tags: Set<String>,
    val schritte: List<Schrittzeile>,
) {
    override fun toString() = "$funktionalitaet: $name"
}

private val schrittwoerter =
    listOf("Angenommen ", "Gegeben seien ", "Gegeben sei ", "Wenn ", "Dann ", "Und ", "Aber ")

private fun nach(zeile: String, anfaenge: List<String>): String? =
    anfaenge.firstOrNull { zeile.startsWith(it) }?.let { zeile.substring(it.length).trim() }

private fun zellen(zeile: String): List<String> =
    zeile.substring(1, zeile.lastIndexOf('|').coerceAtLeast(1)).split('|').map { it.trim() }

/** Liest eine Feature-Datei. Grundrisse werden je Beispielzeile zu einem Szenario. */
fun leseFeature(datei: File): List<Szenario> {
    val szenarien = mutableListOf<Szenario>()
    var funktionalitaet = ""
    var featureTags = setOf<String>()
    var offeneTags = mutableSetOf<String>()
    val grundlage = mutableListOf<Schrittzeile>()

    var name: String? = null
    var tags = setOf<String>()
    var schritte = mutableListOf<Schrittzeile>()
    var grundriss = false
    var kopf: List<String>? = null
    val zeilenDerBeispiele = mutableListOf<List<String>>()
    var ziel = "kopf" // kopf | grundlage | szenario | beispiele

    fun fehler(nr: Int, text: String): Nothing =
        throw IllegalStateException("${datei.path}:${nr + 1}: $text")

    fun schliesseAb() {
        val n = name ?: return
        if (!grundriss) {
            szenarien += Szenario(funktionalitaet, n, tags, grundlage + schritte)
        } else {
            val k = kopf
            if (k == null || zeilenDerBeispiele.isEmpty()) {
                throw IllegalStateException("${datei.path}: Szenariogrundriss \"$n\" ohne Beispiele")
            }
            for (zeile in zeilenDerBeispiele) {
                fun ersetze(text: String) =
                    k.indices.fold(text) { t, i -> t.replace("<${k[i]}>", zeile[i]) }
                szenarien += Szenario(
                    funktionalitaet,
                    "${ersetze(n)} (${zeile.joinToString(", ")})",
                    tags,
                    grundlage + schritte.map { s -> Schrittzeile(ersetze(s.text), s.tabelle.map { it.map(::ersetze) }) },
                )
            }
        }
        name = null
        schritte = mutableListOf()
        kopf = null
        zeilenDerBeispiele.clear()
    }

    datei.readLines(Charsets.UTF_8).forEachIndexed { nr, roh ->
        val zeile = roh.trim()
        if (zeile.isEmpty() || zeile.startsWith("#")) return@forEachIndexed

        if (zeile.startsWith("@")) {
            offeneTags += zeile.split(Regex("\\s+"))
            return@forEachIndexed
        }
        if (zeile.startsWith("\"\"\"") || zeile.startsWith("```")) {
            fehler(nr, "Doc Strings werden nicht unterstützt")
        }

        val feature = nach(zeile, listOf("Funktionalität:", "Funktion:"))
        if (feature != null) {
            funktionalitaet = feature
            featureTags = offeneTags
            offeneTags = mutableSetOf()
            return@forEachIndexed
        }
        if (nach(zeile, listOf("Grundlage:", "Hintergrund:", "Voraussetzungen:")) != null) {
            ziel = "grundlage"
            return@forEachIndexed
        }
        val neuerGrundriss = nach(zeile, listOf("Szenariogrundriss:", "Szenariovorlage:"))
        val neuesSzenario = neuerGrundriss ?: nach(zeile, listOf("Szenario:", "Beispiel:"))
        if (neuesSzenario != null) {
            schliesseAb()
            name = neuesSzenario
            grundriss = neuerGrundriss != null
            tags = featureTags + offeneTags
            offeneTags = mutableSetOf()
            ziel = "szenario"
            return@forEachIndexed
        }
        if (nach(zeile, listOf("Beispiele:")) != null) {
            if (!grundriss || name == null) fehler(nr, "Beispiele ohne Szenariogrundriss")
            offeneTags = mutableSetOf()
            ziel = "beispiele"
            return@forEachIndexed
        }
        if (zeile.startsWith("|")) {
            val gelesen = zellen(zeile)
            if (ziel != "beispiele") {
                val liste = if (ziel == "grundlage") grundlage else schritte
                val letzter = liste.lastOrNull() ?: fehler(nr, "Datentabelle ohne Schritt")
                val breite = letzter.tabelle.firstOrNull()?.size ?: gelesen.size
                if (gelesen.size != breite) fehler(nr, "Spaltenzahl passt nicht zum Kopf")
                if (letzter.tabelle.isEmpty() && gelesen.toSet().size != gelesen.size) fehler(nr, "Spalte doppelt")
                liste[liste.lastIndex] = letzter.copy(tabelle = letzter.tabelle + listOf(gelesen))
                return@forEachIndexed
            }
            val k = kopf
            if (k == null) {
                kopf = gelesen
            } else {
                if (gelesen.size != k.size) fehler(nr, "Spaltenzahl passt nicht zum Kopf")
                zeilenDerBeispiele += gelesen
            }
            return@forEachIndexed
        }

        val schritt = nach(zeile, schrittwoerter)
        if (schritt != null) {
            when (ziel) {
                "grundlage" -> grundlage += Schrittzeile(schritt)
                "szenario" -> schritte += Schrittzeile(schritt)
                else -> fehler(nr, "Schritt außerhalb von Grundlage oder Szenario")
            }
            return@forEachIndexed
        }
        // Freitext unter Funktionalität, Grundlage oder Szenariotitel ist Beschreibung.
        if (ziel == "beispiele" || (ziel == "szenario" && schritte.isNotEmpty())) {
            fehler(nr, "Zeile nicht verstanden: \"$zeile\"")
        }
    }
    schliesseAb()
    return szenarien
}

/** Verzeichnis konzeption/stories des Projekts: das nächste Verzeichnis aufwärts mit fabric.yaml. */
fun storiesWurzel(): File {
    var verzeichnis: File? = File("").absoluteFile
    while (verzeichnis != null && !File(verzeichnis, "fabric.yaml").isFile) verzeichnis = verzeichnis.parentFile
    checkNotNull(verzeichnis) { "fabric.yaml oberhalb von ${File("").absolutePath} nicht gefunden" }
    return File(verzeichnis, "konzeption/stories")
}

/**
 * Lädt die Szenarien der eingetragenen Stories (`<kontext>/<operation>`).
 * Eine Story ohne Szenarien und eine leere Auswahl sind Fehler.
 */
fun ladeStories(wurzel: File, stories: List<String>, ohneTags: Set<String> = emptySet()): List<Szenario> {
    val szenarien = mutableListOf<Szenario>()
    for (story in stories) {
        val verzeichnis = File(wurzel, "$story/acceptance-tests")
        check(verzeichnis.isDirectory) { "Story-Verzeichnis fehlt: ${verzeichnis.path}" }
        val gelesen = verzeichnis.listFiles { d -> d.isFile && d.name.endsWith(".feature") }
            .orEmpty()
            .sortedBy { it.name }
            .flatMap(::leseFeature)
        check(gelesen.isNotEmpty()) { "Story ohne Szenarien: $story" }
        szenarien += gelesen
    }
    val auswahl = szenarien.filter { s -> s.tags.none(ohneTags::contains) }
    check(auswahl.isNotEmpty()) { "Keine Szenarien ausgewählt. Stories eintragen." }
    return auswahl
}

/**
 * Schrittdefinitionen aller Kontexte. Platzhalter im Muster:
 * `{string}` (in Anführungszeichen), `{int}`, `{float}`.
 * Die Werte kommen als Text in der Reihenfolge des Musters an. Ein Schritt mit Datentabelle
 * braucht `schrittMitTabelle`, einer ohne `schritt`, sonst gilt er als Lücke.
 */
class Schritte<W> {
    private class Definition<W>(
        val muster: String,
        val ausdruck: Regex,
        val mitTabelle: Boolean,
        val ausfuehren: SchrittMitTabelle<W>,
    )

    private val definitionen = mutableListOf<Definition<W>>()

    fun schritt(muster: String, ausfuehren: Schritt<W>) =
        definiere(muster, mitTabelle = false) { welt, werte, _ -> ausfuehren(welt, werte) }

    fun schrittMitTabelle(muster: String, ausfuehren: SchrittMitTabelle<W>) =
        definiere(muster, mitTabelle = true, ausfuehren)

    private fun definiere(muster: String, mitTabelle: Boolean, ausfuehren: SchrittMitTabelle<W>) {
        check(definitionen.none { it.muster == muster }) { "Schritt doppelt definiert: \"$muster\"" }
        val quelle = muster.split(Regex("(?<=\\})|(?=\\{)")).joinToString("") { teil ->
            when (teil) {
                "{string}" -> "\"([^\"]*)\""
                "{int}" -> "(-?\\d+)"
                "{float}" -> "(-?\\d+(?:[.,]\\d+)?)"
                else -> Regex.escape(teil)
            }
        }
        definitionen += Definition(muster, Regex("^$quelle$"), mitTabelle, ausfuehren)
    }

    private fun finde(schritt: Schrittzeile): Pair<Definition<W>, List<String>> {
        val text = schritt.text
        val passend = definitionen.filter { it.ausdruck.matches(text) }
        check(passend.isNotEmpty()) { "Undefinierter Schritt: \"$text\"" }
        check(passend.size == 1) {
            "Mehrdeutiger Schritt: \"$text\" passt auf " + passend.joinToString(" und ") { "\"${it.muster}\"" }
        }
        val definition = passend.single()
        check(definition.mitTabelle || schritt.tabelle.isEmpty()) { "Schritt hat eine Datentabelle, die Definition nicht: \"$text\"" }
        check(!definition.mitTabelle || schritt.tabelle.size > 1) { "Schritt ohne Zeilen in der Datentabelle: \"$text\"" }
        return definition to definition.ausdruck.matchEntire(text)!!.groupValues.drop(1)
    }

    /** Undefinierte und mehrdeutige Schritte der Szenarien, ohne etwas auszuführen. */
    fun luecken(szenarien: List<Szenario>): List<String> =
        szenarien.flatMap { it.schritte }.distinct().mapNotNull { schritt ->
            runCatching { finde(schritt) }.exceptionOrNull()?.message
        }

    /** Führt die Schritte der Reihe nach aus. Undefinierte und mehrdeutige Schritte lassen das Szenario scheitern. */
    fun ausfuehren(welt: W, szenario: Szenario) {
        for (schritt in szenario.schritte) {
            val (definition, werte) = finde(schritt)
            definition.ausfuehren(welt, werte, schritt.zeilen())
        }
    }
}
