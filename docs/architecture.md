# Architecture

This repository models a Unity build operations pipeline in a public-safe way. It uses mock scripts instead of a real Unity Editor installation so reviewers can run the pipeline locally or in GitHub Actions.

## Build Pipeline Diagram

Source:

```text
diagrams/build-pipeline.mmd
```

The build pipeline shows how a developer change moves from GitHub into Jenkins, then through Unity build, Addressables build, artifact storage, log parsing, and Slack notification.

Render with any Mermaid-compatible viewer:

```bash
npx @mermaid-js/mermaid-cli -i diagrams/build-pipeline.mmd -o build-pipeline.svg
```

## Release Flow Diagram

Source:

```text
diagrams/release-flow.mmd
```

The release flow focuses on operational checkpoints: pull request CI, staging validation, release checklist, production build, store submission, and monitoring.

## Component Responsibilities

## GitHub

Stores source code, pull requests, sample CI workflow, documentation, and diagrams.

## Jenkins

Coordinates parameterized CI/CD jobs for Unity builds. The sample Jenkinsfile demonstrates stage boundaries, failure-tolerant log parsing, artifact archival, and optional Slack notification.

## Unity Build

In this repository, Unity build execution is mocked. In a production project, Jenkins would call Unity batch mode entry points under `Assets/Editor`.

## Addressables Build

Addressables content should be treated as release artifacts with versioned output, catalog tracking, and rollback planning. The sample script explains the intended flow without requiring the package to be installed.

## Artifact Storage

The sample archives local build outputs. A real project may upload artifacts to Jenkins, object storage, build distribution tools, or store submission pipelines.

## Slack Notification

Slack messages are generated from parsed build result JSON. Webhook URLs must be passed via CI secrets and must never be committed.

## Why Mocking Matters

Mock builds make the operational design reviewable without requiring:

- Unity Editor installation.
- Android SDK or Xcode setup.
- Apple certificates.
- Android keystores.
- Cloud storage credentials.
- Slack webhook secrets.

That keeps the public portfolio safe while still demonstrating practical build operations thinking.
