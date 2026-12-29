// Vorlage des Bindings "wear-compose". Ablage: app/src/main/kotlin/<basePackage als Pfad>/shared/.
package {basePackage}.shared

import java.io.IOException
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import retrofit2.Response
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

private val leitungsformat = Json { ignoreUnknownKeys = true }

fun retrofit(backendUrl: String): Retrofit = Retrofit.Builder()
    .baseUrl(backendUrl.trimEnd('/') + "/")
    .addConverterFactory(leitungsformat.asConverterFactory("application/json".toMediaType()))
    .build()

/** Führt einen Aufruf aus und übersetzt Fehlerantworten: 409 wird [Abgelehnt], alles andere [TechnischerFehler]. */
suspend fun <T> antwort(aufruf: suspend () -> Response<T>): T? {
    val antwort = try {
        aufruf()
    } catch (e: IOException) {
        throw TechnischerFehler(e)
    }
    if (antwort.isSuccessful) return antwort.body()
    val problem = leseProblemDetails(antwort.errorBody()?.string())
    if (antwort.code() == 409 && problem.type != null) throw Abgelehnt(problem.type, problem.detail)
    throw TechnischerFehler()
}
