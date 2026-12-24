package ${basePackage};

import com.tngtech.archunit.core.domain.Dependency;
import com.tngtech.archunit.core.domain.JavaClass;
import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchCondition;
import com.tngtech.archunit.lang.ArchRule;
import com.tngtech.archunit.lang.ConditionEvents;
import com.tngtech.archunit.lang.SimpleConditionEvent;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

/**
 * Setzt die Abhängigkeitsregeln aus dem Skill fabric-method:ports-adapters durch.
 * Vorlage des Bindings java-spring: nicht lockern, Ausnahmen nur per ADR.
 */
@AnalyzeClasses(packages = ArchitectureTest.BASE, importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {

    static final String BASE = "${basePackage}";

    @ArchTest
    static final ArchRule domain_haengt_von_nichts_ab = classes()
            .that().resideInAPackage("..domain..")
            .should().onlyDependOnClassesThat().resideInAnyPackage("java..", "..domain..")
            .because("die Domäne ist frei von Frameworks und äußeren Schichten");

    @ArchTest
    static final ArchRule application_kennt_keine_adapter = noClasses()
            .that().resideInAPackage("..application..")
            .should().dependOnClassesThat().resideInAPackage("..adapter..");

    @ArchTest
    static final ArchRule application_nutzt_nur_erlaubtes_framework = classes()
            .that().resideInAPackage("..application..")
            .should().onlyDependOnClassesThat().resideInAnyPackage(
                    "java..", "..domain..", "..application..",
                    "org.springframework.stereotype..",
                    "org.springframework.transaction.annotation..");

    @ArchTest
    static final ArchRule driving_adapter_kennen_keine_driven_adapter = noClasses()
            .that().resideInAPackage("..adapter.in..")
            .should().dependOnClassesThat().resideInAPackage("..adapter.out..");

    @ArchTest
    static final ArchRule driven_adapter_kennen_keine_driving_adapter = noClasses()
            .that().resideInAPackage("..adapter.out..")
            .should().dependOnClassesThat().resideInAPackage("..adapter.in..");

    @ArchTest
    static final ArchRule published_language_nur_mit_jdk_typen = classes()
            .that().resideInAPackage(BASE + ".*.api..")
            .should().onlyDependOnClassesThat().resideInAnyPackage("java..", BASE + ".*.api..");

    @ArchTest
    static final ArchRule kontexte_nur_ueber_published_language = classes()
            .that().resideInAPackage(BASE + "..")
            .should(new ArchCondition<JavaClass>("andere Kontexte nur über deren api-Paket nutzen") {
                @Override
                public void check(JavaClass origin, ConditionEvents events) {
                    String from = kontext(origin.getPackageName());
                    if (from == null) {
                        return;
                    }
                    for (Dependency d : origin.getDirectDependenciesFromSelf()) {
                        String targetPkg = d.getTargetClass().getPackageName();
                        String to = kontext(targetPkg);
                        if (to == null || to.equals(from) || to.equals("shared")) {
                            continue;
                        }
                        if (!targetPkg.startsWith(BASE + "." + to + ".api")) {
                            events.add(SimpleConditionEvent.violated(d, d.getDescription()));
                        }
                    }
                }
            });

    /** Erstes Paketsegment unterhalb von BASE = Kontextname (oder "shared"), sonst null. */
    private static String kontext(String pkg) {
        if (!pkg.startsWith(BASE + ".")) {
            return null;
        }
        String rest = pkg.substring(BASE.length() + 1);
        int dot = rest.indexOf('.');
        return dot < 0 ? rest : rest.substring(0, dot);
    }
}
