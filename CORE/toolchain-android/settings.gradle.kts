// CIRVALT MODULE
// ID: CV-P01-NETWORK-FILE-1de1f9c9-ea8c-4b9a-89fd-4586f9fbac07
// DOMAIN: NETWORK
// PURPOSE: Gradle build configuration for CORE/toolchain-android/settings.gradle.kts
// CIRVALT MODULE: CV-P01-NETWORK-SECTION-1a909243-6c26-40cd-a496-d3f2a59005c8 | Responsabilidade: Configure módulos, dependências e variantes do build Android; preserve os limites CORE/IMPACT.
pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }
rootProject.name = "CIRVALT-ONE"
include(":app")
