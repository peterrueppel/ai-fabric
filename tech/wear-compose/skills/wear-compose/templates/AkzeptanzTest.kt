// Vorlage des Bindings "wear-compose": führt die Akzeptanztests der Stories an der
// Oberfläche aus, mit Fake-Ports und ohne Gerät.
// Ablage: app/src/test/kotlin/<basePackage als Pfad>/acceptance/AkzeptanzTest.kt.
package {basePackage}.acceptance

import androidx.compose.ui.test.junit4.v2.createComposeRule
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.ParameterizedRobolectricTestRunner
// Je Schrittdatei: import {basePackage}.acceptance.{ctx}.registriere{Thema}Schritte

/** Je umgesetzter Operation dieser Oberfläche ein Eintrag "<kontext>/<operation>". */
val stories = listOf<String>(
    // "{ctx}/{op}",
)

/** Schrittdefinitionen aller Kontexte. */
fun alleSchritte(): Schritte<Welt> = Schritte<Welt>().apply {
    // Je Schrittdatei: registriere{Thema}Schritte(this)
}

/** Scheitert, wenn keine Story eingetragen ist, eine Story keine Szenarien hat oder ein Schritt fehlt. */
class AkzeptanzAuswahlTest {
    @Test
    fun `jede eingetragene Story hat Szenarien und jeder Schritt genau eine Definition`() {
        val luecken = alleSchritte().luecken(ladeStories(storiesWurzel(), stories))
        assertEquals(luecken.joinToString("\n"), 0, luecken.size)
    }
}

@RunWith(ParameterizedRobolectricTestRunner::class)
class AkzeptanzTest(private val szenario: Szenario) {
    @get:Rule
    val compose = createComposeRule()

    @Test
    fun szenario() {
        alleSchritte().ausfuehren(Welt(compose), szenario)
    }

    companion object {
        // Ohne Eintrag bleibt die Liste leer, dann meldet AkzeptanzAuswahlTest den Fehler.
        @JvmStatic
        @ParameterizedRobolectricTestRunner.Parameters(name = "{0}")
        fun szenarien(): List<Array<Any>> =
            if (stories.isEmpty()) emptyList() else ladeStories(storiesWurzel(), stories).map { arrayOf<Any>(it) }
    }
}
