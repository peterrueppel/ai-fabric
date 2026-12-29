// Vorlage des Bindings "wear-compose". Ablage: app/src/main/kotlin/<basePackage als Pfad>/shared/.
package {basePackage}.shared

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** Antwort mit application/problem+json (RFC 9457). */
@Serializable
data class ProblemDetails(val type: String? = null, val title: String? = null, val detail: String? = null)

private val json = Json { ignoreUnknownKeys = true }

fun leseProblemDetails(body: String?): ProblemDetails =
    runCatching { json.decodeFromString<ProblemDetails>(body.orEmpty()) }.getOrDefault(ProblemDetails())
