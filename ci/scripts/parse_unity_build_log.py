#!/usr/bin/env python3
"""Classify Unity build logs and emit a concise JSON result."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence


@dataclass(frozen=True)
class Rule:
    category: str
    patterns: Sequence[re.Pattern[str]]
    summary: str
    recommended_next_action: str


RULES: Sequence[Rule] = (
    Rule(
        category="ANDROID_GRADLE_ERROR",
        patterns=(
            re.compile(r"Gradle build failed", re.IGNORECASE),
            re.compile(r"Execution failed for task", re.IGNORECASE),
            re.compile(r"com\.android\.builder", re.IGNORECASE),
            re.compile(r"Android Gradle plugin", re.IGNORECASE),
            re.compile(r"CommandInvokationFailure.*Gradle", re.IGNORECASE),
        ),
        summary="Android Gradle build failed.",
        recommended_next_action=(
            "Check Gradle task output, Android SDK/NDK versions, dependency resolution, "
            "and Unity Android player settings."
        ),
    ),
    Rule(
        category="IOS_SIGNING_ERROR",
        patterns=(
            re.compile(r"Signing for .* requires a development team", re.IGNORECASE),
            re.compile(r"No profiles for .* were found", re.IGNORECASE),
            re.compile(r"Provisioning profile .* doesn't include", re.IGNORECASE),
            re.compile(r"No signing certificate", re.IGNORECASE),
            re.compile(r"CodeSign .* failed", re.IGNORECASE),
            re.compile(r"exportArchive.*failed", re.IGNORECASE),
        ),
        summary="iOS signing or provisioning failed.",
        recommended_next_action=(
            "Verify certificate availability, provisioning profile UUID, bundle identifier, "
            "team ID, and xcodebuild export options in CI credentials."
        ),
    ),
    Rule(
        category="ADDRESSABLES_BUILD_ERROR",
        patterns=(
            re.compile(r"Addressables.*build.*failed", re.IGNORECASE),
            re.compile(r"AddressableAssetSettings\.BuildPlayerContent", re.IGNORECASE),
            re.compile(r"BuildScriptPackedMode", re.IGNORECASE),
            re.compile(r"AddressablesPlayerBuildResult.*Error", re.IGNORECASE),
            re.compile(r"Content state.*not found", re.IGNORECASE),
        ),
        summary="Addressables content build failed.",
        recommended_next_action=(
            "Check Addressables groups, remote load/build paths, missing assets, content state, "
            "and bundle output permissions."
        ),
    ),
    Rule(
        category="UNITY_LICENSE_ERROR",
        patterns=(
            re.compile(r"No valid Unity Editor license", re.IGNORECASE),
            re.compile(r"Unity License Server", re.IGNORECASE),
            re.compile(r"LICENSE SYSTEM", re.IGNORECASE),
            re.compile(r"Failed to activate.*license", re.IGNORECASE),
            re.compile(r"License error", re.IGNORECASE),
        ),
        summary="Unity license validation failed.",
        recommended_next_action=(
            "Check Unity License Server reachability, agent machine activation state, "
            "license timeout, and Unity version compatibility."
        ),
    ),
)

SUCCESS_PATTERNS: Sequence[re.Pattern[str]] = (
    re.compile(r"Unity build result:\s*SUCCESS", re.IGNORECASE),
    re.compile(r"Build completed successfully", re.IGNORECASE),
    re.compile(r"Finished mock Unity build", re.IGNORECASE),
)

GENERIC_FAILURE_PATTERNS: Sequence[re.Pattern[str]] = (
    re.compile(r"\bException\b", re.IGNORECASE),
    re.compile(r"\bFatal\b", re.IGNORECASE),
    re.compile(r"\bBuild failed\b", re.IGNORECASE),
    re.compile(r"\berror CS\d+", re.IGNORECASE),
)


def _matching_lines(lines: Iterable[str], patterns: Sequence[re.Pattern[str]]) -> List[str]:
    matches: List[str] = []
    for line in lines:
        stripped = line.rstrip()
        if any(pattern.search(stripped) for pattern in patterns):
            matches.append(stripped)
    return matches[:20]


def parse_log_text(text: str) -> dict:
    lines = text.splitlines()

    for rule in RULES:
        matches = _matching_lines(lines, rule.patterns)
        if matches:
            return {
                "status": "failed",
                "category": rule.category,
                "summary": rule.summary,
                "recommended_next_action": rule.recommended_next_action,
                "matched_lines": matches,
            }

    success_matches = _matching_lines(lines, SUCCESS_PATTERNS)
    if success_matches:
        return {
            "status": "succeeded",
            "category": "SUCCESS",
            "summary": "Unity build completed successfully.",
            "recommended_next_action": "Archive artifacts and continue the release workflow.",
            "matched_lines": success_matches,
        }

    generic_matches = _matching_lines(lines, GENERIC_FAILURE_PATTERNS)
    if generic_matches:
        return {
            "status": "failed",
            "category": "UNKNOWN_ERROR",
            "summary": "The build log contains a failure that does not match a known category.",
            "recommended_next_action": (
                "Inspect the matched lines, compare the agent environment with a known-good build, "
                "and add a parser rule if this failure becomes recurring."
            ),
            "matched_lines": generic_matches,
        }

    return {
        "status": "failed",
        "category": "UNKNOWN_ERROR",
        "summary": "No success marker or known failure pattern was found in the build log.",
        "recommended_next_action": (
            "Confirm that Unity produced a complete editor log and that CI collected the expected file."
        ),
        "matched_lines": [],
    }


def parse_log_file(path: Path) -> dict:
    return parse_log_text(path.read_text(encoding="utf-8", errors="replace"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse a Unity build log and emit JSON.")
    parser.add_argument("log_file", type=Path, help="Path to a Unity build log.")
    args = parser.parse_args()

    if not args.log_file.exists():
        result = {
            "status": "failed",
            "category": "UNKNOWN_ERROR",
            "summary": f"Build log not found: {args.log_file}",
            "recommended_next_action": "Check CI artifact paths and LOG_DIR configuration.",
            "matched_lines": [],
        }
    else:
        result = parse_log_file(args.log_file)

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
