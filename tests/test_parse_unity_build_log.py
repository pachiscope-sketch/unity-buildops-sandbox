from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "ci" / "scripts"))

from parse_unity_build_log import parse_log_file, parse_log_text  # noqa: E402


def test_success_log_is_classified_as_success():
    result = parse_log_file(REPO_ROOT / "ci" / "sample-logs" / "success.log")

    assert result["status"] == "succeeded"
    assert result["category"] == "SUCCESS"
    assert result["matched_lines"]


def test_android_gradle_error_log_is_classified():
    result = parse_log_file(REPO_ROOT / "ci" / "sample-logs" / "android-gradle-error.log")

    assert result["status"] == "failed"
    assert result["category"] == "ANDROID_GRADLE_ERROR"
    assert any("Gradle" in line for line in result["matched_lines"])


def test_ios_signing_error_log_is_classified():
    result = parse_log_file(REPO_ROOT / "ci" / "sample-logs" / "ios-signing-error.log")

    assert result["status"] == "failed"
    assert result["category"] == "IOS_SIGNING_ERROR"


def test_addressables_error_log_is_classified():
    result = parse_log_file(REPO_ROOT / "ci" / "sample-logs" / "addressables-error.log")

    assert result["status"] == "failed"
    assert result["category"] == "ADDRESSABLES_BUILD_ERROR"


def test_unity_license_error_is_classified_from_text():
    result = parse_log_text(
        "\n".join(
            [
                "Unity BuildOps Sandbox",
                "LICENSE SYSTEM No valid Unity Editor license found.",
                "Unity License Server connection timed out.",
                "Build failed",
            ]
        )
    )

    assert result["status"] == "failed"
    assert result["category"] == "UNITY_LICENSE_ERROR"


def test_unknown_error_when_no_known_rule_matches():
    result = parse_log_text("Build failed because something unexpected happened.")

    assert result["status"] == "failed"
    assert result["category"] == "UNKNOWN_ERROR"
