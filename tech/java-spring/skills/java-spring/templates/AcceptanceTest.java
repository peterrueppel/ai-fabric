package ${basePackage};

import static io.cucumber.junit.platform.engine.Constants.GLUE_PROPERTY_NAME;

import org.junit.platform.suite.api.ConfigurationParameter;
import org.junit.platform.suite.api.IncludeEngines;
import org.junit.platform.suite.api.SelectDirectories;
import org.junit.platform.suite.api.Suite;

/**
 * Führt die Akzeptanztests der umgesetzten Stories aus.
 * Jeder Slice ergänzt sein Verzeichnis. Pfade sind relativ zum Backend-Verzeichnis.
 */
@Suite
@IncludeEngines("cucumber")
@SelectDirectories({
        "../../konzeption/stories/${ctx}/${operation}"
})
@ConfigurationParameter(key = GLUE_PROPERTY_NAME, value = "${basePackage}.acceptance")
class AcceptanceTest {
}
