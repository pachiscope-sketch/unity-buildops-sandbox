# Jenkins Parameters

This document describes the sample Jenkins parameters used by `Jenkinsfile`.

The values are intentionally generic. Do not put real certificate names, webhook URLs, store account names, or internal environment names in this public repository.

## PLATFORM

Allowed values:

- `Android`
- `iOS`
- `Windows`

Purpose:

Selects the target platform for the Unity build step. In this sample, the value is passed to `ci/scripts/mock_unity_build.sh`. In a real Unity CI environment, it would select the matching Unity batch mode entry point, signing flow, and artifact handling.

## BUILD_PROFILE

Allowed values:

- `Development`
- `Staging`
- `Production`

Purpose:

Controls environment-specific build behavior. A real project might map this to:

- Scripting Define Symbols
- API endpoint configuration
- Remote Addressables path
- Bundle version metadata
- Debug symbol handling
- Store submission eligibility

## BUILD_ADDRESSABLES

Allowed values:

- `true`
- `false`

Purpose:

Controls whether the Addressables build should run before the player build. In larger projects, Addressables are often built and uploaded separately so app builds and content updates can be validated independently.

## NOTIFY_SLACK

Allowed values:

- `true`
- `false`

Purpose:

Controls Slack notification. The webhook URL must come from Jenkins credentials, not from source control.

Expected Jenkins credential:

- ID: `slack-webhook-url`
- Type: Secret text

## Related Environment Variables

`Jenkinsfile` defines:

- `UNITY_VERSION`
- `BUILD_OUTPUT_DIR`
- `LOG_DIR`
- `BUILD_RESULT_JSON`

Optional variables for local experiments:

- `MOCK_BUILD_RESULT=success`
- `MOCK_BUILD_RESULT=android_gradle_error`
- `MOCK_BUILD_RESULT=ios_signing_error`
- `MOCK_BUILD_RESULT=addressables_error`
- `MOCK_BUILD_RESULT=unity_license_error`

## Security Notes

Use Jenkins credentials for:

- Slack webhook URLs
- Apple certificates
- Provisioning profiles
- Android keystores
- Android keystore passwords
- Azure Blob Storage credentials
- Store submission API keys

Never echo secret values in build logs.
