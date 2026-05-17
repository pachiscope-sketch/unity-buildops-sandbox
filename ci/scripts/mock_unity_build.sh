#!/usr/bin/env bash
set -euo pipefail

platform="${1:-${PLATFORM:-Android}}"
build_profile="${2:-${BUILD_PROFILE:-Development}}"
mock_result="${3:-${MOCK_BUILD_RESULT:-success}}"
log_dir="${LOG_DIR:-build/logs}"
output_dir="${BUILD_OUTPUT_DIR:-Builds}"
log_file="$log_dir/unity-build.log"

mkdir -p "$log_dir" "$output_dir/$platform"

write_common_header() {
  {
    echo "Unity BuildOps Sandbox"
    echo "Unity version: ${UNITY_VERSION:-2022.3.40f1}"
    echo "Platform: $platform"
    echo "Build profile: $build_profile"
    echo "Build Addressables: ${BUILD_ADDRESSABLES:-true}"
    echo "Started mock Unity build"
  } > "$log_file"
}

write_common_header

case "$mock_result" in
  success)
    {
      echo "Compiling player scripts"
      echo "Building player content"
      echo "Build completed successfully"
      echo "Unity build result: SUCCESS"
      echo "Finished mock Unity build"
    } >> "$log_file"
    echo "mock artifact for $platform $build_profile" > "$output_dir/$platform/build-artifact.txt"
    exit 0
    ;;

  android_gradle_error)
    {
      echo "CommandInvokationFailure: Gradle build failed."
      echo "Execution failed for task ':launcher:mergeReleaseResources'."
      echo "com.android.builder.internal.aapt.v2.Aapt2Exception: Android resource linking failed"
      echo "Build failed"
    } >> "$log_file"
    exit 2
    ;;

  ios_signing_error)
    {
      echo "xcodebuild: error: exportArchive failed"
      echo "Signing for \"BuildOpsSandbox\" requires a development team."
      echo "No profiles for 'com.example.buildops.sandbox' were found."
      echo "Build failed"
    } >> "$log_file"
    exit 2
    ;;

  addressables_error)
    {
      echo "Addressables build failed during BuildScriptPackedMode."
      echo "AddressableAssetSettings.BuildPlayerContent returned an error."
      echo "Content state file not found for remote catalog."
      echo "Build failed"
    } >> "$log_file"
    exit 2
    ;;

  unity_license_error)
    {
      echo "LICENSE SYSTEM [2026-05-17] No valid Unity Editor license found."
      echo "Unity License Server connection timed out."
      echo "Build failed"
    } >> "$log_file"
    exit 2
    ;;

  *)
    {
      echo "Unexpected mock result: $mock_result"
      echo "Fatal: mock build scenario is not defined."
    } >> "$log_file"
    exit 2
    ;;
esac
