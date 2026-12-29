import org.jetbrains.kotlin.gradle.dsl.JvmTarget
// <backend>
import org.openapitools.generator.gradle.plugin.tasks.GenerateTask
// </backend>

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
    // <backend>
    alias(libs.plugins.openapi.generator)
    // </backend>
}

val basePackage = "{basePackage}"
// <backend>
// Kontexte mit Pfaden im API-Vertrag unter umsetzung/contracts/openapi/<kontext>.yaml. Jeder Slice eines neuen Kontexts ergänzt ihn.
val kontexte = listOf<String>(/* "{ctx}" */)
val vertraege = rootProject.layout.projectDirectory.dir("{vertraege}")
val backendUrl = providers.gradleProperty("backendUrl").orElse("{backendUrl}")
// </backend>

android {
    namespace = basePackage
    compileSdk {
        version = release({compileSdk}) { minorApiLevel = {compileSdkMinor} }
    }

    defaultConfig {
        applicationId = "{applicationId}"
        minSdk = {minSdk}
        targetSdk = {targetSdk}
        versionCode = 1
        versionName = "0.1.0"
        // <backend>
        buildConfigField("String", "BACKEND_URL", "\"${backendUrl.get()}\"")
        // </backend>
    }
    buildFeatures {
        compose = true
        // <backend>
        buildConfig = true
        // </backend>
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    lint {
        warningsAsErrors = true
        abortOnError = true
        // Hinweise auf neuere Versionen hängen vom Tag ab, nicht vom Code: Sie gehören nicht in die Architekturprüfung.
        disable += setOf("AndroidGradlePluginVersion", "NewerVersionAvailable", "GradleDependency", "OldTargetApi")
    }
    testOptions {
        unitTests {
            isIncludeAndroidResources = true
        }
    }
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.JVM_17
        allWarningsAsErrors = true
    }
}

// <backend>
// DTOs und Schnittstellen je Kontext aus dem API-Vertrag, nie von Hand ändern.
val generiert = kontexte.map { ctx ->
    tasks.register<GenerateTask>("generiereApi${ctx.replaceFirstChar(Char::uppercase)}") {
        generatorName.set("kotlin")
        library.set("jvm-retrofit2")
        inputSpec.set(vertraege.file("$ctx.yaml").asFile.path)
        outputDir.set(layout.buildDirectory.dir("generated/openapi/$ctx").get().asFile.path)
        packageName.set("$basePackage.$ctx.adapter.http.api")
        apiPackage.set("$basePackage.$ctx.adapter.http.api")
        modelPackage.set("$basePackage.$ctx.adapter.http.api")
        globalProperties.set(
            mapOf(
                "apis" to "", "models" to "", "supportingFiles" to "CollectionFormats.kt",
                "apiTests" to "false", "modelTests" to "false", "apiDocs" to "false", "modelDocs" to "false",
            )
        )
        configOptions.set(
            mapOf(
                "serializationLibrary" to "kotlinx_serialization",
                "useCoroutines" to "true",
                "dateLibrary" to "string",
                "enumPropertyNaming" to "original",
            )
        )
        typeMappings.set(mapOf("UUID" to "kotlin.String", "URI" to "kotlin.String", "BigDecimal" to "kotlin.String", "decimal" to "kotlin.String"))
    }
}
android.sourceSets["main"].kotlin.directories.addAll(
    kontexte.map { layout.buildDirectory.dir("generated/openapi/$it/src/main/kotlin").get().asFile.path }
)
tasks.matching { it.name.startsWith("compile") && it.name.endsWith("Kotlin") }.configureEach { dependsOn(generiert) }
// </backend>

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.tooling.preview)
    implementation(libs.wear.compose.material3)
    implementation(libs.wear.compose.foundation)
    implementation(libs.wear.compose.navigation)
    implementation(libs.activity.compose)
    implementation(libs.lifecycle.viewmodel.compose)
    implementation(libs.lifecycle.runtime.compose)
    implementation(libs.coroutines.android)
    implementation(libs.serialization.json)
    // <backend>
    implementation(libs.retrofit)
    implementation(libs.retrofit.serialization)
    implementation(libs.okhttp)
    // </backend>
    debugImplementation(libs.compose.ui.tooling)
    debugImplementation(libs.compose.ui.test.manifest)

    testImplementation(platform(libs.compose.bom))
    testImplementation(libs.junit)
    testImplementation(libs.robolectric)
    testImplementation(libs.androidx.test.junit)
    testImplementation(libs.compose.ui.test.junit4)
    testImplementation(libs.coroutines.test)
    // <backend>
    testImplementation(libs.okhttp.mockwebserver)
    // </backend>
}
