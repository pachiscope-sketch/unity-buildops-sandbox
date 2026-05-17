# Jenkins Pipeline Design

This pipeline is a public, fictional sample that demonstrates Unity build operations patterns without including real project details.

## Design Goals

- Keep build inputs explicit.
- Make failure logs available even when the build step fails.
- Classify common Unity build failures early.
- Avoid committing secrets or signing material.
- Keep the sample runnable without Unity by using mock build scripts.

## Stage Responsibilities

## Checkout

Checks out the repository from source control.

Real-world notes:

- Unity repositories often use Git LFS.
- CI should verify that LFS assets are present before building.
- Large repositories may benefit from cache strategy and shallow clone tuning.

## Prepare

Creates output directories and prints the Python version.

Real-world notes:

- Validate Unity installation path.
- Validate Android SDK/NDK/JDK versions.
- Validate Xcode version on macOS agents.
- Confirm Unity Accelerator connectivity if used.

## Validate Parameters

Rejects unsupported platform and profile values before build execution.

Real-world notes:

- Prevent accidental production builds from unapproved branches.
- Restrict store-submission profiles to protected branches.
- Validate versioning metadata before expensive build steps.

## Mock Unity Build

Runs `ci/scripts/mock_unity_build.sh` in this sample.

Real-world Unity command examples:

```bash
Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildScript.BuildAndroid
Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildScript.BuildIOS
Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildScript.BuildWindows
```

The stage is wrapped with `catchError` so the pipeline can still parse logs and archive artifacts after a failure.

## Parse Build Log

Runs:

```bash
python ci/scripts/parse_unity_build_log.py build/logs/unity-build.log
```

The parser emits JSON with:

- status
- category
- summary
- recommended next action
- matched log lines

This makes Slack messages and incident handoff more useful than a raw "build failed" alert.

## Archive Artifacts

Archives logs, parsed results, and mock build outputs.

Real-world notes:

- Archive Unity Editor logs.
- Archive Gradle logs and Xcode logs.
- Archive generated manifests and version metadata.
- Avoid archiving secrets, provisioning profiles, and keystores.

## Notify Slack

Uses Jenkins credentials to pass the Slack webhook URL to `ci/scripts/notify_slack.py`.

The script does not print webhook URLs. In local runs, use dry-run mode.

## Failure Handling Pattern

The important operational pattern is:

1. Let the build step fail.
2. Preserve the log.
3. Parse and classify the failure.
4. Archive useful artifacts.
5. Notify the team with a recommended first action.

That pattern reduces time spent opening CI jobs only to discover that the first missing clue was never archived.
