// CIRVALT MODULE
// ID: CV-P01-CORE-FILE-071a0640-2661-46b2-a4e9-fd7677b433e9
// DOMAIN: CORE
// PURPOSE: Gradle build configuration for CORE/toolchain-android/app/build.gradle.kts
// CIRVALT MODULE: CV-P01-CORE-SECTION-c1b39b9b-1396-4b46-b4a6-2c86edb01dca | Responsabilidade: Configure módulos, dependências e variantes do build Android; preserve os limites CORE/IMPACT.
plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }
android { namespace = "org.cirvalt.core"; compileSdk = 35
    sourceSets.getByName("main").java.setSrcDirs(listOf(
        "../../modules/camera/android",
        "../../../IMPACT/modules/operations/android",
    ))
    defaultConfig {
        applicationId = "org.cirvalt.one"
        minSdk = 24
        targetSdk = 28
        versionCode = 1
        versionName = "0.1.0-preview"
        ndk { abiFilters += "armeabi-v7a" }
    }
    buildFeatures { buildConfig = true }
    flavorDimensions += "edition"
    productFlavors {
        create("mobile") {
            dimension = "edition"
            applicationIdSuffix = ".mobile"
            versionNameSuffix = "-mobile"
            resValue("string", "app_name", "CIRVALT ONE · Mobile")
        }
        create("admin") {
            dimension = "edition"
            applicationIdSuffix = ".admin"
            versionNameSuffix = "-admin"
            resValue("string", "app_name", "CIRVALT ONE · Admin demo")
        }
    }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
}
dependencies {
    val camerax = "1.4.1"
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.camera:camera-camera2:$camerax")
    implementation("androidx.camera:camera-lifecycle:$camerax")
    implementation("androidx.camera:camera-view:$camerax")
    implementation("com.microsoft.onnxruntime:onnxruntime-android:1.32.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("org.eclipse.paho:org.eclipse.paho.client.mqttv3:1.2.5")
}
