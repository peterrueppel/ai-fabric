// Vorlage des Bindings "wear-compose". Ablage: app/src/main/kotlin/<basePackage als Pfad>/shared/.
package {basePackage}.shared

/**
 * Eine Operation ist fachlich abgelehnt, vom Backend oder in einem Kontext ohne Backend von der Domäne.
 * [type] ist der Problem-Details-Typ oder der Name des Fehlers aus `failsWith`.
 */
class Abgelehnt(val type: String, val detail: String? = null) : Exception(type)

/** Keine oder eine unerwartete Antwort des Backends, oder der Speicher der Uhr versagt. */
class TechnischerFehler(grund: Throwable? = null) : Exception(grund)
