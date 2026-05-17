# unity-buildops-sandbox

`unity-buildops-sandbox` is a fictional, portfolio-oriented sample repository for Unity build operations. It demonstrates how a Unity team could structure CI/CD, build automation, release readiness checks, log parsing, and build failure notifications without exposing any real project, employer, client, certificate, store, webhook, or infrastructure details.

This repository is intentionally safe to publish. It contains mock build scripts and sample logs only.

## Project Overview

The project models a Unity mobile game build pipeline for Android, iOS, and Windows. The actual Unity Editor is not required for local verification. Instead, `ci/scripts/mock_unity_build.sh` and `ci/scripts/mock_unity_build.ps1` generate representative build logs that can be parsed and reported by the CI scripts.

In a real Unity project, the same pipeline structure could call Unity in batch mode:

```bash
Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildScript.BuildAndroid
```

In this public sample, the pipeline calls a mock build script so that the repository can be reviewed and tested on a normal GitHub Actions runner or local machine.

## What This Repository Demonstrates

- Jenkins Declarative Pipeline design for Unity CI/CD.
- Mockable Unity build automation for Android, iOS, and Windows.
- Separated Addressables build flow for remote asset delivery.
- Build log classification for common failure modes.
- Slack notification payload generation with dry-run safety.
- Release checklist and troubleshooting documentation for Unity mobile teams.
- Security-aware handling of secrets, certificates, signing keys, and webhook URLs.

## Architecture Overview

The sample pipeline is intentionally simple:

1. Developer pushes code to GitHub.
2. Jenkins or GitHub Actions checks out the repository.
3. CI validates parameters and prepares build directories.
4. The mock Unity build generates a build log and sample artifact.
5. The log parser classifies the result.
6. Artifacts and parsed build reports are archived.
7. Slack notification is generated from the parsed result.

See:

- `docs/architecture.md`
- `diagrams/build-pipeline.mmd`
- `diagrams/release-flow.mmd`

## CI/CD Pipeline Stages

The Jenkins sample contains these stages:

- `Checkout`
- `Prepare`
- `Validate Parameters`
- `Mock Unity Build`
- `Parse Build Log`
- `Archive Artifacts`
- `Notify Slack`

The pipeline parameters are:

- `PLATFORM`: `Android`, `iOS`, or `Windows`
- `BUILD_PROFILE`: `Development`, `Staging`, or `Production`
- `BUILD_ADDRESSABLES`: `true` or `false`
- `NOTIFY_SLACK`: `true` or `false`

## How To Run Mock CI Locally

From the repository root:

```bash
python --version
python -m pip install -r requirements.txt
python -m pytest tests
python ci/scripts/parse_unity_build_log.py ci/sample-logs/success.log
python ci/scripts/parse_unity_build_log.py ci/sample-logs/android-gradle-error.log
bash ci/scripts/mock_unity_build.sh Android Development success
bash ci/scripts/mock_unity_build.sh Android Development android_gradle_error
```

The last command intentionally simulates a failed Android Gradle build and returns a non-zero exit code.

You can also use:

```bash
make test
make mock-build
make parse-success
```

## How The Jenkinsfile Is Structured

`Jenkinsfile` uses a Declarative Pipeline. It keeps build parameters explicit, uses environment variables for build output paths, and uses Jenkins credentials for Slack webhook access.

The mock build stage is wrapped so that log parsing and artifact archival can still run after a simulated build failure. This mirrors a real CI pattern: even when Unity fails, the pipeline should preserve logs, classify the failure, and notify the team with a useful next action.

## How Slack Notification Works

`ci/scripts/notify_slack.py` reads the build result JSON produced by `parse_unity_build_log.py` and creates a Slack message payload.

By default, it runs in dry-run mode and prints the sanitized payload to stdout:

```bash
python ci/scripts/notify_slack.py --result-json build/logs/build-result.json --dry-run
```

Actual sending requires both `--send` and `--webhook-url`. The webhook URL is never printed.

## How Build Log Parsing Works

`ci/scripts/parse_unity_build_log.py` classifies logs into:

- `ANDROID_GRADLE_ERROR`
- `IOS_SIGNING_ERROR`
- `ADDRESSABLES_BUILD_ERROR`
- `UNITY_LICENSE_ERROR`
- `UNKNOWN_ERROR`
- `SUCCESS`

The parser outputs JSON with:

- `status`
- `category`
- `summary`
- `recommended_next_action`
- `matched_lines`

## Security Notes

Do not commit secrets. This sample intentionally does not contain:

- Slack Webhook URLs
- Apple certificates or provisioning profiles
- Android keystores or passwords
- Azure connection strings
- Store submission credentials
- Real build logs
- Internal network details
- Customer or employer information

Use Jenkins credentials, GitHub Actions secrets, or another secret manager for sensitive values.

## Portfolio Note

This repository is a fictional demo designed to show practical Unity build operations thinking in a publishable form. It is not copied from a real production project and does not represent any specific company, client, or shipped title.
