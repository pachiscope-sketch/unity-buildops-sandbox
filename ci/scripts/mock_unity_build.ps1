param(
    [string]$Platform = $env:PLATFORM,
    [string]$BuildProfile = $env:BUILD_PROFILE,
    [string]$MockResult = $env:MOCK_BUILD_RESULT
)

if ([string]::IsNullOrWhiteSpace($Platform)) {
    $Platform = "Android"
}

if ([string]::IsNullOrWhiteSpace($BuildProfile)) {
    $BuildProfile = "Development"
}

if ([string]::IsNullOrWhiteSpace($MockResult)) {
    $MockResult = "success"
}

$LogDir = if ($env:LOG_DIR) { $env:LOG_DIR } else { "build/logs" }
$OutputDir = if ($env:BUILD_OUTPUT_DIR) { $env:BUILD_OUTPUT_DIR } else { "Builds" }
$LogFile = Join-Path $LogDir "unity-build.log"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $OutputDir $Platform) | Out-Null

$UnityVersion = if ($env:UNITY_VERSION) { $env:UNITY_VERSION } else { "2022.3.40f1" }
$BuildAddressables = if ($env:BUILD_ADDRESSABLES) { $env:BUILD_ADDRESSABLES } else { "true" }

$Lines = @(
    "Unity BuildOps Sandbox",
    "Unity version: $UnityVersion",
    "Platform: $Platform",
    "Build profile: $BuildProfile",
    "Build Addressables: $BuildAddressables",
    "Started mock Unity build"
)

switch ($MockResult) {
    "success" {
        $Lines += @(
            "Compiling player scripts",
            "Building player content",
            "Build completed successfully",
            "Unity build result: SUCCESS",
            "Finished mock Unity build"
        )
        Set-Content -Path $LogFile -Value $Lines -Encoding UTF8
        Set-Content -Path (Join-Path $OutputDir "$Platform/build-artifact.txt") -Value "mock artifact for $Platform $BuildProfile" -Encoding UTF8
        exit 0
    }

    "android_gradle_error" {
        $Lines += @(
            "CommandInvokationFailure: Gradle build failed.",
            "Execution failed for task ':launcher:mergeReleaseResources'.",
            "com.android.builder.internal.aapt.v2.Aapt2Exception: Android resource linking failed",
            "Build failed"
        )
        Set-Content -Path $LogFile -Value $Lines -Encoding UTF8
        exit 2
    }

    "ios_signing_error" {
        $Lines += @(
            "xcodebuild: error: exportArchive failed",
            "Signing for ""BuildOpsSandbox"" requires a development team.",
            "No profiles for 'com.example.buildops.sandbox' were found.",
            "Build failed"
        )
        Set-Content -Path $LogFile -Value $Lines -Encoding UTF8
        exit 2
    }

    "addressables_error" {
        $Lines += @(
            "Addressables build failed during BuildScriptPackedMode.",
            "AddressableAssetSettings.BuildPlayerContent returned an error.",
            "Content state file not found for remote catalog.",
            "Build failed"
        )
        Set-Content -Path $LogFile -Value $Lines -Encoding UTF8
        exit 2
    }

    "unity_license_error" {
        $Lines += @(
            "LICENSE SYSTEM [2026-05-17] No valid Unity Editor license found.",
            "Unity License Server connection timed out.",
            "Build failed"
        )
        Set-Content -Path $LogFile -Value $Lines -Encoding UTF8
        exit 2
    }

    default {
        $Lines += @(
            "Unexpected mock result: $MockResult",
            "Fatal: mock build scenario is not defined."
        )
        Set-Content -Path $LogFile -Value $Lines -Encoding UTF8
        exit 2
    }
}
