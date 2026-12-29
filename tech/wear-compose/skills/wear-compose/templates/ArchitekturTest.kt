// Vorlage des Bindings "wear-compose": setzt die Regeln aus fabric-method:ports-adapters durch.
// Ablage: app/src/test/kotlin/<basePackage als Pfad>/ArchitekturTest.kt.
// Die Regeln nicht lockern, Ausnahmen nur per ADR.
package {basePackage}

import java.io.File
import org.junit.Assert.assertTrue
import org.junit.Test

private const val BASIS = "{basePackage}"

/** Schicht -> Schichten desselben Kontexts, von denen sie abhängen darf. */
private val erlaubt = mapOf(
    "domain" to setOf("domain"),
    "application" to setOf("domain", "application"),
    "adapter" to setOf("domain", "application", "adapter"),
    "ui" to setOf("domain", "application", "ui"),
)

/** Fremde Pakete, die `domain` und `application` nutzen dürfen (Präfixe). */
private val fachlichErlaubt = listOf("kotlin.", "java.time.", "java.math.", "java.util.")

/** Zusätzlich in `application`: Nebenläufigkeit und der Halter des Seitenzustands. */
private val anwendungErlaubt =
    listOf("kotlinx.coroutines.", "androidx.lifecycle.ViewModel", "androidx.lifecycle.viewModelScope")

/** Pakete für Leitung und Speicher: nur in `adapter` (und in der Verdrahtung). */
private val adapterPakete = listOf(
    "retrofit2.", "okhttp3.", "okio.", "kotlinx.serialization.", "androidx.room.", "androidx.sqlite.",
    "androidx.datastore.", "androidx.work.", "java.net.", "java.sql.", "java.io.", "java.nio.",
)

private val paketZeile = Regex("""^\s*package\s+([\w.]+)""", RegexOption.MULTILINE)
private val importZeile = Regex("""^\s*import\s+([\w.]+)(\.\*)?""", RegexOption.MULTILINE)
private val kommentar = Regex("""/\*.*?\*/|//[^\n]*""", RegexOption.DOT_MATCHES_ALL)

private class Ort(val kontext: String, val schicht: String)

/**
 * Ort eines Pakets: Kontext ("" für shared und Wurzel) und Schicht. Schicht ist eine aus [erlaubt],
 * "shared", "modul" (Verdrahtung eines Kontexts), "wurzel" (Activity, App) oder "unbekannt".
 */
private fun ort(paket: String): Ort {
    if (paket == BASIS) return Ort("", "wurzel")
    val teile = paket.removePrefix("$BASIS.").split('.')
    if (teile.first() == "shared") return Ort("", "shared")
    if (teile.size == 1) return Ort(teile.first(), "modul")
    return Ort(teile.first(), if (teile[1] in erlaubt) teile[1] else "unbekannt")
}

private fun pruefeFremdes(schicht: String, angabe: String): String? = when (schicht) {
    "domain" ->
        if (fachlichErlaubt.any(angabe::startsWith)) null else "fremdes Paket in domain"
    "application" ->
        if ((fachlichErlaubt + anwendungErlaubt).any(angabe::startsWith)) null else "fremdes Paket in application"
    "ui" ->
        if (adapterPakete.any(angabe::startsWith)) "Paket für Leitung oder Speicher in ui" else null
    else -> null
}

private fun pruefeEigenes(von: Ort, nach: Ort): String? {
    if (nach.schicht == "unbekannt") return "Ziel liegt in keiner Schicht"
    if (nach.schicht == "shared") return null
    return when (von.schicht) {
        "shared" -> "shared darf nur von shared abhängen"
        "wurzel" ->
            if (nach.schicht == "wurzel" || nach.schicht == "modul") null
            else "Wurzel darf nur die Verdrahtung der Kontexte nutzen"
        "modul" ->
            if (nach.kontext == von.kontext) null else "Verdrahtung greift in Kontext ${nach.kontext}"
        else ->
            if (nach.kontext != von.kontext) "Kontext ${von.kontext} greift in Kontext ${nach.kontext}"
            else if (nach.schicht in erlaubt.getValue(von.schicht)) null
            else "${von.schicht} darf nicht von ${nach.schicht} abhängen"
    }
}

class ArchitekturTest {
    @Test
    fun `Ports und Adapters - Abhängigkeiten zeigen nur nach innen`() {
        val wurzel = File("src/main/kotlin")
        val dateien = wurzel.walkTopDown().filter { it.isFile && it.extension == "kt" }.toList()
        assertTrue("keine Dateien unter ${wurzel.absolutePath} gefunden", dateien.isNotEmpty())

        val texte = dateien.associateWith { it.readText(Charsets.UTF_8).replace(kommentar, "") }
        val pakete = texte.mapValues { (_, text) -> paketZeile.find(text)?.groupValues?.get(1) ?: "" }
        val bekanntePakete = pakete.values.toSet()

        val verstoesse = mutableListOf<String>()
        for ((datei, text) in texte) {
            val name = datei.relativeTo(wurzel).path
            val paket = pakete.getValue(datei)
            if (paket != BASIS && !paket.startsWith("$BASIS.")) {
                verstoesse += "$name: Paket '$paket' liegt nicht unter $BASIS"
                continue
            }
            if (datei.parentFile != File(wurzel, paket.replace('.', '/'))) {
                verstoesse += "$name: Verzeichnis passt nicht zum Paket $paket"
            }
            val von = ort(paket)
            if (von.schicht == "unbekannt") {
                verstoesse += "$name: liegt in keiner Schicht"
                continue
            }
            for (treffer in importZeile.findAll(text)) {
                val angabe = treffer.groupValues[1]
                val grund = if (angabe.startsWith("$BASIS.")) {
                    // Das längste bekannte Paket, das den Import einleitet, ist sein Ziel.
                    val ziel = generateSequence(angabe) { it.substringBeforeLast('.', "").ifEmpty { null } }
                        .firstOrNull { it in bekanntePakete }
                    when (ziel) {
                        null -> "Ziel liegt in keinem Paket unter src/main/kotlin"
                        else -> pruefeEigenes(von, ort(ziel))
                    }
                } else {
                    pruefeFremdes(von.schicht, angabe)
                }
                if (grund != null) verstoesse += "$name -> $angabe: $grund"
            }
            // Voll qualifizierte Namen umgehen die Prüfung der Importe.
            val rumpf = text.lines().filterNot { it.trimStart().startsWith("import ") || it.trimStart().startsWith("package ") }
            if (rumpf.any { "$BASIS." in it }) {
                verstoesse += "$name: voll qualifizierter Name aus $BASIS, stattdessen importieren"
            }
            if (von.schicht in setOf("domain", "application") &&
                rumpf.any { Regex("""\b(android|androidx|retrofit2|okhttp3)\.\w""").containsMatchIn(it) }
            ) {
                verstoesse += "$name: voll qualifizierter Name eines fremden Pakets in ${von.schicht}"
            }
        }
        assertTrue(verstoesse.joinToString("\n"), verstoesse.isEmpty())
    }
}
