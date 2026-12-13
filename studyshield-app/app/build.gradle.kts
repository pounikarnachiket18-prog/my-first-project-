plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.studyshield.app"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.studyshield.app"
        minSdk = 26          // Android 8.0 and newer
        targetSdk = 34
        // Every GitHub build gets a higher number, so your phone accepts it as an update.
        versionCode = (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInt()
        versionName = "1.0." + (System.getenv("GITHUB_RUN_NUMBER") ?: "0")
    }

    // One fixed signing key, so each new build installs over the old one.
    // This is a personal app you install yourself, so the key is kept in the repo.
    signingConfigs {
        create("shared") {
            storeFile = file("studyshield.keystore")
            storePassword = "studyshield"
            keyAlias = "studyshield"
            keyPassword = "studyshield"
        }
    }
    buildTypes {
        getByName("release") {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("shared")
        }
        getByName("debug") {
            signingConfig = signingConfigs.getByName("shared")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
